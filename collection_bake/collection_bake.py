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
SOURCE_COLLECTION: str = ""  # "" = the collection you clicked in the Outliner, or type a name
SUFFIX: str = "_baked"  # added to the collection name
INCLUDE_CHILD_COLLECTIONS: bool = True  # unticked child collections are always skipped
INCLUDE_HIDDEN: bool = True  # False = skip objects that are hidden (eye, monitor or camera off)
# If the result or its texture files are already there:
# "REPLACE" = delete the previous result, overwrite its files and redo it, "STOP" = do nothing
IF_RESULT_EXISTS: Literal["STOP", "REPLACE"] = "REPLACE"

# ---- Textures ---------------------------------------------------------------
TEXTURE_SIZE: int = 2048  # 1024, 2048, 4096...
# Colour bled around each island, in pixels. "AUTO" = match the UV padding (32 px at 2048)
BAKE_PADDING_PX: int | Literal["AUTO"] = "AUTO"
# "EXTEND" = bleed the island's own colours outwards. "ADJACENT_FACES" = across a UV seam, use the
# colours of the faces on the other side instead. Try it when you can see the seams. The normal map
# gets the island's own with both
BAKE_PADDING_TYPE: Literal["EXTEND", "ADJACENT_FACES"] = "EXTEND"
SAMPLES: int = 16  # more = smoother edges between colours, slower
# .png, .tga or .tif files. All three are lossless, so the choice is what your other programs open
FILE_FORMAT: Literal["PNG", "TARGA", "TIFF"] = "PNG"
BIT_DEPTH: Literal[8, 16] = 8  # 16 = smoother gradients, bigger files, PNG and TIFF only
BIT_DEPTH_PER_MAP: dict[str, Literal[8, 16]] = {}  # exceptions, for example {"Normal": 16}
OUTPUT_FOLDER: str = "//baked_textures"  # "//" = next to the .blend
PACK_INTO_BLEND: bool = False  # True = also store the textures inside the .blend
# "OPENGL" = Blender, Unity, Godot. "DIRECTX" = Unreal
NORMAL_FORMAT: Literal["OPENGL", "DIRECTX"] = "OPENGL"

# ---- Which maps -------------------------------------------------------------
# A map is baked when at least one material has a texture on that input, or when
# the materials use different flat values. If they all share one flat value, that
# value is simply typed into the new material.
# Names are the Principled BSDF inputs: "Base Color", "Metallic", "Roughness",
# "Normal", "Alpha", "Specular IOR Level"... plus "Emission" (colour x strength).
ALWAYS_BAKE: list[str] = ["Base Color"]  # bake these even if they are one flat value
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
UV_NAME: str = "UVMap"  # the only UV map of the result: the repacked UVs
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
ROTATE_ISLANDS: bool = True  # turn islands when that packs them tighter. False = they keep their angle
# "CONCAVE" = tightest, "CONVEX" = faster, "AABB" = fastest
PACK_SHAPE: Literal["CONCAVE", "CONVEX", "AABB"] = "CONCAVE"
SMART_UV_ANGLE: float = 66.0  # degrees. For "SMART" and for parts that have no usable UVs
FIX_OVERLAPS: bool = True  # separate mirrored / stacked UVs, which cannot be baked

# ---- Meshes -----------------------------------------------------------------
APPLY_MODIFIERS: bool = True  # as seen in the viewport. False = modifiers are dropped
KEEP_SHAPE_KEYS: bool = True  # False = the current shape is frozen in
KEEP_ARMATURE: bool = True  # connect the result to the same armature
HIDE_ORIGINALS: bool = True  # hide the original collection, it sits in the same place

# =============================================================================
#  Nothing to change below this line
# =============================================================================

import os
import re
import time
from collections.abc import Iterable, Iterator, Sequence
from contextlib import contextmanager
from dataclasses import dataclass, field
from fnmatch import fnmatchcase
from math import radians
from types import TracebackType
from typing import Final, Protocol, Self, TypeIs, cast, overload

import bpy
import numpy as np
from bpy.types import (
    Collection,
    Context,
    FloatAttribute,
    FloatVectorAttribute,
    Image,
    LayerCollection,
    Material,
    Mesh,
    MeshUVLoopLayer,
    Node,
    NodeLink,
    NodeSocket,
    NodeTree,
    NodeTreeInterfaceSocket,
    Object,
    ShaderNodeGroup,
    ShaderNodeTree,
    UIPopupMenu,
    Window,
)
from mathutils import Matrix
from numpy.typing import NDArray

TAG_TEMP = "collection_bake_temp"  # working data, deleted at the end
TAG_RESULT = "collection_bake_result"  # marks a finished result, with the name of its collection
# While working there are two UV maps: the textures are read from SOURCE_UV and baked into BAKED_UV.
# At the end SOURCE_UV is deleted and BAKED_UV is renamed to UV_NAME.
SOURCE_UV = "cb_uv_source"
BAKED_UV = "cb_uv_baked"
ATTR_GENERATED = "cb_generated"
ATTR_OBJECT = "cb_object"
ATTR_NORMAL = "cb_normal"
ATTR_BOOST = "cb_boost"
OWN_ATTRIBUTES = (ATTR_GENERATED, ATTR_OBJECT, ATTR_NORMAL, ATTR_BOOST)
GEOMETRY_NORMAL: Final = "geometry normal"  # value of a Normal input with nothing plugged in

