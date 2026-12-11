# PLAN_SHAPE_KEYS_AND_MODIFIERS.md: shape keys and modifiers in Collection Bake

The plan of the work on shape keys in meshes that are joined, instanced or have modifiers. Everything the branch
`agent-workflow` learned about it moved here on 2026-12-05: its questions, findings and reviews. The user: "move all
shape keys questions, findings, reviews in a new roadmap entry ? everything . cos this branch is about agent workflow",
then "actually you know i dont thonk it fits in roadmap, move them in a PLAN2.md or PLAN_SHAPE_KEYS_AND_MODIFIERS.md".

**When the work starts,** on a branch of its own, this file becomes that branch's PLAN.md, rewritten in the form of
`.claude/skills/delegate/PLAN_TEMPLATE.md`, and the findings below go back into its REVIEW.md, with their IDs. Nothing is built before the user has answered the questions below and
approved the plan (AGENTS.md, Every branch has a PLAN.md).

All was measured in Blender 5.2.3 without a window, unless marked otherwise.

## What the user needs

- **Their case:** a body and a face with shape keys, joined with all the clothes and baked into one texture set, with
  the shape keys still working on the result.
- **The script's scope is game-ready meshes** (the user, 2026-12-05). README.md and DECISIONS.md don't say it yet.
- **The joined meshes follow the main mesh's keys** (the user, 2026-12-05: "the joined meshes need to follow the shape
  keys from the main mesh after merge"). So the other meshes get the main mesh's keys. Who makes them changed on
  2026-12-07: the next bullet, a job of its own.
- **The keys come from a job of their own** (the user, 2026-12-07): "copy shape keys job. that wold do the trick that
  collection_bake does now. we will have an oprion to sdelect the souce and the target and he script will do the trick.
  With this plugin we might come up cleaner in collection_bake, all stuff that has shape keys should have it in advance
  and the names shoudl match then collection_bake wiull just merge naturally". So a job, Copy shape keys (ROADMAP.md,
  item 4), gives the other meshes the main mesh's keys before the bake, and Collection Bake only joins keys of the same
  name. Collection Bake doesn't make them today: the proposal "Keys for the clothes, made by the script", below, was
  required on 2026-12-05 but isn't built.
- **So the modifiers must be applied.** Engines run none of them: they take the armature, as skinning, and shape keys,
  as morph targets. Leaving the modifiers live would only move the problem to the export, which drops the keys.
- **Keeping the meshes separate is viable in games.** Modular characters with swappable clothes do it, each piece with
  its own material and textures. Each piece costs its own draw call and skinning, and its keys are set on their own.
  This is general knowledge, not measured.

## Modifiers: only what an export carries

Decided with the user on 2026-12-07, on the plugin's branch, for this work. The lead had read in `collection_bake.py`
that the bake takes each mesh with an Armature modifier in its rest pose, but whatever follows the armature otherwise in
its current pose, such as clothes on a Surface Deform onto the body or an object parented to a bone (not measured). The
lead then proposed the design below, and the user settled it. The user's words, in order:

- "the script could show a warning and not continue if armature is not in rest mode, then the user puts it in rest mode
  the the script goes on"
- "without doing it behind the scenes, the user wont even know he left the armature in some other pose than rest
  position"
- "i dint mean what the script does now, the script can change, what a real world scenario would behave when baking in
  general, with modifiers,  what steps would be done in which order, how can we ensure predictibility. We can ask the
  user to do some stuff before proceeding , if the outcome is uncertain, just saying. Now modifiers that are Blender
  spwecific I dont care about. I think they are Corrective Smooth, or Preserve Volume. I'm interested in exporting the
  mesh to go into a game engine, Unreal but not only. What is blender specific and it cannot get out at export we ask
  the user to drop"
- "we are only intersted to support modifiers that can be applied and their results goes  out in exported fbx or gltf.
  Corrective Smooth, or Preserve Volume i dont think their result can be exported in fbx or gltf . Probably other
  modifiers as well"
- "Objects parented to a bone, yes do it automatically. The normal map's convention bake them both but link in shader
  only the OoenGL one because it is blender specific"
- "do not add fot this branch, add them in PLAN_SHAPE_KEYS_AND_MODIFIERS"

The design:

