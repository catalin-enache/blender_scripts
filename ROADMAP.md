# ROADMAP.md: what's still to do

The road map of these scripts. When the developer reports that its work finishes an item, the lead checks it (`[x]` in
the Done column), in the commit that the `delegate` skill's The merge names. The result is documented as
`.claude/rules/docs.md` describes; checked items can be deleted later (git history keeps the record). A checked item's
figures (sizes, counts, times) are those of when it was checked, and aren't updated after. Effort is a rough guess: S =
under an hour, M = a few hours, L = a day or more.

Numbers are stable IDs (other docs cite them), one series for all the tables, never reused; within a section, the order
of the rows is the priority. Items should come from real use of the scripts more than from reviewing the project itself.
The user approves each row before it goes in, whatever its table. A test that failed at random gets its row by the rule
on the final check (the `blender-check` skill, When the final check fails). A branch proposes an item only for work it
can't take on itself, as the `delegate` skill's What looks like a ROADMAP proposal says
(`.claude/skills/delegate/SKILL.md`).

## Next

The done items come first, then the open ones in the order they are best done in, each before the items built on it.

**The plugin** (item 1). What the user decided:

- **Its name:** KVE Automation.
- **Installing:** the normal way in Blender, with no installer of its own.
- **Where it is:** a tab in the 3D viewport's sidebar, the one the N key opens.
- **Jobs:** there will be more scripts, called jobs. A dropdown in the plugin's panel lists them all. Once a job is
  chosen, the body of the panel shows all the settings of that job.
- **Settings:** the variables at the top of `collection_bake.py` become the settings in the panel, and their values
  today are the defaults. A setting with fixed values, as the `Literal` ones are now, is a dropdown. `SOURCE_COLLECTION`
  isn't a setting in the panel, as the collection is picked in the Outliner.
- **The first job, "Collection Bake",** has a Bake button. The collection is picked in the Outliner, as today, and the
  button is enabled only when one is.
- **The report of a bake** is in the panel, under the Bake button, instead of a text in the Text Editor. It lasts until
  the next bake, until it is cleared, or until Blender is closed, and isn't saved in a file:
  - one line with the result, such as "Done: Hero_baked, 2 warnings", which the status bar shows too;
  - the warnings, each with an icon, in a list that scrolls. Selecting one shows its full text;
  - the details, in a section that starts closed: what was baked, and how sharp each texture was before and after;
  - a Copy button, which puts the whole report on the clipboard, and a Clear button, which clears it from the panel.

  A bake that can't start, or stops, shows the reason in a popup.
- **Pictures in the READMEs:** the root README.md shows the plugin, and the README.md of each job shows that job: its
  panel, and what it does, such as a model before and after the bake.
- **The script:** `collection_bake.py` needn't stay usable as a script once it is a job of the plugin.

To research first: how the latest Blender packages a plugin, how a panel shows the settings of the chosen job so that
adding a job doesn't mean rewriting the panel, how the settings that hold a list or a table are shown (`ALWAYS_BAKE`,
`NEVER_BAKE`, `TEXTURE_NAMES`, `DETAIL_BOOST`, `BIT_DEPTH_PER_MAP`), that the report's list and popup work as decided
in the latest Blender, and how the plugin declares its settings so that mypy knows their types. Blender's usual form, a
call in an annotation, is an error to mypy. With the plain type under `if TYPE_CHECKING:` and Blender's form under its
`else:`, mypy passed and Blender gave the value (tried on 2026-12-04 with one `IntProperty` in a `PropertyGroup`).

Checking the interface: in a Blender with a window that the agent starts for it (the `blender-check` skill, Checking the
interface).

**Clone** (item 3). What the user decided: each choice below is a checkbox in the job's panel, or a dropdown where a
checkbox can't say it, and the user decides at each use:

- each kind of data to copy: the meshes, materials, textures and images, modifiers, shape keys, and the rest, all ticked
  by default;
- the armature the meshes follow: copied with them, or kept, so that the copies follow the original armature;
- the objects the modifiers point to outside the copied meshes, such as a Shrinkwrap's target or a Boolean's cutter:
  copied too, or kept, so that the copies point at the originals;
- the images: a copied image still points to the original's file on disk, so a texture painted on the copy and saved
  would overwrite the original's. The copies get files of their own beside the .blend, or are packed into it.

Blender's Duplicate and Make Single User (object, data, materials) already do part of it: the job builds on them and
adds what they leave out, the images and the pointers between the copies.

**Copy shape keys** (item 4). To decide when it starts:

- **the target's own modifiers:** saving a Surface Deform's result as a key takes the stack up to that modifier, so a
  Subdivision above it changes the vertex count and the key can't be saved. Stop and ask, turn such modifiers off while
  the keys are made, or apply them first;
- **a key the target already has under the same name:** replace it, or skip it;
- **which keys:** all of the source's, or those ticked in a list;
- **one target or several,** such as every piece of clothing at once;
- **loose clothing,** such as a skirt, may follow the body less exactly, which nothing measured: Example 9's shirt
  kept its gap to the body within about 0.005, 0.050 at rest and 0.045 at half a key
  (`PLAN_SHAPE_KEYS_AND_MODIFIERS.md`, Example 9). Accept it, or warn above a distance;
