"""Tests of the job Collection Bake of the plugin KVE Automation. Run them with run_tests.py, in the top folder of the
repo."""

import ast
import contextlib
import errno
import importlib
import io
import math
import os
import re
import shutil
import warnings
from collections.abc import Callable, Sequence
from pathlib import Path
from types import SimpleNamespace
from typing import TYPE_CHECKING, Literal, Protocol, cast
from unittest import mock

import bpy
import numpy as np
from bpy.types import (
    BlenderRNA,
    BoolProperty,
    ByteColorAttribute,
    CollectionProperty,
    EnumProperty,
    FloatColorAttribute,
    FloatProperty,
    Image,
    IntProperty,
    Menu,
    NodeSocketColor,
    NodeTreeInterfaceSocketVector,
    Object,
    Panel,
    PointerProperty,
    ShaderNodeBsdfPrincipled,
    ShaderNodeNormalMap,
    ShaderNodeTexImage,
    StringProperty,
    Struct,
    UILayout,
)

from bake_test_case import (
    BAKE,
    BLUE,
    GREEN,
    JOB,
    RED,
    RESULT,
    SETTINGS,
    BakeTestCase,
    Pixels,
    Rgb,
    Setting,
    ValueAndRange,
    add_group_socket,
    add_modifier,
    add_shape_keys,
    bake_button,
    cycles,
    get_number,
    material_of,
    mesh_of,
    numbers,
    points,
    saved_as,
    scene,
    set_value,
    shape_keys,
    tree_of,
    view_layer,
)
from plugin_test_case import (
    MODULE,
    PICK_FOLDER,
    RESET,
    RESET_ALL,
    RESET_TYPE,
    Click,
    Described,
    Draw,
    Layout,
    Row,
    confirmation,
    copied,
    draw,
    list_items,
    must,
    pressed,
    walk,
)

if TYPE_CHECKING:  # the job's own types. The tests load the plugin themselves (PluginTestCase.load)
    from bpy.ops import _BPyOpsSubModOp  # the stubs' type of an operator of `bpy.ops`, which Blender doesn't name
    from bpy.stub_internal.rna_enums import IconItems, OperatorReturnItems

    from plugin.kve_automation.jobs.collection_bake.operators import Action
    from plugin.kve_automation.jobs.collection_bake.settings import (
        KVE_PG_collection_bake,
        KVE_PG_mesh_boost,
        MapRow,
        MapTable,
        Rows,
        TableName,
        TextureSize,
        TickList,
    )
    from plugin.kve_automation.shared.report import KVE_PG_report

# The settings of the textures' file formats: each kind of map's format, then the format's options
FORMATS = [
    "color_file_format",
    "color_bit_depth",
    "color_quality",
    "data_file_format",
    "data_bit_depth",
    "normal_file_format",
    "normal_bit_depth",
]


class Result(BakeTestCase):
    """What you get, and what must stay as it was."""

    def two_parts(self) -> None:
        box = self.add_mesh("cube", "Box", 0, self.add_material("Red", RED))
        box.scale, box.rotation_euler = (1, 0.5, 2), (0.3, 0.2, 0.1)
        self.add_mesh("uv_sphere", "Ball", 4, self.add_material("Blue", BLUE))

    def test_one_object_with_one_material_named_after_the_collection(self) -> None:
        self.two_parts()
        result = self.bake()
        self.assertEqual(result.name, "Hero_baked")
        self.assertEqual(mesh_of(result).name, "Hero_baked")
        self.assertEqual([must(m).name for m in mesh_of(result).materials], ["Hero_baked"])
        self.assertEqual([o.name for o in bpy.data.collections["Hero_baked"].objects], ["Hero_baked"])
        self.assertEqual(len(mesh_of(result).polygons), 6 + 32 * 16)
        self.assertNoWarnings()

    def test_originals_do_not_change(self) -> None:
        def fingerprint(ob: Object) -> list[Sequence[str | list[float] | tuple[str, str]]]:
            mesh, materials = mesh_of(ob), [must(slot.material) for slot in ob.material_slots]
            return [
                ob.name,
                [numbers(ob.matrix_world[row]) for row in range(4)],
                [m.type for m in ob.modifiers],
                [m.name for m in materials],
                [layer.name for layer in mesh.uv_layers],
                [a.name for a in mesh.attributes],
                [numbers(v.co) for v in mesh.vertices],
                [(node.type, node.name) for m in materials for node in tree_of(m).nodes],
            ]

        self.two_parts()
        add_modifier(bpy.data.objects["Ball"], "SUBSURF")
        view_layer().update()
        before = [fingerprint(ob) for ob in self.hero.objects]
        self.bake()
        self.assertEqual([fingerprint(ob) for ob in self.hero.objects], before)

    def test_nothing_temporary_is_left(self) -> None:
        self.two_parts()
        before = self.everything()
        self.bake()
        new = {name: names - before[name] for name, names in self.everything().items()}
        self.assertEqual(
            new,
            {
                "objects": {"Hero_baked"},
                "meshes": {"Hero_baked"},
                "materials": {"Hero_baked"},
                "images": {"Hero_baked_BaseColor"},
                "node_groups": set(),
                "scenes": set(),
                "collections": {"Hero_baked"},
            },
        )
        self.assertEqual([a.name for a in bpy.data.meshes["Hero_baked"].attributes if a.name.startswith("cb_")], [])

    def test_result_is_in_the_same_place_with_clean_transforms(self) -> None:
        self.two_parts()
        view_layer().update()
        corners = np.array([ob.matrix_world @ v.co for ob in self.hero.objects for v in mesh_of(ob).vertices])
        result = self.bake()
        self.assertEqual((numbers(result.location), numbers(result.scale)), ([0, 0, 0], [1, 1, 1]))
        new = self.values(mesh_of(result).vertices, "co", 3)
        np.testing.assert_allclose([new.min(0), new.max(0)], [corners.min(0), corners.max(0)], atol=1e-4)

    def test_render_settings_of_the_user_stay(self) -> None:
        self.two_parts()
        before, engine = scene(), scene().render.engine
        cycles().samples = 77
        self.bake()
        self.assertEqual((scene(), cycles().samples, scene().render.engine), (before, 77, engine))

    def test_only_the_result_is_selected(self) -> None:
        # A hidden original that stays selected ends up in "export selected objects".
        self.two_parts()
        for ob in self.hero.objects:
            ob.select_set(True)
        result = self.bake()
        self.assertEqual([ob.name for ob in bpy.data.objects if ob.select_get()], [result.name])
        self.assertTrue(self.layer("Hero").hide_viewport)

    def test_originals_stay_visible_if_you_want(self) -> None:
        self.two_parts()
        self.bake(hide_originals=False)
        self.assertFalse(self.layer("Hero").hide_viewport)
        self.assertFalse(self.hero.hide_render)

    def test_a_second_bake_starts_a_new_report(self) -> None:
        self.two_parts()
        self.set_settings(if_result_exists="REPLACE")
        self.press_bake()
        first = len(self.job_report.report.lines)
        self.press_bake()
        self.assertEqual(len(self.job_report.report.lines), first)


class Maps(BakeTestCase):
    """Which maps are baked, and what is in them."""

    def test_colour_in_one_material_and_normals_in_the_other_gives_both_maps(self) -> None:
        color, bumpy = self.add_material("Color"), self.add_material("Bumpy")
        self.add_texture(color, self.checker())
        self.add_normal_map(bumpy, self.waves())
        self.add_mesh("cube", "A", 0, color)
        self.add_mesh("cube", "B", 4, bumpy)
        self.assertEqual(set(self.baked_maps(self.bake())), {"BaseColor", "Normal_GL"})

    def test_a_value_shared_by_all_materials_is_typed_in(self) -> None:
        for index, color in enumerate((RED, BLUE)):
            self.add_mesh("cube", f"Box{index}", index * 4, self.add_material(f"M{index}", color, Roughness=0.35))
        result = self.bake()
        self.assertEqual(set(self.baked_maps(result)), {"BaseColor"})
        self.assertAlmostEqual(get_number(self.shader(material_of(result)).inputs["Roughness"]), 0.35)

    def test_the_result_keeps_the_distribution_and_subsurface_method_of_the_principled_bsdf(self) -> None:
        mat = self.add_material("Skin")
        shader = cast(ShaderNodeBsdfPrincipled, self.shader(mat))
        # a new node's, which the result's would keep if the bake didn't set them
        self.assertEqual((shader.distribution, shader.subsurface_method), ("MULTI_GGX", "RANDOM_WALK"))
        shader.distribution, shader.subsurface_method = "GGX", "RANDOM_WALK_SKIN"
        self.add_mesh("cube", "Box", 0, mat)
        result = cast(ShaderNodeBsdfPrincipled, self.shader(material_of(self.bake())))
        self.assertEqual((result.distribution, result.subsurface_method), ("GGX", "RANDOM_WALK_SKIN"))

    def test_different_values_are_baked(self) -> None:
        self.add_mesh("cube", "A", 0, self.add_material("A", RED, Metallic=0.0))
        self.add_mesh("cube", "B", 4, self.add_material("B", BLUE, Metallic=1.0))
        maps = self.baked_maps(self.bake())
        self.assertEqual(set(maps), {"BaseColor", "Metallic"})
        self.assertLessEqual({RED, BLUE}, self.colors_in(maps["BaseColor"]))
        self.assertIn((1.0, 1.0, 1.0), self.colors_in(maps["Metallic"]))
        self.assertTrue(must(maps["Metallic"].colorspace_settings).is_data)

    def test_never_bake_and_always_bake(self) -> None:
        self.add_mesh("cube", "A", 0, self.add_material("A", RED, Roughness=0.2))
        self.add_mesh("cube", "B", 4, self.add_material("B", BLUE, Roughness=0.9))
        result = self.bake(never_bake=["Roughness"], always_bake=["Metallic"])
        self.assertEqual(set(self.baked_maps(result)), {"BaseColor", "Metallic"})
        self.assertWarned("Roughness", "not baked")

    def test_bright_emission_keeps_its_strength(self) -> None:
        lamp = self.add_material("Lamp", Emission_Color=(*GREEN, 1), Emission_Strength=5.0)
        self.add_mesh("cube", "Lamp", 0, lamp)
        self.add_mesh("cube", "Dark", 4, self.add_material("Dark"))
        result = self.bake()
        self.assertIn(GREEN, self.colors_in(self.baked_maps(result)["Emission"]))
        self.assertAlmostEqual(get_number(self.shader(material_of(result)).inputs["Emission Strength"]), 5)

    def test_numbers_in_colour_inputs_and_colours_in_number_inputs(self) -> None:
        mat = self.add_material("Mixed up", Emission_Strength=1.0)
        value, color = self.add_node(mat, "Value"), self.add_node(mat, "RGB")
        set_value(value.outputs[0], 0.5)
        set_value(color.outputs[0], (0.25, 0.25, 0.25, 1))
        self.link(mat, value.outputs[0], self.shader(mat).inputs["Emission Color"])
        self.link(mat, color.outputs[0], self.shader(mat).inputs["Roughness"])
        self.add_mesh("cube", "Box", 0, mat)
        shader = self.shader(material_of(self.bake()))
        self.assertAlmostEqual(get_number(shader.inputs["Roughness"]), 0.25, 3)
        emission = cast(NodeSocketColor, shader.inputs["Emission Color"]).default_value
        self.assertAlmostEqual(numbers(emission)[0], 0.5, 3)

    def grouped(self, kind: Literal["Color", "Vector"], values: tuple[float, ...], target: str) -> None:
        """A box whose material is a node group with a Principled BSDF in it. The group's input of `kind` holds
        `values`, left unlinked, and feeds the shader's `target` inside the group. A vector input holds as many floats
        as `values` has."""
        group = bpy.data.node_groups.new("Grouped", "ShaderNodeTree")
        add_group_socket(group, "Value", "INPUT", kind)
        add_group_socket(group, "Shader", "OUTPUT", "Shader")
        if kind == "Vector":
            cast(NodeTreeInterfaceSocketVector, must(group.interface).items_tree["Value"]).dimensions = len(values)
        start, end = group.nodes.new("NodeGroupInput"), group.nodes.new("NodeGroupOutput")
        inside = group.nodes.new("ShaderNodeBsdfPrincipled")
        group.links.new(start.outputs[0], inside.inputs[target])
        group.links.new(inside.outputs[0], end.inputs[0])
        mat = self.add_material("Grouped")
        node = self.add_node(mat, "Group", node_tree=group)
        set_value(node.inputs[0], values)
        self.link(mat, node.outputs[0], self.material_output(mat).inputs["Surface"])
        self.add_mesh("cube", "Box", 0, mat)

    def test_a_node_groups_vector_of_two_floats_bakes_into_a_colour_as_blender_takes_it(self) -> None:
        # a node group's vector input can hold two floats: Blender takes them with 0 as the third
        self.grouped("Vector", (0.2, 0.6), "Base Color")
        shader = self.shader(material_of(self.bake(always_bake=[])))
        color = cast(NodeSocketColor, shader.inputs["Base Color"]).default_value
        self.assertEqual([round(value, 4) for value in numbers(color)], [0.2, 0.6, 0.0, 1.0])

    def test_a_node_groups_vector_of_two_floats_bakes_into_a_number_as_blender_takes_it(self) -> None:
        # the average of its two floats and a third of 0
        self.grouped("Vector", (0.2, 0.6), "Roughness")
        self.assertAlmostEqual(get_number(self.shader(material_of(self.bake())).inputs["Roughness"]), 0.8 / 3, 4)

    def test_a_vector_bakes_into_a_number_as_the_average_of_its_three_floats(self) -> None:
        # where a colour gives its brightness (test_numbers_in_colour_inputs_and_colours_in_number_inputs): 0.5366 here
        self.grouped("Vector", (0.2, 0.6, 0.9), "Roughness")
        self.assertAlmostEqual(get_number(self.shader(material_of(self.bake())).inputs["Roughness"]), 1.7 / 3, 4)

    def test_shader_inside_a_node_group(self) -> None:
        self.grouped("Color", (*GREEN, 1), "Base Color")
        self.assertIn(GREEN, self.colors_in(self.baked_maps(self.bake())["BaseColor"]))

    def test_a_painted_texture_that_was_never_saved(self) -> None:
        # Image.copy() loses such pixels, so a careless clone would bake black.
        mat = self.add_material("Painted")
        image = self.make_image("Painted", np.full((32, 32, 3), GREEN, dtype=np.float32))
        self.add_texture(mat, image)
        self.add_mesh("cube", "Box", 0, mat)
        self.assertIn(GREEN, self.colors_in(self.baked_maps(self.bake())["BaseColor"]))
        self.assertTrue(image.is_dirty)
        self.assertAlmostEqual(self.pixels(image)[0, 0, 1], 1.0)

    def test_vertex_colours_with_the_same_name_but_stored_differently(self) -> None:
        kinds: tuple[tuple[Literal["POINT", "CORNER"], Literal["FLOAT_COLOR", "BYTE_COLOR"], Rgb], ...] = (
            ("POINT", "FLOAT_COLOR", RED),
            ("CORNER", "BYTE_COLOR", BLUE),
        )
        for index, (domain, kind, color) in enumerate(kinds):
            mat = self.add_material(f"M{index}")
            self.link(mat, self.add_node(mat, "VertexColor").outputs[0], self.shader(mat).inputs["Base Color"])
            ob = self.add_mesh("cube", f"Box{index}", index * 4, mat)
            layer = cast(
                FloatColorAttribute | ByteColorAttribute, mesh_of(ob).color_attributes.new("Col", kind, domain)
            )
            layer.data.foreach_set("color", np.tile(np.array((*color, 1), dtype=np.float32), len(layer.data)))
        self.assertLessEqual({RED, BLUE}, self.colors_in(self.baked_maps(self.bake())["BaseColor"]))

    def test_faces_without_a_material_are_grey(self) -> None:
        self.add_mesh("cube", "Plain")
        self.add_mesh("cube", "Red", 4, self.add_material("Red", RED))
        self.assertIn((0.9, 0.9, 0.9), self.colors_in(self.baked_maps(self.bake())["BaseColor"]))
        self.assertWarned("Plain", "without a material")

    def test_material_that_sits_on_the_object(self) -> None:
        ob = self.add_mesh("cube", "Box", 0, self.add_material("On the mesh", RED))
        ob.material_slots[0].link = "OBJECT"
        ob.material_slots[0].material = self.add_material("On the object", GREEN)
        self.assertEqual(self.colors_in(self.baked_maps(self.bake())["BaseColor"]) - {(0.0, 0.0, 0.0)}, {GREEN})


class Look(BakeTestCase):
    """Render the originals and the result, and compare the two pictures."""

    def test_image_texture_on_a_rotated_and_scaled_mesh(self) -> None:
        mat = self.add_material("Checker", Roughness=0.4)
        self.add_texture(mat, self.checker())
        ob = self.add_mesh("uv_sphere", "Ball", 1.5, mat)
        ob.rotation_euler, ob.scale = (0.6, 0.4, 0.8), (1, 1.4, 0.8)
        self.assertLooksTheSame()

    def test_normal_map_on_a_mirrored_mesh(self) -> None:
        mat = self.add_material("Waves", Roughness=0.5)
        self.add_normal_map(mat, self.waves())
        ob = self.add_mesh("uv_sphere", "Ball", 1.5, mat, smooth=True)
        ob.rotation_euler, ob.scale = (0.3, 0.6, 0), (-1.3, 1.3, 1.3)
        self.assertLooksTheSame()

    def test_noise_keeps_its_place_on_every_mesh(self) -> None:
        for index in range(2):
            mat = self.add_material(f"Noise{index}")
            noise = self.add_node(mat, "TexNoise")
            set_value(noise.inputs["Scale"], 4)
            if index:
                self.link(mat, self.add_node(mat, "TexCoord").outputs["Object"], noise.inputs["Vector"])
            self.link(mat, noise.outputs["Color"], self.shader(mat).inputs["Base Color"])
            ob = self.add_mesh("uv_sphere", f"Ball{index}", index * 3, mat)
            ob.rotation_euler, ob.scale = (index, 0.5, 0.2), (1, 0.8, 1.2)
        self.assertLooksTheSame()

    def test_noise_on_a_mesh_with_a_mirror_modifier(self) -> None:
        mat = self.add_material("Noise")
        noise = self.add_node(mat, "TexNoise")
        set_value(noise.inputs["Scale"], 3)
        self.link(mat, noise.outputs["Color"], self.shader(mat).inputs["Base Color"])
        ob = self.add_mesh("uv_sphere", "Ball", 1.5, mat)
        for vertex in mesh_of(ob).vertices:
            vertex.co.x += 1.1
        ob.scale = (0.8, 0.8, 0.8)
        add_modifier(ob, "MIRROR")
        self.assertLooksTheSame()

    def test_normal_coordinates_on_a_rotated_mesh(self) -> None:
        mat = self.add_material("By direction")
        self.link(mat, self.add_node(mat, "TexCoord").outputs["Normal"], self.shader(mat).inputs["Base Color"])
        ob = self.add_mesh("uv_sphere", "Ball", 1.5, mat, smooth=True)
        ob.rotation_euler = (0.6, 0.4, 2.2)
        self.assertLooksTheSame()

    def test_a_material_that_reads_two_uv_maps(self) -> None:
        mat = self.add_material("Two maps", Roughness=0.5)
        first = self.add_texture(mat, self.checker())
        self.add_texture(mat, self.checker("b", 256, 3), "Roughness")
        uv = self.add_node(mat, "UVMap", uv_map="Own name")
        self.link(mat, uv.outputs[0], first.inputs["Vector"])
        ob = self.add_mesh("uv_sphere", "Ball", 1.5, mat)
        mesh_of(ob).uv_layers[0].name = "Own name"
        turned = mesh_of(ob).uv_layers.new(name="Turned")
        turned.active_render = True
        turned.uv.foreach_set("vector", self.values(turned.uv, "vector", 2)[:, ::-1].ravel())
        self.assertLooksTheSame()

    def test_cut_out_leaf_with_a_transparent_shader(self) -> None:
        mat = self.add_material("Leaf", GREEN)
        ball = np.fromfunction(lambda y, x: ((x - 64) ** 2 + (y - 64) ** 2 < 2500) * 1.0, (128, 128))
        mask = self.add_node(
            mat,
            "TexImage",
            image=self.make_image("Mask", np.repeat(ball[..., None], 3, axis=2).astype(np.float32), is_data=True),
        )
        mix, clear = self.add_node(mat, "MixShader"), self.add_node(mat, "BsdfTransparent")
        self.link(mat, mask.outputs["Color"], mix.inputs[0])
        self.link(mat, clear.outputs[0], mix.inputs[1])
        self.link(mat, self.shader(mat).outputs[0], mix.inputs[2])
        self.link(mat, mix.outputs[0], self.material_output(mat).inputs["Surface"])
        self.add_mesh("plane", "Leaf", 1.5, mat, size=3).rotation_euler = (math.radians(80), 0, 0)
        self.assertIn("Alpha", self.baked_maps(self.assertLooksTheSame()))

    def test_bumps_made_with_a_displacement_node(self) -> None:
        mat = self.add_material("Bumpy", Roughness=0.6)
        wave, height = self.add_node(mat, "TexWave"), self.add_node(mat, "Displacement")
        set_value(wave.inputs["Scale"], 1.0)
        set_value(height.inputs["Scale"], 0.1)
        self.link(mat, wave.outputs[1], height.inputs["Height"])
        self.link(mat, height.outputs[0], self.material_output(mat).inputs["Displacement"])
        ob = self.add_mesh("uv_sphere", "Ball", 1.5, mat, smooth=True, segments=64, ring_count=32)
        ob.scale = (0.8, 0.8, 0.8)
        self.assertIn("Normal_GL", self.baked_maps(self.assertLooksTheSame(limit=6)))

    def test_instances_from_a_collection_and_from_geometry_nodes(self) -> None:
        asset = bpy.data.collections.new("Asset")
        mat = self.add_material("Checker")
        self.add_texture(mat, self.checker())
        ball = self.add_mesh("uv_sphere", "Asset ball", 0, mat, asset)
        add_modifier(ball, "SUBSURF", render_levels=1)
        copy = self.add_empty("Copy")
        copy.instance_type, copy.instance_collection = "COLLECTION", asset
        copy.location, copy.rotation_euler, copy.scale = (3, 0, 1), (0.5, 0.3, 0), (0.9, 0.9, 1.2)
        ground = self.add_mesh("grid", "Ground", 0, self.add_material("Red", RED), x_subdivisions=3, y_subdivisions=3)
        self.add_geometry_nodes(ground)
        self.assertLooksTheSame()


