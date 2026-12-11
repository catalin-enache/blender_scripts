"""Tests of the plugin KVE Automation: registering it, its dropdown of jobs and their groups, the panel, choosing a job,
adding one, reloading the plugin and its zip, and the resets, the run button and the folder setting that it shares with
every job. Run them with run_tests.py, in the top folder of the repository."""

import importlib
import shutil
import sys
import tempfile
import tomllib
import warnings
import zipfile
from pathlib import Path
from types import SimpleNamespace
from typing import TYPE_CHECKING, Protocol, cast

import bpy
from bpy.types import BoolProperty, Menu, Operator, Panel, PropertyGroup, bpy_prop_collection_idprop

from plugin_test_case import (
    FOLDERS,
    MODULE,
    PICK_FOLDER,
    PICK_FOLDER_TYPE,
    REPOSITORY,
    RESET,
    RESET_ALL,
    RESET_ALL_TYPE,
    RESET_TYPE,
    RUNS,
    SETTINGS,
    Click,
    Described,
    PluginTestCase,
    Row,
    add_jobs,
    body,
    build_script,
    choose,
    confirmation,
    draw,
    edit,
    folder_job_module,
    must,
    picker_opens_on,
    pressed,
    registered,
    run_job_module,
    settings_job_module,
    walk,
)

if TYPE_CHECKING:
    from bpy.ops import _BPyOpsSubModOp  # the stubs' type of an operator of `bpy.ops`, which Blender doesn't name
    from bpy.stub_internal.rna_enums import OperatorReturnItems

# The jobs that the tests of the dropdown add after the plugin's own, each with its group or None: the plugin's one job
# has no group. Two groups tell a group's submenu from another's. Job D, of no group, comes between Group A's jobs, so
# Group A's submenu shows before Job D only when the dropdown draws it at the place of the group's first job
GROUPED_JOBS = [("Job A", "Group A"), ("Job D", None), ("Job B", "Group A"), ("Job C", "Group B")]


