# =============================================================================
#  COLLECTION BAKE
#  Joins every mesh of a collection into one object with one material and one
#  set of baked textures. The original collection is never modified.
#
#  HOW TO USE
#    1. Save your .blend (so the textures have a folder to go to).
#    2. Click the collection in the Outliner.
#    3. Scripting workspace > Open this file > Run Script (the play button).
#    4. Blender freezes while it bakes. That is normal.
#
#  You get a new collection, object, mesh and material, all named
#  <Collection>_baked, plus a text called <Collection>_baked_report (in the Text
#  Editor) that lists what was baked, what was not, and any warnings.
#
#  Made for Blender 5.2 or newer.
# =============================================================================

from typing import Literal

# ---- What to bake -----------------------------------------------------------
SOURCE_COLLECTION: str = ""             # "" = the collection you clicked in the Outliner, or type a name
SUFFIX: str = "_baked"                  # added to the collection name
INCLUDE_CHILD_COLLECTIONS: bool = True
INCLUDE_HIDDEN: bool = True             # False = skip objects that are hidden (eye, monitor or camera off)
# "STOP" = do nothing, "REPLACE" = delete the previous result and redo it
IF_RESULT_EXISTS: Literal["STOP", "REPLACE"] = "STOP"

# ---- Textures ---------------------------------------------------------------
TEXTURE_SIZE: int = 2048                # 1024, 2048, 4096...
# Colour bled around each island, in pixels. "AUTO" = match the UV padding (32 px at 2048)
BAKE_PADDING_PX: int | Literal["AUTO"] = "AUTO"
BAKE_PADDING_TYPE: Literal["EXTEND", "ADJACENT_FACES"] = "EXTEND"
SAMPLES: int = 16                       # more = smoother edges between colours, slower
FILE_FORMAT: Literal["PNG", "TARGA", "TIFF"] = "PNG"
BIT_DEPTH: Literal[8, 16] = 8           # 16 = smoother gradients, bigger files, PNG and TIFF only
BIT_DEPTH_PER_MAP: dict[str, Literal[8, 16]] = {}   # exceptions, for example {"Normal": 16}
OUTPUT_FOLDER: str = "//baked_textures"   # "//" = next to the .blend. Same-named files are overwritten
PACK_INTO_BLEND: bool = False           # True = also store the textures inside the .blend
# "OPENGL" = Blender, Unity, Godot. "DIRECTX" = Unreal
NORMAL_FORMAT: Literal["OPENGL", "DIRECTX"] = "OPENGL"

# ---- Which maps -------------------------------------------------------------
# A map is baked when at least one material has a texture on that input, or when
# the materials use different flat values. If they all share one flat value, that
# value is simply typed into the new material.
# Names are the Principled BSDF inputs: "Base Color", "Metallic", "Roughness",
# "Normal", "Alpha", "Specular IOR Level"... plus "Emission" (colour x strength).
ALWAYS_BAKE: list[str] = ["Base Color"]   # bake these even if they are one flat value
# Never bake these. The value of the biggest material is used.
# For a game engine you may want ["IOR", "Specular IOR Level"]
NEVER_BAKE: list[str] = []
# End of the file name. Anything not listed = the name without spaces
TEXTURE_NAMES: dict[str, str] = {
    "Base Color": "BaseColor",
    "Specular IOR Level": "Specular",
}

# ---- UVs --------------------------------------------------------------------
# Free border around each island, as a FRACTION of the texture:
# 0.016 = 1.6 % = 32 px at 2048, so 64 px between two islands
UV_PADDING: float = 0.016
# With very many small islands the padding eats the whole texture. If the islands
# fill less than this (35 %), the padding is halved until they fit better.
# 0 = never change UV_PADDING
MIN_UV_FILL: float = 0.35
ORIGINAL_UV_NAME: str = "UVMap"         # first UV map: the original UVs
BAKED_UV_NAME: str = "BakeUv"           # second UV map: the repacked UVs
KEEP_ORIGINAL_UV: bool = True           # False = only the baked UV map stays (better for game engines)
# "REPACK" = keep your islands, "SMART" = throw them away and unwrap again
UV_METHOD: Literal["REPACK", "SMART"] = "REPACK"
# True = same texel density everywhere: a big body gets a lot of UV space, small
# sandals get little. False = keep the proportions of the old UVs
EVEN_DETAIL: bool = True
# Meshes that deserve more (or less) detail than the rest, for example
# {"Head": 2, "Sandal*": 1.5, "Sole": 0.5}
# 2 = twice as sharp, which costs 4x the UV space, so the rest gets less.
# Use the object names; * stands for any text
DETAIL_BOOST: dict[str, float] = {}
ROTATE_ISLANDS: bool = True
# "CONCAVE" = tightest, "CONVEX" = faster, "AABB" = fastest
PACK_SHAPE: Literal["CONCAVE", "CONVEX", "AABB"] = "CONCAVE"
SMART_UV_ANGLE: float = 66.0            # degrees. For "SMART" and for parts that have no usable UVs
FIX_OVERLAPS: bool = True               # separate mirrored / stacked UVs, which cannot be baked

# ---- Meshes -----------------------------------------------------------------
APPLY_MODIFIERS: bool = True            # as seen in the viewport. False = modifiers are dropped
KEEP_SHAPE_KEYS: bool = True            # False = the current shape is frozen in
KEEP_ARMATURE: bool = True              # connect the result to the same armature
HIDE_ORIGINALS: bool = True             # hide the original collection, it sits in the same place

# =============================================================================
#  Nothing to change below this line
# =============================================================================

import os
import time
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field
from fnmatch import fnmatchcase
from math import radians
from typing import Any, Final, TypeIs, cast, overload

import bpy
import numpy as np
from bpy.types import (Collection, Context, Image, LayerCollection, Material, Mesh,
                       MeshUVLoopLayer, Node, NodeLink, NodeSocket, NodeTree, Object, ShaderNodeGroup,
                       ShaderNodeTree, Window)
from mathutils import Matrix
from numpy.typing import NDArray

TAG_TEMP = "collection_bake_temp"      # working data, deleted at the end
TAG_RESULT = "collection_bake_result"  # finished data, deleted by "REPLACE"
ATTR_GENERATED = "cb_generated"
ATTR_OBJECT = "cb_object"
ATTR_BOOST = "cb_boost"
GEOMETRY_NORMAL: Final = "geometry normal"   # value of a Normal input with nothing plugged in

# What a material sends to one map. Flat = the same everywhere, NodeSocket = textured.
type Color = tuple[float, ...]         # red, green, blue
type Flat = float | Color | Literal["geometry normal"]
type Value = Flat | NodeSocket
type Groups = tuple[ShaderNodeGroup, ...]   # the node groups we are currently inside of
type Kind = Literal["color", "number", "vector", "normal", "switch"]

type Floats = NDArray[np.floating]
type Bools = NDArray[np.bool_]

EXTENSIONS = {"PNG": ".png", "TARGA": ".tga", "TIFF": ".tif"}
DATA_LISTS = ("objects", "meshes", "materials", "node_groups", "images", "shape_keys")

# An input only matters when the input it belongs to is in use.
DEPENDS_ON = {
    "Coat Roughness": "Coat Weight", "Coat IOR": "Coat Weight", "Coat Tint": "Coat Weight",
    "Coat Normal": "Coat Weight",
    "Sheen Roughness": "Sheen Weight", "Sheen Tint": "Sheen Weight",
    "Subsurface Radius": "Subsurface Weight", "Subsurface Scale": "Subsurface Weight",
    "Subsurface IOR": "Subsurface Weight", "Subsurface Anisotropy": "Subsurface Weight",
    "Anisotropic Rotation": "Anisotropic", "Thin Film IOR": "Thin Film Thickness",
}
# What an unlit material (only an Emission shader) needs to look the same on a Principled BSDF.
UNLIT = {"Base Color": (0.0, 0.0, 0.0), "Specular IOR Level": 0.0,
         "Emission": (0.0, 0.0, 0.0), "Alpha": 1.0}
GENERATED_BY_DEFAULT = {"TEX_NOISE", "TEX_VORONOI", "TEX_WAVE", "TEX_MAGIC", "TEX_GRADIENT",
                        "TEX_CHECKER", "TEX_BRICK", "TEX_GABOR", "TEX_MUSGRAVE"}
USES_UV_MAP = (bpy.types.ShaderNodeUVMap, bpy.types.ShaderNodeNormalMap, bpy.types.ShaderNodeTangent)
DISPLACEMENTS = (bpy.types.ShaderNodeDisplacement, bpy.types.ShaderNodeVectorDisplacement)
SHADERS = {"BSDF_DIFFUSE", "BSDF_GLOSSY", "BSDF_ANISOTROPIC", "BSDF_GLASS", "BSDF_REFRACTION"}


class BakeError(Exception):
    """A problem the user can fix. Shown without a traceback."""