class Uvs(BakeTestCase):
    """The new UV map."""

    def body_and_sandals(self) -> None:
        for name, x, scale in (("Body", 0, 2), ("Sandal_L", 4, 0.4), ("Sandal_R", 6, 0.4)):
            self.add_mesh("uv_sphere", name, x, self.add_material(name)).scale = (scale,) * 3

    def test_one_uv_map_inside_the_square_and_without_overlap(self) -> None:
        self.body_and_sandals()
        mesh = mesh_of(self.bake())
        self.assertEqual([(l.name, l.active, l.active_render) for l in mesh.uv_layers], [("UVMap", True, True)])
        self.assertGreaterEqual(self.uvs(mesh).min(), 0)
        self.assertLessEqual(self.uvs(mesh).max(), 1)
        self.assertNoOverlap(mesh)

    def test_space_between_the_islands(self) -> None:
        self.add_mesh("cube", "A", 0, self.add_material("A"))
        self.add_mesh("cube", "B", 4, self.add_material("B"))
        mesh = mesh_of(self.bake(uv_padding=0.03, pack_shape="CONCAVE"))
        uv, vertex = self.uvs(mesh), self.values(mesh.loops, "vertex_index", dtype=np.int32)
        first, second = uv[vertex < 8], uv[vertex >= 8]
        steps = np.linspace(0, 1, 30)[:, None]
        edges = [
            np.concatenate(
                [
                    a + (b - a) * steps
                    for p in mesh.polygons
                    if (numbers(p.vertices)[0] < 8) == part
                    for a, b in zip(
                        uv[p.loop_start : p.loop_start + 4],
                        np.roll(uv[p.loop_start : p.loop_start + 4], -1, axis=0),
                        strict=True,
                    )
                ]
            )
            for part in (True, False)
        ]
        gap = min(np.linalg.norm(edges[1] - point, axis=1).min() for point in edges[0])
        self.assertTrue(len(first) and len(second))
        self.assertGreater(gap, 0.058)  # 0.03 around each of the two islands
        self.assertGreater(min(uv.min(), 1 - uv.max()), 0.029)

    def test_every_mesh_gets_the_same_detail_for_its_size(self) -> None:
        self.body_and_sandals()
        result = self.bake()
        body, sandal = self.density(result, -3, 3), self.density(result, 3, 5)
        self.assertAlmostEqual(body / sandal, 1, delta=0.02)

    def test_detail_boost_reaches_the_mesh_of_its_row_only(self) -> None:
        # Sandal_L's row leaves Sandal_R, the only mesh without a row, at the detail of every mesh for its size
        self.body_and_sandals()
        result = self.bake(detail_boost={"Sandal_L": 2, "Body": 0.5})
        sandal_r = self.density(result, 5, 7)
        self.assertAlmostEqual(self.density(result, 3, 5) / sandal_r, 2, delta=0.04)
        self.assertAlmostEqual(self.density(result, -3, 3) / sandal_r, 0.5, delta=0.02)

    def test_a_detail_boost_row_follows_its_mesh_through_a_rename(self) -> None:
        # the row holds the mesh itself, so a rename in the Outliner changes nothing in it
        self.body_and_sandals()
        self.set_settings(detail_boost={"Sandal_L": 2})
        bpy.data.objects["Sandal_L"].name = "Left"
        result = self.baked()
        self.assertAlmostEqual(self.density(result, 3, 5) / self.density(result, 5, 7), 2, delta=0.04)

    def test_a_detail_boost_row_reaches_the_copies_that_instances_make(self) -> None:
        # a copy takes its source's row, or its maker's when its source has none: Rock's row reaches the copies that
        # Scatter makes of Rock, rather than Scatter's row, and Strew's row reaches the copies of Pebble, which is
        # outside the collection
        rock = self.add_mesh("cube", "Rock", 0, self.add_material("Rock"), size=0.4)
        pebbles = self.add_collection("Pebbles")
        pebble = self.add_mesh("cube", "Pebble", 20, self.add_material("Pebble"), pebbles, size=0.4)
        for name, x, source in (("Scatter", 3, rock), ("Strew", 7, pebble)):
            maker = self.add_mesh("grid", name, x, x_subdivisions=2, y_subdivisions=2)
            self.add_geometry_nodes(maker, keep_mesh=False, copied=source)
        self.add_mesh("cube", "Box", 11, self.add_material("Box"), size=0.4)
        result = self.bake(detail_boost={"Rock": 2, "Scatter": 0.5, "Strew": 2})
        box = self.density(result, 10, 12)
        for part, (x_from, x_to) in (("Rock", (-1, 1)), ("Rock's copies", (1.5, 4.5)), ("Pebble's", (5.5, 8.5))):
            self.assertAlmostEqual(self.density(result, x_from, x_to) / box, 2, delta=0.04, msg=part)

    def test_padding_is_the_islands_own_colour_or_the_one_across_the_seam(self) -> None:
        red, blue = self.add_material("Red", RED), self.add_material("Blue", BLUE)
        for mat, lean in ((red, 0.8), (blue, 0.2)):  # normals that lean to opposite sides
            normal = np.full((8, 8, 3), (lean, 0.5, 0.9), dtype=np.float32)
            self.add_normal_map(mat, self.make_image(mat.name, normal, is_data=True))
        ob = self.add_mesh("grid", "Two faces", 0, red, x_subdivisions=2, y_subdivisions=1)
        mesh_of(ob).materials.append(blue)
        mesh_of(ob).polygons[1].material_index = 1
        uv = self.uvs(mesh_of(ob))
        uv[4:] += 2  # a seam between the two faces
        self.set_uvs(mesh_of(ob), uv)
        for kind, color in (("EXTEND", RED), ("ADJACENT_FACES", BLUE)):
            result = self.bake(bake_padding_type=kind, suffix=kind, rotate_islands=False)
            mesh = mesh_of(result)
            face = mesh.polygons[int(self.values(mesh.polygons, "center", 3)[:, 0].argmin())]  # the red one
            corners = slice(face.loop_start, face.loop_start + 4)
            x = self.values(mesh.vertices, "co", 3)[self.values(mesh.loops, "vertex_index", dtype=np.int32)[corners], 0]
            island = self.uvs(mesh)[corners] * 512
            seam = island[x > x.mean()].mean(axis=0)
            outwards = (seam - island.mean(axis=0)) / np.linalg.norm(seam - island.mean(axis=0))
            (inside, row), (outside, _) = (seam - 4 * outwards).astype(int), (seam + 2 * outwards).astype(int)
            maps = {name: self.pixels(image)[row, :, :3] for name, image in self.baked_maps(result).items()}
            self.assertEqual(tuple(maps["BaseColor"][outside].round(1).tolist()), color, kind)
            # the normal map gets the island's own with both
            self.assertGreater(maps["Normal_GL"][inside, 0], 0.7)
            np.testing.assert_allclose(maps["Normal_GL"][outside], maps["Normal_GL"][inside], atol=0.02)

    def test_islands_keep_their_angle_when_they_may_not_be_rotated(self) -> None:
        for index, size in enumerate(((1, 0.15), (1, 0.15), (0.15, 1))):
            ob = self.add_mesh("plane", f"Strip{index}", index * 4, self.add_material(f"M{index}"))
            uv = self.uvs(mesh_of(ob)) * np.array(size, dtype=np.float32)
            self.set_uvs(mesh_of(ob), uv)
        for rotate in (False, True):
            uv = self.uvs(mesh_of(self.bake(rotate_islands=rotate, suffix=f"_{rotate}")))
            first_edges = uv[1::4] - uv[0::4]  # all three point to the right before the bake
            turned = np.abs(first_edges[:, 1]) > 1e-3
            self.assertEqual(bool(turned.any()), rotate)

    def test_mesh_without_uvs(self) -> None:
        ob = self.add_mesh("cube", "Box", 0, self.add_material("Red", RED))
        mesh_of(ob).uv_layers.remove(mesh_of(ob).uv_layers[0])
        self.add_mesh("uv_sphere", "Ball", 4, self.add_material("Blue", BLUE))
        result = self.bake()
        self.assertNoOverlap(mesh_of(result))
        self.assertLessEqual({RED, BLUE}, self.colors_in(self.baked_maps(result)["BaseColor"]))

    def test_mirrored_halves_that_share_their_uvs(self) -> None:
        ob = self.add_mesh("grid", "Half", 0, self.add_material("Red", RED), x_subdivisions=4, y_subdivisions=4)
        for vertex in mesh_of(ob).vertices:
            vertex.co.x += 1
        add_modifier(ob, "MIRROR")
        self.assertNoOverlap(mesh_of(self.bake()))

    def test_smart_uvs(self) -> None:
        self.body_and_sandals()
        self.assertNoOverlap(mesh_of(self.bake(uv_method="SMART")))

    def test_bake_padding_in_pixels_with_auto_off(self) -> None:
        self.add_mesh("cube", "Box", 0, self.add_material("Red", RED))
        self.bake()
        self.assertIn("BAKED at 512 px, 8 px padding", self.lines)  # Auto: 1.6 % of 512 px
        # Bake Padding goes no lower than 0
        for asked, used in ((7, 7), (-5, 0)):
            self.bake(bake_padding_auto=False, bake_padding_px=asked, if_result_exists="REPLACE")
            self.assertIn(f"BAKED at 512 px, {used} px padding", self.lines)

    def test_the_uv_padding_a_texture_size_suggests_leaves_16_px_around_each_island_or_more(self) -> None:
        # as much as a JPEG's block up to 2048, and more at 4096: so colour maps as JPEG get no warning, which the JPEG
        # warning's own test shows at 16 px. The bake works out the padding before it bakes any map, so it bakes none
        # here: one map at 4096 took 2 s (measured 2026-12-08 in Blender 5.3.0)
        self.add_mesh("cube", "A", 0, self.add_material("A"))
        group = self.settings.properties(scene())
        sizes: list[tuple[TextureSize, TextureSize, int]] = [
            ("512", "1024", 16),
            ("1024", "512", 16),
            ("2048", "512", 16),
            ("4096", "512", 24),
        ]
        for size, before, padding in sizes:
            self.set_settings(texture_size=before, always_bake=[], if_result_exists="REPLACE")
            group.texture_size = size  # picked in the panel, after the tests' own UV Padding
            self.assertTrue(self.press_bake(), self.output.getvalue()[-400:])
            self.assertIn(f"BAKED at {size} px, {padding} px padding", self.job_report.report.lines)

    def test_many_small_islands_get_less_padding_instead_of_vanishing(self) -> None:
        ob = self.add_mesh("grid", "Confetti", 0, self.add_material("Red", RED), x_subdivisions=50, y_subdivisions=50)
        # every face is its own island
        faces = np.repeat(np.arange(len(mesh_of(ob).polygons)), 4)
        corners = np.tile(np.array([(0, 0), (1, 0), (1, 1), (0, 1)]), (len(mesh_of(ob).polygons), 1))
        uv = (corners * 0.8 + np.stack([faces % 50, faces // 50], axis=1)) / 50
        self.set_uvs(mesh_of(ob), uv.astype(np.float32))
        result = self.bake(texture_size="1024")
        self.assertNoOverlap(mesh_of(result))
        self.assertGreater((self.uv_coverage(mesh_of(result)) > 0).mean(), 0.3)
        self.assertWarned("too many small islands")

    def test_a_few_broken_uvs_do_not_ruin_the_rest(self) -> None:
        ob = self.add_mesh("uv_sphere", "Ball", 0, self.add_material("Red", RED))
        uv = self.uvs(mesh_of(ob))
        uv[:4] = np.nan
        self.set_uvs(mesh_of(ob), uv)
        mesh = mesh_of(self.bake())
        self.assertTrue(np.isfinite(self.uvs(mesh)).all())
        self.assertGreater((self.uv_coverage(mesh) > 0).mean(), 0.3)
        self.assertWarned("Ball", "broken UV")


class Meshes(BakeTestCase):
    """What goes into the result, and what does not."""

    def test_modifiers_are_applied_or_dropped(self) -> None:
        add_modifier(self.add_mesh("cube", "Box", 0, self.add_material("Red")), "SUBSURF", levels=2)
        self.assertEqual(len(mesh_of(self.bake()).polygons), 96)
        self.assertEqual(len(mesh_of(self.bake(apply_modifiers=False, suffix="_plain")).polygons), 6)

    def test_shape_keys_survive_modifiers(self) -> None:
        ob = self.add_mesh("grid", "Face", 0, self.add_material("Red"), x_subdivisions=4, y_subdivisions=4)
        ob.shape_key_add(name="Basis", from_mix=False)
        broken, smile, wide = (ob.shape_key_add(name=name, from_mix=False) for name in ("Broken", "Smile", "Wide"))
        points(broken)[0].co = points(broken)[1].co  # so the Weld modifier removes a vertex in this one
        points(smile)[12].co.z, points(wide)[12].co.z = 1, 2
        smile.value, wide.value, wide.relative_key = 0.25, 0, smile
        add_modifier(ob, "WELD", merge_threshold=0.001)
        keys = must(mesh_of(self.bake()).shape_keys).key_blocks
        self.assertEqual(
            [(key.name, must(key.relative_key).name) for key in keys],
            [("Basis", "Basis"), ("Smile", "Basis"), ("Wide", "Smile")],
        )
        self.assertAlmostEqual(keys["Smile"].value, 0.25)
        self.assertAlmostEqual(max(point.co.z for point in points(keys["Smile"])), 1, 4)
        self.assertWarned('"Broken" of "Face"', "was lost")

    def test_shape_keys_keep_their_value_and_range(self) -> None:
        face, hat = self.add_mesh("grid", "Face", 0, self.add_material("Red")), self.add_mesh("cube", "Hat", 4)
        with_modifier: dict[str, ValueAndRange] = {
            "Above 1": (1.5, 0, 2),
            "Below 0": (-0.5, -1, 1),
            "Within": (0.25, 0, 0.5),
            "Range above 1": (2.5, 2, 3),
            "Range below 0": (-2.5, -3, -2),
        }
        without: dict[str, ValueAndRange] = {"On the hat": (1.5, 0, 2)}
        for ob, wanted in ((face, with_modifier), (hat, without)):
            add_shape_keys(ob, wanted)
            self.assertEqual(shape_keys(ob), wanted)
        add_modifier(face, "SUBSURF")
        self.assertEqual(shape_keys(self.bake()), {**with_modifier, **without})
        self.assertEqual((shape_keys(face), shape_keys(hat)), (with_modifier, without))

    def bake_smiles(self, case: str, *smiles: ValueAndRange | None) -> ValueAndRange:
        """The key "Smile" of the result of a few meshes that have one, or None. They are called A, B... after the case."""
        collection = self.add_collection(case)
        self.select_collection(case)
        for index, smile in enumerate(smiles):
            name = case + "ABC"[index]
            ob = self.add_mesh("cube", name, index * 4, self.add_material(name), collection)
            if smile:
                add_shape_keys(ob, {"Smile": smile})
        return shape_keys(self.bake())["Smile"]

    def test_shape_keys_with_the_same_name_are_set_as_on_the_first_mesh(self) -> None:
        self.assertEqual(self.bake_smiles("Wider", (0.5, 0, 1), (1.5, 0, 2)), (0.5, 0, 1))
        self.assertWarned("Smile", '"WiderA"', "the same settings")
        self.assertEqual(self.bake_smiles("Narrower", (1.5, 0, 2), (0.5, 0, 1)), (1.5, 0, 2))
        self.assertWarned("Smile", '"NarrowerA"')
        self.assertEqual(self.bake_smiles("Apart", (-0.5, -1, 0), (0.5, 0, 1)), (-0.5, -1, 0))
        self.assertWarned("Smile", '"ApartA"')
        self.assertEqual(self.bake_smiles("Range", (0.5, 0, 1), (0.5, 0, 2)), (0.5, 0, 1))
        self.assertWarned("Smile", '"RangeA"')
        self.assertEqual(self.bake_smiles("Three", (0.2, 0, 1), (0.2, 0, 1), (0.4, 0, 1)), (0.2, 0, 1))
        self.assertWarned("Smile", '"ThreeA"')
        self.assertEqual(self.bake_smiles("Later", None, (0.2, 0, 1), (0.4, 0, 1)), (0.2, 0, 1))
        self.assertWarned("Smile", '"LaterB"')

    def test_shape_keys_with_the_same_name_and_settings_give_no_warning(self) -> None:
        # Blender shows both values as 0.300
        self.assertEqual(self.bake_smiles("Same", (0.3, 0, 2), (0.3001, 0, 2)), (0.3, 0, 2))
        self.assertNotIn("Smile", " ".join(self.warnings))

    def add_expression(self, case: str, modifier: bool = False, second: bool = False) -> Object:
        """A cube with two shape keys in a collection of its own, alone or after another cube."""
        collection = self.add_collection(case)
        self.select_collection(case)
        if second:
            self.add_mesh("cube", case + " before", 0, self.add_material(case), collection)
        ob = self.add_mesh("cube", case, 4, self.add_material(case), collection)
        add_shape_keys(ob, {"Smile": (0.5, 0, 1), "Wide": (0.6, 0, 1)})
        smile, wide = must(mesh_of(ob).shape_keys).key_blocks[1:]
        points(smile)[0].co.z += 1
        points(wide)[0].co.z += 2
        points(wide)[1].co.z += 1
        ob.vertex_groups.new(name="Half").add(range(8), 0.5, "REPLACE")
        if modifier:
            add_modifier(ob, "WELD")
        return ob

    def test_shape_keys_that_are_muted_weighted_locked_or_on_top_of_another(self) -> None:
        def settings(ob: Object) -> list[tuple[str, bool, bool, str, str]]:
            keys = must(mesh_of(ob).shape_keys).key_blocks
            return [(k.name, k.mute, k.lock_shape, k.vertex_group, must(k.relative_key).name) for k in keys]

        for modifier, second in ((False, False), (True, False), (False, True), (True, True)):
            for muted in (False, True):
                ob = self.add_expression(f"{modifier} {second} {muted}", modifier, second)
                smile, wide = must(mesh_of(ob).shape_keys).key_blocks[1:]
                smile.mute, smile.vertex_group, smile.lock_shape = muted, "Half", True
                wide.relative_key, wide.vertex_group = smile, "Half"
                before = settings(ob), self.corners(ob)
                result = self.bake()
                for case, wanted in (("the result", result), ("the original", ob)):
                    with self.subTest(case, modifier=modifier, second=second, muted=muted):
                        self.assertEqual(settings(wanted), before[0])
                        np.testing.assert_allclose(self.corners(wanted)[-8:], before[1], atol=1e-4)

    def test_shape_keys_that_play_as_a_sequence(self) -> None:
        for case, modifier, second in (("Alone", False, False), ("Modifier", True, False), ("Second", False, True)):
            with self.subTest(case):
                ob = self.add_expression(case, modifier, second)
                keys = must(mesh_of(ob).shape_keys)
                keys.use_relative = False
                view_layer().objects.active = ob
                bpy.ops.object.shape_key_retime()
                keys.eval_time = keys.key_blocks["Smile"].frame + 4
                before = self.corners(ob)
                result = self.bake()
                np.testing.assert_allclose(self.corners(result)[-8:], before, atol=1e-4)
                if case == "Alone":
                    self.assertFalse(must(mesh_of(result).shape_keys).use_relative)
                    self.assertNotIn("sequence", " ".join(self.warnings))
                else:
                    self.assertWarned(f'"{case}"', "sequence")

    def test_warns_about_a_mesh_that_only_shows_one_shape_key(self) -> None:
        ob = self.add_expression("Face")
        ob.active_shape_key_index, ob.show_only_shape_key = 1, True
        self.bake()
        self.assertWarned('"Face"', '"Smile"', "Solo Active Shape Key")

    def test_shape_keys_with_the_same_name_that_work_differently(self) -> None:
        for setting in ("mute", "vertex_group", "relative_key"):
            with self.subTest(setting):
                first = self.add_expression(setting)
                collection = bpy.data.collections[setting]
                second = self.add_mesh("cube", setting + " after", 8, self.add_material(setting), collection)
                add_shape_keys(second, shape_keys(first))
                smile, wide = must(mesh_of(second).shape_keys).key_blocks[1:]
                smile.mute = setting == "mute"
                smile.vertex_group = "Half" if setting == "vertex_group" else ""
                if setting == "relative_key":
                    wide.relative_key = smile
                self.bake()
                self.assertWarned("Wide" if setting == "relative_key" else "Smile", f'"{setting}"', "the same settings")

    def test_rigged_mesh_still_follows_the_armature(self) -> None:
        ob, rig = self.add_mesh("cube", "Body", 0, self.add_material("Red")), self.add_rig()
        ob.vertex_groups.new(name="Bone").add(range(8), 1, "REPLACE")
        add_modifier(ob, "ARMATURE", object=rig)
        result = self.bake()
        self.assertEqual([g.name for g in result.vertex_groups], ["Bone"])
        self.assertEqual(result.parent, rig)
        must(rig.pose).bones["Bone"].location = (5, 0, 0)
        view_layer().update()
        posed = mesh_of(result.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        self.assertAlmostEqual(abs(sum(v.co.x for v in posed.vertices) / 8), 5, 3)
        self.assertNoWarnings()

    def test_warns_about_a_hat_that_is_not_rigged(self) -> None:
        ob, rig = self.add_mesh("cube", "Body", 0, self.add_material("Red")), self.add_rig()
        ob.vertex_groups.new(name="Bone").add(range(8), 1, "REPLACE")
        add_modifier(ob, "ARMATURE", object=rig)
        self.add_mesh("cube", "Hat", 4, self.add_material("Blue"))
        self.bake()
        self.assertWarned("not rigged", "Hat")

    def test_keeps_a_parent_that_all_parts_share(self) -> None:
        root, middle = self.add_empty("Root"), self.add_empty("Middle")
        middle.parent, root.location = root, (1, 2, 3)
        for index, parent in enumerate((root, middle)):
            self.add_mesh("cube", f"Box{index}", index * 4, self.add_material(f"M{index}")).parent = parent
        view_layer().update()
        before = self.hero.objects["Box1"].matrix_world.translation.copy()
        result = self.bake()
        view_layer().update()
        self.assertEqual(result.parent, root)
        corner = result.matrix_world @ mesh_of(result).vertices[8].co
        self.assertAlmostEqual((corner - before).length, math.sqrt(3), 3)
        self.assertNotIn("parent", " ".join(self.warnings))

    def test_warns_when_the_parents_are_different(self) -> None:
        for index in range(2):
            self.add_mesh("cube", f"Box{index}", index * 4, self.add_material(f"M{index}")).parent = self.add_empty(
                f"Parent{index}"
            )
        self.assertIsNone(self.bake().parent)
        self.assertWarned("parent", "Box0", "Box1")

    def test_collection_instances_also_nested(self) -> None:
        asset, outer = bpy.data.collections.new("Asset"), bpy.data.collections.new("Outer")
        self.add_mesh("cube", "Inside", 0, self.add_material("Green", GREEN), asset)
        self.add_mesh("cube", "Box", 0, self.add_material("Red", RED))
        nested, copy = self.add_empty("Nested", outer), self.add_empty("Copy")
        for empty, collection in ((nested, asset), (copy, outer)):
            empty.instance_type, empty.instance_collection = "COLLECTION", collection
        nested.location, copy.location = (0, 0, 2), (5, 0, 0)
        result = self.bake()
        self.assertEqual(len(mesh_of(result).polygons), 12)
        np.testing.assert_allclose(self.values(mesh_of(result).vertices, "co", 3).max(0), (6, 1, 3), atol=1e-4)
        self.assertLessEqual({RED, GREEN}, self.colors_in(self.baked_maps(result)["BaseColor"]))

    def test_geometry_nodes_instances(self) -> None:
        ground = self.add_mesh("grid", "Ground", 0, self.add_material("Red", RED), x_subdivisions=2, y_subdivisions=2)
        self.add_geometry_nodes(ground)
        self.assertEqual(len(mesh_of(self.bake()).polygons), 4 + 9 * 6)
        self.assertEqual(len(mesh_of(self.bake(apply_modifiers=False, suffix="_plain")).polygons), 4)

    def test_geometry_nodes_that_only_make_instances(self) -> None:
        ground = self.add_mesh("grid", "Ground", 0, self.add_material("Red", RED), x_subdivisions=2, y_subdivisions=2)
        self.add_geometry_nodes(ground, keep_mesh=False)
        self.assertEqual(len(mesh_of(self.bake()).polygons), 9 * 6)

    def test_the_copies_that_instances_make_of_a_hidden_mesh(self) -> None:
        # what you see: a hidden mesh isn't baked, but its copies are when its eye is off. With its monitor off, Geometry
        # Nodes and particles still make copies of it, and a collection instance doesn't. With its camera off, none does
        self.add_mesh("cube", "Box", 9, self.add_material("Blue", BLUE))  # 6 faces
        rock = self.add_mesh("cube", "Rock", 5, self.add_material("Red", RED), size=0.2)
        ground = self.add_mesh("grid", "Ground", 0, x_subdivisions=2, y_subdivisions=2)
        self.add_geometry_nodes(ground, keep_mesh=False, copied=rock)  # 9 copies of 6 faces
        asset = self.add_collection("Asset")  # outside Hero, as a collection instance copies it
        inside = self.add_mesh("cube", "Inside", 12, self.add_material("Green", GREEN), asset)
        copy = self.add_empty("Copy")
        copy.instance_type, copy.instance_collection = "COLLECTION", asset  # a copy of 6 faces
        pebble = self.add_mesh("cube", "Pebble", 15, self.add_material("Grey"), size=0.2)
        plane = self.add_mesh("plane", "Plane", 20, self.add_material("White"))  # 1 face
        system = cast(bpy.types.ParticleSystemModifier, plane.modifiers.new("Pebbles", "PARTICLE_SYSTEM"))
        particles = must(must(system.particle_system).settings)
        particles.count, particles.frame_start, particles.frame_end, particles.lifetime = 3, 1, 1, 100
        particles.render_type, particles.instance_object = "OBJECT", pebble  # 3 copies of 6 faces
        faces = []
        for how in ("eye", "monitor", "camera"):
            for ob in (rock, inside, pebble):
                ob.hide_set(how == "eye")
                ob.hide_viewport, ob.hide_render = how == "monitor", how == "camera"
            faces.append(len(mesh_of(self.bake(if_result_exists="REPLACE")).polygons))
        self.assertEqual(faces, [6 + 9 * 6 + 6 + 1 + 3 * 6, 6 + 9 * 6 + 1 + 3 * 6, 6 + 1])

    def test_instances_are_still_found_when_the_originals_are_hidden(self) -> None:
        asset, copy = bpy.data.collections.new("Asset"), self.add_empty("Copy")
        self.add_mesh("cube", "Inside", 0, self.add_material("Green", GREEN), asset)
        copy.instance_type, copy.instance_collection = "COLLECTION", asset
        self.assertEqual(len(mesh_of(self.bake()).polygons), 6)
        self.assertEqual(len(mesh_of(self.bake(if_result_exists="REPLACE")).polygons), 6)
        self.assertTrue(self.layer("Hero").hide_viewport)

    def test_unticked_child_collection_is_skipped(self) -> None:
        self.add_mesh("cube", "Box", 0, self.add_material("Red"))
        self.add_mesh("cube", "Kept", 3, self.add_material("Blue"), self.add_collection("Parts", self.hero))
        self.add_mesh("uv_sphere", "Old", 9, self.add_material("Old"), self.add_collection("Old versions", self.hero))
        self.layer("Hero").children["Old versions"].exclude = True
        self.assertEqual(len(mesh_of(self.bake()).polygons), 12)
        self.assertIn("Skipped because unticked in the Outliner: Old versions", self.lines)

    def test_hidden_child_collections_are_left_out_without_a_warning(self) -> None:
        # what you see is what you get: a child collection whose eye, monitor or camera is off, and every collection in
        # it. The report's details name them
        self.add_mesh("cube", "Box", 0, self.add_material("Red"))
        eye, monitor, camera = (self.add_collection(name, self.hero) for name in ("Eye", "Monitor", "Camera"))
        for x, collection in enumerate((eye, monitor, camera, self.add_collection("Inside", eye))):
            self.add_mesh("cube", collection.name + " box", 3 + 3 * x, self.add_material("Blue"), collection)
        self.layer("Hero").children["Eye"].hide_viewport = True
        monitor.hide_viewport = camera.hide_render = True
        self.assertEqual(len(mesh_of(self.bake()).polygons), 6)
        self.assertIn("Child collections skipped because hidden: Camera, Eye, Monitor", self.lines)
        self.assertNoWarnings()

    def test_hidden_boolean_cutter_is_skipped(self) -> None:
        cutter = self.add_mesh("cube", "A cutter", 0.8, size=1)
        cutter.hide_render, cutter.display_type = True, "BOUNDS"
        wall = self.add_mesh("cube", "Wall", 0, self.add_material("Red"))
        add_modifier(wall, "BOOLEAN", object=cutter)
        result = self.bake()
        self.assertAlmostEqual(self.values(mesh_of(result).vertices, "co", 3)[:, 0].max(), 1, 4)
        self.assertGreater(len(mesh_of(result).polygons), 6)
        self.assertNoWarnings()

    def test_a_hidden_child_collection_of_boolean_cutters_still_cuts(self) -> None:
        # its cutters are left out, as the collection is hidden, and still cut the wall
        cutters = self.add_collection("Cutters", self.hero)
        self.add_mesh("cube", "A cutter", 0.8, collection=cutters, size=1)
        self.layer("Hero").children["Cutters"].hide_viewport = True
        wall = self.add_mesh("cube", "Wall", 0, self.add_material("Red"))
        cut = cast(bpy.types.BooleanModifier, wall.modifiers.new("Cut", "BOOLEAN"))
        cut.operand_type, cut.collection = "COLLECTION", cutters
        result = self.bake()
        self.assertAlmostEqual(self.values(mesh_of(result).vertices, "co", 3)[:, 0].max(), 1, 4)
        self.assertGreater(len(mesh_of(result).polygons), 6)

    def test_visible_mesh_used_by_a_boolean_stays(self) -> None:
        plug = self.add_mesh("cube", "Plug", 0.8, self.add_material("Blue"), size=1)
        add_modifier(self.add_mesh("cube", "Wall", 0, self.add_material("Red")), "BOOLEAN", object=plug)
        self.assertAlmostEqual(float(self.values(mesh_of(self.bake()).vertices, "co", 3)[:, 0].max()), 1.3, 4)

    def test_result_does_not_inherit_the_way_an_original_is_shown(self) -> None:
        ob = self.add_mesh("cube", "Box", 0, self.add_material("Red"))
        ob.display_type, ob.visible_shadow = "WIRE", False
        result = self.bake()
        self.assertEqual((result.display_type, result.visible_shadow), ("TEXTURED", True))

    def test_hidden_objects_are_left_out_without_a_warning(self) -> None:
        # what you see is what you get: an object whose eye, monitor or camera is off. The report's details name the
        # hidden meshes
        self.add_mesh("cube", "Box", 0, self.add_material("Red"))
        eye, monitor, camera = (
            self.add_mesh("cube", name, 3 + 3 * x, self.add_material("Blue"))
            for x, name in enumerate(("Eye", "Monitor", "Camera"))
        )
        eye.hide_set(True)
        monitor.hide_viewport = camera.hide_render = True
        self.assertEqual(len(mesh_of(self.bake()).polygons), 6)
        self.assertIn("Skipped because hidden: Eye, Monitor, Camera", self.lines)
        self.assertNoWarnings()

    def test_warns_about_things_that_are_not_meshes(self) -> None:
        self.add_mesh("cube", "Box", 0, self.add_material("Red"))
        self.hero.objects.link(bpy.data.objects.new("Rope", bpy.data.curves.new("Rope", "CURVE")))
        self.bake()
        self.assertWarned("Rope", "not a mesh")

    def test_sharp_edges_stay_on_their_own_mesh(self) -> None:
        sharp = self.add_mesh("cube", "A", 0, self.add_material("A"), smooth=True)
        self.add_mesh("cube", "B", 4, self.add_material("B"), smooth=True)
        for edge in mesh_of(sharp).edges:
            edge.use_edge_sharp = True
        mesh = mesh_of(self.bake())
        flat = np.abs(self.values(mesh.corner_normals, "vector", 3)).max(axis=1) > 0.99
        is_sharp = self.values(mesh.vertices, "co", 3)[self.values(mesh.loops, "vertex_index", dtype=np.int32), 0] < 2
        self.assertEqual((flat[is_sharp].all(), flat[~is_sharp].any()), (True, False))


class ImageEmpty(Protocol):
    """An empty that shows an image: the stubs leave an image out of what an object's data can be."""

    data: Image | None


class Files(BakeTestCase):
    """Textures on disk, and results you already have."""

    def setUp(self) -> None:
        super().setUp()
        self.box = self.add_mesh("cube", "Box", 0, self.add_material("Red", RED))
        self.textures = self.folder / "textures"

    def recolor(self, color: Rgb) -> None:
        set_value(self.shader(material_of(self.box)).inputs["Base Color"], (*color, 1))

    def saved(self, result: Object) -> dict[str, str]:
        """What each texture file of a result holds, by the end of its name (`saved_as`). The result's textures are
        those files, saved in its folder: the images its material uses, and the DirectX copy of each normal map."""
        files = {path.name.removeprefix(result.name + "_"): saved_as(path) for path in self.textures.iterdir()}
        images = [image for image in bpy.data.images if image.get(RESULT) and image.name.startswith(result.name + "_")]
        paths = [Path(bpy.path.abspath(image.filepath)) for image in images]
        self.assertEqual(sorted(path.name for path in paths), sorted(result.name + "_" + name for name in files))
        return files

    def normal_map(self) -> None:
        """A normal map of soft waves on the box, so that the green of a normal map baked has many values."""
        self.add_normal_map(material_of(self.box), self.waves())

    def loaded(self, name: str) -> Pixels:
        """The pixels of a texture file in the folder, read as numbers: no colour space changes them."""
        image = bpy.data.images.load(str(self.textures / name))
        must(image.colorspace_settings).is_data = True
        return self.pixels(image)

    def test_each_kind_of_map_is_saved_in_the_format_of_its_kind_by_default(self) -> None:
        # a colour PNG at 8 bit, data PNG at 8 bit and a normal map PNG at 16 bit, twice: OpenGL's and DirectX's
        properties = self.settings.properties(scene()).bl_rna.properties
        defaults = {name: cast(EnumProperty | IntProperty, properties[name]).default for name in FORMATS}
        result = self.bake(always_bake=["Base Color", "Roughness", "Normal"], **defaults)
        self.assertEqual(
            self.saved(result),
            {
                "BaseColor.png": "PNG 8 bit",
                "Roughness.png": "PNG 8 bit",
                "Normal_GL.png": "PNG 16 bit",
                "Normal_DX.png": "PNG 16 bit",
            },
        )

    def test_each_file_ends_with_its_maps_name_without_spaces_while_texture_names_has_no_row(self) -> None:
        # as Texture Names starts: Specular IOR Level's file ends with SpecularIORLevel
        self.set_settings(always_bake=["Base Color", "Specular IOR Level", "Coat Weight"])
        self.settings.properties(scene()).property_unset("texture_names")  # as in a new scene
        self.assertEqual(set(self.saved(self.baked())), {"BaseColor.png", "SpecularIORLevel.png", "CoatWeight.png"})

    def test_colour_maps_as_jpeg_at_their_quality_and_the_other_maps_as_png(self) -> None:
        # JPEG is always 8 bit, whatever the colour maps' Bit Depth asks
        result = self.bake(
            always_bake=["Base Color", "Emission", "Roughness", "Normal"],
            color_file_format="JPEG",
            color_bit_depth="16",
            color_quality=70,
            bit_depth_per_map={"Roughness": "16"},
        )
        self.assertEqual(
            self.saved(result),
            {
                "BaseColor.jpg": "JPEG 8 bit, quality 70, colour in 16 px blocks",
                "Emission.jpg": "JPEG 8 bit, quality 70, colour in 16 px blocks",
                "Roughness.png": "PNG 16 bit",
                "Normal_GL.png": "PNG 8 bit",
                "Normal_DX.png": "PNG 8 bit",
            },
        )
        maps = self.baked_maps(result)
        self.assertIn(RED, self.colors_in(maps["BaseColor"]))
        # the new material's images too: Base Color's is 8 bit, as a JPEG. Roughness's row makes its image 16 bit
        self.assertEqual((maps["BaseColor"].is_float, maps["Roughness"].is_float), (False, True))

    def test_the_bit_depth_of_each_kind_of_map_and_its_exceptions(self) -> None:
        # each kind's own bit depth, which a row of Bit Depth per Map lowers or raises for a data map. The second bake
        # turns over the bit depths of the colour and data maps, so that no two kinds have the same one in both bakes
        bakes: list[tuple[dict[str, Setting], dict[str, str]]] = [
            (
                {
                    "color_bit_depth": "16",
                    "data_bit_depth": "8",
                    "normal_bit_depth": "16",
                    "bit_depth_per_map": {"Roughness": "16"},
                },
                {"BaseColor": "16", "Emission": "16", "Roughness": "16", "Metallic": "8", "Normal": "16"},
            ),
            (
                {
                    "color_bit_depth": "8",
                    "data_bit_depth": "16",
                    "normal_bit_depth": "16",
                    "bit_depth_per_map": {"Roughness": "8"},
                },
                {"BaseColor": "8", "Emission": "8", "Roughness": "8", "Metallic": "16", "Normal": "16"},
            ),
        ]
        for settings, bits in bakes:
            result = self.bake(
                always_bake=["Base Color", "Emission", "Roughness", "Metallic", "Normal"],
                if_result_exists="REPLACE",
                **settings,
            )
            # a normal map's two files, OpenGL's and DirectX's, have the map's bit depth
            files = {f"{name}.png": bit for name, bit in bits.items() if name != "Normal"}
            files |= {f"Normal_{convention}.png": bits["Normal"] for convention in ("GL", "DX")}
            self.assertEqual(self.saved(result), {name: f"PNG {bit} bit" for name, bit in files.items()}, bits)
            saved = bpy.data.images.load(str(self.textures / "Hero_baked_BaseColor.png"))
            self.assertIn(RED, self.colors_in(saved), bits)

    def test_colour_maps_as_jpeg_warn_when_the_padding_is_under_16_px(self) -> None:
        # JPEG keeps the colours of each block of 16 px together, so they can bleed between islands closer than that.
        # At the tests' 512 px and UV Padding of 0.016, Auto Bake Padding gives 8 px
        self.bake(color_file_format="JPEG", suffix="_auto")
        self.assertWarned("Colour Maps are JPEG", "padding is 8 px", "PNG, or a larger Texture Size or UV Padding")
        self.bake(color_file_format="JPEG", bake_padding_auto=False, bake_padding_px=15, suffix="_manual")
        self.assertWarned("Colour Maps are JPEG", "padding is 15 px", "PNG, or a Bake Padding of at least 16 px")
        quiet: list[dict[str, Setting]] = [
            {"color_file_format": "JPEG", "bake_padding_auto": False, "bake_padding_px": 16},
            {"color_file_format": "PNG"},
            {"color_file_format": "JPEG", "always_bake": ["Roughness"]},  # no colour map is baked
        ]
        for index, settings in enumerate(quiet):
            self.bake(suffix=f"_quiet{index}", **settings)
            self.assertNotIn("JPEG", " ".join(self.warnings), settings)

    def test_a_jpeg_is_saved_at_its_quality_with_its_colours_in_blocks_of_16_px(self) -> None:
        # the block of the JPEG warning, which Blender keeps at every quality from 1 to 100. Blender writes a quality
        # under 10 at 90, so JPEG Quality goes no lower than 10 (both measured 2026-12-08 in Blender 5.3.0)
        for asked, written in ((5, 10), (100, 100)):
            result = self.bake(color_file_format="JPEG", color_quality=asked, if_result_exists="REPLACE")
            self.assertEqual(
                self.saved(result), {"BaseColor.jpg": f"JPEG 8 bit, quality {written}, colour in 16 px blocks"}
            )

    def test_normal_maps_are_saved_twice_as_opengl_and_directx(self) -> None:
        # each one's file ends with _GL for OpenGL's or _DX for DirectX's, both at the normal maps' bit depth
        self.normal_map()
        for depth in ("8", "16"):
            result = self.bake(if_result_exists="REPLACE", normal_bit_depth=depth)
            normal_maps = {f"Normal_{convention}.png": f"PNG {depth} bit" for convention in ("GL", "DX")}
            self.assertEqual(self.saved(result), {"BaseColor.png": "PNG 8 bit", **normal_maps}, depth)

    def test_the_directx_normal_map_is_the_opengl_one_with_its_green_upside_down(self) -> None:
        # its green is the largest number of the file minus OpenGL's: exactly at 8 bit, where the bake's image holds
        # the file's numbers, and within one at 16 bit, where each file rounds the bake's own
        self.normal_map()
        for depth, largest, off in (("8", 255, 0), ("16", 65535, 1)):
            self.bake(if_result_exists="REPLACE", normal_bit_depth=depth)
            opengl, directx = (self.loaded(f"Hero_baked_Normal_{name}.png") for name in ("GL", "DX"))
            self.assertGreater(float(np.ptp(opengl[..., 1])), 0.2, "the waves are missing")
            self.assertTrue(np.array_equal(opengl[..., [0, 2]], directx[..., [0, 2]]), depth)
            greens = np.round(opengl[..., 1] * largest) + np.round(directx[..., 1] * largest)
            self.assertLessEqual(float(np.abs(greens - largest).max()), off, depth)

    def test_the_material_uses_the_opengl_normal_map_only(self) -> None:
        # Blender's own convention. The DirectX map is for programs such as Unreal: no material uses it
        self.normal_map()
        result = self.bake()
        tree = tree_of(material_of(result))
        normal = next(node for node in tree.nodes if isinstance(node, ShaderNodeNormalMap))
        texture = cast(ShaderNodeTexImage, next(link.from_node for link in tree.links if link.to_node == normal))
        self.assertEqual((normal.convention, must(texture.image).name), ("OPENGL", "Hero_baked_Normal_GL"))
        self.assertEqual(set(self.baked_maps(result)), {"BaseColor", "Normal_GL"})
        # the DirectX map's only user is the OpenGL map, which keeps it in the .blend
        directx = bpy.data.images["Hero_baked_Normal_DX"]
        self.assertEqual([user.name for user in bpy.data.user_map(subset=[directx])[directx]], ["Hero_baked_Normal_GL"])

    def test_coat_normal_is_saved_twice_too(self) -> None:
        # each file ends with _GL or _DX after the map's ending, its name without spaces or the one Texture Names gives
        for ending, texture_names in (("CoatNormal", {}), ("Coat", {"Coat Normal": "Coat"})):
            shutil.rmtree(
                self.textures, ignore_errors=True
            )  # the files of the bake before, named otherwise, would stay
            result = self.bake(
                always_bake=["Base Color", "Coat Normal"], texture_names=texture_names, if_result_exists="REPLACE"
            )
            coat_normal = {f"{ending}_{convention}.png": "PNG 8 bit" for convention in ("GL", "DX")}
            self.assertEqual(self.saved(result), {"BaseColor.png": "PNG 8 bit", **coat_normal})
            self.assertEqual(set(self.baked_maps(result)), {"BaseColor", f"{ending}_GL"})
        # the tooltips of Texture Names and of a row's ending say so
        table = cast(CollectionProperty, self.settings.properties(scene()).bl_rna.properties["texture_names"])
        tooltips = [table.description, must(table.fixed_type).properties["ending"].description]
        for tooltip in tooltips:
            self.assertIn("A normal map's two files end with _GL and _DX after it", tooltip)

    def test_pack_into_blend_stores_both_normal_maps_inside_it(self) -> None:
        self.normal_map()
        bpy.ops.wm.save_as_mainfile(filepath=str(self.folder / "scene.blend"))
        self.bake(pack_into_blend=True)
        images = [bpy.data.images["Hero_baked_" + ending] for ending in ("BaseColor", "Normal_GL", "Normal_DX")]
        self.assertEqual([bool(image.packed_file) for image in images], [True, True, True])

    def test_paths_are_relative_to_a_saved_blend(self) -> None:
        bpy.ops.wm.save_as_mainfile(filepath=str(self.folder / "scene.blend"))
        result = self.bake(output_folder="//baked")
        self.assertEqual(self.baked_maps(result)["BaseColor"].filepath, "//baked/Hero_baked_BaseColor.png")
        self.assertTrue((self.folder / "baked" / "Hero_baked_BaseColor.png").exists())

    def test_blend_that_was_never_saved(self) -> None:
        # its colour maps are stored inside it as PNG, not JPEG: Blender stores an 8-bit image it made as PNG, whatever
        # its file format (measured 2026-12-08 in Blender 5.3.0). So no JPEG warning, which the tests' padding of 8 px
        # would give a JPEG written
        result = self.bake(output_folder="//baked", color_file_format="JPEG")
        packed = must(self.baked_maps(result)["BaseColor"].packed_file)
        self.assertEqual(bytes(packed.data[:4]), b"\x89PNG")
        self.assertWarned("never saved")
        self.assertNotIn("JPEG", " ".join(self.warnings))

    def test_a_blend_never_saved_stores_its_8_bit_maps_as_png_and_its_16_bit_maps_as_exr(self) -> None:
        # whatever their format: Blender packs an image it made by its bit depth (measured 2026-12-08 in Blender 5.3.0)
        self.normal_map()
        for depth, signature in (("8", b"\x89PNG"), ("16", b"\x76\x2f\x31\x01")):
            self.bake(
                output_folder="//baked", color_bit_depth=depth, normal_bit_depth=depth, if_result_exists="REPLACE"
            )
            images = [bpy.data.images["Hero_baked_" + ending] for ending in ("BaseColor", "Normal_GL", "Normal_DX")]
            self.assertEqual([bytes(must(image.packed_file).data[:4]) for image in images], [signature] * 3, depth)

    def test_a_blend_never_saved_stores_both_normal_maps_and_keeps_them_when_it_is_saved(self) -> None:
        # Blender saves no data that nothing uses, and no material uses the DirectX map: the OpenGL map keeps it
        self.normal_map()
        self.bake(output_folder="//baked")
        bpy.ops.wm.save_as_mainfile(filepath=str(self.folder / "scene.blend"))
        bpy.ops.wm.open_mainfile(filepath=str(self.folder / "scene.blend"))
        opengl, directx = (bpy.data.images[f"Hero_baked_Normal_{name}"] for name in ("GL", "DX"))
        self.assertTrue(opengl.packed_file and directx.packed_file)
        green = self.pixels(opengl)[..., 1]
        self.assertGreater(float(np.ptp(green)), 0.2, "the waves are missing")
        self.assertLess(float(np.abs(self.pixels(directx)[..., 1] - (1 - green)).max()), 1e-6)

    def test_stop_does_not_overwrite_files_of_another_blend(self) -> None:
        self.textures.mkdir()
        other = self.textures / "Hero_baked_BaseColor.png"
        other.write_bytes(b"someone else's texture")
        self.assertStops("already exist")
        self.assertEqual(other.read_bytes(), b"someone else's texture")
        self.assertNotIn("Hero_baked", bpy.data.collections)
        self.bake(if_result_exists="REPLACE")
        self.assertTrue(other.read_bytes().startswith(b"\x89PNG"))

    def test_the_files_names_hold_the_suffix_or_not_and_the_textures_in_blender_always_do(self) -> None:
        # without the suffix, the files are named after the collection alone. The textures in Blender keep it, so that
        # they never take the names of the user's own
        self.normal_map()
        for suffixed, start in ((True, "Hero_baked"), (False, "Hero")):
            shutil.rmtree(self.textures, ignore_errors=True)
            self.bake(suffix_in_file_names=suffixed, if_result_exists="REPLACE")
            names = [f"{start}_{ending}.png" for ending in ("BaseColor", "Normal_DX", "Normal_GL")]
            self.assertEqual(sorted(path.name for path in self.textures.iterdir()), names, suffixed)
            images = {image.name: Path(image.filepath).name for image in bpy.data.images if image.get(RESULT)}
            textures = ["Hero_baked_" + ending for ending in ("BaseColor", "Normal_DX", "Normal_GL")]
            self.assertEqual(images, dict(zip(textures, names, strict=True)), suffixed)

    def test_stop_looks_for_the_files_named_without_the_suffix_and_says_they_can_be_your_own(self) -> None:
        # while the suffix is left out, and offers the setting that keeps the files apart rather than Replace. The bake's
        # files with the suffix are others
        self.textures.mkdir()
        other = self.textures / "Hero_BaseColor.png"
        other.write_bytes(b"someone else's texture")
        self.assertStops(
            f"These textures already exist: Hero_BaseColor.png\nThey are in {self.textures}\nThey can be your own "
            "textures, as Suffix in File Names is off.\nTurn on Suffix in File Names, or use another Output Folder.",
            suffix_in_file_names=False,
        )
        self.assertNotIn("Replace", self.output.getvalue())
        self.bake()
        self.assertEqual(other.read_bytes(), b"someone else's texture")

    def test_replace_overwrites_the_files_named_without_the_suffix(self) -> None:
        # it leaves a file that an earlier bake named with the suffix, as it leaves one of another format. An image of
        # the .blend that reads a file it overwrites keeps its pixels inside the .blend
        self.bake()
        self.bake(suffix_in_file_names=False, if_result_exists="REPLACE")
        mine = bpy.data.images.load(str(self.textures / "Hero_BaseColor.png"))
        self.recolor(BLUE)
        result = self.bake(suffix_in_file_names=False, if_result_exists="REPLACE")
        files = sorted(path.name for path in self.textures.iterdir())
        self.assertEqual(files, ["Hero_BaseColor.png", "Hero_baked_BaseColor.png"])
        written = bpy.data.images.load(str(self.textures / "Hero_BaseColor.png"))
        self.assertTrue(mine.packed_file)
        colors = [self.colors_in(image) & {RED, BLUE} for image in (written, mine)]
        self.assertEqual(colors, [{BLUE}, {RED}], "the new file is blue, and the image of the .blend still red")
        self.assertEqual([image.name for image in bpy.data.images if image.get(RESULT)], ["Hero_baked_BaseColor"])
        self.assertEqual(self.baked_maps(result)["BaseColor"].name, "Hero_baked_BaseColor")

    def test_replace_keeps_inside_the_blend_an_image_that_reads_the_file_under_other_capitals(self) -> None:
        # a Mac's disk tells no capitals from small letters, so an image that reads hero_basecolor.png reads the file
        # that the bake overwrites, Hero_BaseColor.png
        self.bake(suffix_in_file_names=False)
        path = self.textures / "hero_basecolor.png"
        self.assertTrue(path.exists(), "this disk tells capitals from small letters: the case can't happen on it")
        mine = bpy.data.images.load(str(path))
        self.recolor(BLUE)
        self.bake(suffix_in_file_names=False, if_result_exists="REPLACE")
        self.assertTrue(mine.packed_file, "the image of the .blend reads the new file")
        self.assertEqual(self.colors_in(mine) & {RED, BLUE}, {RED})

    def test_stop_does_not_overwrite_a_jpeg_of_another_blend(self) -> None:
        # Stop looks for each map's file in its own format
        self.textures.mkdir()
        other = self.textures / "Hero_baked_BaseColor.jpg"
        other.write_bytes(b"someone else's texture")
        self.assertStops("These textures already exist: Hero_baked_BaseColor.jpg", color_file_format="JPEG")
        self.assertEqual(other.read_bytes(), b"someone else's texture")

    def test_stop_does_not_overwrite_a_directx_normal_map_of_another_blend(self) -> None:
        # Stop looks for both files of each normal map
        self.textures.mkdir()
        other = self.textures / "Hero_baked_Normal_DX.png"
        other.write_bytes(b"someone else's texture")
        self.assertStops("These textures already exist: Hero_baked_Normal_DX.png")
        self.assertEqual(other.read_bytes(), b"someone else's texture")

    def test_replace_leaves_the_files_of_an_earlier_bake_in_another_format(self) -> None:
        # the bake leaves a file of another format, as it may be someone else's: the README and If Result Exists say so
        self.bake(if_result_exists="REPLACE")
        result = self.bake(if_result_exists="REPLACE", color_file_format="JPEG")
        self.assertEqual(
            sorted(path.name for path in self.textures.iterdir()),
            ["Hero_baked_BaseColor.jpg", "Hero_baked_BaseColor.png"],
        )
        self.assertEqual(Path(self.baked_maps(result)["BaseColor"].filepath).name, "Hero_baked_BaseColor.jpg")

    def test_stop_when_the_result_exists(self) -> None:
        self.bake()
        self.recolor(BLUE)
        self.assertStops('"Hero_baked" already exists. Delete or rename it, or set If Result Exists to Replace.')

    def test_stop_when_the_result_exists_offers_no_replace_while_the_files_are_named_without_the_suffix(self) -> None:
        # Replace would overwrite the files named after the collection, which can be your own textures, as the stop for
        # those files says (test_stop_looks_for_the_files_named_without_the_suffix_and_says_they_can_be_your_own)
        self.bake()
        self.assertStops('"Hero_baked" already exists. Delete or rename it.', suffix_in_file_names=False)
        self.assertNotIn("Replace", self.output.getvalue())

    def test_replace(self) -> None:
        self.bake()
        mine = self.add_empty("My own empty", bpy.data.collections["Hero_baked"])
        self.recolor(BLUE)
        result = self.bake(if_result_exists="REPLACE")
        self.assertIn(BLUE, self.colors_in(self.baked_maps(result)["BaseColor"]))
        self.assertEqual({o.name for o in bpy.data.collections["Hero_baked"].objects}, {"Hero_baked", mine.name})
        self.assertEqual([i.name for i in bpy.data.images], ["Hero_baked_BaseColor"])
        self.assertEqual({m.name for m in bpy.data.materials}, {"Red", "Hero_baked"})

    def test_replace_bakes_both_normal_maps_again(self) -> None:
        # the earlier DirectX map goes with the earlier OpenGL map, and the new maps take their names
        self.normal_map()
        self.bake()
        self.bake(if_result_exists="REPLACE")
        self.assertEqual(
            sorted(image.name for image in bpy.data.images if image.get(RESULT)),
            ["Hero_baked_BaseColor", "Hero_baked_Normal_DX", "Hero_baked_Normal_GL"],
        )
        directx = bpy.data.images["Hero_baked_Normal_DX"]
        self.assertEqual([user.name for user in bpy.data.user_map(subset=[directx])[directx]], ["Hero_baked_Normal_GL"])

    def test_replace_moves_an_image_empty_from_each_old_normal_map_to_the_new_one(self) -> None:
        # an Image Empty uses an old map outside any material: after Replace, it shows the new map of the same name,
        # the OpenGL map that the new material uses, or the DirectX map that this OpenGL map holds
        self.normal_map()
        self.bake()
        empties = []
        for name in ("Normal_GL", "Normal_DX"):
            empty = self.add_empty(f"Shows {name}", must(scene().collection))
            empty.empty_display_type = "IMAGE"
            cast(ImageEmpty, empty).data = bpy.data.images[f"Hero_baked_{name}"]
            empties.append(empty)
        result = self.bake(if_result_exists="REPLACE")
        opengl, directx = self.baked_maps(result)["Normal_GL"], bpy.data.images["Hero_baked_Normal_DX"]
        self.assertEqual([empty.data for empty in empties], [opengl, directx], "an empty doesn't show the new map")
        users = sorted(user.name for user in bpy.data.user_map(subset=[directx])[directx])
        self.assertEqual(users, ["Hero_baked_Normal_GL", "Shows Normal_DX"])

    def test_replace_keeps_the_directx_normal_map_of_a_copy(self) -> None:
        # with the OpenGL map that the copy's material uses
        self.normal_map()
        first = self.bake()
        copy = first.copy()
        copy.name, copy.data = "Hero_v1", mesh_of(first).copy()
        self.add_collection("My versions").objects.link(copy)
        self.bake(if_result_exists="REPLACE")
        directx = [image for image in bpy.data.images if image.name.startswith("Hero_baked_Normal_DX")]
        self.assertEqual(
            {image.name: [user.name for user in bpy.data.user_map(subset=[image])[image]] for image in directx},
            {
                "Hero_baked_Normal_DX": ["Hero_baked_Normal_GL"],
                "Hero_baked_Normal_DX.001": ["Hero_baked_Normal_GL.001"],
            },
        )

    def test_replace_keeps_a_directx_normal_map_that_a_copys_own_material_uses(self) -> None:
        # a copy the user kept, with a material of its own whose Normal Map node reads the DirectX map
        self.normal_map()
        first = self.bake()
        copy = first.copy()
        copy.name, copy.data = "Hero_v1", mesh_of(first).copy()
        material = material_of(first).copy()
        mesh_of(copy).materials[0] = material
        nodes = [node for node in tree_of(material).nodes if isinstance(node, ShaderNodeTexImage)]
        texture = next(node for node in nodes if must(node.image).name == "Hero_baked_Normal_GL")
        texture.image = bpy.data.images["Hero_baked_Normal_DX"]
        self.add_collection("My versions").objects.link(copy)
        self.bake(if_result_exists="REPLACE")
        self.assertEqual(must(texture.image).name, "Hero_baked_Normal_DX.001", "the copy lost its texture")

    def test_replace_when_the_results_own_material_uses_its_directx_normal_map(self) -> None:
        # a node of the result's material that reads the DirectX map, which no material links otherwise
        self.normal_map()
        first = self.bake()
        self.add_node(material_of(first), "TexImage", image=bpy.data.images["Hero_baked_Normal_DX"])
        self.bake(if_result_exists="REPLACE")
        self.assertEqual(
            sorted(image.name for image in bpy.data.images if image.get(RESULT)),
            ["Hero_baked_BaseColor", "Hero_baked_Normal_DX", "Hero_baked_Normal_GL"],
        )

    def test_replace_when_the_result_has_its_material_twice(self) -> None:
        # in two slots of its mesh, added by the user: Replace removes the material once
        first = self.bake()
        mesh_of(first).materials.append(material_of(first))
        self.bake(if_result_exists="REPLACE")
        self.assertEqual({m.name for m in bpy.data.materials}, {"Red", "Hero_baked"})

    def test_replace_keeps_copies_and_their_textures(self) -> None:
        first = self.bake()
        versions = self.add_collection("My versions")
        for name, with_mesh in (("Hero_v1", True), ("Hero_v1_linked", False)):
            copy = first.copy()
            copy.name = name
            copy.data = mesh_of(first).copy() if with_mesh else first.data
            versions.objects.link(copy)
        self.recolor(BLUE)
        result = self.bake(if_result_exists="REPLACE")
        self.assertEqual({o.name for o in versions.objects}, {"Hero_v1", "Hero_v1_linked"})
        self.assertEqual((result.name, material_of(result).name), ("Hero_baked", "Hero_baked"))
        bpy.ops.wm.save_as_mainfile(filepath=str(self.folder / "scene.blend"))
        bpy.ops.wm.open_mainfile(filepath=str(self.folder / "scene.blend"))
        for name, color in (("Hero_v1", RED), ("Hero_v1_linked", RED), ("Hero_baked", BLUE)):
            nodes = tree_of(material_of(bpy.data.objects[name])).nodes
            image = next(node.image for node in nodes if isinstance(node, ShaderNodeTexImage))
            self.assertIn(color, self.colors_in(must(image)), f"{name} has the wrong texture")

    def test_two_maps_with_one_file_name_stop_before_the_bake(self) -> None:
        # each pair would write one file, on a Mac's disk too, which tells no capitals from small letters
        for endings, said in (
            ({"Metallic": "X", "Roughness": "X"}, 'Metallic and Roughness end with "X"'),
            ({"Metallic": "Roughness"}, 'Metallic and Roughness end with "Roughness"'),  # Roughness's own ending
            ({"Metallic": "rough", "Roughness": "Rough"}, 'Metallic and Roughness end with "rough"'),
            ({"Metallic": "Normal_DX"}, 'Metallic and Normal end with "Normal_DX"'),  # Normal's DirectX file
        ):
            self.assertStops(said, texture_names=endings, always_bake=["Base Color", "Metallic", "Roughness"])
        self.assertEqual(list(self.textures.glob("*")) if self.textures.exists() else [], [])
        self.assertNotIn("Hero_baked", bpy.data.collections)
        # the setting's tooltip says the rule
        description = self.settings.properties(scene()).bl_rna.properties["texture_names"].description
        self.assertIn("Each map needs an ending of its own, capitals aside", description)

    def test_folder_that_cannot_be_used_stops_before_the_bake(self) -> None:
        # a folder that Blender may not save in, then one that can't be made, as its parent is a file
        self.textures.mkdir()
        self.textures.chmod(0o555)
        self.addCleanup(self.textures.chmod, 0o755)
        self.assertStops(
            f"Blender is not allowed to save files in this folder:\n{self.textures}\nPick another Output Folder."
        )
        file = self.folder / "file"
        file.write_text("")
        under_a_file = file / "textures"
        self.assertStops(
            f"The folder for the textures cannot be made:\n{under_a_file}\n{os.strerror(errno.ENOTDIR)}\n"
            "Pick another Output Folder.",
            output_folder=str(under_a_file),
        )

    def test_failed_save_keeps_the_old_files_and_the_new_textures(self) -> None:
        self.bake()
        file = self.textures / "Hero_baked_BaseColor.png"
        before = file.read_bytes()
        self.recolor(BLUE)
        with mock.patch.object(os, "replace", side_effect=OSError("disk full")):
            result = self.bake(if_result_exists="REPLACE")
        self.assertEqual(file.read_bytes(), before)
        self.assertEqual([f.name for f in self.textures.iterdir()], [file.name])
        image = self.baked_maps(result)["BaseColor"]
        self.assertTrue(image.packed_file)
        self.assertIn(BLUE, self.colors_in(image))
        self.assertWarned("could not be saved", "disk full")

    def test_names_in_any_language_get_their_own_files(self) -> None:
        self.hero.name = "Герой"
        self.bake(hide_originals=False)
        self.hero.name = "Обувь"
        self.select_collection("Обувь")
        self.bake()
        self.assertEqual(len(list(self.textures.iterdir())), 2)


class Stops(BakeTestCase):
    """When it cannot work, it says why and leaves nothing behind."""

    def test_crash_in_the_middle_leaves_nothing_behind(self) -> None:
        self.add_mesh("cube", "A", 0, self.add_material("A", RED, Roughness=0.1))
        self.add_mesh("cube", "B", 4, self.add_material("B", BLUE, Roughness=0.9))
        self.set_settings(always_bake=["Base Color", "Normal", "Coat Weight"])
        before = self.everything()
        # Base Color, Roughness and Normal, with its two images, are baked, and Coat Weight crashes. An error in an
        # operator reaches Python as a RuntimeError that quotes it (measured 2026-12-07 in Blender 5.3.0)
        effects = [mock.DEFAULT, mock.DEFAULT, mock.DEFAULT, ValueError("simulated crash")]
        crash = mock.Mock(wraps=self.maps.bake_channel, side_effect=effects)
        with (
            mock.patch.object(importlib.import_module(JOB + ".bake"), "bake_channel", crash),
            self.assertRaisesRegex(RuntimeError, "ValueError: simulated crash"),
        ):
            self.press_bake()
        self.assertEqual(self.everything(), before)
        self.assertEqual((must(bpy.context.window).scene, bpy.context.mode), (scene(), "OBJECT"))

    def test_a_cancelled_bake_is_not_taken_for_a_result(self) -> None:
        self.add_mesh("cube", "A", 0, self.add_material("A"))
        self.set_settings()
        before = self.everything()
        with mock.patch.object(self.maps, "bpy", wraps=bpy) as fake:
            fake.ops.object.bake = lambda **_: {"CANCELLED"}
            fake.context, fake.data, fake.types, fake.path, fake.app = (
                bpy.context,
                bpy.data,
                bpy.types,
                bpy.path,
                bpy.app,
            )
            self.assertFalse(self.press_bake())
        self.assertIn("stopped the bake", self.output.getvalue())
        self.assertEqual(self.everything(), before)

    def test_bake_is_disabled_until_a_collection_is_picked_and_says_why(self) -> None:
        self.add_mesh("cube", "A", 0, self.add_material("A"))
        self.assertTrue(bake_button().poll())
        view_layer().active_layer_collection = view_layer().layer_collection
        self.assertFalse(bake_button().poll())
        # without a window, Python gets the reason a button gives in its tooltip (measured 2026-12-07 in Blender 5.3.0)
        with self.assertRaisesRegex(RuntimeError, "Click a collection in the Outliner first"):
            bake_button()()

    def test_no_meshes(self) -> None:
        self.add_empty("Empty")
        self.assertStops(
            'There are no meshes to bake in "Hero". Put meshes in "Hero", or click another collection in the Outliner.'
        )

    def test_no_meshes_left_after_what_the_bake_skips_stops_it_and_names_what_it_skipped(self) -> None:
        # the report of a stop says only why, so the stop names what the report's details would
        self.add_mesh("cube", "Secret", 0).hide_set(True)
        self.add_mesh("cube", "Sandal", 2, collection=self.add_collection("Feet", self.hero))
        self.layer("Hero").children["Feet"].hide_viewport = True
        self.add_mesh("cube", "Ghost", 4, collection=self.add_collection("Old", self.hero))
        self.layer("Hero").children["Old"].exclude = True
        self.assertStops(
            'There are no meshes to bake in "Hero".\n'
            "Skipped because unticked in the Outliner: Old\n"
            "Child collections skipped because hidden: Feet\n"
            "Skipped because hidden: Secret\n"
            "To bake what was skipped, tick it in the Outliner, or turn on its eye, monitor and camera."
        )

    def test_meshes_without_faces_stop_the_bake_and_say_what_to_do(self) -> None:
        mesh = bpy.data.meshes.new("Dots")
        mesh.from_pydata([(0, 0, 0), (1, 0, 0)], [], [])
        self.hero.objects.link(bpy.data.objects.new("Dots", mesh))
        self.assertStops(
            'None of the meshes has any faces. Put meshes with faces in "Hero", or click another collection in the '
            "Outliner."
        )

    def test_a_mesh_whose_materials_use_too_many_uv_maps_stops_the_bake_and_says_what_to_do(self) -> None:
        # the clone keeps each UV map that a material reads, and the bake adds its own. Blender allows 8 UV maps
        mat = self.add_material("Layered")
        box = self.add_mesh("cube", "Box", 0, mat)
        for number in range(7):
            mesh_of(box).uv_layers.new(name=f"Layer {number}")
            self.add_node(mat, "UVMap", uv_map=f"Layer {number}")
        self.assertStops('"Box" uses too many UV maps (Blender allows 8). Make its materials use fewer UV maps.')

    def test_unticked_collection(self) -> None:
        # Blender picks the scene's collection when the one picked is unticked (measured 2026-12-07 in Blender 5.3.0),
        # so the result is picked, whose original is unticked. Bake is then disabled, and says why
        self.add_mesh("cube", "A", 0, self.add_material("A"))
        self.bake()
        self.select_collection("Hero_baked")
        self.layer("Hero").exclude = True
        self.assertFalse(bake_button().poll())
        with self.assertRaisesRegex(RuntimeError, '"Hero" is unticked in the Outliner. Tick it first.'):
            bake_button()()

    def test_settings_with_a_typing_mistake(self) -> None:
        self.add_mesh("cube", "Head")
        self.assertStops("Unknown map: Rougness", never_bake=["Rougness"])

    def test_a_detail_boost_row_whose_mesh_the_bake_does_not_take_stops_it_and_says_why(self) -> None:
        # a row holds the mesh picked, which can change since, or any object set from Python. Each cause has a message
        # of its own, which names the place that leaves the mesh out
        head = self.add_mesh("cube", "Head", 0, self.add_material("A"))
        self.add_mesh("cube", "Secret", 2).hide_set(True)
        self.add_mesh("cube", "Sandal", 4, collection=self.add_collection("Feet", self.hero))
        self.layer("Hero").children["Feet"].hide_viewport = True
        self.add_mesh("cube", "Ghost", 6, collection=self.add_collection("Unticked", self.hero))
        self.layer("Hero").children["Unticked"].exclude = True
        self.add_mesh("cube", "Moved", 8, collection=self.add_collection("Elsewhere"))
        rocks = self.add_collection("Rocks")
        self.add_mesh("cube", "Rock", 10, collection=rocks)
        instance = self.add_empty("Rocks here")  # it copies Rock, from outside the collection
        instance.instance_type, instance.instance_collection = "COLLECTION", rocks
        cutter = self.add_mesh("cube", "Cutter", 12)
        cutter.display_type = "WIRE"
        add_modifier(head, "BOOLEAN", object=cutter)
        self.hero.objects.link(bpy.data.objects.new("Rope", bpy.data.curves.new("Rope", "CURVE")))
        pick = "Pick another mesh in its row, or remove the row."
        cases = [
            (
                "Secret",
                'the mesh "Secret" of a row is hidden. Turn on the eye, monitor and camera of "Secret", pick another '
                "mesh in its row, or remove the row.",
            ),
            (
                "Sandal",
                'the mesh "Sandal" of a row is in "Feet", which is hidden. Turn on the eye, monitor and camera of '
                '"Feet", pick another mesh in its row, or remove the row.',
            ),
            (
                "Ghost",
                'the mesh "Ghost" of a row is in "Unticked", which is unticked in the Outliner. Tick it, pick another '
                "mesh in its row, or remove the row.",
            ),
            ("Moved", 'the mesh "Moved" of a row is not in "Hero". ' + pick),
            ("Rock", 'the mesh "Rock" of a row is not in "Hero". ' + pick),
            (
                "Cutter",
                'the mesh "Cutter" of a row only cuts holes in other meshes, so the bake leaves it out. ' + pick,
            ),
            ("Rope", '"Rope" of a row is not a mesh. Pick a mesh in its row, or remove the row.'),
        ]
        for name, said in cases:
            self.assertStops("Detail Boost: " + said, detail_boost={name: 2})

    def test_two_detail_boost_rows_of_one_mesh_stop_the_bake(self) -> None:
        # the bake would keep the boost of one of them only. The panel never offers a row another's mesh, but Python or
        # Add's operator can give it one
        head = self.add_mesh("cube", "Head", 0, self.add_material("A"))
        self.set_settings()
        for boost in (2.0, 0.5):
            row = self.settings.properties(scene()).detail_boost.add()
            row.mesh, row.boost = head, boost
        self.assertStopped('Detail Boost: two rows hold the mesh "Head". Remove one of them.')

    def test_a_detail_boost_row_whose_mesh_was_deleted_in_the_viewport_stops_the_bake(self) -> None:
        # a delete in the 3D viewport, X or the Delete key, leaves the mesh in the file, in no collection, as the row
        # holds it. The stop says so, in the popup too
        self.add_mesh("cube", "Head", 0, self.add_material("A"))
        gone = self.add_mesh("cube", "Gone", 2)
        self.set_settings(detail_boost={"Gone": 2})
        delete(gone)
        self.assertEqual((gone.users_collection, self.settings.properties(scene()).detail_boost[0].mesh), ((), gone))
        self.assertStopped(
            'Detail Boost: the mesh "Gone" of a row was deleted. Pick another mesh in its row, or remove the row.'
        )

    def test_a_detail_boost_row_without_a_mesh_stops_the_bake(self) -> None:
        # the field's X empties a row
        self.add_mesh("cube", "Head", 0, self.add_material("A"))
        self.set_settings()
        self.settings.properties(scene()).detail_boost.add().boost = 2
        self.assertStopped("Detail Boost: a row has no mesh. Pick a mesh in it, or remove the row.")

    def test_a_detail_boost_row_whose_mesh_was_deleted_globally_is_empty_and_stops_the_bake(self) -> None:
        # Delete Globally removes the mesh from the file, which empties the row, as the field's X does. So does a delete
        # in the Outliner, which only a window has (`KVE_PG_mesh_boost`)
        self.add_mesh("cube", "Head", 0, self.add_material("A"))
        gone = self.add_mesh("cube", "Gone", 2)
        self.set_settings(detail_boost={"Gone": 2})
        delete(gone, globally=True)
        row = self.settings.properties(scene()).detail_boost[0]
        self.assertEqual(("Gone" in bpy.data.objects, row.mesh, row.boost), (False, None, 2))
        self.assertStopped("Detail Boost: a row has no mesh. Pick a mesh in it, or remove the row.")

    def test_an_empty_uv_name_or_suffix_stops_the_bake(self) -> None:
        # neither property can refuse an empty text. Someone who empties Suffix to leave it out of the files' names is
        # told the setting that does it
        self.add_mesh("cube", "A", 0, self.add_material("A"))
        self.assertStops("UV Name cannot be empty. Type a name for the result's UV map.", uv_name="")
        self.assertStops(
            "Suffix cannot be empty, as it keeps the result's name apart from the original's in Blender. To leave it "
            "out of the texture files' names, turn off Suffix in File Names.",
            suffix="",
        )

    def test_an_empty_output_folder_stops_the_bake_and_says_what_it_takes(self) -> None:
        # its text deleted in the panel: no folder can be made of an empty path
        self.add_mesh("cube", "A", 0, self.add_material("A"))
        self.assertStops(
            "Output Folder cannot be empty. Pick a folder for the textures. // is the folder of the .blend.",
            output_folder="",
        )

    def test_running_on_the_result_uses_the_original(self) -> None:
        self.add_mesh("cube", "A", 0, self.add_material("A"))
        self.bake()
        self.select_collection("Hero_baked")
        self.assertEqual(self.bake(if_result_exists="REPLACE").name, "Hero_baked")
        self.assertNotIn("Hero_baked_baked", bpy.data.collections)


class Warnings(BakeTestCase):
    """Things that cannot be baked exactly must not go unnoticed."""

    def test_lost_detail(self) -> None:
        mat = self.add_material("Sharp")
        self.add_texture(mat, self.checker(size=1024))
        self.add_mesh("plane", "Small", 0, mat, size=1)
        self.add_mesh("plane", "Big", 8, self.add_material("Plain"), size=8)
        self.bake()
        self.assertWarned("lose more than half", "Sharp (1024 to")

    def test_tiled_texture_counts_every_repeat(self) -> None:
        mat = self.add_material("Bricks")
        texture = self.add_texture(mat, self.checker(size=64))
        mapping = self.add_node(mat, "Mapping")
        set_value(mapping.inputs["Scale"], (20, 20, 1))  # 1280 px across: more than twice the tests' 512 px
        self.link(mat, self.add_node(mat, "TexCoord").outputs["UV"], mapping.inputs["Vector"])
        self.link(mat, mapping.outputs[0], texture.inputs["Vector"])
        self.add_mesh("plane", "Wall", 0, mat, size=1)
        self.bake()
        self.assertWarned("Bricks (1280 to")

    def test_no_warning_when_the_texture_is_big_enough(self) -> None:
        mat = self.add_material("Soft")
        self.add_texture(mat, self.checker(size=64))
        self.add_mesh("plane", "Wall", 0, mat)
        self.bake()
        self.assertNoWarnings()

    def test_colour_that_changes_with_the_point_of_view(self) -> None:
        mat = self.add_material("Rim")
        self.link(mat, self.add_node(mat, "LayerWeight").outputs["Facing"], self.shader(mat).inputs["Roughness"])
        self.add_mesh("cube", "Box", 0, mat)
        self.bake()
        self.assertWarned("Rim", "point of view")

    def test_box_projection_only_matters_on_a_rotated_mesh(self) -> None:
        mat = self.add_material("Box")
        self.add_texture(mat, self.checker(size=32), projection="BOX")
        ob = self.add_mesh("cube", "Crate", 0, mat)
        ob.scale = (2, 2, 2)
        self.bake()
        self.assertNoWarnings()
        ob.rotation_euler = (0, 0, 0.5)
        self.bake(suffix="_turned")
        self.assertWarned("box projection", "Crate")

    def test_warnings_name_the_material_as_the_user_does(self) -> None:
        mat = self.add_material("Mine")
        mood = self.add_node(mat, "Attribute", attribute_type="OBJECT", attribute_name="mood")
        reads = {
            "UV map called": (self.add_node(mat, "UVMap", uv_map="Gone").outputs[0], "Base Color"),
            "object property": (mood.outputs[0], "Roughness"),
            "Object Info > Random": (self.add_node(mat, "ObjectInfo").outputs["Random"], "Metallic"),
        }
        for output, target in reads.values():
            self.link(mat, output, self.shader(mat).inputs[target])
        self.add_mesh("cube", "Box", 0, mat)
        self.bake()
        for said in reads:
            self.assertWarned('"Mine"', said)

    def test_anisotropic_metal(self) -> None:
        self.add_mesh("cube", "Pan", 0, self.add_material("Brushed", Metallic=1.0, Anisotropic=0.8))
        self.bake()
        self.assertWarned("Anisotropic", "Brushed")

    def test_missing_texture_file(self) -> None:
        image = self.checker(size=16)
        image.filepath_raw, image.file_format = str(self.folder / "gone.png"), "PNG"
        image.save()
        os.remove(self.folder / "gone.png")
        image.reload()
        mat = self.add_material("Lost")
        self.add_texture(mat, image)
        self.add_mesh("cube", "Box", 0, mat)
        self.bake()
        self.assertWarned("missing", "checker")

    def test_animated_original(self) -> None:
        ob = self.add_mesh("cube", "Door", 0, self.add_material("Wood"))
        ob.keyframe_insert("location")
        self.bake()
        self.assertWarned("Door", "does not move")


# The values a bake reads by default: the settings at the top of collection_bake.py before it became this job, the
# formats by kind of map that came after, the UV Padding that Texture Size suggests at 2048, and the settings added or
# changed since
TODAY: dict[str, float | str | list[str] | dict[str, str]] = {
    "suffix": "_baked",
    "suffix_in_file_names": True,
    "if_result_exists": "REPLACE",
    "texture_size": 2048,
    "bake_padding_px": "AUTO",
    "bake_padding_type": "EXTEND",
    "samples": 16,
    "color_file_format": "PNG",
    "color_bit_depth": 8,
    "color_quality": 90,
    "data_file_format": "PNG",
    "data_bit_depth": 8,
    "normal_file_format": "PNG",
    "normal_bit_depth": 16,
    "bit_depth_per_map": {},
    "output_folder": "//baked_textures",
    "pack_into_blend": False,
    "always_bake": ["Base Color"],
    "never_bake": [],
    "texture_names": {},
    "uv_padding": 0.008,
    "min_uv_fill": 0.35,
    "uv_name": "UVMap",
    "uv_method": "REPACK",
    "even_detail": True,
    "detail_boost": [],  # the rows, each a mesh and its boost
    "rotate_islands": True,
    "pack_shape": "CONCAVE",
    "smart_uv_angle": 66.0,
    "fix_overlaps": True,
    "apply_modifiers": True,
    "keep_shape_keys": True,
    "keep_armature": True,
    "hide_originals": True,
}
# The settings at the top of collection_bake.py before it became this job, as the script named them. A setting that the
# job drops or renames leaves TODAY, not this list
SCRIPT_SETTINGS = {
    "SOURCE_COLLECTION",
    "SUFFIX",
    "INCLUDE_CHILD_COLLECTIONS",
    "INCLUDE_HIDDEN",
    "IF_RESULT_EXISTS",
    "TEXTURE_SIZE",
    "BAKE_PADDING_PX",
    "BAKE_PADDING_TYPE",
    "SAMPLES",
    "FILE_FORMAT",
    "BIT_DEPTH",
    "BIT_DEPTH_PER_MAP",
    "OUTPUT_FOLDER",
    "PACK_INTO_BLEND",
    "NORMAL_FORMAT",
    "ALWAYS_BAKE",
    "NEVER_BAKE",
    "TEXTURE_NAMES",
    "UV_PADDING",
    "MIN_UV_FILL",
    "UV_NAME",
    "UV_METHOD",
    "EVEN_DETAIL",
    "DETAIL_BOOST",
    "ROTATE_ISLANDS",
    "PACK_SHAPE",
    "SMART_UV_ANGLE",
    "FIX_OVERLAPS",
    "APPLY_MODIFIERS",
    "KEEP_SHAPE_KEYS",
    "KEEP_ARMATURE",
    "HIDE_ORIGINALS",
}
# The values of each setting that had fixed values, a dropdown now, as "table.column" for a column of a table. A dropdown
# whose values change lists none here, as Blender gives them only for the data they belong to: their tests do
CHOICES = {
    "if_result_exists": ["STOP", "REPLACE"],
    "texture_size": ["512", "1024", "2048", "4096"],
    "bake_padding_type": ["EXTEND", "ADJACENT_FACES"],
    "color_file_format": ["PNG", "JPEG"],
    "color_bit_depth": ["8", "16"],
    "data_file_format": ["PNG"],
    "data_bit_depth": ["8", "16"],
    "normal_file_format": ["PNG"],
    "normal_bit_depth": ["8", "16"],
    "bit_depth_per_map.map": [],  # the maps that no other row has
    "bit_depth_per_map.bit_depth": ["8", "16"],
    "texture_names.map": [],
    "uv_method": ["REPACK", "SMART"],
    "pack_shape": ["CONCAVE", "CONVEX", "AABB"],
}


def identifiers(group: BlenderRNA | Struct) -> set[str]:
    """The properties of a group of properties, without those every group has."""
    return {prop.identifier for prop in group.properties} - {"rna_type", "name"}


def delete(ob: Object, globally: bool = False) -> None:
    """Deletes an object as the 3D viewport's Delete does: Blender keeps it in the file while a row of Detail Boost holds
    it, in no collection. Or, `globally`, as its Delete Globally does, which removes it from the file."""
    # the stubs leave out that the override is a context manager
    with cast(contextlib.AbstractContextManager[object], bpy.context.temp_override(selected_objects=[ob])):
        assert bpy.ops.object.delete(use_global=globally) == {"FINISHED"}


def assert_todays(test: BakeTestCase) -> None:
    """Fails unless a bake reads every setting at its value of today (TODAY), and Bake Padding, which a bake reads with
    Auto Bake Padding off only, is what Auto gives at the defaults."""
    group = test.settings.properties(scene())
    test.settings.load(group)
    loaded = vars(test.settings.settings)
    test.assertEqual(sorted(loaded), sorted(TODAY))
    for name, value in TODAY.items():
        if isinstance(value, float):  # Blender keeps a property's number in 32 bits
            test.assertAlmostEqual(loaded[name], value, 5, name)
        else:
            test.assertEqual(loaded[name], value, name)
    test.assertEqual((group.bake_padding_auto, group.bake_padding_px), (True, 16))


class Settings(BakeTestCase):
    """The job's properties on the Scene, which a bake reads as the script read its settings."""

    def test_every_setting_has_its_property_with_todays_value_as_its_default(self) -> None:
        group = self.settings.properties(scene())
        assert_todays(self)
        # each property is a setting's, its "Auto" too, and has a label and a description
        self.assertEqual(identifiers(group.bl_rna), {*TODAY, "bake_padding_auto"})
        unexplained = [p.identifier for p in group.bl_rna.properties if not (p.name and p.description)]
        self.assertEqual(set(unexplained) - {"rna_type", "name"}, set())

    def test_a_setting_with_fixed_values_is_a_dropdown_of_them(self) -> None:
        properties = self.settings.properties(scene()).bl_rna.properties
        dropdowns: dict[str, list[str]] = {}
        for prop in properties:
            columns = (
                must(cast(CollectionProperty, prop).fixed_type).properties if prop.type == "COLLECTION" else [prop]
            )
            for column in columns:
                if column.type == "ENUM":
                    name = prop.identifier + ("." + column.identifier if column != prop else "")
                    dropdowns[name] = [item.identifier for item in cast(EnumProperty, column).enum_items]
        self.assertEqual(dropdowns, CHOICES)

    def test_always_bake_holds_its_default_row_until_it_changes(self) -> None:
        group = self.settings.properties(scene())
        self.assertEqual(len(group.always_bake), 0, "Blender gives a list no rows")
        self.fill_defaults()
        self.assertEqual([row.name for row in group.always_bake], TODAY["always_bake"])
        group.always_bake.clear()
        self.fill_defaults()  # a list that changed keeps its rows
        self.settings.load(group)
        self.assertEqual(self.settings.settings.always_bake, [])

    def test_a_change_of_the_colour_maps_format_takes_its_options_to_their_defaults(self) -> None:
        # a colour map's bit depth is 8 as a PNG and as a JPEG, which has no other, and a JPEG's quality is 90
        group = self.settings.properties(scene())
        for file_format in ("JPEG", "PNG"):
            group.color_bit_depth, group.color_quality = "16", 50
            group.color_file_format = file_format
            self.assertEqual((group.color_bit_depth, group.color_quality), ("8", 90), file_format)

    def test_picking_the_colour_maps_format_they_have_keeps_their_options(self) -> None:
        # Blender calls a property's update on every set, the same value included (measured 2026-12-08 in Blender 5.3.0)
        group = self.settings.properties(scene())
        group.color_bit_depth = "16"
        group.color_file_format = "PNG"
        self.assertEqual(group.color_bit_depth, "16")
        group.color_file_format = "JPEG"
        group.color_quality = 50
        group.color_file_format = "JPEG"
        self.assertEqual(group.color_quality, 50)

    def test_picking_a_texture_size_sets_uv_padding_to_the_one_it_suggests(self) -> None:
        # as a change of Colour Maps' format resets its options. A size picked again keeps UV Padding: the default size
        # too, while Texture Size was never set
        group = self.settings.properties(scene())
        group.uv_padding = 0.05
        group.texture_size = "2048"
        self.assertAlmostEqual(group.uv_padding, 0.05, 5)
        suggested_paddings: list[tuple[TextureSize, float]] = [
            ("512", 0.032),
            ("1024", 0.016),
            ("4096", 0.006),
            ("2048", 0.008),
        ]
        for size, suggested in suggested_paddings:
            group.uv_padding = 0.05
            group.texture_size = size
            self.assertAlmostEqual(group.uv_padding, suggested, 5, size)
            group.uv_padding = 0.05
            group.texture_size = size
            self.assertAlmostEqual(group.uv_padding, 0.05, 5, size)

    def test_uv_padding_min_uv_fill_samples_and_boosts_stay_in_the_range_the_bake_takes(self) -> None:
        # Blender keeps each one in its range as it is set, in the panel or from Python, so the bake needs no check of
        # its own. Min UV Fill is a part of the texture, 0.35 for 35 %
        group = self.settings.properties(scene())
        row = group.detail_boost.add()
        kept: list[tuple[KVE_PG_collection_bake | KVE_PG_mesh_boost, str, float, float]] = [
            (group, "uv_padding", -0.1, 0.0),
            (group, "uv_padding", 0.5, 0.2),
            (group, "min_uv_fill", -0.5, 0.0),
            (group, "min_uv_fill", 35.0, 1.0),
            (group, "samples", 0, 1),
            (row, "boost", 0.01, 0.05),
            (row, "boost", 50.0, 20.0),
        ]
        for data, name, asked, value in kept:
            setattr(data, name, asked)
            got: float = getattr(data, name)
            self.assertAlmostEqual(got, value, 5, (name, asked))

    def test_smart_uv_angle_goes_from_0_to_90_degrees_as_smart_uv_project_does(self) -> None:
        group = self.settings.properties(scene())
        for asked, kept in ((-10, 0), (120, 90)):
            group.smart_uv_angle = math.radians(asked)
            self.assertAlmostEqual(math.degrees(group.smart_uv_angle), kept, 4, asked)

    def test_the_blend_saves_the_settings(self) -> None:
        group = self.settings.properties(scene())
        group.texture_size, group.color_file_format = "1024", "JPEG"
        group.never_bake.add().name = "IOR"
        group.fill_default_rows("always_bake")  # then emptied: a list with a row by default
        group.always_bake.clear()
        row = group.detail_boost.add()  # a row holds its mesh itself
        row.mesh, row.boost = self.add_mesh("cube", "Head"), 2
        bpy.ops.wm.save_as_mainfile(filepath=str(self.folder / "scene.blend"))
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.assertEqual(self.settings.properties(scene()).texture_size, "2048")
        bpy.ops.wm.open_mainfile(filepath=str(self.folder / "scene.blend"))
        group = self.settings.properties(scene())
        self.assertEqual((group.texture_size, group.color_file_format), ("1024", "JPEG"))
        self.assertEqual([row.name for row in group.never_bake], ["IOR"])
        self.assertEqual([(row.mesh, row.boost) for row in group.detail_boost], [(bpy.data.objects["Head"], 2)])
        self.settings.load(group)
        self.assertEqual(self.settings.settings.always_bake, [])

    def test_the_output_folder_takes_a_path_in_the_folder_of_the_blend(self) -> None:
        # without the option, Blender warns that `//` isn't supported, as the folder button sets such a path
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            self.settings.properties(scene()).output_folder = "//baked"
        self.assertEqual([str(warning.message) for warning in caught], [])

    def test_the_tests_set_every_property(self) -> None:
        # the tests run with their own settings, not with the properties' defaults. BakeTestCase.set_settings sets
        # output_folder to a temporary folder of each test's own
        self.assertEqual(identifiers(self.settings.properties(scene()).bl_rna), {*SETTINGS, "output_folder"})

    def test_no_text_of_the_job_names_a_setting_as_the_script_did(self) -> None:
        # a message names the property's label, as the panel shows it. The script named its settings in capitals: the
        # test looks for each of the script's names, and for every setting's name so
        folder = Path(must(importlib.import_module(JOB).__file__)).parent
        names = SCRIPT_SETTINGS | {name.upper() for name in TODAY}
        found = [
            (file.name, node.value)
            for file in sorted(folder.glob("*.py"))
            for node in ast.walk(ast.parse(file.read_text(encoding="utf-8")))
            if isinstance(node, ast.Constant)
            and isinstance(node.value, str)
            and names & set(re.findall(r"\w+", node.value))
        ]
        self.assertEqual(found, [])


# The sections of the job's body, in the order the panel draws them, by their titles, each with the properties it shows
SECTIONS = {
    "Result": {"suffix", "suffix_in_file_names", "if_result_exists", "hide_originals"},
    "Textures": {
        "texture_size",
        "bake_padding_auto",
        "bake_padding_px",
        "bake_padding_type",
        "samples",
        *FORMATS,
        "bit_depth_per_map",
        "output_folder",
        "pack_into_blend",
    },
    "Which Maps": {"always_bake", "never_bake", "texture_names"},
    "UVs": {
        "uv_padding",
        "min_uv_fill",
        "uv_name",
        "uv_method",
        "even_detail",
        "detail_boost",
        "rotate_islands",
        "pack_shape",
        "smart_uv_angle",
        "fix_overlaps",
    },
    "What the Meshes Keep": {"apply_modifiers", "keep_shape_keys", "keep_armature"},
}
TABLE = "kve.collection_bake_table"  # the operator of the buttons of a table or a list to tick
ADD_MENU = "KVE_MT_collection_bake_add_"  # the menu of a table's Add, by the table's name after this
PROPERTIES = "kve_collection_bake"  # the Scene's property that holds the job's settings, which a reset names
# What ends the row of a setting at its default: an empty place, as wide as the reset dot's column
EMPTY_END = ("label", "", "BLANK1", "")


def shown(cell: Row) -> str | float:
    """The value that a field shows: a mesh's name, in a field of objects."""
    value: object = getattr(cell.data, cell.name)
    if isinstance(value, Object):
        return value.name
    assert isinstance(value, str | float)
    return value


class Body(BakeTestCase):
    """The job's body in the panel: the Bake button, then its settings in sections."""

    def drawn(self) -> list[tuple[str, Row]]:
        """Each row of the job's body, with the title of its section."""
        return list(walk(draw(self.added(Panel)[0])[1:]))

    def buttons(self, table: "Rows", action: "Action") -> list[Row]:
        """The buttons of a table or a list that do an action: TICK, ADD or REMOVE."""
        return [
            row
            for _, row in self.drawn()
            if row.name == TABLE and row.given("table") == table and row.given("action") == action
        ]

    def tick(self, table: "TickList", map_name: str) -> None:
        """Clicks the checkbox of a map in a list to tick."""
        pressed(next(row for row in self.buttons(table, "TICK") if row.text == map_name))

    def ticked(self, table: "TickList") -> dict[str, bool]:
        """Each map of a list to tick, and whether it is ticked."""
        return {row.text: row.icon == "CHECKBOX_HLT" for row in self.buttons(table, "TICK")}

    def rows(self, table: "TableName") -> list[tuple[str, str | float]]:
        """The rows of a table: each one's map or mesh, and its value."""
        group = self.settings.properties(scene())
        if table == "detail_boost":
            return [(row.mesh.name if row.mesh else "", row.boost) for row in group.detail_boost]
        if table == "texture_names":
            return [(row.name, row.ending) for row in group.texture_names]
        return [(row.name, row.bit_depth) for row in group.bit_depth_per_map]

    def test_every_setting_shows_once_in_the_section_of_its_group(self) -> None:
        group = self.settings.properties(scene())
        shown: dict[str, set[str]] = {}
        # each property once for each time it shows: a table by its Add, a list by its section, a folder by its button
        drawn: list[str] = []
        lists = self.list_sections()
        for section, row in self.drawn():
            if row.kind == "prop" and row.data == group:
                name = row.name
            elif row.name == TABLE and row.given("action") == "ADD":
                name = str(row.given("table"))
            elif row.name == PICK_FOLDER:
                name = str(row.given("setting"))
            elif row.kind == "menu" and row.name.startswith(ADD_MENU):
                name = row.name.removeprefix(ADD_MENU)
            elif row in lists:
                name = row.name.removeprefix("kve_collection_bake_")
            else:
                continue
            drawn.append(name)
            shown.setdefault(section, set()).add(name)
        self.assertEqual(shown, SECTIONS)
        self.assertEqual(set().union(*SECTIONS.values()), identifiers(group.bl_rna), "a setting in no section")
        self.assertEqual(sorted(drawn), sorted(set(drawn)), "a setting shows twice")
        # each section opens and closes on its own, by its idname, and starts open
        sections = [row for row in draw(self.added(Panel)[0]) if row.kind == "panel"]
        self.assertEqual([row.closed for row in sections], [False] * len(SECTIONS))
        self.assertEqual(len({row.name for row in sections}), len(SECTIONS))

    def test_output_folder_shows_its_folder_as_text_right_after_the_folder_button(self) -> None:
        # the plugin's folder setting, whose own tests say what its rows show (`FolderTest`): nothing to type into.
        # Output Folder's label is on a row of its own, which ends with its reset dot (`ends`)
        group = self.settings.properties(scene())
        drawn = self.drawn()
        self.assertNotIn("output_folder", [row.name for _, row in drawn if row.kind == "prop"])
        rows = [must(row.body).rows for section, row in drawn if section == "Textures" and row.body]
        cells = next(cells for cells in rows if any(cell.name == PICK_FOLDER for cell in cells))
        self.assertEqual(
            [(cell.kind, cell.name, cell.text) for cell in cells],
            [("operator", PICK_FOLDER, ""), ("label", "", group.output_folder)],
        )
        self.assertEqual((cells[0].given("settings"), cells[0].given("setting")), (PROPERTIES, "output_folder"))
        title = [row for _, row in drawn if row.kind == "label" and row.text == self.settings.label("output_folder")]
        self.assertEqual(len(title), 1)

    def test_pack_into_blend_alone_shows_its_box_on_the_left(self) -> None:
        # why: `draw_body`. Every other setting shows its label left of its field, a checkbox too
        group = self.settings.properties(scene())
        drawn = [row for _, row in self.drawn() if row.kind == "prop" and row.data == group]
        self.assertEqual({row.name for row in drawn if not row.split}, {"pack_into_blend"})

    def test_bake_padding_in_pixels_is_greyed_out_while_auto_is_on(self) -> None:
        def active() -> bool:
            return next(row.active for _, row in self.drawn() if row.name == "bake_padding_px")

        self.assertFalse(active())
        self.settings.properties(scene()).bake_padding_auto = False
        self.assertTrue(active())

    def test_an_option_that_does_not_apply_shows_its_only_value_disabled(self) -> None:
        # rather than hidden, so that the panel doesn't move as a format changes: JPEG is always 8 bit, and the formats
        # of data and normal maps are always PNG. JPEG Quality shows the value it starts at
        group = self.settings.properties(scene())

        def shown() -> dict[str, tuple[str | int, bool]]:
            """Each setting of the formats as the panel shows it: its value, and whether it can change."""
            drawn = [row for _, row in self.drawn() if row.kind == "prop" and row.data == group and row.name in FORMATS]
            values: dict[str, tuple[str | int, bool]] = {}
            for row in drawn:
                value: str | int = getattr(group, row.name)
                values[row.name] = (value, row.enabled)
            return values

        png = {
            "color_file_format": ("PNG", True),
            "color_bit_depth": ("8", True),
            "color_quality": (90, False),
            "data_file_format": ("PNG", False),
            "data_bit_depth": ("8", True),
            "normal_file_format": ("PNG", False),
            "normal_bit_depth": ("16", True),
        }
        self.assertEqual(shown(), png)
        group.color_file_format = "JPEG"
        jpeg = {
            **png,
            "color_file_format": ("JPEG", True),
            "color_bit_depth": ("8", False),
            "color_quality": (90, True),
        }
        self.assertEqual(shown(), jpeg)

    def test_a_line_comes_before_colour_maps_and_each_kind_of_map_sits_in_a_box_of_its_own(self) -> None:
        # the user's, 2026-12-11: a line sets the formats apart from the settings above them, and a box of Blender's
        # own, with its border and background, sets each kind of map apart from the others
        group = self.settings.properties(scene())
        textures = next(
            must(row.body).rows
            for row in draw(self.added(Panel)[0])
            if row.kind == "panel" and must(row.header).rows[0].text == "Textures"
        )

        def shown(row: Row) -> str:
            """A row of the section: a separator, by its type, a box, by the settings it shows, or the settings that a
            row out of any box shows."""
            if row.kind == "separator":
                return "separator " + row.name
            names = [cell.name for _, cell in walk([row]) if cell.kind == "prop" and cell.data == group]
            return " ".join(["box", *names] if row.box else names)

        rows = [shown(row) for row in textures]
        expected = [
            "separator LINE",
            "box color_file_format color_bit_depth color_quality",
            "box data_file_format data_bit_depth",
            "box normal_file_format normal_bit_depth",
        ]
        start = rows.index("samples") + 1
        self.assertEqual(rows[start : start + len(expected)], expected)
        # no other separator or box in the section
        self.assertEqual([row for row in rows if row.startswith(("separator", "box"))], expected)

    def table_column(self, table: "TableName") -> list[Row]:
        """The rows of a table's column, as the panel draws them: its title's, each of its rows', then its Add's."""
        title = self.settings.label(table)
        # the column's first row holds its title. The walk gives the column before the rows in it
        return next(
            must(row.body).rows
            for _, row in self.drawn()
            if row.body and any(cell.kind == "label" and cell.text == title for _, cell in walk(row.body.rows[:1]))
        )

    def table_cells(self, table: "TableName") -> list[list[Row]]:
        """The fields of each row of a table, as the panel draws them. The rows of a table's title and of its Add hold
        no field."""
        rows = [[cell for _, cell in walk([row]) if cell.kind == "prop"] for row in self.table_column(table)]
        return [cells for cells in rows if cells]

    def test_a_tables_rows_and_its_add_end_with_the_empty_place_of_the_reset_dot(self) -> None:
        # as the rows of the settings do, so that a table's fields end where theirs end. The table's title ends with
        # the table's own reset dot (`ends`)
        self.add_mesh("cube", "A")
        self.add_mesh("cube", "B", 3)
        tables: list[tuple[TableName, list[str]]] = [
            ("texture_names", ["Base Color", "Roughness"]),
            ("bit_depth_per_map", ["Metallic", "Roughness"]),
            ("detail_boost", ["A", "B"]),
        ]
        for table, names in tables:
            for name in names:
                self.add(table, name)
            column = self.table_column(table)
            self.assertEqual(len(column), len(names) + 2, table)
            for row in column[1:]:
                # a row, whose fields touch its end
                self.assertEqual((row.kind, row.column, row.align), ("layout", False, True), table)
                empty = self.inside(must(row.body).rows[-1])
                self.assertEqual((empty.kind, empty.name, empty.icon, empty.text), EMPTY_END, table)

    def table_rows(self, table: "TableName") -> list[list[tuple[str, str | float, bool, bool]]]:
        """The fields of each row of a table as the panel shows them: each one's property, its value, whether it shows
        active, not greyed out, and whether it can change."""
        return [
            [(cell.name, shown(cell), cell.active, cell.enabled) for cell in cells] for cells in self.table_cells(table)
        ]

    def test_bit_depth_per_map_offers_only_data_maps(self) -> None:
        # colour and normal maps each have their kind's bit depth. A row of Bit Depth per Map always applies, so none
        # shows greyed out, while Colour Maps is JPEG too
        group = self.settings.properties(scene())
        data = [name for name in self.settings.MAPS if self.settings.map_kind(name) == "data"]
        self.assertEqual(self.menu("bit_depth_per_map"), data)
        for map_name in ("Metallic", "Roughness"):
            self.add("bit_depth_per_map", map_name)
        others = [name for name in data if name not in ("Metallic", "Roughness")]
        self.assertEqual(self.menu("bit_depth_per_map"), others)
        self.assertEqual(self.offered(group.bit_depth_per_map[0], "map"), ["Metallic", *others])
        group.color_file_format = "JPEG"
        rows = [[("map", name, True, True), ("bit_depth", "16", True, True)] for name in ("Metallic", "Roughness")]
        self.assertEqual(self.table_rows("bit_depth_per_map"), rows)

    def offered(self, data: "MapRow", name: str) -> list[str]:
        """The maps that a dropdown of maps offers, by the names it shows: those Blender names for the dropdown's
        data."""
        shown = [UILayout.enum_item_name(data, name, map_name) for map_name in self.settings.MAPS]
        return [text for text in shown if text]

    def add_menu(self, table: "TableName") -> list[Row]:
        """The buttons of the menu that the Add of a table opens: one for each map or mesh it offers."""
        add = next(row for _, row in self.drawn() if row.kind == "menu" and row.name == ADD_MENU + table)
        menu: type[Menu] = getattr(bpy.types, add.name)
        return draw(menu)

    def menu(self, table: "TableName") -> list[str]:
        """The maps or meshes that the menu of a table's Add offers."""
        return [row.text for row in self.add_menu(table)]

    def add(self, table: "TableName", name: str) -> None:
        """Picks a map or a mesh in the menu of a table's Add."""
        pressed(next(row for row in self.add_menu(table) if row.text == name))

    def test_add_opens_a_menu_of_the_maps_a_table_lacks_and_adds_the_one_picked(self) -> None:
        maps, group = self.settings.MAPS, self.settings.properties(scene())
        # Texture Names lacks every map at first. A new row ends with its map's name without spaces
        add = next(row for _, row in self.drawn() if row.name == ADD_MENU + "texture_names")
        self.assertEqual((add.kind, add.text, add.icon, add.translate), ("menu", "Add", "ADD", True))
        for table in ("texture_names", "bit_depth_per_map"):  # a letter typed searches the maps
            menu: type[Menu] = getattr(bpy.types, ADD_MENU + table)
            self.assertEqual(menu.bl_options, {"SEARCH_ON_KEY_PRESS"}, table)
        self.assertEqual(self.menu("texture_names"), maps)
        self.add("texture_names", "Coat Weight")
        self.assertEqual(self.rows("texture_names"), [("Coat Weight", "CoatWeight")])
        self.assertNotIn("Coat Weight", self.menu("texture_names"))
        # a new row of Bit Depth per Map takes the bit depth that Data Maps doesn't use, so that it changes its map
        self.add("bit_depth_per_map", "Roughness")
        group.data_bit_depth = "16"
        self.add("bit_depth_per_map", "Metallic")
        self.assertEqual(self.rows("bit_depth_per_map"), [("Roughness", "16"), ("Metallic", "8")])

    def test_a_rows_map_is_a_dropdown_of_the_maps_no_other_row_has(self) -> None:
        maps, group = self.settings.MAPS, self.settings.properties(scene())
        data = [name for name in maps if self.settings.map_kind(name) == "data"]
        for map_name in ("Metallic", "Roughness"):
            self.add("bit_depth_per_map", map_name)
        first = group.bit_depth_per_map[0]
        # the row shows its map in a dropdown, never a field to type
        self.assertEqual(
            [row[0][:2] for row in self.table_rows("bit_depth_per_map")], [("map", "Metallic"), ("map", "Roughness")]
        )
        self.assertEqual(first.bl_rna.properties["map"].type, "ENUM")
        self.assertEqual(self.offered(first, "map"), [name for name in data if name != "Roughness"])
        first.map = "Coat Weight"  # picked in the dropdown
        self.assertEqual(self.rows("bit_depth_per_map"), [("Coat Weight", "16"), ("Roughness", "16")])
        # in Texture Names, a row that ends with its map's name without spaces takes the new map's. A typed ending stays
        for map_name in ("Base Color", "Specular IOR Level", "Metallic"):
            self.add("texture_names", map_name)
        names = group.texture_names
        names[1].ending = "Specular"  # typed
        names[2].map = "Sheen Tint"
        names[1].map = "IOR"
        rows = [("Base Color", "BaseColor"), ("IOR", "Specular"), ("Sheen Tint", "SheenTint")]
        self.assertEqual(self.rows("texture_names"), rows)
        self.assertEqual(self.offered(names[0], "map"), [name for name in maps if name not in ("IOR", "Sheen Tint")])

    def test_resetting_a_rows_map_to_its_default_leaves_the_row_as_it_was(self) -> None:
        # Blender's Reset to Default Value, from the right-click menu or Backspace over a dropdown, gives the dropdown's
        # setter its default, 0, Base Color, unchecked (read in Blender 5.3.1's source). Neither table offers Base Color
        # here: Texture Names has a row of it, and Bit Depth per Map takes data maps only
        group = self.settings.properties(scene())
        self.add("texture_names", "Base Color")
        self.add("texture_names", "Roughness")
        group.texture_names[-1].ending = "Rough"
        self.add("bit_depth_per_map", "Roughness")
        for row in (group.texture_names[-1], group.bit_depth_per_map[0]):
            self.settings.set_row_map(row, self.settings.MAPS.index("Base Color"))
        self.assertEqual(self.rows("texture_names")[-1], ("Roughness", "Rough"))
        self.assertEqual(self.rows("bit_depth_per_map"), [("Roughness", "16")])

    def test_add_is_disabled_once_its_table_has_every_map_it_takes(self) -> None:
        # as an option that doesn't apply shows: its menu would be empty
        def enabled() -> dict[str, bool]:
            menus = [row for _, row in self.drawn() if row.kind == "menu" and row.name.startswith(ADD_MENU)]
            return {row.name.removeprefix(ADD_MENU): row.enabled for row in menus}

        # Detail Boost's is disabled from the start, as the collection has no mesh
        self.assertEqual(enabled(), {"texture_names": True, "bit_depth_per_map": True, "detail_boost": False})
        tables: list[MapTable] = ["texture_names", "bit_depth_per_map"]
        for table in tables:
            for map_name in self.menu(table):
                self.add(table, map_name)
            self.assertEqual(self.menu(table), [], table)
        self.assertEqual(enabled(), {"texture_names": False, "bit_depth_per_map": False, "detail_boost": False})

    def test_a_detail_boost_row_picks_its_mesh_from_those_the_bake_takes(self) -> None:
        # the meshes of the collection the Bake button names, as the bake takes them: through its child collections
        # ticked in the Outliner and not hidden, none hidden, and none outside it, not even the mesh a collection
        # instance copies from elsewhere
        group = self.settings.properties(scene())
        for name, x in (("Head", 0), ("Body", 2)):
            self.add_mesh("cube", name, x)
        self.add_mesh("cube", "Sandal", 4, collection=self.add_collection("Feet", self.hero))
        self.add_mesh("cube", "Ghost", 6, collection=self.add_collection("Unticked", self.hero))
        self.layer("Hero").children["Unticked"].exclude = True
        self.add_mesh("cube", "Shoe", 7, collection=self.add_collection("Closet", self.hero))
        bpy.data.collections["Closet"].hide_viewport = True
        self.add_mesh("cube", "Secret", 8).hide_set(True)
        self.add_empty("Marker")
        self.hero.objects.link(bpy.data.objects.new("Rope", bpy.data.curves.new("Rope", "CURVE")))
        rocks = self.add_collection("Rocks")
        self.add_mesh("cube", "Rock", 10, collection=rocks)
        instance = self.add_empty("Rocks here")
        instance.instance_type, instance.instance_collection = "COLLECTION", rocks
        self.assertEqual(self.menu("detail_boost"), ["Body", "Head", "Sandal"])
        # Add's menu, and each row's field, leave out the meshes of the other rows. A row holds its mesh in a field of
        # objects
        self.add("detail_boost", "Head")
        self.add("detail_boost", "Sandal")
        self.assertEqual(
            [row[0][:2] for row in self.table_rows("detail_boost")], [("mesh", "Head"), ("mesh", "Sandal")]
        )
        head = group.detail_boost[0]
        field = cast(PointerProperty, head.bl_rna.properties["mesh"])
        self.assertEqual((field.type, must(field.fixed_type).identifier), ("POINTER", "Object"))
        self.assertEqual(self.menu("detail_boost"), ["Body"])
        self.assertEqual(self.listed(head), ["Body", "Head"])
        bpy.data.objects["Secret"].hide_set(False)  # each time the field lists the meshes, it finds them again
        self.assertEqual(self.listed(head), ["Body", "Head", "Secret"])
        # a letter typed searches the meshes, as the maps' menus do
        menu: type[Menu] = getattr(bpy.types, ADD_MENU + "detail_boost")
        self.assertEqual(menu.bl_options, {"SEARCH_ON_KEY_PRESS"})
        # with no collection to bake, they offer nothing, and Add is disabled
        view_layer().active_layer_collection = view_layer().layer_collection
        self.assertEqual(self.listed(head), [])
        self.assertEqual(self.menu("detail_boost"), [])
        add = next(row for _, row in self.drawn() if row.name == ADD_MENU + "detail_boost")
        self.assertFalse(add.enabled)

    def test_a_detail_boost_row_whose_mesh_the_bake_does_not_take_shows_red(self) -> None:
        # each field of the row shows red, as the bake stops on it: a mesh deleted in the 3D viewport, which stays in the
        # file in no collection as the row holds it, moved out of the collection, in a child collection unticked in the
        # Outliner, hidden, or in a hidden child collection. A row without a mesh doesn't show red, though the bake stops
        # on it too
        group = self.settings.properties(scene())
        names = ("Head", "Body", "Arm", "Gone", "Ghost", "Secret")
        for x, name in enumerate(names):
            self.add_mesh("cube", name, 2 * x)
        self.add_mesh("cube", "Sandal", 12, collection=self.add_collection("Feet", self.hero))
        for name in (*names, "Sandal"):
            self.add("detail_boost", name)
        group.detail_boost.add()
        self.assertEqual(self.red("detail_boost"), [(False, False)] * 8)
        arm, ghost = bpy.data.objects["Arm"], bpy.data.objects["Ghost"]
        self.add_collection("Elsewhere").objects.link(arm)
        self.hero.objects.unlink(arm)
        delete(bpy.data.objects["Gone"])
        self.add_collection("Unticked", self.hero).objects.link(ghost)
        self.hero.objects.unlink(ghost)
        self.layer("Hero").children["Unticked"].exclude = True
        bpy.data.objects["Secret"].hide_set(True)
        self.assertEqual(self.red("detail_boost"), [(False, False)] * 2 + [(True, True)] * 4 + [(False, False)] * 2)
        bpy.data.collections["Feet"].hide_render = True
        self.assertEqual(self.red("detail_boost"), [(False, False)] * 2 + [(True, True)] * 5 + [(False, False)])
        # with no collection to bake, no row shows red: the Bake button is disabled, and says why
        view_layer().active_layer_collection = view_layer().layer_collection
        self.assertEqual(self.red("detail_boost"), [(False, False)] * 8)

    def test_a_detail_boost_row_takes_a_mesh_picked_with_the_eyedropper_as_its_list_would(self) -> None:
        # Blender's eyedropper, E over the row's field, asks the field's poll about the one object it picks, where the
        # row's list asks about every object from the first, and it empties the row on a refusal (Blender 5.3's
        # eyedropper_datablock.cc). So the poll answers about one object as the list would: before any list, after a
        # change of the scene since the last list, such as a mesh moved, hidden or shown, and for another row than the
        # last list's
        group = self.settings.properties(scene())
        for x, name in enumerate(("Head", "Body", "Arm", "Leg")):
            self.add_mesh("cube", name, 2 * x)
        self.add_mesh("cube", "Sandal", 8, collection=self.add_collection("Feet", self.hero))
        self.add("detail_boost", "Head")
        self.add("detail_boost", "Body")
        head, body = group.detail_boost
        self.assertEqual([self.picked(head, name) for name in ("Leg", "Body", "Head")], [True, False, True])
        self.assertEqual(self.listed(head), ["Arm", "Head", "Leg", "Sandal"])
        # a change of the scene alone, the mesh moved out of the collection: in a window, Blender then updates the
        # scene, which `update` does here
        leg = bpy.data.objects["Leg"]
        self.add_collection("Elsewhere").objects.link(leg)
        self.hero.objects.unlink(leg)
        view_layer().update()
        self.assertFalse(self.picked(head, "Leg"))
        # a mesh hidden, then shown again, by its eye, monitor or camera, or by its collection's. Neither is the file's
        # first object, Arm, whose ask finds the meshes again whatever changed
        own, feet = bpy.data.objects["Head"], self.layer("Hero").children["Feet"]
        hides: dict[str, tuple[str, Callable[[bool], None]]] = {
            "the mesh's eye": ("Head", own.hide_set),
            "the mesh's monitor": ("Head", lambda hidden: setattr(own, "hide_viewport", hidden)),
            "the mesh's camera": ("Head", lambda hidden: setattr(own, "hide_render", hidden)),
            "the collection's eye": ("Sandal", lambda hidden: setattr(feet, "hide_viewport", hidden)),
            "the collection's monitor": ("Sandal", lambda hidden: setattr(feet.collection, "hide_viewport", hidden)),
            "the collection's camera": ("Sandal", lambda hidden: setattr(feet.collection, "hide_render", hidden)),
        }
        for how, (name, hide) in hides.items():
            for hidden in (True, False):
                hide(hidden)
                view_layer().update()
                self.assertEqual(self.picked(head, name), not hidden, (how, hidden))
        # another row: Body's list leaves out Head's mesh, and holds Body's own
        self.assertEqual((self.picked(body, "Head"), self.picked(body, "Body")), (False, True))
        self.assertEqual(self.listed(body), ["Arm", "Body", "Sandal"])
        self.add("detail_boost", "Sandal")  # a row that Add adds after the last list
        self.assertFalse(self.picked(body, "Sandal"))
        # a row that Remove removes after the last list: Head's field takes Body's mesh
        self.assertEqual(self.listed(head), ["Arm", "Head"])
        pressed(self.buttons("detail_boost", "REMOVE")[1])
        self.assertEqual([row.mesh for row in group.detail_boost], [own, bpy.data.objects["Sandal"]])
        self.assertTrue(self.picked(head, "Body"))

    def test_a_detail_boost_rows_field_takes_a_mesh_that_another_row_let_go_of(self) -> None:
        # with nothing else changed since the row's last list: another row emptied, as its field's X and Backspace over
        # its field do, or given another mesh, from Python. The poll is asked about one object, as the eyedropper asks
        # it: not the file's first object, Arm, whose ask finds the meshes again
        group = self.settings.properties(scene())
        for x, name in enumerate(("Arm", "Body", "Head", "Leg")):
            self.add_mesh("cube", name, 2 * x)
        self.add("detail_boost", "Head")
        self.add("detail_boost", "Body")
        head, body = group.detail_boost
        self.assertEqual(self.listed(head), ["Arm", "Head", "Leg"])
        body.mesh = None
        self.assertTrue(self.picked(head, "Body"))
        body.mesh = bpy.data.objects["Leg"]
        self.assertEqual((self.picked(head, "Leg"), self.picked(head, "Body")), (False, True))

    def red(self, table: "TableName") -> list[tuple[bool, ...]]:
        """Whether each field of each row of a table shows red."""
        return [tuple(cell.alert for cell in cells) for cells in self.table_cells(table)]

    def listed(self, row: "KVE_PG_mesh_boost") -> list[str]:
        """The meshes that the field of a row of Detail Boost lists, as Blender asks the field's poll
        (`poll_row_mesh`)."""
        return [ob.name for ob in bpy.data.objects if self.settings.poll_row_mesh(row, ob)]

    def picked(self, row: "KVE_PG_mesh_boost", name: str) -> bool:
        """Whether the field of a row of Detail Boost takes an object picked with the eyedropper, which asks the
        field's poll about that object alone."""
        return self.settings.poll_row_mesh(row, bpy.data.objects[name])

    def test_a_detail_boost_row_shows_its_mesh_by_its_name_after_a_rename(self) -> None:
        # the row holds the mesh itself, so a rename in the Outliner changes nothing in it, and its field lists the
        # mesh by its new name
        group = self.settings.properties(scene())
        for name, x in (("Head", 0), ("Body", 2)):
            self.add_mesh("cube", name, x)
        self.add("detail_boost", "Head")
        bpy.data.objects["Head"].name = "Face"
        self.assertEqual([row[0][:2] for row in self.table_rows("detail_boost")], [("mesh", "Face")])
        self.assertEqual(self.listed(group.detail_boost[0]), ["Body", "Face"])

    def test_detail_boost_offers_the_meshes_of_the_original_while_its_result_is_picked(self) -> None:
        # as the Bake button bakes the original of a result picked: not the result's one mesh. With the original
        # gone, it offers none
        self.add_mesh("cube", "A", 0, self.add_material("A"))
        self.add_mesh("cube", "B", 3, self.add_material("B"))
        self.bake()
        self.select_collection("Hero_baked")
        row = self.settings.properties(scene()).detail_boost.add()
        self.assertEqual((self.menu("detail_boost"), self.listed(row)), (["A", "B"], ["A", "B"]))
        self.hero.name = "Knight"
        self.assertEqual((self.menu("detail_boost"), self.listed(row)), ([], []))

    def list_sections(self) -> list[Row]:
        """The section of each list to tick, Always Bake's and Never Bake's."""
        return [row for _, row in self.drawn() if row.kind == "panel" and row.name.endswith(self.settings.TICK_LISTS)]

    def lists(self) -> list[tuple[str, bool]]:
        """The title of each list to tick, and whether it starts closed."""
        return [(must(row.header).rows[0].text, row.closed) for row in self.list_sections()]

    def test_always_bake_and_never_bake_are_lists_to_tick_from_the_inputs(self) -> None:
        self.assertEqual(self.lists(), [("Always Bake: Base Color", True), ("Never Bake: none", True)])
        self.assertEqual(self.ticked("always_bake"), {name: name == "Base Color" for name in self.settings.MAPS})
        self.assertEqual(self.ticked("never_bake"), dict.fromkeys(self.settings.MAPS, False))
        for name in ("Metallic", "Base Color"):
            self.tick("always_bake", name)
        self.assertEqual([name for name, ticked in self.ticked("always_bake").items() if ticked], ["Metallic"])
        self.tick("never_bake", "IOR")
        self.assertEqual(self.lists(), [("Always Bake: Metallic", True), ("Never Bake: IOR", True)])
        self.settings.load(self.settings.properties(scene()))
        self.assertEqual(
            (self.settings.settings.always_bake, self.settings.settings.never_bake), (["Metallic"], ["IOR"])
        )

    def test_only_a_button_of_always_bake_writes_its_default_row(self) -> None:
        self.add_mesh("cube", "A")
        self.tick("never_bake", "IOR")
        tables: list[tuple[TableName, str]] = [
            ("texture_names", "Roughness"),
            ("bit_depth_per_map", "Roughness"),
            ("detail_boost", "A"),
        ]
        for table, name in tables:
            self.add(table, name)
        self.assertFalse(self.settings.properties(scene()).is_property_set("always_bake"))

    def test_the_buttons_of_a_list_or_a_table_explain_its_setting(self) -> None:
        name = "KVE_OT_collection_bake_table"
        operator: Described = getattr(bpy.types, name)
        properties = self.settings.properties(scene()).bl_rna.properties
        buttons: list[tuple[Rows, Action]] = [
            ("always_bake", "TICK"),
            ("never_bake", "TICK"),
            ("texture_names", "ADD"),
            ("texture_names", "REMOVE"),
            ("bit_depth_per_map", "ADD"),
            ("bit_depth_per_map", "REMOVE"),
            ("detail_boost", "ADD"),
            ("detail_boost", "REMOVE"),
        ]
        for table, action in buttons:
            tooltip = operator.description(bpy.context, SimpleNamespace(table=table, action=action))
            self.assertIn(properties[table].description, tooltip, (table, action))
        # a table's Add is the button of a menu, whose tooltip is the menu's description
        menus = [row.name for _, row in self.drawn() if row.kind == "menu" and row.name.startswith(ADD_MENU)]
        self.assertEqual(len(menus), 3)
        for idname in menus:
            menu: type[Menu] = getattr(bpy.types, idname)
            setting = properties[idname.removeprefix(ADD_MENU)]
            self.assertIn("%s: %s" % (setting.name, setting.description), menu.bl_description)

    def test_the_names_of_maps_and_meshes_show_untranslated(self) -> None:
        # Blender's translation would show a map's name in the interface's language, which the bake doesn't write: in
        # French, Roughness as Rugosité (BAK-25)
        self.add_mesh("cube", "A", 0, self.add_material("A"))
        data = [
            row
            for _, row in self.drawn()
            if row.name == ".".join(BAKE) or (row.name == TABLE and row.given("action") == "TICK")
        ]
        titles = [must(row.header).rows[0] for row in self.list_sections()]  # they name the maps ticked
        tables: list[TableName] = ["texture_names", "bit_depth_per_map", "detail_boost"]
        menus = [row for table in tables for row in self.add_menu(table)]  # the maps and meshes that Add offers
        self.assertTrue(data and titles and menus)
        self.assertEqual([row.text for row in [*data, *titles, *menus] if row.translate], [])
        # and so do the maps of a table's dropdowns: in French, Blender shows Roughness as Rugosité elsewhere
        view = must(bpy.context.preferences).view
        self.addCleanup(setattr, view, "language", view.language)
        self.addCleanup(setattr, view, "use_translate_interface", view.use_translate_interface)
        view.language, view.use_translate_interface = "fr_FR", True
        self.assertEqual(bpy.app.translations.pgettext_iface("Roughness"), "Rugosité")
        group = self.settings.properties(scene())
        self.add("texture_names", "Roughness")
        self.add("bit_depth_per_map", "Roughness")
        for row in (group.texture_names[-1], group.bit_depth_per_map[-1]):
            self.assertIn("Roughness", self.offered(row, "map"))

    def test_the_maps_to_tick_are_the_inputs_of_the_principled_bsdf(self) -> None:
        shader = self.shader(bpy.data.materials.new("Inputs"))
        hidden = {"Weight", "Tangent", "Emission Color", "Emission Strength"}  # Emission is their product
        self.assertEqual(self.settings.MAPS, [s.name for s in shader.inputs if s.name not in hidden] + ["Emission"])
        # each map's kind, which decides its format: a colour input or Emission, a normal, or data, every other input
        colors = [s.name for s in shader.inputs if s.type == "RGBA" and s.name not in hidden] + ["Emission"]
        normals = [s.name for s in shader.inputs if s.type == "VECTOR" and "Normal" in s.name]
        self.assertEqual(
            {name: self.settings.map_kind(name) for name in self.settings.MAPS},
            {
                name: "color" if name in colors else "normal" if name in normals else "data"
                for name in self.settings.MAPS
            },
        )
        self.assertEqual((len(colors), len(normals)), (5, 2))

    def test_a_table_starts_empty_and_changes_by_its_buttons(self) -> None:
        # each table shows only its Add at first: Texture Names' offers every map. Add adds a row, which shows as
        # fields, and the row's X removes it
        self.add_mesh("cube", "A")
        self.add_mesh("cube", "B", 3)
        tables: list[TableName] = ["texture_names", "bit_depth_per_map", "detail_boost"]
        self.assertEqual([(self.rows(table), self.table_rows(table)) for table in tables], [([], [])] * 3)
        self.assertEqual(self.menu("texture_names"), self.settings.MAPS)
        added: list[tuple[TableName, list[tuple[str, str | float]]]] = [
            ("texture_names", [("Base Color", "BaseColor"), ("Specular IOR Level", "SpecularIORLevel")]),
            ("bit_depth_per_map", [("Metallic", "16"), ("Roughness", "16")]),
            ("detail_boost", [("A", 1.0), ("B", 1.0)]),
        ]
        for table, rows in added:
            for count in range(1, len(rows) + 1):
                self.add(table, rows[count - 1][0])
                self.assertEqual(self.rows(table), rows[:count])
            first = "mesh" if table == "detail_boost" else "map"
            fields = [[(first, name), (self.settings.COLUMNS[table], value)] for name, value in rows]
            self.assertEqual([[cell[:2] for cell in row] for row in self.table_rows(table)], fields)
            for _ in rows:
                pressed(self.buttons(table, "REMOVE")[0])
            self.assertEqual(self.rows(table), [])

    def names(self) -> list[str]:
        """The names of the job's settings, in the order of their properties: Texture Size before UV Padding, and
        Colour Maps before its options."""
        properties = self.settings.properties(scene()).bl_rna.properties
        return [prop.identifier for prop in properties if prop.identifier not in ("rna_type", "name")]

    def default(self, name: str) -> bool | int | float | str:
        """The default of a setting that holds one value: a checkbox's, a number's, a text's, or a dropdown's
        identifier."""
        prop = self.settings.properties(scene()).bl_rna.properties[name]
        return cast(BoolProperty | IntProperty | FloatProperty | StringProperty | EnumProperty, prop).default

    def change(self, name: str) -> bool:
        """Changes a setting from its default, as the panel does: Metallic ticked in a list, a row added to a table, or
        another value, a dropdown's first. Returns False for a dropdown with a single value, which can't change. A table
        of meshes takes the mesh A, which the test adds to the collection."""
        group = self.settings.properties(scene())
        if name in self.settings.TICK_LISTS:
            self.tick(name, "Metallic")
        elif name in self.settings.COLUMNS:
            self.add(name, "A" if name == "detail_boost" else "Roughness")
        else:
            default = self.default(name)
            prop = group.bl_rna.properties[name]
            if prop.type == "ENUM":
                others = [item.identifier for item in cast(EnumProperty, prop).enum_items if item.identifier != default]
                if not others:
                    return False
                setattr(group, name, others[0])
            elif isinstance(default, bool):
                setattr(group, name, not default)
            elif isinstance(default, str):
                setattr(group, name, default + "x")
            else:  # a number, which no setting has at 0
                setattr(group, name, default + 1 if isinstance(default, int) else default / 2)
        return True

    def change_back(self, name: str) -> None:
        """Sets a setting that `change` changed back to its default by hand: Metallic unticked, the row removed, or the
        default typed or picked."""
        if name in self.settings.TICK_LISTS:
            self.tick(name, "Metallic")
        elif name in self.settings.COLUMNS:
            pressed(self.buttons(name, "REMOVE")[0])
        else:
            setattr(self.settings.properties(scene()), name, self.default(name))

    def ends(self) -> dict[str, Row]:
        """What ends the row of each setting, after its fields: its reset dot, or an empty place. A list to tick's row
        is its section's title, a table's row is its title's, and a folder's row is its label's. The fields of a
        setting's row, and a table's or a folder's label, touch its end, as a field touches Blender's own column of
        keyframe dots: their row is aligned."""
        group = self.settings.properties(scene())
        titles = {self.settings.label(name): name for name in [*self.settings.COLUMNS, "output_folder"]}
        found: dict[str, Row] = {}
        for _, row in self.drawn():
            name = row.name.removeprefix("kve_collection_bake_")
            if row.kind == "panel" and name in self.settings.TICK_LISTS:
                found[name] = must(row.header).rows[-1]
            cells = must(row.body).rows if row.kind == "layout" else []
            for cell in must(cells[0].body).rows if cells and cells[0].body else []:
                if cell.kind == "prop" and cell.data == group:
                    setting = cell.name
                elif cell.kind == "label" and cell.text in titles:
                    setting = titles[cell.text]
                else:
                    continue
                found[setting] = cells[-1]
                self.assertEqual((row.column, row.align), (False, True), setting)
        return {name: self.inside(end) for name, end in found.items()}

    def inside(self, end: Row) -> Row:
        """The reset dot or the empty place that ends a row, in a column of its own: 0.8 of the interface's unit, 16 px of
        20."""
        self.assertEqual((end.kind, must(end.body).ui_units_x), ("layout", 0.8))
        return must(end.body).rows[0]

    def resets(self) -> set[str]:
        """The settings whose row ends with their reset dot, a flat button: its icon alone. The row of every other
        setting ends with an empty place as wide, so that nothing moves as a dot comes or goes."""
        found = self.ends()
        ends = {
            name: (end.kind, end.name, end.icon, end.given("setting") if end.kind == "operator" else end.text)
            for name, end in found.items()
        }
        self.assertEqual(sorted(ends), sorted(self.names()), "a setting whose row has no end")
        icons = {name for name, end in ends.items() if end != EMPTY_END}
        self.assertEqual(
            {name: ends[name] for name in icons}, {name: ("operator", RESET, "DECORATE", name) for name in icons}
        )
        self.assertEqual({found[name].emboss for name in icons}, {False} if icons else set())
        self.assertEqual({str(found[name].given("settings")) for name in icons}, {PROPERTIES} if icons else set())
        return icons

    def click_reset(self, name: str) -> None:
        """Clicks the reset dot of a setting."""
        icon = self.ends()[name]
        self.assertEqual((icon.name, icon.given("setting")), (RESET, name))
        self.assertEqual(pressed(icon), {"FINISHED"}, name)

    def test_a_setting_that_differs_from_its_default_ends_its_row_with_a_reset_dot(self) -> None:
        # as Unreal's editor shows. At the default, the dot's place stays empty, so that nothing moves. A setting set
        # back to its default by hand shows no dot, though Blender then holds it as set (`is_property_set`). A change of
        # Texture Size sets UV Padding to the one it suggests, which UV Padding's default follows
        self.add_mesh("cube", "A")
        self.assertEqual(self.resets(), set())
        changed: list[str] = []
        for name in self.names():
            if not self.change(name):
                continue
            changed.append(name)
            self.assertEqual(self.resets(), {name}, name)
            self.change_back(name)
            self.assertEqual(self.resets(), set(), name)
        # all but the formats of data and normal maps, always PNG
        self.assertEqual(set(self.names()) - set(changed), {"data_file_format", "normal_file_format"})

    def test_uv_padding_differs_from_and_resets_to_the_padding_that_the_texture_size_suggests(self) -> None:
        # picking a size sets UV Padding to the size's suggestion, which shows no reset dot. A padding of the user's own
        # does, and its dot and Reset All Settings give back the suggestion of the size picked
        group = self.settings.properties(scene())
        group.texture_size = "4096"
        self.assertEqual(self.resets(), {"texture_size"})
        group.uv_padding = 0.05
        self.assertEqual(self.resets(), {"texture_size", "uv_padding"})
        self.click_reset("uv_padding")
        self.assertEqual((group.texture_size, round(group.uv_padding, 5)), ("4096", 0.006))
        self.assertEqual(self.resets(), {"texture_size"})
        group.uv_padding = 0.05
        self.assertEqual(pressed(self.reset_all()), {"FINISHED"})
        self.assertEqual(self.resets(), set())
        assert_todays(self)

    def test_a_click_on_a_reset_dot_sets_the_default_back(self) -> None:
        # as Blender's Reset to Default Value does, and as a pick in the panel would: UV Padding follows Texture Size,
        # and Colour Maps' options follow its format. A list to tick or a table gets its default rows back
        group = self.settings.properties(scene())
        reset: Described = getattr(bpy.types, RESET_TYPE)
        for name in self.names():  # the dot's tooltip says what a click does
            tooltip = reset.description(bpy.context, SimpleNamespace(settings=PROPERTIES, setting=name))
            self.assertEqual(tooltip, "Set %s back to its default" % self.settings.label(name))
        self.add_mesh("cube", "A")
        changed = {name for name in self.names() if self.change(name)}
        self.assertEqual(self.resets(), changed)
        self.assertEqual((group.texture_size, group.color_file_format, group.color_bit_depth), ("512", "JPEG", "16"))
        self.click_reset("texture_size")
        self.assertEqual((group.texture_size, round(group.uv_padding, 5)), ("2048", 0.008))
        self.click_reset("color_file_format")
        self.assertEqual((group.color_file_format, group.color_bit_depth, group.color_quality), ("PNG", "8", 90))
        followed = {"texture_size", "uv_padding", "color_file_format", "color_bit_depth", "color_quality"}
        self.assertEqual(self.resets(), changed - followed)
        for name in sorted(self.resets()):
            self.click_reset(name)
        self.assertEqual(self.resets(), set())
        assert_todays(self)

    def reset_all(self) -> Row:
        """The button Reset All Settings, under the last section (`test_the_report_shows_under_the_bake_button...`)."""
        return next(row for _, row in self.drawn() if row.name == RESET_ALL)

    def test_reset_all_settings_sets_every_setting_back_after_asking(self) -> None:
        # under the last section, greyed out while every setting is at its default. A click asks first, as it undoes
        # many choices at once, and Edit > Undo takes it back
        self.add_mesh("cube", "A")
        button = self.reset_all()
        self.assertEqual((button.kind, button.name, button.given("settings")), ("operator", RESET_ALL, PROPERTIES))
        self.assertFalse(button.enabled)
        changed = {name for name in self.names() if self.change(name)}
        self.assertTrue(self.reset_all().enabled)
        texts = confirmation(self.reset_all())
        self.assertEqual(self.resets(), changed, "the click asks before it changes anything")
        self.assertEqual(
            texts,
            {
                "title": "Reset All Settings?",
                "message": "Every setting of Collection Bake goes back to its default, the lists and tables too. "
                "Edit > Undo takes it back.",
                "confirm_text": "Reset All",
            },
        )
        self.assertEqual(pressed(self.reset_all()), {"FINISHED"})  # as the confirmation's button does
        self.assertEqual(self.resets(), set())
        assert_todays(self)
        self.assertFalse(self.reset_all().enabled)

    def bake_row(self) -> Row:
        """The Bake button."""
        return next(row for _, row in self.drawn() if row.name == ".".join(BAKE))

    def bake_text(self) -> tuple[str, list[str]]:
        """The text of the Bake button, and the labels of the column under it: why it is disabled."""
        drawn = draw(self.added(Panel)[0])[1:]
        button = next(row for _, row in walk(drawn) if row.name == ".".join(BAKE))
        # the labels of the columns under the dropdown: the report's are a column deeper
        columns = [must(row.body).rows for row in drawn if row.kind == "layout"]
        return button.text, [row.text for rows in columns for row in rows if row.kind == "label"]

    def test_a_click_on_bake_shows_busy_and_disabled_until_the_bake_ends(self) -> None:
        # in a window, as every job's run button does (the plugin's tests of the run button): the bake starts at the
        # event of the click's timer
        self.add_mesh("cube", "A", 0, self.add_material("A"))
        self.set_settings()
        during: list[tuple[str, bool]] = []

        def bake(_operator: SimpleNamespace) -> "set[OperatorReturnItems]":
            button = self.bake_row()
            during.append((button.text, button.enabled))
            return {"FINISHED"} if self.press_bake() else {"CANCELLED"}

        click = Click(self.bake_row(), bake)
        self.assertEqual((self.bake_text(), during), (("Busy…", []), []))
        self.assertFalse(self.bake_row().enabled)
        self.assertEqual(click.send("TIMER"), {"RUNNING_MODAL"})
        self.assertEqual(during, [("Busy…", False)])
        self.assertEqual(self.bake_text(), ("Busy…", []))
        self.assertEqual(click.send("TIMER"), {"FINISHED"})  # at Blender's next turn
        self.assertEqual(self.bake_text(), ('Bake "Hero"', []))
        self.assertTrue(self.bake_row().enabled)
        self.assertTrue(must(view_layer().objects.active).get(RESULT), "no result")

    def test_the_bake_button_names_the_collection_it_bakes_or_says_why_it_is_disabled(self) -> None:
        self.add_mesh("cube", "A", 0, self.add_material("A"))
        self.assertEqual(self.bake_text(), ('Bake "Hero"', []))
        self.bake()
        self.select_collection("Hero_baked")  # a result bakes its original again
        self.assertEqual(self.bake_text(), ('Bake "Hero"', []))
        must(scene().collection).children.unlink(self.hero)  # the result's original is outside the scene
        # a long reason takes as many lines as it needs, so that none is cut at the sidebar's usual width
        reason = [
            '"Hero" is not in the current scene.',
            'Add "Hero" to this scene, or click',
            "another collection in the Outliner.",
        ]
        self.assertEqual(self.bake_text(), ("Bake", reason))
        self.hero.name = "Knight"  # the result's original is renamed, though the result is still picked
        reason = [
            '"Hero_baked" is already a baked',
            "result, and its original collection",
            '"Hero" is gone or renamed. Click',
            "another collection in the Outliner.",
        ]
        self.assertEqual(self.bake_text(), ("Bake", reason))
        self.assertFalse(bake_button().poll())
        view_layer().active_layer_collection = view_layer().layer_collection
        self.assertEqual(
            self.bake_text(),
            (
                "Bake",
                [
                    "Click a collection in the Outliner",
                    "first.",
                    "If that collection is hidden, click",
                    "its eye icon first.",
                ],
            ),
        )


COPY = "kve.copy_report"  # the operator of a report's Copy button
CLEAR = "kve.clear_report"  # the operator of a report's Clear button

# The most characters a label showed whole, in the sidebar at its usual width, 280 px (`LINE_WIDTH` in the plugin's
# `shared/layout.py`)
WHOLE = 41


def letters(texts: Sequence[str]) -> str:
    """The texts without their spaces: what labels show of a text they share, as they split it between words, and a
    word longer than a label, such as a path, inside it."""
    return "".join("".join(texts).split())


class Report(BakeTestCase):
    """The report of the last bake, under the Bake button: the result line, the warnings and the details."""

    def pan(self) -> None:
        """A pan of anisotropic metal: a warning."""
        self.add_mesh("cube", "Pan", 0, self.add_material("Brushed", Metallic=1.0, Anisotropic=0.8))

    def three_warnings(self) -> None:
        """A pan of anisotropic metal and a box whose colour changes with the point of view: a warning each, and one as
        their UVs leave much of the texture unused."""
        self.pan()
        rim = self.add_material("Rim")
        self.link(rim, self.add_node(rim, "LayerWeight").outputs["Facing"], self.shader(rim).inputs["Roughness"])
        self.add_mesh("cube", "Box", 4, rim)

    def shown(self) -> "KVE_PG_report":
        """The report that the panel shows, on the window manager."""
        return self.job_report.report.shown(must(bpy.context.window_manager))

    @staticmethod
    def holds(row: Row, operator: str) -> bool:
        """Whether the row is a row or column that holds a button of the operator, directly or in a row or column
        inside it."""
        return any(inner.name == operator for _, inner in walk(row.body.rows if row.body else []))

    def drawn(self) -> list[Row]:
        """The rows of the report, in the column that holds its Copy button, or none when the panel draws no report."""
        columns = [must(row.body).rows for row in draw(self.added(Panel)[0]) if self.holds(row, COPY)]
        self.assertLessEqual(len(columns), 1, "the panel draws two reports")
        return columns[0] if columns else []

    def buttons(self) -> list[Row]:
        """The buttons of the report's last row, side by side: Copy Report, then Clear Report."""
        row = self.drawn()[-1]
        self.assertEqual(
            (row.kind, row.column), ("layout", False), "the report's buttons are not side by side on a row of their own"
        )
        return must(row.body).rows

    def assertShown(self, column: Row, text: str, icon: "IconItems" = "NONE") -> None:
        """The row is a column of labels that show the text whole, untranslated, the first with the icon."""
        rows = must(column.body).rows
        self.assertEqual({(row.kind, row.translate) for row in rows}, {("label", False)})
        self.assertEqual((letters([row.text for row in rows]), rows[0].icon), (letters([text]), icon))
        self.assertLessEqual(max(len(row.text) for row in rows), WHOLE, "a label is cut short")

    def status(self) -> str:
        """The operator's last report, which a window shows in the status bar. Without a window, Blender prints it."""
        return self.output.getvalue().splitlines()[-1]

    def assertResult(self, line: str, count: int) -> None:
        """The report's first row is the result line, which counts the warnings, and the status bar shows it too."""
        self.assertEqual((self.shown().result, len(self.shown().warnings)), (line, count), self.warnings)
        self.assertShown(self.drawn()[0], line, "CHECKMARK")
        self.assertEqual(self.status(), "Info: " + line)

    def test_the_result_line_counts_the_warnings_and_the_status_bar_shows_it_too(self) -> None:
        self.assertEqual(self.drawn(), [], "a report before the first bake")
        self.three_warnings()
        self.bake(hide_originals=False)
        self.assertResult("Done: Hero_baked, 3 warnings", 3)
        bpy.data.objects.remove(bpy.data.objects["Box"])
        self.bake(hide_originals=False, if_result_exists="REPLACE")
        self.assertResult("Done: Hero_baked, 1 warning", 1)
        set_value(self.shader(bpy.data.materials["Brushed"]).inputs["Anisotropic"], 0.0)
        self.bake(hide_originals=False, if_result_exists="REPLACE")
        self.assertResult("Done: Hero_baked, no warnings", 0)
        self.assertEqual([row.kind for row in self.drawn()], ["layout", "panel", "layout"], "no list, as no warnings")

    def test_the_warnings_show_in_a_list_each_with_an_icon_and_the_selected_ones_whole_text_under_it(self) -> None:
        self.three_warnings()
        self.bake()
        shown, rows = self.shown(), self.drawn()
        self.assertEqual([warning.name for warning in shown.warnings], self.warnings)
        lists = [row for row in rows if row.kind == "list"]
        self.assertEqual(
            [(row.text, row.data, row.given("active")) for row in lists], [("warnings", shown, "active_warning")]
        )
        self.assertEqual(
            [(row.kind, row.text, row.icon, row.translate) for row in list_items(lists[0])],
            [("label", warning, "ERROR", False) for warning in self.warnings],
        )
        self.assertEqual([row.kind for row in rows], ["layout", "list", "layout", "panel", "layout"])
        for index, warning in enumerate(self.warnings):
            shown.active_warning = index
            self.assertShown(self.drawn()[2], warning)

    def test_the_details_start_closed_and_say_what_was_baked_and_how_sharp_each_texture_was(self) -> None:
        mat = self.add_material("Sharp")
        self.add_texture(mat, self.checker(size=1024))
        self.add_mesh("plane", "Small", 0, mat, size=1)
        self.bake()
        details = [row for row in self.drawn() if row.kind == "panel"]
        self.assertEqual([(must(row.header).rows[0].text, row.closed) for row in details], [("Details", True)])
        self.assertTrue(any(line.startswith("BAKED at 512 px") for line in self.lines), self.lines)
        self.assertTrue(any(line.startswith("  Sharp: its texture had") for line in self.lines), self.lines)
        columns = must(details[0].body).rows  # a column of labels for each line
        self.assertEqual(len(columns), len(self.lines))
        for column, line in zip(columns, self.lines, strict=True):
            self.assertShown(column, line)
            # the next labels of an indented line, such as a map's, start as far in
            indent = line[: len(line) - len(line.lstrip())]
            texts = [row.text for row in must(column.body).rows]
            self.assertEqual([text for text in texts if not text.startswith(indent)], [], texts)
        indented = [
            column for column in columns if len(must(column.body).rows) > 1 and must(column.body).rows[0].text[0] == " "
        ]
        self.assertTrue(indented, "no indented line takes several labels here")

    def press(self, button: Row) -> str:
        """Clicks a button of the report: what its operator printed, which a window shows in the status bar."""
        printed = io.StringIO()
        with contextlib.redirect_stdout(printed):
            self.assertEqual(pressed(button), {"FINISHED"})
        return printed.getvalue()

    def assertCopies(self, text: str) -> None:
        """The report's last row starts with its Copy button, which puts the text on the clipboard (`copied`), and says
        so."""
        button = self.buttons()[0]
        self.assertEqual((button.kind, button.name, button.text), ("operator", COPY, "Copy Report"))
        self.assertEqual(copied(button), text)
        self.assertEqual(self.press(button), "Info: Copied the report to the clipboard\n")

    def bake_text(self, result: str) -> str:
        """The whole report of the last bake, as Copy puts it on the clipboard: the result line, the bake's details,
        then its warnings."""
        listed = ["WARNINGS", *("  - " + warning for warning in self.warnings)]
        return "\n".join([result, "", *self.lines, "", *listed]) + "\n"

    def test_copy_puts_the_whole_report_on_the_clipboard(self) -> None:
        self.pan()
        self.bake()
        self.assertEqual(len(self.warnings), 1)
        self.assertCopies(self.bake_text("Done: Hero_baked, 1 warning"))

    # Why a bake stops when two maps are given one file name, line by line
    ONE_NAME = (
        "Texture Names gives several maps one file name. Give each map an ending of its own:",
        'Metallic and Roughness end with "X"',
    )

    def stop(self) -> None:
        """Presses Bake with two maps given one file name, so that the bake stops."""
        self.assertStops(
            self.ONE_NAME[1], texture_names={"Metallic": "X", "Roughness": "X"}, if_result_exists="REPLACE"
        )

    def test_a_stop_replaces_the_report_with_why_and_the_status_bar_says_it_too(self) -> None:
        self.pan()
        self.bake(hide_originals=False)
        why, said = self.ONE_NAME
        self.stop()
        self.assertEqual((self.shown().result, self.shown().stopped), ("Stopped: %s\n%s" % (why, said), True))
        rows = self.drawn()
        self.assertEqual([row.kind for row in rows], ["layout", "layout"], "a list or details after a stop")
        self.assertShown(rows[0], "Stopped: %s %s" % (why, said), "CANCEL")
        self.assertCopies("Stopped: %s\n%s\n" % (why, said))
        self.assertEqual(self.status(), "Warning: Stopped: %s %s" % (why, said))

    def test_the_popup_of_a_stop_says_why_untranslated(self) -> None:
        # Without a window, Blender opens no popup. So the test stands in for the window manager that opens it, and
        # draws the popup in the recording layout. Blender would show a line that is a name in its own language
        popups: list[tuple[str, IconItems]] = []
        layout = Layout()

        def popup_menu(draw: Draw, *, title: str, icon: "IconItems") -> None:
            popups.append((title, icon))
            draw(SimpleNamespace(layout=layout), bpy.context)

        window_manager = SimpleNamespace(popup_menu=popup_menu)
        window = SimpleNamespace(
            app=SimpleNamespace(background=False), context=SimpleNamespace(window_manager=window_manager)
        )
        with mock.patch.object(importlib.import_module(MODULE + ".shared.report"), "bpy", window):
            self.stop()
        self.assertEqual(popups, [("Collection Bake stopped", "ERROR")])
        self.assertEqual(
            [(row.kind, row.text, row.translate) for row in layout.rows],
            [("label", line, False) for line in self.ONE_NAME],
        )

    def clear(self) -> None:
        """Clicks Clear Report, which puts no line in the status bar."""
        self.assertEqual(self.press(self.buttons()[1]), "")

    def assertNoReport(self) -> None:
        """The report is empty, its first warning selected, and the panel shows no report, as before the first bake."""
        shown = self.shown()
        self.assertEqual(
            (shown.result, shown.stopped, len(shown.warnings), len(shown.details), shown.active_warning),
            ("", False, 0, 0, 0),
        )
        self.assertEqual(self.drawn(), [])

    def test_clear_report_shows_beside_copy_report_while_there_is_a_report(self) -> None:
        def everywhere() -> list[str]:
            """The name of each row the panel draws: a button's is its operator's."""
            return [row.name for _, row in walk(draw(self.added(Panel)[0]))]

        self.assertNotIn(CLEAR, everywhere(), "a Clear button before the first run")
        self.shown().write("Done: Hero_baked, no warnings")
        idname = self.job_report.report.idname
        self.assertEqual(
            [(row.kind, row.name, row.text, row.icon, row.given("report_idname")) for row in self.buttons()],
            [("operator", COPY, "Copy Report", "COPYDOWN", idname), ("operator", CLEAR, "Clear Report", "X", idname)],
        )
        category, name = CLEAR.split(".")
        # `bpy.ops.kve.clear_report`, which the stubs don't know
        operator: _BPyOpsSubModOp = getattr(getattr(bpy.ops, category), name)
        tooltip = "Clear the report from the panel: the result line, the warnings and the details"
        self.assertEqual(operator.get_rna_type().description, tooltip)
        # No Undo: Edit > Undo keeps the report as it is, so it can't bring a cleared one back
        self.assertEqual(operator.bl_options, {"INTERNAL"})
        self.clear()
        self.assertNotIn(CLEAR, everywhere(), "a Clear button after a clear")

    def test_clear_report_leaves_no_report_after_one_with_warnings_and_details_or_after_a_stop(self) -> None:
        self.pan()  # a mesh to bake, so that the bake stops for the reason the test gives
        self.shown().write("Done: Hero_baked, 3 warnings", ["BAKED at 512 px"], ["One", "Two", "Three"])
        self.shown().active_warning = 2
        self.clear()
        self.assertNoReport()
        self.stop()
        self.clear()
        self.assertNoReport()

    def test_a_bake_after_a_stop_shows_only_its_own_report(self) -> None:
        self.pan()
        self.stop()
        self.bake(hide_originals=False)
        self.assertResult("Done: Hero_baked, 1 warning", 1)
        self.assertFalse(self.shown().stopped)
        self.assertCopies(self.bake_text("Done: Hero_baked, 1 warning"))
        self.assertNotIn(self.ONE_NAME[1], self.shown().text(), "the stop's reason stays")

    def test_the_report_shows_under_the_bake_button_and_above_the_settings(self) -> None:
        self.pan()  # a mesh to bake, so that the Bake button has no reason under it
        self.shown().write("Done: Hero_baked, no warnings")

        def what(row: Row) -> str:
            """The Bake button's column, the report's, a section's title, or the kind of another row."""
            if row.kind == "panel":
                return must(row.header).rows[0].text
            if self.holds(row, ".".join(BAKE)):
                return "bake"
            if self.holds(row, RESET_ALL):
                return "reset all"
            return "report" if self.holds(row, COPY) else row.kind

        # the sections in the order the README gives them, as SECTIONS does, then Reset All Settings
        rows = draw(self.added(Panel)[0])
        self.assertEqual([what(row) for row in rows], ["menu", "bake", "report", *SECTIONS, "reset all"])

    def test_a_new_report_selects_its_first_warning_and_shows_a_row_for_each(self) -> None:
        self.three_warnings()
        self.bake(hide_originals=False)
        self.assertEqual(self.drawn()[1].given("rows"), 3)
        self.shown().active_warning = 2
        bpy.data.objects.remove(bpy.data.objects["Box"])
        self.bake(hide_originals=False, if_result_exists="REPLACE")
        self.assertEqual(len(self.warnings), 1)
        rows = self.drawn()
        self.assertEqual((rows[1].kind, rows[1].given("rows")), ("list", 1))
        self.assertShown(rows[2], self.warnings[0])

    def test_the_list_shows_five_rows_at_most_and_no_text_for_a_selection_past_its_end(self) -> None:
        texts = ["Warning %d" % index for index in range(7)]
        self.shown().write("Done: Hero_baked, 7 warnings", (), texts)
        rows = self.drawn()
        self.assertEqual(rows[1].given("rows"), 5)
        self.assertShown(rows[2], "Warning 0")
        self.shown().active_warning = 7  # only code can select past the last warning
        self.assertEqual([row.kind for row in self.drawn()], ["layout", "list", "layout"])

    def test_a_bake_that_fails_leaves_no_report_of_the_last_one(self) -> None:
        self.add_mesh("cube", "A", 0, self.add_material("A", RED, Roughness=0.1))
        self.add_mesh("cube", "B", 4, self.add_material("B", BLUE, Roughness=0.9))
        self.bake(hide_originals=False)
        self.set_settings(if_result_exists="REPLACE")
        crash = mock.Mock(side_effect=ValueError("simulated crash"))
        with (
            mock.patch.object(importlib.import_module(JOB + ".bake"), "bake_channel", crash),
            self.assertRaisesRegex(RuntimeError, "ValueError: simulated crash"),
        ):
            self.press_bake()
        self.assertEqual(self.drawn(), [])

    def test_the_text_editor_gets_no_report(self) -> None:
        self.add_mesh("cube", "A", 0, self.add_material("A"))
        self.bake()
        self.assertEqual(list(bpy.data.texts), [])

    def test_opening_a_file_with_load_ui_on_starts_without_a_report(self) -> None:
        self.add_mesh("cube", "A", 0, self.add_material("A"))
        self.bake()
        path = str(self.folder / "scene.blend")
        bpy.ops.wm.save_as_mainfile(filepath=path)
        self.assertNotEqual(self.drawn(), [], "the report went as the file was saved")
        bpy.ops.wm.open_mainfile(filepath=path, load_ui=True)
        self.assertEqual(self.drawn(), [])


del BakeTestCase  # so it is not run as a test itself
