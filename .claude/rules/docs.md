---
paths:
  - "**/*.md"
  - "**/*.py"
  - "**/*.ini"
  - "**/*.toml"
---

# The docs: where each fact goes, and how to write it

The rules for every doc, docstring and comment (AGENTS.md, Working on this project, points here).

## Keeping the docs current

The READMEs are for people, AGENTS.md for agents changing this project. With every change (a job, a setting, a fix, a
fact learned about Blender), add a short note where it belongs, in the same change, and only there (AGENTS.md, Say each
thing in one doc). Fix or delete notes that turn out wrong rather than adding a contradicting one.

A change of what a job's panel shows, or of what the job does as the pictures of its README show, retakes those
pictures in the same change, as it keeps the README's text current. No README's picture shows the plugin's dropdown of
jobs open. How to take the pictures: the `blender-check` skill, Checking the interface.

| Kind of knowledge | Where it goes |
|---|---|
| What a job does, how to run it, what it includes and can't do exactly | **The job's README.md** |
| What a setting does | **The description of its property**, in the job's settings. The README lists only those people change most |
| How the plugin or a job works around Blender: what only whoever maintains it needs | **A comment** beside the code it explains |
| How to install the plugin and work on it, the list of jobs, the editor setup, how to run the tests, how to add a job | **README.md** at the root |
| What every agent needs, whatever it works on | **AGENTS.md**, kept within its byte budget (`AGENTS_MD_BUDGET` in `tests/test_docs.py`) |
| What the user settled for the whole project: a won't fix, a rule or a choice. What goes in, and who may change it: DECISIONS.md's introduction | **DECISIONS.md** |
| Work still to do, ideas, follow-ups | **ROADMAP.md**. Who approves its rows and checks them off: its header |
| The plan of the branch in progress: where the work stands, its steps, the questions, proposals and checks waiting for the user and those the user answered, and the lead's architectural decisions. What of the reviews goes in it: AGENTS.md | **PLAN.md**, the lead's, from `.claude/skills/delegate/PLAN_TEMPLATE.md` (AGENTS.md, Every branch has a PLAN.md) |
| A rule only some files need | A path-scoped rule in **`.claude/rules/`**, listed in AGENTS.md (Working on this project) |
| A procedure only some work needs | A **skill** in `.claude/skills/`, named in AGENTS.md where the work comes up |

Open work lives in [ROADMAP.md](../../ROADMAP.md): check it before proposing improvements. How a new idea is tried in
the branch first, or proposed for ROADMAP.md: the `delegate` skill's What looks like a ROADMAP proposal
(`.claude/skills/delegate/SKILL.md`).

## Writing docs and comments

Docs, docstrings, comments and the messages the plugin and the tooling print are read by people and agents who didn't
write the code, often in a hurry. Write them so that one reading, top to bottom, is enough:

- **Subject and verb first.** Say who or what does what: "The job deletes the previous result, unless you choose
  STOP", not "Deleted, unless STOP is chosen: the previous result".
- **One idea per sentence.** Split a sentence that chains clauses with colons or semicolons into several sentences, or
  into a list.
- **At most one parenthetical per sentence.** Give the others a sentence of their own, or drop them.
- **Name what you mean.** Write "the clone" or "the original" instead of "it", "one" or "theirs" when the reader
  would have to look back to know which.
- **Plain words.** "With very many small islands, the job lowers the padding", not "Padding degradation under high
  island counts". People who read the READMEs and the settings know Blender, not programming.
- **The main point first.** A docstring opens with what the function does, returns and raises. Reasons, history and
  REVIEW.md IDs come after that, or in a comment beside the line they explain.
- **Lists for parallel cases.** Put three or more cases, steps or exceptions in a list, not in one long sentence.
- **No filler.** Leave out "note that", "it's worth noting", "simply", and words that only add emphasis.
- **Outcome lines say what happened.** Each line that the plugin or the tooling prints about an outcome, a hook's note
  included, says exactly what happened in that case. Cases that differ get lines of their own, never one generic line.
  A run that ends with a result prints one for every outcome, a success included. A hook stays silent on a call that
  needs no note and no refusal.

Rewriting for style never changes what a sentence claims. Reviews check each claim against its test, so the new
wording must say exactly what the old one did. This applies to the text you write or change. Don't rewrite untouched
text only for its style: a rewrite can change a claim, and it adds noise to the diff. What reviews report of a
sentence: `.claude/agents/reviewer.md`, What to hunt for.
