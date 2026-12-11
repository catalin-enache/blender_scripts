"""5. Read the materials: for each map, the value that every material sends to it. The answer is a plain number or
colour, a node socket (textured), or None (it does not matter)."""

from collections.abc import Iterable
from dataclasses import dataclass
from typing import Final, Literal, TypedDict, TypeIs, cast

import bpy
import numpy as np
from bpy.types import Image, Material, Node, NodeSocket, NodeTree, ShaderNodeGroup

from ...shared.data import must
from ...shared.nodes import (
    Color,
    Interface,
    Numbers,
    all_trees,
    get_default,
    input_of,
    links_of,
    new_node,
    output_of,
    rgb,
    set_default,
    tree_of,
)
from .names import temp
from .report import report
from .settings import settings

GEOMETRY_NORMAL: Final = "geometry normal"  # value of a Normal input with nothing plugged in
# What a material sends to one map. Flat = the same everywhere, NodeSocket = textured.
type Flat = float | Color | Literal["geometry normal"]
type Value = Flat | NodeSocket
type Groups = tuple[ShaderNodeGroup, ...]  # the node groups we are currently inside of
type Kind = Literal["color", "number", "vector", "normal", "switch"]
# An input only matters when the input it belongs to is in use.
DEPENDS_ON = {
    "Coat Roughness": "Coat Weight",
    "Coat IOR": "Coat Weight",
    "Coat Tint": "Coat Weight",
    "Coat Normal": "Coat Weight",
    "Sheen Roughness": "Sheen Weight",
    "Sheen Tint": "Sheen Weight",
    "Subsurface Radius": "Subsurface Weight",
    "Subsurface Scale": "Subsurface Weight",
    "Subsurface IOR": "Subsurface Weight",
    "Subsurface Anisotropy": "Subsurface Weight",
    "Anisotropic Rotation": "Anisotropic",
    "Thin Film IOR": "Thin Film Thickness",
}
# What an unlit material (only an Emission shader) needs to look the same on a Principled BSDF.
UNLIT: dict[str, Flat] = {
    "Base Color": (0.0, 0.0, 0.0),
    "Specular IOR Level": 0.0,
    "Emission": (0.0, 0.0, 0.0),
    "Alpha": 1.0,
}
SHADERS = {"BSDF_DIFFUSE", "BSDF_GLOSSY", "BSDF_ANISOTROPIC", "BSDF_GLASS", "BSDF_REFRACTION"}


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
    return float(np.dot(value, (0.2126, 0.7152, 0.0722))) if isinstance(value, tuple) else value


def as_color(value: Flat) -> Color:
    """A number plugged into a colour input becomes a grey."""
    assert not isinstance(value, str)
    return value if isinstance(value, tuple) else (value, value, value)


def three(values: Numbers) -> Color:
    """The colour that Blender makes of a colour socket's or a vector socket's value: its first three floats, with 0 as
    the third of a vector of two. A colour leaves out its alpha, and a vector of four its fourth float."""
    # Measured 2026-12-11 in Blender 5.3.0: a node group's vector input of two, three or four floats, left unlinked, fed
    # a colour input inside the group, and a Cycles bake of it gave (x, y, 0), (x, y, z) and (x, y, z) (BAK-107)
    return rgb([*values, 0.0][:3])


def scaled(value: Flat, factor: float) -> Flat:
    if isinstance(value, str):
        return value
    return rgb(v * factor for v in value) if isinstance(value, tuple) else value * factor


