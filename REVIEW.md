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

**Last used:** BAK-110, PLG-30, TST-188, AGT-137.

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

## High

## Medium-high

## Medium

## Low-medium

## Low