- **The rule.** What is baked is what the viewport shows in Rest Position, with the Armature off. Blender's FBX and glTF
  exporters do the same with Apply Modifiers on: they apply every modifier but the Armature, which goes out as weights
  (general knowledge, to check). So the Armature needn't be last in the stack.
- **Checks before the bake,** the job Check for game export's, which Collection Bake runs first (ROADMAP.md, item 6).
  They change nothing, and stop the bake with one list of everything to fix, each with what
  to do:
  - an armature that the collection uses is posed, at Pose Position with a bone away from its rest: set Rest Position,
    then bake again. An armature at Pose Position with no bone moved doesn't stop the bake;
  - the collection uses more than one armature;
  - a modifier or an Armature option that can't be exported: Corrective Smooth; Preserve Volume, Bone Envelopes and
    Multi Modifier; Cloth, Soft Body, Fluid and Dynamic Paint; Wave, Build, Explode, Ocean, Mesh Cache and Mesh Sequence
    Cache; Particle System and Particle Instance; a Curve, Hook, Lattice, Mesh Deform, Laplacian Deform, Warp or Surface
    Deform that the armature moves; a driver on a modifier's value. The user removes it, or applies it at the shape they
    want;
  - in a rigged collection, a mesh that doesn't follow the armature itself: it needs weights and an Armature modifier.
- **Applied at rest, and exported:** Array, Bevel, Boolean, Decimate, Edge Split, Mask, Mirror, Multiresolution, Remesh,
  Screw, Skin, Solidify, Subdivision Surface, Triangulate, Volume to Mesh, Weld, Wireframe; Cast, Displace, Shrinkwrap,
  Simple Deform, Smooth, Laplacian Smooth, and Curve, Hook, Lattice, Mesh Deform, Surface Deform and Warp when the
  armature doesn't move them; Data Transfer, Normal Edit, Weighted Normal, Smooth by Angle, UV Project, UV Warp, Vertex
  Weight Edit, Mix and Proximity. Collision changes nothing. The Armature goes out as the skeleton and the weights.
- **Geometry Nodes** are baked as the viewport shows them at the current frame: a check inside a node tree would need
  complex code for a rare case.
- **An object parented to a bone** gets that bone's vertex group, weighted 1, and the Armature, automatically.
- **After the modifiers are applied,** every vertex of a rigged mesh must still have a weight.
- **The joined mesh is triangulated** before the bake, so that the normal map matches the triangles an engine gets.
- **The normal map in both conventions:** built on the plugin's branch on 2026-12-08. Collection Bake saves each normal
  map as `_GL`, OpenGL, which the result's material links, and `_DX`, DirectX, its green flipped (the job's README, Good
  to know).
- **After the bake,** the result is checked against the originals at rest: the same shape, and a weight on every vertex
  of a rigged result.
- **To check first,** by an analyst: the export facts above against the FBX and glTF exporters' code and the engines'
  docs. Which modifiers and Armature options can't go out, linear skinning, and how engines triangulate.
- **Shape keys** come on top of this: the checks extend to them, by the questions below.

### What the script does with modifiers today

An analyst read `collection_bake.py` and Blender's source on 2026-12-07, with no shape keys and the armatures at rest.
The source was Blender's `main` of that day, not 5.2.3. Nothing below was probed: each case names the probe that settles
it.

- **The report names no modifier:** none applied or dropped, no level used, nothing about the Armature's settings.
- **The Armature** is removed wherever it is in the stack, and added back last with Blender's defaults (`clone_object`
  in `clone_objects.py`, and `attach` in `result.py`). Preserve Volume, the vertex group mask, envelopes and Multi
  Modifier are lost. An envelope-only rig gives an unweighted result without a warning, while README.md says the
  armature is kept.
- **No weight is checked after the modifiers.** The rigging test reads the original's modifiers before they are applied
  (in `clone_object`, before `apply_modifiers`). Boolean's cut vertices, in Exact and Manifold, have no weight, and
  Remesh keeps no UVs and no vertex groups. So a cut ring, or a whole remeshed part, stays behind when the armature
  moves, without a warning. Probe: Boolean Exact, Fast and Manifold on a rigged cube; count the vertices without a
  weight.
- **Solidify's rim** has no UV area. The script unwraps it, and says so, only when the rim is at least 0.1 % of the
  surface (`make_baked_uvs` in `uvs.py`); below that it stays silent. Probe: a grid with a checker texture and Solidify
  0.02 and 0.0005 thick, its renders compared from both sides.
