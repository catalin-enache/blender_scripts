"""1. Find the meshes: the collection to bake, and its objects that take part."""

from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass

import bpy
from bpy.types import Collection, Context, LayerCollection, Object

from ...shared.data import by_name, must
from ...shared.outliner import NO_COLLECTION, layer_path, picked_collection
from .names import TAG_RESULT
from .report import BakeError, report
from .settings import KVE_PG_collection_bake, KVE_PG_mesh_boost, label, settings


def source_of(context: Context) -> Collection | str:
    """The collection that a bake bakes: the one picked in the Outliner, or its original when it is a result. Or, when
    there is none, why: a message that says what to do. The Bake button and the bake both ask it."""
    view_layer = must(context.view_layer)
    source = picked_collection(context)
    if source is None:
        return NO_COLLECTION
    if source.get(TAG_RESULT):  # a baked result is selected: use the collection it came from
        original = by_name(bpy.data.collections, source[TAG_RESULT])
        if original is None:
            return (
                f'"{source.name}" is already a baked result, and its original collection '
                f'"{source[TAG_RESULT]}" is gone or renamed. Click another collection in the Outliner.'
            )
        source = original
    path = layer_path(source, must(view_layer.layer_collection))
    if not path:
        return (
            f'"{source.name}" is not in the current scene. Add "{source.name}" to this scene, or click another '
            "collection in the Outliner."
        )
    if path[-1].exclude:
        return f'"{source.name}" is unticked in the Outliner. Tick it first.'
    return source


def find_source(context: Context) -> Collection:
    source = source_of(context)
    if isinstance(source, str):
        raise BakeError(source)
    return source


def taken_layers(layer: LayerCollection) -> list[LayerCollection]:
    """A collection and the child collections that the bake takes. It leaves out a child collection that is unticked in
    the Outliner or hidden, and every collection in it. A collection is hidden when its eye, monitor or camera is off.
    The collection itself is taken even when hidden, as it is after a bake."""
    layers = [layer]
    for child in layer.children:
        collection = must(child.collection)
        if not (child.exclude or child.hide_viewport or collection.hide_viewport or collection.hide_render):
            layers += taken_layers(child)
    return layers


@contextmanager
def open_eyes(view_layer: bpy.types.ViewLayer, source: Collection) -> Iterator[None]:
    """Show a hidden collection for a moment. Blender does not keep hidden objects up to date. The child collections
    that the bake takes are never hidden (`taken_layers`)."""
    root = must(view_layer.layer_collection)
    before = [
        (must(layer.collection), layer.hide_viewport, must(layer.collection).hide_viewport)
        for layer in layer_path(source, root)
    ]
    try:
        for collection, _, _ in before:
            layer_path(collection, root)[-1].hide_viewport = False
            if collection.hide_viewport:
                collection.hide_viewport = False
        view_layer.update()
        yield
    finally:
        for collection, eye, monitor in before:
            layer_path(collection, root)[-1].hide_viewport = eye
            if monitor:
                collection.hide_viewport = True


def is_hidden(ob: Object) -> bool:
    return ob.hide_render or ob.hide_viewport or ob.hide_get()


def hidden_cutters(objects: list[Object]) -> set[Object]:
    """Objects that are only there to cut holes into others with a Boolean modifier."""
    cutters: set[Object] = set()
    for ob in objects:
        for modifier in ob.modifiers:
            if isinstance(modifier, bpy.types.BooleanModifier):
                if modifier.operand_type == "OBJECT" and modifier.object:
                    cutters.add(modifier.object)
                elif modifier.operand_type == "COLLECTION" and modifier.collection:
                    cutters.update(modifier.collection.all_objects)
    return {ob for ob in cutters if is_hidden(ob) or ob.display_type in {"WIRE", "BOUNDS"}}


@dataclass
class Taken:
    """The objects that a bake takes from a collection, and the names of what it leaves out."""

    objects: list[Object]  # those that are not meshes too
    unticked: list[str]  # the child collections unticked in the Outliner
    hidden_collections: list[str]  # the child collections hidden, but ticked in the Outliner
    cutters: list[str]  # the hidden objects that only cut holes in others
    hidden: list[str]  # the hidden meshes


def taken(view_layer: bpy.types.ViewLayer, source: Collection) -> Taken:
    """What a bake takes from a collection: what shows, as the eye, monitor and camera of each object and child
    collection say. The bake and the meshes that Detail Boost offers both ask it."""
    layers = taken_layers(layer_path(source, must(view_layer.layer_collection))[-1])
    kept = set(layers)
    out = [child for parent in layers for child in parent.children if child not in kept]
    objects = list(dict.fromkeys(ob for one in layers for ob in must(one.collection).objects))
    cutters = hidden_cutters(objects)
    cutter_names = [ob.name for ob in objects if ob in cutters]
    objects = [ob for ob in objects if ob not in cutters]
    hidden = {ob for ob in objects if is_hidden(ob)}
    return Taken(
        objects=[ob for ob in objects if ob not in hidden],
        unticked=sorted(child.name for child in out if child.exclude),
        hidden_collections=sorted(child.name for child in out if not child.exclude),
        cutters=cutter_names,
        hidden=[ob.name for ob in objects if ob in hidden and ob.type == "MESH"],
    )


def skipped(found: Taken) -> list[str]:
    """The lines that name what a bake leaves out of a collection, one for each cause that leaves out any."""
    causes = [
        ("Skipped because unticked in the Outliner", found.unticked),
        ("Child collections skipped because hidden", found.hidden_collections),
        ("Skipped because they only cut holes in other meshes", found.cutters),
        ("Skipped because hidden", found.hidden),
    ]
    return [f"{cause}: {', '.join(names)}" for cause, names in causes if names]