@dataclass
class Report:
    lines: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    def add(self, text: str = "") -> None:
        print("[Collection Bake]", text)
        self.lines.append(text)

    def warn(self, text: str) -> None:
        if text not in self.warnings:
            print("[Collection Bake] WARNING:", text)
            self.warnings.append(text)

    def text(self) -> str:
        out = list(self.lines)
        out += ["", "WARNINGS" if self.warnings else "No warnings."]
        return "\n".join(out + ["  - " + w for w in self.warnings]) + "\n"


report = Report()


# ---------------------------------------------------------------- small helpers

def must[T](value: T | None) -> T:
    """For things Blender could leave empty, but that are always there at this point."""
    assert value is not None
    return value


def mesh_of(ob: Object) -> Mesh:
    assert isinstance(ob.data, Mesh)
    return ob.data


def tree_of(mat: Material) -> NodeTree:
    return must(mat.node_tree)


def new_node[N: Node](tree: NodeTree, kind: type[N]) -> N:
    return cast(Any, tree.nodes.new(kind.__name__))


def input_of(node: Node, key: str | int) -> NodeSocket:
    return node.inputs[key]


def output_of(node: Node, key: str | int) -> NodeSocket:
    return node.outputs[key]


def links_of(socket: NodeSocket) -> list[NodeLink]:
    return list(must(socket.links))


def get_default(socket: NodeSocket) -> Any:
    return cast(Any, socket).default_value


def set_default(socket: NodeSocket, value: Any) -> None:
    cast(Any, socket).default_value = value


def temp[T: bpy.types.ID](id_block: T) -> T:
    id_block[TAG_TEMP] = True
    return id_block


def delete_tagged(tag: str, value: bool | str = True) -> None:
    for list_name in DATA_LISTS:
        data = getattr(bpy.data, list_name)
        if hasattr(data, "remove"):
            for item in [i for i in data if i.library is None and i.get(tag) == value]:
                data.remove(item)


@overload
def read(collection: Any, prop: str, width: int = 1) -> NDArray[np.float32]: ...
@overload
def read[T: np.generic](collection: Any, prop: str, width: int = 1, *, dtype: type[T]) -> NDArray[T]: ...


def read(collection: Any, prop: str, width: int = 1, dtype: type[np.generic] = np.float32) -> NDArray[Any]:
    """Copy one property of every item (vertices, faces, UVs...) into a numpy array."""
    values = np.empty(len(collection) * width, dtype=dtype)
    collection.foreach_get(prop, values)
    return values.reshape(-1, width) if width > 1 else values


def write(collection: Any, prop: str, values: NDArray[Any]) -> None:
    """The opposite of read()."""
    collection.foreach_set(prop, values.ravel())


def get_pixels(image: Image) -> NDArray[np.float32]:
    pixels: Any = image.pixels
    values = np.empty(len(pixels), dtype=np.float32)
    pixels.foreach_get(values)
    return values


def layer_collection_of(collection: Collection, root: LayerCollection) -> LayerCollection | None:
    if root.collection == collection:
        return root
    for child in root.children:
        found = layer_collection_of(collection, child)
        if found:
            return found
    return None


def check_settings() -> None:
    def one_of(name: str, allowed: Sequence[str]) -> None:
        if globals()[name] not in allowed:
            raise BakeError(f"{name} must be one of: {', '.join(map(str, allowed))}")
    if bpy.app.version < (5, 2, 0):
        raise BakeError("This script needs Blender 5.2 or newer.")
    one_of("IF_RESULT_EXISTS", ("STOP", "REPLACE"))
    one_of("BAKE_PADDING_TYPE", ("EXTEND", "ADJACENT_FACES"))
    one_of("FILE_FORMAT", tuple(EXTENSIONS))
    if not {BIT_DEPTH, *BIT_DEPTH_PER_MAP.values()} <= {8, 16}:
        raise BakeError("BIT_DEPTH and BIT_DEPTH_PER_MAP can only be 8 or 16.")
    one_of("NORMAL_FORMAT", ("OPENGL", "DIRECTX"))
    one_of("UV_METHOD", ("REPACK", "SMART"))
    one_of("PACK_SHAPE", ("CONCAVE", "CONVEX", "AABB"))
    if FILE_FORMAT == "TARGA" and 16 in {BIT_DEPTH, *BIT_DEPTH_PER_MAP.values()}:
        raise BakeError("TARGA files cannot be 16 bit. Use PNG or TIFF, or BIT_DEPTH = 8.")
    if not 0 <= UV_PADDING < 0.2:
        raise BakeError("UV_PADDING is a fraction of the texture: 0.016 means 1.6 %.")
    if any(not 0.05 <= boost <= 20 for boost in DETAIL_BOOST.values()):
        raise BakeError("The numbers in DETAIL_BOOST must be between 0.05 and 20. 1 = normal.")
    if ORIGINAL_UV_NAME == BAKED_UV_NAME:
        raise BakeError("ORIGINAL_UV_NAME and BAKED_UV_NAME must be different.")
    if not SUFFIX:
        raise BakeError("SUFFIX cannot be empty.")
    # A dropdown on the Principled BSDF hides some inputs, so look at all of them here.
    mat = temp(bpy.data.materials.new("cb_check"))
    shader = next(n for n in tree_of(mat).nodes if n.type == "BSDF_PRINCIPLED")
    names = [s.name for s in shader.inputs if s.name not in
             {"Weight", "Tangent", "Emission Color", "Emission Strength"}] + ["Emission"]
    bpy.data.materials.remove(mat)
    unknown = [n for n in [*ALWAYS_BAKE, *NEVER_BAKE, *TEXTURE_NAMES, *BIT_DEPTH_PER_MAP]
               if n not in names]
    if unknown:
        half = len(names) // 2
        raise BakeError(f"Unknown map: {', '.join(unknown)}. The names are:\n"
                        f"{', '.join(names[:half])},\n{', '.join(names[half:])}")


def padding_px(uv_padding: float) -> int:
    return int(uv_padding * TEXTURE_SIZE) if BAKE_PADDING_PX == "AUTO" else int(BAKE_PADDING_PX)


# -------------------------------------------------------------- 1. find the meshes

def find_source(context: Context) -> Collection:
    view_layer = must(context.view_layer)
    if SOURCE_COLLECTION:
        source = bpy.data.collections.get(SOURCE_COLLECTION)
        if source is None:
            raise BakeError(f'There is no collection called "{SOURCE_COLLECTION}".')
    else:
        source = must(must(view_layer.active_layer_collection).collection)
        if source == must(context.scene).collection:
            raise BakeError("Click a collection in the Outliner first, then run the script again.\n"
                            "If that collection is hidden, click its eye icon first.")
    if source.get(TAG_RESULT):            # a baked result is selected: use the collection it came from
        original = bpy.data.collections.get(source[TAG_RESULT])
        if original is None:
            raise BakeError(f'"{source.name}" is already a baked result, and its original collection '
                            f'"{source[TAG_RESULT]}" is gone.')
        source = original
    if layer_collection_of(source, must(view_layer.layer_collection)) is None:
        raise BakeError(f'"{source.name}" is not in the current scene.')
    return source


def find_meshes(source: Collection) -> list[Object]:
    objects = source.all_objects if INCLUDE_CHILD_COLLECTIONS else source.objects
    meshes: list[Object] = []
    skipped: list[str] = []
    for ob in objects:
        hidden = ob.hide_render or ob.hide_viewport or ob.hide_get()
        if ob.type != "MESH":
            if ob.type in {"CURVE", "SURFACE", "FONT", "META", "CURVES"}:
                report.warn(f'"{ob.name}" is not a mesh and was left out. '
                            "Convert it to a mesh first if you want it included.")
        elif hidden and not INCLUDE_HIDDEN:
            skipped.append(ob.name)
        else:
            meshes.append(ob)
            if hidden:
                report.warn(f'"{ob.name}" is hidden, but it was included (INCLUDE_HIDDEN is True).')
    if skipped:
        report.add("Skipped because hidden: " + ", ".join(skipped))
    if not meshes:
        raise BakeError(f'There are no meshes to bake in "{source.name}".')
    return meshes


def detail_boost(name: str) -> float:
    """The DETAIL_BOOST of an object. An exact name wins over a pattern with *."""
    if name in DETAIL_BOOST:
        return DETAIL_BOOST[name]
    return next((boost for pattern, boost in DETAIL_BOOST.items() if fnmatchcase(name, pattern)), 1.0)


def check_boost_names(meshes: list[Object]) -> None:
    names = [ob.name for ob in meshes]
    for pattern in DETAIL_BOOST:
        if pattern not in names and not any(fnmatchcase(name, pattern) for name in names):
            shown = ", ".join(names[:12]) + ("..." if len(names) > 12 else "")
            raise BakeError(f'DETAIL_BOOST: no mesh is called "{pattern}". The meshes are:\n{shown}')


# ------------------------------------------------------- 2. clone meshes and materials

