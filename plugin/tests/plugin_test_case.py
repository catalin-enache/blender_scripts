"""What the tests of the plugin KVE Automation have in common: loading and registering the plugin, or a copy of it,
adding jobs to a copy, choosing a job, drawing a menu or the panel, clicking a job's run button or a folder button, and
the names Blender knows."""

import importlib.util
import inspect
import shutil
import sys
import tempfile
import unittest
from collections.abc import Callable, Iterable, Iterator, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from textwrap import dedent
from types import SimpleNamespace
from typing import TYPE_CHECKING, Literal, Protocol, TypedDict, Unpack

import bpy
from bpy.types import ID, Context, Menu, Operator, Panel, UIList, WindowManager, bpy_struct

if TYPE_CHECKING:  # the plugin's own types. The tests load the plugin themselves (PluginTestCase.load)
    from bpy.stub_internal.rna_enums import (
        EventTypeItems,
        IconItems,
        OperatorContextItems,
        OperatorReturnItems,
        WindowCursorItems,
    )

    from plugin.kve_automation.jobs import Job

# `plugin/`, a local repository of extensions. Blender lists the plugin's folder in it as an extension, and loads it
# under the folder's name, but not `tests`, which has no `__init__.py` (measured 2026-12-07 in Blender 5.3.0). The tests
# import the plugin from it the same way (PluginTestCase.load)
REPOSITORY = Path(__file__).resolve().parents[1]
MODULE = "kve_automation"
CHOOSE_JOB = ("kve", "choose_job")  # the operator of the dropdown's rows, `bpy.ops.kve.choose_job`
# The operators of the resets that the plugin shares with every job, a setting's reset dot and the button Reset All
# Settings: their ids, and their types' names
RESET, RESET_ALL = "kve.reset_setting", "kve.reset_all_settings"
RESET_TYPE, RESET_ALL_TYPE = "KVE_OT_reset_setting", "KVE_OT_reset_all_settings"
# The operator of a folder setting's folder button, which the plugin shares with every job: its id, and its type's name
PICK_FOLDER, PICK_FOLDER_TYPE = "kve.pick_folder", "KVE_OT_pick_folder"
BUILD_SCRIPT = REPOSITORY.parent / "scripts" / "build_plugin.py"  # which builds the plugin's zip

# What the dropdown shows: each job's text and the job its row chooses, and each group's text and what its submenu shows
type Rows = list[tuple[str, str | Rows]]


class Plugin(Protocol):
    """What the tests call of the plugin's module."""

    def register(self) -> None: ...

    def unregister(self) -> None: ...

    def chosen_job(self, window_manager: WindowManager) -> "Job": ...


class Jobs(Protocol):
    """What the tests read of the plugin's list of jobs."""

    JOBS: "list[tuple[Job, str | None]]"


class BuildScript(Protocol):
    """What the tests use of the build script, `scripts/build_plugin.py`."""

    @property
    def CannotBuild(self) -> type[Exception]: ...

    def build(self, blender: Path, plugin: Path, output: Path) -> Path: ...


class Described(Protocol):
    """An operator whose tooltip the stubs don't know, such as a reset dot's or a table's button's."""

    def description(self, context: Context, properties: SimpleNamespace) -> str: ...


class ChooseJob(Protocol):
    """The operator of the dropdown's rows, which the stubs don't know."""

    def __call__(self, *, job: str) -> "set[OperatorReturnItems]": ...


# A menu's or the panel's `draw`, called with a recording layout in place of Blender's
type Draw = Callable[[SimpleNamespace, Context], None]
# A UIList's `draw_item`, called with a recording layout: the list, the context, the layout, the data and the item, the
# item's icon, the data and the property of the selected item, the item's index and its filter flag
type DrawItem = Callable[
    [SimpleNamespace, Context, "Layout", bpy_struct, bpy_struct, int, bpy_struct, str, int, int], None
]
# An operator's `execute`, called with the properties of a button and a context of the test's own
type Execute = Callable[[SimpleNamespace, SimpleNamespace], "set[OperatorReturnItems]"]
# An operator's `invoke`, called with the properties of a button, a context of the test's own and an event. An
# operator's `modal` is called the same way
type Invoke = Callable[[SimpleNamespace, SimpleNamespace, SimpleNamespace], "set[OperatorReturnItems]"]
# An operator's `cancel`, called with the operator and a context of the test's own
type Cancel = Callable[[SimpleNamespace, SimpleNamespace], None]
# A job's own run, the `execute` of its run button's operator, called with the operator
type Run = Callable[[SimpleNamespace], "set[OperatorReturnItems]"]


