---
paths:
  - "collection_bake/*.py"
---

# The Blender scripts

The rules for the scripts people run in Blender (AGENTS.md, Working on this project, points here). A new script joins
this rule's `paths:` (README.md, Adding a script). The nearest example of all of it is
`collection_bake/collection_bake.py`.

- **One file, run from the Text Editor,** until the repository becomes a Blender plugin (ROADMAP.md, item 1). A person
  opens it in the Scripting workspace and presses Run Script. So it imports nothing but Blender's own modules and what
  Blender ships (the standard library, `bpy`, `mathutils`, `numpy`), never a module beside it.
- **The header says how to use it,** then come the imports the settings' types need, such as `Literal`, and the
  settings, each typed and explained in plain words for someone who doesn't program. Below "Nothing to change below
  this line" come the other imports and the code, in the order the work is done.
- **The latest Blender only:** the newest installed on the user's Mac. Use its API directly, with no fallback for an
  older one. Each script's README.md names the version it was made for.
- **The user's scene is theirs.** The script works on clones and leaves the originals as they were, but may hide them
  when a setting says so, as `HIDE_ORIGINALS` in `collection_bake.py` does. What it adds it names or tags, so that a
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
