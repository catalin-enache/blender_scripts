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
| `IF_RESULT_EXISTS` | `"REPLACE"` bakes again over an earlier result and its texture files. `"STOP"` leaves them alone |

## What is included

- All the meshes in the collection and its child collections, with their modifiers applied.
- Instances: collection instances, and what Geometry Nodes or particles scatter.
- Hidden objects too, with a note in the report. Set `INCLUDE_HIDDEN` to `False` to skip them.
- **Not** included: child collections that are unticked in the Outliner, hidden objects that only cut
  holes with a Boolean modifier, and curves or text (convert them to meshes first).

Shape keys, vertex groups and the armature are kept. If all the meshes have the same parent, the
result gets that parent too. Shape keys with the same name become one. If it is not set the same on
every mesh, the result uses the settings of one of them, and the report says which. Shape keys that play
as a sequence (Relative is not ticked) can get lost when modifiers are applied or meshes are joined. The
current shape is then frozen in, and the report says so.

## Good to know

- You do not need to apply the transforms first. The script does that on the clones.
- The result has one UV map, `UVMap`, with the repacked UVs. The old UVs stay on the original meshes.
- Every mesh gets the same texel density for its real size, unless you use `DETAIL_BOOST`.
- A map is baked if any material has a texture there, or if the materials use different values.
- The report shows how sharp each texture was before and after, and warns if more than half is lost.
- With very many small UV islands, the padding is lowered automatically and the report says so.
- A shape key that is limited to a vertex group comes out a little different when its mesh has a
  Subdivision modifier. The difference is clear only where the group has a hard edge.
- Running the script again replaces the object called `<Collection>_baked` in the `<Collection>_baked`
  collection. Copies that you made under another name stay, and keep their own textures.
- It also overwrites the texture files with the same names. If two `.blend` files in the same folder
  have a collection with the same name, give one of them another `OUTPUT_FOLDER`, or use `"STOP"`.

## What cannot be baked exactly

The report warns about these:

- Colours that change with the point of view (Fresnel, Layer Weight).
- Anisotropic reflections.
- Box projection and object-space normal maps on a mesh that is rotated or scaled unevenly. Apply the
  rotation and scale of that mesh first.

Real displacement is baked into the normal map. On an unevenly scaled mesh it comes out slightly
different, so apply the scale there too.

## Without opening Blender

Type the collection name in `SOURCE_COLLECTION`, then run this. The last part saves the `.blend`,
otherwise only the textures are kept.

```bash
blender -b scene.blend -P collection_bake.py --python-expr "import bpy; bpy.ops.wm.save_mainfile()"
```

On a Mac, `blender` is inside the app: `/Applications/Blender.app/Contents/MacOS/Blender`.

## Examples to try it on

`examples/shape_key_examples.py` builds ten examples of meshes with shape keys and modifiers. Each
example has a collection of its own, inside the collection `Shape key examples`. A label in front of
each example says what it shows.

To build them, open `examples/shape_key_examples.py` in the Text Editor and press **Run Script**. It
builds the examples in the open file, and changes nothing else there. Running it again deletes what it
added before, then builds the examples again.
