"""4. The UVs of the merged mesh: unwrapping and packing them, and how sharp the textures come out."""

from collections.abc import Iterable
from math import radians
from types import TracebackType
from typing import cast

import bpy
import numpy as np
from bpy.types import FloatAttribute, Mesh, MeshUVLoopLayer, NodeTree
from numpy.typing import NDArray

from ...shared.arrays import Bools, Floats, read, write
from ...shared.data import must
from ...shared.nodes import all_trees, input_of, links_of
from .names import ATTR_BOOST, BAKED_UV, SOURCE_UV
from .report import BakeError, report
from .settings import label, settings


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

    def __exit__(self, *_: type[BaseException] | BaseException | TracebackType | None) -> None:
        bpy.ops.object.mode_set(mode="OBJECT")


def smart_unwrap(mesh: Mesh, faces: Bools) -> None:
    with EditMode(mesh, faces):
        bpy.ops.uv.smart_project(
            angle_limit=radians(settings.smart_uv_angle),
            island_margin=0.001,
            correct_aspect=False,
            scale_to_bounds=False,
        )


def get_uv(mesh: Mesh) -> Floats:
    return read(mesh.uv_layers[BAKED_UV].uv, "vector", 2)


def set_uv(mesh: Mesh, uv: Floats) -> None:
    write(mesh.uv_layers[BAKED_UV].uv, "vector", uv)


def apply_boost(mesh: Mesh) -> None:
    """Make the islands of boosted meshes bigger (or smaller) than the others."""
    if settings.detail_boost:
        boost = read(cast(FloatAttribute, mesh.attributes[ATTR_BOOST]).data, "value")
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
        if settings.even_detail:
            with EditMode(mesh, everything):
                bpy.ops.uv.average_islands_scale()
            apply_boost(mesh)
        with EditMode(mesh, everything):
            bpy.ops.uv.pack_islands(
                udim_source="CLOSEST_UDIM",
                rotate=settings.rotate_islands,
                scale=True,
                margin_method="FRACTION",
                margin=margin,
                shape_method=settings.pack_shape,
            )
        return float(np.abs(uv_areas(mesh, mesh.uv_layers[BAKED_UV])).sum())

    filled = attempt(padding)
    while filled < settings.min_uv_fill and padding * settings.texture_size >= 4:
        before = get_uv(mesh)
        more = attempt(padding / 2)
        if more < filled * 1.1:  # the padding is not the problem, the island shapes are
            set_uv(mesh, before)
            break
        filled, padding = more, padding / 2
    return padding


def find_overlaps(mesh: Mesh, everything: Bools) -> Bools:
    with EditMode(mesh, everything):
        bpy.ops.uv.select_overlap(extend=False)
    return read(mesh.polygons, "select", dtype=np.bool_)


def make_baked_uvs(mesh: Mesh) -> float:
    tolerance = 0.001  # ignore overlaps smaller than 0.1 % of the layout
    source = mesh.uv_layers[SOURCE_UV]
    original = read(source.uv, "vector", 2)
    baked = mesh.uv_layers.new(name=BAKED_UV, do_init=False)
    if baked is None:
        raise BakeError("The merged mesh has more than 8 UV maps. Remove some from the originals.")
    set_uv(mesh, original)
    mesh.uv_layers.active = baked  # the bake writes here
    mesh.uv_layers[SOURCE_UV].active_render = True  # the textures are read from here

    everything = np.ones(len(mesh.polygons), dtype=bool)
    surface = read(mesh.polygons, "area").astype(np.float64)
    if settings.uv_method == "SMART":
        unwrap = everything
    else:
        unwrap = (np.abs(uv_areas(mesh, baked)) < 1e-14) & (surface > 0)
        if surface[unwrap].sum() < tolerance * surface.sum():
            unwrap = ~everything
        elif unwrap.any():
            report.add(f"UVs: {unwrap.sum()} faces had no usable UVs and were unwrapped automatically")
    if unwrap.any():
        smart_unwrap(mesh, unwrap)
    if not settings.even_detail:
        apply_boost(mesh)  # only once. With settings.even_detail, pack() starts fresh every time
    padding = pack(mesh, everything, settings.uv_padding)

    def overlap_size(faces: Bools, areas: Floats) -> float:
        return float(areas[faces].sum() / max(float(areas.sum()), 1e-12))

    if settings.fix_overlaps:
        overlap = find_overlaps(mesh, everything)
        signed = uv_areas(mesh, mesh.uv_layers[BAKED_UV])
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
        if overlap_size(overlap, np.abs(uv_areas(mesh, mesh.uv_layers[BAKED_UV]))) > tolerance:
            smart_unwrap(mesh, overlap)
            padding = pack(mesh, everything, padding)
            report.add(f"UVs: {overlap.sum()} overlapping faces were unwrapped again")

    areas = np.abs(uv_areas(mesh, mesh.uv_layers[BAKED_UV]))
    remaining = overlap_size(find_overlaps(mesh, everything), areas)
    if remaining > tolerance:
        report.warn(
            f"{remaining:.1%} of the new UVs still overlap, so those areas may show wrong "
            f"textures. Try a {label('uv_method')} of {label('uv_method', 'SMART')}."
        )
    filled = areas.sum()
    report.add(
        f"UVs: the islands fill {filled:.0%} of the texture, padding {padding * settings.texture_size:.0f} px around each island"
    )
    if settings.even_detail:
        boosts = read(cast(FloatAttribute, mesh.attributes[ATTR_BOOST]).data, "value")
        detail = [
            f"{np.sqrt(areas[boosts == b].sum() / surface[boosts == b].sum()) * settings.texture_size:.0f}"
            + (f" (boost {b:g})" if b != 1 else "")
            for b in np.unique(boosts)
            if surface[boosts == b].sum() > 0
        ]
        report.add("UVs: texture pixels per metre: " + ", ".join(detail))
    if padding < settings.uv_padding:
        report.warn(
            f"There are too many small islands for a {label('uv_padding')} of {settings.uv_padding:g}, so it was "
            f"lowered to {padding:.4f} ({padding * settings.texture_size:.0f} px). A bigger {label('texture_size')}, or a "
            "cleaner unwrap with fewer islands, leaves room for more."
        )
    elif filled < 0.3:
        report.warn(f"The islands fill only {filled:.0%} of the texture. Their shapes do not pack well.")
    return padding


