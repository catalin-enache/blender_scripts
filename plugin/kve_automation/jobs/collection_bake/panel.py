"""The job's body in the panel: the Bake button, the report of the last bake, then the settings, in sections that
close, and Reset All Settings. Each setting's row ends with its reset dot while the setting differs from its default.
The reset dot and Reset All Settings are the plugin's (`shared/resets.py`), and so are the rows of Output Folder, a
folder picked with its button, not typed (`shared/folder.py`)."""

from typing import TYPE_CHECKING, cast

from bpy.types import Context, EnumProperty, Menu, UILayout

from ...shared.data import must
from ...shared.folder import folder_setting
from ...shared.layout import section
from ...shared.resets import reset_all_button, reset_dot, setting_row
from ...shared.run import run_button
from .operators import Action, KVE_OT_collection_bake, KVE_OT_collection_bake_table, TableButton
from .report import report
from .settings import (
    COLUMNS,
    MAPS,
    TABLE_TEXTS,
    KVE_PG_collection_bake,
    KVE_PG_mesh_boost,
    Rows,
    TableName,
    TickList,
    is_table,
    is_tick_list,
    label,
    lacked,
    properties,
    rows_of,
)
from .source import bake_meshes, boost_meshes, free_meshes, source_of

if TYPE_CHECKING:
    from bpy.stub_internal.rna_enums import IconItems

# A line across a section, between the settings above it and those under it
LINE = "line"

# Each section: its title, then what it shows, in order: a setting, by its name, LINE, or a tuple of settings that
# belong together, such as a kind of map's format and its options, which show in a box of their own
SECTIONS: list[tuple[str, list[str | tuple[str, ...]]]] = [
    ("Result", ["suffix", "suffix_in_file_names", "if_result_exists", "hide_originals"]),
    (
        "Textures",
        [
            "texture_size",
            "bake_padding_auto",
            "bake_padding_px",
            "bake_padding_type",
            "samples",
            LINE,
            ("color_file_format", "color_bit_depth", "color_quality"),
            ("data_file_format", "data_bit_depth"),
            ("normal_file_format", "normal_bit_depth"),
            "bit_depth_per_map",
            "output_folder",
            "pack_into_blend",
        ],
    ),
    ("Which Maps", ["always_bake", "never_bake", "texture_names"]),
    (
        "UVs",
        [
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
        ],
    ),
    ("What the Meshes Keep", ["apply_modifiers", "keep_shape_keys", "keep_armature"]),
]


def draw_body(layout: UILayout, context: Context) -> None:
    """The Bake button, the report of the last bake, then a section for each group of settings (`SECTIONS`), and Reset
    All Settings, disabled while every setting is at its default."""
    group = properties(must(context.scene))
    draw_bake_button(layout, context)
    report.draw(layout, must(context.window_manager))
    for title, shown in SECTIONS:
        _, body = section(layout, "kve_collection_bake_" + title.lower().replace(" ", "_"), title)
        if body:
            for item in shown:
                if item == LINE:
                    # in a panel, the separator's other types, AUTO and SPACE, leave a space without a line (measured
                    # 2026-12-11 in Blender 5.3.0, in a window)
                    body.separator(type="LINE")
                elif isinstance(item, tuple):
                    # Blender's box has a border and a background darker than the panel's. Its rows' reset dots sit
                    # 5 px left of the other rows' dots, inside its margin (both measured 2026-12-11 in Blender 5.3.0,
                    # in a window, the sidebar 280 px wide)
                    box = body.box()
                    for name in item:
                        draw_setting(box, group, context, name)
                else:
                    draw_setting(body, group, context, item)
    reset_all_button(layout, group)


def draw_setting(layout: UILayout, group: KVE_PG_collection_bake, context: Context, name: str) -> None:
    """A setting's rows: a list to tick, a table, a folder, or a row with the setting's field."""
    if is_tick_list(name):
        draw_ticks(layout, group, name)
    elif is_table(name):
        draw_table(layout, group, context, name)
    elif group.bl_rna.properties[name].subtype == "DIR_PATH":
        folder_setting(layout, group, name)
    else:
        cells = setting_row(layout, group, name)
        # greyed out while Auto Bake Padding decides it, but it can change
        cells.active = not (name == "bake_padding_px" and group.bake_padding_auto)
        cells.enabled = applies(group, name)
        # on the left, its label after it, as Output Folder's rows above it fill the panel's width: in the column of the
        # fields, its checkbox looked stray there. Every other setting has its label left of its field, as the section's
        # body gives it (`section`)
        if name == "pack_into_blend":
            cells.use_property_split = False
        cells.prop(group, name)


def applies(group: KVE_PG_collection_bake, name: str) -> bool:
    """Whether a setting applies. One that doesn't shows disabled, rather than hidden, so that the panel doesn't move as
    a format changes:

    - a dropdown with a single value, such as Data Maps and Normal Maps, whose only format is PNG;
    - the Bit Depth of Colour Maps while they are JPEG, always 8 bit: it shows 8, as a change of format gives;
    - JPEG Quality while Colour Maps is PNG. It shows its default, which a change of format gives too.
    """
    prop = group.bl_rna.properties[name]
    if prop.type == "ENUM" and len(cast(EnumProperty, prop).enum_items) == 1:
        return False
    jpeg = group.color_file_format == "JPEG"
    return {"color_bit_depth": not jpeg, "color_quality": jpeg}.get(name, True)