- **the keys' own settings:** the slider's range, the key it is relative to, its vertex group, whose name a piece of
  clothing may not have. Copied, or left at Blender's defaults.

**Limit bone weights** (item 5). To decide when it starts:

- **where it runs:** as a job on the meshes before the bake, it can't promise the bake's result, as a Subdivision
  applied in the bake gives a new vertex the bones of the vertices it comes from: up to 8 at an edge's middle and 16 at
  a quad's centre, from corners of 4 bones each (measured 2026-12-08 in Blender 5.3.0). Only Collection
  Bake's checkbox, on the final mesh, promises it, so both are needed, as decided;
- **the number:** a setting, 4 by default, as some Unreal projects use 8;
- **which groups count:** only those of the armature's deforming bones, the others left as they are;
- **after the limit,** the weights of each vertex add up to 1, which also settles whether Blender and the engines agree
  on weights that don't (`PLAN_SHAPE_KEYS_AND_MODIFIERS.md`, The questions of 2026-12-07);
- **vertices with no weight** at all: listed in the report, or left to Check for game export.

**Check for game export** (item 6). It changes nothing, and lists all that an FBX or glTF export to a game engine can't
carry, each with what to do: the checks of `PLAN_SHAPE_KEYS_AND_MODIFIERS.md`, Modifiers: only what an export carries,
and its questions of 2026-12-07. Collection Bake runs the same checks before it bakes, through the same shared code. To
decide when it starts: what it checks on a mesh that isn't rigged, and whether it offers to fix what can be fixed
without a question, such as the weights over the limit.

**Pack Channels and channel packing** (items 8 and 9). The user asked for one texture in place of separate ambient
occlusion, roughness and metallic maps, with every channel configurable: which map goes in R, G, B and A. The packing
is a job of its own, which packs the files the user picks, and its code is shared with Collection Bake, which packs
the maps it bakes. What the user decided for the job:

- **the files' sizes:** files of one aspect ratio are packed together whatever their resolutions, such as 512, 2048
  and 4096, each scaled to the packed size; files of different ratios are refused. Rectangles are accepted, as squares
  are, when each side is a power of 2;
- **the packed file:** its name, its size and its bit depth, each chosen by the user, the size and the depth from a
  dropdown. The size offers the files' ratio at each power of 2, and starts at the biggest file's: with a 4096 among
  them, 4096.

To decide when they start:

- **what a channel can take:** a file's red, green, blue, alpha or grey, inverted or not (roughness into a smoothness
  channel), a constant, or nothing;
- **the packed file's format:** PNG, with alpha only when a map goes there, and whether a size above the biggest file
  is offered;
- **in Collection Bake:** what a channel can hold (any data map, ambient occlusion, the height map once item 7 is
  built); ambient occlusion, a new map, from the joined mesh's geometry, its distance and its samples; whether a packed
  map is still saved alone too; how the result's material reads each channel, and the glTF exporter's Occlusion input;
- **layouts other engines use,** such as Unity HDRP's Mask Map, offered as presets or left to the channels' choice.