@dataclass
class Row:
    """A row drawn in a `Layout`: what it is, its name and its text, whether it shows active, not greyed out, whether it
    is enabled: a disabled row shows greyed out too, and can't change, and whether it shows red, as an alert.

    - An operator's button: the operator, its text, and the properties the panel gives the button, such as the job of
      `KVE_OT_choose_job` (`given`, `pressed`).
    - A submenu: the menu it opens, and its text.
    - A label: its text.
    - A property: the property's name, the text the panel gives it, the data it belongs to, and whether its label shows
      left of its field, in a column of its own, `split` (`use_property_split`). A checkbox not split shows on the row's
      left, its label after it.

    A button's or a label's text shows translated into the language of Blender's interface, unless `translate` is
    False. An operator's button is flat, drawn as its icon or text alone, when `emboss` is False.
    - A section that can be closed, `layout.panel`: its idname, its header, its body, and whether it starts closed.
    - A row or a column of other rows: its body, whether it is a column, `column`, and whether its cells touch each
      other, `align`. A box, `layout.box`, is a column with a border and a background of its own, `box`.
    - A separator, `layout.separator`: its type as its name, such as LINE, which draws a line.
    - A list that scrolls, `layout.template_list`: the UIList that draws its items, the name of its collection, the data
      the collection belongs to, the property of that data that holds the selected item (`given("active")`), and its
      number of rows (`given("rows")`).
    """

    kind: Literal["operator", "menu", "label", "prop", "panel", "layout", "separator", "list"]
    name: str
    text: str
    properties: SimpleNamespace = field(default_factory=SimpleNamespace, compare=False)
    icon: "IconItems" = field(default="NONE", compare=False)
    translate: bool = field(default=True, compare=False)
    emboss: bool = field(default=True, compare=False)
    column: bool = field(default=False, compare=False)
    box: bool = field(default=False, compare=False)
    align: bool = field(default=False, compare=False)
    active: bool = field(default=True, compare=False)
    enabled: bool = field(default=True, compare=False)
    alert: bool = field(default=False, compare=False)
    data: bpy_struct | None = field(default=None, compare=False)
    header: "Layout | None" = field(default=None, compare=False)
    body: "Layout | None" = field(default=None, compare=False)
    closed: bool = field(default=False, compare=False)
    split: bool = field(default=False, compare=False)

    def given(self, name: str) -> object:
        """A property the panel gave the button, or None."""
        return vars(self.properties).get(name)


