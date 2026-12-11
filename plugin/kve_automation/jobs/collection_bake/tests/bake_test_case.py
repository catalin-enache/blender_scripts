"""What the tests of Collection Bake have in common: building small scenes, setting the job's properties, baking with
its operator, measuring."""

import contextlib
import importlib
import io
import math
import shutil
import tempfile
from collections.abc import Iterable, Mapping
from pathlib import Path
from typing import TYPE_CHECKING, Literal, Protocol, cast, overload

import bpy
import numpy as np
from bpy.types import (
    ID,
    Armature,
    Collection,
    Image,
    Material,
    Mesh,
    Node,
    NodeSocket,
    NodeTree,
    Object,
    Scene,
    ShaderNodeTexImage,
    ShapeKey,
    ShapeKeyPoint,
    SunLight,
    ViewLayer,
    bpy_prop_array,
    bpy_prop_collection,
    bpy_prop_collection_idprop,
)
from mathutils import Vector
from numpy.typing import NDArray

from plugin_test_case import MODULE, PluginTestCase, must

if TYPE_CHECKING:  # the job's own types. The tests load the plugin themselves (PluginTestCase.load)
    from bpy.stub_internal.rna_enums import OperatorReturnItems

    from plugin.kve_automation.jobs.collection_bake.bake import CyclesSettings, RenderEngine
    from plugin.kve_automation.jobs.collection_bake.materials import Channel, MaterialReader
    from plugin.kve_automation.jobs.collection_bake.settings import (
        KVE_PG_collection_bake,
        KVE_PG_mesh_boost,
        MapKind,
        MapRow,
        SettingRow,
        Settings,
        TableName,
        TickList,
    )
    from plugin.kve_automation.shared.arrays import ImagePixels, Table
    from plugin.kve_automation.shared.nodes import Interface, ValueSocket
    from plugin.kve_automation.shared.report import Report

type Pixels = NDArray[np.float32]
type Rgb = tuple[float, float, float]
type ValueAndRange = tuple[float, float, float]  # of a shape key: the value, the minimum and the maximum
type Setting = float | str | list[str] | Mapping[str, float | str]
type ModifierKind = Literal["ARMATURE", "BOOLEAN", "MIRROR", "NODES", "SUBSURF", "WELD"]

JOB = MODULE + ".jobs.collection_bake"  # the job's package, under the name the tests load the plugin by
BAKE = ("kve", "collection_bake")  # the job's Bake button's operator, `bpy.ops.kve.collection_bake`
RESULT = "collection_bake_result"  # the tag of a bake's result, `TAG_RESULT` in the job's `names.py`
# The job's properties, as the tests set them: small and fast (AABB packs less tightly, but at once), and independent
# of the properties' defaults. Each value is of the property's own type, such as "8" for the dropdown of the bit depth,
# and a list or a mapping gives the rows of a table: Detail Boost's by the names of their meshes
SETTINGS: dict[str, Setting] = {
    "suffix": "_baked",
    "suffix_in_file_names": True,
    "if_result_exists": "STOP",
    "texture_size": "512",  # before UV Padding: picking a size sets it
    "bake_padding_auto": True,
    "bake_padding_px": 32,
    "bake_padding_type": "EXTEND",
    "samples": 1,
    "color_file_format": "PNG",  # before its options: a change of it takes them to their defaults
    "color_bit_depth": "8",
    "color_quality": 90,
    "data_file_format": "PNG",
    "data_bit_depth": "8",
    "normal_file_format": "PNG",
    "normal_bit_depth": "8",
    "bit_depth_per_map": {},
    "pack_into_blend": False,
    "always_bake": ["Base Color"],
    "never_bake": [],
    "texture_names": {},
    "uv_padding": 0.016,
    "min_uv_fill": 0.35,
    "uv_name": "UVMap",
    "uv_method": "REPACK",
    "even_detail": True,
    "detail_boost": {},
    "rotate_islands": True,
    "pack_shape": "AABB",
    "smart_uv_angle": math.radians(66.0),
    "fix_overlaps": True,
    "apply_modifiers": True,
    "keep_shape_keys": True,
    "keep_armature": True,
    "hide_originals": True,
}
RED: Rgb = (1.0, 0.0, 0.0)
GREEN: Rgb = (0.0, 1.0, 0.0)
BLUE: Rgb = (0.0, 0.0, 1.0)


