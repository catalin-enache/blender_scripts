"""2. Clone the meshes: every mesh of the collection and every copy that an instance makes, each ready to be merged."""

from dataclasses import dataclass, field
from typing import cast

import bpy
import numpy as np
from bpy.types import Collection, Context, FloatAttribute, FloatVectorAttribute, Material, Mesh, Object
from mathutils import Matrix
from numpy.typing import NDArray

from ...shared.arrays import Floats, read, write
from ...shared.data import by_name, mesh_of, must
from .clone_materials import Caches, Part, clone_material, make_part, uv_names_used
from .names import ATTR_BOOST, ATTR_GENERATED, ATTR_NORMAL, ATTR_OBJECT, OWN_ATTRIBUTES, SOURCE_UV, temp
from .report import BakeError, report
from .settings import settings
from .shape_keys import apply_modifiers
from .source import check_boost_rows, detail_boost, find_objects, no_meshes, open_eyes


def apply_transform(ob: Object, matrix: Matrix) -> None:
    """Move the object's transform into its mesh, keeping custom normals right."""
    mesh = mesh_of(ob)
    normals: Floats | None = None
    before: NDArray[np.intp] | None = None
    corner_face = np.repeat(np.arange(len(mesh.polygons)), read(mesh.polygons, "loop_total", dtype=np.int32))

    def corner_order() -> NDArray[np.intp]:
        vertex = read(mesh.loops, "vertex_index", dtype=np.int32)
        return np.lexsort((vertex, corner_face))

    if mesh.has_custom_normals:
        before = corner_order()
        to_world = np.array(matrix.to_3x3().inverted_safe().transposed())
        normals = read(mesh.corner_normals, "vector", 3) @ to_world.T
    mesh.transform(matrix, shape_keys=True)
    if matrix.determinant() < 0:
        mesh.flip_normals()  # a mirrored object would end up inside out
    if normals is not None and before is not None:
        ordered = np.empty_like(normals)
        ordered[corner_order()] = normals[before]
        ordered /= np.maximum(np.linalg.norm(ordered, axis=1, keepdims=True), 1e-12)
        mesh.normals_split_custom_set(ordered.tolist())
    ob.matrix_world.identity()
    ob.matrix_basis.identity()


@dataclass
class Rig:
    """What the originals were attached to, so the result can be attached to it as well."""

    armatures: list[Object] = field(default_factory=list)
    not_rigged: list[str] = field(default_factory=list)
    parent: Object | None = None


def clone_object(
    context: Context,
    original: Object,
    collection: Collection,
    caches: Caches,
    rig: Rig,
    makes_instances: bool,
    can_play: bool,
) -> Object | None:
    matrix = original.matrix_world.copy()
    ob = temp(original.copy())
    ob.data = temp(mesh_of(original).copy())
    collection.objects.link(ob)
    ob.animation_data_clear()
    ob.constraints.clear()
    if original.parent_type == "BONE" and original.parent:
        report.warn(
            f'"{original.name}" is attached to the bone "{original.parent_bone}". After merging '
            "it needs a vertex group with that name to follow the bone."
        )
    ob.parent = None
    ob.matrix_world = matrix
    ob.hide_viewport = ob.hide_render = False
    ob.hide_set(False)

    # A material can sit on the object instead of the mesh. Move them all to the mesh.
    slots = [slot.material for slot in ob.material_slots]
    for index, mat in enumerate(slots):
        ob.material_slots[index].link = "DATA"
        mesh_of(ob).materials[index] = mat

    is_rigged = False
    for modifier in list(ob.modifiers):
        if isinstance(modifier, bpy.types.ArmatureModifier):
            # Keep the rest pose. The armature is added back at the end.
            if modifier.object and modifier.show_viewport:
                is_rigged = True
                if modifier.object not in rig.armatures:
                    rig.armatures.append(modifier.object)
            ob.modifiers.remove(modifier)
        elif not settings.apply_modifiers:
            ob.modifiers.remove(modifier)

    part = make_part(original, matrix, mesh_of(ob), detail_boost(original))
    apply_modifiers(context, ob, original.name, can_play)
    if not len(mesh_of(ob).polygons):
        if not makes_instances:
            report.warn(f'"{original.name}" has no faces and was left out.')
        bpy.data.objects.remove(ob)
        return None
    if not is_rigged:
        rig.not_rigged.append(original.name)
    prepare_clone(ob, part, caches)
    return ob