class Layout:
    """A layout that records the rows drawn in it, as a menu or the panel draws them. Its sections are always open."""

    def __init__(self, active: bool = True, enabled: bool = True, alert: bool = False, split: bool = False) -> None:
        self.rows: list[Row] = []
        # what the panel sets of a row or a column. Blender greys out all that an inactive layout holds, its rows and
        # columns too: a table's title, fields and buttons, in a column set inactive (seen 2026-12-08 in a window of
        # Blender 5.3.0). So a row or a column starts active as the layout that holds it. It starts enabled and alert as
        # that layout too, which nothing measured: no panel draws a row or a column in a disabled or alert layout
        self.active = active
        self.enabled = enabled
        self.alert = alert
        self.ui_units_x: float | None = None  # what the reset dot's column sets (`reset_dot` in shared/resets.py)
        # Whether the layout shows a property's label left of its field, in a column of its own. Blender's row or column
        # starts so as the layout that holds it (`LayoutInternal::init_from_parent` in `interface_layout.cc`, read
        # 2026-12-11 at the tag v5.3.0)
        self.use_property_split = split

    def _child(self) -> "Layout":
        """A layout drawn in this one, which starts active, enabled, alert and split as this one is."""
        return Layout(self.active, self.enabled, self.alert, self.use_property_split)

    def _add(self, row: Row) -> Row:
        """Records a row drawn in this layout, which shows active, enabled and alert as the layout does."""
        row.active, row.enabled, row.alert = self.active, self.enabled, self.alert
        self.rows.append(row)
        return row

    def operator(
        self, operator: str, *, text: str = "", translate: bool = True, icon: "IconItems" = "NONE", emboss: bool = True
    ) -> SimpleNamespace:
        return self._add(Row("operator", operator, text, icon=icon, translate=translate, emboss=emboss)).properties

    def menu(self, menu: str, *, text: str, translate: bool = True, icon: "IconItems" = "NONE") -> None:
        self._add(Row("menu", menu, text, icon=icon, translate=translate))

    def label(self, *, text: str, icon: "IconItems" = "NONE", translate: bool = True) -> None:
        self._add(Row("label", "", text, icon=icon, translate=translate))

    def prop(self, data: bpy_struct, property: str, *, text: str = "") -> None:
        self._add(Row("prop", property, text, data=data, split=self.use_property_split))

    def panel(self, idname: str, *, default_closed: bool = False) -> "tuple[Layout, Layout]":
        header, body = self._child(), self._child()
        self._add(Row("panel", idname, "", header=header, body=body, closed=default_closed))
        return header, body

    def row(self, *, align: bool = False) -> "Layout":
        body = self._child()
        self._add(Row("layout", "", "", body=body, align=align))
        return body

    def column(self, *, align: bool = False) -> "Layout":
        body = self._child()
        self._add(Row("layout", "", "", body=body, column=True, align=align))
        return body

    def box(self) -> "Layout":
        # Blender's box shows a property's label left of its field as the layout that holds it does (seen 2026-12-11 in
        # a window of Blender 5.3.0)
        body = self._child()
        self._add(Row("layout", "", "", body=body, column=True, box=True))
        return body

    def separator(self, *, type: Literal["AUTO", "SPACE", "LINE"] = "AUTO") -> None:
        self._add(Row("separator", type, ""))

    def template_list(
        self,
        listtype_name: str,
        list_id: str,
        dataptr: bpy_struct,
        propname: str,
        active_dataptr: bpy_struct,
        active_propname: str,
        *,
        rows: int = 5,
    ) -> None:
        # the tests' lists keep their selected item in the data of their collection
        assert active_dataptr == dataptr, "a list whose selected item is kept elsewhere"
        given = SimpleNamespace(active=active_propname, rows=rows)
        self._add(Row("list", listtype_name, propname, given, data=dataptr))


if TYPE_CHECKING:  # mypy checks the protocols against the plugin: a change of a member they name fails the check
    from plugin import kve_automation
    from plugin.kve_automation import jobs
    from scripts import build_plugin

    _plugin: Plugin = kve_automation
    _jobs: Jobs = jobs
    _build_script: BuildScript = build_plugin


def must[T](value: T | None) -> T:
    """For things Blender could leave empty, but that are always there in the tests."""
    assert value is not None
    return value


def registered() -> set[str]:
    """The names of the types Blender knows, and of the properties of each type of data-block, as "Scene.name": a
    plugin keeps its settings there."""
    names = set(dir(bpy.types))
    for name in list(names):
        kind: object = getattr(bpy.types, name)
        if isinstance(kind, type) and issubclass(kind, ID):
            names |= {"%s.%s" % (name, prop.identifier) for prop in kind.bl_rna.properties}
    return names


def choose(job: str) -> "set[OperatorReturnItems]":
    """Chooses a job as a row of the dropdown does: with its operator."""
    category, name = CHOOSE_JOB
    operator: ChooseJob = getattr(getattr(bpy.ops, category), name)
    return operator(job=job)


