"""Tests for collection_bake.py. Run them with run_tests.py, in the top folder of the repo."""

import ast
import math
import os
from collections.abc import Sequence
from typing import Literal, cast
from unittest import TestCase, mock

import bpy
import numpy as np
from bpy.types import (
    ByteColorAttribute,
    FloatColorAttribute,
    NodeSocketColor,
    Object,
    ShaderNodeTexImage,
)

from bake_test_case import (
    BLUE,
    GREEN,
    RED,
    SCRIPT,
    SETTINGS,
    BakeTestCase,
    Rgb,
    ValueAndRange,
    add_group_socket,
    add_modifier,
    add_shape_keys,
    cycles,
    get_number,
    material_of,
    mesh_of,
    must,
    numbers,
    points,
    scene,
    set_value,
    shape_keys,
    tree_of,
    view_layer,
)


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
        lists = ("objects", "meshes", "materials", "images", "node_groups", "scenes", "collections")
        before = {name: {i.name for i in getattr(bpy.data, name)} for name in lists}
        self.bake()
        new = {name: {i.name for i in getattr(bpy.data, name)} - before[name] for name in lists}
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
        self.bake(HIDE_ORIGINALS=False)
        self.assertFalse(self.layer("Hero").hide_viewport)
        self.assertFalse(self.hero.hide_render)

    def test_running_twice_from_python_starts_a_new_report(self) -> None:
        self.two_parts()
        module = self.load(IF_RESULT_EXISTS="REPLACE")
        self.run_script(module)
        first = len(module.report.lines)
        self.run_script(module)
        self.assertEqual(len(module.report.lines), first)


