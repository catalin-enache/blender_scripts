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

Only needed for autocomplete and type checking. Blender runs the scripts without it.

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

Add `-- uv_map` at the end to run only the tests with `uv_map` in their name.

On a Mac, `blender` is inside the app: `/Applications/Blender.app/Contents/MacOS/Blender`.

## Adding a script

1. Make a folder named after the script, with the `.py` file and a `README.md` in it.
2. Put its tests in a `tests` folder inside it, in files called `test_<script>.py`. `run_tests.py`
   finds them by itself.
3. Add a line to the table above.