def build_script() -> BuildScript:
    """The build script, loaded as a module: no folder on Blender's path holds it."""
    spec = importlib.util.spec_from_file_location(BUILD_SCRIPT.stem, BUILD_SCRIPT)
    assert spec and spec.loader, BUILD_SCRIPT
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def edit(path: Path, old: str, new: str) -> None:
    """Replaces the one `old` in the file with `new`."""
    text = path.read_text(encoding="utf-8")
    assert text.count(old) == 1, "%s holds %r %d times" % (path, old, text.count(old))
    path.write_text(text.replace(old, new), encoding="utf-8")


# A job's module, as small as the list of jobs takes it: its name, and a body of one label
JOB_MODULE = dedent("""\
    NAME = %r


    def register():
        pass


    def unregister():
        pass


    def draw(layout, context):
        layout.label(text=%r)
    """)


def body(job: str) -> str:
    """The text of the one label that the body of a job of `add_jobs` shows."""
    return "The body of " + job


# The Scene's property that holds the settings of the job of SETTINGS_JOB_MODULE
SETTINGS = "kve_job_settings"

# A job's module with settings, which the plugin's shared resets set back to their defaults, as README.md's Adding a job
# says: a checkbox, a number, and a number whose default is half the first's, a list with the row "A" by default, and a
# table. Its body shows its one label, then a row for each setting, then a row of no setting, each row ending with the
# reset dot, then Reset All Settings
SETTINGS_JOB_MODULE = dedent("""\
    import bpy
    from bpy.props import BoolProperty, CollectionProperty, FloatProperty, IntProperty, PointerProperty

    from ...shared.resets import SettingsGroup, reset_all_button, reset_dot

    NAME = %r


    class KVE_PG_job_settings_row(bpy.types.PropertyGroup):
        pass


    class KVE_PG_job_settings(SettingsGroup):
        job_name = NAME
        box: BoolProperty(name="Box", description="A box", default=True)
        size: IntProperty(name="Size", description="A number", default=4)
        half: FloatProperty(name="Half", description="Half the size by default", default=2.0)
        ticks: CollectionProperty(type=KVE_PG_job_settings_row, name="Ticks", description="The row A by default")
        table: CollectionProperty(type=KVE_PG_job_settings_row, name="Table", description="No row by default")

        def default(self, name):
            return self.size / 2 if name == "half" else super().default(name)

        def default_rows(self, name):
            return ["A"] if name == "ticks" else []


    CLASSES = [KVE_PG_job_settings_row, KVE_PG_job_settings]


    def register():
        for cls in CLASSES:
            bpy.utils.register_class(cls)
        bpy.types.Scene.%s = PointerProperty(type=KVE_PG_job_settings)


    def unregister():
        del bpy.types.Scene.%s
        for cls in reversed(CLASSES):
            bpy.utils.unregister_class(cls)


    def draw(layout, context):
        layout.label(text=%r)
        group = context.scene.%s
        for name in ("box", "size", "half", "ticks", "table", ""):
            row = layout.row(align=True)
            if name in ("box", "size", "half"):
                row.prop(group, name)
            else:
                row.label(text=name)
            reset_dot(row, group, name)
        reset_all_button(layout, group)
    """)


def settings_job_module(name: str) -> str:
    """The module of a job with settings (SETTINGS_JOB_MODULE), named `name`."""
    return SETTINGS_JOB_MODULE % (name, SETTINGS, SETTINGS, body(name), SETTINGS)


# The Scene's property that counts the runs of the job of RUN_JOB_MODULE
RUNS = "kve_job_runs"

