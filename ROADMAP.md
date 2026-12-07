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
  the next bake, or until Blender is closed, and isn't saved in a file:
  - one line with the result, such as "Done: Hero_baked, 2 warnings", which the status bar shows too;
  - the warnings, each with an icon, in a list that scrolls. Selecting one shows its full text;
  - the details, in a section that starts closed: what was baked, and how sharp each texture was before and after;
  - a Copy button, which puts the whole report on the clipboard.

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

| Done | # | Item | Why | Approach | Effort |
|---|---|---|---|---|---|
| [ ] | 2 | **Shape keys and modifiers in `collection_bake.py`** | The user's case: a body and a face with shape keys, joined with the clothes and baked into one texture set, the joined meshes following the main mesh's keys. Seven findings are open on it, one of them Medium. Before the plugin | On a branch of its own, whose PLAN.md is `PLAN_SHAPE_KEYS_AND_MODIFIERS.md`, already written: the user's needs, the findings BAK-9 to BAK-15, the questions to decide first and what was measured. It becomes PLAN.md in the form of `.claude/skills/delegate/PLAN_TEMPLATE.md`, and its findings go back into REVIEW.md, with their IDs (AGENTS.md, Every branch has a PLAN.md) | L |
| [ ] | 1 | **Turn the repository into a Blender plugin** | The user's plan. Today a person opens a script in the Text Editor, types its settings at the top and presses Run Script. A plugin is installed once, and its settings are in Blender's own interface | On a branch of its own, with a PLAN.md the user approves first. What the user decided, and what to research: **The plugin**, above. What it changes besides the code: the one-file rule (`.claude/rules/blender-scripts.md`), how the tests load the code and set its settings (`run_tests.py`, `collection_bake/tests/bake_test_case.py`), README.md's How to run a script and Adding a script, and the finding prefixes (REVIEW.md and its template) | L |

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
