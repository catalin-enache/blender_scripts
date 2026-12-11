---
paths:
  - "plugin/kve_automation/*.py"
  - "plugin/kve_automation/jobs/*.py"
  - "plugin/kve_automation/jobs/*/*.py"
  - "plugin/kve_automation/shared/*.py"
---

# The plugin's code

The rules for the code of the plugin KVE Automation that runs in Blender: its own modules, its jobs and what they share,
but not their tests and examples (AGENTS.md, Working on this project, points here). A new job joins the plugin as
README.md's Adding a job says. The nearest example of all of it is Collection Bake, a job of the plugin:
`plugin/kve_automation/jobs/collection_bake/`.

- **A job of the plugin is a folder of modules,** each by what it does. What more than one job can use goes in
  `plugin/kve_automation/shared/`, only if moving it there makes sense. A job imports nothing but Blender's own
  modules, what Blender ships (the standard library, `bpy`, `mathutils`, `numpy`) and the plugin's.
- **Its settings are properties on the Scene,** which the .blend saves, each with a label and a description in plain
  words for someone who doesn't program: Collection Bake's `settings.py`.
- **The latest Blender only:** the newest installed on the user's Mac. Use its API directly, with no fallback for an
  older one. Each job's README.md names the version it was made for.
- **The user's scene is theirs.** A job works on clones and leaves the originals as they were, but may hide them
  when a setting says so, as Hide Originals in Collection Bake does. What it adds it names or tags, so that a
  second run knows its own results from the user's data. When it stops or fails, it removes what it added to the
  `.blend`, and the user's render settings are as they were. It may leave the user in Object Mode, and the textures'
  folder it made.
- **Nothing goes wrong silently.** What can't be done stops with a message that says what to do about it. What can only
  be done roughly is a warning in the report. What every line about an outcome says: `.claude/rules/docs.md`, Outcome
  lines say what happened.
- **Data before operators.** Prefer `bpy.data` and the RNA to `bpy.ops`, which depends on the window, the mode and the
  selection. Where only an operator does it, such as the bake or packing UVs, set the mode and the selection it needs
  right before it.
- **Find nodes by type, never by name.** Blender can translate the names of new nodes, and people rename them.
- **It also runs without a window** (`blender -b`), where there is no Outliner selection and no popup.