def draw_bake_button(layout: UILayout, context: Context) -> None:
    """The Bake button, which names the collection it bakes. When a bake can't start, it is disabled (its operator's
    `poll`), and the reason shows under it."""
    source = source_of(context)
    text, reason = ("Bake", source) if isinstance(source, str) else ('Bake "%s"' % source.name, "")
    run_button(layout, KVE_OT_collection_bake.bl_idname, text, "RENDER_STILL", reason)


def button(
    layout: UILayout,
    text: str,
    table: Rows,
    action: Action,
    *,
    icon: "IconItems" = "NONE",
    map_name: str = "",
    index: int = 0,
) -> None:
    """A button that changes a table or a list to tick. Its text shows as it is, untranslated, as it is a map's name or
    a mesh's: in French, Blender would show Roughness as Rugosité, which the bake doesn't write. In the menu of a
    table's Add, Add's buttons show maps' or meshes' names."""
    operator = layout.operator(
        KVE_OT_collection_bake_table.bl_idname,
        text=text,
        translate=False,
        icon=icon,
        emboss=action != "TICK",
    )
    properties = cast(TableButton, operator)
    properties.table, properties.action, properties.map_name, properties.index = table, action, map_name, index


# The menus that the Add of a table opens, by the table's name after this. Each table has a menu class of its own, as
# the jobs' submenus do (`jobs_menu`, in the plugin's `__init__.py`). A menu that a button fills from the properties it
# gives misses them: a dropdown of the operator's maps (`operator_menu_enum`) listed every map, for the operator's
# default properties, not the button's (measured 2026-12-08 in Blender 5.3.0, in a window)
ADD_MENU = "KVE_MT_collection_bake_add_"


def offered(group: KVE_PG_collection_bake, context: Context, table: TableName) -> list[str]:
    """What a table's Add offers: the maps that a table of maps lacks, or the meshes that the bake takes and no row of
    Detail Boost has, by their names."""
    if table == "detail_boost":
        return sorted(ob.name for ob in boost_meshes(context, group))
    return lacked(group, table)


def add_menu(table: TableName) -> type[Menu]:
    """The menu that a table's Add opens: a button for each map or mesh that it offers (`offered`), which adds its
    row."""
    thing, things = ("a mesh of the collection", "meshes") if table == "detail_boost" else ("a map", "maps")
    texts = TABLE_TEXTS[table]

    class AddMenu(Menu):
        # the tooltip of Add, as the table operator's: what it does, then what its setting does
        bl_description = "Add a row for %s that the table lacks. Type to search the %s.\n%s: %s" % (
            thing,
            things,
            texts["name"],
            texts["description"],
        )
        bl_idname = ADD_MENU + table
        bl_label = "Add"
        bl_options = {"SEARCH_ON_KEY_PRESS"}

        def draw(self, context: Context | None) -> None:
            if self.layout and context and context.scene:
                for name in offered(properties(context.scene), context, table):
                    button(self.layout, name, table, "ADD", map_name=name)

    return AddMenu


MENUS = [add_menu(table) for table in COLUMNS]


def draw_ticks(layout: UILayout, group: KVE_PG_collection_bake, name: TickList) -> None:
    """A list to tick, with a checkbox for each map, in a section that starts closed: its title names the maps ticked,
    and ends with the list's reset dot while the list differs from its default."""
    maps = group.row_names(name)
    title = "%s: %s" % (label(name), ", ".join(maps) or "none")
    header, body = section(layout, "kve_collection_bake_" + name, title, closed=True, translate=False)
    reset_dot(header, group, name)
    if body:
        column = body.column(align=True)
        for map_name in MAPS:
            row = column.row()
            row.alignment = "LEFT"  # the checkbox, then the map's name after it, as Blender's own checkboxes show
            button(
                row,
                map_name,
                name,
                "TICK",
                icon="CHECKBOX_HLT" if map_name in maps else "CHECKBOX_DEHLT",
                map_name=map_name,
            )


def draw_table(layout: UILayout, group: KVE_PG_collection_bake, context: Context, name: TableName) -> None:
    """A table: its title, which ends with the table's reset dot while the table has rows, then a row of fields for
    each of its rows, each with its Remove button, then its Add, a menu of what the table can take and lacks. A table
    of maps shows each row's map in a dropdown, and Detail Boost each row's mesh in a field of objects. A row of Detail
    Boost whose mesh the bake doesn't take shows red, as the bake stops on it, but an empty row doesn't. With no
    collection to bake, no row shows red. Each row ends with the empty place of the reset dot, as the rows of the other
    settings do."""
    column = layout.column(align=True)
    column.use_property_split = False
    setting_row(column, group, name).label(text=label(name))
    # the meshes that the bake takes, for Detail Boost's red rows and its Add: one walk of the collection per redraw
    taken = bake_meshes(context) if name == "detail_boost" else []
    in_bake = set(taken)
    # with no collection to bake, no row shows red: the Bake button says why it is disabled
    baking = name == "detail_boost" and not isinstance(source_of(context), str)
    for index, item in enumerate(rows_of(group, name)):
        row = setting_row(column, group, align=True)
        row.alert = (
            baking and isinstance(item, KVE_PG_mesh_boost) and item.mesh is not None and item.mesh not in in_bake
        )
        row.prop(item, "mesh" if name == "detail_boost" else "map", text="")
        row.prop(item, COLUMNS[name], text="")
        button(row, "", name, "REMOVE", icon="X", index=index)
    # disabled while its menu would be empty, as an option that doesn't apply shows
    add = setting_row(column, group)
    add.enabled = bool(free_meshes(taken, group) if name == "detail_boost" else lacked(group, name))
    # Add's word is the interface's, and shows translated. The maps' and meshes' names in its menu don't (`button`)
    add.menu(ADD_MENU + name, text="Add", icon="ADD")
