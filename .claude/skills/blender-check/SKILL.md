---
name: blender-check
description: 'Use before running anything in Blender for this repository (a test of a script, both suites, a scratch probe), to check how an interface looks and behaves in a window, for the final check before merging into main or when it fails, and for a Blender that crashed or hung. Covers finding Blender, the suites and their commands, the order (fail, then pass), how a probe runs, how an interface is checked, and what the user''s own Blender and files are off limits for.'
---

# Running things in Blender, and the suites

When tests run, and who runs them: AGENTS.md, Running the tests. This is how.

**Which Blender an agent may run, and the user's:** AGENTS.md, The Blender the user has open is theirs. Every test and
probe starts its own (`-b --factory-startup`), so it has none of the user's settings or add-ons, and runs of it can go
side by side.

## Finding Blender

There is no `blender` on the path of this Mac, and several versions are installed. The scripts are for the latest
(`.claude/rules/blender-scripts.md`, The latest Blender only), which this finds. Shell variables don't last from one
Bash call to the next, so set it in each call:

```bash
BLENDER="$(ls -d /Applications/Blender*.app | sort -V | tail -1)/Contents/MacOS/Blender"
```

## While working

Only the tests of your own work, never a whole suite (AGENTS.md, Running the tests):

- **Tests of a Blender script, by name:** the words after `--` pick the tests, as `run_tests.py` says. Always give a
  word, and not one that every test's name has, such as `test`: without a word, or with that one, the whole suite
  runs.

  ```bash
  "$BLENDER" -b --factory-startup --python-exit-code 1 -P run_tests.py -- bumps mirrored
  ```

- **Tests of the tooling, by name, with lint and types.** They include the tests that read a file you changed:
  `tests/test_large_reads.py` and `tests/test_hook_docs.py` read `.claude/settings.json`. To find them, search `tests/`
  for the changed file's name. A module that the search finds there may read the file for other tests, as
  `hook_calls.py` does for those two: search for the module's name too. With a Blender script changed, leave out the
  last name here, as lint and types are enough:

  ```bash
  .venv/bin/python -m pytest -q tests/test_lint.py tests/test_types.py tests/test_agents.py::test_every_agent_has_its_job_decided
  ```

- **The docs tests,** when AGENTS.md's While working calls for them, a change of skills, rules and agents included:

  ```bash
  .venv/bin/python -m pytest -q tests/test_docs.py tests/test_agents.py tests/test_review.py tests/test_lint.py tests/test_hook_docs.py
  ```

## The suites

They run only as the final check: when, on which commit, and what a branch of Markdown alone runs instead, are in
AGENTS.md, Running the tests, and DECISIONS.md, Project rules. A test that hangs ends its suite (When a Blender
crashed or hung, below).

Each suite runs as a background task, in the form below. Its output goes to a file in the session's scratchpad: the
whole Blender suite prints more than `bashOutputMaxChars` lets into the context (AGENTS.md, Delegating to subagents).
The task's output file has the suite's PID at once, and the task ends with the suite's exit code, which its
notification gives.

- **The Blender suite:** every test of every script, about 15 s (95 tests, measured 2026-12-07 in Blender 5.2.3).

  ```bash
  "$BLENDER" -b --factory-startup --python-exit-code 1 -P run_tests.py > <scratchpad>/blender.txt 2>&1 & echo "pid $!"; wait $!
  ```

- **The tooling suite:** what AGENTS.md's Running the tests lists, outside Blender.

  ```bash
  .venv/bin/python -m pytest -q > <scratchpad>/tooling.txt 2>&1 & echo "pid $!"; wait $!
  ```

**Read the exit code, not only the output:** 0 passed, and any other code didn't. The Blender suite exits 1 when a test
failed or hung, none ran, or the script raised. Then read the end of the suite's file, with `tail`. A pipe into `tail`
in the command would end the task with `tail`'s exit code instead.

**A fresh clone** has no `.venv`: README.md, Editor setup.