def clone_image(image: Image | None, cache: dict[Image, Image]) -> Image | None:
    if image is None:
        return None
    if image not in cache:
        if image.is_dirty and image.source not in {"FILE", "GENERATED"}:
            cache[image] = image          # only ever read, so sharing it is safe
        else:
            copy = temp(image.copy())
            if image.is_dirty:
                # Image.copy() loses pixels that were painted or baked but never saved.
                pixels = get_pixels(image)
                if len(get_pixels(copy)) == len(pixels):
                    cast(Any, copy.pixels).foreach_set(pixels)
                    copy.update()
                else:
                    copy = image
            cache[image] = copy
        if image.source in {"FILE", "TILED"} and not image.packed_file and not image.has_data:
            get_pixels(image)             # makes Blender try to load it
            if not image.has_data and image.source == "FILE":
                report.warn(f'The file of texture "{image.name}" is missing, so it will bake pink.')
    return cache[image]


def clone_tree_contents(tree: NodeTree, images: dict[Image, Image],
                        groups: dict[ShaderNodeTree, ShaderNodeTree]) -> None:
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


def all_trees(tree: NodeTree | None, seen: list[NodeTree] | None = None) -> list[NodeTree]:
    seen = [] if seen is None else seen
    if tree and tree not in seen:
        seen.append(tree)
        for node in tree.nodes:
            if isinstance(node, ShaderNodeGroup):
                all_trees(node.node_tree, seen)
    return seen


def uv_names_used(mat: Material | None) -> set[str]:
    names: set[str] = set()
    for tree in all_trees(mat.node_tree if mat else None):
        for node in tree.nodes:
            if isinstance(node, USES_UV_MAP):
                names.add(node.uv_map)
            elif isinstance(node, bpy.types.ShaderNodeAttribute):
                names.add(node.attribute_name)
    return names


def adapt_material(mat: Material, ob: Object, uv_rename: dict[str, str], color_name: str) -> None:
    """Make a cloned material look the same after its object is merged into another one.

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
                    report.warn(f'Material "{mat.name}" uses a UV map called "{node.uv_map}", '
                                f'but "{ob.name}" does not have it.')
                node.uv_map = uv_rename.get(node.uv_map, "cb_missing")
                if isinstance(node, bpy.types.ShaderNodeNormalMap) \
                        and node.space in {"OBJECT", "BLENDER_OBJECT"}:
                    report.warn(f'Material "{mat.name}" uses an object-space normal map. It is only '
                                "right if the object was not rotated.")
            elif isinstance(node, bpy.types.ShaderNodeAttribute):
                node.attribute_name = uv_rename.get(node.attribute_name, node.attribute_name)
                if node.attribute_type != "GEOMETRY":
                    report.warn(f'Material "{mat.name}" reads the object property '
                                f'"{node.attribute_name}", which is lost when objects are merged.')
            elif isinstance(node, bpy.types.ShaderNodeVertexColor) and not node.layer_name:
                node.layer_name = color_name
            elif isinstance(node, bpy.types.ShaderNodeTexCoord):
                if output_of(node, "Generated").is_linked:
                    replace(output_of(node, "Generated"), attribute(ATTR_GENERATED))
                if output_of(node, "Object").is_linked and node.object is None:
                    replace(output_of(node, "Object"), attribute(ATTR_OBJECT))
            elif node.type in GENERATED_BY_DEFAULT:
                vector = must(node.inputs).get("Vector")   # missing when the texture is 1D
                if vector and vector.enabled and not vector.is_linked:
                    links.new(attribute(ATTR_GENERATED), vector)
            elif isinstance(node, DISPLACEMENTS) and node.space == "OBJECT":
                # The height follows the object's scale, and merging resets that scale to 1.
                factor = abs(ob.matrix_world.determinant()) ** (1 / 3)
                scale = input_of(node, "Scale")
                if scale.is_linked:
                    multiply = new_node(tree, bpy.types.ShaderNodeMath)
                    multiply.operation = "MULTIPLY"
                    set_default(input_of(multiply, 1), factor)
                    links.new(must(links_of(scale)[0].from_socket), input_of(multiply, 0))
                    links.new(output_of(multiply, 0), scale)
                else:
                    set_default(scale, get_default(scale) * factor)
            elif isinstance(node, bpy.types.ShaderNodeObjectInfo):
                color = list(cast(Any, ob.color))
                for output in must(node.outputs):
                    if not output.is_linked:
                        continue
                    if output.name == "Location":
                        value = list(cast(Any, ob.matrix_world.translation))
                    elif output.name == "Color":
                        value = color[:3]
                    elif output.name == "Alpha":
                        value = [color[3]] * 3
                    elif output.name == "Object Index":
                        value = [ob.pass_index] * 3
                    elif output.name == "Material Index":
                        value = [mat.pass_index] * 3
                    else:
                        report.warn(f'Material "{mat.name}" uses Object Info > {output.name}, which '
                                    "cannot be kept. The colours of those parts may change.")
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


def clone_material(mat: Material | None, ob: Object, uv_rename: dict[str, str], color_name: str,
                   caches: Caches) -> Material:
    # These nodes give a different result on every object, so the clone cannot be shared.
    per_object = any(isinstance(n, (bpy.types.ShaderNodeObjectInfo, *DISPLACEMENTS))
                     for t in all_trees(mat.node_tree if mat else None) for n in t.nodes)
    key = (mat, tuple(sorted(uv_rename.items())), color_name, ob.name if per_object else "")
    if key not in caches.materials:
        if mat is None:
            report.warn(f'"{ob.name}" has faces without a material. They were baked plain grey.')
            copy = temp(bpy.data.materials.new("No material"))
        else:
            copy = temp(mat.copy())
            clone_tree_contents(tree_of(copy), caches.images, {})
            adapt_material(copy, ob, uv_rename, color_name)
        copy["source_name"] = mat.name if mat else "No material"
        caches.materials[key] = copy
    return caches.materials[key]


def evaluated_mesh(context: Context, ob: Object) -> Mesh:
    must(context.view_layer).update()
    depsgraph = context.evaluated_depsgraph_get()
    return temp(bpy.data.meshes.new_from_object(
        ob.evaluated_get(depsgraph), preserve_all_data_layers=True, depsgraph=depsgraph))


@dataclass
class Shape:
    """A shape key after the modifiers: its mesh, and the settings to put back."""
    mesh: Mesh
    name: str
    relative_to: str
    settings: dict[str, Any]


def apply_modifiers(context: Context, ob: Object) -> None:
    """Apply modifiers (and keep shape keys when possible)."""
    keys = mesh_of(ob).shape_keys
    has_modifiers = any(m.show_viewport for m in ob.modifiers)
    if keys and KEEP_SHAPE_KEYS:
        if keys.animation_data:
            report.warn(f'The shape keys of "{ob.name}" are animated or driven. The shapes are kept, '
                        "but the animation and drivers may need to be added again.")
        if not has_modifiers:
            ob.modifiers.clear()
            return
        # Look at one key at a time through the modifiers, then rebuild the keys on the result.
        pinned, active = ob.show_only_shape_key, ob.active_shape_key_index
        ob.show_only_shape_key = True
        shapes: list[Shape] = []
        for index, key in enumerate(keys.key_blocks):
            ob.active_shape_key_index = index
            muted, key.mute = key.mute, False
            mesh = evaluated_mesh(context, ob)
            key.mute = muted
            shapes.append(Shape(mesh, key.name, must(key.relative_key).name, dict(
                value=key.value, slider_min=key.slider_min, slider_max=key.slider_max, mute=muted,
                vertex_group=key.vertex_group)))
        ob.show_only_shape_key, ob.active_shape_key_index = pinned, active
        coordinates = [read(shape.mesh.vertices, "co", 3) for shape in shapes]
        ob.modifiers.clear()
        ob.data = shapes[0].mesh
        new_keys: dict[str, bpy.types.ShapeKey] = {}
        for shape, co in zip(shapes, coordinates):
            if len(co) != len(coordinates[0]):
                report.warn(f'Shape key "{shape.name}" of "{ob.name}" was lost: a modifier gives '
                            "it a different number of vertices.")
                continue
            key = ob.shape_key_add(name=shape.name, from_mix=False)
            write(key.data, "co", co)
            for name, value in shape.settings.items():
                setattr(key, name, value)
            new_keys[shape.name] = key
        for shape in shapes:
            if shape.name in new_keys and shape.relative_to in new_keys:
                new_keys[shape.name].relative_key = new_keys[shape.relative_to]
        for shape in shapes[1:]:
            bpy.data.meshes.remove(shape.mesh)
    elif keys or has_modifiers:
        mesh = evaluated_mesh(context, ob)
        ob.modifiers.clear()
        ob.data = mesh
    else:
        ob.modifiers.clear()


def apply_transform(ob: Object, matrix: Matrix) -> None:
    """Move the object's transform into its mesh, keeping custom normals right."""
    mesh = mesh_of(ob)
    normals: Floats | None = None
    before: NDArray[np.intp] | None = None
    corner_face = np.repeat(np.arange(len(mesh.polygons)),
                            read(mesh.polygons, "loop_total", dtype=np.int32))

    def corner_order() -> NDArray[np.intp]:
        vertex = read(mesh.loops, "vertex_index", dtype=np.int32)
        return np.lexsort((vertex, corner_face))

    if mesh.has_custom_normals:
        before = corner_order()
        to_world = np.array(matrix.to_3x3().inverted_safe().transposed())
        normals = read(mesh.corner_normals, "vector", 3) @ to_world.T
    mesh.transform(matrix, shape_keys=True)
    if matrix.determinant() < 0:
        mesh.flip_normals()               # a mirrored object would end up inside out
    if normals is not None and before is not None:
        ordered = np.empty_like(normals)
        ordered[corner_order()] = normals[before]
        ordered /= np.maximum(np.linalg.norm(ordered, axis=1, keepdims=True), 1e-12)
        mesh.normals_split_custom_set(ordered.tolist())
    ob.matrix_world.identity()
    ob.matrix_basis.identity()