class PluginTest(PluginTestCase):
    def test_unregister_leaves_nothing_registered(self) -> None:
        self.assertEqual(len(self.added(Panel)), 1, "the plugin registered no panel")
        self.assertIn("WindowManager.kve_job", registered() - self.before)
        self.unregister()
        self.assertEqual(registered() ^ self.before, set())
        # what an earlier test left would be in `before` too: the plugin's names all have "kve"
        self.assertEqual({name for name in registered() if "kve" in name.lower()}, set())
        # nor a handler of the plugin's, such as a job's that watches the scene
        handlers = [
            handler for handler in bpy.app.handlers.depsgraph_update_post if handler.__module__.startswith(MODULE)
        ]
        self.assertEqual(handlers, [])

    def test_the_tab_is_in_the_3d_viewports_sidebar(self) -> None:
        self.assertEqual(
            [(p.bl_space_type, p.bl_region_type, p.bl_category) for p in self.added(Panel)],
            [("VIEW_3D", "UI", "KVE Automation")],
        )

    def test_every_job_has_a_name_of_its_own_and_no_group_or_a_named_one(self) -> None:
        names = [job.NAME for job, _ in self.jobs.JOBS]
        self.assertTrue(names and all(names), names)
        self.assertEqual(len(set(names)), len(names), names)
        self.assertEqual([group for _, group in self.jobs.JOBS if group is not None and not group.strip()], [])

    def test_reload_scripts_shows_an_edit_of_a_job(self) -> None:
        repository = self.copy()
        self.load_instead(repository)
        # the job's name, which its module of settings holds
        edit(repository / MODULE / "jobs" / "collection_bake" / "settings.py", '"Collection Bake"', '"Edited Bake"')
        # what Reload Scripts does to an enabled plugin (`bpy.utils.load_scripts`). Its operator does nothing without a
        # window (measured 2026-12-07 in Blender 5.3.0)
        self.unregister()
        importlib.reload(sys.modules[MODULE])
        self.register()
        choose("Edited Bake")
        self.assertEqual(self.chosen(), "Edited Bake")

    def test_the_manifest_says_that_the_plugin_writes_files_and_the_clipboard(self) -> None:
        # Blender shows the permissions as the plugin installs: Collection Bake saves its textures, and a report's Copy
        # button puts the report on the clipboard
        with (REPOSITORY / MODULE / "blender_manifest.toml").open("rb") as file:
            manifest: dict[str, object] = tomllib.load(file)
        permissions = manifest.get("permissions")
        assert isinstance(permissions, dict), permissions
        self.assertEqual(list(permissions), ["files", "clipboard"])

    def test_the_build_script_makes_a_zip_of_the_plugins_code_and_its_license_and_keeps_only_it(self) -> None:
        repository = self.copy()
        plugin = repository / MODULE
        left_out = [
            ".DS_Store",
            "jobs/.DS_Store",
            "old.zip",
            "scene.blend1",
            "__pycache__/x.pyc",
            "README.md",
            "tests/test_x.py",
            "jobs/collection_bake/README.md",
            "pictures/x.png",
            "jobs/collection_bake/pictures/x.png",
            "jobs/collection_bake/tests/test_x.py",
            "jobs/collection_bake/examples/x.py",
        ]
        for name in left_out:
            path = plugin / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("x", encoding="utf-8")
        # the plugin's code: its manifest, and its Python modules outside the folders of tests and examples
        code = sorted(
            path.relative_to(plugin).as_posix()
            for path in plugin.rglob("*")
            if path.name == "blender_manifest.toml"
            or (path.suffix == ".py" and not {"tests", "examples"} & set(path.relative_to(plugin).parts))
        )
        dist = repository / "dist"
        dist.mkdir()
        (dist / "kve_automation-0.0.1.zip").write_text("x", encoding="utf-8")  # an earlier build
        # Blender's build, which writes nothing in the user's folders (measured 2026-12-07 in Blender 5.3.0)
        built = build_script().build(Path(bpy.app.binary_path), plugin, dist)
        with (plugin / "blender_manifest.toml").open("rb") as file:
            manifest: dict[str, object] = tomllib.load(file)
        version = manifest["version"]
        self.assertEqual(list(dist.iterdir()), [dist / ("kve_automation-%s.zip" % version)])
        notice = (REPOSITORY.parent / "LICENSE").read_bytes()
        self.assertTrue(notice.startswith(b"MIT License"))
        with zipfile.ZipFile(built) as zip_file:
            self.assertEqual(sorted(zip_file.namelist()), sorted([*code, "LICENSE"]))
            self.assertEqual(zip_file.read("LICENSE"), notice)

    def test_a_plugin_that_blender_refuses_stops_the_build_with_blenders_reason_and_no_zip(self) -> None:
        repository = self.copy()
        edit(repository / MODULE / "blender_manifest.toml", 'id = "kve_automation"', 'id = "kve-automation"')
        script = build_script()
        with self.assertRaisesRegex(script.CannotBuild, 'key "id" invalid: Not a valid Python identifier'):
            script.build(Path(bpy.app.binary_path), repository / MODULE, repository / "dist")
        self.assertEqual(list(repository.rglob("*.zip")), [])


