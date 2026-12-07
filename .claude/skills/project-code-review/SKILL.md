---
name: project-code-review
description: Use to review this repository and record the findings in REVIEW.md, after a step of the lead's loop, or a group of small steps (the `delegate` skill), or when the user asks for a review of the whole project or an area of it. Covers splitting the review by area, verifying findings, and writing them in the template's format (severity sections, one checkbox entry each, appended, never replacing earlier findings). Fixing findings is the address-review skill.
---

# Project code review

Findings live in `REVIEW.md` in the repo root, tracked in git. Its format is
[TEMPLATE.md](TEMPLATE.md) in this folder: read it before writing anything. The built-in
`code-review` skill reviews a diff (uncommitted changes, a branch, a PR); use this skill for a review of code that
isn't a diff, and whenever findings are to be recorded in `REVIEW.md`.

`REVIEW.md` is the memory per branch (AGENTS.md, Reviews go in REVIEW.md).

**No reviewer runs a test,** of either suite, and no test settles a suspicion, in a review through the built-in
`/code-review` too (AGENTS.md, Running the tests). The suspicions that reading can't settle are settled as in step 4
before anything goes in `REVIEW.md`. Whether a test fails without its fix and passes with it is judged by reading it,
or, where reading can't settle it, with a scratch probe (below); never by running the test.

**Every finding is settled before it is written, none recorded as a guess.** The lead agent (the one running this skill)
assesses every report and settles each suspicion as right or wrong, by reading the code, or, where reading can't settle
it (whether a defect bites in Blender, whether a test or a fix holds up there), with a **scratch probe**: temporary code
written for it. **Who settles what** says who writes and runs it, and where. Only suspicions settled as right go in
`REVIEW.md`. Reviewers don't probe (`.claude/agents/reviewer.md`): the lead agent settles every suspicion anyway, so it
would have to read each reviewer's probe closely and often run it again. Each probe in Blender starts a Blender of its
own, so one probe's leftovers or crash never reach another, and a review's probes may be split across runners.

**Who settles what.** In a review, this list decides who probes, over AGENTS.md's "Keep it yourself":

- **The lead agent keeps the judgment:** whether a suspicion is a defect, its severity (`.claude/agents/reviewer.md`,
  Five severities), and whether DECISIONS.md settles it. It reads the lines each suspicion quotes itself.
- **It also keeps the probes only the main session can run:** what its hooks do, what its own tools return to it,
  such as Read's output or a TaskStop, and what a subagent is given or can do. Only the lead can start an agent for
  such a probe: the runner has no Agent tool.
- **Every other probe goes to the `runner` agent,** gathered in one brief per runner (the `delegate` skill, Which agent
  for what). The lead writes each probe or gives its outline: what to build, what to measure, which result settles it.
  It reads the code of each probe the runner wrote from an outline (`.claude/agents/runner.md`, Report), then what it
  measured, before settling the suspicion: the reason reviewers don't probe applies to the runner's probes too.
- **The developer settles nothing here.** When it addresses a finding, its failing test checks the finding again
  (the `address-review` skill, step 2). A new problem it reports is settled as a reviewer's suspicion is. If the lead
  and the developer disagree, they debate it (SendMessage), then the lead writes it or rejects it.

**How a probe runs,** whoever runs it, is in the `blender-check` skill, which the runner loads. It has no window, unless
the suspicion is about an interface (that skill, Checking the interface).

