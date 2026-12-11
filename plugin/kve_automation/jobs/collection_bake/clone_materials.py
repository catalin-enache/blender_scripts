"""2. Clone the materials: each object gets copies that look on the merged mesh as the originals did on it."""

from collections.abc import Iterable
from dataclasses import dataclass, field
from typing import cast

import bpy
import numpy as np
from bpy.types import Image, Material, Mesh, NodeSocket, NodeTree, Object, ShaderNodeGroup, ShaderNodeTree
from mathutils import Matrix
from numpy.typing import NDArray

from ...shared.arrays import get_pixels, set_pixels
from ...shared.data import by_name, must
from ...shared.nodes import all_trees, input_of, links_of, new_node, output_of, set_default, tree_of
from .names import ATTR_GENERATED, ATTR_NORMAL, ATTR_OBJECT, temp
from .report import report

USES_UV_MAP = (bpy.types.ShaderNodeUVMap, bpy.types.ShaderNodeNormalMap, bpy.types.ShaderNodeTangent)
DISPLACEMENTS = (bpy.types.ShaderNodeDisplacement, bpy.types.ShaderNodeVectorDisplacement)
# These change with the point of view, and a texture has no point of view.
VIEW_NODES = (bpy.types.ShaderNodeFresnel, bpy.types.ShaderNodeLayerWeight, bpy.types.ShaderNodeCameraData)
VIEW_OUTPUTS = {"TEX_COORD": ("Camera", "Window", "Reflection"), "NEW_GEOMETRY": ("Incoming",)}
GENERATED_BY_DEFAULT = {
    "TEX_NOISE",
    "TEX_VORONOI",
    "TEX_WAVE",
    "TEX_MAGIC",
    "TEX_GRADIENT",
    "TEX_CHECKER",
    "TEX_BRICK",
    "TEX_GABOR",
    "TEX_MUSGRAVE",
}


def clone_image(image: Image | None, cache: dict[Image, Image]) -> Image | None:
    if image is None:
        return None
    if image not in cache:
        if image.is_dirty and image.source not in {"FILE", "GENERATED"}:
            cache[image] = image  # only ever read, so sharing it is safe
        else:
            copy = temp(image.copy())
            if image.is_dirty:
                # Image.copy() loses pixels that were painted or baked but never saved.
                pixels = get_pixels(image)
                if len(get_pixels(copy)) == len(pixels):
                    set_pixels(copy, pixels)
                    copy.update()
                else:
                    copy = image
            cache[image] = copy
        if image.source in {"FILE", "TILED"} and not image.packed_file and not image.has_data:
            get_pixels(image)  # makes Blender try to load it
            if not image.has_data and image.source == "FILE":
                report.warn(f'The file of texture "{image.name}" is missing, so it will bake pink.')
    return cache[image]


def clone_tree_contents(
    tree: NodeTree, images: dict[Image, Image], groups: dict[ShaderNodeTree, ShaderNodeTree]
) -> None:
    """Give a cloned node tree its own copies of every image and node group inside it."""
    for node in tree.nodes:
        if isinstance(node, (bpy.types.ShaderNodeTexImage, bpy.types.ShaderNodeTexEnvironment)):
            node.image = clone_image(node.image, images)
        elif isinstance(node, ShaderNodeGroup) and node.node_tree:
            original = node.node_tree
            if original not in groups:
                groups[original] = temp(original.copy())
                clone_tree_contents(groups[original], images, groups)
            node.node_tree = groups[original]


def uv_names_used(mat: Material | None) -> set[str]:
    names: set[str] = set()
    for tree in all_trees(mat.node_tree if mat else None):
        for node in tree.nodes:
            if isinstance(node, USES_UV_MAP):
                names.add(node.uv_map)
            elif isinstance(node, bpy.types.ShaderNodeAttribute):
                names.add(node.attribute_name)
    return names