# A job's module with a run button, which shows busy while the job runs, as README.md's Adding a job says: the button's
# operator derives from the plugin's `RunOperator`, and the body draws it with `run_button`. Its body shows its one
# label, then the run button. A run counts itself in the Scene's property RUNS
RUN_JOB_MODULE = dedent("""\
    import bpy

    from ...shared.run import RunOperator, run_button

    NAME = %r


    class KVE_OT_job_run(RunOperator):
        \"\"\"Run the job\"\"\"

        bl_idname = "kve.job_run"
        bl_label = "Run Job"

        def execute(self, context):
            context.scene[%r] = context.scene.get(%r, 0) + 1
            return {"FINISHED"}


    def register():
        bpy.utils.register_class(KVE_OT_job_run)


    def unregister():
        bpy.utils.unregister_class(KVE_OT_job_run)


    def draw(layout, context):
        layout.label(text=%r)
        run_button(layout, KVE_OT_job_run.bl_idname, "Run Job", "PLAY", "")
    """)


def run_job_module(name: str) -> str:
    """The module of a job with a run button (RUN_JOB_MODULE), named `name`."""
    return RUN_JOB_MODULE % (name, RUNS, RUNS, body(name))


# The Scene's property that holds the settings of the job of FOLDER_JOB_MODULE
FOLDERS = "kve_job_folders"

# A job's module with a folder setting, which shows as text after a folder button, as README.md's Adding a job
# says: the setting is a `DIR_PATH` that takes `//`, and the body draws it with `folder_setting`. Its body shows its one
# label, then the folder setting
FOLDER_JOB_MODULE = dedent("""\
    import bpy
    from bpy.props import PointerProperty, StringProperty

    from ...shared.folder import folder_setting
    from ...shared.resets import SettingsGroup

    NAME = %r


    class KVE_PG_job_folders(SettingsGroup):
        job_name = NAME
        folder: StringProperty(
            name="Folder",
            description="Where the files go",
            default="//files",
            subtype="DIR_PATH",
            options={"PATH_SUPPORTS_BLEND_RELATIVE"},
        )


    def register():
        bpy.utils.register_class(KVE_PG_job_folders)
        bpy.types.Scene.%s = PointerProperty(type=KVE_PG_job_folders)


    def unregister():
        del bpy.types.Scene.%s
        bpy.utils.unregister_class(KVE_PG_job_folders)


    def draw(layout, context):
        layout.label(text=%r)
        folder_setting(layout, context.scene.%s, "folder")
    """)


def folder_job_module(name: str) -> str:
    """The module of a job with a folder setting (FOLDER_JOB_MODULE), named `name`."""
    return FOLDER_JOB_MODULE % (name, FOLDERS, FOLDERS, body(name), FOLDERS)


def add_jobs(
    repository: Path, jobs: Sequence[tuple[str, str | None]], module: Callable[[str], str] | None = None
) -> None:
    """Adds jobs, each with its group or None, to the copy of the plugin in `repository`, as README.md's Adding a job
    says: each job's folder, named after it, its import, and its line in `JOBS`. The new lines go after the lines
    already in `JOBS`, in the order given. Each job's module is `module`'s, by the job's name, or else JOB_MODULE."""
    folder = repository / MODULE / "jobs"
    modules: list[str] = []
    lines: list[str] = []
    for name, group in jobs:
        module_name = name.lower().replace(" ", "_")
        (folder / module_name).mkdir()
        text = module(name) if module else JOB_MODULE % (name, body(name))
        (folder / module_name / "__init__.py").write_text(text, encoding="utf-8")
        modules.append(module_name)
        lines.append("    (%s, %r),\n" % (module_name, group))
    edit(folder / "__init__.py", "from . import ", "from . import %s, " % ", ".join(modules))
    edit(folder / "__init__.py", "\n]\n", "\n%s]\n" % "".join(lines))


def draw(owner: type[Menu | Panel]) -> list[Row]:
    """The rows that a menu or the panel draws."""
    layout = Layout()
    function: Draw = vars(owner)["draw"]
    function(SimpleNamespace(layout=layout), bpy.context)
    return layout.rows


def list_items(row: Row) -> list[Row]:
    """The rows that a list's UIList draws for the items of its collection, as Blender draws the list."""
    kind: type[UIList] = getattr(bpy.types, row.name)
    function: DrawItem = vars(kind)["draw_item"]
    layout, active = Layout(), str(row.given("active"))
    assert row.data is not None, "a list without the data of its collection"
    items: Iterable[bpy_struct] = getattr(row.data, row.text)
    for index, item in enumerate(items):
        function(SimpleNamespace(), bpy.context, layout, row.data, item, 0, row.data, active, index, 0)
    return layout.rows


