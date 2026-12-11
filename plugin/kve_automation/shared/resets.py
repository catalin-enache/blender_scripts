"""The resets of a job's settings, which every job can use: the reset dot at the end of a setting's row, and the button
Reset All Settings, each with its operator. They work over a job's settings on the Scene: a group of properties that
derives from `SettingsGroup`, which gives what is the job's own. No piece here draws a setting's field: the job draws its
rows, and ends each with `reset_dot`, or draws each in a `setting_row`, which ends with it."""

from array import array
from typing import TYPE_CHECKING, Protocol, cast

import bpy
from bpy.props import StringProperty
from bpy.types import Context, Event, Operator, OperatorProperties, PropertyGroup, UILayout, bpy_prop_collection_idprop

from .data import must

if TYPE_CHECKING:
    from bpy.stub_internal.rna_enums import IconItems, OperatorReturnItems

# A property that holds one value, whose default is a box's, a number's, a text's, or a dropdown's identifier
type ValueProperty = (
    bpy.types.BoolProperty
    | bpy.types.IntProperty
    | bpy.types.FloatProperty
    | bpy.types.StringProperty
    | bpy.types.EnumProperty
)
type Value = bool | int | float | str


class SettingsGroup(PropertyGroup):
    """A job's settings: the group of properties that the job keeps on the Scene, whose settings the resets set back to
    their defaults. A setting holds one value, or is a list or a table of rows. The job's group derives from this one,
    which is never registered itself, and gives what is its own:

    - `job_name`, the job's name, which the confirmation of Reset All Settings names;
    - `default`, for a setting whose default depends on another;
    - `default_rows`, for a list or a table with rows by default.

    Blender gives a list no rows by default, so a list holds its default rows in code until it changes (`row_names`).
    Before a list's first change, the job writes them in (`fill_default_rows`). Blender registers a group derived from
    one that isn't registered, and its methods work (measured 2026-12-08 in Blender 5.3.0)."""

    job_name = ""

    def setting_names(self) -> list[str]:
        """The names of the job's settings: its properties, but for those every group of properties has."""
        names = [prop.identifier for prop in self.bl_rna.properties]
        return [name for name in names if name not in ("rna_type", "name")]

    def default(self, name: str) -> Value:
        """The default of a setting that holds one value: its property's. A job gives another for a setting whose default
        depends on another setting."""
        return cast(ValueProperty, self.bl_rna.properties[name]).default

    def default_rows(self, name: str) -> list[str]:
        """The names of the rows that a list or a table has by default: none. A job gives others for a list with rows by
        default."""
        return []

    def rows(self, name: str) -> "bpy_prop_collection_idprop[PropertyGroup]":
        """The rows of a list or a table, as the properties hold them: none for one that never changed."""
        rows: bpy_prop_collection_idprop[PropertyGroup] = getattr(self, name)
        return rows

    def row_names(self, name: str) -> list[str]:
        """The names of the rows of a list or a table: its default rows while it never changed."""
        # A list or a table is set (`is_property_set`) from its first row added on, and stays so once emptied, in the
        # .blend saved too. Emptied without a row added first, it stays unset (measured 2026-12-07 in Blender 5.3.0)
        if not self.is_property_set(name):
            return self.default_rows(name)
        return [row.name for row in self.rows(name)]

    def fill_default_rows(self, name: str) -> None:
        """Writes the default rows of a list into it while it never changed, as it holds them in code only until then. A
        change of the list starts from them."""
        if not self.is_property_set(name):
            for row_name in self.default_rows(name):
                self.rows(name).add().name = row_name

    def differs(self, name: str) -> bool:
        """Whether a setting differs from its default: its value, or the names of the rows of a list or a table, in any
        order."""
        if self.bl_rna.properties[name].type == "COLLECTION":
            return sorted(self.row_names(name)) != sorted(self.default_rows(name))
        # Blender holds a setting as set once it is set, its default included (measured 2026-12-08 in Blender 5.3.0).
        # So its value tells whether it differs. Blender keeps a number with a fraction in 32 bits: a default that a job
        # works out in Python, in 64, is compared as Blender would keep it
        default = self.default(name)
        value: Value = getattr(self, name)
        return value != (array("f", [default])[0] if isinstance(default, float) else default)

    def reset(self, name: str) -> None:
        """Sets a setting back to its default, as Blender's Reset to Default Value does, and as a pick in the panel would:
        the property's setter runs. A list or a table goes back to its default rows, as in a new scene."""
        if self.bl_rna.properties[name].type == "COLLECTION":
            self.property_unset(name)
        else:
            # A value set runs the property's setter, as Blender's Reset to Default Value does. `property_unset` runs
            # none (both measured 2026-12-08 in Blender 5.3.0)
            setattr(self, name, self.default(name))


def settings_of(context: Context | None, path: str) -> SettingsGroup:
    """A job's settings on the scene, by the name of the Scene's property that holds them."""
    group: SettingsGroup = getattr(must(must(context).scene), path)
    return group


