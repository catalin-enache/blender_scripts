# KVE Automation

A plugin for Blender whose jobs automate work in it, such as baking a collection. It adds a tab, KVE Automation, to the
3D viewport's sidebar. A dropdown at the top of the tab chooses a job, and the panel shows that job's settings and
buttons under it. Each job has a README that explains what it does and how to use it.

![The KVE Automation tab in the 3D viewport's sidebar, beside a model, with Collection Bake chosen in its dropdown](pictures/plugin.png)

| Job | What it does | Blender |
|---|---|---|
| [collection_bake](plugin/kve_automation/jobs/collection_bake/README.md) | Joins the meshes of a collection into one object with one material and one set of baked textures | 5.3 or newer |

## Installing the plugin

Blender installs the plugin from its zip, as it installs any extension. This link downloads the zip of the newest
version: [kve_automation.zip](https://github.com/catalin-enache/blender_scripts/releases/latest/download/kve_automation.zip).
Each version has a GitHub release of its own, tagged with the version, such as `v1.0.0`, with the plugin's zip,
`kve_automation.zip`. GitHub marks the newest release **Latest**. A release's text says which Blender its version needs.
A release's **Source code (zip)** is another file: it holds the whole repository. You can also build the plugin's zip
yourself, as **Building the zip** says.

1. In Blender, open **Edit > Preferences > Get Extensions**.
2. In the menu at the top right, the arrow beside **Repositories**, choose **Install from Disk...** and pick the
   plugin's zip. **Enable on Install** is ticked at first, so Blender enables the plugin as it installs it.
3. In the 3D viewport, press **N** and choose the **KVE Automation** tab.

Read a job's README before you run it: the job may need something selected or saved.

## Editor setup

Only needed for autocomplete, and for working on the plugin: it also installs `ruff`, `mypy` and `pytest`. Blender runs
the plugin without it.

```bash
uv venv --python 3.13
uv pip install -r requirements-dev.txt
```

**PyCharm:** the Blender definitions file is about 4 MB, and PyCharm skips files over 2.5 MB, so
everything from `bpy.types` is underlined in red. To fix it, open **Help > Edit Custom Properties**,
add this line and restart PyCharm:

```
idea.max.intellisense.filesize=10000
```

## Tests

The tests run inside Blender, without a window, on the plugin of the checkout. They build small scenes, run a job on
them and check the result. They do not need any extra package.

```bash
blender -b --factory-startup --python-exit-code 1 -P run_tests.py
```

Add `-- uv_map` at the end to run only some of the tests: the docstring of `find_tests` in `run_tests.py` says which.

On a Mac, `blender` is inside the app, such as `/Applications/Blender.app/Contents/MacOS/Blender`. With several versions
installed, each in an app of its own, run the newest: the `blender-check` skill, Finding Blender, gives the command that
finds it.

Lint, types and the files that guide Claude Code have tests of their own, which run outside Blender, with the
environment from **Editor setup**:

```bash
.venv/bin/python -m pytest -q
```

`.venv/bin/ruff check --fix .` fixes what `ruff` can fix by itself, and `.venv/bin/ruff format .` formats every file.

## Working on the plugin

The plugin KVE Automation is in `plugin/kve_automation/`. Blender can load it from the checkout, so an edit needs no new
install:

1. In Blender, open **Edit > Preferences > Get Extensions**. In the **Repositories** menu at the top right, choose
   **+ > Add Local Repository**, and pick the checkout's `plugin/` folder.
2. In the new repository's **Advanced** section, set **Source** to **System**. With Source left at User, Blender's
   Uninstall deletes `plugin/kve_automation/`, and with it every edit not committed. With System, Blender refuses the
   Uninstall in the extension's menu, and removing the repository keeps its files. A script can still delete it, with
   `bpy.ops.extensions.package_uninstall`.
3. In **Add-ons**, enable **KVE Automation**.
4. In the 3D viewport, press **N** and choose the **KVE Automation** tab.
5. After an edit, run **Reload Scripts** to see it: in the Blender menu, System > Reload Scripts, or press F3 and
   type its name.

Steps 1 and 2 can also run from the command line, with Blender closed, as they change its preferences:

```bash
blender --command extension repo-add kve_dev --name "KVE dev" --directory <checkout>/plugin --source SYSTEM
```

## Building the zip

The build script checks the plugin with Blender and builds its zip into `dist/`, which git ignores. It runs on a Mac,
with the environment from **Editor setup**:

```bash
.venv/bin/python scripts/build_plugin.py
```

With `--release`, it releases a new version of the plugin on GitHub, from `main`:

1. It raises the version in the plugin's manifest by its last number, such as 1.0.0 to 1.0.1. `--release minor` raises
   the middle number instead, to 1.1.0, and `--release major` the first, to 2.0.0.
2. It builds the zip, and commits and pushes the manifest's new version.
3. It makes the GitHub release of that version, such as `v1.0.1`, with the zip as `kve_automation.zip`, and makes it
   GitHub's **Latest**.

The release needs `gh`, logged in to GitHub, and `main` committed and pushed. What goes in the zip, what the release
checks first, and what it says when a step fails: the docstring of `scripts/build_plugin.py`.

## Working on it with Claude Code

Claude Code reads [AGENTS.md](AGENTS.md) by itself. The session you talk to is the lead. It plans the work with you, and
gives the rest to the subagents defined in [.claude/agents](.claude/agents/). What each does: its file's description.

| Agent | Its file |
|---|---|
| `analyst` | [analyst.md](.claude/agents/analyst.md) |
| `developer` | [developer.md](.claude/agents/developer.md) |
| `reviewer` | [reviewer.md](.claude/agents/reviewer.md) |
| `runner` | [runner.md](.claude/agents/runner.md) |

Where the way of working is written:

- the plan, `PLAN.md`, and the lead's work from it to the merge: the `delegate` skill's The lead's loop
  (`.claude/skills/delegate/SKILL.md`);
- the review rounds, when they converge, and what the lead asks and tells you then: the `project-code-review` skill,
  step 7 (`.claude/skills/project-code-review/SKILL.md`);
- which tests each agent runs, and the final check: AGENTS.md, Running the tests;
- what [REVIEW.md](REVIEW.md) holds: AGENTS.md, Reviews go in REVIEW.md;
- what [DECISIONS.md](DECISIONS.md), [ROADMAP.md](ROADMAP.md) and `PLAN.md` each hold: `.claude/rules/docs.md`,
  Keeping the docs current.

Hooks keep big files and web pages out of the lead's context and send that reading to the `analyst`. They also apply to
your own sessions here. The limits and the rules are in the docstring of `.claude/hooks/large_reads.py`. They need the
environment from **Editor setup**: without it, they do nothing. Beside the hooks, `.claude/settings.json` caps a
successful command's output in your own sessions here (`bashOutputMaxChars`), as that docstring says.

To turn the hooks off for yourself only, put this in `.claude/settings.local.json`, which git ignores. Claude Code may
have made that file already, when you allowed a command for good. Then add `"disableAllHooks": true,` right after the
file's first `{`. If there is no file yet, this is the whole file:

```json
{"disableAllHooks": true}
```

It turns off every hook in this folder, your own from other settings included. It also turns off a status line or an `@`
file suggestion of your own, and `/goal`. To turn them on again, delete what you added, its comma
too.

For one session only, start Claude Code with `claude --settings '{"disableAllHooks": true}'`.

## Adding a job

A job is a folder of modules in `plugin/kve_automation/jobs/`, and adding one changes nothing in the panel's code.
Collection Bake is the example of each step:

1. **Its folder,** named for the job, such as `collection_bake`, with a module for each thing the job does. The rules
   on what a job may share with other jobs, and how it keeps its settings: `.claude/rules/blender-scripts.md`.
2. **Its `__init__.py`,** which gives what the `Job` Protocol of `plugin/kve_automation/jobs/__init__.py` names: the
   job's `NAME` in the dropdown, its body in the panel (`draw`), and the `register` and `unregister` of its settings
   and buttons.
3. **Its settings' resets:** the reset dot at the end of a setting's row, and Reset All Settings, are the
   plugin's, in `plugin/kve_automation/shared/resets.py`. The job's group of settings derives from `SettingsGroup`
   there, and gives what is its own, as that class's docstring lists. The job's body ends each row of fields it draws
   with `reset_dot`, in a row whose cells touch the dot (`layout.row(align=True)`), or draws the row with
   `setting_row`, which does both. It puts `reset_all_button` under its settings. The plugin's tests of the resets add a job of their own, in `plugin/tests/plugin_test_case.py`.
4. **Its run button:** the big button that runs the job is the plugin's, in `plugin/kve_automation/shared/run.py`.
   The button's operator derives from `RunOperator` there, and gives the job's `execute`. The job's body draws the
   button with `run_button`, which shows that the job is busy while it runs, as that module's docstring says. The
   plugin's tests of the run button add a job of their own, in `plugin/tests/plugin_test_case.py`.
5. **Its folder settings:** a setting that holds a folder shows it as text that can't be typed into, after a folder
   button that opens Blender's folder picker. Both are the plugin's, in `plugin/kve_automation/shared/folder.py`. The
   setting is a property as that module's docstring says. The job's body draws it with `folder_setting`, which shows
   the setting's label on a row that ends with the setting's reset dot, then the button and the folder on a row of
   their own. The plugin's tests of the folder setting add a job of their own, in `plugin/tests/plugin_test_case.py`.
6. **Its line in the list of jobs:** in `plugin/kve_automation/jobs/__init__.py`, import the job's module and add its
   line to `JOBS`, with the group whose submenu lists it, or `None` for a row of its own. The plugin's tests of the
   dropdown list its rows, in `plugin/tests/test_kve_automation.py`: add the job's row there too.
7. **Its permissions:** the manifest, `plugin/kve_automation/blender_manifest.toml`, gives in `[permissions]` what the
   plugin does beyond Blender, such as writing files, each with a reason that Blender shows as it installs the plugin.
   A job that does one of these too adds its use to the reason, or adds the permission with its reason. The plugin's
   test of the manifest lists the permissions.
8. **Its `README.md`,** in its folder: what the job does and how to run it. It shows the job's panel and what the job
   does in pictures, in a `pictures` folder beside it. Add its row to the table at the top.
9. **Its tests,** in a `tests` folder inside it, in files named `test_*.py`, which go through the plugin
   (`.claude/rules/blender-tests.md`). `run_tests.py` finds them by itself. It puts every tests folder on one
   `sys.path` and loads each file by its name, so give each file of the folder a name apart from every other job's
   and from `plugin/tests`'s, as `test_collection_bake.py` and `bake_test_case.py` are. Of two files of one name, only
   one loads, and `tests/test_types.py` fails, as mypy reports the two. Scripts that build scenes to try the job on by
   hand go in an `examples` folder beside `tests`.
10. **Its tests in `mypy.ini`:** add its `tests` folder to `mypy.ini`'s `mypy_path`, next to Collection Bake's.
11. **Its prefix for review findings,** as the `project-code-review` skill's Numbering a new finding says.