- **Solidify's shells, Mirror's halves and Array's copies** each take UV space of their own in the baked map. That is
  inherent to one texture set, and the report shows the density.
- **Helpers baked as geometry.** Only Boolean operands are left out as helpers (`hidden_cutters`), when hidden or shown
  as Wire or Bounds. A target of a Shrinkwrap, Surface Deform, Data Transfer or Mesh Deform, an Array cap, a Geometry
  Nodes template or a particle instance object is baked in, even shown as Wire or Bounds, unless it is hidden, or the
  child collection that holds it is hidden or unticked. Probe: a Shrinkwrap target shown as Wire in the collection.
- **Generated coordinates slide with deform modifiers.** The script computes them from the deformed positions
  (`prepare_clone` in `clone_objects.py`). Blender takes them from the mesh before its deform modifiers. A material that
  uses Generated, or a procedural texture with no vector, then slides on a mesh with a Displace, Simple Deform, Lattice,
  Shrinkwrap or the like, without a warning. Probe: Noise on Generated with a Displace, renders compared.
- **Simulations likely bake unsimulated:** Cloth, Soft Body, Dynamic Paint, Fluid, and Geometry Nodes simulation zones.
  The clone's copy holds no cached frames. Probe: a Cloth plane cached to frame 30, baked at frame 30.
- **The viewport's levels** of Subdivision and Multires are baked, and the render levels ignored. Apply Modifiers'
  description says so, and README.md doesn't.
- **Drivers** are dropped with the clone's animation, and the "animated" warning looks only at actions and constraints.
- **Hair particles** are dropped without a warning.
- **Normals:** no conflict found. Unprobed: custom normals through the join when only some meshes have them.

### The questions of 2026-12-07, and the user's answers

Asked on 2026-12-07 with the lead's proposals, and answered the same day. The engine facts are general knowledge, for
the analyst's check above.

- **Bones per vertex.** Many engines keep 4 bone influences per vertex, and Unreal more. Subdivision and Data Transfer
  can raise a vertex's count above that, a Subdivision up to 16 bones at a quad's centre from corners of 4; Smooth
  changes no weight (measured 2026-12-08 in Blender 5.3.0). The user: "I would make another job to reweight the weights
  to have 4 bones at most. it can be a check box in collection bake that would do what the other job would do
  separately. Auto weight to 4 bones max." **Decided:** a job of its own keeps each vertex's 4 strongest bone weights at
  most (ROADMAP.md, item 5), and Collection Bake gets a checkbox that does the same, through the same shared code.
- **Mirror with its Vertex Groups option off,** on a rigged mesh: its mirrored half follows the other side's bones. The
  lead proposed a stop. The user: "A Mirror with its "Vertex Groups" option off . I dont know about it i need to
  unserstand it first. Add a poinnt in PLAN_SHAPE_KEYS_AND_MODIFIERS to teach me about that." **Waiting:** the lead
  shows it first (To show the user, below).
- **Weights that don't add up to 1.** Engines make each vertex's weights add up to 1, and whether Blender's Armature
  does is to check. The user: "I dont know yet. Maybe will do it in point 1 ?" **Waiting.** The job of the first
  question can make them add up to 1 as it limits them.
- **Viewport or render.** A new Subdivision has level 1 in the viewport and 2 for render, and the bake takes the
  viewport's. The user: "You say the bake takes the viewport. THen lets say to user that viewport and render differs and
  ask to make viewport the same as render before we proceed with baking." **Decided:** a modifier whose viewport and
  render settings differ, on or off, or in its levels, stops the bake, which asks to make the viewport's the same as
  render's.
- **A visible mesh that is also a Boolean cutter.** The user: "as you suggest". **Decided:** a cutter shown as Wire or
  Bounds, or hidden, by itself or by its collection, is left out, and one shown solid stops the bake to ask whether it
  belongs in the model.
- **A Mask modifier in Armature mode** shows the vertices of the selected bones only. The user: "as you suggest".
  **Decided:** it joins what can't be exported.
- **A modifier that changes a key's vertices,** such as Decimate, Weld, Remesh, Bevel or Edge Split by angle, Mirror
  with Merge, or a Boolean when the key moves geometry across the cutter: the key can't go out as a morph target. The
  user: "as you suggest". **Decided:** a stop that names the key and the modifier.