def find_objects(view_layer: bpy.types.ViewLayer, source: Collection) -> list[Object]:
    """All objects of the collection that take part, also the ones that are not meshes. The report's details name what
    the bake leaves out (`skipped`)."""
    found = taken(view_layer, source)
    for line in skipped(found):
        report.add(line)
    objects = found.objects
    for ob in objects:
        if ob.type in {"CURVE", "SURFACE", "FONT", "META", "CURVES"}:
            report.warn(
                f'"{ob.name}" is not a mesh and was left out. Convert it to a mesh first if you want it included.'
            )
    return objects


def no_meshes(view_layer: bpy.types.ViewLayer, source: Collection) -> str:
    """The message of a bake that finds no meshes to bake in the collection, which says what to do about it. When the
    bake left out objects or child collections, the message names them as the report's details do (`skipped`), as a
    stop shows no details."""
    said = f'There are no meshes to bake in "{source.name}".'
    lines = skipped(taken(view_layer, source))
    if not lines:
        return f'{said} Put meshes in "{source.name}", or click another collection in the Outliner.'
    advice = "To bake what was skipped, tick it in the Outliner, or turn on its eye, monitor and camera."
    return "\n".join([said, *lines, advice])


def bake_meshes(context: Context) -> list[Object]:
    """The meshes that the bake takes from the collection the Bake button names. Empty when there is no collection to
    bake."""
    source = source_of(context)
    if isinstance(source, str):
        return []
    return [ob for ob in taken(must(context.view_layer), source).objects if ob.type == "MESH"]


def free_meshes(
    meshes: list[Object], group: KVE_PG_collection_bake, own: KVE_PG_mesh_boost | None = None
) -> list[Object]:
    """The meshes of `meshes` that no row of Detail Boost other than `own` has."""
    held = {row.mesh for row in group.detail_boost if row != own}
    return [ob for ob in meshes if ob not in held]


def boost_meshes(context: Context, group: KVE_PG_collection_bake, own: KVE_PG_mesh_boost | None = None) -> list[Object]:
    """The meshes that a row of Detail Boost can take: those that the bake takes (`bake_meshes`) and no other row has
    (`free_meshes`)."""
    return free_meshes(bake_meshes(context), group, own)


def detail_boost(ob: Object) -> float:
    """The detail boost of an object: its row's, or 1."""
    return next((boost for mesh, boost in settings.detail_boost if mesh == ob), 1.0)


def left_out(ob: Object, view_layer: bpy.types.ViewLayer, source: Collection) -> str:
    """Why the bake doesn't take the mesh of a row of Detail Boost, and what to do about it: a sentence for each cause,
    which names the place that leaves the mesh out."""
    pick = "Pick another mesh in its row, or remove the row."
    collections = ob.users_collection
    if not collections:
        return f'the mesh "{ob.name}" of a row was deleted. {pick}'
    # from the collection down to each of its child collections that holds the mesh
    root = layer_path(source, must(view_layer.layer_collection))[-1]
    paths = [path for collection in collections if (path := layer_path(collection, root))]
    if not paths:
        return f'the mesh "{ob.name}" of a row is not in "{source.name}". {pick}'
    # the first collection of a path that the bake doesn't take leaves out everything in it
    kept = set(taken_layers(root))
    if not any(path[-1] in kept for path in paths):
        layer = next(layer for layer in paths[0] if layer not in kept)
        if layer.exclude:
            return (
                f'the mesh "{ob.name}" of a row is in "{layer.name}", which is unticked in the Outliner. Tick it, pick '
                "another mesh in its row, or remove the row."
            )
        return (
            f'the mesh "{ob.name}" of a row is in "{layer.name}", which is hidden. Turn on the eye, monitor and camera '
            f'of "{layer.name}", pick another mesh in its row, or remove the row.'
        )
    if ob.type != "MESH":
        return f'"{ob.name}" of a row is not a mesh. Pick a mesh in its row, or remove the row.'
    found = taken(view_layer, source)
    if ob.name in found.cutters:
        return f'the mesh "{ob.name}" of a row only cuts holes in other meshes, so the bake leaves it out. {pick}'
    if ob.name in found.hidden:
        return (
            f'the mesh "{ob.name}" of a row is hidden. Turn on the eye, monitor and camera of "{ob.name}", pick '
            "another mesh in its row, or remove the row."
        )
    return f'the bake doesn\'t take "{ob.name}" from "{source.name}". {pick}'  # a cause that `taken` gains later


def check_boost_rows(meshes: list[Object], view_layer: bpy.types.ViewLayer, source: Collection) -> None:
    """Stops the bake when a row of Detail Boost has no mesh, a mesh that another row has too, or a mesh that the bake
    doesn't take from the collection, with why (`left_out`). A row keeps the mesh picked while it is hidden, moved or
    deleted in the 3D viewport since (`KVE_PG_mesh_boost`), and Python can give a row any object: Blender doesn't ask
    the field's poll then (measured 2026-12-08 in Blender 5.3.0)."""
    held: set[Object] = set()
    for ob, _ in settings.detail_boost:
        if ob is None:
            raise BakeError(f"{label('detail_boost')}: a row has no mesh. Pick a mesh in it, or remove the row.")
        if ob in held:
            raise BakeError(f'{label("detail_boost")}: two rows hold the mesh "{ob.name}". Remove one of them.')
        held.add(ob)
        if ob not in meshes:
            raise BakeError(f"{label('detail_boost')}: {left_out(ob, view_layer, source)}")