@dataclass
class Instance:
    """One copy of a mesh that only exists while Blender draws it."""

    maker: Object  # the Empty or mesh that makes the copies
    source: Object  # the object that is copied
    mesh: Mesh
    matrix: Matrix


def find_instances(context: Context, makers: list[Object]) -> list[Instance]:
    """Copies made by collection instances, Geometry Nodes, particles or instancing on faces."""
    found: list[Instance] = []
    allowed = set(makers)
    for item in context.evaluated_depsgraph_get().object_instances:
        if not item.is_instance or not item.show_self:
            continue
        ob, maker = must(item.object), cast(Object, must(item.parent).original)
        source = cast(Object, ob.original)
        if maker not in allowed or ob.type != "MESH" or source.hide_render:
            continue
        if maker.type != "EMPTY" and not settings.apply_modifiers:
            continue
        mesh = temp(cast(Mesh, must(ob.data).copy()))
        if source != maker:
            # A material can sit on the object instead of the mesh.
            for index, slot in enumerate(ob.material_slots):
                if slot.link == "OBJECT" and index < len(mesh.materials):
                    mesh.materials[index] = slot.material
        found.append(Instance(maker, source, mesh, item.matrix_world.copy()))
    return found


def clone_instance(instance: Instance, collection: Collection, caches: Caches, rig: Rig) -> Object | None:
    if not len(instance.mesh.polygons):
        return None
    ob = temp(bpy.data.objects.new(instance.source.name, instance.mesh))
    collection.objects.link(ob)
    # Procedural textures are measured on the mesh before its modifiers, if there is one.
    before = instance.source.data if instance.source != instance.maker else None
    measured = before if isinstance(before, Mesh) else instance.mesh
    boost = detail_boost(instance.source)
    part = make_part(instance.source, instance.matrix, measured, boost if boost != 1 else detail_boost(instance.maker))
    rig.not_rigged.append(instance.source.name)
    prepare_clone(ob, part, caches)
    return ob


def prepare_clone(ob: Object, part: Part, caches: Caches) -> None:
    """Make a cloned mesh ready to be merged with others."""
    mesh = mesh_of(ob)
    ob["source_name"] = part.name

    # Remember the coordinates procedural textures are using right now.
    position = read(mesh.vertices, "co", 3)
    if mesh.shape_keys:
        position = read(must(mesh.shape_keys.reference_key).data, "co", 3)
    generated = (position - part.texture_center) / (2 * part.texture_size) + 0.5
    normal = read(mesh.corner_normals, "vector", 3)
    for name in OWN_ATTRIBUTES:
        old = by_name(mesh.attributes, name)
        if old:
            mesh.attributes.remove(old)
    for name, values in ((ATTR_OBJECT, position), (ATTR_GENERATED, generated)):
        write(cast(FloatVectorAttribute, mesh.attributes.new(name, "FLOAT_VECTOR", "POINT")).data, "vector", values)
    write(cast(FloatVectorAttribute, mesh.attributes.new(ATTR_NORMAL, "FLOAT_VECTOR", "CORNER")).data, "vector", normal)
    write(
        cast(FloatAttribute, mesh.attributes.new(ATTR_BOOST, "FLOAT", "FACE")).data,
        "value",
        np.full(len(mesh.polygons), part.boost, dtype=np.float32),
    )

    # Give the UV maps the same names on every object, so each face finds its own UVs after merging.
    layers = mesh.uv_layers
    main = next((l.name for l in layers if l.active_render), None)
    used = {name for mat in mesh.materials for name in uv_names_used(mat)}
    others = sorted(l.name for l in layers if l.name != main and l.name in used)
    uv_rename = {name: f"cb_uv_{i}" for i, name in enumerate(others, 2)}
    if main:
        uv_rename[main] = SOURCE_UV
    if len(others) + 2 > 8:
        raise BakeError(
            f'"{part.name}" uses too many UV maps (Blender allows 8). Make its materials use fewer UV maps.'
        )
    coordinates = {new: read(layers[old].uv, "vector", 2) for old, new in uv_rename.items()}
    if any(not np.isfinite(uv).all() for uv in coordinates.values()):
        report.warn(f'"{part.name}" has broken UV coordinates. Those faces can have the wrong texture.')
        coordinates = {name: np.nan_to_num(uv, nan=0, posinf=0, neginf=0) for name, uv in coordinates.items()}
    while layers:
        layers.remove(layers[0])
    for name in [SOURCE_UV] + [uv_rename[o] for o in others]:
        layer = must(layers.new(name=name, do_init=False))
        if name in coordinates:
            write(layer.uv, "vector", coordinates[name])

    color_name = mesh.color_attributes.default_color_name or ""
    if not mesh.materials:
        mesh.materials.append(None)
    all_slots: list[Material | None] = list(mesh.materials)
    used_index = np.minimum(read(mesh.polygons, "material_index", dtype=np.int32), len(all_slots) - 1)
    write(mesh.polygons, "material_index", used_index)
    for index, mat in enumerate(all_slots):
        if not (used_index == index).any():
            continue
        if mat and mat.is_evaluated:
            mat = cast(Material, mat.original)
        mesh.materials[index] = clone_material(mat, part, uv_rename, color_name, caches)

    apply_transform(ob, part.matrix)


