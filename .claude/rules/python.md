---
paths:
  - "**/*.py"
---

# Python in this repository

The rules for every Python file (AGENTS.md, Working on this project, points here). The plugin's code has rules of its
own too: `.claude/rules/blender-scripts.md`.

**Navigating and checking code: PyCharm's MCP tools first** (`mcp__pycharm__*`, when PyCharm has this project open): it
resolves `bpy` through the stubs in `.venv`. `search_symbol` finds a definition (`include_external` for the stubs and
the libraries), `get_symbol_info` gives a symbol's signature and docs, `analyze_calls` callers and callees,
`get_file_problems` or `lint_files` the problems after an edit, and `rename_refactoring` renames across files. Fall
back to the command line (grep, `git grep`, reading files) only when they don't help enough: they aren't connected, a
call refuses or finds nothing, or you need every use of a name, which `search_symbol` doesn't give (it finds where a
name is defined). ruff and mypy stay the checks that count; PyCharm's inspections don't replace them.

**After editing,** run `.venv/bin/ruff check --fix .` and `.venv/bin/ruff format .`. ruff formats every file, the
plugin's code included, so don't align comments or lay code out by hand. Then run the tests that AGENTS.md's Running
the tests lists under While working, by name (`tests/test_lint.py` and `tests/test_types.py` run ruff and mypy). The
commands: the `blender-check` skill, While working.

**Typing.** mypy runs strict over every Python file, the plugin's code included, and refuses an `Any` written in an
annotation, a signature, a `cast` or a type alias, the `...` of `Callable[..., T]` included (`mypy.ini`). So annotate
everything with **the narrowest type that is true.** Look at what the value really is, in Blender too, and take the
first of these that fits:

1. its own type, such as one of `bpy.types`, with a `cast` where the stubs (`fake-bpy-module`) give only its base;
2. a union of the few types it can be, or a `Literal` for Blender's enum names;
3. a `TypedDict` for a dict with known keys, or a dataclass;
4. a type parameter for a value passed through;
5. a small `Protocol` that names only the attributes used, and a `cast` to it, for what the stubs leave out or get
   wrong, such as a socket's `default_value`. A job of the plugin has them beside the code that uses them. A module
   loaded from a path is typed by such a `Protocol` too, returned by its loader with no `cast`. Under `TYPE_CHECKING`,
   the module is assigned to the `Protocol`, as mypy takes a `ModuleType` for any `Protocol` and compares the two only
   there (`Hook` in `tests/hook_calls.py`);
6. `object`, for a value that is only stored, printed or compared, or that nothing has checked yet, such as parsed JSON.
   An `object` with a `cast` after it says no more than an `Any`.

**The exception** is a value for which no narrower type can be true. It is marked with its reason,
`# type: ignore[explicit-any]  # <reason>`, on the line mypy reports, the `def` line for a function. An `Any` so
marked, with a reason that holds, is accepted.

**Where the stubs are wrong about what Blender returns,** mypy reports code that runs as unreachable (why: `mypy.ini`'s
comment on `warn_unreachable`): give the value its true type. A lookup by name goes through `by_name` in
`plugin/kve_automation/shared/data.py`.

**A job's setting,** a property of a `PropertyGroup`, has two annotations: its plain type under `if TYPE_CHECKING:`,
which mypy reads, and Blender's form under the `else:`, which Blender reads. mypy refuses Blender's form, a call such as
`IntProperty(...)` in an annotation (`tests/test_types.py`). Collection Bake's `settings.py` is the example.

A function you change gets the same look: what it holds and could be narrower is narrowed in the same change.

**One Python: 3.13,** Blender 5.3's own. The plugin runs on Blender's, and the tooling on `.venv`'s, so use
what 3.13 has and write nothing for an older one. Run the tooling with `.venv/bin/python`, never with `python3`, which
is another version outside the environment. When the latest Blender moves to a newer Python, change `ruff.toml`,
`mypy.ini`, README.md's `uv venv`, this rule and the version in `tests/test_lint.py` together: that test checks the
other four.

**Never wait a measured time.** Code that waits for something waits for what says it happened: a callback, a handler of
`bpy.app.handlers`, a process's end. Poll a state only where nothing says it, and give the wait a limit that is a safety
net, never the time it is expected to take. No fixed sleep, and no margin after a state. `tests/test_lint.py` finds the
sleeps and timers in the repository's Python (`_waits`), and fails unless its `STAYS` lists each, counted, with its
reason.

**Never silence a diagnostic.** Don't add a `# type: ignore` other than the `[explicit-any]` mark (The exception,
above), with a reason that holds. Don't add a `# noqa`, a ruff or mypy setting that loosens a check, a `cast` that
hides a mismatch, a skipped test, a loosened assertion, a wider tolerance, or a longer limit that makes a wait pass.

**Keep each file to its main logic.** In the tooling and the tests, code that isn't what a file is about (the setup a
test needs, a parser) goes into a module of its own beside it, named for what it does. A job of the plugin is
written in modules too (`.claude/rules/blender-scripts.md`).

**Simplify the change before reviewing it.** Once a change of code passes its tests, the agent that made it runs
`/simplify` on it, once per change it hands back, a round of fixes included. `/simplify` is Claude Code's built-in
skill. It reviews the diff for reuse, simplification, efficiency and altitude, then applies the fixes in this session.
Skip a fix that goes against AGENTS.md, a rule or skill it points to, or DECISIONS.md, or one that would only restyle a
comment, docstring or doc. The fixes change no behaviour, so the rule for a rename or a move applies (AGENTS.md, Start
with the tests). The change's last passing test run is the run before the fixes: don't repeat it. After the fixes, run
those tests again (After editing, above). Start `/simplify`'s four cleanup agents as the `analyst` agent, which only
reads. A change of Markdown files alone skips this step, and so does a review.