## The order

Write the test before the code (AGENTS.md, Start with the tests) and run it by name: it must fail for the reason it is
about. A failure saying only that the setting or function doesn't exist yet is the expected one for something new, but
shows nothing about what the test measures, so read such a test closely. A test that fails for another reason was
written wrong: fix it and run again. What a test that passes before a fix means: AGENTS.md, Start with the tests. Then
write the code, and run the test again until it passes. Tests worked on together run in one command.

A refactor gets no new failing test (AGENTS.md, Start with the tests). When every test goes through the code, run
the nearest too: the final check runs the rest.

## How a probe runs

A scratch probe is a review's, settling a suspicion that reading can't (the `project-code-review` skill, Who settles
what), or one measuring what Blender does for a fix or a feature (the `address-review` skill, All the findings' tests
first, run together, point 4). Whoever runs it:

- **Where the code lives:** in the session's scratchpad, deleted afterwards, never in the repository.
- **How it runs:**

  ```bash
  "$BLENDER" -b --factory-startup --python-exit-code 1 -P <scratchpad>/probe.py
  ```

  Without `--python-exit-code 1`, Blender exits 0 even when the probe raised.
- **What it builds:** a small scene of its own, as the tests do. A probe of `collection_bake.py` can use
  `BakeTestCase` (`collection_bake/tests/bake_test_case.py`), with that folder put on `sys.path`.
- **A user's `.blend`,** when the question is about one: copy it into the scratchpad and open the copy, its textures'
  folder too if they aren't packed. Baking writes textures next to the `.blend`, and `save_mainfile` overwrites it.
- **What it prints:** the few numbers or names that answer the question, not whole arrays or node trees.
- **A look at a result:** render it to a small PNG in the scratchpad and read the image.
- **Outside Blender:** a suspicion about the tooling gets a probe too, plain Python from the scratchpad with
  `.venv/bin/python`.
- **What goes in the entry,** for a review's probe: the probe in short and what it measured, in the scenario, so the
  agent addressing the finding can start its test from it.

A probe is not a test and is never committed: the agent addressing the finding writes the real test.

## Checking the interface

A panel, a dropdown or a popup shows only in a window. To check one, an agent may start a Blender with a window just for
that, take pictures of it and simulate the use of it, from code where possible. Values are set and buttons run from
code, and only what code can't do is clicked. The tests stay in a Blender without a window.

Tried on 2026-12-04 in Blender 5.2.3 on a throwaway panel in the sidebar. A simulated N opened the sidebar, a click
chose the panel's tab, a disabled button ignored a click and an enabled one took it, and the pictures showed each state
and the open dropdown. What it took:

- **The start,** with folders of its own. Without them, that Blender shows the user's recent files, and overwrites the
  file of their last session (`quit.blend`) as it quits:

  ```bash
  mkdir -p <scratchpad>/tmp <scratchpad>/user
  TMPDIR=<scratchpad>/tmp BLENDER_USER_RESOURCES=<scratchpad>/user "$BLENDER" --factory-startup --python-exit-code 1 --no-window-focus --enable-event-simulate -p 50 50 1100 700 -P <scratchpad>/look.py
  ```

  Blender ignores a `TMPDIR` that doesn't exist, and uses `/tmp`. `--python-exit-code 1` ends this Blender too when the
  script raises as it starts (both measured 2026-12-04).

- **The splash screen** swallows the first key: the script sets `bpy.context.preferences.view.show_splash = False` as it
  starts.
- **The steps** run from a `bpy.app.timers` function, one step per call, so that Blender handles the events between
  them. `Window.event_simulate` sends the keys and the clicks, in the window's pixels from its lower left corner. A
  panel's tab can't be chosen from code (`Region.active_panel_category` is read-only).
