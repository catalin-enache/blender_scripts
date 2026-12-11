# Collection bake

Made for Blender 5.3 or newer. It is a job of the plugin KVE Automation.

Joins all the meshes of a collection into **one object with one material and one set of baked
textures**. It works on clones, so the original meshes and materials are not changed.

The model on the left has 11 meshes and 7 materials. The bake joined them into the object in the middle, one mesh with
one material. On the right is that material's Base Color texture, one of the 3 textures the bake saved, with Roughness
and Metallic.

![A toy figure of 11 meshes and 7 materials, the one object the bake made of it, and that object's Base Color texture](pictures/before_and_after.png)

## How to run it

Install the plugin first, as the repository's README says in
[Installing the plugin](../../../../README.md#installing-the-plugin).

1. Save your `.blend`, so the textures have a folder to go to.
2. Click the collection in the Outliner.
3. In the 3D viewport, press **N**, choose the **KVE Automation** tab and choose **Collection Bake** in its dropdown.
4. Press the button that names the collection, such as **Bake "Hero"**. Until the bake ends, the button says
   **Busy…** and can't be pressed, and the mouse shows Blender's wait cursor. Blender freezes while it bakes. That is
   normal. **Edit > Undo** removes the whole bake at once, but not its texture files.

When the collection picked is a result, such as `Hero_baked`, the button bakes its original, `Hero`. When a bake
can't start from the button, the button says **Bake**, it can't be pressed, and the reason shows under it: no
collection is picked, or the original of the result picked is gone or renamed, outside the scene or unticked.

For a collection called `Hero` you get:

- a collection, object and material called `Hero_baked`
- the textures, in a `baked_textures` folder next to the `.blend`, in files such as `Hero_baked_BaseColor.png`
- the report of the bake, in the panel under the Bake button

The original collection is hidden afterwards, because it sits in the same place as the result.

## The report

The report of the last bake shows under the Bake button until the next bake, or until you click Clear Report. The
`.blend` doesn't save it: a file opened with Load UI on, Blender's default, shows no report. With Load UI off, it shows
the report of the file left.

- The first line says what happened, such as **Done: Hero_baked, 2 warnings**. The status bar shows it too.
- The warnings are in a list, each with a warning icon. Click one to read it whole under the list.
- **Details**, closed at first, says what was baked, and how sharp each texture was before the bake and after it.
- **Copy Report** puts the whole report on the clipboard: the first line, the details, then the warnings.
- **Clear Report**, beside it, removes the report from the panel. The panel then looks as it did before the first bake.

Here is the panel after the bake of the model above, with the Textures section open and the others closed. The report
has one warning, about the hat. Its material changes with the point of view, so the bake kept it as seen from straight
ahead. In the picture above, the hat in the middle is a little darker at its top than the hat on the left.

![The job's panel after a bake: the Bake button, the report with its one warning, and the settings](pictures/panel.png)

When a bake stops, a popup says why. The report then says only why, as the bake left nothing behind, and so does the
status bar. The next bake that doesn't stop shows its own report in place of the reason.

## Settings

The settings are in the panel, under the Bake button and the report, in the sections Result, Textures, Which Maps, UVs
and What the Meshes Keep. A click on a section's title closes or opens it. Each setting has a tooltip
that explains it: for a list or a table, the tooltip of its buttons. They belong to the scene, so the `.blend` saves
them.

A setting that differs from its default ends its row with a reset dot. A click on the dot sets the default back, as
picking the default in the panel does: Texture Size's dot also sets UV Padding to the one 2048 suggests, and Colour
Maps' dot sets its options back to their defaults. UV Padding's dot gives back the padding that the Texture Size picked
suggests, and picking a size shows no dot on UV Padding. A list to tick or a table has one dot, at the end of its title,
which gives it back its default rows: Base Color alone ticked in Always Bake, and no row in the others. While a setting
is at its default, the dot's place stays empty, so nothing in the panel moves as a dot comes or goes.

**Reset All Settings**, under the last section, sets every setting back to its default, the lists and tables too. It
asks first, and Edit > Undo takes it back. It is greyed out while every setting is at its default.

- **Suffix in File Names**, on by default, names the texture files after the result, such as
  `Hero_baked_BaseColor.png`. Turn it off to name them after the collection, such as `Hero_BaseColor.png`, a name that
  exported textures often have. A file of that name in the Output Folder may then be your own: with If Result Exists at
  Replace, the bake overwrites it, and at Stop, the bake stops and names it. The textures in Blender keep the suffix
  either way, so that their names don't clash with those of your own textures.
- **Output Folder** shows where the textures go, `//baked_textures` by default, as text you can't type into. `//` is
  the folder of the `.blend`. The folder button on its left opens Blender's File Browser: pick a folder, then click
  **Pick Folder**. With the browser's **Relative Path** on, as Blender's preference Default Relative Paths starts it,
  a folder picked for a saved `.blend` starts with `//`, such as `//textures`. With it off, or for a `.blend` never
  saved, the folder is written whole. The setting's reset dot is at the end of the row of its name.
- **Always Bake** and **Never Bake** are lists to tick, one box for each map of the Principled BSDF. Emission is one box
  for Emission Color and Emission Strength. Each list starts closed, and its title names the maps ticked. Always Bake
  ticks Base Color by default.
- **Texture Names**, **Bit Depth per Map** and **Detail Boost** are small tables, each row with its remove button **X**,
  then an **Add** button. Each table starts empty. Each texture's file ends with its map's name without spaces, such
  as BaseColor or SpecularIORLevel, unless a row of Texture Names gives the map another ending.
- In Texture Names and Bit Depth per Map, **Add** opens a menu of the maps that the table lacks: pick one to add its
  row. A row shows its map in a dropdown, which lists the maps that no other row has. A new row of Texture Names ends
  with the map's name without spaces, such as CoatWeight, and follows the map you pick in the dropdown until you type
  another ending.
- In Detail Boost, **Add** opens a menu of the meshes that the bake takes from the collection, as the Bake button names
  it, and that no row has. Typing in the menu searches them. A row holds its mesh itself, so a mesh renamed in the
  Outliner shows its new name in the row. The row's mesh is in Blender's own field of objects: a click lists the meshes
  that the bake takes and no other row has, and typing narrows the list. Blender's eyedropper, **E** over the field,
  takes a mesh that the list offers. An object it picks that the list doesn't offer empties the row, as the field's X
  does.
- A row of Detail Boost boosts its mesh and the copies that instances make of it. A copy of a mesh without a row takes
  the row of the mesh that makes the copy, such as a mesh that scatters copies with Geometry Nodes. The row's field
  offers only the meshes that the bake takes, and a row of any other mesh stops the bake. So a copy that a collection
  instance makes can't be boosted when its mesh is outside the collection, hidden, or in a child collection that is
  hidden or unticked in the Outliner.
- A row keeps its mesh when you hide the mesh or move it out of the collection. It keeps it too when you delete the
  mesh in the 3D viewport with X or Delete, or in the Outliner with Delete Hierarchy. The `.blend` then keeps the mesh,
  in no collection, as long as a row holds it. Delete Globally, and the Outliner's Delete, remove the mesh from the
  `.blend`: its row stays, empty, as the field's X leaves it.
- A row whose mesh the bake doesn't take shows red, and the bake stops on it and says why, such as a mesh deleted but
  still in the `.blend`, outside the collection, hidden, or in a child collection that is hidden or unticked in the
  Outliner. A row without a mesh doesn't show red, but the bake stops on it too, and says that a row has no mesh. Two
  rows of one mesh stop the bake too. The message says what to do, such as to remove the row. With no collection to
  bake, no row shows red: the Bake button is disabled, and says why.
- **Colour Maps**, **Data Maps** and **Normal Maps** are the file formats of the three kinds of maps, under a line that
  sets them apart from the settings above. Each shows in a box of its own, with its options under it:
  - colour maps, Base Color, Emission and the other colour inputs: PNG at 8 bit by default, or JPEG at a quality of 90;
  - data maps, every other input, such as Roughness, Metallic and Alpha: always PNG, at 8 bit by default;
  - normal maps, Normal and Coat Normal: always PNG, at 16 bit by default, each saved twice (Good to know, below).

  When you change the format of Colour Maps, its options go back to their defaults. An option that doesn't apply shows
  greyed out, and can't change. The bit depth of a JPEG shows 8, its only value. With PNG, JPEG Quality shows the
  quality JPEG starts at. PNG has no compression setting: Blender saves PNG files at its own.
- **Bit Depth per Map** gives some data maps a bit depth of their own, such as 16 bit for Roughness. Colour and normal
  maps each have the Bit Depth of their kind, so its Add and its dropdowns offer data maps only. A new row starts at
  the bit depth that Data Maps doesn't use, so that it changes its map.

The ones you are most likely to change:

| Setting | What it does |
|---|---|
| Texture Size | Size of the textures in pixels: 512, 1024, 2048 or 4096. Picking a size sets UV Padding to the one it suggests |
| UV Padding | Free border around each UV island, as a fraction: 0.008 is 0.8 %, or 16 px at 2048. Each Texture Size suggests 16 px up to 2048, and 24 px at 4096 |
| Detail Boost | Gives some meshes more detail, for example 2 for `Head` |
| Colour Maps | PNG, or JPEG for smaller files that lose a little detail |
| Bit Depth per Map | 16 bit for some data maps only, for example for Roughness |
| If Result Exists | Replace bakes again over an earlier result and its texture files. Stop leaves them alone. A texture saved before in another format stays |

## What is included

What you see is what you get:

- All the meshes in the collection and its child collections, with their modifiers applied. The collection you bake is
  baked even when it is hidden, as it is after a bake.
- Instances: collection instances, and what Geometry Nodes or particles scatter. A hidden mesh isn't baked, but its
  copies can be:
  - with its eye off, every instance gives its copies;
  - with its monitor off, Geometry Nodes and particles give its copies, and a collection instance gives none;
  - with its camera off, no instance gives its copies.
- **Not** included:
  - hidden objects, whose eye, monitor or camera is off. The details of the report name the hidden meshes.
  - child collections that are hidden or unticked in the Outliner, and everything in them. The details of the report
    name them.
  - objects that only cut holes with a Boolean modifier, hidden or shown as Wire or Bounds.
  - curves or text. Convert them to meshes first.

Shape keys, vertex groups and the armature are kept. If all the meshes have the same parent, the
result gets that parent too. Shape keys with the same name become one. If it is not set the same on
every mesh, the result uses the settings of one of them, and the report says which. Shape keys that play
as a sequence (Relative is not ticked) can get lost when modifiers are applied or meshes are joined. The
current shape is then frozen in, and the report says so.

## Good to know

- You do not need to apply the transforms first. The bake does that on the clones.
- Every normal map is saved twice, as both conventions are in use:
  - `Hero_baked_Normal_GL.png` is OpenGL's, which Blender, Unity and Godot read. The result's material uses it.
  - `Hero_baked_Normal_DX.png` is DirectX's, for Unreal: the same map, with its green turned over. No material uses
    it, but the `.blend` keeps it. A `.blend` never saved stores it inside, as it stores the other textures.

  The two files end with `_GL` and `_DX` after the map's ending in Texture Names. Coat Normal's are `CoatNormal_GL`
  and `CoatNormal_DX`.
- The result has one UV map, `UVMap`, with the repacked UVs. The old UVs stay on the original meshes.
- Every mesh gets the same texel density for its real size, unless you use Detail Boost.
- A map is baked if any material has a texture there, or if the materials use different values.
- The report shows how sharp each texture was before and after, and warns if more than half is lost.
- With very many small UV islands, the padding is lowered automatically and the report says so.
- JPEG keeps the colours of blocks of 16 px together. With colour maps as JPEG and a padding under 16 px, colours can
  bleed from one UV island into the edge of the next, and the report warns. Use PNG, or more padding: a larger Texture
  Size or UV Padding with Auto Bake Padding on, or a larger Bake Padding.
- A `.blend` never saved, with an Output Folder that starts with `//`, saves no file. It stores each map inside it, a
  map at 8 bit as PNG and one at 16 bit as EXR, whatever the map's format. Its colour maps are then no JPEG, so it gets
  no JPEG warning.
- A shape key that is limited to a vertex group comes out a little different when its mesh has a
  Subdivision modifier. The difference is clear only where the group has a hard edge.
- Baking again replaces the object called `<Collection>_baked` in the `<Collection>_baked`
  collection. Copies that you made under another name stay, and keep their own textures.
- It also overwrites the texture files with the same names. If two `.blend` files in the same folder
  have a collection with the same name, give one of them another Output Folder, or set If Result Exists to Stop.
- A texture that an earlier bake saved in another format stays, such as `Hero_baked_BaseColor.png` where the colour
  maps are now JPEG. So does one saved with the suffix in its name, once Suffix in File Names is off. The bake leaves
  such a file, as it may be someone else's: delete it by hand.

## What cannot be baked exactly

The report warns about these:

- Colours that change with the point of view (Fresnel, Layer Weight).
- Anisotropic reflections.
- Box projection and object-space normal maps on a mesh that is rotated or scaled unevenly. Apply the
  rotation and scale of that mesh first.

Real displacement is baked into the normal map. On an unevenly scaled mesh it comes out slightly
different, so apply the scale there too.

## Examples to try it on

The examples come with the repository, in this job's folder, but not with the plugin's zip.
`examples/shape_key_examples.py` builds ten examples of meshes with shape keys and modifiers. Each
example has a collection of its own, inside the collection `Shape key examples`. A label in front of
each example says what it shows.

To build them, open `examples/shape_key_examples.py` in the Text Editor and press **Run Script**. It
builds the examples in the open file, and changes nothing else there. Running it again deletes what it
added before, then builds the examples again.
