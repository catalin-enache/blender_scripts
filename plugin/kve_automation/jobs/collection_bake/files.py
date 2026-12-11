"""The texture files: where they go, their names, their formats, and saving them."""

import os
import re
from typing import Literal

import bpy
from bpy.types import Image

from ...shared.folder import on_disk
from .materials import Channel
from .report import BakeError, report
from .settings import MAPS, FileFormat, default_ending, file_format, label, map_kind, settings

EXTENSIONS: dict[FileFormat, str] = {"PNG": ".png", "JPEG": ".jpg"}
# JPEG keeps the colours of each block of 16 px together: Blender's JPEG holds the colours at half the size, in blocks
# of 8 (measured 2026-12-08 in Blender 5.3.0, in the sampling of a JPEG it saved)
JPEG_BLOCK = 16


def saves_to_disk() -> bool:
    return on_disk(settings.output_folder)


def texture_folder() -> str:
    return bpy.path.abspath(settings.output_folder)


def texture_path(files_name: str, ending: str, image_format: FileFormat) -> str:
    """The path of a texture file: its name starts with `files_name`, the result's or the collection's (Suffix in File
    Names), and ends with the map's ending."""
    safe_name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", files_name)
    return os.path.join(texture_folder(), f"{safe_name}_{ending}{EXTENSIONS[image_format]}")


def file_endings(map_name: str) -> list[str]:
    """The end of the file name of each texture of a map, after the result's or the collection's name: its ending in
    Texture Names. A normal map has two: the ending with _GL, for OpenGL's, then with _DX, for DirectX's."""
    ending = settings.texture_names.get(map_name, default_ending(map_name))
    return [ending + "_GL", ending + "_DX"] if map_kind(map_name) == "normal" else [ending]


def bit_depth(map_name: str) -> Literal[8, 16]:
    """The bit depth of a map's texture: 8 for a JPEG, which has no other. A PNG has its kind's, unless Bit Depth per
    Map gives the map its own."""
    if file_format(settings, map_name) == "JPEG":
        return 8
    kind = map_kind(map_name)
    by_kind = {"color": settings.color_bit_depth, "data": settings.data_bit_depth, "normal": settings.normal_bit_depth}
    return settings.bit_depth_per_map.get(map_name, by_kind[kind])


def check_files(files_name: str) -> None:
    """Find out now that the textures cannot be saved, not after a long bake. The files' names start with
    `files_name`."""
    if not saves_to_disk():
        return
    folder = texture_folder()
    pick = f"Pick another {label('output_folder')}."
    try:
        os.makedirs(folder, exist_ok=True)
    except OSError as problem:
        raise BakeError(
            f"The folder for the textures cannot be made:\n{folder}\n{problem.strerror}\n{pick}"
        ) from problem
    if not os.access(folder, os.W_OK):
        raise BakeError(f"Blender is not allowed to save files in this folder:\n{folder}\n{pick}")
    if settings.if_result_exists == "STOP":
        paths = [
            texture_path(files_name, ending, file_format(settings, name))
            for name in MAPS
            for ending in file_endings(name)
        ]
        there = [os.path.basename(path) for path in paths if os.path.exists(path)]
        if there:
            if settings.suffix_in_file_names:
                advice = (
                    f"They can belong to another .blend. Use another {label('output_folder')}, or set\n"
                    f"{label('if_result_exists')} to {label('if_result_exists', 'REPLACE')} to overwrite them."
                )
            else:
                advice = (
                    f"They can be your own textures, as {label('suffix_in_file_names')} is off.\n"
                    f"Turn on {label('suffix_in_file_names')}, or use another {label('output_folder')}."
                )
            raise BakeError(f"These textures already exist: {', '.join(there)}\nThey are in {folder}\n{advice}")


def warn_of_jpeg_blocks(to_bake: list[Channel], margin: int) -> None:
    """Warns when colour maps are saved as JPEG files with a padding under a JPEG's block: the colours of one island can
    then bleed into the edge of the next. A bake that saves no file, a .blend never saved with an Output Folder
    that starts with //, gets no JPEG: Blender stores an 8-bit image it made as PNG, whatever its file format (measured 2026-12-08 in Blender 5.3.0)."""
    if (
        not saves_to_disk()
        or margin >= JPEG_BLOCK
        or not any(file_format(settings, channel.name) == "JPEG" for channel in to_bake)
    ):
        return
    larger = (
        f"a larger {label('texture_size')} or {label('uv_padding')}, as {label('bake_padding_auto')} grows with both"
        if settings.bake_padding_px == "AUTO"
        else f"a {label('bake_padding_px')} of at least {JPEG_BLOCK} px"
    )
    report.warn(
        f"{label('color_file_format')} are JPEG, and the bake's padding is {margin} px. JPEG keeps the colours of "
        f"blocks of {JPEG_BLOCK} px together, so the colours of one island can bleed into the edge of the next. Use "
        f"PNG, or {larger}."
    )


def save_images(channels: list[Channel], files_name: str) -> None:
    """Save the textures of the maps baked, each in its map's file format, in files whose names start with `files_name`.
    The final files are only touched once every texture is safely on disk."""
    baked = [(image, file_format(settings, channel.name)) for channel in channels for image in channel.images]
    images = [image for image, _ in baked]
    unsaved = ""
    if not saves_to_disk():
        unsaved = "The .blend was never saved, so there is no folder for the textures."
    else:
        parts: list[tuple[Image, str, str]] = []
        try:
            for image, image_format in baked:
                path = texture_path(files_name, image["cb_ending"], image_format)
                parts.append((image, path + ".part", path))
                image.filepath_raw = path + ".part"
                image.file_format = image_format
                # only colour maps can be JPEG, at their quality. A PNG gets 0, Blender's default, as Image.save takes
                # no compression
                image.save(quality=settings.color_quality if image_format == "JPEG" else 0)
            keep_other_textures(images, {path for _, _, path in parts})
            for image, part, path in parts:
                os.replace(part, path)
                relative = bpy.data.filepath and settings.output_folder.startswith("//")
                image.filepath_raw = bpy.path.relpath(path) if relative else path
                report.add(f"Saved {path}")
        except (RuntimeError, OSError) as problem:
            for image in images:
                image.pack()  # while the .part files are still there: it can read from them
                image.filepath_raw = ""
            for _, part, _ in parts:
                if os.path.exists(part):
                    os.remove(part)
            unsaved = f"The textures could not be saved ({str(problem).strip()})."
    if unsaved:
        report.warn(unsaved + " They were stored inside the .blend: save it, or use File > External Data > Unpack.")
    if unsaved or settings.pack_into_blend:
        for image in images:
            if not image.packed_file:
                image.pack()


def keep_other_textures(ours: list[Image], paths: set[str]) -> None:
    """If something else in this .blend uses a file we are about to overwrite, store its version inside. The file is
    found as the disk finds it: a Mac's disk tells no capitals from small letters, so hero_basecolor.png is the file
    Hero_BaseColor.png."""
    there = [path for path in paths if os.path.exists(path)]
    if not there:
        return
    for image in bpy.data.images:
        if image in ours or image.source != "FILE" or image.packed_file or not image.filepath:
            continue
        used = bpy.path.abspath(image.filepath)
        if os.path.exists(used) and any(os.path.samefile(used, path) for path in there):
            image.pack()