- **The engine imports the result's own normals and tangents,** as the normal map was baked against them, so the job's
  README would say so as an import setting. The user: "i dont know yet." **Waiting.**

### To show the user

- **Mirror's Vertex Groups option** (the user asked for it, above). When a Mirror makes the other half of a mesh, this
  option puts the new half's vertices in the groups of the mirrored names: a vertex in "Arm.L" lands in "Arm.R" on the
  other side, so the right arm follows the right bone. With the option off, the new half stays in "Arm.L", and both arms
  follow the left bone. Blender's manual says the mirrored group must exist on the mesh, even empty, and the option is
  on for a new Mirror: both to check. The lead shows it in Blender with pictures, an arm posed with the option on and
  off, before the user decides.

## Why cloning isn't enough

After cloning, the script applies the modifiers, joins the meshes and copies instances. Blender's shape keys survive
none of these by themselves. The script applies the modifiers key by key, and the join matches keys by name.

## The findings

The seven open in REVIEW.md on 2026-12-05, whole, as the lead wrote them from the reviews. All seven were already
on `main`. Each **Fix** is the proposal of that day, before the design questions below.

- [ ] **BAK-9 · An instance of a mesh with shape keys stops the script, or freezes the keys without a word · follows BAK-6 and BAK-7, generation 2** · `plugin/kve_automation/jobs/collection_bake/clone_objects.py` (`clone_instance`, `prepare_clone`) · measured · found 2026-12-04 by a reviewer (Opus)
  - **Defect.** An instance's mesh is taken as evaluated, and its shape keys still have the points from before the
    modifiers. `prepare_clone` writes them to the new mesh. The same on `main`.
  - **Scenario.** Probe: a collection instance of a cube with a key and a Subdivision stops with `RuntimeError:
    internal error setting the array`, and nothing is baked. Without a modifier that adds points, the bake is right at
    the key's value, and the result has no keys, though README.md says that shape keys are kept.
  - **Fix.** An instance is baked in the shape it has now, without keys. The report says so when the mesh has keys, and
    README.md too.
- [ ] **BAK-10 · A mesh that has the lower of two stacked keys but not the upper one gets the wrong shape, without a warning · follows BAK-7, generation 2** · `plugin/kve_automation/jobs/collection_bake/shape_keys.py` (`set_key_settings`, `joined_key_settings`) · measured · found 2026-12-04 by a reviewer (Opus)
  - **Defect.** For a key that a mesh lacks, the join fills its points with the basis. On top of another key, that
    undoes the other one. The same on `main`.
  - **Scenario.** Probe: one mesh has "Smile" and "Wide" relative to it, the other only "Smile", both at 0.5. The
    second is off by 0.5 where the keys move it by 1, and by 1.0 with "Wide" at 1. No warning, with and without a
    modifier, in both orders.
  - **Fix.** by the design the lead brings to the user: a check of the result's shape against the originals'.
- [ ] **BAK-11 · A modifier that mixes up the points keeps a shape key that tears the mesh** · `plugin/kve_automation/jobs/collection_bake/shape_keys.py` (`apply_modifiers`) · measured · found 2026-12-04 by a reviewer (Opus)
  - **Defect.** The script keeps a key when the modifiers give it as many points as the basis. Decimate does, and which
    point is which changes with the key's shape. The same on `main`.
  - **Scenario.** Probe: a sphere with a key that moves its upper half by 1, and Decimate at 0.3 and at 0.5. The result
    is right at 0 and at 1. At 0.5 its points are up to 0.6 to 0.7 off the original's surface, with a mean of 0.08 to
    0.14. No warning.
  - **Fix.** keep a key only if the modifiers keep which point is which, else the warning that it was lost.
- [ ] **BAK-12 · A key limited to a vertex group is wrong where a modifier renames or removes the group · follows BAK-7, generation 2** · `plugin/kve_automation/jobs/collection_bake/shape_keys.py` (`apply_modifiers`) · measured · found 2026-12-04 by a reviewer (Opus)
  - **Defect.** The result is weighted with the groups as they are after the modifiers, the original as they were
    before. With a Mirror, the mirrored half is in the other side's group, the same on `main`. With a group that is
    removed, the whole shape shows, which BAK-7's fix brought.
  - **Scenario.** Probe: half a grid with a Mirror, the key limited to "A.L": the mirrored half doesn't move, off by
    1.0 of 1.0. A Geometry Nodes modifier that removes the group, weights of 0.5: off by 0.5, where it was right at
    cc49b08. No warning in either.
  - **Fix.** by the design the lead brings to the user, and the group that is gone handled as before BAK-7.
