"""Builds ten examples of meshes with shape keys and modifiers, to try collection_bake.py on.

Each example has a collection of its own, inside the collection "Shape key examples". A label in front of each example
says what it shows. The labels have a collection of their own, "Shape key example labels".

To run it, open it in Blender's Text Editor and press Run Script. It builds the examples in the open file.

The script adds these two collections, with the objects, meshes, labels and materials of the examples. It changes
nothing else in the file. A second run deletes what the first one added, then builds the examples again.

The labels and the comments say what collection_bake.py did on 2026-12-05, before the fixes of BAK-9 to BAK-15
(PLAN_SHAPE_KEYS_AND_MODIFIERS.md). The work on shape keys will update them.
"""

import math
from collections.abc import Callable, Sequence
from contextlib import AbstractContextManager
from typing import Protocol, cast

import bmesh
import bpy
from bpy.types import (
    BevelModifier,
    Collection,
    DecimateModifier,
    FCurve,
    Material,
    Mesh,
    MirrorModifier,
    Object,
    ShapeKey,
    ShapeKeyPoint,
    ShrinkwrapModifier,
    SolidifyModifier,
    SubsurfModifier,
    SurfaceDeformModifier,
    TextCurve,
    WeldModifier,
)
from mathutils import Vector

ROOT = "Shape key examples"
LABELS = "Shape key example labels"
SPACING = 3.0

type Items[T] = bpy.types.bpy_prop_collection[T]  # only as a `type`: Blender's own class takes no [T]
type Rgb = tuple[float, float, float]
type Rgba = tuple[float, float, float, float]
type Faces = list[tuple[int, ...]]
type Move = Callable[[Vector], Vector]


class ColorSocket(Protocol):
    """The stubs give a socket no value."""

    default_value: Rgba


class ViewportColor(Protocol):
    """The stubs take no tuple for the colour of a material in the viewport."""

    diffuse_color: Rgba


def by_name[T](items: Items[T], name: str) -> T | None:
    """items.get(name), for which the stubs give the type of something that is never found."""
    return items.get(name)


def must[T](value: T | None) -> T:
    """For things Blender could leave empty, but that are always there at this point."""
    assert value is not None
    return value


def mesh_of(ob: Object) -> Mesh:
    assert isinstance(ob.data, Mesh)
    return ob.data


def points(key: ShapeKey) -> Items[ShapeKeyPoint]:
    return cast(Items[ShapeKeyPoint], key.data)


def override(ob: Object) -> AbstractContextManager[object]:
    """bpy.context with ob as the object and the active object. The stubs leave out that it is a context manager."""
    return cast(AbstractContextManager[object], bpy.context.temp_override(object=ob, active_object=ob))


def remove_previous() -> None:
    for name in (ROOT, LABELS):
        coll = by_name(bpy.data.collections, name)
        if coll is None:
            continue
        for child in [*coll.children_recursive, coll]:
            for ob in list(child.objects):
                data = ob.data
                bpy.data.objects.remove(ob)
                if data is not None and data.users == 0:
                    if isinstance(data, bpy.types.Mesh):
                        bpy.data.meshes.remove(data)
                    elif isinstance(data, bpy.types.Curve):
                        bpy.data.curves.remove(data)
        for child in list(coll.children_recursive):
            bpy.data.collections.remove(child)
        bpy.data.collections.remove(coll)
    for mat in list(bpy.data.materials):
        if mat.get("shape_key_example") and mat.users == 0:
            bpy.data.materials.remove(mat)


def material(name: str, color: Rgb) -> Material:
    mat = bpy.data.materials.new(name)
    mat["shape_key_example"] = True
    bsdf = next(n for n in must(mat.node_tree).nodes if n.type == "BSDF_PRINCIPLED")
    cast(ColorSocket, bsdf.inputs["Base Color"]).default_value = (*color, 1.0)
    cast(ViewportColor, mat).diffuse_color = (*color, 1.0)
    return mat