**Not verified is only for what can't be checked here,** never a way around a probe. If a scratch probe could check a
suspicion, the lead agent has it run (**Who settles what**): the suspicion becomes a finding or is dropped. Only when a
limitation makes that impossible (another OS, hardware or a Blender version that isn't here, something that only a
person can do, as a check of the interface can't) does it go in the review log's entry under **Not verified**
(TEMPLATE.md), not in a section of findings. Code that is long or tedious to probe is not a limitation.

## Scope

- **A round of the lead's loop** reviews the change since the last review. The lead commits before each review, so
  the round's diff runs between two commits: `git diff <last> <this> -- . ':(exclude)PLAN.md'`, from the commit the
  last review saw to the one made for this review. The review log's **Scope** names both (TEMPLATE.md). The lead may
  group small consecutive steps of PLAN.md into one review, so that a review is neither bloated nor trivially small:
  it judges the size.
- **"This branch against main"** (or any branch against another) means **only the diff**:
  `git diff main...<branch> -- . ':(exclude)PLAN.md' ':(exclude)REVIEW.md'`, the changed lines and what they directly
  affect. With the branch checked out,
  `git diff $(git merge-base main HEAD) -- . ':(exclude)PLAN.md' ':(exclude)REVIEW.md'` and `git status --short` add
  its uncommitted work and new files. REVIEW.md is read as the record (step 1), not as a change: in the whole branch's
  diff it would be the whole file. A round's diff keeps it, as its newly checked entries are the resolutions step 2
  rechecks.
- Either way, each reviewer's brief names the command that prints its diff, and the reviewer reads the diff from it:
  no pasted hunks, and no whole files to sweep for unrelated issues. Every diff command leaves PLAN.md out, and a
  PLAN.md that `git status --short` lists is never read (`.claude/agents/reviewer.md`, Review blind). Only the
  REVIEW.md resolutions whose fix is in that diff are rechecked (step 2).
- **A whole-project review**, or an area of it, only when the user asks for that.

## REVIEW.md: append or create

- **If `REVIEW.md` exists:** keep everything in it. Append each new finding at the end of the
  severity section it belongs to (High, Medium-high, Medium, Low-medium, Low), add an entry to
  the review log and the round's rows to the table under `## Reviews by model` (step 6), and update the status table
  and the header's **Last used**. Never delete, reorder or rewrite existing entries. A finding is never located in
  PLAN.md, as no file that outlives the branch points into it (AGENTS.md). The lead corrects PLAN.md without one.

  A change of TEMPLATE.md's explanations or section titles goes into REVIEW.md in the same commit.
  `tests/test_review.py` compares those parts of the two files: the header, the section titles, and the explanation
  of the table by model, with its table's header row. Never truncate `REVIEW.md` on your own: a cleanup is the
  user's to start (AGENTS.md, Reviews go in REVIEW.md).
- **If it doesn't exist:** create it from [TEMPLATE.md](TEMPLATE.md) (keep the explanations and
  the five severity sections, drop the example entries), restore its **Last used** from git history
  (**Numbering a new finding**), then add the findings the same way.

Each finding is one entry starting with a checkbox, checked once resolved, with a resolution line as REVIEW.md's header
says (TEMPLATE.md). The resolution gives the evidence and no commit hash, as branches are squashed into main.

## Findings no longer in REVIEW.md

An ID cited in code, tests or docs but missing from `REVIEW.md` is no dangling reference: REVIEW.md's header says why,
and how to get its entry (TEMPLATE.md, Findings no longer here). `.claude/agents/reviewer.md` (Before reviewing) says
what a reviewer reports of that, and of an old resolution's commit hash that no longer resolves.

## Numbering a new finding

The **Last used** line in `REVIEW.md`'s header holds the last number for each prefix. Take the next one for the
finding's area, and update that line in the same edit as the entry. A new prefix starts at 1 and is added to the
header's **IDs** and to that line, in TEMPLATE.md too. Go by the line, not by the entries: a cleanup removes most of
them, and a reused number would make the lookup above return the wrong entry. Only adding a finding raises the line,
and a cleanup leaves it as it is. Nothing lowers a committed number; dropping a finding before committing it undoes its
change.
The lead keeps the line at the highest number ever used for each prefix, in the file or in its git history, as
`tests/test_review.py` checks. `.venv/bin/python scripts/review_lookup.py --last-used` prints the highest numbers
committed.

**Two branches can pick the same number.** Both edit that one line, so the branch that merges second gets a git
conflict, even for different prefixes. When both raised the line to the same numbers, git merges it without a
conflict, and the same ID then names two findings, which `tests/test_review.py` reports: so before merging main,
compare main's **Last used** with the line this branch started from. Either way, that branch recalculates: it goes on
from the counters merged in main, renumbers the findings it added, and adjusts every reference to them, in
`REVIEW.md`, code, tests and docs. Main's findings keep their numbers. A reference may use the same ID as one of main's
for a different finding, so take the ones to change from what this branch added, before merging main:
`git diff main...HEAD`.