class MaterialReader:
    def __init__(self, mat: Material) -> None:
        self.mat = mat
        self.name: str = mat["source_name"]
        self.tree = tree_of(mat)
        shader_tree = cast(bpy.types.ShaderNodeTree, self.tree)
        found = shader_tree.get_output_node("CYCLES") or shader_tree.get_output_node("ALL")
        output = cast(bpy.types.ShaderNode | None, found)  # the stubs leave out the None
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
            report.warn(
                f'Material "{self.name}" displaces the surface. That was baked into the normal '
                "map instead, so the silhouette is smoother than the original."
            )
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

        def fit(value: float | Numbers, from_vector: bool = False) -> Flat:
            """Make a constant the kind of value this input works with, as Blender does at a link. A vector's value,
            `from_vector`, becomes a number as the average of its three floats, where a colour becomes its brightness
            (`as_number`)."""
            flat = float(value) if isinstance(value, (float, int)) else three(value)
            if socket.type in {"RGBA", "VECTOR"}:
                return as_color(flat)
            # Measured 2026-12-11 in Blender 5.3.0, in a Cycles bake: a node group's vector input of (0.2, 0.6, 0.9),
            # left unlinked, gave a number input 0.5667, the average, where an RGB node of the same floats gave 0.5366,
            # the brightness. Two floats gave (x + y + 0) / 3, and four the average of the first three (BAK-108)
            return float(np.mean(flat)) if from_vector else as_number(flat)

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
                    if is_socket(value) or isinstance(value, str):
                        return value
                    return fit(value, from_vector=outer.type == "VECTOR")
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

    def vector_math(self, tree: NodeTree, operation: Literal["ADD", "SCALE"], a: Value, b: Value) -> NodeSocket:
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
                    return rgb(x * (1 - factor) + y * factor for x, y in zip(as_color(a), as_color(b)))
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
            return self.mix(
                tree, follow(input_of(node, 1)), follow(input_of(node, 2)), self.value(input_of(node, 0), groups)
            )

        if node.type == "ADD_SHADER":
            a, b = follow(input_of(node, 0)), follow(input_of(node, 1))
            if channel == "Emission" and a is not None and b is not None:
                if is_zero(a) or is_zero(b):
                    return b if is_zero(a) else a
                if not is_socket(a) and not is_socket(b):
                    return rgb(x + y for x, y in zip(as_color(a), as_color(b)))
                return self.vector_math(tree, "ADD", a, b)
            if channel == "Base Color" and a is not None and b is not None:
                report.warn(
                    f'Material "{self.name}" adds two shaders together. Only the first one was used for the colour.'
                )
            return b if a is None else a

        if node.type == "EMISSION":
            return self.times(tree, value("Color"), value("Strength")) if channel == "Emission" else None

        if node.type == "BSDF_TRANSPARENT":
            return 0.0 if channel == "Alpha" else None

        if isinstance(node, ShaderNodeGroup) and node.node_tree:
            inner = node.node_tree
            end = next(
                (n for n in inner.nodes if isinstance(n, bpy.types.NodeGroupOutput) and n.is_active_output), None
            )
            came_from = self.source(self.matching(end.inputs, output)) if end else None
            if came_from is None:
                return None
            found = self.shader(inner, came_from, channel, (*groups, node))
            return self.expose(node, must(end), found) if is_socket(found) else found

        # Any other shader: use what it has in common with the Principled BSDF.
        if node.type not in SHADERS:
            report.warn(
                f'Material "{self.name}" uses a "{node.bl_label}" node, which has no exact match '
                "in one baked material. Check how that part looks."
            )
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
                return rgb(c * number for c in as_color(color))
            if abs(number - 1) < 1e-6:
                return color
        return self.vector_math(tree, "SCALE", color, strength)

    def expose(self, group_node: ShaderNodeGroup, group_output: Node, socket: NodeSocket) -> NodeSocket:
        """Bring a value from inside a node group to the outside."""
        inner = must(group_node.node_tree)
        key = (inner.name, must(socket.node).name, socket.identifier)
        if key not in self.exposed:
            item = cast(Interface, inner.interface).new_socket(
                f"cb_{len(self.exposed)}", in_out="OUTPUT", socket_type="NodeSocketVector"
            )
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
            value = (
                self.vector_math(self.tree, "SCALE", value, 1 / scale) if is_socket(value) else scaled(value, 1 / scale)
            )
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
    limited: bool = True  # the values stay between 0 and 1
    image: Image | None = None
    directx: Image | None = None  # a normal map's copy for DirectX, which the material doesn't use
    scale: float = 1.0  # the image stores the values divided by this
    constant: Flat | None = None  # used when there is no image
    why: str = ""  # why it is baked. Empty = it is not

    @property
    def is_normal(self) -> bool:
        return self.kind == "normal"

    @property
    def images(self) -> list[Image]:
        """The images baked for the map: the one the material uses, then a normal map's copy for DirectX."""
        return [image for image in (self.image, self.directx) if image]