- [ ] **BAK-13 · A key whose vertex group isn't on its own mesh stops working once another mesh has that group · follows BAK-6, generation 2** · `plugin/kve_automation/jobs/collection_bake/shape_keys.py` (`get_key_settings`) · measured · found 2026-12-04 by a reviewer (Opus)
  - **Defect.** Blender shows a key whole when its group doesn't exist. After the join the group exists, and that mesh
    has no weight in it. The same on `main`.
  - **Scenario.** Probe: two cubes with "Smile" at 1, limited to "Mouth", which only the first has. The second doesn't
    move, off by 1.0 of 1.0, without a warning.
  - **Fix.** a group that isn't on the mesh counts as none.
- [ ] **BAK-14 · When a lost key was under another key, the warning names only the lost one · follows BAK-7, generation 2** · `plugin/kve_automation/jobs/collection_bake/shape_keys.py` (`apply_modifiers`) · confirmed · found 2026-12-04 by a reviewer (Opus)
  - **Defect.** A key relative to the lost one falls back to the basis, so its own shape changes.
  - **Scenario.** "Wide" is relative to "Smile", and a modifier loses "Smile". The result's "Wide" holds Smile's shape
    too, and the report says only that "Smile" was lost.
  - **Fix.** by the design the lead brings to the user, or the warning names the keys on top.
- [ ] **BAK-15 · No test holds the two cases that a sequence of keys is kept or frozen for · follows BAK-7, generation 2** · `plugin/kve_automation/jobs/collection_bake/tests/test_collection_bake.py` (`test_shape_keys_that_play_as_a_sequence`) · confirmed · found 2026-12-04 by a reviewer (Opus)
  - **Defect.** It has a sequence alone, with a modifier, and on the second mesh. Not on the first with a second mesh
    that has no keys, where it is kept, nor with one that has, where it is frozen.
  - **Scenario.** `can_play` could become "only one mesh" or "the first mesh has keys", and the test would still pass.
  - **Fix.** the two cases, each measuring the shape.

**An eighth finding, not in REVIEW.md:** the script doesn't rename the bases before its join
(`bpy.ops.object.join()` in `merge`, `bake.py`). So case 8 of the Join table below should reach the result: an extra
key that does nothing. Read in the code, not run.

Shape keys had findings in every review round since the fourth, each a new case (the fifth round's log, in the
REVIEW.md of `agent-workflow`). So the work starts with the design questions below, not with a fix per case (AGENTS.md,
Rethink the design when fixes chain).

### Fixed already, on `agent-workflow`

Four earlier findings on shape keys were fixed on `agent-workflow`. They stay in its REVIEW.md, beside the code they
changed. `scripts/review_lookup.py <ID>` prints each whole entry.

- **BAK-5:** a key's value outside 0 to 1 was lost when the mesh had a modifier. The range is now set to −10 to 10
  first, the widest that Blender allows.
- **BAK-6:** keys of the same name in two meshes were mixed into a value that neither had. The result now takes the
  first mesh's value and range, and the report warns. A question below asks whether the first mesh is the right one.
- **BAK-7:** a key that was switched off came back on when only a later mesh had it. `get_key_settings` now reads all
  the settings of a mesh's keys, and `set_key_settings` puts them back, the vertex group and the relative key included.
  A sequence of keys is kept only where Blender's join can play it, and else frozen in with a warning.
- **BAK-8:** two warnings on shape keys named the clone instead of the user's object. They name the original now.

The PLAN.md of `agent-workflow` also said that the result's keys have no vertex group and no relative key of their
own. That was a design of 2026-12-04 that wasn't built. The first question below asks for it again.

## The questions for the user

Each has its options, and what the lead would do.

