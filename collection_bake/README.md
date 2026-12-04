# Collection bake

Made for Blender 5.2 or newer.

Joins all the meshes of a collection into **one object with one material and one set of baked
textures**. It works on clones, so the original meshes and materials are not changed.

## How to run it

1. Save your `.blend`, so the textures have a folder to go to.
2. Click the collection in the Outliner.
3. In the **Scripting** workspace, open `collection_bake.py` and press **Run Script**.
   Blender freezes while it bakes. That is normal.

For a collection called `Hero` you get:

- a collection, object and material called `Hero_baked`
- the textures, in a `baked_textures` folder next to the `.blend`
- a text called `Hero_baked_report` in the Text Editor, with what was baked and any warnings

The original collection is hidden afterwards, because it sits in the same place as the result.

## Settings

All settings are at the top of the script, each with a short explanation. The ones you are most
likely to change:

| Setting | What it does |
|---|---|
| `TEXTURE_SIZE` | Size of the textures in pixels, for example 2048 or 4096 |
| `UV_PADDING` | Free border around each UV island, as a fraction: 0.016 is 1.6 %, or 32 px at 2048 |
| `DETAIL_BOOST` | Gives some meshes more detail, for example `{"Head": 2}` |
| `BIT_DEPTH_PER_MAP` | 16 bit for some maps only, for example `{"Normal": 16}` |
| `NORMAL_FORMAT` | `"OPENGL"` (Blender, Unity, Godot) or `"DIRECTX"` (Unreal) |
| `IF_RESULT_EXISTS` | `"REPLACE"` to bake again over an earlier result |

## Good to know

- You do not need to apply the transforms first. The script does that on the clones.
- The result has one UV map, `UVMap`, with the repacked UVs. The old UVs stay on the original meshes.
- Every mesh gets the same texel density for its real size, unless you use `DETAIL_BOOST`.
- A map is baked if any material has a texture there, or if the materials use different values.
- With very many small UV islands, the padding is lowered automatically and the report says so.
- Curves and text are skipped. Convert them to meshes first.
- Real displacement on an unevenly scaled object comes out slightly different. Apply the scale first.

## Without opening Blender

Type the collection name in `SOURCE_COLLECTION`, then run this. The last part saves the `.blend`,
otherwise only the textures are kept.

```bash
blender -b scene.blend -P collection_bake.py --python-expr "import bpy; bpy.ops.wm.save_mainfile()"
```

On a Mac, `blender` is inside the app: `/Applications/Blender.app/Contents/MacOS/Blender`.