def clone_object(context: Context, original: Object, collection: Collection, caches: Caches,
                 armatures: list[Object]) -> Object | None:
    matrix = original.matrix_world.copy()
    ob = temp(original.copy())
    ob.data = temp(mesh_of(original).copy())
    collection.objects.link(ob)
    ob.animation_data_clear()
    ob.constraints.clear()
    if original.parent_type == "BONE" and original.parent:
        report.warn(f'"{original.name}" is attached to the bone "{original.parent_bone}". After merging '
                    "it needs a vertex group with that name to follow the bone.")
    ob.parent = None
    ob.matrix_world = matrix
    ob.hide_viewport = ob.hide_render = False
    ob.hide_set(False)

    # A material can sit on the object instead of the mesh. Move them all to the mesh.
    slots = [slot.material for slot in ob.material_slots]
    for index, mat in enumerate(slots):
        ob.material_slots[index].link = "DATA"
        mesh_of(ob).materials[index] = mat

    for modifier in list(ob.modifiers):
        if isinstance(modifier, bpy.types.ArmatureModifier):
            # Keep the rest pose. The armature is added back at the end.
            if modifier.object and modifier.show_viewport and modifier.object not in armatures:
                armatures.append(modifier.object)
            ob.modifiers.remove(modifier)
        elif not APPLY_MODIFIERS:
            ob.modifiers.remove(modifier)

    texture_center = np.array(mesh_of(ob).texspace_location, dtype=np.float32)
    texture_size = np.array(mesh_of(ob).texspace_size, dtype=np.float32)
    apply_modifiers(context, ob)
    mesh = mesh_of(ob)
    if not len(mesh.polygons):
        report.warn(f'"{original.name}" has no faces and was left out.')
        bpy.data.objects.remove(ob)
        return None

    # Remember the coordinates procedural textures are using right now.
    position = read(mesh.vertices, "co", 3)
    if mesh.shape_keys:
        position = read(must(mesh.shape_keys.reference_key).data, "co", 3)
    texture_size[np.abs(texture_size) < 1e-9] = 1.0
    generated = (position - texture_center) / (2 * texture_size) + 0.5
    for name in (ATTR_OBJECT, ATTR_GENERATED, ATTR_BOOST):
        old = mesh.attributes.get(name)
        if old:
            mesh.attributes.remove(old)
    for name, values in ((ATTR_OBJECT, position), (ATTR_GENERATED, generated)):
        write(cast(Any, mesh.attributes.new(name, "FLOAT_VECTOR", "POINT")).data, "vector", values)
    write(cast(Any, mesh.attributes.new(ATTR_BOOST, "FLOAT", "FACE")).data, "value",
          np.full(len(mesh.polygons), detail_boost(original.name), dtype=np.float32))

    # Give the UV maps the same names on every object, so each face finds its own UVs after merging.
    layers = mesh.uv_layers
    main = next((l.name for l in layers if l.active_render), None)
    used = {name for mat in mesh.materials for name in uv_names_used(mat)}
    others = sorted(l.name for l in layers if l.name != main and l.name in used)
    uv_rename = {name: f"cb_uv_{i}" for i, name in enumerate(others, 2)}
    if main:
        uv_rename[main] = ORIGINAL_UV_NAME
    if len(others) + 2 > 8:
        raise BakeError(f'"{original.name}" uses too many UV maps (Blender allows 8).')
    coordinates = {new: read(layers[old].uv, "vector", 2) for old, new in uv_rename.items()}
    while layers:
        layers.remove(layers[0])
    for name in [ORIGINAL_UV_NAME] + [uv_rename[o] for o in others]:
        layer = must(layers.new(name=name, do_init=False))
        if name in coordinates:
            write(layer.uv, "vector", coordinates[name])

    color_name = mesh.color_attributes.default_color_name or ""
    if not mesh.materials:
        cast(Any, mesh.materials).append(None)
    all_slots: list[Material | None] = list(mesh.materials)
    for index, mat in enumerate(all_slots):
        used_index = read(mesh.polygons, "material_index", dtype=np.int32)
        if mat is None and not (used_index == index).any():
            continue
        if mat and mat.is_evaluated:
            mat = cast(Material, mat.original)
        mesh.materials[index] = clone_material(mat, original, uv_rename, color_name, caches)

    apply_transform(ob, matrix)
    return ob


# --------------------------------------------------------------------- 3. merge

def merge(context: Context, objects: list[Object]) -> Object:
    merged = objects[0]
    values = {key.name: key.value for ob in objects if (keys := mesh_of(ob).shape_keys)
              for key in keys.key_blocks}
    view_layer = must(context.view_layer)
    for ob in view_layer.objects:
        ob.select_set(ob in objects)
    view_layer.objects.active = merged
    if len(objects) > 1:
        bpy.ops.object.join()
    merged_keys = mesh_of(merged).shape_keys
    if merged_keys:
        for key in merged_keys.key_blocks:
            key.value = values.get(key.name, key.value)
    bpy.ops.object.material_slot_remove_unused()
    temp(mesh_of(merged))
    return merged


# ------------------------------------------------------------------------ 4. UVs

def uv_areas(mesh: Mesh, layer: MeshUVLoopLayer) -> Floats:
    """Signed UV area of every face. Negative = the face is flipped."""
    uv = read(layer.uv, "vector", 2).astype(np.float64)
    start = read(mesh.polygons, "loop_start", dtype=np.int32)
    total = read(mesh.polygons, "loop_total", dtype=np.int32)
    following = np.arange(len(uv)) + 1
    following[start + total - 1] = start
    cross = uv[:, 0] * uv[following, 1] - uv[following, 0] * uv[:, 1]
    return 0.5 * np.add.reduceat(cross, start)


class EditMode:
    """Edit Mode with only the given faces selected."""

    def __init__(self, mesh: Mesh, faces: Bools) -> None:
        self.mesh, self.faces = mesh, faces

    def __enter__(self) -> None:
        corner_faces = np.repeat(self.faces, read(self.mesh.polygons, "loop_total", dtype=np.int32))
        vertex = read(self.mesh.loops, "vertex_index", dtype=np.int32)
        edge = read(self.mesh.loops, "edge_index", dtype=np.int32)
        vertices = np.zeros(len(self.mesh.vertices), dtype=bool)
        edges = np.zeros(len(self.mesh.edges), dtype=bool)
        vertices[vertex[corner_faces]] = True
        edges[edge[corner_faces]] = True
        for item in (self.mesh.polygons, self.mesh.edges, self.mesh.vertices):
            write(item, "hide", np.zeros(len(item), dtype=bool))
        write(self.mesh.vertices, "select", vertices)
        write(self.mesh.edges, "select", edges)
        write(self.mesh.polygons, "select", self.faces)
        # UV tools leave their own selection on the mesh, which would win over this one.
        for name in (".uv_select_vert", ".uv_select_edge", ".uv_select_face"):
            if name in self.mesh.attributes:
                self.mesh.attributes.remove(self.mesh.attributes[name])
        bpy.ops.object.mode_set(mode="EDIT")

    def __exit__(self, *_: object) -> None:
        bpy.ops.object.mode_set(mode="OBJECT")


def smart_unwrap(mesh: Mesh, faces: Bools) -> None:
    with EditMode(mesh, faces):
        bpy.ops.uv.smart_project(angle_limit=radians(SMART_UV_ANGLE), island_margin=0.001,
                                 correct_aspect=False, scale_to_bounds=False)


def get_uv(mesh: Mesh) -> Floats:
    return read(mesh.uv_layers[BAKED_UV_NAME].uv, "vector", 2)


def set_uv(mesh: Mesh, uv: Floats) -> None:
    write(mesh.uv_layers[BAKED_UV_NAME].uv, "vector", uv)


def apply_boost(mesh: Mesh) -> None:
    """Make the islands of boosted meshes bigger (or smaller) than the others."""
    if DETAIL_BOOST:
        boost = read(cast(Any, mesh.attributes[ATTR_BOOST]).data, "value")
        corners = np.repeat(boost, read(mesh.polygons, "loop_total", dtype=np.int32))
        uv = get_uv(mesh) * corners[:, None]
        set_uv(mesh, uv / max(float(np.abs(uv).max()), 1e-9))


