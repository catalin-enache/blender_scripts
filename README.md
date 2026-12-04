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

## Adding a script

1. Make a folder named after the script, with the `.py` file and a `README.md` in it.
2. Add a line to the table above.