# What a material sends to one map. Flat = the same everywhere, NodeSocket = textured.
type Color = tuple[float, ...]  # red, green, blue
type Flat = float | Color | Literal["geometry normal"]
type Value = Flat | NodeSocket
type Groups = tuple[ShaderNodeGroup, ...]  # the node groups we are currently inside of
type Kind = Literal["color", "number", "vector", "normal", "switch"]

type Floats = NDArray[np.float32 | np.float64]
type Bools = NDArray[np.bool_]
type Scalar = np.float32 | np.float64 | np.int32 | np.bool_  # what the arrays hold. To mypy, np.generic is an Any
type Items[T] = bpy.types.bpy_prop_collection[T]  # only as a `type`: Blender's own class takes no [T]

EXTENSIONS = {"PNG": ".png", "TARGA": ".tga", "TIFF": ".tif"}
DATA_LISTS = ("objects", "meshes", "materials", "node_groups", "images", "shape_keys")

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
USES_UV_MAP = (bpy.types.ShaderNodeUVMap, bpy.types.ShaderNodeNormalMap, bpy.types.ShaderNodeTangent)
DISPLACEMENTS = (bpy.types.ShaderNodeDisplacement, bpy.types.ShaderNodeVectorDisplacement)
# These change with the point of view, and a texture has no point of view.
VIEW_NODES = (bpy.types.ShaderNodeFresnel, bpy.types.ShaderNodeLayerWeight, bpy.types.ShaderNodeCameraData)
VIEW_OUTPUTS = {"TEX_COORD": ("Camera", "Window", "Reflection"), "NEW_GEOMETRY": ("Incoming",)}
SHADERS = {"BSDF_DIFFUSE", "BSDF_GLOSSY", "BSDF_ANISOTROPIC", "BSDF_GLASS", "BSDF_REFRACTION"}


class BakeError(Exception):
    """A problem the user can fix. Shown without a traceback."""


@dataclass
class Report:
    lines: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    def clear(self) -> None:
        self.lines.clear()
        self.warnings.clear()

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


class Table(Protocol):
    """Vertices, faces, UVs: a list that gives one property of all its items at once."""

    def __len__(self) -> int: ...
    def foreach_get(self, attr: str, seq: NDArray[Scalar]) -> None: ...
    def foreach_set(self, attr: str, seq: NDArray[Scalar]) -> None: ...


# The type stubs (fake-bpy-module) leave the next ones out, or have them without all the values that Blender takes.


class Numbers(Protocol):
    """The value of a colour or vector socket."""

    def __len__(self) -> int: ...
    def __iter__(self) -> Iterator[float]: ...


class ImagePixels(Protocol):
    def __len__(self) -> int: ...
    def foreach_get(self, values: NDArray[np.float32]) -> None: ...
    def foreach_set(self, values: NDArray[np.float32]) -> None: ...


class ValueSocket(Protocol):
    """A socket whose value is a number, a colour or a vector."""

    default_value: float | Numbers


class Interface(Protocol):
    """The inputs and outputs of a node group."""

    def new_socket(
        self, name: str, *, in_out: Literal["INPUT", "OUTPUT"], socket_type: str
    ) -> NodeTreeInterfaceSocket: ...


class ColorSpace(Protocol):
    name: str


class RenderEngine(Protocol):
    engine: str


class CyclesSettings(Protocol):
    device: str
    samples: int
    use_adaptive_sampling: bool
    use_denoising: bool


class SelectMode(Protocol):
    mesh_select_mode: tuple[bool, bool, bool]  # vertices, edges, faces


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
    return cast(N, tree.nodes.new(kind.__name__))


def input_of(node: Node, key: str | int) -> NodeSocket:
    return node.inputs[key]


def output_of(node: Node, key: str | int) -> NodeSocket:
    return node.outputs[key]


def links_of(socket: NodeSocket) -> list[NodeLink]:
    return list(must(socket.links))


def by_name[T](items: Items[T], name: str) -> T | None:
    """items.get(name), for which the stubs give the type of something that is never found."""
    return items.get(name)


def get_default(socket: NodeSocket) -> float | Numbers:
    return cast(ValueSocket, socket).default_value


def set_default(socket: NodeSocket, value: float | Color) -> None:
    cast(ValueSocket, socket).default_value = value


def temp[T: bpy.types.ID](id_block: T) -> T:
    id_block[TAG_TEMP] = True
    return id_block


def delete_temporary() -> None:
    for list_name in DATA_LISTS:
        data = getattr(bpy.data, list_name)
        if hasattr(data, "remove"):
            for item in [i for i in data if i.library is None and i.get(TAG_TEMP)]:
                data.remove(item)