def pack(mesh: Mesh, everything: Bools, padding: float) -> float:
    """Pack the islands. Returns the padding, which is lowered when the islands do not fit."""
    # Start inside the 0-1 square, so the islands are not packed into another UDIM tile.
    start = get_uv(mesh)
    start -= start.min(axis=0)
    start /= max(float(start.max()), 1e-9)

    def attempt(margin: float) -> float:
        set_uv(mesh, start)
        if EVEN_DETAIL:
            with EditMode(mesh, everything):
                bpy.ops.uv.average_islands_scale()
            apply_boost(mesh)
        with EditMode(mesh, everything):
            bpy.ops.uv.pack_islands(udim_source="CLOSEST_UDIM", rotate=ROTATE_ISLANDS, scale=True,
                                    margin_method="FRACTION", margin=margin, shape_method=PACK_SHAPE)
        return float(np.abs(uv_areas(mesh, mesh.uv_layers[BAKED_UV_NAME])).sum())

    filled = attempt(padding)
    while filled < MIN_UV_FILL and padding * TEXTURE_SIZE >= 4:
        before = get_uv(mesh)
        more = attempt(padding / 2)
        if more < filled * 1.1:           # the padding is not the problem, the island shapes are
            set_uv(mesh, before)
            break
        filled, padding = more, padding / 2
    return padding


def find_overlaps(mesh: Mesh, everything: Bools) -> Bools:
    with EditMode(mesh, everything):
        bpy.ops.uv.select_overlap(extend=False)
    return read(mesh.polygons, "select", dtype=np.bool_)


def make_baked_uvs(mesh: Mesh) -> float:
    tolerance = 0.001                     # ignore overlaps smaller than 0.1 % of the layout
    source = mesh.uv_layers[ORIGINAL_UV_NAME]
    original = read(source.uv, "vector", 2)
    baked = mesh.uv_layers.new(name=BAKED_UV_NAME, do_init=False)
    if baked is None:
        raise BakeError("The merged mesh has more than 8 UV maps. Remove some from the originals.")
    set_uv(mesh, original)
    mesh.uv_layers.active = baked                        # the bake writes here
    mesh.uv_layers[ORIGINAL_UV_NAME].active_render = True  # the textures are read from here

    everything = np.ones(len(mesh.polygons), dtype=bool)
    surface = read(mesh.polygons, "area").astype(np.float64)
    if UV_METHOD == "SMART":
        unwrap = everything
    else:
        unwrap = (np.abs(uv_areas(mesh, baked)) < 1e-14) & (surface > 0)
        if surface[unwrap].sum() < tolerance * surface.sum():
            unwrap = ~everything
        elif unwrap.any():
            report.add(f"UVs: {unwrap.sum()} faces had no usable UVs and were unwrapped automatically")
    if unwrap.any():
        smart_unwrap(mesh, unwrap)
    if not EVEN_DETAIL:
        apply_boost(mesh)                 # only once. With EVEN_DETAIL, pack() starts fresh every time
    padding = pack(mesh, everything, UV_PADDING)

    def overlap_size(faces: Bools, areas: Floats) -> float:
        return float(areas[faces].sum() / max(areas.sum(), 1e-12))

    if FIX_OVERLAPS:
        overlap = find_overlaps(mesh, everything)
        signed = uv_areas(mesh, mesh.uv_layers[BAKED_UV_NAME])
        flipped = overlap & (signed < 0)
        if overlap_size(flipped, np.abs(signed)) > tolerance and (overlap & (signed > 0)).any():
            # Mirrored halves share their middle line, which makes them one folded island.
            # Moving the flipped half away cuts it loose, then both halves get their own place.
            uv = get_uv(mesh)
            uv[np.repeat(flipped, read(mesh.polygons, "loop_total", dtype=np.int32))] += (2.0, 0.0)
            set_uv(mesh, uv)
            padding = pack(mesh, everything, padding)
            report.add(f"UVs: {flipped.sum()} mirrored faces got their own space")
            overlap = find_overlaps(mesh, everything)
        if overlap_size(overlap, np.abs(uv_areas(mesh, mesh.uv_layers[BAKED_UV_NAME]))) > tolerance:
            smart_unwrap(mesh, overlap)
            padding = pack(mesh, everything, padding)
            report.add(f"UVs: {overlap.sum()} overlapping faces were unwrapped again")

    areas = np.abs(uv_areas(mesh, mesh.uv_layers[BAKED_UV_NAME]))
    remaining = overlap_size(find_overlaps(mesh, everything), areas)
    if remaining > tolerance:
        report.warn(f"{remaining:.1%} of the new UVs still overlap, so those areas may show wrong "
                    'textures. Try UV_METHOD = "SMART".')
    filled = areas.sum()
    report.add(f"UVs: the islands fill {filled:.0%} of the texture, "
               f"padding {padding * TEXTURE_SIZE:.0f} px around each island")
    if EVEN_DETAIL:
        boosts = read(cast(Any, mesh.attributes[ATTR_BOOST]).data, "value")
        detail = [f"{np.sqrt(areas[boosts == b].sum() / surface[boosts == b].sum()) * TEXTURE_SIZE:.0f}"
                  + (f" (boost {b:g})" if b != 1 else "")
                  for b in np.unique(boosts) if surface[boosts == b].sum() > 0]
        report.add("UVs: texture pixels per metre: " + ", ".join(detail))
    if padding < UV_PADDING:
        report.warn(f"There are too many small islands for UV_PADDING = {UV_PADDING}, so it was lowered "
                    f"to {padding:.4f} ({padding * TEXTURE_SIZE:.0f} px). A bigger TEXTURE_SIZE, or a "
                    "cleaner unwrap with fewer islands, leaves room for more.")
    elif filled < 0.3:
        report.warn(f"The islands fill only {filled:.0%} of the texture. Their shapes do not pack well.")
    return padding


# ------------------------------------------------------- 5. read the materials
#
# For each map, work out what value every material sends to it. The answer is a
# plain number / colour, a node socket (= textured), or None (= does not matter).

def is_socket(value: Value | None) -> TypeIs[NodeSocket]:
    return isinstance(value, bpy.types.NodeSocket)


def is_zero(value: Value | None) -> bool:
    if value is None or isinstance(value, str) or is_socket(value):
        return False
    return bool(np.abs(value).max() < 1e-6)


def same(a: Flat, b: Flat) -> bool:
    if isinstance(a, str) or isinstance(b, str):
        return a == b
    return np.shape(a) == np.shape(b) and bool(np.abs(np.subtract(a, b)).max() < 0.002)


def as_number(value: Flat) -> float:
    """A colour plugged into a number input becomes its brightness, as Blender does it."""
    assert not isinstance(value, str)
    return float(np.dot(value[:3], (0.2126, 0.7152, 0.0722))) if isinstance(value, tuple) else value


def as_color(value: Flat) -> Color:
    """A number plugged into a colour input becomes a grey."""
    assert not isinstance(value, str)
    return value if isinstance(value, tuple) else (value, value, value)


def scaled(value: Flat, factor: float) -> Flat:
    if isinstance(value, str):
        return value
    return tuple(float(v) * factor for v in value) if isinstance(value, tuple) else value * factor


