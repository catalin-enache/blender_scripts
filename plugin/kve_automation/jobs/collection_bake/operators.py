"""The operators of the job's buttons: the bake, and the changes of a table or of a list to tick. The resets of the
settings to their defaults are the plugin's (`shared/resets.py`)."""

from typing import TYPE_CHECKING, Literal, Protocol, cast

import bpy
from bpy.props import EnumProperty, IntProperty, StringProperty
from bpy.types import Context, Operator, OperatorProperties

from ...shared.data import by_name, must
from ...shared.run import RunOperator
from .report import report
from .settings import (
    COLUMNS,
    TICK_LISTS,
    KVE_PG_map_bit_depth,
    KVE_PG_mesh_boost,
    KVE_PG_texture_name,
    Rows,
    default_ending,
    description,
    forget_listed,
    label,
    properties,
    rows_of,
)
from .source import source_of

if TYPE_CHECKING:
    from bpy.stub_internal.rna_enums import OperatorReturnItems

type Action = Literal["TICK", "ADD", "REMOVE"]

# What a button of a table or of a list to tick does: its action, its name and its tooltip, which the setting's
# description follows
ACTIONS: list[tuple[Action, str, str]] = [
    ("TICK", "Tick", "Tick this map, or untick it"),
    ("ADD", "Add", "Add a row to the table"),
    ("REMOVE", "Remove", "Remove this row from the table"),
]


class KVE_OT_collection_bake(RunOperator):
    """Bake the collection picked in the Outliner into one object with one material and one set of textures"""

    bl_idname = "kve.collection_bake"
    bl_label = "Bake"
    # One Undo step for the whole bake: after a bake with the button's undo, one Undo left the file as it was before,
    # but for the texture files (measured 2026-12-07 in Blender 5.3.0, in a window, and again on 2026-12-11 with the
    # bake run from the button, whose run ends a turn after the bake, PLG-29)
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context: Context | None) -> bool:
        source = source_of(must(context))
        if isinstance(source, str):
            cls.poll_message_set(source)
            return False
        return True

    def execute(self, context: Context | None) -> "set[OperatorReturnItems]":
        # The bake loads as it first runs. Its modules bring numpy, which Blender doesn't load as it starts: together
        # they took about 45 ms (measured 2026-12-07 in Blender 5.3.0)
        from .bake import main

        context = must(context)
        main(context)
        return report.tell(self, must(context.window_manager))


class TableButton(Protocol):
    """The properties of a button that runs `KVE_OT_collection_bake_table`."""

    table: Rows
    action: Action
    map_name: str
    index: int


class KVE_OT_collection_bake_table(Operator):
    """Change a table, or a list to tick, of Collection Bake's settings"""

    bl_idname = "kve.collection_bake_table"
    bl_label = "Change Table"
    # Without REGISTER: Blender's panel of the last operator would show the button's own properties after each click
    bl_options = {"UNDO", "INTERNAL"}

    if TYPE_CHECKING:
        table: Rows
        action: Action
        map_name: str
        index: int
    else:
        table: EnumProperty(
            name="Table",
            description="The setting the button changes",
            items=[(name, name, "") for name in (*TICK_LISTS, *COLUMNS)],
        )
        action: EnumProperty(name="Action", description="What the button does", items=ACTIONS)
        map_name: StringProperty(
            name="Map or Mesh", description="The map to tick or untick, or the map or mesh to add a row for"
        )
        index: IntProperty(name="Row", description="The row to remove, from 0")

    @classmethod
    def description(cls, context: Context | None, properties: OperatorProperties | None) -> str:
        """The button's tooltip: what it does, then what its setting does."""
        button = cast(TableButton, must(properties))
        tooltip = next(tooltip for key, _, tooltip in ACTIONS if key == button.action)
        return "%s.\n%s: %s" % (tooltip, label(button.table), description(button.table))

    def execute(self, context: Context | None) -> "set[OperatorReturnItems]":
        group = properties(must(must(context).scene))
        group.fill_default_rows(self.table)  # a change of Always Bake starts from its default row
        forget_listed()  # a row's field can take the mesh of a row removed, and no longer the mesh of a row added
        rows = rows_of(group, self.table)
        if self.action == "TICK":
            found = rows.find(self.map_name)
            if found < 0:
                rows.add().name = self.map_name
            else:
                rows.remove(found)
        elif self.action == "ADD":
            row = rows.add()
            if isinstance(row, KVE_PG_mesh_boost):  # the mesh picked in Add's menu, which the row holds itself
                row.mesh = by_name(bpy.data.objects, self.map_name)
            else:
                row.name = self.map_name  # the map picked in Add's menu
            if isinstance(row, KVE_PG_texture_name):  # the ending of a map not listed
                row.ending = default_ending(row.name)
            elif isinstance(row, KVE_PG_map_bit_depth):  # the bit depth Data Maps doesn't use: an exception at once
                row.bit_depth = "8" if group.data_bit_depth == "16" else "16"
        elif self.action == "REMOVE":
            rows.remove(self.index)
        return {"FINISHED"}