@overload
def read(collection: Table, prop: str, width: int = 1) -> NDArray[np.float32]: ...
@overload
def read[S: Scalar](collection: Table, prop: str, width: int = 1, *, dtype: type[S]) -> NDArray[S]: ...


def read[S: Scalar](
    collection: Table, prop: str, width: int = 1, dtype: type[S] | type[np.float32] = np.float32
) -> NDArray[S | np.float32]:
    """Copy one property of every item (vertices, faces, UVs...) into a numpy array."""
    values = np.empty(len(collection) * width, dtype=dtype)
    collection.foreach_get(prop, values)
    return values.reshape(-1, width) if width > 1 else values


def write(collection: Table, prop: str, values: NDArray[Scalar]) -> None:
    """The opposite of read()."""
    collection.foreach_set(prop, values.ravel())


def get_pixels(image: Image) -> NDArray[np.float32]:
    pixels = cast(ImagePixels, image.pixels)
    values = np.empty(len(pixels), dtype=np.float32)
    pixels.foreach_get(values)
    return values


def layer_path(collection: Collection, root: LayerCollection) -> list[LayerCollection]:
    """From the top of the Outliner down to a collection. Empty when it is not there."""
    if root.collection == collection:
        return [root]
    for child in root.children:
        path = layer_path(collection, child)
        if path:
            return [root, *path]
    return []


def input_names() -> list[str]:
    """Every name that can be used in the settings. Some inputs are hidden by a dropdown of the node."""
    mat = temp(bpy.data.materials.new("cb_check"))
    shader = next(n for n in tree_of(mat).nodes if n.type == "BSDF_PRINCIPLED")
    names = [
        s.name for s in shader.inputs if s.name not in {"Weight", "Tangent", "Emission Color", "Emission Strength"}
    ] + ["Emission"]
    bpy.data.materials.remove(mat)
    return names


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
    if not UV_NAME:
        raise BakeError("UV_NAME cannot be empty.")
    if not SUFFIX:
        raise BakeError("SUFFIX cannot be empty.")
    if TEXTURE_SIZE < 16 or SAMPLES < 1:
        raise BakeError("TEXTURE_SIZE must be at least 16 and SAMPLES at least 1.")
    names = input_names()
    unknown = [n for n in [*ALWAYS_BAKE, *NEVER_BAKE, *TEXTURE_NAMES, *BIT_DEPTH_PER_MAP] if n not in names]
    if unknown:
        half = len(names) // 2
        raise BakeError(
            f"Unknown map: {', '.join(unknown)}. The names are:\n{', '.join(names[:half])},\n{', '.join(names[half:])}"
        )


def padding_px(uv_padding: float) -> int:
    return int(uv_padding * TEXTURE_SIZE) if BAKE_PADDING_PX == "AUTO" else int(BAKE_PADDING_PX)


# ------------------------------------------------------------------ texture files


def saves_to_disk() -> bool:
    return bool(bpy.data.filepath) or not OUTPUT_FOLDER.startswith("//")


def texture_folder() -> str:
    return bpy.path.abspath(os.path.expanduser(OUTPUT_FOLDER))


def texture_path(result_name: str, ending: str) -> str:
    safe_name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", result_name)
    return os.path.join(texture_folder(), f"{safe_name}_{ending}{EXTENSIONS[FILE_FORMAT]}")


def texture_ending(channel_name: str) -> str:
    return TEXTURE_NAMES.get(channel_name, channel_name.replace(" ", ""))


def check_files(result_name: str) -> None:
    """Find out now that the textures cannot be saved, not after a long bake."""
    if not saves_to_disk():
        return
    folder = texture_folder()
    try:
        os.makedirs(folder, exist_ok=True)
    except OSError as problem:
        raise BakeError(f"The folder for the textures cannot be made:\n{folder}\n{problem.strerror}") from problem
    if not os.access(folder, os.W_OK):
        raise BakeError(f"Blender is not allowed to save files in this folder:\n{folder}")
    if IF_RESULT_EXISTS == "STOP":
        paths = [texture_path(result_name, texture_ending(name)) for name in input_names()]
        there = [os.path.basename(path) for path in paths if os.path.exists(path)]
        if there:
            raise BakeError(
                f"These textures already exist: {', '.join(there)}\nThey are in {folder}\n"
                "They can belong to another .blend. Use another OUTPUT_FOLDER, or set\n"
                'IF_RESULT_EXISTS = "REPLACE" to overwrite them.'
            )


# -------------------------------------------------------------- 1. find the meshes