class MaterialReader:
    def __init__(self, mat: Material) -> None:
        self.mat = mat
        self.name: str = mat["source_name"]
        self.tree = tree_of(mat)
        shader_tree = cast(bpy.types.ShaderNodeTree, self.tree)
        output = shader_tree.get_output_node("CYCLES") or shader_tree.get_output_node("ALL")
        if output is None:
            report.warn(f'Material "{self.name}" has no Material Output node. It was baked black.')
            output = new_node(self.tree, bpy.types.ShaderNodeOutputMaterial)
        self.output: Node = output
        self.cache: dict[str, Value | None] = {}
        self.exposed: dict[tuple[str, str, str], str] = {}
        surface = input_of(self.output, "Surface")
        self.surface = self.source(surface)
        displacement = self.source(input_of(self.output, "Displacement"))
        self.displacement = displacement
        if displacement and mat.displacement_method != "BUMP":
            mat.displacement_method = "BUMP"
            report.warn(f'Material "{self.name}" displaces the surface. That was baked into the normal '
                        "map instead, so the silhouette is smoother than the original.")
        if self.source(input_of(self.output, "Volume")):
            report.warn(f'Material "{self.name}" has a volume shader, which cannot be baked.')
        # Reused for every bake
        self.emission = new_node(self.tree, bpy.types.ShaderNodeEmission)
        self.diffuse = new_node(self.tree, bpy.types.ShaderNodeBsdfDiffuse)
        self.target = new_node(self.tree, bpy.types.ShaderNodeTexImage)

    @staticmethod
    def source(socket: NodeSocket | None) -> NodeSocket | None:
        link = next((l for l in links_of(socket) if not l.is_muted), None) if socket else None
        return link.from_socket if link else None

    # -- values

    def value(self, socket: NodeSocket, groups: Groups = ()) -> Value:
        """The constant or the socket that feeds an input."""
        is_normal = socket.type == "VECTOR" and "Normal" in socket.name

        def fit(value: Any) -> Flat:
            """Make a constant the kind of value this input works with."""
            flat = float(value) if isinstance(value, (float, int)) else tuple(float(v) for v in value)[:3]
            return as_color(flat) if socket.type in {"RGBA", "VECTOR"} else as_number(flat)

        came_from = self.source(socket)
        while came_from and must(came_from.node).type == "REROUTE":
            came_from = self.source(must(came_from.node).inputs[0])
        if came_from is None:
            return GEOMETRY_NORMAL if is_normal else fit(get_default(socket))
        node = must(came_from.node)
        if not node.mute and not is_normal:
            if node.type in {"VALUE", "RGB"}:
                return fit(get_default(came_from))
            if node.type == "GROUP_INPUT" and groups:
                outer = self.matching(groups[-1].inputs, came_from)
                if outer and self.source(outer) is None and not outer.hide_value:
                    value = self.value(outer, groups[:-1])
                    return value if is_socket(value) or isinstance(value, str) else fit(value)
        return came_from

    @staticmethod
    def matching(sockets: Iterable[NodeSocket], socket: NodeSocket) -> NodeSocket | None:
        return next((s for s in sockets if s.identifier == socket.identifier), None)

    @staticmethod
    def connect(tree: NodeTree, value: Value, socket: NodeSocket) -> None:
        if is_socket(value):
            tree.links.new(value, socket)
            return
        default = get_default(socket)
        if hasattr(default, "__len__"):
            color = as_color(value)
            set_default(socket, (*color, 1.0) if len(default) == 4 else color)
        else:
            set_default(socket, as_number(value))

    def vector_math(self, tree: NodeTree, operation: Literal["ADD", "SCALE"], a: Value,
                    b: Value) -> NodeSocket:
        node = new_node(tree, bpy.types.ShaderNodeVectorMath)
        node.operation = operation
        self.connect(tree, a, input_of(node, 0))
        self.connect(tree, b, input_of(node, "Scale") if operation == "SCALE" else input_of(node, 1))
        return output_of(node, "Vector")

    def mix(self, tree: NodeTree, a: Value | None, b: Value | None, factor: Value) -> Value | None:
        if a is None or b is None:
            return b if a is None else a
        if not is_socket(factor):
            factor = as_number(factor)
            if factor <= 0 or factor >= 1:
                return b if factor >= 1 else a
        if not is_socket(a) and not is_socket(b):
            if same(a, b):
                return a
            if not is_socket(factor) and not isinstance(a, str) and not isinstance(b, str):
                if isinstance(a, tuple) or isinstance(b, tuple):
                    return tuple(x * (1 - factor) + y * factor for x, y in zip(as_color(a), as_color(b)))
                return a * (1 - factor) + b * factor
        if isinstance(a, str) or isinstance(b, str):
            geometry = output_of(new_node(tree, bpy.types.ShaderNodeNewGeometry), "Normal")
            a = geometry if isinstance(a, str) else a
            b = geometry if isinstance(b, str) else b
        node = new_node(tree, bpy.types.ShaderNodeMix)
        node.data_type = "RGBA"
        sockets = {s.identifier: s for s in must(node.inputs)}
        self.connect(tree, factor, sockets["Factor_Float"])
        self.connect(tree, a, sockets["A_Color"])
        self.connect(tree, b, sockets["B_Color"])
        return next(s for s in must(node.outputs) if s.identifier == "Result_Color")

    # -- shaders

    def get(self, channel: str) -> Value | None:
        if channel not in self.cache:
            value: Value | None = None
            if self.surface:
                value = self.shader(self.tree, self.surface, channel, ())
            self.cache[channel] = UNLIT.get(channel) if value is None else value
            if channel in DEPENDS_ON and is_zero(self.get(DEPENDS_ON[channel])):
                self.cache[channel] = None
        return self.cache[channel]

    def shader(self, tree: NodeTree, output: NodeSocket, channel: str, groups: Groups) -> Value | None:
        """Follow the shader that comes out of `output` and find its value for one channel."""
        node = must(output.node)

        def follow(socket: NodeSocket | None) -> Value | None:
            came_from = self.source(socket)
            return self.shader(tree, came_from, channel, groups) if came_from else None

        def value(name: str) -> Value:
            return self.value(input_of(node, name), groups)

        if node.type == "REROUTE":
            return follow(input_of(node, 0))
        if node.mute:
            inside = next((l for l in node.internal_links if l.to_socket == output), None)
            return follow(inside.from_socket) if inside else None

        if node.type == "BSDF_PRINCIPLED":
            if channel == "Emission":
                return self.times(tree, value("Emission Color"), value("Emission Strength"))
            return value(channel) if channel in node.inputs else None

        if node.type == "MIX_SHADER":
            return self.mix(tree, follow(input_of(node, 1)), follow(input_of(node, 2)),
                            self.value(input_of(node, 0), groups))

        if node.type == "ADD_SHADER":
            a, b = follow(input_of(node, 0)), follow(input_of(node, 1))
            if channel == "Emission" and a is not None and b is not None:
                if is_zero(a) or is_zero(b):
                    return b if is_zero(a) else a
                if not is_socket(a) and not is_socket(b):
                    return tuple(x + y for x, y in zip(as_color(a), as_color(b)))
                return self.vector_math(tree, "ADD", a, b)
            if channel == "Base Color" and a is not None and b is not None:
                report.warn(f'Material "{self.name}" adds two shaders together. Only the first one was '
                            "used for the colour.")
            return b if a is None else a

        if node.type == "EMISSION":
            return self.times(tree, value("Color"), value("Strength")) if channel == "Emission" else None

        if node.type == "BSDF_TRANSPARENT":
            return 0.0 if channel == "Alpha" else None

        if isinstance(node, ShaderNodeGroup) and node.node_tree:
            inner = node.node_tree
            end = next((n for n in inner.nodes
                        if isinstance(n, bpy.types.NodeGroupOutput) and n.is_active_output), None)
            came_from = self.source(self.matching(end.inputs, output)) if end else None
            if came_from is None:
                return None
            found = self.shader(inner, came_from, channel, groups + (node,))
            return self.expose(node, must(end), found) if is_socket(found) else found

        # Any other shader: use what it has in common with the Principled BSDF.
        if node.type not in SHADERS:
            report.warn(f'Material "{self.name}" uses a "{node.bl_label}" node, which has no exact match '
                        "in one baked material. Check how that part looks.")
        if channel in {"Emission", "Alpha"}:
            return UNLIT[channel]
        if channel == "Base Color":
            return value("Color") if "Color" in node.inputs else (0.8, 0.8, 0.8)
        if channel == "Normal":
            return value("Normal") if "Normal" in node.inputs else GEOMETRY_NORMAL
        if channel == "Metallic":
            return 1.0 if node.type in {"BSDF_GLOSSY", "BSDF_ANISOTROPIC"} else 0.0
        if channel == "Transmission Weight":
            return 1.0 if node.type in {"BSDF_GLASS", "BSDF_REFRACTION"} else 0.0
        if channel == "Specular IOR Level":
            return 0.0 if node.type == "BSDF_DIFFUSE" else 0.5
        if channel == "Roughness" and node.type == "BSDF_DIFFUSE":
            return 1.0
        if channel in {"Roughness", "IOR"} and channel in node.inputs:
            return value(channel)
        return None

    def times(self, tree: NodeTree, color: Value, strength: Value) -> Value:
        if is_zero(color) or is_zero(strength):
            return (0.0, 0.0, 0.0)
        if not is_socket(strength):
            number = as_number(strength)
            if not is_socket(color):
                return tuple(c * number for c in as_color(color))
            if abs(number - 1) < 1e-6:
                return color
        return self.vector_math(tree, "SCALE", color, strength)

    def expose(self, group_node: ShaderNodeGroup, group_output: Node, socket: NodeSocket) -> NodeSocket:
        """Bring a value from inside a node group to the outside."""
        inner = must(group_node.node_tree)
        key = (inner.name, must(socket.node).name, socket.identifier)
        if key not in self.exposed:
            item = cast(Any, inner.interface).new_socket(
                f"cb_{len(self.exposed)}", in_out="OUTPUT", socket_type="NodeSocketVector")
            inside = next(s for s in group_output.inputs if s.identifier == item.identifier)
            inner.links.new(socket, inside)
            self.exposed[key] = item.identifier
        return next(s for s in group_node.outputs if s.identifier == self.exposed[key])

    # -- prepare one bake

    def show_value(self, channel: str, scale: float) -> None:
        for link in links_of(input_of(self.output, "Displacement")):
            self.tree.links.remove(link)
        value = self.get(channel)
        value = 0.0 if value is None else value
        if scale != 1.0:
            value = self.vector_math(self.tree, "SCALE", value, 1 / scale) if is_socket(value) \
                else scaled(value, 1 / scale)
        color = input_of(self.emission, "Color")
        for link in links_of(color):
            self.tree.links.remove(link)
        self.connect(self.tree, value, color)
        set_default(input_of(self.emission, "Strength"), 1.0)
        self.tree.links.new(output_of(self.emission, 0), input_of(self.output, "Surface"))

    def show_normal(self, channel: str) -> None:
        value = self.get(channel)
        normal = input_of(self.diffuse, "Normal")
        for link in links_of(normal):
            self.tree.links.remove(link)
        if is_socket(value):
            self.tree.links.new(value, normal)
        if self.displacement and channel == "Normal":
            self.tree.links.new(self.displacement, input_of(self.output, "Displacement"))
        self.tree.links.new(output_of(self.diffuse, 0), input_of(self.output, "Surface"))

    def aim_at(self, image: Image) -> None:
        self.target.image = image
        for node in self.tree.nodes:
            node.select = False
        self.target.select = True
        self.tree.nodes.active = self.target