class DropdownTest(PluginTestCase):
    """The dropdown of jobs, its groups and their submenus, on a copy of the plugin with GROUPED_JOBS added."""

    def setUp(self) -> None:
        super().setUp()
        repository = self.copy()
        add_jobs(repository, GROUPED_JOBS)
        self.load_instead(repository)

    def test_the_dropdown_shows_each_groups_submenu_with_its_jobs_at_the_place_of_its_first_job(self) -> None:
        self.assertEqual(
            self.dropdown(),
            [
                ("Collection Bake", "Collection Bake"),
                ("Group A", [("Job A", "Job A"), ("Job B", "Job B")]),
                ("Job D", "Job D"),
                ("Group B", [("Job C", "Job C")]),
            ],
        )

    def test_the_dropdown_shows_the_jobs_and_groups_names_untranslated(self) -> None:
        # they are names, which Blender would show in the language of its interface. The dropdown's own menu draws a
        # row for each group, besides the panel's button that opens it
        rows = [draw(self.added(Panel)[0])[0], *(row for menu in self.dropdown_menus() for row in draw(menu))]
        self.assertEqual([(row.kind, row.text) for row in rows if row.translate], [])
        self.assertLessEqual({"Group A", "Group B"}, {row.text for row in rows if row.kind == "menu"})
        self.assertIn("operator", {row.kind for row in rows})

    def test_the_panel_shows_the_dropdown_with_the_chosen_job_then_its_body(self) -> None:
        panel = self.added(Panel)[0]
        self.assertEqual(draw(panel)[0], Row("menu", "KVE_MT_jobs", "Collection Bake"))
        choose("Job B")
        self.assertEqual(draw(panel), [Row("menu", "KVE_MT_jobs", "Job B"), Row("label", "", body("Job B"))])

    def dropdown_menus(self) -> list[type[Menu]]:
        """The dropdown's menu, and a submenu for each group. A job may register menus of its own besides."""
        return [menu for menu in self.added(Menu) if menu.bl_idname.startswith("KVE_MT_jobs")]

    def test_typing_in_every_menu_of_the_dropdown_searches_it(self) -> None:
        menus = self.dropdown_menus()
        self.assertEqual(len(menus), 1 + len({group for _, group in self.jobs.JOBS if group}))
        for menu in menus:
            self.assertEqual(menu.bl_options, {"SEARCH_ON_KEY_PRESS"}, menu.bl_label)

    def test_choosing_a_job_shows_it_in_the_panel(self) -> None:
        self.assertEqual(self.chosen(), "Collection Bake", "the first, before a choice")
        for job, _ in reversed(self.jobs.JOBS):
            self.assertEqual(choose(job.NAME), {"FINISHED"})
            self.assertEqual(self.chosen(), job.NAME)

    def test_choosing_a_job_that_isnt_in_the_list_says_so_and_changes_nothing(self) -> None:
        last = self.jobs.JOBS[-1][0].NAME
        choose(last)
        # an operator's error, without a window, is Python's error (measured 2026-12-07 in Blender 5.3.0)
        with self.assertRaisesRegex(RuntimeError, 'There is no job called "Old Job"'):
            choose("Old Job")
        self.assertEqual(self.chosen(), last)

    def test_a_job_added_in_a_new_group_shows_in_its_submenu_and_unregisters(self) -> None:
        before = self.dropdown()
        repository = self.copy()
        add_jobs(repository, [*GROUPED_JOBS, ("New Job", "New Group")])
        self.load_instead(repository)
        self.assertEqual(self.dropdown(), [*before, ("New Group", [("New Job", "New Job")])])
        self.unregister()
        self.assertEqual(registered() ^ self.before, set())


SETTINGS_JOB = "Job Settings"  # the job of SETTINGS_JOB_MODULE that the tests of the resets add
# What ends a setting's row while the setting is at its default, as a label shows it: an empty place, as wide as the
# reset dot. Its kind, its icon and its text
EMPTY_END = ("label", "BLANK1", "")
NAMES = ["box", "size", "half", "ticks", "table"]  # the settings of SETTINGS_JOB


class JobSettings(Protocol):
    """The settings of SETTINGS_JOB, which the stubs don't know: a box, a number, a number whose default is half the
    first's, a list with the row "A" by default and a table, as the shared resets see them."""

    box: bool
    size: int
    half: float
    # strings: Blender's class takes no subscript as Python runs the class
    ticks: "bpy_prop_collection_idprop[PropertyGroup]"
    table: "bpy_prop_collection_idprop[PropertyGroup]"

    def is_property_set(self, name: str) -> bool: ...

    def row_names(self, name: str) -> list[str]: ...

    def fill_default_rows(self, name: str) -> None: ...


