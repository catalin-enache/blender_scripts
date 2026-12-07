---
paths:
  - "*/tests/**/*.py"
  - "run_tests.py"
---

# The tests of the Blender scripts

(AGENTS.md, Working on this project, points here.) The commands: the `blender-check` skill
(`.claude/skills/blender-check/SKILL.md`).

- **Where:** as README.md's Adding a script says, with `unittest`, as Blender has no pytest. What the tests share
  (building a scene, running the script, measuring) is in a module beside them, such as `bake_test_case.py`.
- **Each test starts from an empty file,** builds the smallest scene that shows the case, runs the script and measures
  the result. None reads what another left. Files go in a temporary folder that `addCleanup` removes.
- **Small and fast:** tiny textures, one sample, a few faces. An agent runs its own tests again and again while it
  works.
- **Measure the result, not the route to it:** the pixels of a texture, the UVs, the names left in the file, a render of
  the originals compared with one of the result. A test that only checks that a function was called guards nothing.
- **A new setting** goes into `SETTINGS` in `bake_test_case.py` too, so that the tests don't depend on what is typed at
  the top of the script.
- **The test's name says what the user gets,** as `test_bumps_made_with_a_displacement_node` does: `-- <text>` picks
  tests by it.
- **The originals:** a change that touches the clones or the clean-up has a test that the originals are as they were,
  and one that a run that stops leaves nothing behind.
