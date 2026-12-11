"""Collection Bake put together: joins every mesh of the collection picked in the Outliner into one object with one
material and one set of baked textures. The original collection is never modified."""

import time
from typing import Protocol, cast

import bpy
import numpy as np
from bpy.types import Context, Material, Mesh, Object, Window

from ...shared.arrays import read
from ...shared.data import by_name, mesh_of, must
from ...shared.outliner import layer_path
from .clone_objects import clone_everything
from .files import check_files, file_endings, save_images, warn_of_jpeg_blocks
from .maps import bake_channel, build_material
from .materials import Channel, MaterialReader, as_number, list_channels, plan_channels, shader_modes
from .names import TAG_RESULT, TAG_TEMP, delete_temporary, temp
from .report import BakeError, report
from .result import attach, clean_mesh, delete_result
from .settings import MAPS, label, load, properties, settings
from .shape_keys import joined_key_settings, set_key_settings
from .source import find_source
from .uvs import make_baked_uvs, padding_px, report_lost_detail


def check_settings() -> None:
    """Stops the bake on a setting it can't use. UV Padding, Min UV Fill, Samples and the boosts need no check here:
    Blender keeps each in the range the bake takes as it is set, in the panel or from Python."""
    if not settings.uv_name:
        raise BakeError(f"{label('uv_name')} cannot be empty. Type a name for the result's UV map.")
    if not settings.suffix:
        raise BakeError(
            f"{label('suffix')} cannot be empty, as it keeps the result's name apart from the original's in Blender. To "
            f"leave it out of the texture files' names, turn off {label('suffix_in_file_names')}."
        )
    if not settings.output_folder:
        raise BakeError(
            f"{label('output_folder')} cannot be empty. Pick a folder for the textures. // is the folder of the .blend."
        )
    unknown = [
        n
        for n in [*settings.always_bake, *settings.never_bake, *settings.texture_names, *settings.bit_depth_per_map]
        if n not in MAPS
    ]
    if unknown:
        half = len(MAPS) // 2
        raise BakeError(
            f"Unknown map: {', '.join(unknown)}. The names are:\n{', '.join(MAPS[:half])},\n{', '.join(MAPS[half:])}"
        )
    # Two maps with one ending would write one file, on a Mac's disk too, which tells no capitals from small letters.
    # A normal map's two files, _GL and _DX, count too
    by_ending: dict[str, list[tuple[str, str]]] = {}
    for map_name in MAPS:
        for ending in file_endings(map_name):
            by_ending.setdefault(ending.casefold(), []).append((map_name, ending))
    shared = [maps for maps in by_ending.values() if len(maps) > 1]
    if shared:
        raise BakeError(
            f"{label('texture_names')} gives several maps one file name. Give each map an ending of its own:\n"
            + "\n".join('%s end with "%s"' % (" and ".join(name for name, _ in maps), maps[0][1]) for maps in shared)
        )


class RenderEngine(Protocol):
    engine: str


class CyclesSettings(Protocol):
    device: str
    samples: int
    use_adaptive_sampling: bool
    use_denoising: bool


class SelectMode(Protocol):
    mesh_select_mode: tuple[bool, bool, bool]  # vertices, edges, faces


def make_studio(scene: bpy.types.Scene) -> bpy.types.Scene:
    """An empty scene to work in. The user's render settings stay untouched, and nothing else (like the
    originals, in the same place) can get in the way."""
    studio = bpy.data.scenes.new("cb_studio")
    try:
        cast(RenderEngine, studio.render).engine = "CYCLES"
    except TypeError:
        bpy.data.scenes.remove(studio)
        raise BakeError("Baking needs Cycles. Turn on the Cycles add-on in Preferences > Add-ons.") from None
    cycles = cast(CyclesSettings, studio.cycles)
    cycles.device = cast(CyclesSettings, scene.cycles).device
    cycles.samples = settings.samples
    cycles.use_adaptive_sampling = False
    cycles.use_denoising = False
    studio.frame_set(scene.frame_current)
    studio.tool_settings.use_uv_select_sync = True
    cast(SelectMode, studio.tool_settings).mesh_select_mode = (False, False, True)
    return studio


def merge(context: Context, objects: list[Object]) -> Object:
    merged = objects[0]
    view_layer = must(context.view_layer)
    for ob in view_layer.objects:
        ob.select_set(ob in objects)
    view_layer.objects.active = merged
    if len(objects) > 1:
        key_settings = joined_key_settings(objects)
        bpy.ops.object.join()
        set_key_settings(merged, key_settings)  # Blender forgets some of them, like mute
    bpy.ops.object.material_slot_remove_unused()
    temp(mesh_of(merged))
    return merged