class ResetsTest(PluginTestCase):
    """The reset dot at the end of a setting's row, and the button Reset All Settings, which the plugin shares with every
    job, on a copy of the plugin with a job of settings added (SETTINGS_JOB_MODULE). A job gives what is its own: Half's
    default, which depends on Size, and the default rows of Ticks."""

    def setUp(self) -> None:
        super().setUp()
        self.load_with_job(SETTINGS_JOB, settings_job_module)

    def group(self) -> JobSettings:
        group: JobSettings = getattr(bpy.context.scene, SETTINGS)
        return group

    def drawn(self) -> list[Row]:
        """The rows of the job's body, after the dropdown and its label."""
        return self.job_rows(SETTINGS_JOB)

    def ends(self) -> dict[str, Row]:
        """What ends each row of the job's body, by the setting whose row it is, or "" for the row of no setting: the
        reset dot, or an empty place as wide. It is in a column of its own, 0.8 of the interface's unit wide, 16 px of
        20, which the row's cells touch."""
        found: dict[str, Row] = {}
        for row in self.drawn():
            cells = row.body.rows if row.body else []
            if row.kind == "layout" and cells[-1].kind == "layout":
                end, first = cells[-1], cells[0]
                self.assertEqual(must(end.body).ui_units_x, 0.8)
                found[first.name if first.kind == "prop" else first.text] = must(end.body).rows[0]
        return found

    def dots(self) -> set[str]:
        """The settings whose row ends with their reset dot, a flat button: its icon alone. Every other row ends with an
        empty place as wide, so that nothing moves as a dot comes or goes."""
        ends = self.ends()
        self.assertEqual(sorted(ends), sorted([*NAMES, ""]))
        dots = {name for name, end in ends.items() if end.kind == "operator"}
        for name, end in ends.items():
            if name in dots:
                shown = (end.name, end.icon, end.emboss, end.given("settings"), end.given("setting"))
                self.assertEqual(shown, (RESET, "DECORATE", False, SETTINGS, name))
            else:
                self.assertEqual((end.kind, end.icon, end.text), EMPTY_END, name)
        return dots

    def reset_all(self) -> Row:
        """The button Reset All Settings, under the settings."""
        return next(row for _, row in walk(self.drawn()) if row.name == RESET_ALL)

    def test_a_setting_that_differs_from_its_default_ends_its_row_with_a_reset_dot(self) -> None:
        # a setting set back to its default by hand shows no dot, though Blender then holds it as set. A default that
        # depends on another setting moves with it
        group = self.group()
        self.assertEqual(self.dots(), set())
        group.box = False
        self.assertEqual(self.dots(), {"box"})
        group.box = True
        self.assertEqual(self.dots(), set())
        group.size = 6
        self.assertEqual(self.dots(), {"size", "half"})
        group.half = 3.0
        self.assertEqual(self.dots(), {"size"})
        group.size, group.half = 4, 2.0
        # a list holds its default rows until it changes. It differs by its rows, a table by having any
        self.assertEqual((group.row_names("ticks"), group.is_property_set("ticks")), (["A"], False))
        group.fill_default_rows("ticks")
        self.assertEqual((group.row_names("ticks"), self.dots()), (["A"], set()))
        group.ticks.add().name = "B"
        self.assertEqual(self.dots(), {"ticks"})
        group.ticks.remove(1)
        self.assertEqual(self.dots(), set())
        group.ticks.clear()
        self.assertEqual(self.dots(), {"ticks"})
        group.ticks.add().name = "A"
        group.table.add()
        self.assertEqual(self.dots(), {"table"})
        group.table.remove(0)
        self.assertEqual(self.dots(), set())

    def test_a_click_on_a_reset_dot_sets_the_default_back(self) -> None:
        # as Blender's Reset to Default Value does. A list gets its default rows back, and a table none
        operator: type[Operator] = getattr(bpy.types, RESET_TYPE)
        self.assertIn("UNDO", operator.bl_options)  # Edit > Undo takes a click back
        for name, label in (("box", "Box"), ("ticks", "Ticks")):  # the dot's tooltip says what a click does
            tooltip = cast(Described, operator).description(
                bpy.context, SimpleNamespace(settings=SETTINGS, setting=name)
            )
            self.assertEqual(tooltip, "Set %s back to its default" % label)
        group = self.group()
        group.box, group.size, group.half = False, 6, 1.0
        group.fill_default_rows("ticks")
        group.ticks.add().name = "B"
        group.table.add()
        self.assertEqual(self.dots(), set(NAMES))
        for name in ("box", "half", "ticks", "table"):
            self.assertEqual(pressed(self.ends()[name]), {"FINISHED"}, name)
        self.assertEqual((group.box, group.size, group.half), (True, 6, 3.0))
        self.assertEqual(
            (group.row_names("ticks"), group.is_property_set("ticks"), len(group.table)), (["A"], False, 0)
        )
        self.assertEqual(self.dots(), {"size"})
        pressed(self.ends()["size"])
        self.assertEqual((group.size, self.dots()), (4, {"half"}), "Half's default moved back with Size")

    def test_reset_all_settings_sets_every_setting_back_after_asking(self) -> None:
        # greyed out while every setting is at its default. A click asks first, as it undoes many choices at once, and
        # Edit > Undo takes it back. A setting whose default depends on another goes back after that one
        operator: type[Operator] = getattr(bpy.types, RESET_ALL_TYPE)
        button = self.reset_all()
        self.assertEqual(
            (button.kind, button.text, button.icon, button.given("settings"), operator.bl_label),
            ("operator", "", "LOOP_BACK", SETTINGS, "Reset All Settings"),
        )
        self.assertIn("UNDO", operator.bl_options)
        self.assertFalse(button.enabled)
        group = self.group()
        group.box, group.size, group.half = False, 6, 1.0
        group.table.add()
        self.assertTrue(self.reset_all().enabled)
        texts = confirmation(self.reset_all())
        self.assertEqual(self.dots(), {"box", "size", "half", "table"}, "the click asks before it changes anything")
        self.assertEqual(
            texts,
            {
                "title": "Reset All Settings?",
                "message": "Every setting of Job Settings goes back to its default, the lists and tables too. Edit > "
                "Undo takes it back.",
                "confirm_text": "Reset All",
            },
        )
        self.assertEqual(pressed(self.reset_all()), {"FINISHED"})  # as the confirmation's button does
        self.assertEqual((group.box, group.size, group.half, len(group.table)), (True, 4, 2.0, 0))
        self.assertEqual(self.dots(), set())
        self.assertFalse(self.reset_all().enabled)