- **May the keys of the result lose their vertex group and their "Relative To" key?**
  - **Yes:** their effect is worked into the shape, on the script's copy, before anything else. The result has the
    same shape at every value, and its keys can still be moved. But their vertex group is empty, and all are relative
    to the basis. It should settle BAK-10, BAK-12, BAK-13 and BAK-14 at once, with less code than now. The originals
    stay as they are.
  - **No:** each case is fixed by itself, with more code. The keys keep both fields where the result can hold them.

  *The lead: yes.* Cases 5 and 6 of the Join table below are what "yes" fixes. Each key would become Basis + weight ×
  (key − its Relative To key), relative to the Basis, with no group. The exporters give one more reason: glTF ignores
  both fields, and FBX writes the group's weights where engines may not read them.
- **What about an instance of a mesh that has keys?** Today the script can stop with an error (BAK-9).
  - **Keep its keys,** by treating it as an ordinary mesh at the instance's place, if that takes little code.
  - **Bake it in the shape it has now,** without keys, and say so in the report.

  *The lead: keep them if it takes little code, else the current shape and a line in the report.*
- **What about a modifier that mixes up the points, such as Decimate?** Today the key is kept, and the mesh tears
  between 0 and 1 (BAK-11).
  - **Drop the key,** with the warning that it was lost.
  - **Keep it,** with a warning that it tears.

  The other options, when a modifier and a key conflict:
  - **Freeze all keys:** the current shape is baked in. It already exists as Keep Shape Keys turned off, and loses
    every key, not only the broken one.
  - **Stop with an error** that names the modifier and the key. Nothing is baked until the user changes the scene.
  - **Leave that modifier out.** The keys are right, but the shape isn't: no bevel, no mirrored half.
  - **Rebuild the key by following the surface,** like the Surface Deform trick for the clothes. It would keep keys
    through Decimate, Remesh, Bevel and Weld. It is the most code and only approximate. It can't work for Mirror,
    since the mirrored half has no surface of its own to follow. Not tried, so this is an expectation.
  - **The user fixes the scene,** told how in the README: apply the Mirror before making the keys, keep those keys
    symmetric, and don't Decimate a mesh whose keys should be kept.

  **How to find the tearing cases:** show the key at 0.5 and compare with the halfway blend of 0 and 1. A key that
  differs by more than a small margin is dropped with the warning. This costs one evaluation per key, and finds every
  modifier of this kind, not only Decimate.

  *The lead: drop it, and find the cases with the check at 0.5. Add the README note on Mirror, Decimate and the
  clothes. Following the surface is a ROADMAP candidate, if the user ever needs it.* Example 7 needs a margin to be
  decided: Shrinkwrap is 0.187 off at 0.5, Solidify 0.001. The margin decides whether Shrinkwrap keys survive: a
  fraction of the object's size, or a setting. Keeping the Shrinkwrap live, as the script keeps the Armature, works only
  when its target isn't in the baked collection.
- **Shape keys of the same name on two meshes, set differently:** the result uses the first mesh's settings, and the
  report says which. The lead decided it, and it is built (BAK-6). Is that right, or should it be another mesh's?
  Blender's own Join takes the active object's settings, without a warning (case 1 of the Join table).
- **Four proposals from the talk on 2026-12-05:**
  - **The finding on bases with other names** (above): record it in REVIEW.md, and fix it with the others. *The lead:
    yes.*
  - **Keys for the clothes, made by the script:** set each key name to 1 across the whole collection, and give a key of
    that name to every mesh that moves, through its Shrinkwrap or Surface Deform too. It would spare making each key by
    hand on every piece of clothing. Not tried. *The user, 2026-12-05: required (What the user needs, above).*
    *The user, 2026-12-07: by a job of its own, Copy shape keys, before the bake (What the user needs).* So what
    follows, written for a bake that made the keys, is for that job to decide when it starts (ROADMAP.md, item 4):
    - which mesh is the main one: the one with keys, and what happens when several have keys;
    - which meshes follow: every other mesh, or only those near the main one;
    - a mesh with keys of its own, such as a face: it keeps them, and gets the main mesh's too;
    - the way: a Surface Deform bound to the main mesh at rest, its key at 1, then Save as Shape Key, after the
      modifiers are applied and before the join. Example 9 measured it: the shirt kept its gap, +0.045 at 0.5;
    - keys relative to another key, keys limited to a vertex group, and drivers on the main mesh's keys;
    - a mesh far from where a key moves, such as a shoe under a belly key: it should bind to the nearest faces and stay
      still. Not measured.
    - a piece of clothing wrapped onto the main mesh by a modifier of its own, such as a Shrinkwrap targeting the body,
      when the main mesh's keys aren't all at 0 as the script runs. The clothing may then be applied around the body's
      shape at those values, and a key made from the body at rest would count that shape a second time. Not measured:
      a probe first, with a key at 0.5. If it does, the options:
      - **the script sets the main mesh's keys to 0** on its copy before it applies the other meshes' modifiers, and
        gives the result the values the user set;
      - **the script bakes at the values the user set,** and says in the report that the clothes were fitted to them.

      *The lead: set them to 0 on the copy, if the probe shows the problem.* Added on 2026-12-05, from the talk on a
      main mesh with keys and no modifiers, joined with meshes that have modifiers and no keys.
  - **An option to keep the meshes separate:** bake as today, then split the result by the object each face came from,
    with Separate. *The lead: only if the user needs modular characters, as an item of its own.*
  - **The scope in the docs:** write "game-ready meshes" in `plugin/kve_automation/jobs/collection_bake/README.md` and
    DECISIONS.md. *The lead: yes.*