def is_turned(matrix: Matrix) -> bool:
    """Rotated, mirrored or scaled unevenly. Moved or scaled evenly does not count."""
    turn = np.array(matrix.to_3x3())
    return not np.allclose(turn, np.eye(3) * abs(turn[0, 0]), atol=1e-4 * max(abs(turn[0, 0]), 1e-9))


@dataclass
class Part:
    """One piece to merge: a mesh object of the collection, or one copy made by an instance."""

    name: str
    matrix: Matrix
    color: list[float]
    pass_index: int
    boost: float
    texture_center: NDArray[np.float32]  # where procedural textures are measured from
    texture_size: NDArray[np.float32]


def make_part(ob: Object, matrix: Matrix, mesh: Mesh, boost: float) -> Part:
    size = np.array(mesh.texspace_size, dtype=np.float32)
    size[np.abs(size) < 1e-9] = 1.0
    return Part(
        ob.name,
        matrix.copy(),
        list(cast(Iterable[float], ob.color)),
        ob.pass_index,
        boost,
        np.array(mesh.texspace_location, dtype=np.float32),
        size,
    )


def check_look(mat: Material, part: Part) -> None:
    """Warn about nodes that cannot give the same result on the baked mesh."""
    turned = is_turned(part.matrix)
    for tree in all_trees(mat.node_tree):
        for node in tree.nodes:
            linked = {s.name for s in must(node.outputs) if s.is_linked}
            if linked and (isinstance(node, VIEW_NODES) or linked & set(VIEW_OUTPUTS.get(node.type, ()))):
                report.warn(
                    f'Material "{mat.name}" changes with the point of view ({node.bl_label} node). '
                    "That cannot be stored in a texture, so it was baked as seen from straight ahead."
                )
            elif not linked or not turned:
                continue
            elif isinstance(node, bpy.types.ShaderNodeTexImage) and node.projection == "BOX":
                report.warn(
                    f'Material "{mat.name}" uses box projection, and "{part.name}" is rotated or '
                    "scaled unevenly. Its texture can look different. Apply the rotation and scale "
                    "of that object first."
                )
            elif isinstance(node, bpy.types.ShaderNodeNormalMap) and node.space in {"OBJECT", "BLENDER_OBJECT"}:
                report.warn(
                    f'Material "{mat.name}" uses an object-space normal map, and "{part.name}" is '
                    "rotated or scaled unevenly. Its normals can be wrong."
                )
            elif isinstance(node, bpy.types.ShaderNodeVectorTransform) and "OBJECT" in {
                node.convert_from,
                node.convert_to,
            }:
                report.warn(
                    f'Material "{mat.name}" uses a Vector Transform node in object space, and '
                    f'"{part.name}" is rotated or scaled unevenly. It can look different.'
                )


