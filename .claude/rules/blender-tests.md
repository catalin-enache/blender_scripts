---
paths:
  - "*/tests/**/*.py"
  - "plugin/kve_automation/jobs/*/tests/*.py"
  - "run_tests.py"
---

# The tests of the plugin and its jobs

(AGENTS.md, Working on this project, points here.) The commands: the `blender-check` skill
(`.claude/skills/blender-check/SKILL.md`).

- **Where:** as README.md's Adding a job says, with `unittest`, as Blender has no pytest. What the tests share
  (building a scene, running the job, measuring) is in a module beside them, such as `bake_test_case.py`.
- **Through the plugin:** the tests of what a job does register the plugin of the checkout, set the job's settings on
  its properties, and run the job with its button's operator, as a person does in the panel. Their test case derives
  from `PluginTestCase` (`plugin/tests/plugin_test_case.py`), as Collection Bake's `BakeTestCase` does.
- **Each test starts from an empty file,** builds the smallest scene that shows the case, runs the job and measures
  the result. None reads what another left. Files go in a temporary folder that `addCleanup` removes.
- **Small and fast:** tiny textures, one sample, a few faces. An agent runs its own tests again and again while it
  works.
- **Measure the result, not the route to it:** the pixels of a texture, the UVs, the names left in the file, a render of
  the originals compared with one of the result. A test that only checks that a function was called guards nothing.
- **A new setting** goes into the job's `SETTINGS` too, in the module its tests share, so that the tests don't depend on
  the properties' defaults. Collection Bake's `test_the_tests_set_every_property` fails until it does, and
  `test_every_setting_has_its_property_with_todays_value_as_its_default` checks each property's default.
- **The test's name says what the user gets,** as `test_bumps_made_with_a_displacement_node` does: `-- <text>` picks
  tests by it.
- **The originals:** a change that touches the clones or the clean-up has a test that the originals are as they were,
  and one that a run that stops leaves nothing behind.