# Blender can leave a lot of things empty. In the tests they are always there, or the test should fail.


def mesh_of(ob: Object) -> Mesh:
    assert isinstance(ob.data, Mesh)
    return ob.data


def material_of(ob: Object) -> Material:
    return must(mesh_of(ob).materials[0])


def tree_of(mat: Material) -> NodeTree:
    return must(mat.node_tree)


def view_layer() -> ViewLayer:
    return must(bpy.context.view_layer)


def scene() -> Scene:
    return must(bpy.context.scene)


def cycles() -> "CyclesSettings":
    return cast("CyclesSettings", scene().cycles)


def numbers(vector: Vector | bpy_prop_array) -> list[float]:
    """A location, colour or any other Blender vector as a normal list."""
    return list(cast(Iterable[float], vector))


def get_number(socket: NodeSocket) -> float:
    value = cast("ValueSocket", socket).default_value
    assert isinstance(value, float)
    return value


def set_value(socket: NodeSocket, value: float | tuple[float, ...]) -> None:
    cast("ValueSocket", socket).default_value = value


def add_group_socket(group: NodeTree, name: str, in_out: Literal["INPUT", "OUTPUT"], kind: str) -> None:
    """kind is the end of the Blender name, like "Color" or "Shader"."""
    cast("Interface", group.interface).new_socket(name, in_out=in_out, socket_type="NodeSocket" + kind)


def add_modifier(ob: Object, kind: ModifierKind, **properties: float | Object | NodeTree) -> None:
    modifier = ob.modifiers.new(kind, kind)
    for name, value in properties.items():
        setattr(modifier, name, value)


def add_shape_keys(ob: Object, keys: Mapping[str, ValueAndRange]) -> None:
    ob.shape_key_add(name="Basis", from_mix=False)
    for name, (value, low, high) in keys.items():
        key = ob.shape_key_add(name=name, from_mix=False)
        key.slider_min, key.slider_max = -10, 10  # or Blender cuts what is set next to 0 to 1
        key.value, key.slider_min, key.slider_max = value, low, high


def shape_keys(ob: Object) -> dict[str, ValueAndRange]:
    """Without the first one, the basis."""
    keys = must(mesh_of(ob).shape_keys).key_blocks[1:]
    return {key.name: (round(key.value, 4), round(key.slider_min, 4), round(key.slider_max, 4)) for key in keys}


def points(key: ShapeKey) -> "bpy_prop_collection[ShapeKeyPoint]":
    return cast("bpy_prop_collection[ShapeKeyPoint]", key.data)


def moved(ob: Object, location: Rgb = (0, 0, 0), rotation: Rgb = (0, 0, 0), scale: Rgb = (1, 1, 1)) -> Object:
    ob.location, ob.rotation_euler, ob.scale = location, rotation, scale
    return ob


def set_property(group: "KVE_PG_collection_bake", name: str, value: Setting, column: str = "") -> None:
    """Sets one of the job's properties. A list or a mapping gives the rows of a table: one row per name, with the
    mapping's value in the row's `column`, the table's in the job's `COLUMNS`. A row of Detail Boost holds the mesh of
    that name."""
    if isinstance(value, int | float | str):
        setattr(group, name, value)
        return
    if name == "detail_boost":
        group.detail_boost.clear()
        for key in value:
            boosted = group.detail_boost.add()
            boosted.mesh = bpy.data.objects[key]
            boosted.boost = float(value[key]) if isinstance(value, Mapping) else 1.0
        return
    rows: bpy_prop_collection_idprop[SettingRow] = getattr(group, name)
    rows.clear()
    for key in value:
        row = rows.add()
        row.name = key
        if isinstance(value, Mapping):
            setattr(row, column, value[key])


class ObjectSocket(Protocol):
    """A socket whose value is an object, which the stubs don't know."""

    default_value: Object | None


class ViewSettings(Protocol):
    """The stubs have no name of a view transform."""

    view_transform: str


class Bake(Protocol):
    """The operator of the job's Bake button, which the stubs don't know."""

    def __call__(self) -> "set[OperatorReturnItems]": ...

    def poll(self) -> bool: ...