def walk(rows: list[Row], section: str = "") -> Iterator[tuple[str, Row]]:
    """Each row drawn, through its rows, columns and sections, with the title of the outermost section that holds it, or
    "" outside any. A section's title is its header's first label."""
    for row in rows:
        yield section, row
        title = section or (row.header.rows[0].text if row.header and row.header.rows else "")
        yield from walk(row.body.rows if row.body else [], title)


class Pressed(Protocol):
    """An operator that the stubs don't know, run in an execution context, such as INVOKE_DEFAULT, with the properties
    of a button."""

    def __call__(
        self, execution_context: "OperatorContextItems" = ..., /, **properties: str | int
    ) -> "set[OperatorReturnItems]": ...


def pressed(
    button: Row, execution_context: "OperatorContextItems" = "EXEC_DEFAULT", **given: str
) -> "set[OperatorReturnItems]":
    """Runs the operator of a button, as a click does: with the properties the panel gave the button, and those that
    Blender gives it after the click, `given`, such as the folder picked in a folder picker. A click in a window runs it
    with INVOKE_DEFAULT."""
    category, name = button.name.split(".")
    operator: Pressed = getattr(getattr(bpy.ops, category), name)
    properties: dict[str, str | int] = {**vars(button.properties), **given}
    return operator(execution_context, **properties)


def operator_type(button: Row) -> type[Operator]:
    """The type of the operator of a button: `kve.copy_report` is `KVE_OT_copy_report`."""
    category, name = button.name.split(".")
    kind: type[Operator] = getattr(bpy.types, "%s_OT_%s" % (category.upper(), name))
    return kind


def copied(button: Row) -> str:
    """What a click of a report's Copy button puts on the clipboard. Without a window, Blender's clipboard stays empty
    (measured 2026-12-07 in Blender 5.3.0), and in a window it is the user's own. So the button's operator runs as
    `pressed` runs it, but with a window manager of the test's own: it holds the report the button names, and keeps
    what the operator puts on its clipboard."""
    idname = str(button.given("report_idname"))
    report: object = getattr(bpy.context.window_manager, idname)
    window_manager = SimpleNamespace(clipboard="", **{idname: report})
    execute: Execute = vars(operator_type(button))["execute"]
    operator = SimpleNamespace(report=lambda _kind, _text: None, **vars(button.properties))
    assert execute(operator, SimpleNamespace(window_manager=window_manager)) == {"FINISHED"}
    return str(window_manager.clipboard)


class Confirmation(TypedDict, total=False):
    """What a confirmation shows: the texts and options that an operator's `invoke` gives Blender's `invoke_confirm`,
    each typed as the stubs type it."""

    title: str
    message: str
    confirm_text: str
    icon: Literal["NONE", "WARNING", "QUESTION", "ERROR", "INFO"] | None
    text_ctxt: str | None
    translate: bool | None


def confirmation(button: Row) -> Confirmation:
    """What the confirmation that a click of a button opens shows, before the button's operator runs: the texts that its
    `invoke` gives Blender's `invoke_confirm`, by name. Without a window, a click from Python runs the operator's
    `execute` at once, and its `invoke` never (measured 2026-12-08 in Blender 5.3.0). So `invoke` runs as `copied` runs
    `execute`, with a window manager of the test's own, whose `invoke_confirm` keeps the texts and asks nothing. The
    context holds the scene too, where a job keeps its settings."""
    texts: Confirmation = {}
    waiting: set[OperatorReturnItems] = {"RUNNING_MODAL"}  # what the confirmation returns while it waits for a click

    def invoke_confirm(
        _operator: SimpleNamespace, _event: SimpleNamespace, **given: Unpack[Confirmation]
    ) -> "set[OperatorReturnItems]":
        texts.update(given)
        return waiting

    invoke: Invoke = vars(operator_type(button))["invoke"]
    window_manager = SimpleNamespace(invoke_confirm=invoke_confirm)
    context = SimpleNamespace(window_manager=window_manager, scene=bpy.context.scene)
    assert invoke(SimpleNamespace(**vars(button.properties)), context, SimpleNamespace()) == waiting
    return texts