RUN_JOB = "Job Run"  # the job of RUN_JOB_MODULE that the tests of the run button add
# Its run button as it shows while the job doesn't run: its text, its icon, whether it is enabled, and whether its text
# shows translated. Its text is the job's, which may hold names
IDLE = ("Run Job", "PLAY", True, False)
# and as it shows from a click until Blender's turn after the job's end: its text is the interface's
BUSY = ("Busy…", "PLAY", False, True)


class RunButtonTest(PluginTestCase):
    """A job's run button, which the plugin shares with every job: from a click until Blender's turn after the job's
    end, the button shows "Busy…" and is disabled, and the mouse shows Blender's wait cursor. On a copy of the plugin
    with a job with a run button added (RUN_JOB_MODULE)."""

    def setUp(self) -> None:
        super().setUp()
        self.load_with_job(RUN_JOB, run_job_module)

    def button(self) -> Row:
        """The run button, after the dropdown and the job's label."""
        return next(row for _, row in walk(self.job_rows(RUN_JOB)) if row.kind == "operator")

    def shown(self) -> tuple[str, str, bool, bool]:
        """What the run button shows: its text, its icon, whether it is enabled, and whether its text shows
        translated."""
        button = self.button()
        return button.text, button.icon, button.enabled, button.translate

    def test_a_click_shows_the_run_button_busy_and_the_wait_cursor_before_the_job_runs(self) -> None:
        # In a window, Blender draws nothing while a job runs. So the click shows the button busy and lets Blender draw
        # the panel, and the job runs at the event of the click's timer: at Blender's next turn of its loop, after it
        # drew the panel (measured 2026-12-08 in Blender 5.3.0, in a window)
        self.assertEqual(self.shown(), IDLE)
        during: list[tuple[str, str, bool, bool]] = []

        def run(_operator: SimpleNamespace) -> "set[OperatorReturnItems]":
            during.append(self.shown())
            return {"FINISHED"}

        click = Click(self.button(), run)
        self.assertEqual(click.invoked, {"RUNNING_MODAL"}, "the job ran at once")
        self.assertEqual(click.handlers, [click.operator], "Blender would send the operator no event")
        self.assertEqual((self.shown(), click.cursor, during), (BUSY, "WAIT", []))
        self.assertEqual(len(click.timers), 1)
        self.assertGreater(click.redraws, 0, "the panel would draw the busy button only at its next redraw")
        # another event before the timer's, such as the mouse moving, doesn't start the job. The operator keeps it, so
        # that nothing else runs before the job
        self.assertEqual(click.send("MOUSEMOVE"), {"RUNNING_MODAL"})
        self.assertEqual((self.shown(), during), (BUSY, []))
        self.assertEqual(click.send("TIMER"), {"RUNNING_MODAL"})
        self.assertEqual(during, [BUSY], "the job ran once, with the button busy")
        redraws = click.redraws
        # the timer's next event, at Blender's next turn, ends the run (the test of a click made while the job runs)
        self.assertEqual(click.send("TIMER"), {"FINISHED"})
        self.assertEqual((self.shown(), click.cursor, click.timers), (IDLE, "DEFAULT", []))
        self.assertGreater(click.redraws, redraws, "the panel would show the button busy until its next redraw")

    def test_a_click_made_while_the_job_runs_doesnt_run_it_again(self) -> None:
        # Blender gets the clicks made while a job blocks it only at its next turn. Had the button come back in the
        # job's own turn, Blender would draw it enabled before that turn, and such a click, after a small move, would
        # run the job again (measured 2026-12-11 in Blender 5.3.0, in a window). So after a job that finishes, stops or
        # fails, the operator takes every event, and the button and the cursor stay busy, until its timer's next event.
        # That event ends the run with the job's result, or raises the job's error
        runs: list[str] = []

        def finish(_operator: SimpleNamespace) -> "set[OperatorReturnItems]":
            runs.append("finish")
            return {"FINISHED"}

        def stop(_operator: SimpleNamespace) -> "set[OperatorReturnItems]":
            runs.append("stop")
            return {"CANCELLED"}

        def fail(_operator: SimpleNamespace) -> "set[OperatorReturnItems]":
            runs.append("fail")
            raise ValueError("simulated error")

        for run, result in ((finish, {"FINISHED"}), (stop, {"CANCELLED"}), (fail, None)):
            with self.subTest(run.__name__):
                click = Click(self.button(), run)
                self.assertEqual(click.send("TIMER"), {"RUNNING_MODAL"})  # the job runs
                for event in ("MOUSEMOVE", "LEFTMOUSE"):  # a click made during the job, after a small move
                    self.assertEqual(click.send(event), {"RUNNING_MODAL"}, "the click would run the job again")
                self.assertEqual((self.shown(), click.cursor, len(click.timers)), (BUSY, "WAIT", 1))
                if result is None:  # Blender shows the error, as without the button
                    with self.assertRaisesRegex(ValueError, "simulated error"):
                        click.send("TIMER")
                else:
                    self.assertEqual(click.send("TIMER"), result)
                self.assertEqual((self.shown(), click.cursor, click.timers), (IDLE, "DEFAULT", []))
        self.assertEqual(runs, ["finish", "stop", "fail"], "a job ran more than once")

    def test_the_run_button_and_the_cursor_come_back_when_a_file_loads_before_the_run_ends(self) -> None:
        # a file that loads before the job, or between the job and the timer's next event, ends the run: Blender removes
        # the operator's modal handler, and calls its `cancel` (`RunOperator.cancel`)
        runs: list[SimpleNamespace] = []

        def run(operator: SimpleNamespace) -> "set[OperatorReturnItems]":
            runs.append(operator)
            return {"FINISHED"}

        for after_the_job in (False, True):
            click = Click(self.button(), run)
            if after_the_job:
                self.assertEqual(click.send("TIMER"), {"RUNNING_MODAL"})
            redraws = click.redraws
            click.remove_handler()
            self.assertEqual((self.shown(), click.cursor, click.timers), (IDLE, "DEFAULT", []), after_the_job)
            self.assertGreater(click.redraws, redraws, "the panel would show the button busy until its next redraw")
        self.assertEqual(runs, [click.operator], "the job ran after its run ended, or more than once")

    def test_without_a_window_a_click_runs_the_job_at_once(self) -> None:
        # as the tests run the jobs: Blender runs the operator's `execute`, and never its `invoke` (`confirmation`)
        self.assertEqual(pressed(self.button(), "INVOKE_DEFAULT"), {"FINISHED"})
        self.assertEqual((must(bpy.context.scene).get(RUNS), self.shown()), (1, IDLE))