class AddPrimitive(Protocol):
    """An operator that adds a mesh, such as `bpy.ops.mesh.primitive_cube_add`, as the tests call it: the stubs type
    each one, but not one looked up by its name."""

    def __call__(self, *, location: tuple[float, float, float], **options: float) -> "set[OperatorReturnItems]": ...


class JobSettings(Protocol):
    """What the tests use of the job's `settings.py`: its properties on a Scene, and the settings a bake reads."""

    settings: "Settings"
    MAPS: list[str]
    TICK_LISTS: "tuple[TickList, ...]"
    COLUMNS: "dict[TableName, str]"

    def properties(self, scene: Scene) -> "KVE_PG_collection_bake": ...

    def map_kind(self, map_name: str) -> "MapKind": ...

    def label(self, name: str, value: str = "") -> str: ...

    def load(self, group: "KVE_PG_collection_bake") -> None: ...

    def set_row_map(self, row: "MapRow", number: int) -> None: ...

    def poll_row_mesh(self, row: "KVE_PG_mesh_boost", ob: Object) -> bool: ...


class JobReport(Protocol):
    """The job's `report.py`, which holds the report of the last bake."""

    report: "Report"


class JobMaps(Protocol):
    """The job's `maps.py`, whose `bake_channel` bakes one map. The `bpy` a test patches by name is outside it."""

    def bake_channel(
        self, channel: "Channel", readers: "list[MaterialReader]", result_name: str, margin: int
    ) -> None: ...


if TYPE_CHECKING:  # mypy checks the protocols against the job: a change of a member they name fails the check
    from plugin.kve_automation.jobs.collection_bake import maps, report, settings

    _settings: JobSettings = settings
    _report: JobReport = report
    _maps: JobMaps = maps


def bake_button() -> Bake:
    category, name = BAKE
    operator: Bake = getattr(getattr(bpy.ops, category), name)
    return operator


# The table of brightness that libjpeg scales by a JPEG's quality, in the order a JPEG file holds it
JPEG_TABLE = [
    *(16, 11, 12, 14, 12, 10, 16, 14, 13, 14, 18, 17, 16, 19, 24, 40, 26, 24, 22, 22, 24, 49, 35, 37, 29, 40, 58, 51),
    *(61, 60, 57, 51, 56, 55, 64, 72, 92, 78, 64, 68, 87, 69, 55, 56, 80, 109, 81, 87, 95, 98, 103, 104, 103, 62, 77),
    *(113, 121, 112, 100, 120, 92, 101, 103, 99),
]