def find_source(context: Context) -> Collection:
    view_layer = must(context.view_layer)
    if SOURCE_COLLECTION:
        source = by_name(bpy.data.collections, SOURCE_COLLECTION)
        if source is None:
            raise BakeError(f'There is no collection called "{SOURCE_COLLECTION}".')
    else:
        source = must(must(view_layer.active_layer_collection).collection)
        if source == must(context.scene).collection:
            raise BakeError(
                "Click a collection in the Outliner first, then run the script again.\n"
                "If that collection is hidden, click its eye icon first."
            )
    if source.get(TAG_RESULT):  # a baked result is selected: use the collection it came from
        original = by_name(bpy.data.collections, source[TAG_RESULT])
        if original is None:
            raise BakeError(
                f'"{source.name}" is already a baked result, and its original collection '
                f'"{source[TAG_RESULT]}" is gone.'
            )
        source = original
    path = layer_path(source, must(view_layer.layer_collection))
    if not path:
        raise BakeError(f'"{source.name}" is not in the current scene.')
    if path[-1].exclude:
        raise BakeError(f'"{source.name}" is unticked in the Outliner. Tick it first.')
    return source


def ticked_layers(layer: LayerCollection) -> list[LayerCollection]:
    """A collection and its child collections, without the ones that are unticked in the Outliner."""
    layers = [layer]
    if INCLUDE_CHILD_COLLECTIONS:
        for child in layer.children:
            if not child.exclude:
                layers += ticked_layers(child)
    return layers