| Done | # | Item | Why | Approach | Effort |
|---|---|---|---|---|---|
| [x] | 1 | **Turn the repository into a Blender plugin** | The user's plan. Today a person opens a script in the Text Editor, types its settings at the top and presses Run Script. A plugin is installed once, and its settings are in Blender's own interface | On a branch of its own, with a PLAN.md the user approves first. What the user decided, and what to research: **The plugin**, above. What it changes besides the code: the one-file rule (`.claude/rules/blender-scripts.md`), how the tests load the code and set its settings (`run_tests.py`, `plugin/kve_automation/jobs/collection_bake/tests/bake_test_case.py`), README.md's Installing the plugin and Adding a job, and the finding prefixes (REVIEW.md and its template) | L |
| [ ] | 3 | **A job, Clone** | A copy of a collection, or of the selected meshes, to change freely: Blender's Duplicate shares data with the original by default, such as materials and images, so a change to the copy can reach the original | A job of the plugin. Its source is a collection or the selected meshes, its target another collection. It copies deeply: the meshes, their materials, textures and images, modifiers, shape keys and everything else, each copy using the other copies, never the originals. A checkbox for each kind of data, all ticked by default. What it shares with Collection Bake's cloning goes in the plugin's shared modules | L |
| [ ] | 4 | **A job, Copy shape keys** | Collection Bake joins meshes whose keys follow the main mesh's. With each mesh given its keys before the bake, under the same names, the bake only joins keys of the same name, and item 2 gets simpler (`PLAN_SHAPE_KEYS_AND_MODIFIERS.md`, What the user needs) | A job of the plugin: a source mesh and a target mesh, chosen in its panel, and the target gets the source's keys. How a key can follow another mesh was measured there: a Surface Deform bound at rest, the key at 1, then Save as Shape Key (`PLAN_SHAPE_KEYS_AND_MODIFIERS.md`, Keys for the clothes, made by the script) | M |
| [ ] | 5 | **A job, Limit bone weights** | Many game engines read 4 bone weights per vertex, and Blender has no limit. Subdivision and Data Transfer can raise a vertex's count, and the engine then bends the mesh differently from Blender | A job of the plugin: each vertex keeps its 4 strongest bone weights, which then add up to 1. Collection Bake gets a checkbox that does the same, through the same shared code (`PLAN_SHAPE_KEYS_AND_MODIFIERS.md`, The questions of 2026-12-07, and the user's answers). Blender's Limit Total and Normalize All, in Weight Paint, do as much for one mesh | S |
| [ ] | 6 | **A job, Check for game export** | An export to a game engine carries plain geometry, weights with linear skinning and morph targets, and nothing that exists only while Blender animates. Listing what won't go out, before the bake or any export, lets the user fix it first | A job of the plugin that changes nothing and lists each problem with what to do, from the checks above. Collection Bake runs the same checks before it bakes | M |
| [ ] | 2 | **Shape keys and modifiers in Collection Bake** | The user's case: a body and a face with shape keys, joined with the clothes and baked into one texture set, the joined meshes following the main mesh's keys. Seven findings are open on it, one of them Medium. After them, as their goal: the plugin and the jobs 3 to 6 prepare the meshes, so that it starts with as few cases to handle as can be | On a branch of its own, whose PLAN.md is `PLAN_SHAPE_KEYS_AND_MODIFIERS.md`, already written: the user's needs, the findings BAK-9 to BAK-15, the questions to decide first and what was measured. It becomes PLAN.md in the form of `.claude/skills/delegate/PLAN_TEMPLATE.md`, and its findings go back into REVIEW.md, with their IDs (AGENTS.md, Every branch has a PLAN.md) | L |
| [ ] | 7 | **Height map in Collection Bake** | Engines use a height map for parallax occlusion, and Unreal 5 for Nanite's displacement. Today a material's displacement or bump reaches only the baked normal map | Each material's height, from the Displacement node's Height or a Bump node's Height, sent into an emission shader and baked as the Emit pass, a grayscale map saved as a PNG of 16 bit or an EXR, the user's choice of 2026-12-08. The merged materials' heights go into one range, which the report gives, so the engine's material can set its strength. A material without height bakes the middle value, which is flat, and the normal map keeps the bump. glTF's standard material has no height map, so it goes as a texture of its own. A probe of 2026-12-08 in Blender 5.3.0, not kept, found that `Image.save` writes an EXR at full float without compression, whatever the settings ask, and that `Image.save_render(path, scene=)` writes the scene's depth and codec: item 7 measures it again | M |
| [ ] | 8 | **A job, Pack Channels** | Engines read several grayscale maps from one texture's channels, such as ambient occlusion, roughness and metallic in R, G and B (ORM) in glTF and Unreal: one texture in place of three saves files and texture slots. Blender packs channels only through nodes, with no one step that saves a packed texture | For each of R, G, B and A, the user picks a file and what of it goes there, and the job saves one packed texture: the user's decisions, and what is left to decide, are in the block above this table. Its packing is code in `plugin/kve_automation/shared/`, which Collection Bake uses for item 9 | M |
| [ ] | 9 | **Channel packing in Collection Bake** | The same texture straight from a bake, so its maps need no second step. Today each map is a file of its own, and the bake makes no ambient occlusion | Item 8's packing on the maps the bake makes: each of the four channels takes the map the user picks, or nothing, ORM by default, ambient occlusion, roughness and metallic. Ambient occlusion is a new map, baked from the joined mesh's geometry with Cycles' AO pass. What is left to decide is in the block above this table. It comes after items 7 and 8, so that a channel can hold the height | L |

## Review hotspots

Areas where REVIEW.md's findings came back round after round: a fix drew a new finding in the same area, whose fix drew
another. Each item settles one area for good, the way the `address-review` skill's step 3 asks of every fix. For an ID
no longer in REVIEW.md: REVIEW.md, Findings no longer here.

| Done | # | Area | Chain (REVIEW.md) | What kept coming back | Approach | Effort |
|---|---|---|---|---|---|---|

## Tests that failed at random

Each test here failed at random in a final check (the `blender-check` skill, When the final check fails).
A suite that hung outside any test names no test, so its row names the suite.
In its row, a `|` of its failure line is written `\|`. Its Last seen is the date of that final check, as a commit of
the branch doesn't outlive the squash. A test listed here that
fails at random again gets its count raised and its last failure's cells updated.
Each is fixed when this road map gets to it, and its row goes once it is fixed.

| Test | Times | Last seen | Its last failure line |
|---|---|---|---|

## Needs the user or other machines

| Done | # | Item | Why | What's needed | Effort |
|---|---|---|---|---|---|

## Ideas, not yet ranked

Ideas the user approved but hasn't ranked yet wait here, before they go into a table above.