def jpeg_table(quality: int) -> list[int]:
    """The table of brightness that libjpeg writes into a JPEG of a quality, from 1 to 100: each quality has its own."""
    scale = 5000 // quality if quality < 50 else 200 - 2 * quality
    return [min(max((value * scale + 50) // 100, 1), 255) for value in JPEG_TABLE]


def saved_as(path: Path) -> str:
    """What an image file holds: its format and bit depth, and a JPEG's quality and the blocks it keeps colour in, as
    "PNG 16 bit" or "JPEG 8 bit, quality 90, colour in 16 px blocks".

    - A JPEG's quality is the one whose table of brightness is the file's (`jpeg_table`), or 0 for none.
    - A JPEG keeps colour in blocks of 8 of its colour's pixels, which are the image's pixels across as many times as
      brightness is sampled more finely than colour."""
    data = path.read_bytes()
    if data.startswith(b"\x89PNG"):
        return f"PNG {data[24]} bit"  # the bit depth, in the header
    assert data.startswith(b"\xff\xd8"), f"{path.name} is neither a PNG nor a JPEG"
    bits, block, at = 0, 0, 2
    table: list[int] = []
    while data[at + 1] != 0xDA:  # each part of the file, up to the image itself
        if data[at + 1] == 0xDB and not table:  # the first table, brightness's
            table = list(data[at + 5 : at + 69])
        elif data[at + 1] == 0xC0:  # the frame: its bit depth, then the sampling of brightness and of colour across
            bits = data[at + 4]
            block = 8 * (data[at + 11] >> 4) // (data[at + 14] >> 4)
        at += 2 + int.from_bytes(data[at + 2 : at + 4], "big")
    quality = next((quality for quality in range(1, 101) if jpeg_table(quality) == table), 0)
    return f"JPEG {bits} bit, quality {quality}, colour in {block} px blocks"


class BakeTestCase(PluginTestCase):
    """Every test starts with an empty file that has one collection, "Hero", and the plugin registered."""

    def setUp(self) -> None:
        self.warnings: list[str] = []
        self.lines: list[str] = []
        self.output = io.StringIO()
        super().setUp()
        self.settings: JobSettings = importlib.import_module(JOB + ".settings")
        self.job_report: JobReport = importlib.import_module(JOB + ".report")
        self.maps: JobMaps = importlib.import_module(JOB + ".maps")
        self.folder = Path(tempfile.mkdtemp(prefix="collection_bake_test_"))
        self.addCleanup(shutil.rmtree, self.folder, ignore_errors=True)
        self.hero = self.add_collection("Hero")
        self.select_collection("Hero")

    # ------------------------------------------------------------- bake

    def set_settings(self, **settings: Setting) -> None:
        """Sets the job's properties on the Scene: the tests' own (SETTINGS), each test's own folder for the textures,
        then what the test asks."""
        group = self.settings.properties(scene())
        self.fill_defaults()  # Always Bake changes from its default row, as it does in the panel
        columns = {str(table): column for table, column in self.settings.COLUMNS.items()}
        for name, value in {**SETTINGS, "output_folder": str(self.folder / "textures"), **settings}.items():
            self.assertIn(name, group.bl_rna.properties.keys(), f"the job has no property called {name}")
            set_property(group, name, value, columns.get(name, ""))

    def fill_defaults(self) -> None:
        """Writes Always Bake's default row into it while it never changed, as a button of the list would."""
        self.settings.properties(scene()).fill_default_rows("always_bake")

    def press_bake(self) -> bool:
        """Presses Bake: whether the bake finished. What it printed is in `self.output`."""
        self.output = io.StringIO()
        with contextlib.redirect_stdout(self.output):
            return bake_button()() == {"FINISHED"}

    def bake(self, **settings: Setting) -> Object:
        """The result of a bake with the tests' settings and the test's own."""
        self.set_settings(**settings)
        return self.baked()

    def baked(self) -> Object:
        """The result of a bake with the properties as they are."""
        self.assertTrue(self.press_bake(), f"the bake stopped: {self.output.getvalue()[-400:]}")
        self.warnings, self.lines = list(self.job_report.report.warnings), list(self.job_report.report.lines)
        result = must(view_layer().objects.active)  # a bake leaves its result active
        self.assertTrue(result.get(RESULT), f"{result.name} is no result of a bake")
        return result

    def assertStops(self, reason: str, **settings: Setting) -> None:
        self.set_settings(**settings)
        self.assertStopped(reason)

    def assertStopped(self, reason: str) -> None:
        """Presses Bake with the properties as they are: the bake stops, and says why."""
        self.assertFalse(self.press_bake(), "the bake should have stopped")
        self.assertIn(reason, self.output.getvalue())

    def assertWarned(self, *words: str) -> None:
        self.assertTrue(
            any(all(word in warning for word in words) for warning in self.warnings),
            f"no warning with {words} in {self.warnings}",
        )

    def assertNoWarnings(self) -> None:
        self.assertEqual(self.warnings, [])

    # ------------------------------------------------------------- build a scene

    def add_collection(self, name: str, parent: Collection | None = None) -> Collection:
        collection = bpy.data.collections.new(name)
        (parent or must(scene().collection)).children.link(collection)
        return collection

    def select_collection(self, name: str) -> None:
        view_layer().active_layer_collection = self.layer(name)

    @staticmethod
    def layer(name: str) -> bpy.types.LayerCollection:
        """The eye and the tick of a collection in the Outliner."""
        return must(view_layer().layer_collection).children[name]

    def add_mesh(
        self,
        kind: str,
        name: str,
        x: float = 0,
        material: Material | None = None,
        collection: Collection | None = None,
        smooth: bool = False,
        **options: float,
    ) -> Object:
        """kind is the end of a bpy.ops.mesh.primitive_..._add operator."""
        add: AddPrimitive = getattr(bpy.ops.mesh, f"primitive_{kind}_add")
        add(location=(x, 0, 0), **options)
        ob = must(view_layer().objects.active)
        ob.name = name
        for old in list(ob.users_collection):
            old.objects.unlink(ob)
        (collection or self.hero).objects.link(ob)
        if material:
            mesh_of(ob).materials.append(material)
        if smooth:
            mesh_of(ob).shade_smooth()
        return ob

    def add_empty(self, name: str, collection: Collection | None = None) -> Object:
        empty = bpy.data.objects.new(name, None)
        (collection or self.hero).objects.link(empty)
        return empty

    def add_rig(self) -> Object:
        rig = bpy.data.objects.new("Rig", bpy.data.armatures.new("Rig"))
        self.hero.objects.link(rig)
        view_layer().objects.active = rig
        bpy.ops.object.mode_set(mode="EDIT")
        bone = cast(Armature, rig.data).edit_bones.new("Bone")
        bone.head, bone.tail = (0, 0, -1), (0, 0, 3)
        bpy.ops.object.mode_set(mode="OBJECT")
        return rig

    def add_material(self, name: str, color: Rgb = (0.8, 0.8, 0.8), **inputs: float | tuple[float, ...]) -> Material:
        """inputs are Principled BSDF inputs, with _ instead of spaces."""
        mat = bpy.data.materials.new(name)
        shader = self.shader(mat)
        set_value(shader.inputs["Base Color"], (*color, 1))
        for key, value in inputs.items():
            set_value(shader.inputs[key.replace("_", " ")], value)
        return mat

    @staticmethod
    def shader(mat: Material) -> Node:
        return next(n for n in tree_of(mat).nodes if n.type == "BSDF_PRINCIPLED")

    @staticmethod
    def material_output(mat: Material) -> Node:
        return next(n for n in tree_of(mat).nodes if n.type == "OUTPUT_MATERIAL")

    @staticmethod
    def add_node(mat: Material, kind: str, **properties: str | Image | NodeTree) -> Node:
        node = tree_of(mat).nodes.new("ShaderNode" + kind)
        for name, value in properties.items():
            setattr(node, name, value)
        return node

    @staticmethod
    def link(mat: Material, output: NodeSocket, target: NodeSocket) -> None:
        tree_of(mat).links.new(output, target)

    def add_texture(self, mat: Material, image: Image, target: str = "Base Color", **properties: str) -> Node:
        node = self.add_node(mat, "TexImage", image=image, **properties)
        self.link(mat, node.outputs["Color"], self.shader(mat).inputs[target])
        return node

    def add_normal_map(self, mat: Material, image: Image) -> None:
        texture = self.add_node(mat, "TexImage", image=image)
        normal = self.add_node(mat, "NormalMap")
        self.link(mat, texture.outputs["Color"], normal.inputs["Color"])
        self.link(mat, normal.outputs["Normal"], self.shader(mat).inputs["Normal"])

    def make_image(self, name: str, pixels: Pixels, is_data: bool = False) -> Image:
        height, width = pixels.shape[:2]
        image = bpy.data.images.new(name, width, height)
        must(image.colorspace_settings).is_data = is_data
        full = np.ones((height, width, 4), dtype=np.float32)
        full[..., : pixels.shape[2]] = pixels
        cast("ImagePixels", image.pixels).foreach_set(full.ravel())
        image.update()
        return image

    def checker(self, name: str = "checker", size: int = 256, fields: int = 8) -> Image:
        v, u = np.mgrid[0:size, 0:size]
        mask = ((u * fields // size + v * fields // size) % 2)[..., None]
        return self.make_image(name, (mask * (0.9, 0.35, 0.1) + (1 - mask) * (0.1, 0.25, 0.8)).astype(np.float32))

    def waves(self, name: str = "waves", size: int = 256) -> Image:
        """A normal map with soft waves."""
        v, u = np.mgrid[0:size, 0:size] / size
        normal = np.stack([0.5 * np.sin(u * 50), 0.5 * np.cos(v * 35), np.ones_like(u)], axis=-1)
        normal /= np.linalg.norm(normal, axis=-1, keepdims=True)
        return self.make_image(name, (normal * 0.5 + 0.5).astype(np.float32), is_data=True)

    def add_geometry_nodes(self, ob: Object, keep_mesh: bool = True, copied: Object | None = None) -> None:
        """Put a small cube on every vertex of a mesh, as instances, or a copy of another object."""
        group = bpy.data.node_groups.new("Scatter", "GeometryNodeTree")
        add_group_socket(group, "Geometry", "INPUT", "Geometry")
        add_group_socket(group, "Geometry", "OUTPUT", "Geometry")
        new, link = group.nodes.new, group.links.new
        start, end, join = new("NodeGroupInput"), new("NodeGroupOutput"), new("GeometryNodeJoinGeometry")
        scatter = new("GeometryNodeInstanceOnPoints")
        if copied:
            info = new("GeometryNodeObjectInfo")
            cast(ObjectSocket, info.inputs["Object"]).default_value = copied
            set_value(info.inputs["As Instance"], True)
            link(info.outputs["Geometry"], scatter.inputs["Instance"])
        else:
            cube = new("GeometryNodeMeshCube")
            set_value(cube.inputs["Size"], (0.2, 0.2, 0.2))
            link(cube.outputs["Mesh"], scatter.inputs["Instance"])
        link(start.outputs[0], scatter.inputs["Points"])
        link(scatter.outputs[0], join.inputs[0])
        if keep_mesh:
            link(start.outputs[0], join.inputs[0])
        link(join.outputs[0], end.inputs[0])
        add_modifier(ob, "NODES", node_group=group)

    # ------------------------------------------------------------- measure

    @staticmethod
    def everything() -> dict[str, set[str]]:
        """The names of the data-blocks in the file, by their list in `bpy.data`: its objects, meshes, materials,
        images, node groups, scenes and collections."""
        data = bpy.data
        lists: dict[str, Iterable[ID]] = {
            "objects": data.objects,
            "meshes": data.meshes,
            "materials": data.materials,
            "images": data.images,
            "node_groups": data.node_groups,
            "scenes": data.scenes,
            "collections": data.collections,
        }
        return {name: {item.name for item in items} for name, items in lists.items()}

    @overload
    @staticmethod
    def values(items: "Table", name: str, width: int = 1) -> NDArray[np.float32]: ...
    @overload
    @staticmethod
    def values(items: "Table", name: str, width: int = 1, *, dtype: type[np.int32]) -> NDArray[np.int32]: ...
    @staticmethod
    def values(
        items: "Table", name: str, width: int = 1, dtype: type[np.float32 | np.int32] = np.float32
    ) -> NDArray[np.float32 | np.int32]:
        result = np.empty(len(items) * width, dtype=dtype)
        items.foreach_get(name, result)
        return result.reshape(-1, width) if width > 1 else result

    def pixels(self, image: Image) -> Pixels:
        pixels, (width, height) = cast("ImagePixels", image.pixels), cast(Iterable[int], image.size)
        result = np.empty(len(pixels), dtype=np.float32)
        pixels.foreach_get(result)
        return result.reshape(height, width, -1)

    def colors_in(self, image: Image, at_least: float = 0.02) -> set[Rgb]:
        """The colours that fill at least 2 % of an image, rounded to one decimal."""
        colors, counts = np.unique(self.pixels(image)[..., :3].reshape(-1, 3).round(1), axis=0, return_counts=True)
        least = at_least * counts.sum()
        return {
            (round(float(r), 1), round(float(g), 1), round(float(b), 1))
            for (r, g, b), count in zip(colors, counts, strict=True)
            if count > least
        }

    def baked_maps(self, result: Object) -> dict[str, Image]:
        """The textures of the new material, by the end of their names."""
        images = [
            must(node.image) for node in tree_of(material_of(result)).nodes if isinstance(node, ShaderNodeTexImage)
        ]
        return {image.name.removeprefix(result.name + "_"): image for image in images}

    @staticmethod
    def corners(ob: Object) -> NDArray[np.float64]:
        """Where the vertices are, with the modifiers and shape keys as they are set."""
        view_layer().update()
        shown = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
        return np.array([numbers(shown.matrix_world @ vertex.co) for vertex in mesh_of(shown).vertices])

    def uvs(self, mesh: Mesh) -> NDArray[np.float32]:
        return self.values(must(mesh.uv_layers.active).uv, "vector", 2)

    @staticmethod
    def set_uvs(mesh: Mesh, uvs: NDArray[np.float32]) -> None:
        must(mesh.uv_layers.active).uv.foreach_set("vector", uvs.ravel())

    def uv_triangles(self, mesh: Mesh) -> NDArray[np.float32]:
        mesh.calc_loop_triangles()
        triangles: NDArray[np.float32] = self.uvs(mesh)[self.values(mesh.loop_triangles, "loops", 3, dtype=np.int32)]
        return triangles

    def uv_coverage(self, mesh: Mesh, size: int = 512) -> NDArray[np.int32]:
        """How many triangles cover each pixel of the texture."""
        count = np.zeros((size, size), dtype=np.int32)
        for a, b, c in self.uv_triangles(mesh).astype(np.float64) * size:
            x0, y0 = np.floor(np.minimum(np.minimum(a, b), c)).astype(int).clip(0, size - 1)
            x1, y1 = np.ceil(np.maximum(np.maximum(a, b), c)).astype(int).clip(0, size - 1)
            y, x = np.mgrid[y0 : y1 + 1, x0 : x1 + 1] + 0.5
            sides = [(q[0] - p[0]) * (y - p[1]) - (q[1] - p[1]) * (x - p[0]) for p, q in ((a, b), (b, c), (c, a))]
            count[y0 : y1 + 1, x0 : x1 + 1] += (np.min(sides, axis=0) > 1e-6) | (np.max(sides, axis=0) < -1e-6)
        return count

    def assertNoOverlap(self, mesh: Mesh) -> None:
        coverage = self.uv_coverage(mesh)
        self.assertLess((coverage > 1).sum() / max(int((coverage > 0).sum()), 1), 0.002, "UV islands overlap")

    def density(self, result: Object, x_from: float, x_to: float) -> float:
        """Texture pixels per metre of the faces between two x positions, for a 1000 px texture."""
        mesh = mesh_of(result)
        center = self.values(mesh.polygons, "center", 3)[:, 0]
        triangles = self.uv_triangles(mesh).astype(np.float64)
        u, v = triangles[:, 1] - triangles[:, 0], triangles[:, 2] - triangles[:, 0]
        area = np.abs(u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]) / 2
        face = self.values(mesh.loop_triangles, "polygon_index", dtype=np.int32)
        wanted = (center > x_from) & (center < x_to)
        surface = self.values(mesh.polygons, "area")[wanted].sum()
        return float(math.sqrt(area[wanted[face]].sum() / surface) * 1000)

    # ------------------------------------------------------------- compare the look

    def add_stage(self) -> None:
        """A camera, a light and render settings that are the same for every picture."""
        camera = moved(
            bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera")), (1.5, -9, 1.5), (math.radians(82), 0, 0)
        )
        light = cast(SunLight, bpy.data.lights.new("Sun", "SUN"))
        light.energy = 3
        for ob in (camera, moved(bpy.data.objects.new("Sun", light), rotation=(0.7, 0.3, 0))):
            must(scene().collection).objects.link(ob)
        scene().camera, scene().world = camera, bpy.data.worlds.new("World")
        render = scene().render
        cast("RenderEngine", render).engine = "CYCLES"
        cycles().samples, cycles().use_denoising = 32, False
        render.resolution_x = render.resolution_y = 160
        render.image_settings.file_format = "PNG"
        cast(ViewSettings, scene().view_settings).view_transform = "Standard"

    def picture(self) -> Pixels:
        if scene().camera is None:
            self.add_stage()
        path = str(self.folder / "picture.png")
        must(scene().render).filepath = path
        bpy.ops.render.render(write_still=True)
        image = bpy.data.images.load(path)
        result = self.pixels(image)[..., :3].copy()
        bpy.data.images.remove(image)
        return result

    def assertLooksTheSame(self, limit: float = 2.5, **settings: Setting) -> Object:
        """Render the originals, bake, render the result. limit = average difference, out of 255."""
        before = self.picture()
        result = self.bake(**{"texture_size": "1024", "samples": 4, **settings})
        after = self.picture()
        on_object = np.abs(before - before[1, 1]).max(axis=-1) > 0.02
        self.assertGreater(on_object.mean(), 0.02, "nothing to see in the picture")
        difference = np.abs(before - after).max(axis=-1)[on_object] * 255
        self.assertLess(difference.mean(), limit)
        self.assertLess((difference > 40).mean(), 0.04, "parts of it look clearly different")
        return result