## The examples

`plugin/kve_automation/jobs/collection_bake/examples/shape_key_examples.py` builds ten examples of meshes with shape
keys and modifiers, each in a collection of its own, with a label above each. They are the scenes for this item's
tests. A build matched the file the user saved with them on 2026-12-05, but for one key's value and the keys picked in
the lists. Only example 7 was baked with the script. The other outcomes come from the probes below and from the
findings above.

No rule of `.claude/rules/` is written for the examples' scripts yet: `python.md` and `docs.md` cover them, and
`blender-scripts.md` doesn't (its `paths:` and its test take a job's modules and the shared ones, not an
`examples/` folder). This branch decides
whether they get one, as they run in the user's open file (the eleventh review of `agent-workflow`, 2026-12-05).

| Collection | What it shows |
|---|---|
| 1 Decimate tears | The key is kept, and tears the mesh: 1.5 to 1.7 off at 0.5 (BAK-11) |
| 2 Mirror merge | "Smile" is kept. "JawSideways" moves the middle off the mirror line, so it is dropped: 35 points, then 37 |
| 3 Mirror + vertex group | "BrowUp" is limited to Brow.L. The mirrored brow is in Brow.R, so it stays down in the result (BAK-12) |
| 4 Bevel by angle | "FoldMore" is kept. "Unfold" flattens the fold, which loses its bevel, so it is dropped: 24 points, then 15 |
| 5 Weld | "Open" pulls the seam apart, so it is dropped: 20 points, then 24 |
| 6 Subdivision + Solidify | The key is kept and right: 0.001 off at 0.5 |
| 7 Shrinkwrap | The key is kept. In between, the strap sinks into the ball |
| 8 Body + shirt, no key | The belly goes through the shirt, before the bake and after |
| 9 Body + shirt, matching key | The shirt's "Belly" was made with Surface Deform, and the body's drives it |
| 10 Instance of a mesh with keys | The script stops with an error (BAK-9) |

## Which modifiers conflict with keys

Each setup had one mesh with one key. A probe compared what Blender shows at 0.5
with the halfway blend of 0 and 1, which is what the script's rebuilt key gives.

| What happens | Modifiers |
|---|---|
| The key tears the mesh between 0 and 1, without a warning | Decimate Collapse only: up to 2.16 off at 0.5 (BAK-11) |
| The point count changes, so the script drops the key and warns | Mirror with Merge when the key moves points off the mirror line. Bevel or Edge Split by angle when the key crosses the angle limit. Weld when the key brings points within the distance or pulls welded ones apart. Decimate Planar. Remesh |
| The key is kept and right | Subdivision, Solidify, Triangulate, Displace, Decimate Un-Subdivide. Mirror when the key leaves the middle line where it is. Bevel, Edge Split and Weld while the key stays within their limits |
| Right at 0 and 1, off in between, without a warning | Modifiers that move points along curves: Shrinkwrap 0.045 to 0.605, Simple Deform 0 to 0.105, Cast 0.011, by setup |

The Armature modifier isn't affected: the script keeps it live on the result. For the user's character, Mirror is the
one to watch, with keys that move the middle of the face sideways.

### Example 7, baked with the script