def mesh_object(
    name: str,
    coll: Collection,
    verts: Sequence[Vector],
    faces: Sequence[Sequence[int]],
    location: Vector,
    mat: Material,
) -> Object:
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    ob.location = location
    return ob


def from_bmesh(name: str, coll: Collection, bm: bmesh.types.BMesh, location: Vector, mat: Material) -> Object:
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    ob.location = location
    return ob


def add_key(ob: Object, name: str, move: Move, relative_to: str | None = None, vertex_group: str = "") -> ShapeKey:
    """Adds a key whose points are move(point) of the key it is relative to (the Basis by default)."""
    if mesh_of(ob).shape_keys is None:
        ob.shape_key_add(name="Basis", from_mix=False)
    blocks = must(mesh_of(ob).shape_keys).key_blocks
    base = blocks[relative_to] if relative_to else blocks[0]
    kb = ob.shape_key_add(name=name, from_mix=False)
    for i, point in enumerate(points(kb)):
        point.co = move(points(base)[i].co.copy())
    kb.relative_key = base
    kb.vertex_group = vertex_group
    kb.value = 0.0  # Blender 5.2 gives a key added from Python the value 1.0
    return kb


def grid(nx: int, nz: int, width: float, height: float, x0: float = 0.0) -> tuple[list[Vector], Faces]:
    """A vertical grid in the XZ plane, facing -Y, from x0 to x0 + width and from 0 to height."""
    verts = [Vector((x0 + width * i / nx, 0.0, height * j / nz)) for j in range(nz + 1) for i in range(nx + 1)]
    faces: Faces = [
        (j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i)
        for j in range(nz)
        for i in range(nx)
    ]
    return verts, faces


def cylinder(radius: float, z0: float, z1: float, rings: int, segments: int, caps: bool) -> tuple[list[Vector], Faces]:
    verts = []
    for j in range(rings + 1):
        z = z0 + (z1 - z0) * j / rings
        for i in range(segments):
            a = 2 * math.pi * i / segments
            verts.append(Vector((radius * math.cos(a), radius * math.sin(a), z)))
    faces: Faces = [
        (
            j * segments + i,
            j * segments + (i + 1) % segments,
            (j + 1) * segments + (i + 1) % segments,
            (j + 1) * segments + i,
        )
        for j in range(rings)
        for i in range(segments)
    ]
    if caps:
        faces.append(tuple(reversed(range(segments))))
        faces.append(tuple(rings * segments + i for i in range(segments)))
    return verts, faces


def belly(co: Vector) -> Vector:
    """Pushes the front of the body (towards -Y) out, most at the height of 1.0."""
    front = max(0.0, -co.y / 0.35)
    height = max(0.0, math.cos((co.z - 1.0) / 0.35 * math.pi / 2)) if abs(co.z - 1.0) < 0.35 else 0.0
    return co + Vector((0.0, -0.32 * front * height, 0.0))


def label(text: str, location: Vector, coll: Collection) -> Object:
    curve = cast(TextCurve, bpy.data.curves.new("Label " + text.splitlines()[0], "FONT"))
    curve.body = text
    curve.size = 0.17
    curve.align_x = "CENTER"
    ob = bpy.data.objects.new(curve.name, curve)
    coll.objects.link(ob)
    ob.location = location
    ob.rotation_euler = (math.pi / 2, 0.0, 0.0)
    return ob


def place(index_in_row: int, row: int) -> Vector:
    return Vector(((index_in_row - 3) * SPACING, 4.0 + row * 6.0, 0.0))


