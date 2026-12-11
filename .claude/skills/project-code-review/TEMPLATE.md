# REVIEW.md: review findings

Findings from code reviews of this repository, kept across several reviews as a file in the project. How many is
the user's choice, most likely the life of a feature branch; the history stays in git for good.

This file is the **memory per branch** (AGENTS.md, Reviews go in REVIEW.md). As in a PR review, a finding is raised,
then fixed or answered with why not, so the next reviewers know what was settled and don't raise it again.

A new review **appends** its findings to the matching severity section and adds itself to the log. It never removes or
rewrites existing entries. An entry is checked when it is resolved, always with a resolution line that starts with one
of these wordings: `done`, `not a bug`, `not reproducible`, `won't fix`,
`moved to ROADMAP.md (item N, the user, <date>)`.
Format and rules: `.claude/skills/project-code-review/` (SKILL.md, TEMPLATE.md).

**Confidence.**
- *Confirmed*: the lead agent read the code and the defect is visible in it, as quoted.
- *Measured*: reading couldn't settle it, and the lead agent's scratch probe showed it (the entry gives the probe and
  what it measured; the `project-code-review` skill). A failure of the final check is *measured* too: the entry gives
  the failing test and its output. A finding is one or the other, never a guess.

**Found by.** An entry's title line ends with who found the finding and the model that agent ran on:
`found 2026-11-20 by a reviewer (Sonnet)`, `by the developer (Opus)`, `by the runner (Sonnet)` or `by the lead (Opus)`.
Two reviewers who found it are both named: `by two reviewers (Opus, Sonnet)`, or `by two reviewers (Sonnet)` when
both ran on one model. The model is the one the agent ran on: its file's, or the one the lead passed on the Agent call.

**IDs.** One prefix per area, numbered on: **BAK** Collection Bake, everything in
`plugin/kve_automation/jobs/collection_bake/`, **PLG** the rest of the plugin in `plugin/`, **TST** the repository's
tooling outside `.claude/` (`tests/`, `scripts/`, `run_tests.py`, the tool configs) and the docs at its root, **AGT**
everything in `.claude/` (agents, hooks, skills, rules, `settings.json`). A finding over several files takes the prefix
of its first location. A new job's folder gets a prefix of its own (README.md, Adding a job).

**Last used:** BAK-0, PLG-0, TST-0, AGT-0.

A new finding takes the next number for its area, as the `project-code-review` skill's Numbering a new finding says.

**Findings no longer here.** An ID cited elsewhere but missing here was usually removed by a cleanup (the
`cleanup-review` skill), which isn't a dangling reference.
`.venv/bin/python scripts/review_lookup.py BAK-56` prints the whole entry, from this file or its git history. If it
can't, it says why: the ID never existed, a squash lost it, or the clone is shallow.

## Status

| Severity | Open | Resolved |
|---|---|---|
| High | 0 | 0 |
| Medium-high | 0 | 0 |
| Medium | 0 | 0 |
| Low-medium | 0 | 0 |
| Low | 0 | 0 |
| **Total** | **0** | **0** |

## Reviews by model