class SettingButton(Protocol):
    """The properties of a button that names one of a job's settings, such as the reset dot's: the Scene's property
    that holds the job's settings, and the setting."""

    settings: str
    setting: str


class KVE_OT_reset_setting(Operator):
    """Set this setting back to its default"""

    bl_idname = "kve.reset_setting"
    bl_label = "Reset to Default"
    # Without REGISTER: Blender's panel of the last operator would show the button's properties
    bl_options = {"UNDO", "INTERNAL"}

    if TYPE_CHECKING:
        settings: str
        setting: str
    else:
        settings: StringProperty(name="Settings", description="The Scene's property that holds the job's settings")
        setting: StringProperty(name="Setting", description="The setting that the button sets back to its default")

    @classmethod
    def description(cls, context: Context | None, properties: OperatorProperties | None) -> str:
        """The button's tooltip: what a click does."""
        button = cast(SettingButton, must(properties))
        return (
            "Set %s back to its default" % settings_of(context, button.settings).bl_rna.properties[button.setting].name
        )

    def execute(self, context: Context | None) -> "set[OperatorReturnItems]":
        settings_of(context, self.settings).reset(self.setting)
        return {"FINISHED"}


class ResetAllButton(Protocol):
    """The properties of a button that runs `KVE_OT_reset_all_settings`: the Scene's property that holds the job's
    settings."""

    settings: str


class KVE_OT_reset_all_settings(Operator):
    """Set every setting of this job back to its default, the lists and tables too. A click asks first"""

    bl_idname = "kve.reset_all_settings"
    bl_label = "Reset All Settings"
    bl_options = {"UNDO", "INTERNAL"}

    if TYPE_CHECKING:
        settings: str
    else:
        settings: StringProperty(name="Settings", description="The Scene's property that holds the job's settings")

    def invoke(self, context: Context | None, event: Event | None) -> "set[OperatorReturnItems]":
        """Asks first, as the click undoes many choices at once. The confirmation's button runs `execute`."""
        return must(must(context).window_manager).invoke_confirm(
            self,
            event,
            title="Reset All Settings?",
            message="Every setting of %s goes back to its default, the lists and tables too. Edit > Undo takes it back."
            % settings_of(context, self.settings).job_name,
            confirm_text="Reset All",
        )

    def execute(self, context: Context | None) -> "set[OperatorReturnItems]":
        """Sets the settings back in the order of their properties, so that a default that depends on an earlier setting
        follows that setting's default."""
        group = settings_of(context, self.settings)
        for name in group.setting_names():
            group.reset(name)
        return {"FINISHED"}


# What the plugin registers for every job's resets, before the jobs
CLASSES: list[type[Operator]] = [KVE_OT_reset_setting, KVE_OT_reset_all_settings]

# The reset dot: Blender's own keyframe dot, which a property's column of keyframes shows while it has none, a round
# dot 4 px across. Blender draws an icon in a 16 px square, and fades it in a narrower button by the button's width over
# 16 px: at 14, 12 and 10 px, a dot was as bright as those parts of 16. So the dot's column is 16 px wide, 0.8 of the
# interface's unit, and the dot sits in its middle (all measured 2026-12-08 in Blender 5.3.0, in a window, the sidebar
# 280 px wide)
DOT: "IconItems" = "DECORATE"


def reset_dot(layout: UILayout, group: SettingsGroup, name: str = "") -> None:
    """The end of a setting's row, which a job puts after the fields of a row it draws itself: the setting's reset dot
    while the setting differs from its default (`SettingsGroup.differs`), or an empty place as wide. So the fields stay
    aligned down the panel, and nothing moves as the dot comes or goes. A row of no setting, whose `name` is "", ends
    with the empty place, so that its fields end where the settings' fields end. The row's cells touch the end, as a
    field touches Blender's own column of keyframe dots: the row is `layout.row(align=True)`."""
    end = layout.row()
    end.ui_units_x = 0.8
    if name and group.differs(name):
        button = cast(SettingButton, end.operator(KVE_OT_reset_setting.bl_idname, text="", icon=DOT, emboss=False))
        button.settings, button.setting = group.path_from_id(), name
    else:
        end.label(text="", icon="BLANK1")


def setting_row(layout: UILayout, group: SettingsGroup, name: str = "", *, align: bool = False) -> UILayout:
    """A row that ends with the end of a setting's row (`reset_dot`): the layout of its cells, before that end. Cells
    drawn with `align` touch each other, as the fields of a table's row do. A row of no setting, whose `name` is "",
    ends with the empty place of the reset dot."""
    row = layout.row(align=True)
    cells = row.row(align=align)
    reset_dot(row, group, name)
    return cells


def reset_all_button(layout: UILayout, group: SettingsGroup) -> None:
    """The button Reset All Settings, which a job puts under its settings: greyed out while every setting is at its
    default."""
    row = layout.row()
    row.enabled = any(group.differs(name) for name in group.setting_names())
    button = row.operator(KVE_OT_reset_all_settings.bl_idname, icon="LOOP_BACK")
    cast(ResetAllButton, button).settings = group.path_from_id()