FOLDER_JOB = "Job Folder"  # the job of FOLDER_JOB_MODULE that the tests of a folder setting add


class JobFolders(Protocol):
    """The settings of FOLDER_JOB, which the stubs don't know: a folder, `//files` by default."""

    folder: str


class FolderTest(PluginTestCase):
    """A job's folder setting, which the plugin shares with every job: the folder shows as text that can't be typed
    into, and a folder button on its left opens Blender's folder picker. On a copy of the plugin with a job with a folder
    setting added (FOLDER_JOB_MODULE)."""

    def setUp(self) -> None:
        super().setUp()
        self.load_with_job(FOLDER_JOB, folder_job_module)

    def group(self) -> JobFolders:
        group: JobFolders = getattr(bpy.context.scene, FOLDERS)
        return group

    def rows(self) -> list[tuple[list[Row], Row]]:
        """The setting's rows, after the dropdown and the job's label: each row's cells, and the reset dot or the empty
        place that ends it, in a column of its own, 0.8 of the interface's unit wide, which the cells touch, as every
        setting's row ends (`reset_dot`). The folder's row has cells that touch each other: the button and the folder."""
        drawn = self.job_rows(FOLDER_JOB)
        self.assertEqual([(row.kind, row.column) for row in drawn], [("layout", True)])
        found: list[tuple[list[Row], Row]] = []
        touching: list[bool] = []
        for row in must(drawn[0].body).rows:
            cells, end = must(row.body).rows
            self.assertEqual((row.align, must(end.body).ui_units_x), (True, 0.8))
            found.append((must(cells.body).rows, must(end.body).rows[0]))
            touching.append(cells.align)
        self.assertEqual(touching, [False, True], "the folder doesn't touch its button")
        return found

    def shown(self) -> list[list[tuple[str, str, str]]]:
        """What each of the setting's rows shows: each cell's kind, name and text."""
        return [[(cell.kind, cell.name, cell.text) for cell in cells] for cells, _ in self.rows()]

    def button(self) -> Row:
        """The folder button."""
        return next(row for _, row in walk(self.job_rows(FOLDER_JOB)) if row.name == PICK_FOLDER)

    def pick(self, directory: str) -> None:
        """Picks a folder, as the picker does: it runs the button's operator with the folder picked. Blender warns of
        nothing: the job's setting takes a folder that starts with // (`PATH_SUPPORTS_BLEND_RELATIVE`)."""
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            self.assertEqual(pressed(self.button(), directory=directory), {"FINISHED"})
        self.assertEqual([str(warning.message) for warning in caught], [], directory)

    def test_a_folder_setting_shows_its_folder_as_text_right_after_a_folder_button(self) -> None:
        # nothing to type into: the setting's label, then the folder button, and its folder as it is, untranslated,
        # touching the button (why: `folder_setting`). The label's row ends with the setting's reset dot while the
        # folder differs from its default
        self.assertEqual(
            self.shown(), [[("label", "", "Folder")], [("operator", PICK_FOLDER, ""), ("label", "", "//files")]]
        )
        self.assertEqual([(end.kind, end.icon, end.text) for _, end in self.rows()], [EMPTY_END] * 2)
        (_, _), (cells, _) = self.rows()
        self.assertFalse(cells[1].translate, "the folder shows translated")
        button = self.button()
        self.assertEqual(
            (button.icon, button.given("settings"), button.given("setting")), ("FILE_FOLDER", FOLDERS, "folder")
        )
        operator: Described = getattr(bpy.types, PICK_FOLDER_TYPE)
        tooltip = operator.description(bpy.context, SimpleNamespace(settings=FOLDERS, setting="folder"))
        self.assertEqual(tooltip, "Pick a folder in Blender's File Browser.\nFolder: Where the files go")
        self.group().folder = "/Volumes/Work/files"
        self.assertEqual(self.shown()[1][1], ("label", "", "/Volumes/Work/files"))
        (_, dot), (_, end) = self.rows()
        self.assertEqual(
            (dot.kind, dot.name, dot.icon, dot.given("setting"), (end.kind, end.icon, end.text)),
            ("operator", RESET, "DECORATE", "folder", EMPTY_END),
        )
        self.assertEqual(pressed(dot), {"FINISHED"})
        self.assertEqual(self.group().folder, "//files")

    def test_the_folder_button_sets_the_folder_picked_relative_or_not(self) -> None:
        # as the picker gives it, with a separator at its end: with its Relative Path on, the folder of a saved .blend
        # starts with //, and with it off, or for a .blend never saved, it is the whole path (measured 2026-12-11 in
        # Blender 5.3.0, in a window). The setting keeps it without that separator, as its default is written, so
        # picking the default's folder shows no reset dot. Edit > Undo takes a pick back
        self.assertIn("UNDO", cast(type[Operator], getattr(bpy.types, PICK_FOLDER_TYPE)).bl_options)
        for picked, kept in (
            ("//textures/", "//textures"),
            ("//", "//"),
            ("//../shared/textures/", "//../shared/textures"),
            ("/Volumes/Work/textures/", "/Volumes/Work/textures"),
            ("/", "/"),
            ("//files/", "//files"),
        ):
            self.pick(picked)
            self.assertEqual(self.group().folder, kept, picked)
        self.assertEqual([end.kind for _, end in self.rows()], ["label"] * 2, "the default's folder shows a dot")

    def test_the_folder_picker_shows_folders_and_relative_path_and_opens_on_the_folder_set(self) -> None:
        # The picker shows the folders alone, and Relative Path, which starts as Blender's preference Default Relative
        # Paths, on in a new Blender (measured 2026-12-11 in Blender 5.3.0, in a window). The operator's other
        # properties are hidden. A folder in the .blend's folder, which starts with //, has no place on disk while the
        # .blend was never saved: the picker then opens where Blender opens it
        category, name = PICK_FOLDER.split(".")
        operator: _BPyOpsSubModOp = getattr(getattr(bpy.ops, category), name)
        properties = operator.get_rna_type().properties
        shown = [prop.identifier for prop in properties if not prop.is_hidden and prop.identifier != "rna_type"]
        self.assertEqual((shown, properties["relative_path"].name), (["relative_path"], "Relative Path"))
        self.assertTrue(cast(BoolProperty, properties["filter_folder"]).default)
        self.assertEqual(picker_opens_on(self.button()), "")
        self.group().folder = "/Volumes/Work/files"
        self.assertEqual(picker_opens_on(self.button()), "/Volumes/Work/files")
        folder = Path(tempfile.mkdtemp(prefix="kve_automation_test_"))
        self.addCleanup(shutil.rmtree, folder, ignore_errors=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(folder / "saved.blend"))
        self.group().folder = "//files"
        self.assertEqual(picker_opens_on(self.button()), str(Path(bpy.data.filepath).parent / "files"))


del PluginTestCase  # so it is not run as a test itself