def padding_px(uv_padding: float) -> int:
    return (
        int(uv_padding * settings.texture_size) if settings.bake_padding_px == "AUTO" else int(settings.bake_padding_px)
    )


def tiling(tree: NodeTree, texture: bpy.types.ShaderNodeTexImage) -> tuple[str, float] | None:
    """The UV map an image is placed with and how often it repeats. None = not placed with UVs."""
    repeat = 1.0
    socket = next((l.from_socket for l in links_of(input_of(texture, "Vector")) if not l.is_muted), None)
    while socket:
        node = must(socket.node)
        if isinstance(node, bpy.types.ShaderNodeMapping) and not input_of(node, "Scale").is_linked:
            scale = cast(bpy.types.NodeSocketVectorXYZ, input_of(node, "Scale")).default_value
            repeat *= abs(scale[0] * scale[1])
            socket = next((l.from_socket for l in links_of(input_of(node, "Vector"))), None)
            if socket is None:
                return None
        elif isinstance(node, bpy.types.ShaderNodeUVMap):
            return node.uv_map or SOURCE_UV, repeat
        elif node.type == "TEX_COORD" and socket.name == "UV":
            break
        elif node.type == "REROUTE":
            socket = next((l.from_socket for l in links_of(input_of(node, 0))), None)
        else:
            return None
    return SOURCE_UV, repeat


def report_lost_detail(mesh: Mesh) -> None:
    """Compare the sharpness of the original textures with the new one."""
    slot = read(mesh.polygons, "material_index", dtype=np.int32)
    surface = read(mesh.polygons, "area").astype(np.float64)
    new_areas = np.abs(uv_areas(mesh, mesh.uv_layers[BAKED_UV]))
    totals: dict[str, NDArray[np.float64]] = {}
    for index, mat in enumerate(mesh.materials):
        faces = slot == index
        pixels = 0.0
        for tree in all_trees(must(mat).node_tree):
            for node in tree.nodes:
                if (
                    not isinstance(node, bpy.types.ShaderNodeTexImage)
                    or not node.image
                    or not any(s.is_linked for s in must(node.outputs))
                ):
                    continue
                placed = tiling(tree, node)
                if placed and placed[0] in mesh.uv_layers:
                    width, height = cast(Iterable[int], node.image.size)
                    area = np.abs(uv_areas(mesh, mesh.uv_layers[placed[0]]))[faces].sum()
                    pixels = max(pixels, float(area) * placed[1] * width * height)
        if pixels:
            name = must(mat)["source_name"]
            totals[name] = totals.get(name, np.zeros(3)) + (
                pixels,
                new_areas[faces].sum() * settings.texture_size**2,
                surface[faces].sum(),
            )
    lost: list[str] = []
    for name, (old_pixels, new_pixels, area) in totals.items():
        old, new = (old_pixels / max(area, 1e-12)) ** 0.5, (new_pixels / max(area, 1e-12)) ** 0.5
        report.add(f"  {name}: its texture had {old:.0f} pixels per metre, now {new:.0f}")
        if new < old * 0.5:
            lost.append(f"{name} ({old:.0f} to {new:.0f} pixels per metre)")
    if lost:
        report.warn(
            f"These lose more than half of their sharpness: {', '.join(lost)}. Raise {label('texture_size')}, or "
            f"use {label('detail_boost')} for the meshes that matter most."
        )