@dataclass
class Channel:
    """One map: an input of the new material, and the image baked for it."""
    name: str
    kind: Kind
    limited: bool = True                  # the values stay between 0 and 1
    image: Image | None = None
    scale: float = 1.0                    # the image stores the values divided by this
    constant: Flat | None = None          # used when there is no image
    why: str = ""                         # why it is baked. Empty = it is not

    @property
    def is_normal(self) -> bool:
        return self.kind == "normal"


def shader_modes(readers: list[MaterialReader]) -> dict[str, str]:
    """The two Principled BSDF dropdowns, taken from the biggest material that has one."""
    for reader in readers:
        for tree in all_trees(reader.tree):
            for node in tree.nodes:
                if isinstance(node, bpy.types.ShaderNodeBsdfPrincipled):
                    return {"distribution": node.distribution, "subsurface_method": node.subsurface_method}
    return {}


def new_principled(tree: NodeTree, modes: dict[str, str]) -> bpy.types.ShaderNodeBsdfPrincipled:
    shader = new_node(tree, bpy.types.ShaderNodeBsdfPrincipled)
    for name, value in modes.items():
        setattr(shader, name, value)
    return shader


def list_channels(modes: dict[str, str]) -> list[Channel]:
    """Every Principled BSDF input of this Blender version, most important first."""
    mat = temp(bpy.data.materials.new("cb_channels"))
    shader = new_principled(tree_of(mat), modes)
    channels: dict[str, Channel] = {}
    for socket in must(shader.inputs):
        if not socket.enabled or socket.name in {"Tangent", "Emission Color", "Emission Strength"}:
            continue
        if "Normal" in socket.name:
            channels[socket.name] = Channel(socket.name, "normal")
        elif socket.type == "RGBA":
            channels[socket.name] = Channel(socket.name, "color")
        elif socket.type == "VECTOR":
            channels[socket.name] = Channel(socket.name, "vector", limited=False)
        elif socket.type == "VALUE":
            channels[socket.name] = Channel(socket.name, "number",
                                            limited=socket.bl_idname == "NodeSocketFloatFactor")
        elif socket.type == "BOOLEAN":
            channels[socket.name] = Channel(socket.name, "switch")
    channels["Emission"] = Channel("Emission", "color", limited=False)
    bpy.data.materials.remove(mat)
    first = ["Base Color", "Metallic", "Roughness", "Normal", "Emission", "Alpha"]
    return [channels.pop(n) for n in first] + list(channels.values())


def plan_channels(channels: list[Channel], readers: list[MaterialReader]) -> list[Channel]:
    """Decide which maps to bake. `readers` is sorted, the biggest material first."""
    to_bake: list[Channel] = []
    for channel in channels:
        values: dict[MaterialReader, Value | None] = {r: r.get(channel.name) for r in readers}
        textured = [r.name for r, v in values.items()
                    if is_socket(v) or (channel.name == "Normal" and r.displacement)]
        flat: list[Flat] = [v for v in values.values() if v is not None and not is_socket(v)]
        differ = any(not same(flat[0], v) for v in flat[1:])
        channel.constant = flat[0] if flat else None
        if channel.name in NEVER_BAKE or channel.kind == "switch":
            if textured or differ:
                report.warn(f'"{channel.name}" is not the same in all materials, but it was not baked. '
                            "The new material uses one value for everything.")
        elif textured:
            channel.why = "textured in " + ", ".join(dict.fromkeys(textured))
        elif differ:
            channel.why = "the materials use different values"
        elif channel.name in ALWAYS_BAKE:
            channel.why = "always baked"
        if channel.why:
            to_bake.append(channel)
    return to_bake


# ------------------------------------------------------------------------ 6. bake

def new_image(name: str, size: int, is_float: bool, is_data: bool) -> Image:
    image = bpy.data.images.new(name, size, size, alpha=False, float_buffer=is_float)
    if is_data:
        must(image.colorspace_settings).is_data = True
    return image


def bake_into(image: Image, readers: list[MaterialReader], kind: Literal["EMIT", "NORMAL"],
              margin: int) -> None:
    for reader in readers:
        reader.aim_at(image)
    # The normal_ settings only matter when kind is "NORMAL"
    bpy.ops.object.bake(type=kind, margin=margin, margin_type=BAKE_PADDING_TYPE, use_clear=True,
                        use_selected_to_active=False, target="IMAGE_TEXTURES", save_mode="INTERNAL",
                        uv_layer=BAKED_UV_NAME, normal_space="TANGENT", normal_r="POS_X",
                        normal_g="NEG_Y" if NORMAL_FORMAT == "DIRECTX" else "POS_Y", normal_b="POS_Z")


def highest_value(readers: list[MaterialReader]) -> float:
    """Bake once into an unlimited (float) image to find out how bright the values get."""
    probe = temp(new_image("cb_probe", TEXTURE_SIZE, True, True))
    bake_into(probe, readers, "EMIT", 0)
    pixels = get_pixels(probe)
    bpy.data.images.remove(probe)
    return float(pixels.reshape(-1, 4)[:, :3].max())


def bake_channel(channel: Channel, readers: list[MaterialReader], result_name: str, margin: int) -> None:
    if channel.is_normal:
        for reader in readers:
            reader.show_normal(channel.name)
    else:
        if not channel.limited:
            # An image file only stores 0 to 1. Bigger values are baked divided by `scale`,
            # and the new material multiplies them back.
            for reader in readers:
                reader.show_value(channel.name, 1.0)
            channel.scale = max(1.0, highest_value(readers))
        for reader in readers:
            reader.show_value(channel.name, channel.scale)
    ending = TEXTURE_NAMES.get(channel.name, channel.name.replace(" ", ""))
    deep = BIT_DEPTH_PER_MAP.get(channel.name, BIT_DEPTH) == 16
    image = temp(new_image(f"{result_name}_{ending}", TEXTURE_SIZE, deep, channel.kind != "color"))
    if channel.kind == "color" and deep:
        cast(Any, image.colorspace_settings).name = "sRGB"
    image["cb_ending"] = ending
    bake_into(image, readers, "NORMAL" if channel.is_normal else "EMIT", margin)
    channel.image = image


# ------------------------------------------------------------- 7. the new material

def build_material(channels: list[Channel], biggest: Material, modes: dict[str, str]) -> Material:
    mat = temp(bpy.data.materials.new("cb_result"))
    tree = tree_of(mat)
    links = tree.links
    tree.nodes.clear()
    for name in ("surface_render_method", "use_backface_culling", "use_transparency_overlap",
                 "use_raytrace_refraction", "thickness_mode"):
        setattr(mat, name, getattr(biggest, name))
    output = new_node(tree, bpy.types.ShaderNodeOutputMaterial)
    output.location = (400, 0)
    shader = new_principled(tree, modes)
    links.new(output_of(shader, 0), input_of(output, "Surface"))
    baked = [c for c in channels if c.image]
    uv = new_node(tree, bpy.types.ShaderNodeUVMap)
    uv.uv_map = BAKED_UV_NAME
    uv.location = (-1250, 0)

    for channel in channels:
        target = input_of(shader, "Emission Color" if channel.name == "Emission" else channel.name)
        if channel.image is None:
            value = channel.constant
            if value is None or channel.is_normal:
                continue
            if channel.name == "Emission":
                channel.scale = max(1.0, *as_color(value))
                value = scaled(value, 1 / channel.scale)
                if is_zero(value):
                    continue              # strength stays 0
                set_default(input_of(shader, "Emission Strength"), channel.scale)
            if channel.kind == "switch":
                set_default(target, as_number(value) > 0.5)
            else:
                MaterialReader.connect(tree, value, target)
            continue
        y = 300 - 300 * baked.index(channel)
        texture = new_node(tree, bpy.types.ShaderNodeTexImage)
        texture.image = channel.image
        texture.label = channel.name
        texture.location = (-1000, y)
        links.new(output_of(uv, 0), input_of(texture, "Vector"))
        result = output_of(texture, "Color")
        if channel.is_normal:
            normal = new_node(tree, bpy.types.ShaderNodeNormalMap)
            normal.uv_map = BAKED_UV_NAME
            normal.convention = NORMAL_FORMAT
            normal.location = (-200, y)
            links.new(result, input_of(normal, "Color"))
            result = output_of(normal, "Normal")
        elif channel.name == "Emission":
            set_default(input_of(shader, "Emission Strength"), channel.scale)
        elif channel.scale != 1.0:
            multiply = new_node(tree, bpy.types.ShaderNodeVectorMath)
            multiply.operation = "SCALE"
            set_default(input_of(multiply, "Scale"), channel.scale)
            multiply.location = (-600, y)
            links.new(result, input_of(multiply, 0))
            result = output_of(multiply, "Vector")
        links.new(result, target)
    return mat


