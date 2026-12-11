"""A job's folder setting, which every job can use: the folder shows as text that can't be typed into, and a folder
button on its left opens Blender's folder picker, which sets the folder. The setting is a `StringProperty` of the job's
settings (`SettingsGroup`) with `subtype="DIR_PATH"` and `options={"PATH_SUPPORTS_BLEND_RELATIVE"}`: without the
option, Blender warns as the button sets a folder that starts with //."""

from typing import TYPE_CHECKING, cast

import bpy
from bpy.props import BoolProperty, StringProperty
from bpy.types import Context, Event, Operator, OperatorProperties, UILayout

from .data import must
from .resets import SettingButton, SettingsGroup, setting_row, settings_of

if TYPE_CHECKING:
    from bpy.stub_internal.rna_enums import OperatorReturnItems


def on_disk(folder: str) -> bool:
    """Whether a folder has a place on disk: one in the .blend's folder, which starts with //, has none while the .blend
    was never saved."""
    return bool(bpy.data.filepath) or not folder.startswith("//")


class KVE_OT_pick_folder(Operator):
    """Pick a folder in Blender's File Browser"""

    bl_idname = "kve.pick_folder"
    # the picker's button shows it (measured 2026-12-11 in Blender 5.3.0, in a window)
    bl_label = "Pick Folder"
    # Without REGISTER: Blender's panel of the last operator would show the button's properties
    bl_options = {"UNDO", "INTERNAL"}

    # The picker shows the properties that aren't hidden: Relative Path alone. It starts as Blender's preference Default
    # Relative Paths, whatever its default here (measured 2026-12-11 in Blender 5.3.0, in a window)
    if TYPE_CHECKING:
        settings: str
        setting: str
        directory: str
        filter_folder: bool
        relative_path: bool
    else:
        settings: StringProperty(
            name="Settings", description="The Scene's property that holds the job's settings", options={"HIDDEN"}
        )
        setting: StringProperty(
            name="Setting", description="The folder setting that the button sets", options={"HIDDEN"}
        )
        directory: StringProperty(
            name="Folder",
            description="The folder picked",
            subtype="DIR_PATH",
            options={"HIDDEN", "SKIP_SAVE", "PATH_SUPPORTS_BLEND_RELATIVE"},
        )
        # the picker shows the folders alone
        filter_folder: BoolProperty(default=True, options={"HIDDEN"})
        relative_path: BoolProperty(
            name="Relative Path",
            description="Give the folder from the folder of the .blend, as a path that starts with //",
            default=True,
        )

    @classmethod
    def description(cls, context: Context | None, properties: OperatorProperties | None) -> str:
        """The button's tooltip: what it does, then what its setting does."""
        button = cast(SettingButton, must(properties))
        prop = settings_of(context, button.settings).bl_rna.properties[button.setting]
        return "Pick a folder in Blender's File Browser.\n%s: %s" % (prop.name, prop.description)

    def invoke(self, context: Context | None, event: Event | None) -> "set[OperatorReturnItems]":
        """Opens the picker on the folder set, as Blender's own folder button opens it on a field that takes typing:

        - on a folder that exists, the folder;
        - on a folder that doesn't exist yet, such as //baked_textures before the first bake, the folder that holds it;
        - on a folder that has no place on disk (`on_disk`), as one that starts with // has none in a .blend never saved,
          where Blender opens the picker itself: the user's home folder. Blender's own button opens / there.

        All measured 2026-12-11 in Blender 5.3.0, in a window, Blender's own button clicked by `Window.event_simulate`."""
        folder: str = getattr(settings_of(context, self.settings), self.setting)
        if on_disk(folder):
            self.directory = bpy.path.abspath(folder)
        must(must(context).window_manager).fileselect_add(self)
        return {"RUNNING_MODAL"}

    def execute(self, context: Context | None) -> "set[OperatorReturnItems]":
        """Sets the folder picked. With Relative Path on, the picker gives a folder of a saved .blend from the .blend's
        folder, such as //textures/, and else the whole path, with a separator at its end (measured 2026-12-11 in
        Blender 5.3.0, in a window). The setting keeps it without that separator, as a default is written: picking the
        default's folder then shows no reset dot. The root, / or //, keeps it."""
        setattr(settings_of(context, self.settings), self.setting, self.directory.rstrip("/\\") or self.directory)
        return {"FINISHED"}


# What the plugin registers for every job's folder settings, before the jobs
CLASSES: list[type[Operator]] = [KVE_OT_pick_folder]


def folder_setting(layout: UILayout, group: SettingsGroup, name: str) -> None:
    """A folder setting's rows: its label, on a row that ends with the setting's reset dot, then the folder button and
    its folder as text that can't be typed into, untranslated. The folder touches the button, as a box's text follows
    the box: with the cells apart, a wider gap showed. Each row ends as a setting's row does (`setting_row`). The folder
    has a row of its own, as wide as the panel: in the sidebar at its usual width, 280 px, Blender cuts a long folder in
    the middle there, so that its end shows. Beside the label, the folder had about 110 px, and Blender showed its first
    16 characters alone (all measured 2026-12-11 in Blender 5.3.0, in a window)."""
    column = layout.column(align=True)
    setting_row(column, group, name).label(text=group.bl_rna.properties[name].name)
    row = setting_row(column, group, align=True)
    button = cast(SettingButton, row.operator(KVE_OT_pick_folder.bl_idname, text="", icon="FILE_FOLDER"))
    button.settings, button.setting = group.path_from_id(), name
    row.label(text=getattr(group, name), translate=False)
