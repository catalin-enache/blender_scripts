"""What a job tells the person who runs it: its report, which the panel shows under the job's button until the next
run or until Clear Report clears it, and a popup when a run stops."""

from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Protocol, cast

import bpy
from bpy.props import BoolProperty, CollectionProperty, IntProperty, PointerProperty, StringProperty
from bpy.types import (
    Context,
    Operator,
    PropertyGroup,
    UILayout,
    UIList,
    UIPopupMenu,
    WindowManager,
    bpy_prop_collection_idprop,
)

from .data import must
from .layout import labels, section

if TYPE_CHECKING:
    from bpy.stub_internal.rna_enums import OperatorReturnItems


class KVE_PG_report_line(PropertyGroup):
    """A line of a report: its `name`."""


class KVE_PG_report(PropertyGroup):
    """A job's report, as the panel shows it. The window manager keeps it, and Blender doesn't save that in the .blend:
    a file opened with its UI starts without a report, and one opened with Load UI off keeps the report of the file
    left (both measured 2026-12-07 in Blender 5.3.0)."""

    if TYPE_CHECKING:
        result: str
        stopped: bool
        warnings: bpy_prop_collection_idprop[KVE_PG_report_line]
        active_warning: int
        details: bpy_prop_collection_idprop[KVE_PG_report_line]
    else:
        result: StringProperty(name="Result", description="What the last run did, or why it stopped")
        stopped: BoolProperty(name="Stopped", description="Whether the last run stopped")
        warnings: CollectionProperty(
            type=KVE_PG_report_line, name="Warnings", description="What the last run could only do roughly"
        )
        active_warning: IntProperty(
            name="Warning", description="The warning whose whole text shows under the list", min=0
        )
        details: CollectionProperty(type=KVE_PG_report_line, name="Details", description="What the last run did")

    def text(self) -> str:
        """The whole report, as Copy puts it on the clipboard: the result line, the details, then the warnings."""
        lines = [self.result]
        if self.details:
            lines += ["", *(line.name for line in self.details)]
        if self.warnings:
            lines += ["", "WARNINGS", *("  - " + warning.name for warning in self.warnings)]
        return "\n".join(lines) + "\n"

    def write(
        self, result: str, lines: Sequence[str] = (), warnings: Sequence[str] = (), *, stopped: bool = False
    ) -> None:
        """Writes the report: its result line, or "" for none, its details and its warnings, the first selected."""
        self.result, self.stopped, self.active_warning = result, stopped, 0
        for rows, texts in ((self.details, lines), (self.warnings, warnings)):
            rows.clear()
            for line in texts:
                rows.add().name = line


def kept(window_manager: WindowManager, idname: str) -> KVE_PG_report:
    """The report that the window manager's property `idname` keeps."""
    report: KVE_PG_report = getattr(window_manager, idname)
    return report


class KVE_UL_report_warnings(UIList):
    """The warnings of a report, each on a line with an icon. Blender cuts a long one short, so the panel shows the
    selected one whole under the list."""

    def draw_item(
        self,
        context: Context | None,
        layout: UILayout | None,
        data: KVE_PG_report | None,
        item: KVE_PG_report_line | None,
        icon: int | None,
        active_data: KVE_PG_report | None,
        active_property: str | None,
        index: int | None,
        flt_flag: int | None,
    ) -> None:
        must(layout).label(text=must(item).name, icon="ERROR", translate=False)


class ReportButton(Protocol):
    """The properties of a button that runs `KVE_OT_copy_report` or `KVE_OT_clear_report`."""

    report_idname: str


class KVE_OT_copy_report(Operator):
    """Copy the whole report to the clipboard: the result line, the details, then the warnings"""

    bl_idname = "kve.copy_report"
    bl_label = "Copy Report"
    # Out of the search of operators, as KVE_OT_choose_job is: it copies the report that its button names
    bl_options = {"INTERNAL"}

    if TYPE_CHECKING:
        report_idname: str
    else:
        report_idname: StringProperty(
            name="Report", description="The name of the window manager's property that keeps the report"
        )

    def execute(self, context: Context | None) -> "set[OperatorReturnItems]":
        window_manager = must(must(context).window_manager)
        window_manager.clipboard = kept(window_manager, self.report_idname).text()
        self.report({"INFO"}, "Copied the report to the clipboard")
        return {"FINISHED"}


class KVE_OT_clear_report(Operator):
    """Clear the report from the panel: the result line, the warnings and the details"""

    bl_idname = "kve.clear_report"
    bl_label = "Clear Report"
    # Out of the search of operators, as KVE_OT_copy_report is. Without UNDO: Edit > Undo leaves the window manager,
    # which keeps the report, as it is. So Undo can't bring a cleared report back, and an Undo step of the click would
    # change nothing. The click says nothing in the status bar, where the run's own line goes by itself about 5 s after
    # the run (measured 2026-12-08 in Blender 5.3.0, the status bar in a window)
    bl_options = {"INTERNAL"}

    if TYPE_CHECKING:
        report_idname: str
    else:
        report_idname: StringProperty(
            name="Report", description="The name of the window manager's property that keeps the report"
        )

    def execute(self, context: Context | None) -> "set[OperatorReturnItems]":
        kept(must(must(context).window_manager), self.report_idname).write("")
        return {"FINISHED"}


