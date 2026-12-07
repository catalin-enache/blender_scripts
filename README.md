# Blender scripts

A collection of Python scripts for Blender. Each script has its own folder, with a README that
explains what it does and how to use it.

| Script | What it does | Blender |
|---|---|---|
| [collection_bake](collection_bake/README.md) | Joins the meshes of a collection into one object with one material and one set of baked textures | 5.2 or newer |

## How to run a script

In Blender, go to the **Scripting** workspace, open the `.py` file from the script's folder and press
**Run Script**. Read the script's README first: it may need something selected or saved.

## Editor setup

Only needed for autocomplete, and for working on the scripts: it also installs `ruff`, `mypy` and `pytest`. Blender runs
the scripts without it.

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

The tests run inside Blender, without a window. They build small scenes, run the script on them and
check the result. They do not need any extra package.

```bash
blender -b --factory-startup --python-exit-code 1 -P run_tests.py
```

Add `-- uv_map` at the end to run only some of the tests: the docstring of `find_tests` in `run_tests.py` says which.

On a Mac, `blender` is inside the app: `/Applications/Blender.app/Contents/MacOS/Blender`.

Lint, types and the files that guide Claude Code have tests of their own, which run outside Blender, with the
environment from **Editor setup**:

```bash
.venv/bin/python -m pytest -q
```

`.venv/bin/ruff check --fix .` fixes what `ruff` can fix by itself, and `.venv/bin/ruff format .` formats every file.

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

## Adding a script

1. Make a folder named after the script, with the `.py` file and a `README.md` in it.
2. Put its tests in a `tests` folder inside it, in files named `test_*.py`. `run_tests.py` finds them by itself. Scripts
   that build scenes to try the script on by hand go in an `examples` folder beside `tests`, which holds the tests and
   what they share.
3. Add a line to the table at the top.
4. Add the script's file to `ruff.toml` for E402, and its `tests` folder to `mypy.ini`'s `mypy_path`, next to
   `collection_bake`'s. Add a glob of its Python files, as `collection_bake/*.py` is, to the `paths:` of
   `.claude/rules/blender-scripts.md`.
5. Give it a prefix for its review findings, as the `project-code-review` skill's Numbering a new finding says.