@contextmanager
def open_eyes(view_layer: bpy.types.ViewLayer, source: Collection) -> Iterator[None]:
    """Show a hidden collection for a moment. Blender does not keep hidden objects up to date."""
    root = must(view_layer.layer_collection)
    path = layer_path(source, root)
    before = [
        (must(layer.collection), layer.hide_viewport, must(layer.collection).hide_viewport)
        for layer in dict.fromkeys([*path, *ticked_layers(path[-1])])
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


def find_objects(view_layer: bpy.types.ViewLayer, source: Collection) -> list[Object]:
    """All objects of the collection that take part, also the ones that are not meshes."""
    layer = layer_path(source, must(view_layer.layer_collection))[-1]
    ticked = ticked_layers(layer)
    if INCLUDE_CHILD_COLLECTIONS:
        unticked = {child.name for parent in ticked for child in parent.children if child.exclude}
        if unticked:
            report.add("Skipped because unticked in the Outliner: " + ", ".join(sorted(unticked)))
    objects = list(dict.fromkeys(ob for one in ticked for ob in must(one.collection).objects))

    cutters = hidden_cutters(objects)
    skipped = [ob.name for ob in objects if ob in cutters]
    if skipped:
        report.add("Skipped because they only cut holes in other meshes: " + ", ".join(skipped))
    objects = [ob for ob in objects if ob not in cutters]

    hidden = [ob.name for ob in objects if ob.type == "MESH" and is_hidden(ob)]
    if hidden and INCLUDE_HIDDEN:
        report.warn(f"Hidden, but included because INCLUDE_HIDDEN is True: {', '.join(hidden)}")
    elif hidden:
        report.add("Skipped because hidden: " + ", ".join(hidden))
        objects = [ob for ob in objects if not is_hidden(ob)]
    for ob in objects:
        if ob.type in {"CURVE", "SURFACE", "FONT", "META", "CURVES"}:
            report.warn(
                f'"{ob.name}" is not a mesh and was left out. Convert it to a mesh first if you want it included.'
            )
    return objects


def detail_boost(name: str) -> float:
    """The DETAIL_BOOST of an object. An exact name wins over a pattern with *."""
    if name in DETAIL_BOOST:
        return DETAIL_BOOST[name]
    return next((boost for pattern, boost in DETAIL_BOOST.items() if fnmatchcase(name, pattern)), 1.0)


def check_boost_names(names: list[str]) -> None:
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
            cache[image] = image  # only ever read, so sharing it is safe
        else:
            copy = temp(image.copy())
            if image.is_dirty:
                # Image.copy() loses pixels that were painted or baked but never saved.
                pixels = get_pixels(image)
                if len(get_pixels(copy)) == len(pixels):
                    cast(ImagePixels, copy.pixels).foreach_set(pixels)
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


def evaluated_mesh(context: Context, ob: Object) -> Mesh:
    must(context.view_layer).update()
    depsgraph = context.evaluated_depsgraph_get()
    return temp(
        bpy.data.meshes.new_from_object(ob.evaluated_get(depsgraph), preserve_all_data_layers=True, depsgraph=depsgraph)
    )


@dataclass
class KeySettings:
    """What is set on a shape key. The interpolation only matters for keys that play as a sequence."""

    value: float
    slider_min: float
    slider_max: float
    mute: bool
    lock_shape: bool
    vertex_group: str
    relative_to: str  # another shape key, "" = the first one, the basis

    def looks_like(self, other: Self) -> bool:
        """Whether both give the same shape, which a lock does not change."""
        numbers = (self.value, self.slider_min, self.slider_max), (other.value, other.slider_min, other.slider_max)
        return (
            all(abs(a - b) <= 0.0005 for a, b in zip(*numbers))  # Blender shows three decimals
            and self.mute == other.mute
            and self.vertex_group == other.vertex_group
            and self.relative_to == other.relative_to
        )


def get_key_settings(ob: Object) -> dict[str, KeySettings]:
    keys = mesh_of(ob).shape_keys
    if not keys:
        return {}
    return {
        key.name: KeySettings(
            key.value,
            key.slider_min,
            key.slider_max,
            key.mute,
            key.lock_shape,
            key.vertex_group,
            "" if key.relative_key == keys.reference_key else must(key.relative_key).name,
        )
        for key in keys.key_blocks
    }


def set_key_settings(ob: Object, settings: dict[str, KeySettings]) -> None:
    """Put the settings back on shape keys that a modifier or a join made anew."""
    keys = mesh_of(ob).shape_keys
    if not keys:
        return
    for key in keys.key_blocks:
        wanted = settings[key.name]
        # Blender cuts the value to the range, and each end of the range to the other one. A new key has
        # 0 to 1, so start from the widest range that Blender allows.
        key.slider_min, key.slider_max = -10, 10
        key.value, key.slider_min, key.slider_max = wanted.value, wanted.slider_min, wanted.slider_max
        key.mute, key.lock_shape, key.vertex_group = wanted.mute, wanted.lock_shape, wanted.vertex_group
        relative = by_name(keys.key_blocks, wanted.relative_to)
        if relative:  # otherwise it is on the basis already
            key.relative_key = relative


def apply_modifiers(context: Context, ob: Object, name: str, can_play: bool) -> None:
    """Apply modifiers (and keep shape keys when possible). can_play = shape keys that play as a sequence can stay."""
    keys = mesh_of(ob).shape_keys
    has_modifiers = any(m.show_viewport for m in ob.modifiers)
    keep_keys = KEEP_SHAPE_KEYS
    if keys and keep_keys and not keys.use_relative and (has_modifiers or not can_play):
        keep_keys = False
        report.warn(
            f'The shape keys of "{name}" play as a sequence, which gets lost when modifiers are applied or meshes '
            "are joined. The current shape was frozen in. Tick Relative first if you want to keep the keys."
        )
    if keys and keep_keys:
        if keys.animation_data:
            report.warn(
                f'The shape keys of "{name}" are animated or driven. The shapes are kept, '
                "but the animation and drivers may need to be added again."
            )
        if ob.show_only_shape_key and ob.active_shape_key:
            report.warn(
                f'"{name}" only shows its shape key "{ob.active_shape_key.name}". The result shows all of them, each at '
                "its value. Turn off Solo Active Shape Key first to see how that looks."
            )
        if not has_modifiers:
            ob.modifiers.clear()
            return
        # Look at one key at a time through the modifiers, then rebuild the keys on the result.
        settings = get_key_settings(ob)
        pinned, active = ob.show_only_shape_key, ob.active_shape_key_index
        ob.show_only_shape_key = True
        shapes: list[tuple[str, Mesh]] = []
        for index, key in enumerate(keys.key_blocks):
            ob.active_shape_key_index = index
            key.mute, key.vertex_group = False, ""  # the whole shape: the result mutes and weights it again
            shapes.append((key.name, evaluated_mesh(context, ob)))
        ob.show_only_shape_key, ob.active_shape_key_index = pinned, active
        coordinates = [read(mesh.vertices, "co", 3) for _, mesh in shapes]
        ob.modifiers.clear()
        ob.data = shapes[0][1]
        for (key_name, _), co in zip(shapes, coordinates):
            if len(co) != len(coordinates[0]):
                report.warn(
                    f'Shape key "{key_name}" of "{name}" was lost: a modifier gives it a different number of vertices.'
                )
                continue
            write(ob.shape_key_add(name=key_name, from_mix=False).data, "co", co)
        set_key_settings(ob, settings)
        for _, mesh in shapes[1:]:
            bpy.data.meshes.remove(mesh)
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
        elif not APPLY_MODIFIERS:
            ob.modifiers.remove(modifier)

    part = make_part(original, matrix, mesh_of(ob), detail_boost(original.name))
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
        if maker.type != "EMPTY" and not APPLY_MODIFIERS:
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
    boost = detail_boost(instance.source.name)
    part = make_part(
        instance.source, instance.matrix, measured, boost if boost != 1 else detail_boost(instance.maker.name)
    )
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
        raise BakeError(f'"{part.name}" uses too many UV maps (Blender allows 8).')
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
            raise BakeError(f'There are no meshes to bake in "{source.name}".')
        check_boost_names([ob.name for ob in [*meshes, *(i.source for i in instances)]])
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
    if rig.armatures and rig.not_rigged and KEEP_ARMATURE:
        names = list(dict.fromkeys(rig.not_rigged))
        report.warn(
            "These are not rigged, so they stay behind when the armature moves the rest: "
            + ", ".join(names[:10])
            + ("..." if len(names) > 10 else "")
        )
    done = [clone for clone in clones if clone]
    if not done:
        raise BakeError("None of the meshes has any faces.")
    return done, rig


# --------------------------------------------------------------------- 3. merge


def joined_key_settings(objects: list[Object]) -> dict[str, KeySettings]:
    """Joining makes one shape key of all those with the same name. It is set as on the first mesh that has it."""
    first: dict[str, tuple[str, KeySettings]] = {}
    for ob in objects:
        for index, (name, settings) in enumerate(get_key_settings(ob).items()):
            mesh_name, used = first.setdefault(name, (ob["source_name"], settings))
            if index and not settings.looks_like(used):  # 0 = the basis, which always looks the same
                report.warn(
                    f'The shape key "{name}" is not set the same on every mesh that has it. The result has '
                    f'one key for all of them, set as on "{mesh_name}". Give them the same settings '
                    "first if you want another."
                )
    return {name: settings for name, (_, settings) in first.items()}


def merge(context: Context, objects: list[Object]) -> Object:
    merged = objects[0]
    view_layer = must(context.view_layer)
    for ob in view_layer.objects:
        ob.select_set(ob in objects)
    view_layer.objects.active = merged
    if len(objects) > 1:
        settings = joined_key_settings(objects)
        bpy.ops.object.join()
        set_key_settings(merged, settings)  # Blender forgets some of them, like mute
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

    def __exit__(self, *_: type[BaseException] | BaseException | TracebackType | None) -> None:
        bpy.ops.object.mode_set(mode="OBJECT")


def smart_unwrap(mesh: Mesh, faces: Bools) -> None:
    with EditMode(mesh, faces):
        bpy.ops.uv.smart_project(
            angle_limit=radians(SMART_UV_ANGLE), island_margin=0.001, correct_aspect=False, scale_to_bounds=False
        )


def get_uv(mesh: Mesh) -> Floats:
    return read(mesh.uv_layers[BAKED_UV].uv, "vector", 2)


def set_uv(mesh: Mesh, uv: Floats) -> None:
    write(mesh.uv_layers[BAKED_UV].uv, "vector", uv)


def apply_boost(mesh: Mesh) -> None:
    """Make the islands of boosted meshes bigger (or smaller) than the others."""
    if DETAIL_BOOST:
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
        if EVEN_DETAIL:
            with EditMode(mesh, everything):
                bpy.ops.uv.average_islands_scale()
            apply_boost(mesh)
        with EditMode(mesh, everything):
            bpy.ops.uv.pack_islands(
                udim_source="CLOSEST_UDIM",
                rotate=ROTATE_ISLANDS,
                scale=True,
                margin_method="FRACTION",
                margin=margin,
                shape_method=PACK_SHAPE,
            )
        return float(np.abs(uv_areas(mesh, mesh.uv_layers[BAKED_UV])).sum())

    filled = attempt(padding)
    while filled < MIN_UV_FILL and padding * TEXTURE_SIZE >= 4:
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
        apply_boost(mesh)  # only once. With EVEN_DETAIL, pack() starts fresh every time
    padding = pack(mesh, everything, UV_PADDING)

    def overlap_size(faces: Bools, areas: Floats) -> float:
        return float(areas[faces].sum() / max(float(areas.sum()), 1e-12))

    if FIX_OVERLAPS:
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
            'textures. Try UV_METHOD = "SMART".'
        )
    filled = areas.sum()
    report.add(
        f"UVs: the islands fill {filled:.0%} of the texture, padding {padding * TEXTURE_SIZE:.0f} px around each island"
    )
    if EVEN_DETAIL:
        boosts = read(cast(FloatAttribute, mesh.attributes[ATTR_BOOST]).data, "value")
        detail = [
            f"{np.sqrt(areas[boosts == b].sum() / surface[boosts == b].sum()) * TEXTURE_SIZE:.0f}"
            + (f" (boost {b:g})" if b != 1 else "")
            for b in np.unique(boosts)
            if surface[boosts == b].sum() > 0
        ]
        report.add("UVs: texture pixels per metre: " + ", ".join(detail))
    if padding < UV_PADDING:
        report.warn(
            f"There are too many small islands for UV_PADDING = {UV_PADDING}, so it was lowered "
            f"to {padding:.4f} ({padding * TEXTURE_SIZE:.0f} px). A bigger TEXTURE_SIZE, or a "
            "cleaner unwrap with fewer islands, leaves room for more."
        )
    elif filled < 0.3:
        report.warn(f"The islands fill only {filled:.0%} of the texture. Their shapes do not pack well.")
    return padding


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
                new_areas[faces].sum() * TEXTURE_SIZE**2,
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
            f"These lose more than half of their sharpness: {', '.join(lost)}. Raise TEXTURE_SIZE, or "
            "use DETAIL_BOOST for the meshes that matter most."
        )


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

        def fit(value: float | Numbers) -> Flat:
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
            return self.mix(
                tree, follow(input_of(node, 1)), follow(input_of(node, 2)), self.value(input_of(node, 0), groups)
            )

        if node.type == "ADD_SHADER":
            a, b = follow(input_of(node, 0)), follow(input_of(node, 1))
            if channel == "Emission" and a is not None and b is not None:
                if is_zero(a) or is_zero(b):
                    return b if is_zero(a) else a
                if not is_socket(a) and not is_socket(b):
                    return tuple(x + y for x, y in zip(as_color(a), as_color(b)))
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
            found = self.shader(inner, came_from, channel, groups + (node,))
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
                return tuple(c * number for c in as_color(color))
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
    scale: float = 1.0  # the image stores the values divided by this
    constant: Flat | None = None  # used when there is no image
    why: str = ""  # why it is baked. Empty = it is not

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
        if channel.name in NEVER_BAKE or channel.kind == "switch":
            if textured or differ:
                report.warn(
                    f'"{channel.name}" is not the same in all materials, but it was not baked. '
                    "The new material uses one value for everything."
                )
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