# What the plugin registers for every job's report, before the jobs
CLASSES: list[type[PropertyGroup | UIList | Operator]] = [
    KVE_PG_report_line,
    KVE_PG_report,
    KVE_UL_report_warnings,
    KVE_OT_copy_report,
    KVE_OT_clear_report,
]


@dataclass
class Report:
    """A job's report. A run writes its lines and its warnings, each printed too, after the job's name. When the run
    ends, the window manager's property `idname` keeps them, and the panel shows them (`finish`, `stop`, `draw`)."""

    name: str
    idname: str
    lines: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    def register(self) -> None:
        """Adds the window manager's property that keeps the report."""
        setattr(WindowManager, self.idname, PointerProperty(type=KVE_PG_report))

    def unregister(self) -> None:
        delattr(WindowManager, self.idname)

    def shown(self, window_manager: WindowManager) -> KVE_PG_report:
        """The report as the panel shows it."""
        return kept(window_manager, self.idname)

    def start(self, window_manager: WindowManager) -> None:
        """Starts the report of a run, empty. The panel shows no report until the run ends."""
        self.lines.clear()
        self.warnings.clear()
        self.shown(window_manager).write("")

    def add(self, text: str = "") -> None:
        print(f"[{self.name}]", text)
        self.lines.append(text)

    def warn(self, text: str) -> None:
        if text not in self.warnings:
            print(f"[{self.name}] WARNING:", text)
            self.warnings.append(text)

    def finish(self, window_manager: WindowManager, made: str) -> None:
        """Shows the report of a run that made `made`: a result line that counts the warnings, the warnings, then the
        lines, as details."""
        count = len(self.warnings)
        counted = "no warnings" if not count else "1 warning" if count == 1 else "%d warnings" % count
        self.shown(window_manager).write("Done: %s, %s" % (made, counted), self.lines, self.warnings)

    def stop(self, window_manager: WindowManager, problem: str) -> None:
        """Says why a run stopped, in a popup and in the panel, and prints it. The panel shows only why, as the run
        undid what it did."""
        print(f"[{self.name}] STOPPED:", problem)
        show_message(f"{self.name} stopped", problem.split("\n"))
        self.shown(window_manager).write("Stopped: " + problem, stopped=True)

    def tell(self, operator: Operator, window_manager: WindowManager) -> "set[OperatorReturnItems]":
        """Puts the result line in the status bar, as the report of the operator that ran the job. Returns what that
        operator returns: CANCELLED after a stop, or else FINISHED. A stop's line is a warning, which a window shows in
        the status bar only, beside the popup of `stop`. An error would make the operator raise when Python runs it
        (both measured 2026-12-07 in Blender 5.3.0)."""
        shown = self.shown(window_manager)
        operator.report({"WARNING"} if shown.stopped else {"INFO"}, shown.result.replace("\n", " "))
        return {"CANCELLED"} if shown.stopped else {"FINISHED"}

    def draw(self, layout: UILayout, window_manager: WindowManager) -> None:
        """The report of the last run, in a column, or nothing before the first run or after a clear: its result line,
        the warnings in a list that scrolls with the selected one's whole text under it, the details in a section that
        starts closed, and the buttons Copy Report and Clear Report on a row. No box holds it: in the sidebar at its
        usual width, 280 px, a box's margins cut 3 or 4 characters from each line of `labels` that has an icon
        (measured 2026-12-07 in Blender 5.3.0, in a window)."""
        shown = self.shown(window_manager)
        if not shown.result:
            return
        column = layout.column()
        labels(column, shown.result, "CANCEL" if shown.stopped else "CHECKMARK")
        warnings = shown.warnings
        if warnings:
            # a row for each warning, up to 5, the default of `maxrows`
            rows = min(len(warnings), 5)
            column.template_list(
                KVE_UL_report_warnings.__name__, self.idname, shown, "warnings", shown, "active_warning", rows=rows
            )
            if shown.active_warning < len(warnings):
                labels(column, warnings[shown.active_warning].name, "NONE")
        if shown.details:
            _, body = section(column, self.idname + "_details", "Details", closed=True)
            if body:
                for line in shown.details:
                    labels(body, line.name, "NONE")
        buttons = column.row()
        copy = buttons.operator(KVE_OT_copy_report.bl_idname, text="Copy Report", icon="COPYDOWN")
        cast(ReportButton, copy).report_idname = self.idname
        clear = buttons.operator(KVE_OT_clear_report.bl_idname, text="Clear Report", icon="X")
        cast(ReportButton, clear).report_idname = self.idname


def show_message(title: str, lines: list[str]) -> None:
    """A popup with the error icon, its title and a label for each line. The lines show as they are, untranslated, as
    they may hold names. Without a window, nothing."""
    if bpy.app.background:
        return

    def draw(self: UIPopupMenu, _context: Context) -> None:
        for line in lines:
            must(self.layout).label(text=line, translate=False)

    must(bpy.context.window_manager).popup_menu(draw, title=title, icon="ERROR")
