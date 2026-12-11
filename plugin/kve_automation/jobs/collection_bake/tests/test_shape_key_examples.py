"""Tests for examples/shape_key_examples.py, which builds the examples of shape keys. Run them with run_tests.py, in
the top folder of the repo."""

import runpy
import unittest
from collections.abc import Iterable
from pathlib import Path

import bpy
from bpy.types import ID, Collection

from bake_test_case import mesh_of, numbers, scene, view_layer
from plugin_test_case import must

BUILDER = Path(__file__).resolve().parents[1] / "examples" / "shape_key_examples.py"

ROOT = "Shape key examples"
LABELS = "Shape key example labels"
EXAMPLES = [
    "1 Decimate tears",
    "2 Mirror merge",
    "3 Mirror + vertex group",
    "4 Bevel by angle",
    "5 Weld",
    "6 Subdivision + Solidify",
    "7 Shrinkwrap",
    "8 Body + shirt, no key",
    "9 Body + shirt, matching key",
    "10 Instance of a mesh with keys",
]
SOURCE = "10 source (instanced, excluded)"  # the collection that example 10 instances


def build() -> None:
    """Runs the builder as the Text Editor runs it, as the main module."""
    runpy.run_path(str(BUILDER), run_name="__main__")


def names() -> list[list[str]]:
    """The names in each list of the file that a build adds to."""
    data = bpy.data
    lists: list[Iterable[ID]] = [
        data.objects,
        data.meshes,
        data.curves,
        data.materials,
        data.collections,
        data.shape_keys,
    ]
    return [sorted(item.name for item in items) for items in lists]


def children(collection: Collection) -> list[str]:
    return [child.name for child in collection.children]


class ShapeKeyExamplesTest(unittest.TestCase):
    """Every test starts with an empty file."""

    def setUp(self) -> None:
        bpy.ops.wm.read_factory_settings(use_empty=True)

    def add_my_object(self) -> None:
        """An object of the user's, in a collection of theirs, with a material, active and selected. A material of
        theirs that nothing uses yet."""
        mine = bpy.data.collections.new("Mine")
        scene().collection.children.link(mine)
        mesh = bpy.data.meshes.new("Mine")
        mesh.from_pydata([(0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0)], [], [(0, 1, 2)])
        mesh.materials.append(bpy.data.materials.new("Mine"))
        ob = bpy.data.objects.new("Mine", mesh)
        mine.objects.link(ob)
        ob.location = (1.0, 2.0, 3.0)
        ob.select_set(True)
        view_layer().objects.active = ob
        bpy.data.materials.new("Spare")

    def test_a_build_adds_the_ten_examples_and_their_labels(self) -> None:
        build()
        self.assertEqual(children(scene().collection), [ROOT, LABELS])
        root = bpy.data.collections[ROOT]
        self.assertEqual(children(root), [*EXAMPLES, SOURCE])
        for name in EXAMPLES:
            self.assertTrue(bpy.data.collections[name].objects, name)
        labels = bpy.data.collections[LABELS].objects
        self.assertEqual([ob.type for ob in labels], ["FONT"] * len(EXAMPLES))

    def test_a_build_leaves_what_the_file_had_as_it_was(self) -> None:
        self.add_my_object()

        def state() -> list[object]:
            ob = bpy.data.objects["Mine"]
            mesh = mesh_of(ob)
            return [
                numbers(ob.location),
                [c.name for c in ob.users_collection],
                mesh.name,
                [numbers(v.co) for v in mesh.vertices],
                [must(m).name for m in mesh.materials],
                ob.select_get(),
                must(view_layer().objects.active).name,
                sorted(m.name for m in bpy.data.materials if m.name in ("Mine", "Spare")),
                children(scene().collection)[0],
            ]

        before = state()
        for run in (1, 2):  # the second build deletes what the first one added
            build()
            self.assertEqual(state(), before, f"build {run}")

    def test_a_second_build_replaces_the_first_one(self) -> None:
        self.add_my_object()
        build()
        first = names()
        build()
        self.assertEqual(names(), first)