def bake_into(image: Image, readers: list[MaterialReader], kind: Literal["EMIT", "NORMAL"], margin: int) -> None:
    for reader in readers:
        reader.aim_at(image)
    # The normal_ settings only matter when kind is "NORMAL"
    done = bpy.ops.object.bake(
        type=kind,
        margin=margin,
        margin_type=BAKE_PADDING_TYPE,
        use_clear=True,
        use_selected_to_active=False,
        target="IMAGE_TEXTURES",
        save_mode="INTERNAL",
        uv_layer=BAKED_UV,
        normal_space="TANGENT",
        normal_r="POS_X",
        normal_g="NEG_Y" if NORMAL_FORMAT == "DIRECTX" else "POS_Y",
        normal_b="POS_Z",
    )
    if "FINISHED" not in done:
        raise BakeError("Blender stopped the bake before it was finished. Nothing was changed.")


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
    ending = texture_ending(channel.name)
    deep = BIT_DEPTH_PER_MAP.get(channel.name, BIT_DEPTH) == 16
    image = temp(new_image(f"{result_name}_{ending}", TEXTURE_SIZE, deep, channel.kind != "color"))
    if channel.kind == "color" and deep:
        cast(ColorSpace, image.colorspace_settings).name = "sRGB"
    image["cb_ending"] = ending
    bake_into(image, readers, "NORMAL" if channel.is_normal else "EMIT", margin)
    channel.image = image