def build() -> dict[int, Collection]:
    remove_previous()
    scene = must(bpy.context.scene)
    root = bpy.data.collections.new(ROOT)
    scene.collection.children.link(root)
    labels = bpy.data.collections.new(LABELS)
    scene.collection.children.link(labels)
    examples = {}

    def example(
        number: int, title: str, explanation: str, index_in_row: int, row: int, color: Rgb
    ) -> tuple[Collection, Vector, Material]:
        coll = bpy.data.collections.new(f"{number} {title}")
        root.children.link(coll)
        at = place(index_in_row, row)
        label(f"{number}. {title}\n{explanation}", at + Vector((0.0, -0.8, 2.3)), labels)
        mat = material(f"Example {number}", color)
        examples[number] = coll
        return coll, at, mat

    # 1. Decimate: the key is kept, and tears the mesh between 0 and 1 (BAK-11).
    coll, at, mat = example(
        1, "Decimate tears", "key kept, mesh tears at 0.5\nin the baked result", 0, 0, (0.8, 0.3, 0.3)
    )
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=0.7)
    bmesh.ops.translate(bm, verts=list(bm.verts), vec=(0.0, 0.0, 0.7))
    ob = from_bmesh("Decimate sphere", coll, bm, at, mat)
    add_key(ob, "Stretch", lambda co: co + Vector((0.0, 0.0, 0.7)) if co.z > 0.7 else co)
    decimate = cast(DecimateModifier, ob.modifiers.new("Decimate", "DECIMATE"))
    decimate.decimate_type = "COLLAPSE"
    decimate.ratio = 0.3

    # 2. Mirror with Merge: "Smile" keeps the middle on the mirror line, "JawSideways" moves it off.
    coll, at, mat = example(2, "Mirror merge", "Smile kept,\nJawSideways dropped", 1, 0, (0.9, 0.7, 0.5))
    verts, faces = grid(3, 4, 0.75, 1.6)
    ob = mesh_object("Mirror face", coll, verts, faces, at, mat)
    # The corner of the mouth goes up and out. The middle points stay on the mirror line, so the key is kept.
    add_key(
        ob, "Smile", lambda co: co + Vector((0.25 * co.x / 0.75, 0.0, 0.2)) if co.x > 0.4 and 0.3 < co.z < 0.9 else co
    )
    add_key(ob, "JawSideways", lambda co: co + Vector((0.3 * (1 - co.z / 0.8), 0.0, 0.0)) if co.z < 0.8 else co)
    mirror = cast(MirrorModifier, ob.modifiers.new("Mirror", "MIRROR"))
    mirror.use_mirror_merge = True

    # 3. Mirror, and a key limited to a vertex group: the mirrored half lands in the .R group (BAK-12).
    coll, at, mat = example(
        3, "Mirror + vertex group", "BrowUp limited to Brow.L:\nmirrored brow stays down", 2, 0, (0.9, 0.6, 0.6)
    )
    verts, faces = grid(3, 4, 0.75, 1.6)
    ob = mesh_object("Mirror face with groups", coll, verts, faces, at, mat)
    left = ob.vertex_groups.new(name="Brow.L")
    ob.vertex_groups.new(name="Brow.R")
    left.add([i for i, v in enumerate(verts) if v.z > 1.1], 1.0, "REPLACE")
    add_key(ob, "BrowUp", lambda co: co + Vector((0.0, 0.0, 0.3)) if co.z > 1.1 else co, vertex_group="Brow.L")
    mirror = cast(MirrorModifier, ob.modifiers.new("Mirror", "MIRROR"))
    mirror.use_mirror_merge = True
    mirror.use_mirror_vertex_groups = True

    # 4. Bevel limited by angle: the fold is bevelled at 0 and not at 1 with "Unfold".
    coll, at, mat = example(4, "Bevel by angle", "FoldMore kept,\nUnfold dropped", 3, 0, (0.5, 0.7, 0.9))
    xs = (-0.6, 0.0, 0.6)
    lower = [Vector((x, 0.0, z)) for z in (0.0, 0.4, 0.8) for x in xs]
    upper = [Vector((x, y, 0.8)) for y in (0.4, 0.8) for x in xs]
    verts = lower + upper
    rows = [[0, 1, 2], [3, 4, 5], [6, 7, 8], [9, 10, 11], [12, 13, 14]]
    faces = [(rows[r][c], rows[r][c + 1], rows[r + 1][c + 1], rows[r + 1][c]) for r in range(4) for c in range(2)]
    ob = mesh_object("Folded sheet", coll, verts, faces, at, mat)
    add_key(ob, "Unfold", lambda co: Vector((co.x, 0.0, 0.8 + co.y)) if co.y > 0.01 else co)
    add_key(ob, "FoldMore", lambda co: Vector((co.x, co.y * 0.7071, 0.8 - co.y * 0.7071)) if co.y > 0.01 else co)
    bevel = cast(BevelModifier, ob.modifiers.new("Bevel", "BEVEL"))
    bevel.limit_method = "ANGLE"
    bevel.angle_limit = math.radians(30)
    bevel.width = 0.1
    bevel.segments = 3

    # 5. Weld: the seam's points are welded at 0, and the key "Open" pulls them apart.
    coll, at, mat = example(5, "Weld", "Open pulls the seam apart:\ndropped", 4, 0, (0.6, 0.9, 0.6))
    left_verts, left_faces = grid(2, 3, 0.6, 1.2, x0=-0.6)
    right_verts, right_faces = grid(2, 3, 0.6, 1.2, x0=0.0)
    offset = len(left_verts)
    verts = left_verts + right_verts
    faces = left_faces + [tuple(i + offset for i in f) for f in right_faces]
    ob = mesh_object("Two halves on a seam", coll, verts, faces, at, mat)
    right_half = range(offset, len(verts))
    keyed = add_key(ob, "Open", lambda co: co)
    for i in right_half:
        points(keyed)[i].co.x += 0.25
    weld = cast(WeldModifier, ob.modifiers.new("Weld", "WELD"))
    weld.merge_threshold = 0.001

    # 6. Subdivision and Solidify: the key is kept and right.
    coll, at, mat = example(6, "Subdivision + Solidify", "fine: key kept and right", 5, 0, (0.7, 0.6, 0.9))
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.translate(bm, verts=list(bm.verts), vec=(0.0, 0.0, 0.5))
    ob = from_bmesh("Rounded box", coll, bm, at, mat)
    add_key(ob, "Bulge", lambda co: Vector((co.x * 1.5, co.y * 1.5, co.z + 0.5)) if co.z > 0.9 else co)
    cast(SubsurfModifier, ob.modifiers.new("Subdivision", "SUBSURF")).levels = 2
    cast(SolidifyModifier, ob.modifiers.new("Solidify", "SOLIDIFY")).thickness = 0.05

    # 7. Shrinkwrap: the key is kept, right at 0 and 1, and off in between, by up to 0.6 here.
    coll, at, mat = example(
        7, "Shrinkwrap", "Slide kept: in the baked result\nthe strap sinks into the ball at 0.5", 6, 0, (0.9, 0.9, 0.5)
    )
    ball_mat = material("Example 7 ball", (0.5, 0.5, 0.5))
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=0.6)
    bmesh.ops.translate(bm, verts=list(bm.verts), vec=(0.0, 0.0, 0.6))
    ball = from_bmesh("Ball", coll, bm, at, ball_mat)
    strap = [Vector((-0.8 + 0.5 * i / 8 - 0.25, -0.25 + 0.5 * j / 8, 1.4)) for j in range(9) for i in range(9)]
    strap_faces = [(j * 9 + i, j * 9 + i + 1, (j + 1) * 9 + i + 1, (j + 1) * 9 + i) for j in range(8) for i in range(8)]
    ob = mesh_object("Strap", coll, strap, strap_faces, at, mat)
    add_key(ob, "Slide", lambda co: co + Vector((1.6, 0.0, 0.0)))
    shrinkwrap = cast(ShrinkwrapModifier, ob.modifiers.new("Shrinkwrap", "SHRINKWRAP"))
    shrinkwrap.target = ball
    shrinkwrap.wrap_method = "NEAREST_SURFACEPOINT"
    shrinkwrap.offset = 0.02

    # 8. Body and shirt: the shirt has no "Belly", so the belly goes through it, before and after the bake.
    coll, at, mat = example(
        8, "Body + shirt, no key", "shirt has no Belly key:\nbelly goes through it", 2, 1, (0.9, 0.75, 0.65)
    )
    shirt_mat = material("Example 8 shirt", (0.2, 0.4, 0.8))
    verts, faces = cylinder(0.35, 0.0, 1.8, 18, 24, caps=True)
    body = mesh_object("Body", coll, verts, faces, at, mat)
    add_key(body, "Belly", belly)
    verts, faces = cylinder(0.4, 0.75, 1.5, 8, 24, caps=False)
    mesh_object("Shirt", coll, verts, faces, at, shirt_mat)

    # 9. The same, and the shirt has a "Belly" of its own, made with a Surface Deform bound to the body.
    coll, at, mat = example(
        9,
        "Body + shirt, matching key",
        "shirt's Belly made with\nSurface Deform, driven by the body's",
        3,
        1,
        (0.9, 0.75, 0.65),
    )
    shirt_mat = material("Example 9 shirt", (0.2, 0.6, 0.4))
    verts, faces = cylinder(0.35, 0.0, 1.8, 18, 24, caps=True)
    body = mesh_object("Body.001", coll, verts, faces, at, mat)
    body_key = add_key(body, "Belly", belly)
    verts, faces = cylinder(0.4, 0.75, 1.5, 8, 24, caps=False)
    shirt = mesh_object("Shirt.001", coll, verts, faces, at, shirt_mat)
    deform = cast(SurfaceDeformModifier, shirt.modifiers.new("SurfaceDeform", "SURFACE_DEFORM"))
    deform.target = body
    view_layer = must(bpy.context.view_layer)
    body_key.value = 0.0
    view_layer.update()
    with override(shirt):
        bpy.ops.object.surfacedeform_bind(modifier=deform.name)
    view_layer.update()
    if not deform.is_bound:
        raise RuntimeError("The Surface Deform of example 9 didn't bind.")
    body_key.value = 1.0
    view_layer.update()
    with override(shirt):
        bpy.ops.object.modifier_apply_as_shapekey(modifier=deform.name, keep_modifier=False)
    body_key.value = 0.0
    shirt_keys = must(mesh_of(shirt).shape_keys)
    shirt_key = shirt_keys.key_blocks[-1]
    shirt_key.name = "Belly"
    shirt_key.value = 0.0
    fcurve = shirt_keys.driver_add('key_blocks["Belly"].value')
    assert isinstance(fcurve, FCurve)  # one, as the value is no array
    driver = must(fcurve.driver)
    driver.type = "AVERAGE"
    var = driver.variables.new()
    var.name = "belly"
    var.targets[0].id_type = "KEY"
    var.targets[0].id = mesh_of(body).shape_keys
    var.targets[0].data_path = 'key_blocks["Belly"].value'

    # 10. An instance of a mesh with a key and a Subdivision: the script stops with an error today (BAK-9).
    coll, at, mat = example(
        10,
        "Instance of a mesh with keys",
        "collection instance of a cube\nwith a key and Subdivision",
        4,
        1,
        (0.6, 0.8, 0.9),
    )
    source = bpy.data.collections.new("10 source (instanced, excluded)")
    root.children.link(source)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.translate(bm, verts=list(bm.verts), vec=(0.0, 0.0, 0.5))
    cube = from_bmesh("Instanced cube", source, bm, Vector(), mat)
    add_key(cube, "Bulge", lambda co: Vector((co.x * 1.5, co.y * 1.5, co.z + 0.5)) if co.z > 0.9 else co)
    cast(SubsurfModifier, cube.modifiers.new("Subdivision", "SUBSURF")).levels = 1
    empty = bpy.data.objects.new("Instance of the cube", None)
    empty.instance_type = "COLLECTION"
    empty.instance_collection = source
    empty.location = at
    coll.objects.link(empty)
    for layer in scene.view_layers:
        layer.layer_collection.children[ROOT].children[source.name].exclude = True

    return examples


if __name__ == "__main__":
    build()
