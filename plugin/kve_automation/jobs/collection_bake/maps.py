"""6 and 7. Bake each map into an image, and build the new material that uses them."""

from typing import Literal, Protocol, cast

import bpy
from bpy.types import Image, Material

from ...shared.arrays import get_pixels, set_pixels
from ...shared.data import must
from ...shared.nodes import input_of, new_node, output_of, set_default, tree_of
from .files import bit_depth, file_endings
from .materials import Channel, MaterialReader, ShaderModes, as_color, as_number, is_zero, new_principled, scaled
from .names import BAKED_UV, DIRECTX, temp
from .report import BakeError
from .settings import settings


class ColorSpace(Protocol):
    name: str


def new_image(name: str, size: int, is_float: bool, is_data: bool) -> Image:
    image = bpy.data.images.new(name, size, size, alpha=False, float_buffer=is_float)
    if is_data:
        must(image.colorspace_settings).is_data = True
    return image


def bake_into(image: Image, readers: list[MaterialReader], kind: Literal["EMIT", "NORMAL"], margin: int) -> None:
    for reader in readers:
        reader.aim_at(image)
    # The normal_ settings only matter when kind is "NORMAL": OpenGL's, Blender's own
    done = bpy.ops.object.bake(
        type=kind,
        margin=margin,
        margin_type=settings.bake_padding_type,
        use_clear=True,
        use_selected_to_active=False,
        target="IMAGE_TEXTURES",
        save_mode="INTERNAL",
        uv_layer=BAKED_UV,
        normal_space="TANGENT",
        normal_r="POS_X",
        normal_g="POS_Y",
        normal_b="POS_Z",
    )
    if "FINISHED" not in done:
        raise BakeError("Blender stopped the bake before it was finished. Nothing was changed.")


def highest_value(readers: list[MaterialReader]) -> float:
    """Bake once into an unlimited (float) image to find out how bright the values get."""
    probe = temp(new_image("cb_probe", settings.texture_size, True, True))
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
    endings = file_endings(channel.name)
    deep = bit_depth(channel.name) == 16
    image = temp(new_image(f"{result_name}_{endings[0]}", settings.texture_size, deep, channel.kind != "color"))
    if channel.kind == "color" and deep:
        cast(ColorSpace, image.colorspace_settings).name = "sRGB"
    image["cb_ending"] = endings[0]
    bake_into(image, readers, "NORMAL" if channel.is_normal else "EMIT", margin)
    channel.image = image
    if channel.is_normal:
        channel.directx = directx_of(image, result_name, endings[1])


def directx_of(opengl: Image, result_name: str, ending: str) -> Image:
    """The DirectX normal map of an OpenGL one: the same, with its green upside down, 1 minus OpenGL's. The OpenGL map
    holds it (`DIRECTX`).

    A second bake, for DirectX, would take as long again, and its green differed from the OpenGL green turned over by
    up to 2 steps at 8 bit and 1.3 at 16 bit. The green turned over in numbers is exact at 8 bit (both measured
    2026-12-08 in Blender 5.3.0)."""
    directx = temp(new_image(f"{result_name}_{ending}", settings.texture_size, opengl.is_float, True))
    pixels = get_pixels(opengl)
    pixels[1::4] = 1 - pixels[1::4]  # the pixels hold red, green, blue and alpha in turn
    set_pixels(directx, pixels)
    directx["cb_ending"] = ending
    opengl[DIRECTX] = directx
    return directx


def build_material(channels: list[Channel], biggest: Material, modes: ShaderModes) -> Material:
    mat = temp(bpy.data.materials.new("cb_result"))
    tree = tree_of(mat)
    links = tree.links
    tree.nodes.clear()
    mat.surface_render_method = biggest.surface_render_method
    mat.use_backface_culling = biggest.use_backface_culling
    mat.use_transparency_overlap = biggest.use_transparency_overlap
    mat.use_raytrace_refraction = biggest.use_raytrace_refraction
    mat.thickness_mode = biggest.thickness_mode
    output = new_node(tree, bpy.types.ShaderNodeOutputMaterial)
    output.location = (400, 0)
    shader = new_principled(tree, modes)
    links.new(output_of(shader, 0), input_of(output, "Surface"))
    baked = [c for c in channels if c.image]
    uv = new_node(tree, bpy.types.ShaderNodeUVMap)
    uv.uv_map = settings.uv_name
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
                    continue  # strength stays 0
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
            normal = new_node(tree, bpy.types.ShaderNodeNormalMap)  # OpenGL's, as the node's default is
            normal.uv_map = settings.uv_name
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