class Maps(BakeTestCase):
    """Which maps are baked, and what is in them."""

    def test_colour_in_one_material_and_normals_in_the_other_gives_both_maps(self) -> None:
        color, bumpy = self.add_material("Color"), self.add_material("Bumpy")
        self.add_texture(color, self.checker())
        self.add_normal_map(bumpy, self.waves())
        self.add_mesh("cube", "A", 0, color)
        self.add_mesh("cube", "B", 4, bumpy)
        self.assertEqual(set(self.baked_maps(self.bake())), {"BaseColor", "Normal"})

    def test_a_value_shared_by_all_materials_is_typed_in(self) -> None:
        for index, color in enumerate((RED, BLUE)):
            self.add_mesh("cube", f"Box{index}", index * 4, self.add_material(f"M{index}", color, Roughness=0.35))
        result = self.bake()
        self.assertEqual(set(self.baked_maps(result)), {"BaseColor"})
        self.assertAlmostEqual(get_number(self.shader(material_of(result)).inputs["Roughness"]), 0.35)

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
        result = self.bake(NEVER_BAKE=["Roughness"], ALWAYS_BAKE=["Metallic"])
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

    def test_shader_inside_a_node_group(self) -> None:
        group = bpy.data.node_groups.new("Skin", "ShaderNodeTree")
        add_group_socket(group, "Tint", "INPUT", "Color")
        add_group_socket(group, "Shader", "OUTPUT", "Shader")
        start, end = group.nodes.new("NodeGroupInput"), group.nodes.new("NodeGroupOutput")
        inside = group.nodes.new("ShaderNodeBsdfPrincipled")
        group.links.new(start.outputs[0], inside.inputs["Base Color"])
        group.links.new(inside.outputs[0], end.inputs[0])
        mat = self.add_material("Grouped")
        node = self.add_node(mat, "Group", node_tree=group)
        set_value(node.inputs[0], (*GREEN, 1))
        self.link(mat, node.outputs[0], self.material_output(mat).inputs["Surface"])
        self.add_mesh("cube", "Box", 0, mat)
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

    def test_directx_normals_look_right_in_blender(self) -> None:
        mat = self.add_material("Waves", Roughness=0.5)
        self.add_normal_map(mat, self.waves())
        self.add_mesh("uv_sphere", "Ball", 1.5, mat, smooth=True)
        self.assertLooksTheSame(NORMAL_FORMAT="DIRECTX")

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
        self.assertIn("Normal", self.baked_maps(self.assertLooksTheSame(limit=6)))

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
        mesh = mesh_of(self.bake(UV_PADDING=0.03, PACK_SHAPE="CONCAVE"))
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

    def test_detail_boost(self) -> None:
        self.body_and_sandals()
        result = self.bake(DETAIL_BOOST={"Sandal*": 2, "Sandal_R": 0.5})
        body = self.density(result, -3, 3)
        self.assertAlmostEqual(self.density(result, 3, 5) / body, 2, delta=0.04)
        self.assertAlmostEqual(self.density(result, 5, 7) / body, 0.5, delta=0.02)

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
            result = self.bake(BAKE_PADDING_TYPE=kind, SUFFIX=kind, ROTATE_ISLANDS=False)
            mesh = mesh_of(result)
            face = mesh.polygons[int(self.values(mesh.polygons, "center", 3)[:, 0].argmin())]  # the red one
            corners = slice(face.loop_start, face.loop_start + 4)
            x = self.values(mesh.vertices, "co", 3)[self.values(mesh.loops, "vertex_index", dtype=np.int32)[corners], 0]
            island = self.uvs(mesh)[corners] * 256
            seam = island[x > x.mean()].mean(axis=0)
            outwards = (seam - island.mean(axis=0)) / np.linalg.norm(seam - island.mean(axis=0))
            (inside, row), (outside, _) = (seam - 4 * outwards).astype(int), (seam + 2 * outwards).astype(int)
            maps = {name: self.pixels(image)[row, :, :3] for name, image in self.baked_maps(result).items()}
            self.assertEqual(tuple(maps["BaseColor"][outside].round(1).tolist()), color, kind)
            # the normal map gets the island's own with both
            self.assertGreater(maps["Normal"][inside, 0], 0.7)
            np.testing.assert_allclose(maps["Normal"][outside], maps["Normal"][inside], atol=0.02)

    def test_islands_keep_their_angle_when_they_may_not_be_rotated(self) -> None:
        for index, size in enumerate(((1, 0.15), (1, 0.15), (0.15, 1))):
            ob = self.add_mesh("plane", f"Strip{index}", index * 4, self.add_material(f"M{index}"))
            uv = self.uvs(mesh_of(ob)) * np.array(size, dtype=np.float32)
            self.set_uvs(mesh_of(ob), uv)
        for rotate in (False, True):
            uv = self.uvs(mesh_of(self.bake(ROTATE_ISLANDS=rotate, SUFFIX=f"_{rotate}")))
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
        self.assertNoOverlap(mesh_of(self.bake(UV_METHOD="SMART")))

    def test_many_small_islands_get_less_padding_instead_of_vanishing(self) -> None:
        ob = self.add_mesh("grid", "Confetti", 0, self.add_material("Red", RED), x_subdivisions=50, y_subdivisions=50)
        # every face is its own island
        faces = np.repeat(np.arange(len(mesh_of(ob).polygons)), 4)
        corners = np.tile(np.array([(0, 0), (1, 0), (1, 1), (0, 1)]), (len(mesh_of(ob).polygons), 1))
        uv = (corners * 0.8 + np.stack([faces % 50, faces // 50], axis=1)) / 50
        self.set_uvs(mesh_of(ob), uv.astype(np.float32))
        result = self.bake(TEXTURE_SIZE=1024)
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
        self.assertEqual(len(mesh_of(self.bake(APPLY_MODIFIERS=False, SUFFIX="_plain")).polygons), 6)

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
        self.assertEqual(len(mesh_of(self.bake(APPLY_MODIFIERS=False, SUFFIX="_plain")).polygons), 4)

    def test_geometry_nodes_that_only_make_instances(self) -> None:
        ground = self.add_mesh("grid", "Ground", 0, self.add_material("Red", RED), x_subdivisions=2, y_subdivisions=2)
        self.add_geometry_nodes(ground, keep_mesh=False)
        self.assertEqual(len(mesh_of(self.bake()).polygons), 9 * 6)

    def test_instances_are_still_found_when_the_originals_are_hidden(self) -> None:
        asset, copy = bpy.data.collections.new("Asset"), self.add_empty("Copy")
        self.add_mesh("cube", "Inside", 0, self.add_material("Green", GREEN), asset)
        copy.instance_type, copy.instance_collection = "COLLECTION", asset
        self.assertEqual(len(mesh_of(self.bake()).polygons), 6)
        self.assertEqual(len(mesh_of(self.bake(IF_RESULT_EXISTS="REPLACE")).polygons), 6)
        self.assertTrue(self.layer("Hero").hide_viewport)

    def test_unticked_child_collection_is_skipped(self) -> None:
        self.add_mesh("cube", "Box", 0, self.add_material("Red"))
        self.add_mesh("cube", "Kept", 3, self.add_material("Blue"), self.add_collection("Parts", self.hero))
        self.add_mesh("uv_sphere", "Old", 9, self.add_material("Old"), self.add_collection("Old versions", self.hero))
        self.layer("Hero").children["Old versions"].exclude = True
        self.assertEqual(len(mesh_of(self.bake()).polygons), 12)
        self.assertIn("Skipped because unticked in the Outliner: Old versions", self.lines)

    def test_child_collections_can_be_left_out(self) -> None:
        self.add_mesh("cube", "Box", 0, self.add_material("Red"))
        self.add_mesh("cube", "Child", 3, self.add_material("Blue"), self.add_collection("Parts", self.hero))
        self.assertEqual(len(mesh_of(self.bake(INCLUDE_CHILD_COLLECTIONS=False)).polygons), 6)

    def test_hidden_boolean_cutter_is_skipped(self) -> None:
        cutter = self.add_mesh("cube", "A cutter", 0.8, size=1)
        cutter.hide_render, cutter.display_type = True, "BOUNDS"
        wall = self.add_mesh("cube", "Wall", 0, self.add_material("Red"))
        add_modifier(wall, "BOOLEAN", object=cutter)
        result = self.bake()
        self.assertAlmostEqual(self.values(mesh_of(result).vertices, "co", 3)[:, 0].max(), 1, 4)
        self.assertGreater(len(mesh_of(result).polygons), 6)
        self.assertNoWarnings()

    def test_visible_mesh_used_by_a_boolean_stays(self) -> None:
        plug = self.add_mesh("cube", "Plug", 0.8, self.add_material("Blue"), size=1)
        add_modifier(self.add_mesh("cube", "Wall", 0, self.add_material("Red")), "BOOLEAN", object=plug)
        self.assertAlmostEqual(float(self.values(mesh_of(self.bake()).vertices, "co", 3)[:, 0].max()), 1.3, 4)

    def test_result_does_not_inherit_the_way_an_original_is_shown(self) -> None:
        ob = self.add_mesh("cube", "Box", 0, self.add_material("Red"))
        ob.display_type, ob.visible_shadow = "WIRE", False
        result = self.bake()
        self.assertEqual((result.display_type, result.visible_shadow), ("TEXTURED", True))

    def test_hidden_objects(self) -> None:
        self.add_mesh("cube", "Box", 0, self.add_material("Red"))
        self.add_mesh("cube", "Secret", 4, self.add_material("Blue")).hide_render = True
        self.assertEqual(len(mesh_of(self.bake()).polygons), 12)
        self.assertWarned("Hidden", "Secret")
        self.assertEqual(len(mesh_of(self.bake(INCLUDE_HIDDEN=False, SUFFIX="_visible")).polygons), 6)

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


class Files(BakeTestCase):
    """Textures on disk, and results you already have."""

    def setUp(self) -> None:
        super().setUp()
        self.box = self.add_mesh("cube", "Box", 0, self.add_material("Red", RED))
        self.textures = self.folder / "textures"

    def recolor(self, color: Rgb) -> None:
        set_value(self.shader(material_of(self.box)).inputs["Base Color"], (*color, 1))

    def test_formats_and_bit_depth(self) -> None:
        for kind, ending, start in (("PNG", "png", b"\x89PNG"), ("TIFF", "tif", b"II"), ("TARGA", "tga", b"")):
            self.bake(FILE_FORMAT=kind, SUFFIX=f"_{ending}")
            self.assertTrue((self.textures / f"Hero_{ending}_BaseColor.{ending}").read_bytes().startswith(start))
        self.bake(BIT_DEPTH_PER_MAP={"Base Color": 16}, ALWAYS_BAKE=["Base Color", "Roughness"], SUFFIX="_deep")
        depth = [(self.textures / f"Hero_deep_{name}.png").read_bytes()[24] for name in ("BaseColor", "Roughness")]
        self.assertEqual(depth, [16, 8])
        saved = bpy.data.images.load(str(self.textures / "Hero_deep_BaseColor.png"))
        self.assertIn(RED, self.colors_in(saved))

    def test_paths_are_relative_to_a_saved_blend(self) -> None:
        bpy.ops.wm.save_as_mainfile(filepath=str(self.folder / "scene.blend"))
        result = self.bake(OUTPUT_FOLDER="//baked")
        self.assertEqual(self.baked_maps(result)["BaseColor"].filepath, "//baked/Hero_baked_BaseColor.png")
        self.assertTrue((self.folder / "baked" / "Hero_baked_BaseColor.png").exists())

    def test_blend_that_was_never_saved(self) -> None:
        self.assertTrue(self.baked_maps(self.bake(OUTPUT_FOLDER="//baked"))["BaseColor"].packed_file)
        self.assertWarned("never saved")

    def test_stop_does_not_overwrite_files_of_another_blend(self) -> None:
        self.textures.mkdir()
        other = self.textures / "Hero_baked_BaseColor.png"
        other.write_bytes(b"someone else's texture")
        self.assertStops("already exist")
        self.assertEqual(other.read_bytes(), b"someone else's texture")
        self.assertNotIn("Hero_baked", bpy.data.collections)
        self.bake(IF_RESULT_EXISTS="REPLACE")
        self.assertTrue(other.read_bytes().startswith(b"\x89PNG"))

    def test_stop_when_the_result_exists(self) -> None:
        self.bake()
        self.recolor(BLUE)
        self.assertStops("already exists")

    def test_replace(self) -> None:
        self.bake()
        mine = self.add_empty("My own empty", bpy.data.collections["Hero_baked"])
        self.recolor(BLUE)
        result = self.bake(IF_RESULT_EXISTS="REPLACE")
        self.assertIn(BLUE, self.colors_in(self.baked_maps(result)["BaseColor"]))
        self.assertEqual({o.name for o in bpy.data.collections["Hero_baked"].objects}, {"Hero_baked", mine.name})
        self.assertEqual([i.name for i in bpy.data.images], ["Hero_baked_BaseColor"])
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
        result = self.bake(IF_RESULT_EXISTS="REPLACE")
        self.assertEqual({o.name for o in versions.objects}, {"Hero_v1", "Hero_v1_linked"})
        self.assertEqual((result.name, material_of(result).name), ("Hero_baked", "Hero_baked"))
        bpy.ops.wm.save_as_mainfile(filepath=str(self.folder / "scene.blend"))
        bpy.ops.wm.open_mainfile(filepath=str(self.folder / "scene.blend"))
        for name, color in (("Hero_v1", RED), ("Hero_v1_linked", RED), ("Hero_baked", BLUE)):
            nodes = tree_of(material_of(bpy.data.objects[name])).nodes
            image = next(node.image for node in nodes if isinstance(node, ShaderNodeTexImage))
            self.assertIn(color, self.colors_in(must(image)), f"{name} has the wrong texture")

    def test_folder_that_cannot_be_used_stops_before_the_bake(self) -> None:
        self.textures.mkdir()
        self.textures.chmod(0o555)
        self.addCleanup(self.textures.chmod, 0o755)
        self.assertStops("not allowed to save")

    def test_failed_save_keeps_the_old_files_and_the_new_textures(self) -> None:
        self.bake()
        file = self.textures / "Hero_baked_BaseColor.png"
        before = file.read_bytes()
        self.recolor(BLUE)
        with mock.patch.object(os, "replace", side_effect=OSError("disk full")):
            result = self.bake(IF_RESULT_EXISTS="REPLACE")
        self.assertEqual(file.read_bytes(), before)
        self.assertEqual([f.name for f in self.textures.iterdir()], [file.name])
        image = self.baked_maps(result)["BaseColor"]
        self.assertTrue(image.packed_file)
        self.assertIn(BLUE, self.colors_in(image))
        self.assertWarned("could not be saved", "disk full")

    def test_names_in_any_language_get_their_own_files(self) -> None:
        self.hero.name = "Герой"
        self.bake(HIDE_ORIGINALS=False)
        self.hero.name = "Обувь"
        self.select_collection("Обувь")
        self.bake()
        self.assertEqual(len(list(self.textures.iterdir())), 2)


class Stops(BakeTestCase):
    """When it cannot work, it says why and leaves nothing behind."""

    def everything(self) -> dict[str, set[str]]:
        return {
            name: {item.name for item in getattr(bpy.data, name)}
            for name in ("objects", "meshes", "materials", "images", "node_groups", "scenes", "collections")
        }

    def test_crash_in_the_middle_leaves_nothing_behind(self) -> None:
        self.add_mesh("cube", "A", 0, self.add_material("A", RED, Roughness=0.1))
        self.add_mesh("cube", "B", 4, self.add_material("B", BLUE, Roughness=0.9))
        before, module = self.everything(), self.load()
        # the first map is baked, the second one crashes
        crash = mock.Mock(wraps=module.bake_channel, side_effect=[mock.DEFAULT, ValueError("simulated crash")])
        with mock.patch.object(module, "bake_channel", crash), self.assertRaisesRegex(ValueError, "simulated crash"):
            self.run_script(module)
        self.assertEqual(self.everything(), before)
        self.assertEqual((must(bpy.context.window).scene, bpy.context.mode), (scene(), "OBJECT"))

    def test_a_cancelled_bake_is_not_taken_for_a_result(self) -> None:
        self.add_mesh("cube", "A", 0, self.add_material("A"))
        before, module = self.everything(), self.load()
        with mock.patch.object(module, "bpy", wraps=bpy) as fake:
            fake.ops.object.bake = lambda **_: {"CANCELLED"}
            fake.context, fake.data, fake.types, fake.path, fake.app = (
                bpy.context,
                bpy.data,
                bpy.types,
                bpy.path,
                bpy.app,
            )
            self.assertIsNone(self.run_script(module))
        self.assertIn("stopped the bake", self.output.getvalue())
        self.assertEqual(self.everything(), before)

    def test_no_collection_selected(self) -> None:
        view_layer().active_layer_collection = view_layer().layer_collection
        self.assertStops("Click a collection")

    def test_no_meshes(self) -> None:
        self.add_empty("Empty")
        self.assertStops("no meshes")

    def test_unticked_collection(self) -> None:
        self.add_mesh("cube", "A")
        self.layer("Hero").exclude = True
        self.assertStops("unticked", SOURCE_COLLECTION="Hero")

    def test_settings_with_a_typing_mistake(self) -> None:
        self.add_mesh("cube", "Head")
        self.assertStops("Unknown map: Rougness", NEVER_BAKE=["Rougness"])
        self.assertStops("no mesh is called", DETAIL_BOOST={"Haed": 2})
        self.assertStops("must be one of", FILE_FORMAT="JPG")

    def test_running_on_the_result_uses_the_original(self) -> None:
        self.add_mesh("cube", "A", 0, self.add_material("A"))
        self.bake()
        self.select_collection("Hero_baked")
        self.assertEqual(self.bake(IF_RESULT_EXISTS="REPLACE").name, "Hero_baked")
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
        set_value(mapping.inputs["Scale"], (10, 10, 1))
        self.link(mat, self.add_node(mat, "TexCoord").outputs["UV"], mapping.inputs["Vector"])
        self.link(mat, mapping.outputs[0], texture.inputs["Vector"])
        self.add_mesh("plane", "Wall", 0, mat, size=1)
        self.bake()
        self.assertWarned("Bricks (640 to")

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
        self.bake(SUFFIX="_turned")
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


class Settings(TestCase):
    """The tests run with their own settings, not with what is typed at the top of the script."""

    def test_the_tests_set_every_setting_of_the_script(self) -> None:
        above = SCRIPT.read_text(encoding="utf-8").split("Nothing to change below this line")[0]
        tree = ast.parse(above)
        typed = {node.id for node in ast.walk(tree) if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store)}
        # BakeTestCase.load sets OUTPUT_FOLDER to a temporary folder of each test's own
        self.assertEqual(typed, {*SETTINGS, "OUTPUT_FOLDER"})


del BakeTestCase  # so it is not run as a test itself