The script keeps "Slide" and gives no warning.
- The result is 0.136 off at 0.25, 0.187 at 0.5, and 0.136 at 0.75. At 0.5 the strap is 0.162 inside the ball.
- In the original, Blender mixes the keys first and runs the modifiers after. At 0.5 the strap is halfway, in the air,
  and the Shrinkwrap lays it on the ball.
- In the result, the Shrinkwrap is applied. The key moves each point in a straight line, and a straight line between
  two points on a ball goes through it.
- Engines blend morph targets in straight lines too, so no baked key can follow the ball.
- The same holds for every modifier: exact when each new point is a fixed mix of the old ones (Subdivision, Mirror,
  Triangulate), off when the modifier moves points along curves (the table above).

## What Blender does with keys

- **Apply refuses every modifier on a mesh with shape keys.** Blender said "Modifier cannot be applied to a mesh with
  shape keys" for all 12 tried: Subdivision, Mirror, Solidify, Triangulate, Weld, Shrinkwrap, Simple Deform, Displace,
  Cast, Smooth, Lattice and Wave. Only Apply as Shape Key and Save as Shape Key work on such a mesh. The script works
  around it in `apply_modifiers`: one mesh through the modifiers per key, with Shape Key Lock, then the keys rebuilt.
- **A key added from Python starts at the value 1.0.** The script copies each key's value from the original, so this
  doesn't affect it.
- **Join keeps only the active object's modifiers,** and they then act on the whole joined mesh. It drops the other
  objects' modifiers without applying them. A cube with a Subdivision and a half-plane with a Mirror were joined. With
  the cube active, the half-plane lost its Mirror and was subdivided. With the half-plane active, the cube lost its
  Subdivision and was mirrored 6 m away.
- **A key's Vertex Group field** scales the key's movement by each point's weight in the group. The key still stores
  every point.

### Join and shape keys

Without modifiers, A being the active object:

| Case | What Join gives |
|---|---|
| 1. A and B both have "Smile", set differently | One Smile moves both. A's value and range win, without a warning |
| 2. A has "Smile", B has "Blink" | Both are kept. Each moves only its own part |
| 3. Only A has keys | B's part moves with none of them |
| 4. Only B has keys | The keys are kept, with a Basis |
| 5. A has "Wide" relative to "Smile", B only "Smile" | With both at 1, B's part moves 0 instead of 0.5 (BAK-10) |
| 6. A's "Smile" is limited to "Mouth", B's isn't | B's part doesn't move: it has no weight in Mouth |
| 7. B's key has a driver | The driver is lost |
| 8. A's basis is "Rest", B's is "Basis", and B's keys are a sequence | B's basis becomes an extra key "Basis" that does nothing. B's keys become relative keys |

- Every key of the result stores a position for every point. Join uses no vertex groups.
- Where a mesh lacks a key, Join writes that mesh's Basis into it. That means "don't move" only for a key relative to
  the Basis, which is why case 5 breaks.

### Blender's exporters

Read in the add-ons bundled with Blender 5.2.3, not run:
- The FBX and glTF exporters both have "Apply Modifiers", described as "WARNING: prevents exporting shape keys".
- glTF writes each morph target as the key's points minus the Basis. It ignores the key's vertex group and its
  Relative To.
- FBX writes each key's difference from its Relative To key. It writes the group's weights into the field FullWeights,
  which normally holds the percentages of in-between shapes. No engine was tried.

### A result kept in pieces

Two abilities, measured:
- Two objects whose materials point at one image bake into it in one bake call, each into its own UVs.
- Separate keeps every shape key on each piece. A key moves 0 on the piece it doesn't belong to.

### The clothes

Clothes don't follow the body's keys by themselves. A mesh without a key gets "don't move" for it in the
join, as with Blender's own Join. The user was told to give each piece of clothing a key of the same name first: a
Surface Deform bound to the body, the body's key at 1, then Save as Shape Key, renamed to match. A note on this would
belong in `plugin/kve_automation/jobs/collection_bake/README.md`. Measured as the smallest gap from the shirt to the
body, where a negative gap is the body poking through:

| | Belly 0 | Belly 0.5 | Belly 1 |
|---|---|---|---|
| Example 8: the shirt has no key | +0.050 | −0.102 | −0.221 |
| Example 9: the shirt's "Belly" from Surface Deform | +0.050 | +0.045 | +0.046 |

Transfer Shape Key copies point by point, so it needs two meshes with as many points. Not measured.