def adapt_material(mat: Material, name: str, part: Part, uv_rename: dict[str, str], color_name: str) -> None:
    """Make a cloned material look the same after its object is merged into another one. name = the original's.

    Merging changes what some nodes return: UV maps get one common name, and
    Generated / Object coordinates would be measured on the merged object.
    """
    for tree in all_trees(mat.node_tree):
        links = tree.links

        def attribute(name: str, tree: NodeTree = tree) -> NodeSocket:
            node = new_node(tree, bpy.types.ShaderNodeAttribute)
            node.attribute_name = name
            return output_of(node, "Vector")

        def replace(output: NodeSocket, new_output: NodeSocket, tree: NodeTree = tree) -> None:
            for link in links_of(output):
                tree.links.new(new_output, must(link.to_socket))

        for node in list(tree.nodes):
            if isinstance(node, USES_UV_MAP) and node.uv_map:
                if node.uv_map not in uv_rename:
                    report.warn(
                        f'Material "{name}" uses a UV map called "{node.uv_map}", but "{part.name}" does not have it.'
                    )
                node.uv_map = uv_rename.get(node.uv_map, "cb_missing")
            elif isinstance(node, bpy.types.ShaderNodeAttribute):
                node.attribute_name = uv_rename.get(node.attribute_name, node.attribute_name)
                if node.attribute_type != "GEOMETRY":
                    report.warn(
                        f'Material "{name}" reads the object property '
                        f'"{node.attribute_name}", which is lost when objects are merged.'
                    )
            elif isinstance(node, bpy.types.ShaderNodeVertexColor) and not node.layer_name:
                node.layer_name = color_name
            elif isinstance(node, bpy.types.ShaderNodeTexCoord):
                if output_of(node, "Generated").is_linked:
                    replace(output_of(node, "Generated"), attribute(ATTR_GENERATED))
                if output_of(node, "Object").is_linked and node.object is None:
                    replace(output_of(node, "Object"), attribute(ATTR_OBJECT))
                if output_of(node, "Normal").is_linked:
                    replace(output_of(node, "Normal"), attribute(ATTR_NORMAL))
            elif node.type in GENERATED_BY_DEFAULT:
                vector = by_name(must(node.inputs), "Vector")  # missing when the texture is 1D
                if vector and vector.enabled and not vector.is_linked:
                    links.new(attribute(ATTR_GENERATED), vector)
            elif isinstance(node, DISPLACEMENTS) and node.space == "OBJECT":
                # The height follows the object's scale, and merging resets that scale to 1.
                factor = abs(part.matrix.determinant()) ** (1 / 3)
                scale = input_of(node, "Scale")
                if scale.is_linked:
                    multiply = new_node(tree, bpy.types.ShaderNodeMath)
                    multiply.operation = "MULTIPLY"
                    set_default(input_of(multiply, 1), factor)
                    links.new(must(links_of(scale)[0].from_socket), input_of(multiply, 0))
                    links.new(output_of(multiply, 0), scale)
                else:
                    cast(bpy.types.NodeSocketFloat, scale).default_value *= factor
            elif isinstance(node, bpy.types.ShaderNodeObjectInfo):
                for output in must(node.outputs):
                    if not output.is_linked:
                        continue
                    if output.name == "Location":
                        value = list(cast(Iterable[float], part.matrix.translation))
                    elif output.name == "Color":
                        value = part.color[:3]
                    elif output.name == "Alpha":
                        value = [part.color[3]] * 3
                    elif output.name == "Object Index":
                        value = [part.pass_index] * 3
                    elif output.name == "Material Index":
                        value = [mat.pass_index] * 3
                    else:
                        report.warn(
                            f'Material "{name}" uses Object Info > {output.name}, which '
                            "cannot be kept. The colours of those parts may change."
                        )
                        continue
                    constant = new_node(tree, bpy.types.ShaderNodeCombineXYZ)
                    for socket, number in zip(must(constant.inputs), value):
                        set_default(socket, number)
                    replace(output, output_of(constant, 0))


type MaterialKey = tuple[Material | None, tuple[tuple[str, str], ...], str, str]


@dataclass
class Caches:
    """The clones made so far, so that something used by several objects is cloned once."""

    materials: dict[MaterialKey, Material] = field(default_factory=dict)
    images: dict[Image, Image] = field(default_factory=dict)


def clone_material(
    mat: Material | None, part: Part, uv_rename: dict[str, str], color_name: str, caches: Caches
) -> Material:
    # These nodes give a different result on every object, so the clone cannot be shared.
    per_object = any(
        isinstance(n, (bpy.types.ShaderNodeObjectInfo, *DISPLACEMENTS))
        for t in all_trees(mat.node_tree if mat else None)
        for n in t.nodes
    )
    key = (mat, tuple(sorted(uv_rename.items())), color_name, f"{part.name} {part.matrix}" if per_object else "")
    if mat:
        check_look(mat, part)
    if key not in caches.materials:
        if mat is None:
            report.warn(f'"{part.name}" has faces without a material. They were baked plain grey.')
            copy = temp(bpy.data.materials.new("No material"))
        else:
            copy = temp(mat.copy())
            clone_tree_contents(tree_of(copy), caches.images, {})
            adapt_material(copy, mat.name, part, uv_rename, color_name)
        copy["source_name"] = mat.name if mat else "No material"
        caches.materials[key] = copy
    return caches.materials[key]