def shared_parent(objects: list[Object]) -> Object | None:
    """The closest parent that all the originals have in common, if there is one."""
    chains: list[list[Object]] = []
    for ob in objects:
        chain: list[Object] = []
        parent = ob.parent
        while parent:
            if parent not in objects:
                chain.append(parent)
            parent = parent.parent
        chains.append(chain)
    shared = next((p for p in chains[0] if all(p in chain for chain in chains)), None)
    if shared is None and any(chains):
        names = [ob.name for ob, chain in zip(objects, chains) if chain]
        report.warn(f"These had a parent, but not all the same one, so the result has none: {', '.join(names)}")
    return shared


def clone_everything(context: Context, source: Collection, work: Collection) -> tuple[list[Object], Rig]:
    view_layer = must(context.view_layer)
    caches, rig = Caches(), Rig()
    clones: list[Object | None] = []
    with open_eyes(view_layer, source):
        objects = find_objects(view_layer, source)
        meshes = [ob for ob in objects if ob.type == "MESH"]
        instances = find_instances(context, objects)
        if not meshes and not instances:
            raise BakeError(no_meshes(view_layer, source))
        check_boost_rows(meshes, view_layer, source)
        makers = {instance.maker for instance in instances}
        # Joined meshes play their shape keys as a sequence only if the first one does, and then they all do
        can_play = not any(mesh_of(ob).shape_keys for ob in meshes[1:])
        for ob in meshes:
            clones.append(clone_object(context, ob, work, caches, rig, ob in makers, can_play))
        for instance in instances:
            clones.append(clone_instance(instance, work, caches, rig))
        attached = list(dict.fromkeys([*meshes, *(i.maker for i in instances)]))
        rig.parent = shared_parent(attached)
        moving = [ob.name for ob in attached if ob.constraints or (ob.animation_data and ob.animation_data.action)]
    if instances:
        report.add(f"Included {len(instances)} instances made by: " + ", ".join(sorted(maker.name for maker in makers)))
    if moving:
        report.warn("These are animated or have constraints, but the result does not move: " + ", ".join(moving))
    if rig.armatures and rig.not_rigged and settings.keep_armature:
        names = list(dict.fromkeys(rig.not_rigged))
        report.warn(
            "These are not rigged, so they stay behind when the armature moves the rest: "
            + ", ".join(names[:10])
            + ("..." if len(names) > 10 else "")
        )
    done = [clone for clone in clones if clone]
    if not done:
        raise BakeError(
            f'None of the meshes has any faces. Put meshes with faces in "{source.name}", or click another collection in '
            "the Outliner."
        )
    return done, rig