- **A picture** is `bpy.ops.screen.screenshot`, with the window in `context.temp_override`. In the trial of
  2026-12-04, one taken right after a click showed the state before it. One taken after every area was tagged for
  redraw in each of the next few timer calls showed the click's result. No count of calls is known to be enough: the
  agent reads each picture, checks that it shows the state the step made, and takes another after more timer calls if
  it doesn't. It stops at 50 timer calls after the step, and reports that the step's state never showed. The 50 are
  a safety net, many times the few the trial needed, not a measured time (`.claude/rules/python.md`, Never wait a
  measured time).
- **The end** is `bpy.ops.wm.quit_blender()`, after an error in a step too.

## When the final check fails

DECISIONS.md, Project rules, says which commit the final check runs on.

**A suite that ended before its last test,** as one that crashed or hung, is run whole again by the runner, in the same
brief: a test that didn't run hasn't passed. The Blender suite then printed no `Ran N tests` line, and the tooling suite
no last line with its counts. This is the only time a runner starts a suite again. If it passes, the test it had ended
in failed at random (below). If it ends early again, it is a failure (below).

When a test fails in the final check, the runner reruns that test alone, by name, in the same brief:

- **It passes alone:** it failed at random, and counts as passed. The lead gives it its row in ROADMAP.md's Tests that
  failed at random (the `delegate` skill, The merge).
- **It fails alone too:** it is a failure, and goes in `REVIEW.md`. The runner reports it. The lead writes it as a new
  finding or a reopened one (the `address-review` skill, step 4). The developer fixes it, rerunning only the failing
  tests until they pass. Then the lead tells the user what failed and recommends another review or only the suites
  again, by the size of the fixes. The user decides.

## When a Blender crashed or hung

- **A crash:** the exit code is over 128 (139 for a segmentation fault), and Blender prints `Writing: <path>` with the
  path of the crash file, in the temporary folder. The file is `blender.crash.txt`, or `x.crash.txt` with `x.blend` open
  (measured 2026-12-04 with a signal sent to Blender). It holds the stack, and after "Python backtrace" the line of
  Python that was running. Report that line, the first Blender frames and the file's path. The next crash writes a file
  of the same name: give a run its own `TMPDIR`, a folder that exists, to keep its file apart.
- **Which test:** the last name the suite printed before the crash. Run it alone to see whether it crashes by itself.
- **A hang:** start a long run as a background task, in this form:

  ```bash
  "$BLENDER" -b --factory-startup --python-exit-code 1 -P <scratchpad>/probe.py & echo "pid $!"; wait $!
  ```

  The task's output file has the PID at once, and the task ends with Blender's exit code. If Blender hangs,
  `sample <pid> 3 -file <scratchpad>/sample.txt` on macOS shows where it is. Then stop the task with TaskStop, which
  ends its Blender too (measured 2026-12-04, on a task started in the background). Never look the PID up by name: the
  user's own Blender has the same name.
- **A hang in the final check:** each suite ends itself when one test runs past its limit: `TEST_LIMIT` in
  `run_tests.py`, and `faulthandler_timeout` in `pytest.ini`. The suite then prints every thread's stack and exits 1,
  leaving no crash file. The limit is one test's, so it doesn't grow with the suite. The runner starts each suite in
  its form under The suites, above, and waits for its end however long the suite takes. The runner reports the test
  that hung:
  - the name the Blender suite printed last before `Timeout (`;
  - the line of the stack in the test's file, in both suites. The last lines of the stack are those of the code that
    runs the tests, not the test's.

  A suite ended by its limit counts as a crash, and runs again whole once (When the final check fails, above). A suite
  that hangs outside any test, as it starts or quits, runs on. When the lead's timer on a long run ends, the lead asks
  the runner for its status and tells the user (the `delegate` skill, A long run). The runner then samples the suite,
  as above, and answers with where it is. The lead decides whether the suite hung, and has the runner stop it with
  TaskStop. A suite so stopped runs again whole once, as one that ended before its last test does (When the final check
  fails, above), even when it stopped after its last test, as it quit.
