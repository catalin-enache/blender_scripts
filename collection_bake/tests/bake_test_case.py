"""What the tests of collection_bake have in common: building small scenes, baking them, measuring."""

import contextlib
import importlib.util
import io
import math
import shutil
import sys
import tempfile
import unittest
from collections.abc import Iterable, Mapping
from pathlib import Path
from typing import TYPE_CHECKING, Literal, Protocol, cast, overload

import bpy
import numpy as np
from bpy.types import (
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
)
from mathutils import Vector
from numpy.typing import NDArray

if TYPE_CHECKING:  # the script's own types. The tests load the script themselves (BakeTestCase.load)
    from collection_bake.collection_bake import (
        Channel,
        CyclesSettings,
        ImagePixels,
        Interface,
        MaterialReader,
        RenderEngine,
        Report,
        Table,
        ValueSocket,
    )

type Pixels = NDArray[np.float32]
type Rgb = tuple[float, float, float]
type ValueAndRange = tuple[float, float, float]  # of a shape key: the value, the minimum and the maximum
type Setting = float | str | list[str] | Mapping[str, float | str]
type ModifierKind = Literal["ARMATURE", "BOOLEAN", "MIRROR", "NODES", "SUBSURF", "WELD"]

SCRIPT = Path(__file__).resolve().parents[1] / "collection_bake.py"
# Small and fast (AABB packs less tightly, but at once), and independent of what is typed at the top of
# the script at the moment.
SETTINGS: dict[str, Setting] = {
    "SOURCE_COLLECTION": "",
    "SUFFIX": "_baked",
    "INCLUDE_CHILD_COLLECTIONS": True,
    "INCLUDE_HIDDEN": True,
    "IF_RESULT_EXISTS": "STOP",
    "TEXTURE_SIZE": 256,
    "BAKE_PADDING_PX": "AUTO",
    "BAKE_PADDING_TYPE": "EXTEND",
    "SAMPLES": 1,
    "FILE_FORMAT": "PNG",
    "BIT_DEPTH": 8,
    "BIT_DEPTH_PER_MAP": {},
    "PACK_INTO_BLEND": False,
    "NORMAL_FORMAT": "OPENGL",
    "ALWAYS_BAKE": ["Base Color"],
    "NEVER_BAKE": [],
    "TEXTURE_NAMES": {"Base Color": "BaseColor"},
    "UV_PADDING": 0.016,
    "MIN_UV_FILL": 0.35,
    "UV_NAME": "UVMap",
    "UV_METHOD": "REPACK",
    "EVEN_DETAIL": True,
    "DETAIL_BOOST": {},
    "ROTATE_ISLANDS": True,
    "PACK_SHAPE": "AABB",
    "SMART_UV_ANGLE": 66.0,
    "FIX_OVERLAPS": True,
    "APPLY_MODIFIERS": True,
    "KEEP_SHAPE_KEYS": True,
    "KEEP_ARMATURE": True,
    "HIDE_ORIGINALS": True,
}
RED: Rgb = (1.0, 0.0, 0.0)
GREEN: Rgb = (0.0, 1.0, 0.0)
BLUE: Rgb = (0.0, 0.0, 1.0)


# Blender can leave a lot of things empty. In the tests they are always there, or the test should fail.


def must[T](value: T | None) -> T:
    assert value is not None
    return value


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


class ViewSettings(Protocol):
    """The stubs have no name of a view transform."""

    view_transform: str


class Script(Protocol):
    """What the tests call or read of the script's module. The settings, which `load` sets by name, and the `bpy` a
    test patches by name, are outside it."""

    report: "Report"

    def bake_channel(
        self, channel: "Channel", readers: "list[MaterialReader]", result_name: str, margin: int
    ) -> None: ...

    def main(self) -> str | None: ...


if TYPE_CHECKING:  # mypy checks the protocol against the script: a change of a member it names fails the check
    from collection_bake import collection_bake

    _script: Script = collection_bake


class BakeTestCase(unittest.TestCase):
    """Every test starts with an empty file that has one collection, "Hero"."""

    def setUp(self) -> None:
        self.warnings: list[str] = []
        self.lines: list[str] = []
        self.output = io.StringIO()
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.folder = Path(tempfile.mkdtemp(prefix="collection_bake_test_"))
        self.addCleanup(shutil.rmtree, self.folder, ignore_errors=True)
        self.hero = self.add_collection("Hero")
        self.select_collection("Hero")

    # ------------------------------------------------------------- run the script

    def load(self, **settings: Setting) -> Script:
        """The script as a module, with the settings from above unless the test asks for others."""
        spec = importlib.util.spec_from_file_location("collection_bake", SCRIPT)
        assert spec and spec.loader
        module = importlib.util.module_from_spec(spec)
        sys.modules["collection_bake"] = module
        spec.loader.exec_module(module)
        for name, value in {**SETTINGS, "OUTPUT_FOLDER": str(self.folder / "textures"), **settings}.items():
            self.assertTrue(hasattr(module, name), f"the script has no setting called {name}")
            setattr(module, name, value)
        return module

    def run_script(self, module: Script) -> str | None:
        self.output = io.StringIO()
        with contextlib.redirect_stdout(self.output):
            return module.main()

    def bake(self, **settings: Setting) -> Object:
        module = self.load(**settings)
        name = self.run_script(module)
        self.assertIsNotNone(name, f"the script stopped: {self.output.getvalue()[-400:]}")
        self.warnings, self.lines = module.report.warnings, module.report.lines
        return bpy.data.objects[str(name)]

    def assertStops(self, reason: str, **settings: Setting) -> None:
        self.assertIsNone(self.run_script(self.load(**settings)), "the script should have stopped")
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
        getattr(bpy.ops.mesh, f"primitive_{kind}_add")(location=(x, 0, 0), **options)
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

    def add_geometry_nodes(self, ob: Object, keep_mesh: bool = True) -> None:
        """Put a small cube on every vertex of a mesh, as instances."""
        group = bpy.data.node_groups.new("Scatter", "GeometryNodeTree")
        add_group_socket(group, "Geometry", "INPUT", "Geometry")
        add_group_socket(group, "Geometry", "OUTPUT", "Geometry")
        new, link = group.nodes.new, group.links.new
        start, end, join = new("NodeGroupInput"), new("NodeGroupOutput"), new("GeometryNodeJoinGeometry")
        scatter, cube = new("GeometryNodeInstanceOnPoints"), new("GeometryNodeMeshCube")
        set_value(cube.inputs["Size"], (0.2, 0.2, 0.2))
        link(start.outputs[0], scatter.inputs["Points"])
        link(cube.outputs["Mesh"], scatter.inputs["Instance"])
        link(scatter.outputs[0], join.inputs[0])
        if keep_mesh:
            link(start.outputs[0], join.inputs[0])
        link(join.outputs[0], end.inputs[0])
        add_modifier(ob, "NODES", node_group=group)

    # ------------------------------------------------------------- measure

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
        result = self.bake(**{"TEXTURE_SIZE": 1024, "SAMPLES": 4, **settings})
        after = self.picture()
        on_object = np.abs(before - before[1, 1]).max(axis=-1) > 0.02
        self.assertGreater(on_object.mean(), 0.02, "nothing to see in the picture")
        difference = np.abs(before - after).max(axis=-1)[on_object] * 255
        self.assertLess(difference.mean(), limit)
        self.assertLess((difference > 40).mean(), 0.04, "parts of it look clearly different")
        return result
