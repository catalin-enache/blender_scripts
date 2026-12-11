"""KVE Automation, a plugin for Blender: a tab in the 3D viewport's sidebar. A dropdown at the top of its panel chooses
a job, and the panel shows the chosen job's body under it.

The jobs, and the groups that list them, are in `jobs/__init__.py`: adding a job changes nothing here.
"""

import sys

# Reload Scripts reloads this module, but not the plugin's other modules: an edit of a job didn't show (measured
# 2026-12-07 in Blender 5.3.0, in a window). So when this module runs again, it forgets the plugin's other modules, and
# the imports below load them again from their files. `bpy` already imported tells that it runs again, as Cycles tells
# it (`addons_core/cycles/__init__.py`). Reload Scripts unregisters the plugin before it reloads this module
# (`load_scripts` in `bpy/utils/__init__.py`), so nothing registered still uses the modules forgotten. Both read
# 2026-12-07 in Blender 5.3.0
if "bpy" in locals():
    for name in [name for name in sys.modules if name.startswith(__name__ + ".")]:
        del sys.modules[name]

from typing import TYPE_CHECKING, Protocol, cast

import bpy
from bpy.props import StringProperty
from bpy.types import Context, Menu, Operator, Panel, PropertyGroup, UILayout, UIList, WindowManager

from .jobs import JOBS, Job
from .shared import folder, report, resets

if TYPE_CHECKING:
    from bpy.stub_internal.rna_enums import OperatorReturnItems

# The window manager's property that holds the name of the chosen job, `ChosenJob.kve_job`. Blender doesn't save it in
# the .blend: a file opened with Load UI on, even one saved after a choice, shows the first job again (measured
# 2026-12-07 in Blender 5.3.0)
CHOSEN = "kve_job"


class ChosenJob(Protocol):
    """The window manager, with the plugin's property, which the stubs don't know."""

    kve_job: str


class JobButton(Protocol):
    """The properties of a button that runs `KVE_OT_choose_job`."""

    job: str


# Each job, by its name
BY_NAME = {job.NAME: job for job, _ in JOBS}


def chosen_job(window_manager: WindowManager) -> Job:
    """The job that the dropdown shows: the one chosen last, or else the first."""
    return BY_NAME.get(cast(ChosenJob, window_manager).kve_job, JOBS[0][0])


class KVE_OT_choose_job(Operator):
    """Show this job in the panel"""

    bl_idname = "kve.choose_job"
    bl_label = "Choose Job"
    # Blender's API docs say that INTERNAL leaves the operator out of the search of operators. The search of the
    # dropdown still finds its rows, and runs the one picked with its job (measured 2026-12-07 in Blender 5.3.0)
    bl_options = {"INTERNAL"}

    if TYPE_CHECKING:
        job: str
    else:
        job: StringProperty(name="Job", description="The name of the job to show")

    def execute(self, context: Context | None) -> "set[OperatorReturnItems]":
        if self.job not in BY_NAME:
            self.report({"ERROR"}, 'There is no job called "%s", so the panel shows the same job' % self.job)
            return {"CANCELLED"}
        if context and context.window_manager:
            cast(ChosenJob, context.window_manager).kve_job = self.job
        return {"FINISHED"}


# Each group's name, once, in the order of the jobs
GROUPS = list(dict.fromkeys(group for _, group in JOBS if group))


def menu_name(group: str | None) -> str:
    """The name of the dropdown's menu (no group), or of a group's submenu, from the group's place in GROUPS."""
    return "KVE_MT_jobs" if group is None else "KVE_MT_jobs_%d" % GROUPS.index(group)


def draw_jobs(layout: UILayout, group: str | None) -> None:
    """Draws the rows of a menu of jobs: each job of the group, and in the dropdown (no group), each group's submenu,
    at the place of the group's first job."""
    drawn: set[str] = set()
    for job, job_group in JOBS:
        if job_group == group:
            button = cast(JobButton, layout.operator(KVE_OT_choose_job.bl_idname, text=job.NAME, translate=False))
            button.job = job.NAME
        elif group is None and job_group is not None and job_group not in drawn:
            drawn.add(job_group)
            layout.menu(menu_name(job_group), text=job_group, translate=False)


# The dropdown is a menu, which a button of the panel opens. What was measured on 2026-12-07 in Blender 5.3.0, in a
# window, with the menu opened from that button:
# - With SEARCH_ON_KEY_PRESS, a letter typed in an open menu opens Blender's menu search, with that letter in it. The
#   search finds the jobs of the submenus, as "<group> > <job>", and the dropdown's own jobs after the dropdown's
#   label, as "Jobs > Collection Bake". Return runs the row picked.
# - Without SEARCH_ON_KEY_PRESS, a typed letter chose at once the job whose name has that letter underlined.
# - A heading (`layout.label`) for a group looks like a section of the dropdown. But the search shows the group's jobs
#   without it, as "Jobs > <job>". So a group is a submenu.
# - One menu class for every group, with the group passed by `layout.context_string_set`, opened each submenu right.
#   But the search drew the class once, without the group. So each group has a menu class of its own.


def jobs_menu(group: str | None) -> type[Menu]:
    """The dropdown's menu (no group), or a group's submenu."""

    class JobsMenu(Menu):
        """Choose a job. Type to search the jobs"""

        bl_idname = menu_name(group)
        bl_label = group or "Jobs"
        bl_options = {"SEARCH_ON_KEY_PRESS"}

        def draw(self, context: Context | None) -> None:
            if self.layout:
                draw_jobs(self.layout, group)

    return JobsMenu


# The panel keeps its header. Without it (HIDE_HEADER), the dropdown is at the very top of the tab, but the panel has
# no background over the 3D view (measured 2026-12-07 in Blender 5.3.0)
class KVE_PT_jobs(Panel):
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "KVE Automation"
    bl_label = "KVE Automation"

    def draw(self, context: Context | None) -> None:
        if not (self.layout and context and context.window_manager):
            return
        job = chosen_job(context.window_manager)
        # The dropdown: a button that opens the menu of the jobs, and shows the chosen one. It fills the panel's width,
        # and a narrow sidebar cuts the name short, as "Collection B..." (measured 2026-12-07 in Blender 5.3.0)
        self.layout.menu(menu_name(None), text=job.NAME, translate=False)
        job.draw(self.layout, context)


CLASSES: list[type[PropertyGroup | UIList | Operator | Menu | Panel]] = [
    *report.CLASSES,
    *resets.CLASSES,
    *folder.CLASSES,
    KVE_OT_choose_job,
    *(jobs_menu(group) for group in [None, *GROUPS]),
    KVE_PT_jobs,
]


def register() -> None:
    for cls in CLASSES:
        bpy.utils.register_class(cls)
    setattr(WindowManager, CHOSEN, StringProperty(name="Job", description="The name of the job the panel shows"))
    for job, _ in JOBS:
        job.register()


def unregister() -> None:
    for job, _ in reversed(JOBS):
        job.unregister()
    delattr(WindowManager, CHOSEN)
    for cls in reversed(CLASSES):
        bpy.utils.unregister_class(cls)