# ------------------------------------------------------------- 7. the new material


def build_material(channels: list[Channel], biggest: Material, modes: dict[str, str]) -> Material:
    mat = temp(bpy.data.materials.new("cb_result"))
    tree = tree_of(mat)
    links = tree.links
    tree.nodes.clear()
    for name in (
        "surface_render_method",
        "use_backface_culling",
        "use_transparency_overlap",
        "use_raytrace_refraction",
        "thickness_mode",
    ):
        setattr(mat, name, getattr(biggest, name))
    output = new_node(tree, bpy.types.ShaderNodeOutputMaterial)
    output.location = (400, 0)
    shader = new_principled(tree, modes)
    links.new(output_of(shader, 0), input_of(output, "Surface"))
    baked = [c for c in channels if c.image]
    uv = new_node(tree, bpy.types.ShaderNodeUVMap)
    uv.uv_map = UV_NAME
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
            normal = new_node(tree, bpy.types.ShaderNodeNormalMap)
            normal.uv_map = UV_NAME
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


def save_images(images: list[Image], result_name: str) -> None:
    """Save the textures. The final files are only touched once every texture is safely on disk."""
    unsaved = ""
    if not saves_to_disk():
        unsaved = "The .blend was never saved, so there is no folder for the textures."
    else:
        parts: list[tuple[Image, str, str]] = []
        try:
            for image in images:
                path = texture_path(result_name, image["cb_ending"])
                parts.append((image, path + ".part", path))
                image.filepath_raw = path + ".part"
                image.file_format = FILE_FORMAT
                image.save()
            keep_other_textures(images, {path for _, _, path in parts})
            for image, part, path in parts:
                os.replace(part, path)
                relative = bpy.data.filepath and OUTPUT_FOLDER.startswith("//")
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
    if unsaved or PACK_INTO_BLEND:
        for image in images:
            if not image.packed_file:
                image.pack()


def keep_other_textures(ours: list[Image], paths: set[str]) -> None:
    """If something else in this .blend uses a file we are about to overwrite, store its version inside."""
    for image in bpy.data.images:
        if (
            image not in ours
            and image.source == "FILE"
            and not image.packed_file
            and image.filepath
            and os.path.normpath(bpy.path.abspath(image.filepath)) in {os.path.normpath(p) for p in paths}
            and os.path.exists(bpy.path.abspath(image.filepath))
        ):
            image.pack()