def bake_everything(context: Context, mesh: Mesh, result_name: str) -> tuple[list[Channel], Material]:
    """Make the UVs, bake every map that is needed and build the new material."""
    material_names = {must(mat)["source_name"] for mat in mesh.materials}
    report.add(f"{len(mesh.polygons)} faces, {len(material_names)} materials")
    margin = padding_px(make_baked_uvs(mesh))
    report_lost_detail(mesh)

    size = np.bincount(
        read(mesh.polygons, "material_index", dtype=np.int32),
        weights=read(mesh.polygons, "area"),
        minlength=len(mesh.materials),
    )
    readers = [MaterialReader(must(mesh.materials[i])) for i in np.argsort(-size, kind="stable").tolist()]
    modes = shader_modes(readers)
    channels = list_channels(modes)
    to_bake = plan_channels(channels, readers)
    warn_of_jpeg_blocks(to_bake, margin)
    report.add()
    report.add(f"BAKED at {settings.texture_size} px, {margin} px padding")
    window_manager = must(context.window_manager)
    window_manager.progress_begin(0, len(to_bake))
    try:
        for index, channel in enumerate(to_bake):
            window_manager.progress_update(index)
            bake_channel(channel, readers, result_name, margin)
            report.add(
                f"  {channel.name}: {channel.why}"
                + (f" (stored divided by {channel.scale:.3g})" if channel.scale != 1 else "")
            )
    finally:
        window_manager.progress_end()
    for channel in channels:
        if channel.name in {"Metallic", "Roughness", "Alpha"} and not channel.image and channel.constant is not None:
            number = as_number(channel.constant)
            report.add(f"  {channel.name}: not baked, it is {number:.3g} everywhere")
    report.add()
    return channels, build_material(channels, readers[0].mat, modes)


def bake_collection(context: Context, window: Window) -> str:
    started = time.time()
    check_settings()
    scene, view_layer = must(context.scene), must(context.view_layer)
    if context.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")
    source = find_source(context)
    result_name = source.name + settings.suffix
    existing = by_name(bpy.data.collections, result_name)
    if existing and settings.if_result_exists == "STOP":
        # no Replace while the files are named without the suffix: it would overwrite them, and they can be your own
        # textures (`check_files`)
        message = f'"{result_name}" already exists. Delete or rename it'
        if settings.suffix_in_file_names:
            message += f", or set {label('if_result_exists')} to {label('if_result_exists', 'REPLACE')}"
        raise BakeError(message + ".")
    # the start of the texture files' names. The textures in Blender are named after the result
    files_name = result_name if settings.suffix_in_file_names else source.name
    check_files(files_name)
    report.add(f'"{source.name}" > "{result_name}"')

    work = bpy.data.collections.new("cb_work")
    studio = None
    scene_collection = must(scene.collection)
    try:
        # 1 + 2: clones, linked to the user's scene so modifiers give the same result
        scene_collection.children.link(work)
        clones, rig = clone_everything(context, source, work)

        # 3 - 7 happen in an empty temporary scene
        studio = make_studio(scene)
        must(studio.collection).children.link(work)
        window.scene = studio
        report.add(f"Merged {len(clones)} meshes")
        mesh = mesh_of(merge(context, clones))
        channels, material = bake_everything(context, mesh, result_name)
        clean_mesh(mesh, material)
        window.scene = scene

        # A new object, so it does not inherit settings like "show as wire" from one of the originals
        merged = temp(bpy.data.objects.new("cb_result", mesh))
        attach(merged, rig)

        # Everything worked. Only now touch the files and the previous result.
        images = [image for channel in channels for image in channel.images]
        save_images(channels, files_name)
        if existing:
            delete_result(existing, result_name, images)
        result = existing or bpy.data.collections.new(result_name)
        result[TAG_RESULT] = source.name
        result.objects.link(merged)
        finished: list[bpy.types.ID] = [merged, mesh, material, *images]
        for item in finished:
            del item[TAG_TEMP]
            item[TAG_RESULT] = source.name
        # "ALWAYS" takes the name, even if a copy that the user kept still has it
        for item in (merged, mesh, material):
            item.rename(result_name, mode="ALWAYS")
        for image in images:
            image.rename(f"{result_name}_{image['cb_ending']}", mode="ALWAYS")
            del image["cb_ending"]
        if not existing:
            parents = [c for c in [scene_collection, *scene_collection.children_recursive] if source.name in c.children]
            (parents[0] if parents else scene_collection).children.link(result)
    finally:
        window.scene = scene
        if studio:
            bpy.data.scenes.remove(studio)
        bpy.data.collections.remove(work)
        delete_temporary()

    view_layer.update()  # or the list below still has the deleted clones, as None
    for ob in view_layer.objects:  # before hiding: hidden objects would stay selected
        ob.select_set(False)
    root = must(view_layer.layer_collection)
    path = layer_path(result, root)
    if path:
        path[-1].exclude = path[-1].hide_viewport = False
        view_layer.active_layer_collection = path[-1]
    if settings.hide_originals:
        layer_path(source, root)[-1].hide_viewport = True
        source.hide_render = True
        report.add(f'"{source.name}" is now hidden. Click its eye and camera icons to see it again.')
    if merged.visible_get():
        merged.select_set(True)
        view_layer.objects.active = merged
    report.add(f"Finished in {time.time() - started:.0f} seconds")
    return result_name


def main(context: Context) -> None:
    """Bakes the collection picked in the Outliner, with the settings of the scene's properties. The panel then shows
    the report: the result's, or why the bake stopped."""
    window_manager = must(context.window_manager)
    report.start(window_manager)
    load(properties(must(context.scene)))
    window = context.window or window_manager.windows[0]
    try:
        result_name = bake_collection(context, window)
    except BakeError as problem:
        report.stop(window_manager, str(problem))
        return
    report.finish(window_manager, result_name)