**If `REVIEW.md` is missing,** a new file from the template starts every counter at 0, and going on from there would
reuse numbers. Before writing any finding, run `.venv/bin/python scripts/review_lookup.py --last-used` and put what it
prints in the new file's **Last used**; a prefix it leaves out stays at 0. Only what was committed counts. In a shallow
clone it refuses, because the history isn't there, so stop and tell the user. `tests/test_review.py` fails while
`REVIEW.md` is missing, which says the file has to come back.

## Reviewing

**Read `DECISIONS.md` (repo root) first, then `REVIEW.md`.** A finding that contradicts a decision is dropped as
DECISIONS.md's introduction says. Name any finding dropped this way in one line of the review log, with the decision's
title. A review never edits or removes a decision on its own (**Resolving**, below).

1. **The reviewers read the existing `REVIEW.md`** before reviewing any code, so that nothing is reported twice, as
   their rules say (`.claude/agents/reviewer.md`, Before reviewing). If it doesn't exist, the lead creates it first, as
   **REVIEW.md: append or create** says, with its counters restored.
2. **The reviewers recheck the resolved entries in scope** by reading (all of them for a whole-project review; for a
   branch or a round, those whose fix is in the diff), as their rules say (`.claude/agents/reviewer.md`, Rechecking a
   resolution), and the lead settles what they report as in step 4. If a resolution isn't satisfactory, don't uncheck
   or rewrite the old entry: add a new finding (next free ID, in the severity it deserves) that names the old ID and
   says what is wrong with the resolution, and add one list item under the old entry, if it is still in the file:
   `- Questioned by <new ID> (<date>).`, indented as the entry's other items (TEMPLATE.md). Follow-up findings have
   their own rules: see **Follow-up chains** below.
3. **Split the work by area** and start one reviewer per area as the `reviewer` agent. Its file,
   `.claude/agents/reviewer.md`, holds its tools and its own rules, so the brief doesn't send it to this skill. Give
   each reviewer:
   - its area: the files to read in full, or for a branch or a round the command that prints its diff (**Scope**);
   - for a step of PLAN.md, or a group of steps, each step's text as the user approved it, taken from the first commit
     of PLAN.md that holds it, and quoted whole and word for word. PLAN.md changes after the approval, and the lead's
     notes join the step there. The user's later instructions that change a step join it, each quoted word for word
     with its date. The brief gives the user's approved text and later instructions, never the lead's account or its
     view of how well it was done (`.claude/agents/reviewer.md`, Review blind). A step that does less than its text
     promises is a finding like any other, which the lead settles (step 4);
   - the script's README.md as context: what it promises its users. AGENTS.md is loaded for it already, and the brief
     adds only what the `delegate` skill says;
   - what to look for beyond its rules, if anything;
   - the findings in its area, by ID, whose resolutions it rechecks (step 2), and the review log's lines on what was
     found fine, settled as wrong or named not worth a fix, so it doesn't report them again;
   - the generation of each finding that questions a resolution (**Follow-up chains**).
4. **Settle every suspicion yourself** (**Every finding is settled before it is written**, above), the developer's new
   problems included (**Who settles what**): read the lines each one quotes; probe those reading can't settle, as **Who
   settles what** says. Mark each finding *confirmed* or *measured*, drop the ones settled as wrong (the review log's
   entry says which, and why), and put the ones a limitation keeps from being checked under **Not verified**. A real
   suspicion that is a very unlikely case whose fix needs complex code isn't written as a finding: the review log names
   it as not worth a fix (AGENTS.md, Keep it simple). Merge duplicates into one entry, its title line naming both
   reviewers and their models, and check every finding against `DECISIONS.md` and the `REVIEW.md` entries it touches
   once more before writing it.
5. **Write** each new finding as one entry in its severity section, after the entries already there, using the next free
   ID for its area (**Numbering a new finding**). Its title stays on one line and ends as TEMPLATE.md's Found by says.
   Never delete, reorder or rewrite existing entries. If a new finding changes the picture of an old one, add a note
   under the old entry.
6. **Log the review**: append an entry to the review log with the lines of TEMPLATE.md's entry, add the round's rows to
   the table under `## Reviews by model`, and update its **Total** row (TEMPLATE.md). Then update the status table.