def delete_result(collection: Collection, result_name: str, new_images: list[Image]) -> None:
    """Delete the previous result, but not copies of it that the user kept."""
    old = next((ob for ob in collection.objects if ob.name == result_name and ob.get(TAG_RESULT)), None)
    if old is None:
        return
    mesh = mesh_of(old)
    materials = [mat for mat in mesh.materials if mat and mat.get(TAG_RESULT)]
    images = {
        node.image
        for mat in materials
        for node in tree_of(mat).nodes
        if isinstance(node, bpy.types.ShaderNodeTexImage) and node.image and node.image.get(TAG_RESULT)
    }
    bpy.data.objects.remove(old)
    if not mesh.users:
        bpy.data.meshes.remove(mesh)
    for mat in materials:
        if not mat.users:
            bpy.data.materials.remove(mat)
    for image in images:
        used_by = bpy.data.user_map(subset=[image])[image]
        if any(isinstance(user, (Material, NodeTree)) for user in used_by):
            continue  # a copy the user kept still needs it
        new = next((n for n in new_images if image.name == f"{result_name}_{n['cb_ending']}"), None)
        if new:
            image.user_remap(new)  # an open Image Editor now shows the new texture
        bpy.data.images.remove(image)


# -------------------------------------------------------------------- put it together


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
    cycles.samples = SAMPLES
    cycles.use_adaptive_sampling = False
    cycles.use_denoising = False
    studio.frame_set(scene.frame_current)
    studio.tool_settings.use_uv_select_sync = True
    cast(SelectMode, studio.tool_settings).mesh_select_mode = (False, False, True)
    return studio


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
    report.add()
    report.add(f"BAKED at {TEXTURE_SIZE} px, {margin} px padding")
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


def clean_mesh(mesh: Mesh, material: Material) -> None:
    """Leave only the new material and the new UVs on the merged mesh."""
    mesh.materials.clear()
    mesh.materials.append(material)
    write(mesh.polygons, "material_index", np.zeros(len(mesh.polygons), dtype=np.int32))
    for name in [l.name for l in mesh.uv_layers if l.name != BAKED_UV]:
        mesh.uv_layers.remove(mesh.uv_layers[name])
    mesh.uv_layers[BAKED_UV].name = UV_NAME
    mesh.uv_layers[UV_NAME].active_render = True
    mesh.uv_layers.active = mesh.uv_layers[UV_NAME]
    for name in OWN_ATTRIBUTES:
        mesh.attributes.remove(mesh.attributes[name])
    mesh.update()


def attach(result: Object, rig: Rig) -> None:
    """Connect the result to the armature, or to the parent that the originals had."""
    if KEEP_ARMATURE and rig.armatures:
        if len(rig.armatures) > 1:
            report.warn(
                "The meshes use more than one armature: "
                + ", ".join(a.name for a in rig.armatures)
                + ". The result is connected to all."
            )
        for armature in rig.armatures:
            modifier = result.modifiers.new(armature.name, "ARMATURE")
            cast(bpy.types.ArmatureModifier, modifier).object = armature
    parent = rig.armatures[0] if KEEP_ARMATURE and rig.armatures else rig.parent
    if parent:
        result.parent = parent
        result.matrix_parent_inverse = parent.matrix_world.inverted_safe()


def bake_collection(context: Context, window: Window) -> str:
    started = time.time()
    check_settings()
    scene, view_layer = must(context.scene), must(context.view_layer)
    if context.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")
    source = find_source(context)
    result_name = source.name + SUFFIX
    existing = by_name(bpy.data.collections, result_name)
    if existing and IF_RESULT_EXISTS == "STOP":
        raise BakeError(
            f'"{result_name}" already exists. Delete or rename it, or set '
            'IF_RESULT_EXISTS = "REPLACE" at the top of the script.'
        )
    check_files(result_name)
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
        images = [c.image for c in channels if c.image]
        save_images(images, result_name)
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
    if HIDE_ORIGINALS:
        layer_path(source, root)[-1].hide_viewport = True
        source.hide_render = True
        report.add(f'"{source.name}" is now hidden. Click its eye and camera icons to see it again.')
    if merged.visible_get():
        merged.select_set(True)
        view_layer.objects.active = merged
    report.add(f"Finished in {time.time() - started:.0f} seconds")
    return result_name


def show_message(title: str, lines: list[str], icon: Literal["INFO", "ERROR"]) -> None:
    if bpy.app.background:
        return

    def draw(self: UIPopupMenu, _context: Context) -> None:
        for line in lines:
            must(self.layout).label(text=line)

    must(bpy.context.window_manager).popup_menu(draw, title=title, icon=icon)


def main() -> str | None:
    report.clear()
    context = bpy.context
    window = context.window or must(context.window_manager).windows[0]
    try:
        result_name = bake_collection(context, window)
    except BakeError as problem:
        print("[Collection Bake] STOPPED:", problem)
        show_message("Collection Bake stopped", str(problem).split("\n"), "ERROR")
        return None
    text = by_name(bpy.data.texts, result_name + "_report") or bpy.data.texts.new(result_name + "_report")
    text.clear()
    text.write(report.text())
    summary = [f"Done: {result_name}"]
    summary += [f"{len(report.warnings)} warning(s):"] + report.warnings if report.warnings else []
    summary += [f'Details: "{text.name}" in the Text Editor']
    show_message("Collection Bake", summary, "INFO")
    return result_name


if __name__ == "__main__":
    main()