What each model found in each review round, the time it took and the tokens of its agents' contexts. After each
round, the lead adds that round's rows, every column filled: one row per model that ran, and a `settling` row when
the lead used agents to settle suspicions (a runner's probes, analysts). The last row is **Total**, which the lead
updates after each round and each developer run to sum every row above it, and adds after the first round:

- **Review:** the round's date, and which round it is.
- **Model:** the model the row's agents ran on, `settling`, or `<model> (developer)` (below).
- **Instances:** how many agents the row counts.
- **Real findings:** the real findings the round's reviewers on the row's model found, counted from each finding's
  `found ... by <who> (<model>)` (**Found by.**, above). The cell gives their count, then in brackets the count of
  each severity among them, most severe first: `9 [1 Low-medium, 8 Low]`, or `0` for none. The **Total** row sums each
  severity too.
- **Found only by this model:** how many of those no other row of the round found, written the same way.
- **Tokens:** the size of the row's agents' contexts at their end, together, as each completion notice gives it. It
  isn't what the run cost: an agent that made ten tiny calls reported 21,262 tokens, about one context, not ten
  (measured 2026-12-06).
- **Time:** the round's slowest agent of the row.

The developer gets a row for each run: every Agent call to a `developer`, and every resume of one with SendMessage
that ends in a report. Its **Review** names the work, such as `2026-11-20, the nineteenth review's fixes`. Its
**Model** is `<model> (developer)`, such as `Opus (developer)`, and its **Instances** is 1. Its two findings cells count
the new problems it found that the lead settled as real, or `0` for none. Its **Tokens** and **Time** come from its
completion notice, as a reviewer's do. For a resumed developer, the Tokens are its context's growth since that
agent's previous notice, and the Time is that run's duration, in minutes. A finding the runner or the lead found is
recorded on its title line only, in no row.

The lead's own share isn't in the figures. A cleanup empties the table (the `cleanup-review` skill).

| Review | Model | Instances | Real findings | Found only by this model | Tokens | Time |
|---|---|---|---|---|---|---|

## Review log

<!-- One entry per review, newest last. -->

### YYYY-MM-DD: <scope, e.g. whole project, or a branch's diff>

- **Scope:** <the commits reviewed, as the command that printed the diff
  (`git diff <last> <this> -- . ':(exclude)PLAN.md'`), or the files of a whole-project review or an area>.
- **How:** <who reviewed which areas; no reviewer ran a test; the lead agent's scratch probes, and what they measured;
  the suspicions settled as wrong or not worth a fix, and why>.
- **Not verified:** <only suspicions a limitation kept from being checked here (not ones a scratch probe could check):
  the suspicion, what was tried, the limitation, what would check it; none, if none>.
- **Resolutions assessed:** <earlier resolved entries checked; which hold up, and which were
  questioned (by which new ID)>.
- **Findings:** <IDs added, with counts per severity; duplicates merged>.
- **Suggested order:** <optional: which findings to address first, and why>.
- **Simplifications:** <optional: worthwhile refactors that aren't defects; those the branch can't take on proposed for
  `ROADMAP.md` (the `delegate` skill, What looks like a ROADMAP proposal)>.
- **Decided by the lead:** <optional: each choice the lead took in the user's name on the round that no other line of
  this entry holds, with its reason. Those that are the user's to decide wait with the other questions for the user,
  not here (the `project-code-review` skill, step 8)>.
- **Checked and found fine:** <what was examined and holds, so the next review needn't redo it>.

---

## High

<!-- Each finding is one list item starting with a checkbox. Unchecked = open. Its title stays on one line, however
     long: the checks read it only to the end of that line. -->

- [ ] **ID · One-line title of the defect** · `path/to/file.py:line-line` · confirmed | measured · found YYYY-MM-DD by `<who> (<model>)`
  - **Defect.** What is wrong, in one or two sentences, quoting the code where it helps.
  - **Scenario.** Concrete inputs or state, and what goes wrong for the user or the agent.
  - **Fix.** The suggested fix.

- [x] **ID · Title of a resolved finding** · `path:line` · confirmed · found YYYY-MM-DD by `<who> (<model>)`
  - **Defect.** …
  - **Scenario.** …
  - **Fix.** …
  - **Resolution: done | not a bug | not reproducible | won't fix | moved to ROADMAP.md**.
    <!-- A finding that questions an earlier resolution has "· follows ID, generation N" at the end of its bold
         title, before the closing `**` (`.claude/agents/reviewer.md`, Follow-up chains). -->

    - **Test:** … <!-- What each of these lines holds, and when: the `address-review` skill, step 7. -->
    - **Cause:** …
    - **Fix:** …
    - **Also covered:** …
    - **Why not:** …
  - Questioned by ID (YYYY-MM-DD). <!-- When a later finding questions the resolution (the `project-code-review`
    skill, step 2). A note under the entry is a list item too: `- Note (YYYY-MM-DD): ...` -->

## Medium-high

## Medium

## Low-medium

## Low