7. **Go on with the loop** (the `delegate` skill, The loop is the lead's): give the new findings to the developer, but
   for a trivial one (the `address-review` skill, Show the plan first), then review the fixes, without asking the user.

   **A round looks converged** when its findings are only Lows, about 5 to 7 at most, or none, on code, tests or docs
   alike. The developer fixes them in one batch, with no new round. What counts is the findings, not the number of
   review rounds. The reviews run in this flow:
   - **For each step, or group of small steps:** the developer implements it, and a Sonnet round reviews the step's
     diff, every reviewer on its file's model. The developer fixes the findings, and Sonnet rounds review the fixes
     until one looks converged. The developer fixes that round's findings. The step's reviews are then done, and the
     loop goes on with the next step.
   - **After the last step:** an Opus round, the lead passing `model: opus` on each Agent call, reviews "the entire
     branch diff against main". While a round of the entire branch doesn't look converged, the developer fixes its
     findings, Opus rounds review the fixes until one looks converged, the developer fixes that round's findings, and
     an Opus round reviews the entire branch again.
   - **The reviews converge** when an Opus round of the entire branch looks converged, the first such round included,
     and the developer has fixed its findings. Then the lead asks the user, in one message, everything waiting in
     PLAN.md, Waiting for the user (step 8). It tells the user the reviews converged, with the totals and the most
     severe findings. It gives the decisions taken alone in the user's name, which the user agrees with or not. It reads
     them whole from PLAN.md's The lead's decisions and from this branch's entries of `REVIEW.md`: each round's log and
     the resolutions. REVIEW.md is larger than a read of the lead's may return (AGENTS.md, Delegating to subagents), so
     an analyst lists the choices taken in the user's name in those entries, the developer's included, each with the
     lines it is on, and the lead reads those lines. It recaps the user's answers, and names the decisions still
     waiting. It also recaps the won't fixes the user agreed during the loop, and the findings they moved to
     ROADMAP.md: each was asked at once (the `address-review` skill, step 7), so none is still open. After a failed
     final check, the `blender-check` skill's When the final check fails says what follows.

   The user decides: another round, or the final check (AGENTS.md, Running the tests) and then the squash merge.
8. **Propose to the user** what the review brings up for later and for good, with the other decisions asked when the
   reviews look converged (step 7). A proposal that the next step needs is asked at once (the `delegate` skill, The
   loop is the lead's). Until then it waits in PLAN.md, Waiting for the user:
   - a `ROADMAP.md` item for each simplification or follow-up worth doing later that the branch can't take on (the
     `delegate` skill, What looks like a ROADMAP proposal). A leftover in the branch's own code is fixed in the branch
     instead (the `delegate` skill, The loop is the lead's);
   - a `DECISIONS.md` entry only for a decision of the user's that would stop reviewers raising the same finding
     again, never for a false finding (the `address-review` skill, Recording decisions);
   - the reviewers' **Unspecified** items, what no doc decides (`.claude/agents/reviewer.md`): the user decides each,
     or leaves it open. The review log lists them.

   Add each once the user approves it, not at a cleanup (the `cleanup-review` skill).

## Follow-up chains

A finding that questions a resolution starts or extends a chain, and why chains grow is in the reviewer's rules
(`.claude/agents/reviewer.md`, Follow-up chains). In substance-designer-mcp, chains ran six and seven generations before
those rules. They mark each such finding with its generation, and limit what a late one's fix may do. The lead settles
and writes what the reviewers report by those rules:

- the mark in the finding's title line (TEMPLATE.md), and its **Fix** within what its generation allows, saying so;
- a leftover in a test, which the reviewer reports as a note (`.claude/agents/reviewer.md`, Follow-up chains), as a note
  under the entry whose fix added that test, a list item like the line of step 2 (`- Note (<date>): ...`), mentioned in
  the review log, never as an entry. Notes aren't open work;
- in the review log, the longest chain still growing and its generation, so the user can see whether reviews are
  converging.

## Resolving

Fixing or answering findings is the `address-review` skill (`.claude/skills/address-review/`). The lead assesses each
reported resolution as it settles a new problem (step 4). Once its evidence holds, the lead writes the resolution line,
checks the entry off and updates the status table. After each developer run, the lead adds its row to the table under
`## Reviews by model` and updates the **Total** row (TEMPLATE.md, Reviews by model). A resolution whose evidence doesn't
hold goes back to the developer. The next review, if one follows, rechecks it (step 2).

When the user decides on a finding during a review, or you ask them to, record it in `DECISIONS.md` as
that skill's **Recording decisions** says.