def picker_opens_on(button: Row) -> str:
    """The folder that Blender's folder picker opens on after a click on a folder button: the `directory` that the
    button operator's `invoke` gives the picker, or "" for none, where Blender opens the picker itself. Where the picker
    then opens: `KVE_OT_pick_folder.invoke`, in `shared/folder.py`. Without a window, `invoke` never runs
    (`confirmation`), so it runs as `confirmation` runs it, with a window manager of the test's own, whose picker opens
    nothing."""
    opened: list[SimpleNamespace] = []
    invoke: Invoke = vars(operator_type(button))["invoke"]
    operator = SimpleNamespace(directory="", **vars(button.properties))
    context = SimpleNamespace(window_manager=SimpleNamespace(fileselect_add=opened.append), scene=bpy.context.scene)
    assert invoke(operator, context, SimpleNamespace()) == {"RUNNING_MODAL"}
    assert opened == [operator], "the click opened no picker"
    return str(operator.directory)


class Click:
    """A click on a job's run button in a window, as Blender runs the button's operator: its `invoke`, then its `modal`
    for each event that `send` sends it, or its `cancel` (`remove_handler`). Without a window, Blender runs the
    operator's `execute` at once, and its `invoke` never (`confirmation`). So these run as `confirmation` runs `invoke`,
    with stand-ins:

    - the window, whose `cursor` is the one Blender shows over it: DEFAULT, or the modal cursor the operator sets;
    - the window's one area, which counts the times the operator tagged it for redraw (`redraws`);
    - the window manager, which keeps the operator's timers (`timers`), and the operators of its modal handlers
      (`handlers`), to which Blender sends the window's events;
    - the operator, whose `execute` is the test's `run`.

    The operator's own `invoke`, `modal` and `cancel` are those of its type, or of a type it derives from, such as the
    plugin's `RunOperator`."""

    def __init__(self, button: Row, run: Run) -> None:
        kind = operator_type(button)
        self.modal: Invoke = inspect.getattr_static(kind, "modal")
        self.cancel: Cancel = inspect.getattr_static(kind, "cancel")
        self.cursor: WindowCursorItems = "DEFAULT"
        self.redraws = 0
        self.timers: list[SimpleNamespace] = []
        self.handlers: list[SimpleNamespace] = []
        area = SimpleNamespace(tag_redraw=self.tag_redraw)
        window = SimpleNamespace(
            cursor_modal_set=self.cursor_modal_set,
            cursor_modal_restore=self.cursor_modal_restore,
            screen=SimpleNamespace(areas=[area]),
        )
        window_manager = SimpleNamespace(
            modal_handler_add=self.handlers.append,
            event_timer_add=self.event_timer_add,
            event_timer_remove=self.timers.remove,
        )
        self.context = SimpleNamespace(window=window, window_manager=window_manager)
        self.operator: SimpleNamespace = SimpleNamespace(
            execute=lambda _context: run(self.operator), cancel=lambda context: self.cancel(self.operator, context)
        )
        invoke: Invoke = inspect.getattr_static(kind, "invoke")
        self.invoked = invoke(self.operator, self.context, SimpleNamespace(type="LEFTMOUSE"))

    def cursor_modal_set(self, cursor: "WindowCursorItems") -> None:
        self.cursor = cursor

    def cursor_modal_restore(self) -> None:
        self.cursor = "DEFAULT"

    def tag_redraw(self) -> None:
        self.redraws += 1

    def event_timer_add(self, time_step: float, *, window: SimpleNamespace) -> SimpleNamespace:
        """A timer, which sends the window an event each `time_step` seconds until it is removed."""
        timer = SimpleNamespace()
        self.timers.append(timer)
        return timer

    def send(self, event: "EventTypeItems") -> "set[OperatorReturnItems]":
        """Sends the operator an event of the window, such as TIMER, its timer's: what the operator's `modal`
        returns."""
        return self.modal(self.operator, self.context, SimpleNamespace(type=event))

    def remove_handler(self) -> None:
        """Removes the operator's modal handler before the run ends, as Blender does when a file loads then: Blender
        calls the operator's `cancel` (`RunOperator.cancel`)."""
        self.handlers.remove(self.operator)
        self.cancel(self.operator, self.context)