class ShaderModes(TypedDict, total=False):
    """The two Principled BSDF dropdowns, each with the values Blender offers."""

    distribution: Literal["GGX", "MULTI_GGX"]
    subsurface_method: Literal["BURLEY", "RANDOM_WALK", "RANDOM_WALK_SKIN", "RANDOM_WALK_LEGACY"]


def shader_modes(readers: list[MaterialReader]) -> ShaderModes:
    """The two Principled BSDF dropdowns, taken from the biggest material that has one."""
    for reader in readers:
        for tree in all_trees(reader.tree):
            for node in tree.nodes:
                if isinstance(node, bpy.types.ShaderNodeBsdfPrincipled):
                    return {"distribution": node.distribution, "subsurface_method": node.subsurface_method}
    return {}


def new_principled(tree: NodeTree, modes: ShaderModes) -> bpy.types.ShaderNodeBsdfPrincipled:
    shader = new_node(tree, bpy.types.ShaderNodeBsdfPrincipled)
    if "distribution" in modes:
        shader.distribution = modes["distribution"]
    if "subsurface_method" in modes:
        shader.subsurface_method = modes["subsurface_method"]
    return shader


def list_channels(modes: ShaderModes) -> list[Channel]:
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
            channels[socket.name] = Channel(socket.name, "number", limited=socket.bl_idname == "NodeSocketFloatFactor")
        elif socket.type == "BOOLEAN":
            channels[socket.name] = Channel(socket.name, "switch")
    channels["Emission"] = Channel("Emission", "color", limited=False)
    bpy.data.materials.remove(mat)
    first = ["Base Color", "Metallic", "Roughness", "Normal", "Emission", "Alpha"]
    return [channels.pop(n) for n in first] + list(channels.values())


def plan_channels(channels: list[Channel], readers: list[MaterialReader]) -> list[Channel]:
    """Decide which maps to bake. `readers` is sorted, the biggest material first."""
    to_bake: list[Channel] = []
    shiny = [r.name for r in readers if r.get("Anisotropic") is not None and not is_zero(r.get("Anisotropic"))]
    if shiny:
        report.warn(f"Anisotropic reflections follow the UVs, so they can look different: {', '.join(shiny)}")
    for channel in channels:
        values: dict[MaterialReader, Value | None] = {r: r.get(channel.name) for r in readers}
        textured = [r.name for r, v in values.items() if is_socket(v) or (channel.name == "Normal" and r.displacement)]
        flat: list[Flat] = [v for v in values.values() if v is not None and not is_socket(v)]
        differ = any(not same(flat[0], v) for v in flat[1:])
        channel.constant = flat[0] if flat else None
        if channel.name in settings.never_bake or channel.kind == "switch":
            if textured or differ:
                report.warn(
                    f'"{channel.name}" is not the same in all materials, but it was not baked. '
                    "The new material uses one value for everything."
                )
        elif textured:
            channel.why = "textured in " + ", ".join(dict.fromkeys(textured))
        elif differ:
            channel.why = "the materials use different values"
        elif channel.name in settings.always_bake:
            channel.why = "always baked"
        if channel.why:
            to_bake.append(channel)
    return to_bake