def save_images(channels: list[Channel], result_name: str) -> None:
    folder = bpy.path.abspath(OUTPUT_FOLDER)
    to_disk = bool(bpy.data.filepath) or not OUTPUT_FOLDER.startswith("//")
    if to_disk:
        os.makedirs(folder, exist_ok=True)
    else:
        report.warn("The .blend was never saved, so there is no folder for the textures. They were "
                    "stored inside the .blend: save it, or use File > External Data > Unpack.")
    for channel in channels:
        image = channel.image
        if image is None:
            continue
        if to_disk:
            file_name = bpy.path.clean_name(result_name) + "_" + image["cb_ending"]
            path = os.path.join(folder, file_name + EXTENSIONS[FILE_FORMAT])
            image.filepath_raw = path
            image.file_format = FILE_FORMAT
            image.save()
            if bpy.data.filepath and OUTPUT_FOLDER.startswith("//"):
                image.filepath_raw = bpy.path.relpath(path)
            report.add(f"Saved {path}")
        if PACK_INTO_BLEND or not to_disk:
            image.pack()


# -------------------------------------------------------------------- put it together

def bake_collection(context: Context, window: Window) -> str:
    started = time.time()
    check_settings()
    scene, view_layer = must(context.scene), must(context.view_layer)
    if context.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")
    source = find_source(context)
    result_name = source.name + SUFFIX
    existing = bpy.data.collections.get(result_name)
    if existing and IF_RESULT_EXISTS == "STOP":
        raise BakeError(f'"{result_name}" already exists. Delete or rename it, or set '
                        'IF_RESULT_EXISTS = "REPLACE" at the top of the script.')
    view_layer.update()                   # make sure recently moved or scaled objects are up to date
    originals = find_meshes(source)
    check_boost_names(originals)
    report.add(f'"{source.name}" > "{result_name}"')

    work = bpy.data.collections.new("cb_work")
    studio = None
    try:
        # 1 + 2: clones, linked to the user's scene so modifiers give the same result
        scene_collection = must(scene.collection)
        scene_collection.children.link(work)
        caches = Caches()
        armatures: list[Object] = []
        clones: list[Object] = []
        for original in originals:
            clone = clone_object(context, original, work, caches, armatures)
            if clone:
                clones.append(clone)
        if not clones:
            raise BakeError("None of the meshes has any faces.")

        # 3 - 6 happen in an empty temporary scene. The user's render settings stay untouched,
        # and nothing else (like the originals, in the same place) can get in the way.
        studio = bpy.data.scenes.new("cb_studio")
        try:
            cast(Any, studio.render).engine = "CYCLES"
        except TypeError:
            raise BakeError("Baking needs Cycles. Turn on the Cycles add-on in Preferences > Add-ons.")
        cycles = cast(Any, studio).cycles
        cycles.device = cast(Any, scene).cycles.device
        cycles.samples = SAMPLES
        cycles.use_adaptive_sampling = False
        cycles.use_denoising = False
        studio.frame_set(scene.frame_current)
        tools = cast(Any, studio.tool_settings)
        tools.use_uv_select_sync = True
        tools.mesh_select_mode = (False, False, True)
        must(studio.collection).children.link(work)
        window.scene = studio

        merged = merge(context, clones)
        mesh = mesh_of(merged)
        material_names = {must(mat)["source_name"] for mat in mesh.materials}
        report.add(f"Merged {len(clones)} objects, {len(mesh.polygons)} faces, "
                   f"{len(material_names)} materials")
        margin = padding_px(make_baked_uvs(mesh))

        size = np.bincount(read(mesh.polygons, "material_index", dtype=np.int32),
                           weights=read(mesh.polygons, "area"), minlength=len(mesh.materials))
        readers = [MaterialReader(must(mesh.materials[i])) for i in np.argsort(-size, kind="stable").tolist()]
        modes = shader_modes(readers)
        channels = list_channels(modes)
        to_bake = plan_channels(channels, readers)
        report.add()
        report.add(f"BAKED at {TEXTURE_SIZE} px, {margin} px padding")
        window_manager = must(context.window_manager)
        window_manager.progress_begin(0, len(to_bake))
        for index, channel in enumerate(to_bake):
            window_manager.progress_update(index)
            bake_channel(channel, readers, result_name, margin)
            report.add(f"  {channel.name}: {channel.why}"
                       + (f" (stored divided by {channel.scale:.3g})" if channel.scale != 1 else ""))
        window_manager.progress_end()
        for channel in channels:
            if channel.name in {"Metallic", "Roughness", "Alpha"} and not channel.image \
                    and channel.constant is not None:
                number = as_number(channel.constant)
                report.add(f"  {channel.name}: not baked, it is {number:.3g} everywhere")
        report.add()

        # 7: the new material, then clean up the mesh
        material = build_material(channels, readers[0].mat, modes)
        mesh.materials.clear()
        mesh.materials.append(material)
        write(mesh.polygons, "material_index", np.zeros(len(mesh.polygons), dtype=np.int32))
        keep = {BAKED_UV_NAME, ORIGINAL_UV_NAME} if KEEP_ORIGINAL_UV else {BAKED_UV_NAME}
        for name in [l.name for l in mesh.uv_layers if l.name not in keep]:
            mesh.uv_layers.remove(mesh.uv_layers[name])
        mesh.uv_layers[BAKED_UV_NAME].active_render = True
        mesh.uv_layers.active = mesh.uv_layers[BAKED_UV_NAME]
        for name in (ATTR_GENERATED, ATTR_OBJECT, ATTR_BOOST):
            mesh.attributes.remove(mesh.attributes[name])
        mesh.update()

        # Everything worked. Only now replace the old result.
        window.scene = scene
        if existing:
            delete_tagged(TAG_RESULT, source.name)
        result = existing or bpy.data.collections.new(result_name)
        result[TAG_RESULT] = source.name
        result.objects.link(merged)
        images = [c.image for c in channels if c.image]
        finished: list[bpy.types.ID] = [merged, mesh, material, *images]
        for item in finished:
            del item[TAG_TEMP]
            item[TAG_RESULT] = source.name
        merged.name = mesh.name = material.name = result_name
        for image in images:
            image.name = f"{result_name}_{image['cb_ending']}"
        save_images(channels, result_name)
        for image in images:
            del image["cb_ending"]
        if not existing:
            parents = [c for c in [scene_collection, *scene_collection.children_recursive]
                       if source.name in c.children]
            (parents[0] if parents else scene_collection).children.link(result)

        if KEEP_ARMATURE and armatures:
            if len(armatures) > 1:
                report.warn("The meshes use more than one armature: " +
                            ", ".join(a.name for a in armatures) + ". The result is connected to all.")
            for armature in armatures:
                modifier = merged.modifiers.new(armature.name, "ARMATURE")
                cast(bpy.types.ArmatureModifier, modifier).object = armature
            merged.parent = armatures[0]
            merged.matrix_parent_inverse = armatures[0].matrix_world.inverted()
    finally:
        window.scene = scene
        if studio:
            bpy.data.scenes.remove(studio)
        bpy.data.collections.remove(work)
        delete_tagged(TAG_TEMP)

    root = must(view_layer.layer_collection)
    layer = layer_collection_of(result, root)
    if layer:
        layer.exclude = layer.hide_viewport = False
        view_layer.active_layer_collection = layer
    if HIDE_ORIGINALS:
        must(layer_collection_of(source, root)).hide_viewport = True
        source.hide_render = True
        report.add(f'"{source.name}" is now hidden. Click its eye and camera icons to see it again.')
    for ob in must(context.selected_objects):
        ob.select_set(False)
    if merged.visible_get():
        merged.select_set(True)
        view_layer.objects.active = merged
    report.add(f"Finished in {time.time() - started:.0f} seconds")
    return result_name


def show_message(title: str, lines: list[str], icon: Literal["INFO", "ERROR"]) -> None:
    if bpy.app.background:
        return

    def draw(self: Any, _context: Context) -> None:
        for line in lines:
            self.layout.label(text=line)
    must(bpy.context.window_manager).popup_menu(draw, title=title, icon=icon)


def main() -> str | None:
    context = bpy.context
    window = context.window or must(context.window_manager).windows[0]
    try:
        result_name = bake_collection(context, window)
    except BakeError as problem:
        print("[Collection Bake] STOPPED:", problem)
        show_message("Collection Bake stopped", str(problem).split("\n"), "ERROR")
        return None
    text = bpy.data.texts.get(result_name + "_report") or bpy.data.texts.new(result_name + "_report")
    text.clear()
    text.write(report.text())
    summary = [f"Done: {result_name}"]
    summary += [f"{len(report.warnings)} warning(s):"] + report.warnings if report.warnings else []
    summary += [f'Details: "{text.name}" in the Text Editor']
    show_message("Collection Bake", summary, "INFO")
    return result_name


if __name__ == "__main__":
    main()