def forget() -> None:
    """Removes the plugin's modules, so that the next import loads them again."""
    for name in [name for name in sys.modules if name == MODULE or name.startswith(MODULE + ".")]:
        del sys.modules[name]


class PluginTestCase(unittest.TestCase):
    """Every test starts with an empty file, and the plugin of the checkout registered."""

    def setUp(self) -> None:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.before = registered()
        self.is_registered = False
        self.load(REPOSITORY)

    def load(self, repository: Path) -> None:
        """Imports the plugin from the folder that holds it, and registers it, as enabling it in Blender does. Blender's
        own way, a local repository added and the plugin enabled from it, wrote a file in the user's folder of
        extensions (measured 2026-12-07 in Blender 5.3.0)."""
        sys.path.insert(0, str(repository))
        self.addCleanup(sys.path.remove, str(repository))
        self.addCleanup(forget)
        self.plugin: Plugin = importlib.import_module(MODULE)
        self.jobs: Jobs = importlib.import_module(MODULE + ".jobs")
        self.register()
        self.addCleanup(self.unregister)

    def copy(self) -> Path:
        """A copy of the plugin, in a repository of its own, which a test may edit before or after `load_instead`."""
        repository = Path(tempfile.mkdtemp(prefix="kve_automation_test_"))
        self.addCleanup(shutil.rmtree, repository, ignore_errors=True)
        shutil.copytree(REPOSITORY / MODULE, repository / MODULE, ignore=shutil.ignore_patterns("__pycache__"))
        return repository

    def load_instead(self, repository: Path) -> None:
        """Unregisters the plugin, and loads it again from another repository."""
        self.unregister()
        forget()
        self.load(repository)

    def load_with_job(self, job: str, module: Callable[[str], str]) -> None:
        """Loads a copy of the plugin with a job added, whose module is `module`'s (`add_jobs`), and chooses it."""
        repository = self.copy()
        add_jobs(repository, [(job, None)], module)
        self.load_instead(repository)
        choose(job)

    def job_rows(self, job: str) -> list[Row]:
        """The rows of the body of a job of `add_jobs`, after the dropdown and the body's label."""
        rows = draw(self.added(Panel)[0])
        self.assertEqual(rows[1], Row("label", "", body(job)))
        return rows[2:]

    def register(self) -> None:
        self.plugin.register()
        self.is_registered = True

    def unregister(self) -> None:
        if self.is_registered:
            self.is_registered = False
            self.plugin.unregister()

    def chosen(self) -> str:
        """The name of the job that the panel shows."""
        window_manager = bpy.context.window_manager
        assert window_manager
        return self.plugin.chosen_job(window_manager).NAME

    def added[T: bpy_struct](self, kind: type[T]) -> list[type[T]]:
        """The types of a kind, such as Menu, that the plugin registered."""
        found: list[object] = [
            getattr(bpy.types, name) for name in sorted(registered() - self.before) if "." not in name
        ]
        return [k for k in found if isinstance(k, type) and issubclass(k, kind)]

    def dropdown(self, menu: str = "KVE_MT_jobs") -> Rows:
        """What the dropdown shows, or its submenu `menu`."""
        kind: type[Menu] = getattr(bpy.types, menu)
        rows: Rows = []
        for row in draw(kind):
            if row.kind == "menu":
                rows.append((row.text, self.dropdown(row.name)))
            else:
                self.assertEqual((row.kind, row.name), ("operator", ".".join(CHOOSE_JOB)))
                rows.append((row.text, str(row.given("job"))))
        return rows
