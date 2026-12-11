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
| High | 0 | 1 |
| Medium-high | 0 | 0 |
| Medium | 0 | 1 |
| Low-medium | 0 | 38 |
| Low | 0 | 418 |
| **Total** | **0** | **458** |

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
| 2026-12-04, first, the entire branch | Opus | 4 | 23 [2 Low-medium, 21 Low] | 23 [2 Low-medium, 21 Low] | 847,713 | 9 min |
| 2026-12-04, first, the entire branch | settling | 1 | 0 | 0 | 33,675 | 1 min |
| 2026-12-04, the first round's fixes, and the user's rule on `Any` | Opus (developer) | 1 | 0 | 0 | 472,246 | 26 min |
| 2026-12-04, second, the first round's fixes | Opus | 2 | 10 [1 Low-medium, 9 Low] | 10 [1 Low-medium, 9 Low] | 469,103 | 7 min |
| 2026-12-04, second, the first round's fixes | settling | 2 | 0 | 0 | 88,473 | 1 min |
| 2026-12-04, the second round's fixes | Opus (developer) | 1 | 0 | 0 | 84,271 | 5 min |
| 2026-12-04, third, the second round's fixes | Opus | 1 | 4 [4 Low] | 4 [4 Low] | 196,967 | 5 min |
| 2026-12-04, fourth, the entire branch | Opus | 3 | 7 [1 Low-medium, 6 Low] | 7 [1 Low-medium, 6 Low] | 814,437 | 8 min |
| 2026-12-04, fourth, the entire branch | settling | 1 | 0 | 0 | 38,325 | 1 min |
| 2026-12-04, BAK-5's fix | Opus (developer) | 1 | 1 [1 Low-medium] | 1 [1 Low-medium] | 22,149 | 2 min |
| 2026-12-04, BAK-6's fix | Opus (developer) | 1 | 2 [1 Low-medium, 1 Low] | 2 [1 Low-medium, 1 Low] | 48,657 | 5 min |
| 2026-12-04, BAK-7's and BAK-8's fixes | Opus (developer) | 1 | 0 | 0 | 101,446 | 12 min |
| 2026-12-04, fifth, the fixes since the fourth | Opus | 2 | 13 [1 Medium, 3 Low-medium, 9 Low] | 13 [1 Medium, 3 Low-medium, 9 Low] | 378,138 | 9 min |
| 2026-12-04, fifth, the fixes since the fourth | settling | 1 | 0 | 0 | 118,067 | 6 min |
| 2026-12-05, the shape key examples' build script | Opus (developer) | 1 | 0 | 0 | 200,926 | 13 min |
| 2026-12-05, `.claude/`, the root docs and the docs' tests | Sonnet | 7 | 27 [1 Low-medium, 26 Low] | 27 [1 Low-medium, 26 Low] | 1,525,901 | 13 min |
| 2026-12-05, `.claude/`, the root docs and the docs' tests | settling | 1 | 0 | 0 | 22,145 | 1 min |
| 2026-12-05, the hook's note in place of its Bash refusal, AGT-28 to AGT-30 and TST-36 | Opus (developer) | 1 | 0 | 0 | 327,458 | 18 min |
| 2026-12-05, the user's answers on a mistyped test word and on fixed versions, AGT-27, TST-29, TST-31 to TST-35 and TST-37 to TST-40 | Opus (developer) | 1 | 0 | 0 | 302,140 | 21 min |
| 2026-12-05, the user's answers that the sixth round's log names, TST-26 to TST-28, TST-30, AGT-22 to AGT-26, AGT-31 and AGT-32 | Opus (developer) | 1 | 0 | 0 | 242,831 | 13 min |
| 2026-12-05, sixth, the fixes of the fifth round and of the review of `.claude/` | Opus | 3 | 11 [2 Low-medium, 9 Low] | 11 [2 Low-medium, 9 Low] | 595,027 | 11 min |
| 2026-12-05, the sixth round's fixes | Opus (developer) | 1 | 0 | 0 | 236,389 | 11 min |
| 2026-12-05, seventh, the sixth round's fixes | Opus | 2 | 7 [1 Low-medium, 6 Low] | 7 [1 Low-medium, 6 Low] | 336,016 | 10 min |
| 2026-12-05, seventh, the sixth round's fixes | settling | 1 | 0 | 0 | 24,174 | 1 min |
| 2026-12-05, the seventh round's fixes | Opus (developer) | 1 | 1 [1 Low] | 1 [1 Low] | 245,418 | 13 min |
| 2026-12-05, BAK-16's fix and the split of `tests/test_review.py` | Opus (developer) | 1 | 0 | 0 | 127,381 | 11 min |
| 2026-12-05, the `needs_git` marker removed | Opus (developer) | 1 | 0 | 0 | 17,854 | 2 min |
| 2026-12-05, the check of the counter fails where the history is missing | Opus (developer) | 1 | 0 | 0 | 32,642 | 6 min |
| 2026-12-05, eighth, the seventh round's fixes | Opus | 3 | 10 [10 Low] | 10 [10 Low] | 557,366 | 11 min |
| 2026-12-05, the eighth round's fixes | Opus (developer) | 1 | 0 | 0 | 81,773 | 9 min |
| 2026-12-05, TST-51 in the other files | Opus (developer) | 1 | 0 | 0 | 38,449 | 14 min |
| 2026-12-05, ninth, the eighth round's fixes | Opus | 2 | 6 [2 Low-medium, 4 Low] | 6 [2 Low-medium, 4 Low] | 289,133 | 9 min |
| 2026-12-05, the ninth round's fixes | Opus (developer) | 1 | 0 | 0 | 56,780 | 8 min |
| 2026-12-05, tenth, the ninth round's fixes | Opus | 1 | 3 [3 Low] | 3 [3 Low] | 207,846 | 14 min |
| 2026-12-05, the tenth round's fixes | Opus (developer) | 1 | 0 | 0 | 17,110 | 1 min |
| 2026-12-05, eleventh, the entire branch | Opus | 4 | 10 [1 Low-medium, 9 Low] | 10 [1 Low-medium, 9 Low] | 1,016,824 | 17 min |
| 2026-12-05, eleventh, the entire branch | settling | 2 | 0 | 0 | 83,363 | 1 min |
| 2026-12-05, the eleventh round's fixes | Opus (developer) | 1 | 0 | 0 | 311,026 | 19 min |
| 2026-12-05, twelfth, the eleventh round's fixes | Opus | 2 | 11 [3 Low-medium, 8 Low] | 11 [3 Low-medium, 8 Low] | 375,631 | 12 min |
| 2026-12-05, the twelfth round's fixes | Opus (developer) | 1 | 0 | 0 | 90,381 | 8 min |
| 2026-12-05, thirteenth, the twelfth round's fixes | Opus | 2 | 5 [1 Low-medium, 4 Low] | 5 [1 Low-medium, 4 Low] | 318,641 | 12 min |
| 2026-12-06, the thirteenth round's fixes | Opus (developer) | 1 | 0 | 0 | 45,484 | 4 min |
| 2026-12-06, fourteenth, the thirteenth round's fixes | Opus | 2 | 6 [2 Low-medium, 4 Low] | 6 [2 Low-medium, 4 Low] | 271,268 | 11 min |
| 2026-12-06, the fourteenth round's fixes | Opus (developer) | 1 | 0 | 0 | 36,468 | 3 min |
| 2026-12-06, fifteenth, the fourteenth round's fixes | Opus | 1 | 2 [1 Low-medium, 1 Low] | 2 [1 Low-medium, 1 Low] | 181,009 | 10 min |
| 2026-12-06, the fifteenth round's fixes | Opus (developer) | 1 | 0 | 0 | 7,924 | 1 min |
| 2026-12-06, sixteenth, the fifteenth round's fixes | Opus | 1 | 1 [1 Low] | 1 [1 Low] | 132,125 | 5 min |
| 2026-12-06, the sixteenth round's fixes | Opus (developer) | 1 | 0 | 0 | 2,629 | 1 min |
| 2026-12-06, seventeenth, the entire branch | Opus | 4 | 11 [1 Low-medium, 10 Low] | 11 [1 Low-medium, 10 Low] | 1,097,133 | 16 min |
| 2026-12-06, seventeenth, the entire branch | settling | 1 | 0 | 0 | 21,262 | 1 min |
| 2026-12-06, the seventeenth round's fixes | Opus (developer) | 1 | 1 [1 Low] | 1 [1 Low] | 66,590 | 8 min |
| 2026-12-06, eighteenth, the seventeenth round's fixes | Opus | 2 | 6 [6 Low] | 6 [6 Low] | 234,922 | 8 min |
| 2026-12-06, the eighteenth round's fixes | Opus (developer) | 1 | 0 | 0 | 196,367 | 8 min |
| 2026-12-06, the docs tests leave out the lead's files | Opus (developer) | 1 | 0 | 0 | 285,967 | 13 min |
| 2026-12-06, each thing in one doc | Opus (developer) | 1 | 0 | 0 | 457,817 | 38 min |
| 2026-12-06, nineteenth, the eighteenth round's fixes, the docs tests that leave out the lead's files, and the sweep to one doc | Opus | 3 | 10 [1 Low-medium, 9 Low] | 10 [1 Low-medium, 9 Low] | 579,513 | 12 min |
| 2026-12-06, the tests of REVIEW.md back | Opus (developer) | 1 | 1 [1 Low] | 1 [1 Low] | 289,058 | 18 min |
| 2026-12-06, the user's rules on the reviews, and the open findings | Opus (developer) | 1 | 0 | 0 | 376,837 | 23 min |
| 2026-12-06, what `substance-designer-mcp` had that this repository lacked | Opus (developer) | 1 | 0 | 0 | 274,823 | 15 min |
| 2026-12-06, what `substance-designer-mcp` had that this repository lacked, two more parts | Opus (developer) | 1 | 0 | 0 | 41,355 | 5 min |
| 2026-12-06, twentieth, REVIEW.md's tests back, the rules on the reviews, and the comparison with `substance-designer-mcp` | Opus | 4 | 13 [1 Medium, 12 Low] | 13 [1 Medium, 12 Low] | 711,070 | 11 min |
| 2026-12-06, the twentieth round's fixes | Opus (developer) | 1 | 1 [1 Low] | 1 [1 Low] | 326,418 | 20 min |
| 2026-12-06, AGT-95 | Opus (developer) | 1 | 0 | 0 | 3,677 | 2 min |
| 2026-12-06, twenty-first, the twentieth round's fixes | Opus | 2 | 10 [10 Low] | 10 [10 Low] | 327,095 | 11 min |
| 2026-12-06, the twenty-first round's fixes | Opus (developer) | 1 | 0 | 0 | 88,590 | 8 min |
| 2026-12-06, the reviews converging on defects | Opus (developer) | 1 | 0 | 0 | 38,069 | 4 min |
| 2026-12-06, the list of defects moved to `reviewer.md` | Opus (developer) | 1 | 0 | 0 | 4,919 | 6 min |
| 2026-12-06, twenty-second, the twenty-first round's fixes and the rule on defects | Opus | 2 | 1 [1 Low] | 1 [1 Low] | 322,008 | 10 min |
| 2026-12-06, AGT-97 and the twenty-second round's batch | Opus (developer) | 1 | 0 | 0 | 13,149 | 2 min |
| 2026-12-06, twenty-third, the entire branch | Opus | 4 | 7 [7 Low] | 7 [7 Low] | 1,103,689 | 16 min |
| 2026-12-06, the twenty-third round's fixes | Opus (developer) | 1 | 0 | 0 | 63,135 | 7 min |
| 2026-12-07, twenty-fourth, the twenty-third round's fixes | Opus | 2 | 2 [2 Low] | 2 [2 Low] | 241,567 | 8 min |
| 2026-12-07, the twenty-fourth round's fixes | Opus (developer) | 1 | 0 | 0 | 28,490 | 3 min |
| 2026-12-07, twenty-fifth, the entire branch | Opus | 4 | 7 [7 Low] | 7 [7 Low] | 1,072,834 | 19 min |
| 2026-12-07, the twenty-fifth round's fixes | Opus (developer) | 1 | 0 | 0 | 56,340 | 5 min |
| 2026-12-07, twenty-sixth, the twenty-fifth round's fixes | Opus | 2 | 3 [3 Low] | 3 [3 Low] | 239,965 | 8 min |
| 2026-12-07, the twenty-sixth round's fixes | Opus (developer) | 1 | 0 | 0 | 14,208 | 2 min |
| 2026-12-07, twenty-seventh, the entire branch | Opus | 4 | 4 [1 Low-medium, 3 Low] | 4 [1 Low-medium, 3 Low] | 1,033,912 | 16 min |
| 2026-12-07, the twenty-seventh round's fixes | Opus (developer) | 1 | 0 | 0 | 74,616 | 6 min |
| 2026-12-07, twenty-eighth, the twenty-seventh round's fixes | Opus | 2 | 4 [1 Low-medium, 3 Low] | 4 [1 Low-medium, 3 Low] | 240,612 | 7 min |
| 2026-12-07, the twenty-eighth round's fixes | Opus (developer) | 1 | 0 | 0 | 26,792 | 3 min |
| 2026-12-07, twenty-ninth, the twenty-eighth round's fixes | Opus | 1 | 1 [1 Low] | 1 [1 Low] | 121,992 | 9 min |
| 2026-12-07, the twenty-ninth round's fixes | Opus (developer) | 1 | 0 | 0 | 3,687 | 1 min |
| 2026-12-07, thirtieth, the entire branch | Opus | 4 | 7 [1 Low-medium, 6 Low] | 7 [1 Low-medium, 6 Low] | 1,084,481 | 17 min |
| 2026-12-07, the thirtieth round's fixes | Opus (developer) | 1 | 0 | 0 | 47,085 | 5 min |
| 2026-12-07, thirty-first, the thirtieth round's fixes | Opus | 2 | 4 [4 Low] | 4 [4 Low] | 237,431 | 8 min |
| 2026-12-07, thirty-first, the thirtieth round's fixes | settling | 1 | 0 | 0 | 27,442 | 1 min |
| 2026-12-07, the thirty-first round's fixes | Opus (developer) | 1 | 0 | 0 | 28,994 | 2 min |
| 2026-12-07, the convergence as in `substance-designer-mcp` | Opus (developer) | 1 | 0 | 0 | 121,815 | 5 min |
| 2026-12-07, the lead's choices on the reviews as in `substance-designer-mcp` | Opus (developer) | 1 | 0 | 0 | 156,321 | 11 min |
| 2026-12-07, the user's rules dropped but the severities, and PLAN.md's form | Opus (developer) | 1 | 0 | 0 | 104,296 | 10 min |
| 2026-12-07, the other repository's smaller rules, and fixes of instructions tested | Opus (developer) | 1 | 0 | 0 | 114,195 | 12 min |
| 2026-12-07, thirty-second, the entire branch | Opus | 4 | 7 [7 Low] | 7 [7 Low] | 1,104,691 | 17 min |
| 2026-12-07, the thirty-second round's fixes | Opus (developer) | 1 | 0 | 0 | 211,602 | 11 min |
| 2026-12-07, the convergence report without the marked `Any`s | Opus (developer) | 1 | 0 | 0 | 9,039 | 1 min |
| 2026-12-07, a limit per test for a hang, the trivial finding, Answered by user | Opus (developer) | 1 | 0 | 0 | 251,076 | 20 min |
| 2026-12-07, thirty-third, a limit per test for a hang, the trivial finding and Answered by user | Sonnet | 2 | 5 [5 Low] | 5 [5 Low] | 251,968 | 9 min |
| 2026-12-07, the thirty-third round's fixes, and the user's rules on trivial findings and follow-ups | Opus (developer) | 1 | 0 | 0 | 81,853 | 9 min |
| 2026-12-07, thirty-fourth, the entire branch | Opus | 4 | 9 [9 Low] | 9 [9 Low] | 1,200,128 | 16 min |
| 2026-12-07, the thirty-fourth round's fixes | Opus (developer) | 1 | 0 | 0 | 62,331 | 6 min |
| 2026-12-07, thirty-fifth, the entire branch | Opus | 4 | 9 [9 Low] | 9 [9 Low] | 1,125,022 | 16 min |
| 2026-12-07, the thirty-fifth round's fixes, and no test for a typo fix | Opus (developer) | 1 | 0 | 0 | 92,459 | 9 min |
| 2026-12-07, the analyst's `curl` | Opus (developer) | 1 | 0 | 0 | 138,984 | 6 min |
| 2026-12-07, the plugin's shell and its dropdown | Opus (developer) | 1 | 0 | 0 | 387,446 | 31 min |
| 2026-12-07, thirty-sixth, the analyst's `curl` and the plugin's shell | Sonnet | 2 | 7 [1 High, 1 Low-medium, 5 Low] | 7 [1 High, 1 Low-medium, 5 Low] | 268,587 | 12 min |
| 2026-12-07, the thirty-sixth round's fixes | Opus (developer) | 1 | 0 | 0 | 110,396 | 12 min |
| 2026-12-07, thirty-seventh, the thirty-sixth round's fixes | Sonnet | 2 | 6 [6 Low] | 6 [6 Low] | 256,244 | 6 min |
| 2026-12-07, the thirty-seventh round's fixes | Opus (developer) | 1 | 0 | 0 | 33,764 | 5 min |
| 2026-12-07, Collection Bake moved into the plugin, with its settings and Bake button | Opus (developer) | 1 | 0 | 0 | 503,350 | 38 min |
| 2026-12-07, thirty-eighth, Collection Bake moved into the plugin | Sonnet | 3 | 11 [1 Low-medium, 10 Low] | 11 [1 Low-medium, 10 Low] | 672,994 | 16 min |
| 2026-12-07, thirty-eighth, Collection Bake moved into the plugin | settling | 2 | 0 | 0 | 130,407 | 6 min |
| 2026-12-07, the thirty-eighth round's fixes, and the panel's body of Collection Bake | Opus (developer) | 1 | 0 | 0 | 187,648 | 19 min |
| 2026-12-07, thirty-ninth, step 3's second part and round 38's fixes | Sonnet | 3 | 9 [1 Low-medium, 8 Low] | 9 [1 Low-medium, 8 Low] | 580,591 | 12 min |
| 2026-12-07, thirty-ninth, step 3's second part and round 38's fixes | settling | 1 | 0 | 0 | 51,998 | 1 min |
| 2026-12-07, the thirty-ninth round's fixes | Opus (developer) | 1 | 0 | 0 | 99,278 | 11 min |
| 2026-12-07, fortieth, round 39's fixes | Sonnet | 2 | 8 [8 Low] | 8 [8 Low] | 368,273 | 11 min |
| 2026-12-07, the fortieth round's fixes, and Add starting at Normal | Opus (developer) | 1 | 0 | 0 | 39,338 | 5 min |
| 2026-12-07, the report in the panel | Opus (developer) | 1 | 0 | 0 | 392,677 | 29 min |
| 2026-12-07, forty-first, the report in the panel | Sonnet | 2 | 6 [6 Low] | 6 [6 Low] | 339,490 | 10 min |
| 2026-12-07, forty-first, the report in the panel | settling | 1 | 0 | 0 | 43,948 | 1 min |
| 2026-12-07, the forty-first round's fixes | Opus (developer) | 1 | 0 | 0 | 62,711 | 8 min |
| 2026-12-07, the rules and docs of a plugin | Opus (developer) | 1 | 0 | 0 | 299,733 | 19 min |
| 2026-12-07, forty-second, the rules and docs of a plugin | Sonnet | 2 | 5 [5 Low] | 5 [5 Low] | 380,384 | 8 min |
| 2026-12-08, the forty-second round's fixes | Opus (developer) | 1 | 0 | 0 | 83,194 | 8 min |
| 2026-12-08, Bit Depth greyed out for Targa, and the build script | Opus (developer) | 1 | 1 [1 Low] | 1 [1 Low] | 353,862 | 25 min |
| 2026-12-08, forty-third, the build script | Sonnet | 1 | 3 [3 Low] | 3 [3 Low] | 187,185 | 10 min |
| 2026-12-08, the forty-third round's fixes | Opus (developer) | 1 | 0 | 0 | 73,215 | 7 min |
| 2026-12-08, file formats by kind of map | Opus (developer) | 1 | 0 | 0 | 362,923 | 27 min |
| 2026-12-08, forty-fourth, file formats by kind of map | Sonnet | 2 | 8 [8 Low] | 8 [8 Low] | 378,976 | 10 min |
| 2026-12-08, forty-fourth, file formats by kind of map | settling | 1 | 0 | 0 | 41,947 | 1 min |
| 2026-12-08, the forty-fourth round's fixes | Opus (developer) | 1 | 1 [1 Low] | 1 [1 Low] | 93,317 | 12 min |
| 2026-12-08, pictures in the READMEs | Opus (developer) | 1 | 0 | 0 | 292,900 | 22 min |
| 2026-12-08, forty-fifth, pictures in the READMEs | Sonnet | 1 | 2 [2 Low] | 2 [2 Low] | 128,391 | 5 min |
| 2026-12-08, forty-sixth, the entire branch | Opus | 5 | 18 [2 Low-medium, 16 Low] | 18 [2 Low-medium, 16 Low] | 1,298,434 | 13 min |
| 2026-12-08, forty-sixth, the entire branch | settling | 1 | 0 | 0 | 26,793 | 0 min |
| 2026-12-08, the forty-sixth round's fixes, and the fake jobs gone | Opus (developer) | 1 | 0 | 0 | 348,249 | 25 min |
| 2026-12-08, forty-seventh, the forty-sixth round's fixes | Opus | 2 | 4 [4 Low] | 4 [4 Low] | 352,498 | 10 min |
| 2026-12-08, the forty-seventh round's fixes | Opus (developer) | 1 | 0 | 0 | 165,746 | 6 min |
| 2026-12-08, step 9, normal maps in both conventions and the tables' menus | Opus (developer) | 1 | 0 | 0 | 548,800 | 45 min |
| 2026-12-08, forty-eighth, step 9 | Sonnet | 3 | 12 [3 Low-medium, 9 Low] | 12 [3 Low-medium, 9 Low] | 639,317 | 12 min |
| 2026-12-08, forty-eighth, step 9 | settling | 2 | 0 | 0 | 111,715 | 2 min |
| 2026-12-08, the forty-eighth round's fixes | Opus (developer) | 1 | 1 [1 Low] | 1 [1 Low] | 660,959 | 12 min |
| 2026-12-08, forty-ninth, the forty-eighth round's fixes | Sonnet | 2 | 2 [2 Low] | 2 [2 Low] | 396,849 | 11 min |
| 2026-12-08, forty-ninth, the forty-eighth round's fixes | settling | 1 | 0 | 0 | 93,455 | 5 min |
| 2026-12-08, the forty-ninth round's fixes | Opus (developer) | 1 | 0 | 0 | 186,012 | 9 min |
| 2026-12-08, fiftieth, the entire branch | Opus | 5 | 7 [7 Low] | 7 [7 Low] | 1,258,857 | 14 min |
| 2026-12-08, fiftieth, the entire branch | settling | 2 | 0 | 0 | 83,395 | 1 min |
| 2026-12-08, the fiftieth round's fixes | Opus (developer) | 1 | 1 [1 Low] | 1 [1 Low] | 212,735 | 12 min |
| 2026-12-08, steps 10 and 11, stopped to ask the padding at 512 | Opus (developer) | 1 | 0 | 0 | 294,615 | 17 min |
| 2026-12-08, steps 10 and 11, with BAK-71 | Opus (developer) | 1 | 0 | 0 | 472,598 | 21 min |
| 2026-12-08, step 12, two rules of the workflow | Opus (developer) | 1 | 0 | 0 | 129,705 | 5 min |
| 2026-12-08, fifty-first, steps 10 to 12 | Sonnet | 2 | 9 [9 Low] | 9 [9 Low] | 445,193 | 11 min |
| 2026-12-08, fifty-first, steps 10 to 12 | settling | 1 | 0 | 0 | 63,014 | 2 min |
| 2026-12-08, the fifty-first round's fixes, Detail Boost's mesh object, steps 13 and 14 | Opus (developer) | 1 | 0 | 0 | 407,592 | 27 min |
| 2026-12-08, step 15, the resets, and the red row of a deleted mesh | Opus (developer) | 1 | 0 | 0 | 407,548 | 35 min |
| 2026-12-08, fifty-second, the fifty-first round's fixes and steps 13 to 15 | Sonnet | 2 | 10 [10 Low] | 10 [10 Low] | 546,784 | 14 min |
| 2026-12-08, fifty-second, the fifty-first round's fixes and steps 13 to 15 | settling | 1 | 0 | 0 | 141,205 | 11 min |
| 2026-12-08, the fifty-second round's fixes, the red rows, the dot and the shared resets | Opus (developer) | 1 | 0 | 0 | 546,653 | 49 min |
| 2026-12-08, fifty-third, the fifty-second round's fixes | Sonnet | 2 | 5 [1 Low-medium, 4 Low] | 5 [1 Low-medium, 4 Low] | 477,591 | 13 min |
| 2026-12-08, the fifty-third round's fixes, and the deletes measured | Opus (developer) | 1 | 0 | 0 | 344,234 | 22 min |
| 2026-12-08, fifty-fourth, the fifty-third round's fixes | Sonnet | 1 | 1 [1 Low] | 1 [1 Low] | 209,999 | 12 min |
| 2026-12-08, fifty-fifth, the entire branch | Opus | 5 | 8 [1 Low-medium, 7 Low] | 8 [1 Low-medium, 7 Low] | 1,337,124 | 16 min |
| 2026-12-08, the fifty-fifth round's fixes | Opus (developer) | 1 | 0 | 0 | 248,231 | 14 min |
| 2026-12-08, step 16, the Clear Report button | Opus (developer) | 1 | 0 | 0 | 270,296 | 20 min |
| 2026-12-08, fifty-sixth, the fifty-fifth round's fixes and step 16 | Opus | 2 | 6 [6 Low] | 6 [6 Low] | 335,738 | 10 min |
| 2026-12-08, the fifty-sixth round's fixes, and step 17, the sections renamed | Opus (developer) | 1 | 0 | 0 | 306,142 | 23 min |
| 2026-12-08, step 18, Include Hidden and Include Child Collections removed | Opus (developer) | 1 | 0 | 0 | 304,108 | 20 min |
| 2026-12-08, fifty-seventh, the entire branch | Opus | 5 | 6 [6 Low] | 6 [6 Low] | 1,140,145 | 12 min |
| 2026-12-08, fifty-seventh, the entire branch | settling | 1 | 0 | 0 | 51,503 | 2 min |
| 2026-12-08, the fifty-seventh round's fixes | Opus (developer) | 1 | 0 | 0 | 423,283 | 20 min |
| 2026-12-08, step 19, the busy run button | Opus (developer) | 1 | 0 | 0 | 346,777 | 25 min |
| 2026-12-08, fifty-eighth, the fifty-seventh round's fixes and step 19 | Opus | 2 | 7 [1 Low-medium, 6 Low] | 7 [1 Low-medium, 6 Low] | 365,941 | 13 min |
| 2026-12-11, fifty-eighth, the fifty-seventh round's fixes and step 19 | settling | 1 | 0 | 0 | 97,026 | 9 min |
| 2026-12-11, the fifty-eighth round's fixes | Opus (developer) | 1 | 0 | 0 | 298,090 | 23 min |
| 2026-12-11, fifty-ninth, the fifty-eighth round's fixes | Opus | 2 | 3 [3 Low] | 3 [3 Low] | 336,158 | 12 min |
| 2026-12-11, fifty-ninth, the fifty-eighth round's fixes | settling | 1 | 0 | 0 | 102,151 | 5 min |
| 2026-12-11, sixtieth, the entire branch | Opus | 5 | 4 [4 Low] | 4 [4 Low] | 1,220,390 | 14 min |
| 2026-12-11, sixtieth, the entire branch | settling | 2 | 0 | 0 | 101,703 | 2 min |
| 2026-12-11, the sixtieth round's fixes | Opus (developer) | 1 | 1 [1 Low-medium] | 1 [1 Low-medium] | 268,285 | 15 min |
| 2026-12-11, BAK-107 and PLG-30, a first part | Opus (developer) | 1 | 1 [1 Low-medium] | 1 [1 Low-medium] | 316,164 | 5 min |
| 2026-12-11, BAK-107, BAK-108 and PLG-30 | Opus (developer) | 1 | 0 | 0 | 345,787 | 4 min |
| 2026-12-11, step 22, the two rules of the workflow | Opus (developer) | 1 | 0 | 0 | 130,979 | 5 min |
| 2026-12-11, step 22, the clicks rule on its own | Opus (developer) | 1 | 0 | 0 | 136,635 | 6 min |
| 2026-12-11, step 22, the code for an earlier version's .blend removed | Opus (developer) | 1 | 0 | 0 | 204,857 | 7 min |
| 2026-12-11, step 22, the rule moved into AGENTS.md | Opus (developer) | 1 | 0 | 0 | 215,509 | 1 min |
| 2026-12-11, step 23, Output Folder picked, not typed | Opus (developer) | 1 | 0 | 0 | 380,222 | 29 min |
| 2026-12-11, step 23, Pack into .blend on the left | Opus (developer) | 1 | 0 | 0 | 429,423 | 7 min |
| 2026-12-11, step 24, the release command | Opus (developer) | 1 | 0 | 0 | 223,276 | 15 min |
| 2026-12-11, step 24, its tests refused | Opus (developer) | 1 | 0 | 0 | 226,834 | 1 min |
| 2026-12-11, step 24, its tests run | Opus (developer) | 1 | 0 | 0 | 264,150 | 6 min |
| 2026-12-11, sixty-first, steps 22 to 24 | Opus | 1 | 5 [5 Low] | 5 [5 Low] | 222,364 | 12 min |
| 2026-12-11, the sixty-first round's fixes, TST-185 to TST-187 | Opus (developer) | 1 | 0 | 0 | 311,190 | 5 min |
| 2026-12-11, the sixty-first round's fixes, TST-188, BAK-109, and step 23's folder button first | Opus (developer) | 1 | 0 | 0 | 468,732 | 5 min |
| 2026-12-11, step 25, a line and three boxes | Opus (developer) | 1 | 0 | 0 | 270,011 | 22 min |
| 2026-12-11, sixty-second, step 25 | Opus | 1 | 1 [1 Low] | 1 [1 Low] | 142,473 | 6 min |
| 2026-12-11, step 26, a window check ends with a direct exit | Opus (developer) | 1 | 0 | 0 | 223,567 | 1 min |
| 2026-12-11, sixty-third, step 26 | Opus | 1 | 2 [2 Low] | 2 [2 Low] | 95,506 | 6 min |
| **Total** | all | **305** | **464 [1 High, 2 Medium, 41 Low-medium, 420 Low]** | **464 [1 High, 2 Medium, 41 Low-medium, 420 Low]** | **58,837,372** | **2,152 min** |

## Review log

### 2026-12-04: the entire branch `agent-workflow`, first Opus round

- **Scope:** `git diff main...c7c9cbe -- . ':(exclude)PLAN.md' ':(exclude)REVIEW.md'`. The branch had no PLAN.md, so no
  step was reviewed before. The claim was the user's requests of the day, quoted.
- **How:** four reviewers on Opus: the instructions (agents, skills, rules, the docs at the root), the hooks and their
  tests, the other tooling, and `collection_bake` with `run_tests.py`. No tests run. The lead read the lines each
  suspicion quotes. A runner's three probes settled the rest (TST-1, AGT-6, AGT-7). No suspicion was settled as wrong.
- **Not verified:** none.
- **Resolutions assessed:** none, as this is the first review.
- **Findings:** 23: 2 Low-medium and 21 Low. AGT-1, AGT-4, AGT-8 and TST-1 came from two reviewers each, and were
  merged.
- **Suggested order:** TST-1 and AGT-2, then TST-2 and TST-11, which hold the user's rule on the whole suites.
- **Simplifications:** none.
- **Checked and found fine:** every changed token of the Blender script and its tests, with no change of behaviour and
  no weaker test; the hooks' code against its source; the models, the loop and what stops it, the same in every file;
  the lookup script but for TST-10; a cleanup, a PLAN.md, a worktree and a fresh clone against the tests.
- **Done during the round,** at the user's request: how to turn the hooks off (README.md), and the plugin's interface
  (ROADMAP.md, item 1).

### 2026-12-04: the first round's fixes, second Opus round

- **Scope:** `git diff c7c9cbe f8d7462 -- . ':(exclude)PLAN.md'`. The claim was the user's requests of the day, quoted.
- **How:** two reviewers on Opus: the code, the tests and the configs; the instructions. No tests run. The lead read the
  lines each suspicion quotes. A runner's two probes settled AGT-10 and BAK-3, and an analyst read Claude Code's docs for
  TST-15. No suspicion was settled as wrong. AGT-10 was raised as a risk to the user's settings, which the probe didn't
  show.
- **Not verified:** none.
- **Resolutions assessed:** all 23. They hold in what they fixed. Questioned: AGT-2 (TST-14), AGT-4 (AGT-9), BAK-1 (BAK-4),
  BAK-2 (BAK-3), TST-2 (TST-16), TST-7 (AGT-11), TST-11 (TST-17). The longest chain is at generation 2.
- **Findings:** 10: 1 Low-medium and 9 Low.
- **Suggested order:** AGT-9 first, which holds the user's rule on the whole suites.
- **Simplifications:** none.
- **Checked and found fine:** every changed line of `collection_bake.py`, with no change of behaviour; its Protocols and
  casts against what Blender gives; the new tests against what they guard; ROADMAP.md's item 1 against the user's words;
  who may start a suite again, and which Blender, the same in every file but for AGT-12.

### 2026-12-04: the second round's fixes, third Opus round

- **Scope:** `git diff f8d7462 2e2d0e7 -- . ':(exclude)PLAN.md'`. The claim was the user's requests of the day, quoted.
- **How:** one reviewer on Opus. No tests run and no probe needed: the lead read the lines each suspicion quotes, and ran
  the search of AGT-13. No suspicion was settled as wrong.
- **Not verified:** none.
- **Resolutions assessed:** the 10 of the second round. They hold in what they fixed. Questioned: AGT-9 (AGT-13), AGT-10
  (AGT-14), TST-15 (TST-18), and TST-12 of the first round (TST-19). The longest chain is at generation 3.
- **Findings:** 4 Low, each a sentence. The lead fixed them itself.
- **Not worth a fix:** the guard on whole suites also takes a test's name in a comment after a bare `-m pytest -q` (TST-17).
- **Checked and found fine:** the tests moved to `tests/test_hook_docs.py`, with none lost, weaker or run twice;
  `run_tests.py` with words and full names; the docs command's files; the command for the check of an interface.

### 2026-12-04: the entire branch `agent-workflow`, fourth Opus round

- **Scope:** `git diff main...cc49b08 -- . ':(exclude)PLAN.md' ':(exclude)REVIEW.md'`. The claim was the user's requests of
  the day, quoted.
- **How:** three reviewers on Opus: the instructions; the hooks, the tooling, its tests and the configs; the Blender script
  with its tests and `run_tests.py`. No tests run. The lead read the lines each suspicion quotes. A runner's probe settled
  BAK-5. No suspicion was settled as wrong.
- **Not verified:** none.
- **Resolutions assessed:** all 37. They hold in what they fixed. Questioned: AGT-5 (AGT-16) and BAK-1 (TST-21). No chain
  grew past generation 3.
- **Findings:** 7. In what the branch changes, 6 Low, which the lead fixed itself. BAK-5, Low-medium, is in lines that do the
  same on `main`, and waits for the user.
- **Simplifications:** none.
- **For the plugin:** Blender's usual form for a setting, a call in an annotation, is an error to mypy (the lead ran it on a
  small file). ROADMAP.md, item 1, has it among what to research. It isn't a finding on this branch.
- **Unspecified:** the lead's docs tests after a round is written were unsaid: step 6 of the review skill now has
  them.
- **Checked and found fine:** the script against `main`, with no change of behaviour; the loop from a branch's start to the
  cleanup, the same in every file but for AGT-16; ROADMAP.md's item 1 against the user's words; the checks against a new
  script, package, agent, skill, rule and prefix, a cleanup, a PLAN.md, a fresh clone and the next Python, but for TST-20.

### 2026-12-04: the fixes since the fourth round, fifth Opus round

- **Scope:** `git diff cc49b08 b7e801e -- . ':(exclude)PLAN.md'`. The claim was the entries BAK-5 to BAK-8 for the script, and
  the user's words of the day, quoted, for the rest.
- **How:** two reviewers on Opus: the shape keys; the instructions and the tooling. No tests run. A runner's probe measured the
  suspicions on the script, at b7e801e and at cc49b08, and the lead tried TST-24's form in mypy and in Blender. No suspicion was
  settled as wrong.
- **Not verified:** none.
- **Resolutions assessed:** BAK-5 to BAK-8, AGT-15 to AGT-17, TST-20 to TST-22. They hold in what they fixed. Questioned: BAK-6
  (BAK-9, BAK-13), BAK-7 (BAK-9, BAK-10, BAK-12, BAK-14, BAK-15), TST-20 (TST-25).
- **Findings:** 13: 1 Medium, 3 Low-medium and 9 Low. The reviews have not converged. The lead fixed the 6 on the instructions
  and the tooling. The 7 on the script wait for the design below.
- **Rethink the design (AGENTS.md):** shape keys have had findings in every round since the fourth, each a new case. The lead
  brings the user one check of the result's shape against the originals', instead of a fix per case.
- **Checked and found fine:** the originals, what stays on the result, a run that stops, the order of the steps, the warnings;
  the rule on PLAN.md and on convergence in the files not named above; the sums of the table by model.

- **Note (2026-12-05):** BAK-9 to BAK-15 left this file, entries and all, at the user's request: this branch is about
  the agent workflow. The shape key branch takes them back into its REVIEW.md.

### 2026-12-05: `.claude/`, the root docs and the docs' tests, at the user's request

- **Scope:** whole files. `.claude/` at 7b24437, the same at 1a68f3b; the rest at 1a68f3b. Every file of `.claude/`;
  AGENTS.md, README.md, DECISIONS.md, ROADMAP.md and `collection_bake/README.md`; `tests/test_review.py` with
  `scripts/review_lookup.py`; `tests/test_docs.py`, `tests/test_agents.py`, `tests/test_hook_docs.py`,
  `tests/test_lint.py` and their helpers. The user: "review everything in .claude folder", then "including the docs in
  root. so reviewers inspect all .md files for consistency + the .py tests that you mentiond which are about docs i
  believe". Left out: PLAN.md and `PLAN_SHAPE_KEYS_AND_MODIFIERS.md`, the lead's plans; the examples ("ignore it in
  review"); what `collection_bake.py` does ("only focus on agent workflow").
- **How:** seven reviewers on Sonnet, one per area: the hooks and settings; the agents and rules; `delegate`,
  `address-review` and `cleanup-review`; `project-code-review` and `blender-check`; the root docs; `test_review.py`;
  the other tests of the docs. No tests run. A runner's probe measured that a background task wakes the runner when it
  ends. The lead read the two read tools' schemas in its own session.
  - Settled as wrong: that a long run's timer needs the agent started in the background (the Agent tool runs every
    subagent in the background); that the runner isn't woken by its background task (the probe: a notification woke
    it 2 s after the task ended); that the analyst's "You don't design solutions" keeps `/simplify`'s cleanup agents
    from proposing fixes (the developer applied their proposals on 2026-12-05).
  - Not worth a fix: `blender-check`'s "81 tests", a measurement true as dated; its example of the tests that read the
    settings, generation 4 of AGT-13, true and only slower; the READMEs' `/Applications/Blender.app`, a default
    install's path; `test_lint.py`'s check of `python3`, which its name limits to the lookup script; the lookup's
    argument group and a ROADMAP.md item's existence, argparse's own behaviour and a wording no entry uses yet.
- **Not verified:** none.
- **Resolutions assessed:** AGT-1 to AGT-20, and the TST entries in the files read. They hold in what they fixed.
  Questioned: AGT-3 (AGT-25), AGT-11 (AGT-22), AGT-16 (TST-26), AGT-17 (AGT-23), TST-8 (TST-35), TST-11 (TST-38),
  TST-20 (TST-40).
- **Findings:** 27: 1 Low-medium and 26 Low. AGT-21 merges five reviewers' reports, and TST-26, AGT-31, AGT-32, TST-29
  and TST-39 two each. The longest chain still growing is AGT-5, AGT-16, TST-26, at generation 3.
- **Suggested order:** AGT-21 first, once the user decides where a plan for a later branch lives, as the next Opus
  round of the entire branch depends on it. Then the sentences: TST-26, AGT-22 to AGT-26, AGT-31, AGT-32, TST-27,
  TST-28 and TST-30. Then the tests and the hooks.
- **Simplifications:** `tests/test_review.py` keeps its parsers of REVIEW.md and a test of the skills' frontmatter
  beside its tests, and marks only some of its git tests `needs_git` (`.claude/rules/python.md`, Keep each file to its
  main logic).
- **Checked and found fine:** the hooks' wiring and fail-open paths; the agents' tools against their instructions; the
  rules' `paths:`; every section pointer of the skills, the agents and the root docs; the loop from PLAN.md to the merge
  across AGENTS.md, DECISIONS.md, README.md and the skills; `cleanup-review` against `review_lookup.py` and its tests;
  TEMPLATE.md's header against REVIEW.md's; the counters, the status table and the sums by model after BAK-9 to BAK-15
  left; AGENTS.md's 12,457 bytes of its 15,000; no file contradicts DECISIONS.md or the user's answers of 2026-12-04
  and 2026-12-05.

### 2026-12-05: the fixes of the fifth round and of the review of `.claude/`, sixth Opus round

- **Scope:** `git diff b7e801e 6cd86c6`, leaving out PLAN.md, `PLAN_SHAPE_KEYS_AND_MODIFIERS.md`, the examples and
  `.idea`, as the user asked.
- **How:** three reviewers on Opus: the hooks; the instructions and the docs; the tests and the tooling. No tests run.
  The lead measured in its own session: a 15,000-character Bash output, saved to a file under the 10,000 cap, got the
  note for a saved output, "15 KB"; a Read with neither `offset` nor `limit` returned all 2,100 lines of a 2,100-line
  file; Python 3.13 calls an empty run successful.
  - Settled as wrong: that the note may miss outputs saved under the 10,000 cap (it came); that a Read with no range
    may stop at 2,000 lines (it read all 2,100); that a fix may reach the merge with no review, against the user's
    answer that every change is reviewed
    (the user's definition of convergence has the last few Low ones addressed without a review, and the user decides
    after a failed final check).
  - The lead also reworded the note under the fifth round's entry, which named the shape key plan file, as a file that
    outlives the branch points into no plan.
- **Not verified:** none.
- **Resolutions assessed:** every one of the review of `.claude/` and the fifth round's six. They hold. Questioned: TST-39 (TST-42,
  TST-43), AGT-28 (AGT-33), AGT-22 (AGT-37), TST-23 (TST-46).
- **Findings:** 11: 2 Low-medium and 9 Low. TST-43, in the lead's own record, is fixed.
- **Longest chain:** AGT-11, AGT-22, AGT-37, at generation 4.
- **Notes:** `test_run_tests.py` leaves its sample module in `sys.modules`, and `_unworded` reads only an entry's first
  resolution; neither is depended on. The hook counts 1,000 bytes to a KB where Claude Code counts 1,024.
- **Suggested order:** TST-41 and AGT-34 first.
- **Decided by the lead:** on the round's Unspecified items, a follow-up of several findings takes the highest of their
  generations plus one, as `test_review.py` checks; a suite in the final check counts as hung when it hasn't ended 10
  minutes after it started, about 40 times the Blender suite's 15 s, and the runner samples it and stops it. With the
  fixes before the round: not taken, a YAML parser for the frontmatter, which needs PyYAML and its stubs, and a fixture
  that strips `GIT_` variables for every test; two additions outside the places a brief named stay, a pointer in the
  `address-review` skill's step 1 to the rule on fixes of instructions alone, and a line in `developer.md`'s report
  naming the ROADMAP.md item its work finishes.
- **Checked and found fine:** the note for saved outputs and its tests; the removed refusal, with nothing left naming
  it; the settings; the user's answers in the texts, on a suite that hung, a step added after the approval, an open
  finding from earlier work, the marked `Any`, `SOURCE_COLLECTION`, when the whole suites run, the latest Blender, a
  fix of instructions alone, what makes a finding Low and a review the user asks for; the ROADMAP.md rule; the loop
  stopping at convergence; AGENTS.md's 13,374 bytes of its 15,000.

### 2026-12-05: the sixth round's fixes, seventh Opus round

- **Scope:** `git diff d9e3391 899126a`, leaving out PLAN.md, `PLAN_SHAPE_KEYS_AND_MODIFIERS.md`, the examples and
  `.idea`, as the user asked.
- **How:** two reviewers on Opus: the code (the hook, `run_tests.py` and the tests); the instructions. No tests run.
  A runner probed one suspicion in a Blender of its own (5.2.3). A foreground command in the form
  `... & echo "pid $!"; wait $!`, moved to the background by its 5 s timeout, lost its Blender when TaskStop stopped
  the task, within about 3 s and with no kill by PID.
  - Settled as wrong: that TaskStop on such a moved command ends only the shell, and leaves a hung Blender running (the
    probe above). The `blender-check` skill gets the measurement with the round's fixes.
  - Not worth a fix: the lead's 20-minute timer moves the runner's foreground suite to the background, which cancels
    the 10-minute limit. It matters only if the rerun of a hung suite hangs too.
- **Not verified:** none.
- **Resolutions assessed:** the ten fixed after the sixth round, and TST-43. They hold. Questioned: TST-41 (AGT-38), TST-42 (TST-47),
  TST-44 (TST-48), AGT-34 (AGT-39).
- **Findings:** 7: 1 Low-medium and 6 Low. AGT-40 and AGT-42 are in lines outside the diff, left over in the branch's
  own instructions.
- **Dropped by a decision:** two, by Low-value findings about the tests and docs are not raised: DECISIONS.md's short
  list of the tests run while working (after AGT-37, generation 5), and the plan on `main` for a cleanup (after
  TST-46, generation 3). Neither changes what anyone does.
- **Longest chain:** TST-39, TST-42, TST-47, at generation 3.
- **Suggested order:** AGT-39 first.
- **Decided by the lead:** on the round's Unspecified items, every decision waiting for the user is asked in one
  message when the reviews look converged; a step added after the approval stops only itself, and the rest of the loop
  goes on. With the round's fixes: the parsers of REVIEW.md's text move to `tests/review_text.py`, as the review of
  `.claude/` logged under Simplifications; the `needs_git` marker goes, as a test that didn't run hasn't passed and the
  docs tests need git anyway; the check of the counter fails, saying why, without git's full history; DECISIONS.md's
  rule on the whole suites keeps its short list of the tests run while working, as it points to AGENTS.md.
- **Checked and found fine:** TST-41's fix and test, with skipped tests counted as run; TST-42's four cases, and both
  callers going through `QUOTED`; TST-44's types; AGT-33's case and the move of the shlex split; the two measurements
  in the hook's docstring; AGT-35, AGT-36, AGT-37, TST-45 and TST-46; the generation of a follow-up of several entries,
  and the 10-minute limit of a suite; the status counts and the sums by model; AGENTS.md's 13,460 bytes of its 15,000.

### 2026-12-05: the seventh round's fixes, eighth Opus round

- **Scope:** `git diff 899126a fa28056`, leaving out PLAN.md, `PLAN_SHAPE_KEYS_AND_MODIFIERS.md`, the examples and
  `.idea`, as the user asked.
- **How:** three reviewers on Opus: the instructions and the docs; the move of `tests/test_review.py`'s parsers, the
  removal of the `needs_git` marker and the check of the counter where the history is missing; the typing of the
  loaders and the docs tests' helper. No tests run. Reading settled every suspicion, so no probe ran.
  - Not worth a fix: the git setup and fixtures of `tests/test_review.py` stay beside its tests, as moving them would
    move about 300 lines for no change of behaviour (AGENTS.md, Keep it simple); PyCharm's inspections that find no
    `large_reads` module or take a `ModuleType` for a Protocol, as mypy is the check; `tests/test_large_reads.py`
    writing a `Path` into the hook's `PLAN`, which `os.path.samefile` takes.
- **Not verified:** none.
- **Resolutions assessed:** the seven of the seventh round, and BAK-16. They hold. Questioned: AGT-35 (AGT-43), AGT-41
  (AGT-45), BAK-16 (BAK-17).
- **Findings:** 10 Low. AGT-44, in the lead's own record, is fixed.
- **Dropped by a decision:** one, by Low-value findings about the tests and docs are not raised: the name of
  `test_the_frontmatter_check_refuses_what_yaml_reads_otherwise`, which says more than its check of escapes (after
  TST-47, generation 4).
- **Longest chain:** TST-39, TST-42, TST-47 stopped at generation 3. Three chains grow at generation 2: BAK-16 and
  BAK-17, AGT-35 and AGT-43, AGT-41 and AGT-45.
- **Suggested order:** AGT-43 first, as it changes when the user is asked.
- **Decided by the lead:** on the round's Unspecified items, the lead's lines on cost, a timer or progress ask nothing
  and stop nothing, as the user's "notified only when reviews converge" is about decisions; a module loaded from a path
  is typed by a Protocol, with the module assigned to it under `TYPE_CHECKING` (`.claude/rules/python.md`). Not taken:
  a rule on typing what `re.findall` returns, too narrow for a rule.
- **Checked and found fine:** every function of `tests/review_text.py` against its old body, the names apart, and
  every test there once after the move; the new test of a missing history, which fails without either branch;
  `scripts/review_lookup.py`, which still parses the history as the test does; the three Protocols against their
  modules, none of whose imports runs in Blender; the one message for the user's decisions, across the skills and
  README.md; questions asked at once only for what stops the loop; the measurement in `blender-check`; the counts.

### 2026-12-05: the eighth round's fixes, ninth Opus round

- **Scope:** `git diff fa28056 23bc471`, leaving out PLAN.md, `PLAN_SHAPE_KEYS_AND_MODIFIERS.md`, the examples and
  `.idea`, as the user asked.
- **How:** two reviewers on Opus: the instructions and the docs; the Python. No tests run. Reading settled every
  suspicion, so no probe ran. The lead rated TST-55 Low, where its reviewer said Low-medium: the script's message is
  wrong only in a rare case, and its answer is still no answer.
  - Not worth a fix: a tooling suite that a crash killed outright names no test either, as pytest's faulthandler
    prints the test on a fatal signal; `_is_shallow` in `scripts/review_lookup.py` answering no when git refuses, as
    the script's check of the repository always refuses first.
- **Not verified:** none.
- **Resolutions assessed:** the ten of the eighth round. They hold. Questioned: AGT-43 (AGT-46), AGT-44 (AGT-47),
  TST-50 (TST-56), TST-53 (TST-55).
- **Findings:** 6: 2 Low-medium and 4 Low. AGT-47, in the lead's own record, is fixed.
- **Dropped by a decision:** one, by Low-value findings about the tests and docs are not raised: the narrowed comment
  on the three Protocols, which a change the Protocol still accepts passes (after BAK-17, generation 3).
- **Longest chain:** AGT-35, AGT-43, AGT-46, at generation 3. AGT-46's fix narrows the rule to one for every phase,
  with no clause added (AGENTS.md, Rethink the design when fixes chain).
- **Suggested order:** AGT-46 and AGT-48 first.
- **Decided by the lead:** on the round's Unspecified item, the tests' git runs in English and without the system's
  settings, so a translated git or a system `safe.directory` can't break the tests that match git's words. Accepted:
  where only the system's config trusts the checkout, the check of the counter fails with git's words.
- **Checked and found fine:** BAK-17, TST-49, TST-51, TST-52 and TST-54 as fixed; TST-51's rewrites, which behave as
  before; the new tests, which leave nothing behind; `python.md`'s item on a module loaded from a path, against the
  three loaders; the sentence on the lead's lines to the user, and the other texts on when the user is asked; AGT-45;
  the counts and sums.

### 2026-12-05: the ninth round's fixes, tenth Opus round

- **Scope:** `git diff 23bc471 a3b0416`, leaving out PLAN.md, `PLAN_SHAPE_KEYS_AND_MODIFIERS.md`, the examples and
  `.idea`, as the user asked.
- **How:** one reviewer on Opus, over the whole diff. No tests run. Reading settled every suspicion, so no probe ran.
  - Settled as wrong: that the sixth round's log, as AGT-47 reworded it, names more answers than the round checked.
    Its ten topics are the eight answers, the first of which held three rules.
  - Not worth a fix: `scripts/review_lookup.py` takes a `git log` that fails after its check of the repository for an
    empty history, and the test's history check drops git's words. It takes a partial clone whose remote can't be
    reached, and the tests' history check then fails loudly. Telling that apart from a branch with no commit, where
    `git log` fails too, needs code (AGENTS.md, Keep it simple).
  - The lead also wrote TST-56's scenario with a code span GitHub shows whole.
- **Not verified:** none.
- **Resolutions assessed:** the five of the ninth round, and AGT-47. They hold. Questioned: TST-55 (TST-58, TST-59),
  AGT-48 (AGT-49).
- **Findings:** 3 Low. TST-59, in the lead's own record, is fixed.
- **Dropped by a decision:** two, by Low-value findings about the tests and docs are not raised, both on the lead's
  record at generation 3: the review of `.claude/` naming the user's answers by their dates, which a log entry gives as
  of its own date; and the sixth round's log naming as fine an answer on which it raised AGT-35, which AGT-35 and
  AGT-43 record.
- **Longest chain:** AGT-35, AGT-43, AGT-46, which held. Growing: TST-53, TST-55, TST-58 and TST-59, at generation 3.
- **Checked and found fine:** AGT-46 and AGT-48 in the skill; TST-55's script, whose exit codes and output didn't
  change; `repo_files`' test, which fails without its fix; TST-56's cases; TST-57's types; the tests' git environment,
  in English and without the system's settings, and what it keeps out of the test repositories; REVIEW.md's counts.

### 2026-12-05: the entire branch `agent-workflow`, eleventh Opus round

- **Scope:** `git diff main...8b8bdf8`, on the agent workflow only, as the user asked: PLAN.md,
  `PLAN_SHAPE_KEYS_AND_MODIFIERS.md`, the examples and `.idea` left out, and so were `collection_bake.py` and its
  Blender tests, whose behaviour is the shape key branch's. `bake_test_case.py`'s typing and plumbing were in.
- **How:** four reviewers on Opus: the hook, its settings and tests; the agents' files and the skills; the root docs
  and the rules; the tooling's tests, scripts and configs. No tests run. A runner and an analyst probed four
  suspicions:
  - PyCharm's `read_file` on a PNG and a PDF of about 30 KB in the project gave an error each time, "Could not get
    document for file://...", and no text.
  - Read on one line of 50,001 characters returned its first 21,247, with a note naming a cap of 25,000 tokens.
  - mypy, with the repository's `mypy.ini`, passed an `Any` behind a bare `# type: ignore`, and one in a file headed
    `# mypy: disable-error-code="explicit-any"`. `enable_error_code = ignore-without-code` made the first fail.
  - The probe of `tests/test_types.py` is named `collection_bake` by mypy, where the script is
    `collection_bake.collection_bake`: a section for the script's name doesn't reach the probe.
  - Settled as wrong: that `read_file` brings a binary file's bytes into the lead's context (it gives an error); that
    the hook refuses a small Read of one long line (Read returns over 20 KB of it too).
  - Not worth a fix: the size the hook names for such a line, which can be more than Read's capped return; typing
    `SETTINGS` key by key in `bake_test_case.py`, which BAK-1 kept as a union, as some tests pass wrong values on
    purpose and a `TypedDict` would repeat every setting's type in a second place.
- **Not verified:** none.
- **Resolutions assessed:** every one in the four areas. They hold, but for those questioned: AGT-4 (TST-62), AGT-46
  (AGT-53).
- **Findings:** 10: 1 Low-medium and 9 Low.
- **Longest chain:** AGT-35, AGT-43, AGT-46, AGT-53, at generation 4. AGT-53's fix replaces the clauses of the chain,
  and AGT-39's, with one rule (AGENTS.md, Rethink the design when fixes chain).
- **Notes:** TST-33's test line describes the developer's probe of a decoy repository, where the test checks the git
  environment's dict: a note under it says so.
- **Suggested order:** AGT-50 and AGT-53 first.
- **Decided by the lead:** on the round's Unspecified items, the examples' scripts get no rule of their own on this
  branch, as `python.md` and `docs.md` cover them; README.md's account of the workflow is a deliberate repeat that
  `.claude/rules/docs.md` names, and README.md names the cap on a command's output; what a reviewer notices outside its
  scope is settled as any suspicion; a choice the developer makes in the user's name reaches the report at the
  convergence; a suspicion only a person can check waits with the questions for the user; the squash merge's message
  is the lead's, and names none of the plan's steps or units; reading a copy of the user's `.blend` doesn't stop the
  loop, changing or saving their files does.
- **Checked and found fine:** the hook's sizing of Read and of `read_file`, its notes, its plumbing and its tests'
  figures; every agent's tools against its instructions; the user's words of 2026-12-05 across the skills, the agents,
  AGENTS.md and README.md; AGENTS.md's pointers and its 13,460 bytes of 15,000; DECISIONS.md's Reopen if lines;
  `run_tests.py` and `scripts/review_lookup.py`, which give no wrong answer; `review_text.py` against TEMPLATE.md;
  the tests' isolation from git's settings; REVIEW.md's counts and sums.

### 2026-12-05: the eleventh round's fixes, twelfth Opus round

- **Scope:** `git diff 5531c54 60743b4`, leaving out PLAN.md, `PLAN_SHAPE_KEYS_AND_MODIFIERS.md`, the examples and
  `.idea`, as the user asked.
- **How:** two reviewers on Opus: the instructions; the tests, `mypy.ini` and the hook. No tests run. Reading settled
  every suspicion, with mypy 2.4.1's own source read for TST-64, so no probe ran.
  - Not worth a fix: the guard on `# type: ignore` lines also refuses one inside a string, which no file has and which
    would fail loudly; mypy's `if not TYPE_CHECKING:` blocks and `@no_type_check`, which no file has; a header row of
    the table by model with a blank after its last `|`, which fails loudly.
- **Not verified:** none.
- **Resolutions assessed:** the ten of the eleventh round. They hold. Questioned: AGT-39 and AGT-53 (AGT-56), AGT-53
  (AGT-59), AGT-55 (AGT-57), AGT-50 (AGT-61), AGT-51 (AGT-62), TST-61 (TST-64).
- **Findings:** 11: 3 Low-medium and 8 Low. The lead rated AGT-56, AGT-57 and AGT-58 Low-medium, as instructions that
  send an agent the wrong way.
- **Dropped by a decision:** one, by Low-value findings about the tests and docs are not raised: a reader of the docs
  through `import docs_text as dt`, which no file does (after TST-62, generation 3).
- **Longest chain:** AGT-35, AGT-43, AGT-46, AGT-53, then AGT-56 and AGT-59, at generation 5. Their fixes narrow the rule of step
  7, and add no clause.
- **Decided by the lead:** on the round's Unspecified items, a review the user asks for with no loop running, on
  `main` or on another branch, has its findings reported to the user, who decides; a built-in `/code-review`'s
  suspicions are settled as any, whatever its agents read.
- **Checked and found fine:** TST-61, TST-62 and TST-63, and the hook's two new measurements; AGT-52, AGT-54 and
  TST-60; the one message for the user's decisions, across the skills, AGENTS.md and README.md; README.md's sentence
  on `bashOutputMaxChars`; ROADMAP.md's item 2; REVIEW.md's counts and sums.

### 2026-12-05: the twelfth round's fixes, thirteenth Opus round

- **Scope:** `git diff 60743b4 436a714`, leaving out PLAN.md, `PLAN_SHAPE_KEYS_AND_MODIFIERS.md`, the examples and
  `.idea`, as the user asked. It holds the lead's changes since the twelfth round's scope too: AGENTS.md's rules on
  PLAN.md, `.claude/skills/delegate/PLAN_TEMPLATE.md`, and the log's **Decided by the lead** lines.
- **How:** two reviewers on Opus: the instructions and REVIEW.md; `tests/test_types.py`. No tests run. Reading
  settled every suspicion, with mypy 2.4.1's own source read, so no probe ran.
  - Settled as wrong: that PLAN.md's What the lead decided alone should hold the lead's decisions on the reviews, as
    the user's "also written in the plan in its own secion" and AGT-40 had it. The user's later words decide it: "we
    dont need duplicated information in REVIEW and PLAN", and "add this or update to AGENTS for you to remember to not
    make PLAN include REVIEW stuff".
  - Not worth a fix: a form feed before a whole file's `# type: ignore`, which no editor writes; the template's step
    on a test that failed at random saying a row is added, where the skill next to the table raises an existing row's
    count; the template's last steps, never seen checked as the commit after the final check deletes the plan.
  - The lead also corrected its own record: the twelfth round's longest chain, its **Decided by the lead** line, which
    gave the user's own rule on the steps as the lead's, and two blank lines.
- **Not verified:** none.
- **Resolutions assessed:** the eleven of the twelfth round. They hold. Questioned: AGT-58 and AGT-60 (AGT-64), TST-65
  (TST-68).
- **Findings:** 5: 1 Low-medium and 4 Low.
- **Longest chain:** AGT-40, AGT-58 and AGT-60, AGT-64, at generation 2, on where the lead's choices are kept.
- **Decided by the lead:** on the round's Unspecified item, the report at the convergence takes the **Decided by the
  lead** lines of this branch's rounds only. With the twelfth round's fixes, the developer's choices in the user's
  name: the interface check stops at 50 timer calls, a safety net and not a measured time; the template's **Decided by
  the lead** line comes before Checked and found fine, as the entries have it; the `address-review` skill makes the
  findings fixed outside the loop a step of PLAN.md that names them by ID. The lead rated AGT-64 Low-medium, as an
  instruction that sends an agent the wrong way.
- **Checked and found fine:** AGT-56, AGT-57, AGT-59, AGT-61, AGT-62 and AGT-63; TST-64 and TST-66, and TST-65 but for
  TST-68; the five sections and their names, across the template, the `delegate` skill, AGENTS.md, README.md and
  `.claude/rules/docs.md`; the one message at the convergence; what goes to a review after the converging round;
  every pointer of the diff; REVIEW.md's counts and sums, and AGENTS.md's 14,400 bytes of 15,000.

### 2026-12-06: the thirteenth round's fixes, fourteenth Opus round

- **Scope:** `git diff 436a714 98b2741`, leaving out PLAN.md, `PLAN_SHAPE_KEYS_AND_MODIFIERS.md`, the examples and
  `.idea`, as the user asked.
- **How:** two reviewers on Opus: the instructions and REVIEW.md; the tests. No tests run. Reading settled every
  suspicion, so no probe ran.
  - The lead restored TST-65's **Also covered**, which it had corrected in place: TST-68 is located in `tests/`, so
    step 2 keeps the old entry as it was, with its "Questioned by" line. It added the thirteenth round's longest chain.
- **Not verified:** none.
- **Resolutions assessed:** the five of the thirteenth round. TST-67, AGT-65, AGT-66 and TST-68 hold. Questioned:
  AGT-64 (AGT-67, AGT-68, AGT-69), AGT-64 and AGT-65 (AGT-71).
- **Findings:** 6: 2 Low-medium and 4 Low.
- **Dropped by a decision:** two, by Low-value findings about the tests and docs are not raised: TST-68's resolution
  calling `_diff_commands` a reader that matches at a line start (generation 3), and the correction of TST-65 in place,
  undone above (generation 3).
- **Longest chain:** AGT-40, AGT-58 and AGT-60, AGT-64, then AGT-67 to AGT-69 and AGT-71, at generation 3. Their fix
  is one design in place of the clauses (AGENTS.md, Rethink the design when fixes chain): the report reads this
  branch's entries of REVIEW.md whole.
- **Decided by the lead:** the rethink above, which keeps PLAN.md's plan as it is. On the round's Unspecified item,
  the user's answer on a finding is quoted in the plan's answers, and its resolution gives only its
  wording, with the user and the date. The lead rated AGT-68 Low, as fixing a contradiction is no choice in the user's
  name, and AGT-67 and AGT-69 Low-medium, as instructions that lose or hide the user's report.
- **Checked and found fine:** TST-67, AGT-65, AGT-66 and TST-68; the new test, which fails without its fix;
  `utf-8-sig` in `read`, which changes no tracked file's text; README.md's steps and rows; every pointer of the diff;
  REVIEW.md's counts and sums, and AGENTS.md's 14,517 bytes of 15,000.

### 2026-12-06: the fourteenth round's fixes, fifteenth Opus round

- **Scope:** `git diff 98b2741 d23e95a`, leaving out PLAN.md, as the user asked: instructions and REVIEW.md only.
- **How:** one reviewer on Opus. No tests run. Reading settled every suspicion, so no probe ran.
- **Not verified:** none.
- **Resolutions assessed:** the six of the fourteenth round, and the lead's corrections of TST-65 and the thirteenth
  round's log. They hold. Questioned: AGT-67 (AGT-73), AGT-67 and AGT-69 (AGT-74).
- **Findings:** 2: 1 Low-medium and 1 Low. The lead rated AGT-73 Low-medium, as an instruction that loses the user's
  reason.
- **Dropped by a decision:** one, by Low-value findings about the tests and docs are not raised: the thirteenth round's
  longest chain starting at AGT-40, which no entry marks as followed.
- **Longest chain:** AGT-64, AGT-67 to AGT-69, then AGT-73 and AGT-74, at generation 4.
- **Decided by the lead:** AGT-73 reverses the lead's choice of the fourteenth round: a won't fix's resolution gives
  the user's reason, which a later review needs and PLAN.md doesn't outlive. On the round's Unspecified items, a
  choice made in the user's name inside a resolution gets no mark of its own, as the report reads the resolutions
  whole; a decision a later round replaced is left out of the report, which gives the decisions in force.
- **Checked and found fine:** AGT-67 to AGT-72 against the design; no "one home", "only here" or "a finding's fix"
  left; the restored TST-65; every pointer of the diff; REVIEW.md's counts and sums; AGENTS.md's 14,489 bytes.

### 2026-12-06: the fifteenth round's fixes, sixteenth Opus round

- **Scope:** `git diff d23e95a f34b5ff`, leaving out PLAN.md: the `address-review` skill and REVIEW.md.
- **How:** one reviewer on Opus. No tests run. Reading settled the suspicion, so no probe ran.
- **Not verified:** none.
- **Resolutions assessed:** AGT-73 and AGT-74. They hold, AGT-73 but for AGT-75.
- **Findings:** 1 Low: a few Low, so the rounds on the fixes end once it is fixed, and a round of the entire branch
  comes next.
- **Dropped by a decision:** one, by Low-value findings about the tests and docs are not raised: the user's reason for
  a won't fix, kept in its resolution and in the plan's answers, two places that agree (generation 5).
- **Longest chain:** AGT-64, AGT-67, AGT-73, AGT-75, at generation 5.
- **Checked and found fine:** AGT-73's form against AGT-21's and `review_text.py`'s wordings; AGT-74 against AGENTS.md,
  the `delegate` skill, PLAN_TEMPLATE.md, `developer.md`, `.claude/rules/docs.md` and TEMPLATE.md; no pointer to the
  removed sentences; REVIEW.md's counts and sums.

### 2026-12-06: the entire branch `agent-workflow`, seventeenth Opus round

- **Scope:** `git diff main...07a7ce4`, on the agent workflow only, as the user asked: PLAN.md,
  `PLAN_SHAPE_KEYS_AND_MODIFIERS.md`, the examples, `.idea`, `collection_bake.py` and its Blender tests left out.
- **How:** four reviewers on Opus: the hook, its settings and tests; the agents' files and the skills; the root docs
  and the rules; the tooling's tests, scripts and configs. No tests run. An analyst made ten tiny calls for AGT-79's
  probe, and the lead read a `file://` URL with Read, which answered "File does not exist".
  - Settled as wrong: that a whole Read through a `file://` URL gets past the hook unsized (Read refuses the URL).
  - Not worth a fix: a folder whose name ends in `!`, which the hook passes unsized for Read; a rule saved with a
    byte-order mark now passing the frontmatter check, as Claude Code's reader seems to strip the mark too (generation
    3, the tests only).
- **Not verified:** none.
- **Resolutions assessed:** every one in the four areas. They hold. Questioned: AGT-29 (TST-74), AGT-50 (AGT-77).
- **Findings:** 11: 1 Low-medium and 10 Low. TST-69, in the lead's own record, is fixed. The lead rated AGT-78
  Low-medium, as an instruction that sends the lead to prompt the user at every convergence's next round.
- **Longest chain:** AGT-64, AGT-67, AGT-73, AGT-75, which held, at generation 5. Growing: AGT-29 and TST-74, AGT-50
  and AGT-77, at generation 2.
- **Decided by the lead:** on the round's Unspecified items, the report at the convergence has an analyst list the
  decisions in this branch's entries, with their lines, and the lead reads those lines; mypy and ruff are pinned to the
  versions installed, as the user had the stubs and numpy fixed; ruff's own silencers get no guard, as none is in the
  repository and the reviews look for them. On what lies outside the review's scope: the squash merge's message names
  the fixes the branch made to `collection_bake.py`'s shape keys before the user narrowed it to the agent workflow.
- **Checked and found fine:** the hook's sizing and notes, and every test figure but TST-74's; the agents' tools
  against their instructions; who does what, when the user is asked, what stops the loop and when tests run, across
  the skills, AGENTS.md and README.md; PLAN.md's five sections and where the lead's choices go; `run_tests.py` and
  `scripts/review_lookup.py`, which give no wrong answer; REVIEW.md's counts and sums; AGENTS.md's 14,489 bytes.


### 2026-12-06: the seventeenth round's fixes, eighteenth Opus round

- **Scope:** `git diff c94c290 9b61458`, leaving out PLAN.md: the agents' files, the skills, AGENTS.md, README.md,
  ROADMAP.md, REVIEW.md, the tooling's tests, `run_tests.py` and `requirements-dev.txt`.
- **How:** two reviewers on Opus: the instructions and the root docs; the tests and the configs. No tests run. Reading
  settled every suspicion, so no probe ran.
  - Not worth a fix: the `delegate` skill stopping the loop on "a cost far over what the lead announced", where no
    recorded figure measures a run's cost since AGT-79. The lead compares its announcement with the notices' figures
    and the time, the only measures it has.
- **Not verified:** none.
- **Resolutions assessed:** TST-70 to TST-75 and AGT-76 to AGT-80. They hold. Questioned: TST-72 (TST-78), AGT-76
  (AGT-82), AGT-77 (AGT-81).
- **Findings:** 6 Low: a few Low, so the rounds on the fixes end once they are fixed, and a round of the entire branch
  comes next. TST-78, in the lead's own record, is fixed. So is TST-79, which an analyst found as the lead traced the
  rounds' history for the user.
- **Longest chain:** AGT-64, AGT-67, AGT-73, AGT-75, which held, at generation 5. Growing: AGT-50, AGT-77, AGT-81, at
  generation 3, which the redesign below ends.
- **Decided by the lead:** AGENTS.md's Rethink the design when fixes chain, on AGT-50, AGT-61, AGT-77, AGT-80 and
  AGT-81, each a change of the exceptions to never rewriting an entry. A fixed finding whose test fails alone in the
  final check becomes a new finding that names it, with a "Questioned by" line under its entry, as an unsatisfactory
  resolution and a regression already are. The reopen came with the workflow, with no decision of the user's, and the
  plan doesn't change. It also settles a guard test of a finding answered as not a bug that fails alone, an
  Unspecified item. On the round's other Unspecified items: AGT-80 takes no generation, as it questions no
  resolution, AGT-77's being unresolved when the developer found it; a round the user asks for once the branch's plan
  is deleted gets no rule, as the user who asks is there to say what follows, and it is rare.
- **Checked and found fine:** TST-71's match of a resolution's item alone, and its test against BAK-11's quote;
  TST-73's `NoReturn`, with the Protocol that makes a revert fail mypy; TST-74's 108,900 bytes; AGT-78, TST-70,
  TST-75 and AGT-79 against every doc; REVIEW.md's counts and sums; AGENTS.md's 14,654 bytes.

### 2026-12-06: the eighteenth round's fixes, the docs tests that leave out the lead's files, and the sweep to one doc, nineteenth Opus round

- **Scope:** `git diff 9b61458 4fa52a9`, leaving out PLAN.md: the docs tests that leave out the lead's files,
  the user's rules of the day, and each thing in one doc.
- **How:** three reviewers on Opus: the agents' files and the skills; AGENTS.md, README.md, DECISIONS.md, the rules,
  the hook's docstring and REVIEW.md; the tests and configs. No tests run. Reading settled every suspicion.
  - Settled by the lead before the round: the developer's four disagreements. Three thresholds for wording follow-ups
    are three rules for three steps; "they debate it (SendMessage)" is the lead's message resuming the developer;
    DECISIONS.md's and `blender-check`'s words on a crashed suite say the same; the dates on the table by model's
    claims are history no one acts on.
  - Not written: a test comment that gives the user the shape key plan's exclusion, as the user's rule of the day
    takes every attribution out of the comments; AGENTS.md's step numbers now a pointer to PLAN_TEMPLATE.md, as the
    user's later rule of one doc stands over the earlier "write that in AGENST"; a status reply by SendMessage given to
    "an agent", which only the developer and the runner have; the docs tests run for a change of PLAN.md alone.
- **Not verified:** none.
- **Resolutions assessed:** TST-76 to TST-79 and AGT-81 to AGT-83. They hold. Questioned: AGT-82 (AGT-86).
- **Findings:** 10: 1 Low-medium and 9 Low. 6 count against the convergence: AGT-84, AGT-85, AGT-86, AGT-88, TST-80
  and TST-81. The other 4 are wording that misleads no agent: TST-82, TST-83, AGT-87 and AGT-89. TST-83, in the lead's
  own record, is fixed. One Low-medium, so the rounds on the fixes go on.
- **Longest chain:** AGT-64, AGT-67, AGT-73, AGT-75, which held, at generation 5. Growing: AGT-77, AGT-82, AGT-86, at
  generation 3.
- **Decided by the lead:** on the round's Unspecified items, Review Chains counts a chain's follow-ups across its
  branches, a fan-out in one round included, and its category is the finding's prefix, as the user calls the prefixes'
  counters categories; an analyst's finding, like the runner's, is in no row of the table by model.
- **Checked and found fine:** every new pointer resolves, and each home says what the moved text said but AGT-84 and
  AGT-88; the hook's figures all in its docstring, which a test checks; no test reads the lead's files; REVIEW.md's
  counts and sums, and its header against TEMPLATE.md; AGENTS.md's 14,415 bytes.
### 2026-12-06: REVIEW.md's tests back, the rules on the reviews, and the comparison with `substance-designer-mcp`, twentieth Opus round

- **Scope:** `git diff 4fa52a9 cbb7e0c`, leaving out PLAN.md: REVIEW.md's tests back, the user's rules on the reviews,
  the nineteenth round's findings fixed, the attributions out of every file but the records, and what
  `substance-designer-mcp` had that this repository lacked.
- **How:** four reviewers on Opus: the review skills and `reviewer.md`; AGENTS.md, DECISIONS.md, ROADMAP.md, the
  rules, the `delegate` and `blender-check` skills; the hook and the lint tests; the tests of the docs and of
  REVIEW.md. No tests run. Two probes of the lead's, in its own session, settled AGT-90: a failing command whose
  10,000th byte was a line feed, then one whose 10,000th byte was a space. Each time the hook's note said 9,999
  characters "and all of it reached your context", the rest dropped. Reading settled every other suspicion.
  - Not worth a fix: the template's **Last used** taking a counter other than 0 for a new prefix.
  - Wording that misleads no one, from the reviewers' notes, goes to the developer in one batch (step 4).
- **Not verified:** none.
- **Resolutions assessed:** AGT-84 to AGT-89 and TST-80 to TST-82. They hold. Questioned: TST-82 (TST-89).
- **Findings:** 13: 1 Medium and 12 Low. AGT-90 is Medium, where its reviewer gave Low-medium until a probe, and
  Medium-high should a space be trimmed too, as it was: the note misleads the lead, not a person running a script,
  and the lead's hooks keep most long outputs out of its own session. AGT-91, AGT-94 and TST-89 each merge two
  reviewers' reports. AGT-90, TST-85, TST-86, TST-90, TST-91 and TST-92 are in code and tests, so the round doesn't
  look converged.
- **Longest chain:** TST-82, TST-89, at generation 2.
- **Decided by the lead:** on the round's Unspecified items:
  - a timer registered with no interval runs on Blender's next tick and waits no measured time; if one is ever added,
    `STAYS` keeps it with that reason;
  - a batch of wording fixes needs no test of its own, and the docs tests run on it; step 4 says so, with AGT-94's
    fix;
  - a measurement credited to the user is no attribution of a rule, and the attribution test needn't tell them apart;
  - the 10 minutes `blender-check` gives twice go in the wording batch, to be said once;
  - AGT-84 and AGT-88 gave back what two rules asked before the sweep to one doc moved them, so neither needed the user's word. A
    fix that changes what a rule asks waits for the user (AGENTS.md);
  - a leftover temporary folder after two failures at once is a note under its entry, as `reviewer.md` says: a note
    is no finding, so the user's decision of 2026-11-07 still holds, and TST-89's fix needs no word of the user's.
- **Checked and found fine:** no cap on the rounds is left, and the rules on convergence and on wording say what the
  user's instructions ask; every new pointer resolves; each removed attribution left its rule asking the same; the
  restored tests of REVIEW.md check what they did at feaeb6d; the hook's new tests fail on the count by characters and
  on `splitlines()`; AGENTS.md's 13,821 bytes.
### 2026-12-06: the twentieth round's fixes, twenty-first Opus round

- **Scope:** `git diff a8e2472 bf300f0`, leaving out PLAN.md: the fixes of AGT-90 to AGT-95 and TST-85 to TST-92, and
  the twentieth round's batch of wording.
- **How:** two reviewers on Opus: the instructions and the docs; the hook and the tests. No reviewer ran a test, and
  reading settled every suspicion, with no probe.
  - Wording that misleads no one, from the reviewers' **Wording**, goes to the developer in one batch (step 4).
- **Not verified:** none.
- **Resolutions assessed:** AGT-90 to AGT-95 and TST-85 to TST-92. They hold for what they named. Questioned: AGT-90
  (TST-99, AGT-96), AGT-92 (TST-93), AGT-95 (TST-94), TST-89 (TST-95, TST-96), TST-90 (TST-100), TST-92 (TST-97,
  TST-98).
- **Findings:** 10 Low: TST-93 to TST-101 and AGT-96, each as its reviewer gave it. TST-97, which its reviewer gave as
  new, follows TST-92, whose fix moved the setup calls into `_git`. The first reviewer's Low on "a review runs no
  tests", in `reviewer.md:10, 25` and `TEMPLATE.md:102`, goes in the batch instead: `reviewer.md`'s reader is a
  reviewer, who runs none, and step 6 has the lead run the docs tests, so it makes no agent act wrongly. TST-97 to
  TST-100 are in the tests, so the round doesn't look converged.
- **Longest chain:** TST-82, TST-89, TST-95 and TST-96, at generation 3.
- **Decided by the lead:** TST-96's fix keeps each DECISIONS.md entry's bold line, the decision named in one line,
  which then points to its rule: the rule's text isn't copied, and the entries stay findable by their titles.
- **Checked and found fine:** TST-92's six patterns are, expanded, character for character the old ones; AGT-90's
  cut is decided in one place, and its edge cases fail on an off-by-one and on a count in characters; AGT-91's header
  row and `explanations()`; AGT-93 left no "Notes" naming the reviewer's list of wording; AGT-94's step 4 and its test;
  every changed pointer resolves; `blender-check` gives the 10 minutes once; `python.md`'s sentence on waits matches
  `_found_waits` and `STAYS`; the new functions and constants are typed narrowly; no new attribution, and no new limit
  on the rounds.
### 2026-12-06: the twenty-first round's fixes and the reviews converging on defects, twenty-second Opus round

- **Scope:** `git diff bf300f0 75ef355`, leaving out PLAN.md: the fixes of TST-93 to TST-101 and AGT-96, the
  twenty-first round's batch of wording, and the reviews converging on defects.
- **How:** two reviewers on Opus: the instructions and the docs; the hook and the tests. No reviewer ran a test, and
  reading settled every suspicion, with no probe.
  - Wording that misleads no one, from the reviewers' **Wording**, goes to the developer in one batch (step 4).
    TEMPLATE.md's **Defect.** field stays on a Low that is no defect: step 7's pointer says which meaning holds.
  - Not worth a fix: `blender-check` sends the reader twice to DECISIONS.md, Project rules, a pointer and no copied
    fact.
- **Not verified:** none.
- **Resolutions assessed:** TST-93 to TST-101 and AGT-96. They hold.
- **Findings:** 1 Low, AGT-97, which is no defect. It merges the first reviewer's suspicion and the second reviewer's
  remark outside its area. With no finding above Low and no Low that is a defect, the round looks converged (step 7).
- **Longest chain:** none grew this round. The longest is TST-82, TST-89, TST-95 and TST-96, at generation 3.
- **Decided by the lead:** on the round's Unspecified items:
  - at most about 5 to 7 Lows that are no defect is part of looking converged, as the user's rule of 2026-12-06 has
    it; step 7's wording moves the figure into its condition, in the batch;
  - a Low that is no defect, and that only an addition would fix, is no finding. A copy removed by extracting it counts
    as deleting;
  - each round's **Findings** line says which of its Lows are defects, so the call that ends the rounds can be checked
    from the record.
- **Checked and found fine:** the rule on defects is said once, step 7's three flows agree with it, and no older sentence
  says a finding in code or tests always means another round; its test fails on the old text; `_git` checking by
  default hides nothing a test relied on, and only the two places that expect git to fail pass `check=False`; no
  `_failed(` case of the hook's tests became vacuous at 9,900 bytes; every changed pointer resolves.
### 2026-12-06: the entire branch `agent-workflow`, twenty-third Opus round

- **Scope:** `git diff main...911e549`, leaving out PLAN.md, REVIEW.md, `PLAN_SHAPE_KEYS_AND_MODIFIERS.md`,
  `collection_bake/examples`, `collection_bake/tests/test_shape_key_examples.py`, `.idea`,
  `collection_bake/collection_bake.py` and `collection_bake/tests/test_collection_bake.py`.
- **How:** four reviewers on Opus: the hook; the agents and the skills; the root docs and the rules; the tooling's
  tests, scripts and configs. No reviewer ran a test, and reading settled every suspicion, with no probe.
  - Wording that misleads no one, from the reviewers' **Wording**, goes to the developer in one batch (step 4).
  - Settled wrong: DECISIONS.md's "The final check runs on the commit before the branch's last one" is no copy.
    AGENTS.md sends the reader there for that commit, and the `delegate` skill's The merge says what the last commit
    does.
  - Settled: no tool of the lead's reads a background task's output but Read, which the hook sizes (the lead's tools,
    2026-12-06).
  - Not worth a fix: the Bash allowance in both `analyst.md` and `reviewer.md`, as each agent reads only its own file
    (the `delegate` skill, Which agent for what); ROADMAP.md item 2's Approach saying what AGENTS.md says of its plan,
    an item's text being the user's; `requirements-dev.txt` outside the docs tests, its comment being no claim an agent
    acts on.
- **Not verified:** none.
- **Resolutions assessed:** the resolved entries in the four areas, most of all those since the seventeenth round.
  They hold. Questioned: TST-67 (TST-107), TST-79 (TST-106), TST-87 (TST-105), TST-92 (TST-104).
- **Findings:** 7 Low. TST-102 is a defect, a useful test missing, so the round doesn't look converged. TST-103 to
  TST-107 and AGT-98 are no defect. The lead fixed TST-106, in its own record, in place.
- **Longest chain:** AGT-44's, at generation 3 with TST-106: the fifth time the plan's steps came back into REVIEW.md.
- **Decided by the lead:**
  - a regression of a fixed finding follows it, at its chain's generation plus one;
  - the lead names the work in REVIEW.md by what it did, never by a step of the plan: its own records brought TST-106
    and its earlier forms back;
  - the lead's decisions that set a rule for later rounds, those of the eleventh, fifteenth, nineteenth and
    twenty-second rounds included, go to the user in the report at the convergence (step 7). What the user agrees with
    is then proposed for the skills or DECISIONS.md (step 8);
  - the batch of wording keeps to the limit on a Low that is no defect: its fixes delete or narrow;
  - the user's memory on flagging rounds that don't shrink is enough, with no rule in a skill.
- **Checked and found fine:** the hook's every Bash path, its sizing of Read and `read_file`, its fail-open paths, its
  settings, and tests that leave nothing behind; `find_tests`, `review_lookup.py` and the types of the tooling; who
  does what, what stops the loop and when tests run, the same across the agents, the skills, the templates and
  AGENTS.md; the rule on defects said once; REVIEW.md's status table, Last used, Total and Review Chains; AGENTS.md's
  13,904 bytes; every section pointer.
### 2026-12-07: the twenty-third round's fixes, twenty-fourth Opus round

- **Scope:** `git diff 911e549 e9d1329`, leaving out PLAN.md.
- **How:** two reviewers on Opus: the code and the tests; the instructions and the docs. No reviewer ran a test, and
  reading settled every suspicion, with no probe.
  - Wording that misleads no one, from the reviewers' **Wording**, goes to the developer in one batch (step 4).
  - Settled wrong: `mypy.ini`'s comment "A new script's tests folder is added here" is no copy of README.md's step 4.
    A setting's comment is where `.claude/rules/docs.md` puts what the setting holds, and the step says what to do.
  - Not worth a fix, outside the scope: `collection_bake/collection_bake.py:1744`, `groups + (node,)`, which the
    RUF005 ignore covers though its reason, numpy's arithmetic, doesn't hold there. The branch doesn't change the line,
    and the script is a later branch's.
- **Not verified:** none.
- **Resolutions assessed:** TST-102 to TST-107 and AGT-98. They hold. Questioned: TST-103 (TST-109), TST-104 (TST-108).
- **Findings:** 2 Low, TST-108 and TST-109, neither a defect, so the round looks converged (step 7). The lead fixed
  two leftovers of TST-106 in its own record, in place, as that entry's note says.
- **Longest chain:** TST-92's, at generation 3 with TST-108.
- **Decided by the lead:** `ruff.toml`'s `known-first-party` gets no rule for a new script's shared test module. Lint
  passes without it, and no result changes.
- **Checked and found fine:** the test of a Blender with a window fails with the guard removed, inverted or moved
  after the run; the narrowed ruff key and the two `strict=True`; every pattern rebuilt from `ID` and `LAST_USED`
  matches as before; the hook tests' docstring; TST-106's renames and TST-107's pointers; REVIEW.md's counts and sums;
  AGENTS.md's 13,904 bytes.
### 2026-12-07: the entire branch `agent-workflow`, twenty-fifth Opus round

- **Scope:** `git diff main...e36e249`, leaving out PLAN.md, REVIEW.md, `PLAN_SHAPE_KEYS_AND_MODIFIERS.md`,
  `collection_bake/examples`, `collection_bake/tests/test_shape_key_examples.py`, `.idea`,
  `collection_bake/collection_bake.py` and `collection_bake/tests/test_collection_bake.py`.
- **How:** four reviewers on Opus: the hook; the agents and the skills; the root docs and the rules; the tooling's
  tests, scripts and configs. No reviewer ran a test. The lead probed in its own session what reading couldn't settle.
  - Wording that misleads no one, from the reviewers' **Wording**, goes to the developer in one batch (step 4).
  - Settled wrong, measured by the lead on 2026-12-07: the cap on a successful command's output covers stderr too.
    12,000 bytes on stderr alone, and 6,000 on each stream at once, were each saved to a file, with a preview of 2 KB.
  - Settled wrong: the twenty-fourth round's rewrite of AGT-97's Defect needed a "Questioned by" line of its own. The
    entry has TST-106's, the finding whose fix the rewrite finished.
  - Settled: a reviewer's suspicion that the lead takes for wording has a severity set against the reviewer's, which
    the Findings line gives (step 4), so no text is missing. The reports of the twenty-second and twenty-fourth rounds,
    and two of the twenty-third's, sent none to the batch unnamed.
  - No finding, as only an addition would fix it: `reviewer.md` has reviewers report nothing on the log's text, which
    leaves a pointer into PLAN.md there to the lead. A search of the file finds none, but in quoted defects.
  - The lead renamed one row of the table by model, which named its work only through the row above it.
  - Dropped, outside the scope: a cast in `collection_bake/examples/shape_key_examples.py`.
- **Not verified:** none.
- **Resolutions assessed:** the resolved entries in the four areas, most of all those since the twenty-third round.
  They hold. Questioned: AGT-90 (AGT-99), AGT-97 (AGT-100), TST-88 (TST-111).
- **Findings:** 7 Low. TST-110 and AGT-99 are defects, a wrong result in a rare case and a useful test missing, so the
  round doesn't look converged. TST-111, TST-112 and AGT-100 to AGT-102 are no defect. TST-111 and AGT-100 each merge
  two reviewers' reports.
- **Longest chain:** TST-92's and AGT-44's, at generation 3. This round's follow-ups are at generation 2.
- **Decided by the lead:**
  - AGENTS.md's rule on tests takes the exception for a Low that is no defect (AGT-100), which reverses the lead's
    choice, when the rule on defects came in, to leave AGENTS.md as it was;
  - `ruff.toml`'s `known-first-party` and the template's forms of Found by stay as they are: lint passes either way,
    and TST-79's "by an analyst" says who found it;
  - a step's first Sonnet round that looks converged ends the step's reviews, as every round looks converged by the
    same test;
  - the text the user approves for DECISIONS.md and ROADMAP.md is added after the report at the convergence, where
    the rule on changes after the converging round ends (step 7).
- **Checked and found fine:** every claim of the hook's docstring against its code, `settings.json` against `COMMAND`
  and `READING_TOOLS`, and the figures in the hook tests' comments; `run_tests.py`, `review_lookup.py` and
  `review_text.py` against their tests, and the tests that pin the rule on defects; the types; who does what, what
  stops the loop and when tests run, the same across the agents, the skills, the templates and AGENTS.md; the agents'
  tools against their instructions; every pointer checked; REVIEW.md's status table, Last used, the table by model and
  Review Chains; AGENTS.md's 13,904 bytes.
### 2026-12-07: the twenty-fifth round's fixes, twenty-sixth Opus round

- **Scope:** `git diff e78ae59 410bb4c`, leaving out PLAN.md.
- **How:** two reviewers on Opus: the code and the tests; the instructions and the docs. No reviewer ran a test. The
  lead probed in its own session what reading couldn't settle.
  - Wording that misleads no one, from the reviewers' **Wording**, goes to the developer in one batch (step 4).
  - Settled wrong, measured by the lead on 2026-12-07: AGENTS.md's "PyCharm's `read_file` loads none" holds. A
    `read_file` of `run_tests.py` loaded no rule, and a Read of the same file then loaded `blender-tests.md`.
  - Not worth a fix: comments in `tests/test_review.py` that restate `_git_env`'s docstring, a few lines away in the
    same file.
- **Not verified:** none.
- **Resolutions assessed:** TST-110 to TST-112 and AGT-99 to AGT-102. They hold. Questioned: TST-110 and TST-111
  (TST-113), AGT-100 (AGT-103), AGT-102 (AGT-104).
- **Findings:** 3 Low, TST-113, AGT-103 and AGT-104, none a defect, so the round looks converged (step 7).
- **Longest chain:** at generation 3: TST-92's and AGT-44's, and now AGT-97's with AGT-103 and TST-88's with TST-113.
- **Decided by the lead:**
  - every finding above Low is a defect: `reviewer.md`'s Severity asks only a Low to say whether it is one, and the
    user's words spare only a Low the test;
  - `developer.md`'s report asks the failing run only of the fix of a defect. A plan step's run is AGENTS.md's rule,
    and the report asked no more before.
- **Checked and found fine:** TST-110's test fails without `-z` whatever the user's git settings, and leaves nothing
  behind; `-z` keeps every name git listed before; AGT-99's test fails with `failed and` dropped; the rewrapped
  paragraphs changed no word beyond the fixes; every changed pointer resolves; AGENTS.md's 13,902 bytes.
### 2026-12-07: the entire branch `agent-workflow`, twenty-seventh Opus round

- **Scope:** `git diff main...db4d736`, leaving out PLAN.md, REVIEW.md, `PLAN_SHAPE_KEYS_AND_MODIFIERS.md`,
  `collection_bake/examples`, `collection_bake/tests/test_shape_key_examples.py`, `.idea`,
  `collection_bake/collection_bake.py` and `collection_bake/tests/test_collection_bake.py`. The loop ran this round as
  a question to the user had no answer.
- **How:** four reviewers on Opus: the hook; the agents and the skills; the root docs and the rules; the tooling's
  tests, scripts and configs. No reviewer ran a test, and reading settled every suspicion, with no probe.
  - Wording that misleads no one, from the reviewers' **Wording**, goes to the developer in one batch (step 4).
  - Settled wrong: `.claude/rules/python.md`'s account of `/simplify`, four cleanup agents on reuse, simplification,
    efficiency and altitude. The skill's own description in the lead's session names those four, and the developer's
    runs of 2026-12-07 each started four agents.
  - Settled wrong: the `delegate` skill's "A rule loads once per agent, and a skill's copy in the context keeps the text
    as loaded (AGENTS.md, Working on this project)" is a pointer with a clause saying what is at its home, the form the
    sweep to one doc kept.
  - Not worth a fix: `ruff.toml`'s global ignores, UP031, E501 and E741, each with its reason. Taking them out would
    rewrite many lines for their style alone.
- **Not verified:** none.
- **Resolutions assessed:** the resolved entries in the four areas, most of all those since the twenty-fifth round.
  They hold. Questioned: TST-111 (TST-114).
- **Findings:** 1 Low-medium and 3 Low. AGT-105 is Low-medium, where its reviewer gave Low-medium or Low, as
  instructions that send an agent the wrong way, to skip a test. AGT-106 is a defect, a wrong result in common use. So
  the round doesn't look converged. TST-114 and TST-115 are no defect. TST-114 merges two reviewers' reports.
- **Longest chain:** at generation 3: TST-92's, AGT-44's, AGT-97's, and TST-88's, now with TST-114.
- **Decided by the lead:**
  - AGT-105's fix narrows the rule for generation 3 to what its parenthesis lists, as the user's rule on defects,
    which is newer, asks a defect's fix its test;
  - README.md points to the agents' files and the skills, and summarises the workflow no more (TST-115);
  - a choice the developer makes in the user's name in a batch of wording goes in the next round's Decided line, as the
    batch has no entry.
- **Checked and found fine:** every claim of the hook's docstring against its code and tests, and the figures in its
  tests' comments; `settings.json` against the tests; `run_tests.py`, `review_lookup.py` and `review_text.py` against
  their tests; the types; the agents' tools against their instructions; the loop, the same across AGENTS.md, the
  skills, the agents' files, the templates and README.md; DECISIONS.md's entries pointing to their rules; every pointer
  checked; REVIEW.md's status table, Last used, the table by model and Review Chains; AGENTS.md's 13,904 bytes.
### 2026-12-07: the twenty-seventh round's fixes, twenty-eighth Opus round

- **Scope:** `git diff 3ac34d0 5d9d549`, leaving out PLAN.md.
- **How:** two reviewers on Opus: the code, the tests and the configs; the instructions and the docs. No reviewer ran a
  test. The lead measured what AGT-109 rests on in its own transcripts.
  - Wording that misleads no one, from the reviewers' **Wording**, goes to the developer in one batch (step 4).
- **Not verified:** none.
- **Resolutions assessed:** AGT-105, AGT-106, TST-114 and TST-115. TST-114 and TST-115 hold. Questioned: AGT-105
  (AGT-107), AGT-106 (AGT-109).
- **Findings:** 1 Low-medium and 3 Low. AGT-107 is Low-medium, as AGT-105 was. AGT-109 is a defect, a wrong result in
  common use. So the round doesn't look converged. AGT-108 and TST-116 are no defect.
- **Longest chain:** at generation 3: TST-92's, AGT-44's, AGT-97's and TST-88's. This round's follow-ups are at
  generation 2.
- **Decided by the lead:** a brief to the developer that names instances of a pattern also asks it to measure the
  pattern's other cases, as AGT-109 followed AGT-106 for a program the brief didn't name.
- **Checked and found fine:** AGT-106's cases fail without `cd` and `echo`, and no call that writes counts, a
  redirection, `cd` into a write and `echo` piped into one included; TST-114's pointers resolve; README.md still tells
  a person where each part of the way of working is written; AGENTS.md's 13,813 bytes.
### 2026-12-07: the twenty-eighth round's fixes, twenty-ninth Opus round

- **Scope:** `git diff d27b3f7 7ee30a8`, leaving out PLAN.md.
- **How:** one reviewer on Opus, the code and the instructions together, as the diff was 13 lines. No reviewer ran a
  test. The lead measured in its own transcripts what reading couldn't settle.
  - Not worth a fix, measured by the lead on 2026-12-07: the hook's `_commands` takes a quoted word made only of
    operators, such as the `'|'` of `cut -d '|' -f1 f`, for an operator, so such a reading call isn't counted. Of the
    343 one-line calls of the lead's, in this project's transcripts, whose programs all read, none holds such a word.
    Telling the two apart needs a second way of splitting the line.
  - Settled: whether a Low-medium can be no defect. The twenty-sixth round decided every finding above Low is a
    defect, so the rule for generation 3 limits only a Low that is no defect, as Severity does.
  - No finding, as only an addition would fix it: TEMPLATE.md's entry has no line for whether a Low is a defect. The
    entries say it in their **Fix**, and each round's Findings line says it too.
- **Not verified:** none.
- **Resolutions assessed:** AGT-107, AGT-108, AGT-109 and TST-116. They hold. Questioned: TST-116 (TST-117), whose
  pattern had one more copy.
- **Findings:** 1 Low, TST-117, no defect, so the round looks converged (step 7).
- **Longest chain:** at generation 3: TST-92's, AGT-44's, AGT-97's and TST-88's.
- **Checked and found fine:** AGT-109's case fails without `awk`, and the two cases of readers hold every program of
  `READERS` and every git read; no text but `reviewer.md` and the address-review skill's step 6 limits a fix by
  generation, and both leave every defect its test; every changed pointer resolves.
### 2026-12-07: the entire branch `agent-workflow`, thirtieth Opus round

- **Scope:** `git diff main...38a8539`, leaving out PLAN.md, REVIEW.md, `PLAN_SHAPE_KEYS_AND_MODIFIERS.md`,
  `collection_bake/examples`, `collection_bake/tests/test_shape_key_examples.py`, `.idea`,
  `collection_bake/collection_bake.py` and `collection_bake/tests/test_collection_bake.py`.
- **How:** four reviewers on Opus: the hook; the agents and the skills; the root docs and the rules; the tooling's
  tests, scripts and configs. No reviewer ran a test. The lead measured in its own transcripts what reading couldn't
  settle.
  - Wording that misleads no one, from the reviewers' **Wording**, goes to the developer in one batch (step 4).
  - Not worth a fix, measured by the lead on 2026-12-07 through the hook's own `_only_reads`: of the lead's 450
    one-line Bash calls in this project's transcripts, the hook counts 324. It leaves out by design those with a `$(`,
    a loop, a subshell or `bash -c`, and those that run a program that isn't a read. The reads it misses are five git
    commands, `pwd` and `date`, in 12 calls, none more than 3: the note is approximate, as its docstring says.
  - Settled: README.md's commands for people stay beside the `blender-check` skill's for agents, the copies the sweep
    to one doc kept.
  - Not raised now: the rules the lead decided in the logs, which the user is shown at the convergence (step 7). Where
    one the user agrees with goes is asked then.
- **Not verified:** none.
- **Resolutions assessed:** the resolved entries in the four areas, most of all those since the twenty-seventh round.
  They hold. Questioned: AGT-103 (AGT-111), AGT-107 (AGT-110), TST-89 (TST-121), TST-114 (TST-119), TST-115 (TST-120),
  TST-116 (TST-118). AGT-109's Also covered missed `GIT_READS`, which its note gives.
- **Findings:** 1 Low-medium and 6 Low. TST-118 is a defect, a wrong result in a rarer case, so the round doesn't look
  converged. TST-119 to TST-121 and AGT-110 to AGT-112 are no defect.
- **Longest chain:** at generation 4: TST-88's, with TST-119, and AGT-97's, with AGT-111.
- **Decided by the lead:**
  - the rule for generation 3 goes (AGT-110), as Severity limits the fix of every Low that is no defect at every
    generation since the user's rule on defects;
  - DECISIONS.md's bold line on low-value findings narrows to its entry's two cases (TST-121);
  - a dated measurement stands for a test where no test can run, as the record has kept them.
- **Checked and found fine:** every claim of the hook's docstring against its code and tests, `read_file`'s middle cut
  included; `run_tests.py`'s picking of tests, its guard and its exit codes; `review_lookup.py`, `review_text.py` and
  `docs_text.py` against their tests; the types and configs; the loop, the same across AGENTS.md, the agents, the
  skills and the templates; the user's dated words; every pointer checked; REVIEW.md's status table, Last used, the
  table by model and Review Chains; AGENTS.md's 13,813 bytes.
### 2026-12-07: the thirtieth round's fixes, thirty-first Opus round

- **Scope:** `git diff 4ff2196 8de3acc`, leaving out PLAN.md.
- **How:** two reviewers on Opus: the code and the tests; the instructions and the docs. No reviewer ran a test. A
  runner's probe settled what reading couldn't: TST-122's.
  - Settled by that probe: TST-118 is no defect (its note).
- **Not verified:** none.
- **Resolutions assessed:** TST-118 to TST-121 and AGT-110 to AGT-112. They hold but for those questioned: TST-118
  (TST-122), TST-121 (TST-123) and AGT-110 (TST-124, AGT-113).
- **Findings:** 4 Low, none a defect, so the round looks converged (step 7).
- **Longest chain:** at generation 4: TST-82's, with TST-123, and AGT-105's, with TST-124 and AGT-113.
- **Decided by the lead:** TST-118, settled again as no defect, leaves the flow as it ran: after this round's fixes, a
  round of the entire branch, as after any round on fixes that looks converged (step 7). Had the lead settled TST-118
  as no defect in the thirtieth round, that round would have looked converged, and its fixes would have ended the
  reviews.
- **Outside the diff:** the review skill's rule for generation 5 drops a suspicion on wording whatever its severity,
  and no text says how it sits with the convergence rule. The round of the entire branch reviews it.
- **Checked and found fine:** TST-119's and TST-120's changes, with no other copy of their rules in `tests/`,
  `scripts/`, the hooks and the docs; no text left that limits a fix by generation; AGT-111's and AGT-112's pointers;
  `repo_files`' names past ASCII; the hook's readers `cd`, `echo` and `awk` with their tests.
### 2026-12-07: the entire branch `agent-workflow`, thirty-second Opus round

- **Scope:** `git diff main...2cfa492`, leaving out PLAN.md, REVIEW.md, `PLAN_SHAPE_KEYS_AND_MODIFIERS.md`,
  `collection_bake/examples`, `collection_bake/tests/test_shape_key_examples.py`, `.idea`,
  `collection_bake/collection_bake.py` and `collection_bake/tests/test_collection_bake.py`.
- **How:** four reviewers on Opus: the hook; the agents and the skills; the root docs and the rules; the tooling's
  tests, scripts and configs. Their briefs added a comparison with `substance-designer-mcp`'s main, and the user's
  words that keep a difference. No reviewer ran a test. The lead settled every suspicion by reading, and by `git grep`
  over both repositories' tests.
  - Settled as wrong: the check of the follow-ups' generations, which the user removed on 2026-12-07 to match the
    other repository; TEMPLATE.md's Simplifications line and step 8's list of the Unspecified items in the log, the
    other repository's text, the first by the user's choice of 2026-12-07; the other repository's wording that
    restates another doc, such as step 4's merging of duplicates, which the user's "perfectly align" keeps.
  - Not worth a fix: TEMPLATE.md's path spelled two ways in two tests, either of which fails on a move; the
    twenty-seventh round's Scope naming a question to the user by its number, in a log entry that is never rewritten;
    `mypy.ini`'s "No Any is written anywhere", true while the branch marks no `Any`.
  - Unspecified, for the user (step 8): how a follow-up of several entries is marked, and its generation; where the
    developer's "what only a person can check" goes, and whether the report at the convergence names it; what makes a
    finding trivial enough for the lead to fix, and whether the lead's fix comes with a test; where an answer of the
    user's that changes no step is written; a Read of a binary file that isn't an image, which the hook sizes as text.
- **Not verified:** none.
- **Resolutions assessed:** the resolved entries in the four areas, most of all those since the thirtieth round. They
  hold, but for TST-119 (TST-126) and the fixes the alignment with `substance-designer-mcp` undid (TST-128).
  - The alignment reversed these items of earlier Decided by the lead lines: the sixth round's generation of a
    follow-up of several findings, and its pointer in the `address-review` skill's step 1; the seventh's step added
    after the approval, and every waiting decision asked at the convergence; the eleventh's check only a person can do
    waiting with the questions for the user; the twelfth's review asked with no loop running; the fourteenth's answer
    quoted in the plan; the eighteenth's new finding for a guard test that failed; the nineteenth's Review Chains; the
    twentieth's wording batch with no test; the twenty-second's Lows that are no defect, and its no finding for a fix
    that only an addition would make; the twenty-third's limit on the batch; the twenty-fifth's exception in AGENTS.md
    (AGT-100); the twenty-sixth's findings above Low as defects, and its failing run asked only of a defect's fix; the
    twenty-seventh's narrowed rule for generation 3, and its choices made in a batch; the thirtieth's rule for
    generation 3 removed (AGT-110). With the split of Lows into defects gone, the twenty-second and thirty-first rounds'
    lines on which Lows are defects no longer bear on the convergence.
- **Findings:** 7 Low: TST-125 to TST-129, AGT-114 and AGT-115. TST-127 and TST-128 merge two reviewers' reports. The
  round looks converged (step 7). The longest chain still growing is TST-88's, at generation 5 with TST-126.
- **Decided by the lead:**
  - TST-127's fix names the late narrowing as the exception to AGENTS.md's pinning test. The other repository pins
    its rules in tests, but a late fix there adds no check, and the user's "if in the other repo they are tested then
    lets test as well" follows it;
  - AGT-114: step 6's docs tests go without asking, under the user's "Align all" on the lead's choices. The two rules
    from the user's own words wait for the user;
  - TST-128 and TST-129 are on the lead's own record, so the lead fixes them.
- **Checked and found fine:** every claim of the hook's docstring against its code and tests, unchanged since the
  thirtieth round; every other difference from `substance-designer-mcp`'s main, each the project's nouns or a word of
  the user's that keeps it; the loop, the same across AGENTS.md, the agents, the skills and the templates;
  DECISIONS.md's pointers; REVIEW.md's status table, Last used and table by model; AGENTS.md's 13,740 bytes; tests
  that leave nothing behind.
### 2026-12-07: a limit per test for a hang, the trivial finding and Answered by user, thirty-third round, Sonnet

- **Scope:** `git diff b0fb4b5 27008a9 -- . ':(exclude)PLAN.md'`: a limit per test for a hang in the final check, what
  a trivial finding is, and the plan's section Answered by user.
- **How:** two reviewers on Sonnet: the code and tests; the Markdown files. Their briefs quoted the user's words of
  2026-12-07 on each of the three changes, and named `substance-designer-mcp`'s main for the comparison. No reviewer
  ran a test. The lead settled every suspicion by reading, pytest's `_pytest/faulthandler.py` included.
  - Merged into AGT-116: the docs reviewer's command for a suite in the background and its note on what the runner
    reports for a suite ended by its limit, with the code reviewer's note that the last 5 lines of such a suite's file
    show the bottom of the stack.
  - Not worth a fix: a test that the limit is per test, which needs a measured wait or a check of the route, while the
    code arms the limit for each test by construction; `run_tests.py`'s "about 50 times the slowest test's 2 s", a
    rounding of 2.15 s; the stuck sample test reaching its line within its 1 s limit; the temporary folders and the
    unflushed output a suite ended by its limit leaves, as a killed run does.
- **Not verified:** none.
- **Resolutions assessed:** none in scope.
- **Findings:** 5 Low: AGT-116, AGT-117 and TST-130 to TST-132. The round looks converged (step 7).
- **Decided by the lead:** the code reviewer's Unspecified item, whether `_waits` finds `dump_traceback_later`, is a
  finding (TST-132): `WAITING` already lists `alarm` and `setitimer`, timers of the same kind.
- **Checked and found fine:** each new test fails without the change it guards; the limit cancelled after each test,
  with set-up, tear-down and cleanups inside it, and `setUpClass` and `setUpModule` outside it and used by no test; a
  hang in Blender's own code caught, as `faulthandler`'s watchdog runs without the GIL; types and lint; no text left
  naming the 10 minutes or the 600000 ms as the final check's rule; PLAN.md's five sections described alike in the
  template, the `delegate` skill, AGENTS.md and `docs.md`; the definition of a trivial finding in one place, the others
  pointing there; ROADMAP.md's header sentence; REVIEW.md's new row.
### 2026-12-07: the entire branch `agent-workflow`, thirty-fourth Opus round

- **Scope:** `git diff main...8bc4efc`, leaving out PLAN.md, REVIEW.md, `PLAN_SHAPE_KEYS_AND_MODIFIERS.md`,
  `collection_bake/examples`, `collection_bake/tests/test_shape_key_examples.py`, `.idea`,
  `collection_bake/collection_bake.py` and `collection_bake/tests/test_collection_bake.py`.
- **How:** four reviewers on Opus: the hook; the agents and the skills; the root docs and the rules; the tooling's
  tests, scripts and configs. Their briefs quoted the user's words that set the rules now, and named
  `substance-designer-mcp`'s main for the comparison, with the differences the user's words keep. No reviewer ran a
  test. The lead settled every suspicion by reading, that repository's commit 0c68ca1 by `git show`.
  - Merged: AGT-121, two reviewers' reports. Into AGT-118, the root docs reviewer's note on a suite stopped after its
    last test.
  - TST-134 follows no finding: TST-128's notes covered the choices reversed by then.
  - Not worth a fix: the hook's three differences from that repository's (a shell comment in a Bash line, the saved
    output's size in KB, no sentence that no command is refused), each measured or kept by the user's word in an
    earlier round.
  - The user's answers since the thirty-second round, on its Unspecified items: a follow-up of several findings names
    each and takes the highest of their generations plus one; what only a person can check waits for the user; the
    hook keeps sizing a binary file that isn't an image as text. The user also replaced the sixth round's choice on a
    hung suite, a limit of 10 minutes on the suite, with a limit per test (TST-134).
  - Unspecified, for the user (step 8), raised by two reviewers: whether a fix of an instruction that changes no rule,
    such as a typo, owes a test that pins it. The answer decides whether the lead's trivial fix may touch an
    instruction.
- **Not verified:** none.
- **Resolutions assessed:** those in the four areas, most of all those since the thirtieth round. They hold, but for
  AGT-116 (AGT-119), AGT-117 (AGT-118), TST-106 (TST-133), and TST-90 and TST-130 (TST-135).
- **Findings:** 9 Low: AGT-118 to AGT-122 and TST-133 to TST-136. That is more than the 5 to 7 of a round that looks
  converged (step 7).
- **Longest chain:** at generation 4: TST-106's, with TST-133.
- **Decided by the lead:**
  - AGT-118 is Low, not the reviewer's Low-medium: a hang outside any test is rare, and its cost is the wait until
    the user asks, with no lost work and no wrong result;
  - TST-133 and TST-134 are on the lead's own record, so the lead fixes them.
- **Checked and found fine:** the hook, unchanged since the thirtieth round, each claim of its docstring against its
  code, tests and dated measurements; the agents' tools against their instructions; who does what, when the user is
  asked, what stops the loop, when tests run and when a round looks converged, alike across AGENTS.md, the agents, the
  skills and the templates; REVIEW.md's header, status table, Last used and table by model; DECISIONS.md's pointers;
  `run_tests.py`'s limit and `tests/test_hangs.py`; every other difference from `substance-designer-mcp`'s main, each
  this repository's nouns or a word of the user's that keeps it.
### 2026-12-07: the entire branch `agent-workflow`, thirty-fifth Opus round

- **Scope:** `git diff main...c5114c8`, leaving out PLAN.md, REVIEW.md, `PLAN_SHAPE_KEYS_AND_MODIFIERS.md`,
  `collection_bake/examples`, `collection_bake/tests/test_shape_key_examples.py`, `.idea`,
  `collection_bake/collection_bake.py` and `collection_bake/tests/test_collection_bake.py`. The user asked for it
  after the thirty-fourth round's fixes.
- **How:** four reviewers on Opus, in the thirty-fourth round's four areas, with its briefs' quotes of the user and
  comparison with `substance-designer-mcp`'s main. No reviewer ran a test. The lead settled every suspicion by
  reading.
  - Merged: AGT-123, two reviewers' reports.
  - Not worth a fix:
    - `address-review`'s "never rewrites it", against a pointer into PLAN.md in the lead's log: the rule is about the
      findings' entries (step 5), and the lead takes such a pointer out of its log, as TST-106 and TST-133 did. It
      did so now for the twenty-seventh round's Scope, which named a question to the user by its number;
    - a probe that hangs, which gets no timer: a probe is short and the lead's own, and it asks the runner when a
      probe doesn't come back (AGENTS.md, Keep it simple);
    - an image format Read may show that the hook sizes as text: a look at a result is a small PNG (the
      `blender-check` skill, How a probe runs).
  - The user answered on 2026-12-07 the thirty-fourth round's Unspecified item: a fix of an instruction that changes no
    rule, such as a typo, needs no test that pins it.
  - Unspecified, for the user (step 8): what follows a check only a person can do that fails; whether PLAN.md's first
    commit comes before the user's approval or after it, as step 3 quotes a step from that commit.
- **Not verified:** none.
- **Resolutions assessed:** those in the four areas, most of all those since the thirty-second round. They hold, but
  for AGT-114 (AGT-126), AGT-121 (AGT-123), TST-1 (TST-138), TST-125 (TST-137) and TST-136 (TST-140).
- **Findings:** 9 Low: AGT-123 to AGT-126 and TST-137 to TST-141. That is more than the 5 to 7 of a round that looks
  converged (step 7).
- **Longest chain:** at generation 2: five, each with one follow-up.
- **Decided by the lead:** AGT-126 brings back `substance-designer-mcp`'s text into DECISIONS.md, under the user's
  "lets perfectly align" and "the others lets drop" of 2026-12-07, and the developer writes it, as AGT-124's fix lets
  a brief name such a change.
- **Checked and found fine:** the hook, unchanged since the twenty-ninth round's fix, each claim of its docstring
  against its code, tests and dated measurements; every pointer by file and section; each agent's tools against its
  file; the loop alike across AGENTS.md, the agents, the skills and the templates; REVIEW.md's header, status table,
  Last used and table by model; `run_tests.py`, `tests/test_hangs.py` and `tests/test_run_tests.py`; the port of
  `substance-designer-mcp`'s commit 0c68ca1, word for word.
### 2026-12-07: the analyst's `curl` and the plugin's shell, thirty-sixth round, Sonnet

- **Scope:** `git diff f1b77eb 0472375 -- . ':(exclude)PLAN.md'`: the analyst reads the web with `curl`, and the
  plugin KVE Automation's shell in `plugin/`, with its searchable dropdown of jobs and a group of two fake jobs.
- **How:** two reviewers on Sonnet: the plugin, `mypy.ini` and `ruff.toml`; the agents' files, the tooling tests and
  this record. Their briefs quoted the two steps as the user approved them, and the user's later words. No reviewer
  ran a test. The lead settled every suspicion by reading, PLG-1 and PLG-2 in Blender 5.3.0's own `bl_pkg` sources.
  - Not worth a fix: a plugin whose `register` raises halfway leaves its first classes registered, as every add-on
    does (AGENTS.md, Keep it simple).
  - Notes: `del PluginTestCase`'s comment says the class would run as a test, though it has no test of its own; whether
    the chosen job outlives `read_factory_settings` between tests is unmeasured, and today's order of the tests hides
    it.
  - Unspecified, for the user (step 8): how much of a large `curl` output the analyst caps, and what it does when the
    cap hides what it needs, though Claude Code saves an output past 10,000 characters to a file the analyst reads.
- **Not verified:** none.
- **Resolutions assessed:** none in scope.
- **Findings:** 7: 1 High, 1 Low-medium and 5 Low: PLG-1 to PLG-7. Above Low, so the round doesn't look converged
  (step 7).
- **Decided by the lead:**
  - PLG-1 is High, as the reviewer rated it: the user's checkout is at risk, and the user had just set the repository
    up. Blender's own remedy is the repository's Source set to System, which the lead asked the user to set at once;
  - the rules for the Blender scripts don't cover `plugin/` until the plugin's rules are written (the plan's step on
    the rules and docs), and the MIT notice goes into the zip with the build script.
- **Checked and found fine:** the reload path read in Blender 5.3.0 (`load_scripts` unregisters, `reset_all` reloads,
  `enable` registers), with no double registration; `register` and `unregister` the reverse of each other; the
  dropdown's rows and submenus traced; the manifest against Blender's validators; `mypy.ini` and `ruff.toml`; the
  analyst's `curl`, said once, with nothing contradicting it, and its test; the table by model's sums.
### 2026-12-07: the thirty-sixth round's fixes, thirty-seventh round, Sonnet

- **Scope:** `git diff 7d5c026 15b4952 -- . ':(exclude)PLAN.md'`: the fixes of PLG-1 to PLG-7.
- **How:** two reviewers on Sonnet: the plugin, its tests and `ruff.toml`; README.md, `.gitignore`,
  `tests/test_docs.py` and this record. No reviewer ran a test. The lead settled every suspicion by reading, PLG-11 in
  Blender 5.3.0's `cli/blender_ext.py` and PLG-12 in its `bl_extension_ops.py`.
  - Notes: the plan's step 2 says a job brings one line in the list of jobs, and it needs its import too, as PLG-4's
    fix says. RUF012 is left out for the menus' `bl_options` too, which register as the operator's do, unmeasured.
    PLG-1's, PLG-2's and PLG-5's resolutions lacked their **Cause** or **Also covered**: the lead added them from the
    developer's report.
  - Unspecified, for the user (step 8): how to try the zip while the plugin's dev repository stays System. README.md
    doesn't say to disable the dev extension and install the zip in another repository. The lead recommends that the
    build script's step document it.
- **Not verified:** none. PLG-12's Uninstall Marked is unmeasured, but its fix narrows the sentence to what was
  measured, which holds either way.
- **Resolutions assessed:** PLG-1 to PLG-7 hold, but for PLG-3's claim of a mutation its test catches (PLG-8), the
  zip test's expected list (PLG-9), PLG-2's comment (PLG-11), PLG-1's README sentence (PLG-12) and its test's name
  (PLG-13).
- **Findings:** 6 Low: PLG-8 to PLG-13, each generation 2. Only Lows, so the round looks converged (step 7): the
  developer fixes them in one batch, with no new round. The longest chain still growing: generation 2.
- **Decided by the lead:** PLG-11 and PLG-12 are trivial, a comment and a sentence, so the lead fixed them. PLG-13's
  fix is a rename, not a Blender test of what Uninstall does (AGENTS.md, Keep it simple).
- **Checked and found fine:** the tests' cleanups, after `load_instead` too; the dropdown's draw order; the tests'
  independence of their order; `Layout` against the keywords the plugin passes; README.md's steps and command against
  Blender 5.3.0's code (the Repositories popover, the + menu, the Advanced panel's Source, `repo-add`'s arguments,
  `uninstall_packages` and `.blender_ext/`, `extension_repos_files_clear`, Reload Scripts); this record's counts and
  sums.

### 2026-12-07: Collection Bake moved into the plugin, thirty-eighth round, Sonnet

- **Scope:** `git diff 2bba54d 031bfb7 -- . ':(exclude)PLAN.md'`: step 3's first part. Collection Bake is a job of the
  plugin, in modules, with shared modules, its settings properties on the Scene and its bake an operator, and the rules
  and docs follow the move. The commits from 3f52bab to 2bba54d hold only the plans' and ROADMAP.md's records of the
  user's words, and weren't reviewed.
- **How:** three reviewers on Sonnet: the job's code; its tests and the tooling; the docs, rules and records. Their
  briefs quoted steps 3 and 5 as the user approved them, and the user's later words. Before the round, the lead compared
  the old script's 108 functions and classes with the new modules by their syntax trees: 94 were the same once each read
  of a setting was renamed, and the code's reviewer compared the 14 others. No reviewer ran a test. A runner probed one
  suspicion in Blender 5.3.0 with a window, and an analyst read Blender 5.3.0's source for another.
  - Settled as wrong: the Bake button, pressed in the 3D viewport's sidebar, would have its operators filter the objects
    by the viewport's Local View or Local Collections, where the Text Editor's run didn't. Measured in five cases, the
    default viewport, Local View of the three meshes and of one, Local Collections on, and no area: each merged the
    three meshes into the same result.
  - Settled as no finding: the job's README says Edit > Undo removes the whole bake at once, and no test checks it. The
    developer measured it in a window on 2026-12-07, and without a window Undo can't run, so it is a person's check,
    which the lead asks the user.
  - Notes: each of the job's tests now registers the plugin in its setUp; the tests find the result as the active
    object, which the bake sets only when the result is visible. Two reviewers each wrote a file into the lead's
    scratchpad, a diff and a copy of the old script, against their rules: the lead deleted both.
  - Unspecified, for the user (step 8): whether Repeat Last may run a whole bake again, as the Bake operator has
    `REGISTER`; and the plugin's shell, `plugin/kve_automation/__init__.py` and `jobs/__init__.py`, which
    `blender-scripts.md`'s `paths:` leave out. The lead proposes to bring the shell under the rule in the rules step.
- **Not verified:** none.
- **Resolutions assessed:** none in scope. The move undid TST-103's narrowed key: TST-142.
- **Findings:** 11, 1 Low-medium and 10 Low: BAK-18 to BAK-21, PLG-14, TST-142 to TST-146 and AGT-127. Above Low, so the
  round doesn't look converged (step 7). The developer fixes them, and the next round reviews the fixes with the step's
  second part. The longest chain still growing: TST-142, after TST-103.
- **Decided by the lead:** TST-144, TST-145, TST-146 and AGT-127 are trivial, a sentence or a path each, so the lead
  fixed them. BAK-21 is fixed with the step's second part, which rewrites the job's README for the panel. The next round
  reviews the fixes and the second part together, both being step 3's.
- **Checked and found fine:** the 31 settings' defaults, types, choices and labels against the old script; `load` and
  every read of a setting; the operator's `poll`, `execute` and its clean-up after a stop; registration, unregistration
  and Reload Scripts' purge, the lazily imported modules included; no import cycle; `shared/` generic, used by the job,
  importing only `bpy`, numpy and the standard library; `SETTINGS` setting every property; each moved test against its
  old form; `run_tests.py`'s discovery and `sys.path`; the rules' changes against step 5; the two READMEs against the
  code; this record's IDs paragraph and its table by model.

### 2026-12-07: step 3's second part and round 38's fixes, thirty-ninth round, Sonnet

- **Scope:** `git diff 031bfb7 06086b0 -- . ':(exclude)PLAN.md'`: the job's body in the panel, its sections, dropdowns,
  lists to tick and tables, the Bake button that names its collection, and the fixes of round 38's findings.
- **How:** three reviewers on Sonnet: the code; the tests and the tooling; the docs and the records. Their briefs quoted
  step 3 as the user approved it, and the user's later words. No reviewer ran a test. A runner probed two suspicions in
  Blender 5.3.0 without a window.
  - Settled as wrong: the panel's real layout calls, and the lists that start closed, unmeasured but for a recording
    layout. The developer's pictures of the panel, from a Blender with a window, show the five sections open, the two
    lists closed, and the panel drawn whole.
  - Dropped by the user's decision: RUF012 left out for all of `plugin/`, tests and examples included, as the user chose
    on 2026-12-07.
  - Not worth a fix: a result's original renamed after the bake is already a stop of the script's; BAK-26 only makes the
    button say so.
  - Notes: TST-142 and TST-144 are regressions of TST-103's and TST-109's fixes by the move, not follow-ups, which round
    38's "longest chain" meant. BAK-21's resolution cites the pictures of the second part, which live outside the
    repository; its tests are named in BAK-22. A reviewer's search printed a few lines of PLAN.md, which it didn't open.
    The user reported an error of the plugin in their own Blender, which restarted before anything could be read: the
    lead asked them for its text.
  - Unspecified, for the user (step 8): whether the map's cell of Texture Names and Bit Depth per Map is a dropdown of
    the maps rather than a field to type in; whether the tables have column headers and the numbers limits; whether the
    tables' operator goes to `shared/` before a second job needs it.
- **Not verified:** none.
- **Resolutions assessed:** BAK-18, BAK-19, BAK-20, PLG-14, TST-142, TST-145, TST-146 and AGT-127 hold. BAK-21, TST-143
  and TST-144 hold but for BAK-22, TST-147 and TST-148.
- **Findings:** 9, 1 Low-medium and 8 Low: BAK-22 to BAK-28, TST-147 and TST-148. BAK-24, two maps given one file name,
  is the old script's, outside the diff, and the panel's tables make it easy to reach. Above Low, so the round doesn't
  look converged (step 7). The longest chain still growing: generation 2.
- **Decided by the lead:** BAK-24 is fixed in the branch, a stop before the bake, as the tables invite it and the bake
  otherwise behaves as the script did. TST-148 is trivial, a sentence, so the lead fixed it.
- **Decided by the developer in step 3's second part,** listed here for the user: the Bake button at the top, under the
  dropdown, larger, with an icon, naming the original when a result is picked; the reason under it with an info icon;
  the section titles in Title Case, all open at first; Always Bake and Never Bake each a section that starts closed, its
  title naming the ticked maps; the maps to tick a fixed list of the Principled BSDF's inputs in Blender 5.3, which a
  test compares with the node; a table's row as fields with an X, and an Add button that takes the first map the table
  lacks; Bake Padding in pixels greyed out while Auto is on; the tables' operator without `REGISTER`.
- **Checked and found fine:** the panel writes no data while it draws; the section names are unique; the table
  operator's actions on a table whose rows live in code; registration and unregistration of the new classes; the bake's
  behaviour unchanged by the panel; the Bake button's poll and its reason; the recording layout against Blender's
  `UILayout`; the panel's tests against mutations of the panel; REVIEW.md's counts and sums.

### 2026-12-07: round 39's fixes, fortieth round, Sonnet

- **Scope:** `git diff 06086b0 3214e11 -- . ':(exclude)PLAN.md'`: the fixes of BAK-22 to BAK-28 and TST-147, and the
  lead's of TST-148.
- **How:** two reviewers on Sonnet: the code and the tests; the docs and the records. No reviewer ran a test. The lead
  settled every suspicion by reading. The clipped reason, BAK-32, rests on the clipping this repository measured for the
  dropdown's label (`plugin/kve_automation/__init__.py`).
  - Dropped as low value (DECISIONS.md, Low-value findings about the tests and docs are not raised):
    `tests/test_docs.py:137-138` citing Adding a script for what a script's folder is, which no one acts on; BAK-22's
    test naming its nine buttons by hand, generation 3 and only a test's.
  - Notes: BAK-23 follows BAK-21, generation 2, as its README half came with BAK-21's fix; its title lacks the mark, and
    a note under it says so. The reasons under the Bake button are drawn untranslated, which changes nothing, as they
    are sentences. The tests' `TODAY` keeps the move's word, which no one reads as a date.
  - Unspecified, for the user (step 8): whether the check of the endings ignores capitals on every system, as it does
    for the Mac's disk; whether it takes all 31 maps, as the developer decided in BAK-24, or only those the bake writes.
- **Not verified:** none.
- **Resolutions assessed:** BAK-24 to BAK-28, BAK-22, TST-147 and TST-148 hold, but for the follow-ups BAK-29 to BAK-34
  and TST-149.
- **Findings:** 8 Low: BAK-29 to BAK-34, PLG-15 and TST-149. Only Lows, so the round looks converged (step 7): the
  developer fixes them in one batch, with no new round, and step 3's reviews are then done. The longest chain still
  growing: generation 3, BAK-29 and TST-149.
- **Decided by the lead:** BAK-33, BAK-34 and TST-149 are trivial, a sentence each, so the lead fixed them. PLG-15,
  outside the diff, joins the batch, as its test costs a line.
- **Decided by the developer in round 39's fixes,** listed here for the user: the Bake button is disabled whenever a
  bake would only stop, which goes beyond "enabled only when a collection is picked"; the check of the endings takes all
  31 maps and ignores capitals.
- **Checked and found fine:** `source_of` against the old `find_source`, case by case, its messages unchanged; the check
  of the endings before any lookup, over the names the bake writes; the 31 default endings distinct; the tooltips' text
  and its test; `fill_defaults` for one table; `translate` off for data only; the types and their guards; the README's
  claims against the code; this record's counts, sums and "Questioned by" lines.

### 2026-12-07: the report in the panel, forty-first round, Sonnet

- **Scope:** `git diff 4f2680e a5cda30 -- . ':(exclude)PLAN.md'`: step 4, the report of a bake in the panel, kept on the
  window manager, with what every job's report needs in `plugin/kve_automation/shared/report.py`.
- **How:** two reviewers on Sonnet: the code; the tests and the docs. Their briefs quoted step 4 as the user approved
  it, ROADMAP.md's decisions on the report, and the user's later words. No reviewer ran a test. A runner probed one
  suspicion in Blender 5.3.0 without a window.
  - Notes: PLG-14's resolution names the manifest's test as it was, renamed since for the clipboard; records aren't
    rewritten. The Copy operator raises on a report's name it doesn't know, which only a script could give, as its
    button always names the report. A bake that crashes leaves no report, and Blender shows the error. How a list of one
    warning draws wasn't pictured.
  - Unspecified, for the user (step 8): whether the report may outlive an Undo of its bake, which it does, as the window
    manager isn't undone, and the step says it lasts until the next bake; whether the stop's popup needs a repeatable
    test, as only the pictures in a window show it.
- **Not verified:** none.
- **Resolutions assessed:** none in scope. PLG-17 follows BAK-25's fix, whose pattern it missed.
- **Findings:** 6 Low: BAK-35 to BAK-38, PLG-16 and PLG-17. Only Lows, so the round looks converged (step 7): the
  developer fixes them in one batch, with no new round, and step 4's reviews are then done.
- **Decided by the lead:** BAK-38 is trivial, two sentences, so the lead fixed it, without a handler that clears the
  report on a file's load: the step says the report lasts until the next bake.
- **Decided by the developer in step 4,** listed here for the user: the result line "Done: <result>, no warnings", "1
  warning" or "N warnings", or "Stopped: <reason>" with the reason alone; a check mark or a cross as its icon; the
  status bar's line as information, or as a warning after a stop; Copy's text the result line, the details, then the
  warnings; a bake clears the report as it starts; under the Bake button, the result line, the list of up to five rows,
  the selected warning's text, Details closed, then Copy Report; no box around the report, as a box costs a sidebar's
  line 3 or 4 characters; wrapped text as a paragraph in an aligned column, the Bake button's reason included.
- **Checked and found fine:** the registration order of the report's classes and property; the warnings' list, its rows
  labels that can't be renamed, its index under filter and sort; the panel's `draw` writing only what Blender itself
  adds on reading; the Details section's name unique per job; each job's report kept apart; every line of the old Text
  Editor report reaching the panel and Copy; `tell`'s return and status line; the manifest's `clipboard` and its reason;
  the recording layout's `template_list` and `draw_item` against Blender's; the new tests against what they guard; the
  README's other claims; this record's table by model.

### 2026-12-07: the rules and docs of a plugin, forty-second round, Sonnet

- **Scope:** `git diff 0562869 4d546bd -- . ':(exclude)PLAN.md'`: step 5, the rules, the skills, the agents' files,
  AGENTS.md and README.md rewritten for the plugin and its jobs, with their pin tests.
- **How:** two reviewers on Sonnet, each told to read its own file from disk, which the commit changed: the
  instructions; README.md and the tests. Their briefs quoted step 5 as the user approved it, and the user's words on
  shared modules. No reviewer ran a test. The lead settled every suspicion by reading.
  - Notes: the fake jobs have no README, and the zip holds them until they go before the merge; a job's test helper
    isn't in ruff's `known-first-party`, which `ruff check --fix` sorts without failing.
  - Unspecified, for the user (step 8): `blender-tests.md` now asks every job's tests to go through the plugin and its
    button's operator, as step 3 asked of Collection Bake's; and `docs.md` has no row for what the plugin itself does
    for a person, its tab, dropdown and report, which README.md's opening carries.
- **Not verified:** none.
- **Resolutions assessed:** none in scope.
- **Findings:** 5 Low: AGT-128 to AGT-130, TST-150 and TST-151. Only Lows, so the round looks converged (step 7): the
  developer fixes them in one batch, with no new round, and step 5's reviews are then done.
- **Decided by the developer in step 5,** listed here for the user: the rule files keep their names, only their titles
  change; README.md's table keeps its Blender column; "script" stays where it is still generic.
- **Checked and found fine:** the rules' `paths:` against the files they are for, and `run_tests.py`'s against
  `blender-tests.md`'s; every ask of the old rule kept or followed; the sentences against the code they describe;
  README.md's Installing the plugin against Blender 5.3.0's own code; Adding a job's steps against the `Job` Protocol,
  `JOBS`, `run_tests.py` and `mypy.ini`; the mypy probe of a setting's typing; the suite's count, 137; AGENTS.md within
  its budget; REVIEW.md's IDs paragraph and table by model.

### 2026-12-08: the build script, forty-third round, Sonnet

- **Scope:** `git diff 134ea6f a1197b8 -- . ':(exclude)PLAN.md'`, as far as step 6 goes: `scripts/build_plugin.py`, its
  tests, the zip's tests, README.md's Installing the plugin and Building the zip, and the rule that the upload waits for
  the user's word. The commit's greying of Bit Depth for Targa wasn't reviewed: step 7, which the user asked for since,
  removes Targa, and its review takes the panel.
- **How:** one reviewer on Sonnet, told to read its file and AGENTS.md from disk, and never to run `gh`, a push, a tag
  or the script. No reviewer ran a test. The lead settled every suspicion by reading, TST-152 in `gh`'s manual, which
  says a release created with a file is a draft, its upload and its publishing separate requests.
  - Not worth a fix (AGENTS.md, Keep it simple): the guard before the upload asks git which files changed, and a file
    that a person's own git-ignore hides could reach the zip; TST-153 narrows the docstring's claim instead. Asking
    GitHub, not the local branches, whether the commit is pushed.
  - Notes: the release doesn't exist before the first upload, which waits for the user's word. With immutable releases
    turned on in GitHub, the upload would stop at the delete, saying so.
  - Unspecified, for the user (step 8): what the upload does when `gh release view` fails for another reason than a
    missing release, such as the network; it goes on as for a first upload, whose creation then fails.
- **Not verified:** none.
- **Resolutions assessed:** none in scope.
- **Findings:** 3 Low: TST-152 to TST-154. Only Lows, so the round looks converged (step 7): the developer fixes them in
  one batch, with no new round, and step 6's reviews are then done.
- **Decided by the developer in step 6,** listed here for the user: the upload deletes the release `latest` and its tag,
  then makes both again at the commit built; it refuses before anything on GitHub changes when `plugin/` or LICENSE has
  a change not committed, or the commit isn't pushed; the build deletes the older zips in `dist/`; LICENSE is added to
  Blender's zip after the build, as Blender's build can't reach outside the plugin's folder; the script runs on a Mac,
  finding Blender in /Applications; the Targa line reads "Targa files are always 8 bit.".
- **Checked and found fine:** `gh` and `git` run as lists, never through a shell, and no test reaches the real `gh`; the
  order of view, delete and create, and the guards before them; `validate` before any zip is made; the zip's contents
  and LICENSE; the newest Blender found as the `blender-check` skill finds it; README.md's steps against Blender 5.3.0's
  install; the upload's rule in AGENTS.md and the `delegate` skill, pinned; AGENTS.md within its budget.

### 2026-12-08: file formats by kind of map, forty-fourth round, Sonnet

- **Scope:** `git diff a67d20d 71dc708 -- . ':(exclude)PLAN.md'`: step 7, each kind of map with its format, PNG by
  default, colour PNG or JPEG, Targa and TIFF gone.
- **How:** two reviewers on Sonnet, each told to read its file and AGENTS.md from disk: the code; the tests and the
  docs. Their briefs quoted step 7 with the user's words. No reviewer ran a test. A runner probed one suspicion in
  Blender 5.3.0 without a window.
  - Settled as wrong: with Pack into .blend on, the packed copy of a colour map is the very JPEG on disk, at its quality
    (measured, BAK-43's probe).
  - Notes: a greyed colour row of Bit Depth per Map draws the colour maps' Bit Depth, so a test of each setting drawn
    once would count it twice with such a row; none has one. The settings `file_format` and `bit_depth` are gone, and a
    .blend saved with them bakes at the kinds' defaults, as the plugin hasn't been released.
  - Unspecified, for the user (step 8): the first Add of Bit Depth per Map, Q9 already asked; whether the JPEG warning
    reads the bake's padding, as the user approved, or the UV gap between islands.
- **Not verified:** none.
- **Resolutions assessed:** BAK-39 holds.
- **Findings:** 8 Low: BAK-40 to BAK-46 and PLG-18. Only Lows, so the round looks converged (step 7): the developer
  fixes them in one batch, with no new round, and step 7's reviews are then done.
- **Decided by the developer in step 7,** listed here for the user: PNG's compression is no setting, as `Image.save`
  takes none and `save_render` applies the view transform; the labels Colour Maps, Data Maps, Normal Maps, Bit Depth
  under each and JPEG Quality, as the sidebar cuts "Colour Bit Depth"; the formats of data and normal maps, one value
  each, shown disabled; a disabled option can't change, where Bake Padding under Auto is greyed but editable; JPEG
  Quality shown disabled at 90 while colour maps are PNG; a colour row of Bit Depth per Map keeping its value for when
  colour maps are PNG again; the JPEG warning's two wordings; If Result Exists checking each map's own extension.
- **Checked and found fine:** one function decides a map's format, for the save, the checks, the warning, Add and the
  panel; `bit_depth`'s order, JPEG's 8 first, then a row, then the kind's; the kinds against Blender's sockets, pinned;
  the files a bake writes and finds, and Stop never overwriting another format's file; the reset on a real change;
  `enabled` and `active` in the panel; `saved_as` against the PNG and JPEG formats; the new tests reading the files and
  failing without what they guard; Targa and TIFF gone from every file; this record's counts.

### 2026-12-08: pictures in the READMEs, forty-fifth round, Sonnet

- **Scope:** `git diff 979e68a e8befa5 -- . ':(exclude)PLAN.md'`: step 8, README.md's and Collection Bake's pictures,
  kept out of the zip, and their docs test.
- **How:** one reviewer on Sonnet, told to read its file and AGENTS.md from disk; it looked at each picture. No reviewer
  ran a test. The lead settled every suspicion by reading.
  - Settled as wrong: the README's "one of the 3 textures the bake saved, with Roughness and Metallic" shows in no
    picture and can't be checked again: the developer's report of the bake lists the three it saved, BaseColor, Metallic
    and Roughness.
  - Notes: the pictures hold no text chunk, and nothing of the user's; two phrases of the skill's new facts are loose,
    "no taller than the screen" where 961 px of 1080 was measured.
  - Unspecified, for the user (step 8): retaking the pictures when the panel changes, which no rule asks, and the scene
    of the before and after, built by a script outside the repository; the developer proposed a ROADMAP.md item for a
    script that retakes them.
- **Not verified:** none.
- **Resolutions assessed:** none in scope.
- **Findings:** 2 Low: PLG-19 and TST-155. Only Lows, so the round looks converged (step 7); the lead fixed both, and
  step 8's reviews are done.
- **Decided by the lead:** PLG-19 and TST-155 are trivial, a line of a test's list and a test's name, so the lead fixed
  them.
- **Decided by the developer in step 8,** listed here for the user: README.md's picture shows the dropdown closed, as
  open it lists the fake jobs; the sidebar 340 px wide, as 280 cuts two labels; Textures open in the panel's picture,
  the other sections closed, as the whole panel is taller than a window; a hat with a Layer Weight sheen, so the report
  shows a warning; every setting at its default; each README's pictures in a `pictures` folder beside it, which the
  manifest leaves out of the zip; every job's README holding a picture.
- **Checked and found fine:** each picture against its README's sentences and alt text, the counts included; the
  settings shown against their defaults; nothing private in the pictures; the pictures out of the zip; the docs test
  failing without the pictures; Adding a job's new step against its test; this record's table by model.

### 2026-12-08: the entire branch `plugin`, forty-sixth round, Opus

- **Scope:** `git diff main...plugin -- . ':(exclude)PLAN.md' ':(exclude)REVIEW.md'` at 2eeffa6: the plugin KVE
  Automation and its first job, Collection Bake, with its tests, the tooling, the build script, the docs and the
  instructions, 72 files.
- **How:** five reviewers on Opus, the lead passing `model: opus`, each told to read its file and AGENTS.md from disk:
  the plugin's shell and shared modules; Collection Bake's code; its tests; the tooling and the build; the docs and the
  instructions. Their briefs pointed to a copy of the plan's steps, as the user approved them with their later words. No
  reviewer ran a test. A runner probed one suspicion in Blender 5.3.0 without a window; the lead settled the others by
  reading, TST-156 in GitHub's documentation of a release's `target_commitish`, unused when the tag exists.
  - Notes: a reviewer's search printed a few lines of PLAN.md, which it didn't open. The recording layout applies
    `active` and `enabled` when a row is drawn, as the panel always sets them first. When the fake jobs go, the tests of
    the dropdown that use their group need groups of their own. Old "scripts" wording stays in ROADMAP.md's header. JPEG
    Quality's comment says "0 to 9" where 1 to 9 was measured.
  - Not worth a fix (AGENTS.md, Keep it simple): the settings kept in 32 bits give a padding 1 px smaller at a texture
    size that isn't a power of two; two rows of a table for one map, the last of which wins, as in the old script.
  - Unspecified, for the user (step 8): whether the upload may publish any pushed commit, a branch's included, or only
    `main`'s; and the fake jobs, which the user is asked about now, as TST-160's fix waits for them.
- **Not verified:** none.
- **Resolutions assessed:** every finding of the branch, PLG-1 to PLG-19, BAK-18 to BAK-47, TST-142 to TST-155 and
  AGT-127 to AGT-130: all hold, but for the follow-ups below.
- **Findings:** 18, 2 Low-medium and 16 Low: BAK-48 to BAK-53, PLG-20, TST-156 to TST-165 and AGT-131. Above Low, so the
  round doesn't look converged (step 7): the developer fixes them, an Opus round reviews the fixes, then an Opus round
  the entire branch again. The longest chain still growing: generation 2.
- **Decided by the lead:** BAK-53, TST-157, TST-162 to TST-165 and AGT-131 touch docs alone, so the lead fixed them;
  TST-157 writes in ROADMAP.md's item 7 the user's choice of PNG or EXR for the height map, which only PLAN.md held.
- **Checked and found fine:** registration, Reload Scripts and the dropdown; the report and its Copy; every setting from
  its property to its reads; the formats, bit depths and files of a bake; the bake's clean-up; the bake against the old
  script outside what the steps changed; each moved test against `main`'s; `saved_as`; `run_tests.py`; the build
  script's guards and the order of its `gh` calls; `ruff.toml` and `mypy.ini`; every pin test; the READMEs against the
  code and the pictures; the rules' `paths:`; DECISIONS.md unchanged.

### 2026-12-08: the forty-sixth round's fixes, forty-seventh round, Opus

- **Scope:** `git diff 4c93202 69a0816 -- . ':(exclude)PLAN.md'`: the fixes of BAK-48 to BAK-52, PLG-20, TST-156,
  TST-158 to TST-161, and the fake jobs gone, at the user's word, with the tests that simulate jobs in groups.
- **How:** two reviewers on Opus, the lead passing `model: opus`, each told to read its file and AGENTS.md from disk:
  the plugin's part, `-- plugin`; the build script's, the tooling's and the docs' part. No reviewer ran a test, `gh`, a
  push or a tag. The lead settled the four suspicions by reading.
  - Notes: TST-158's stop test doesn't check that `gh api` didn't run, a note under TST-158 at generation 3. The
    reviewer of the tooling had no web tool, and read `gh`'s installed manuals instead; the script stops, never
    publishes wrongly, if GitHub's or `gh`'s words differ from what it reads.
  - Not worth a fix (AGENTS.md, Keep it simple): from memory of `gh`'s source, not verified, `gh release delete
    --cleanup-tag` on a draft left by a failed `create` may fail on a tag the draft never made, and the message then
    says a tag may be left when none is (TST-152's code, older than this diff). It is rare, and the message says to look
    at GitHub first.
  - Unspecified, for the user (step 8): README.md's picture, `pictures/plugin.png`, shows Collection Bake's whole
    panel; whether a change of that panel retakes it too, as `.claude/rules/docs.md` names only the job's README
    pictures.
- **Not verified:** none.
- **Resolutions assessed:** BAK-48 to BAK-52, PLG-20, TST-156 and TST-158 to TST-161: all hold, but for the
  follow-ups below.
- **Findings:** 4 Low: BAK-54, PLG-21, TST-166 and AGT-132. The round looks converged (step 7): the developer fixes
  them in one batch, then an Opus round reviews the entire branch, after step 9, which the user added. The longest
  chain still growing: TST-166, generation 3.
- **Checked and found fine:** the mutations of PLG-3, PLG-8 and PLG-15, which the tests of the dropdown still catch;
  the search on every menu; the unregistering of the groups' submenus; the clean-up of the plugin's copies; no fake job
  left in the repository; `SettingRow` and `rows_of` against the five settings that hold rows; BAK-48's bakes telling
  each pair of kinds apart; the popup's icon type; the old script's settings against the new; the fake `gh` never
  reaching the real one; the order of the `gh` calls against `gh`'s manuals; the new rule on the pictures, said in one
  doc and pinned; this record's counts and sums.

### 2026-12-08: step 9, normal maps in both conventions and the tables' menus, forty-eighth round, Sonnet

- **Scope:** `git diff a10f852 9cdd04a -- . ':(exclude)PLAN.md'`: step 9, the normal maps saved as `_GL` and `_DX`,
  Normal Format gone, the Add menus and the rows' map dropdowns, Bit Depth per Map for data maps only, with the job's
  README, its pictures, the root picture, the `blender-check` skill's count and ROADMAP.md's item 7.
- **How:** three reviewers on Sonnet, each told to read its file and AGENTS.md from disk: the bake's part; the settings
  and the panel; the tests and the docs. Their briefs pointed to a copy of the step as the user approved it, with the
  user's later words. No reviewer ran a test. A runner probed BAK-60 in Blender 5.3.0 without a window. An analyst read
  BAK-57's path in Blender 5.3.1's source, the `blender-v5.3-release` branch. The lead settled the others by reading.
  - Notes: the Files tests leave the images they load in the file, which each test's empty file clears. The test of
    Stop and a `_DX` file of another .blend bakes no normal map, and passes as Stop checks every map's files. The `_GL`
    and `_DX` tests are symmetric, and `test_normal_map_on_a_mirrored_mesh` tells OpenGL's apart through the material.
  - Not worth a fix (AGENTS.md, Keep it simple): `file_endings` typed `list[str]`, where a tuple of one or two would
    need its readers restructured, for no defect; the memory of two float images at 16 bit for a large texture; a torn
    pair of files if a rename fails between `_GL` and `_DX`, the old logic.
  - Unspecified, for the user (step 8): a bake with Replace over a result made before step 9 leaves
    `Hero_baked_Normal.png`, as the README says of a file in another format but not of one under another name.
- **Not verified:** none.
- **Resolutions assessed:** none in scope.
- **Findings:** 12, 3 Low-medium and 9 Low: BAK-55 to BAK-64, PLG-22 and TST-167. Above Low, so the round doesn't look
  converged (step 7): the developer fixes them, a Sonnet round reviews the fixes. The longest chain still growing:
  TST-167, generation 2.
- **Decided by the lead:** the stop for a Bit Depth per Map row of a colour or normal map stays, though round 44 let
  the removed settings go without one, as the plugin isn't released: such a row is still in the table and would change
  a bake silently, and `.claude/rules/blender-scripts.md` says nothing goes wrong silently.
- **Checked and found fine:** the DirectX map's inversion at 8 and 16 bit, its life through the save, the crash, Stop
  and a kept copy's Replace; OpenGL alone baked and linked; Coat Normal; the file names' collision check; the dynamic
  enums' strings kept alive, the rows' names in step with their dropdowns, and the untranslated maps; the menus'
  registration; the stop for old rows; no Normal Format left; each new test failing without its change, by reading;
  the README against the code and the pictures; the pictures, closed dropdown and nothing private; the skill's count.

### 2026-12-08: the forty-eighth round's fixes, forty-ninth round, Sonnet

- **Scope:** `git diff a2383e9 0edb315 -- . ':(exclude)PLAN.md'`: the fixes of BAK-55 to BAK-65, PLG-22 and TST-167.
- **How:** two reviewers on Sonnet, each told to read its file and AGENTS.md from disk: the fixes' code; their tests and
  docs. No reviewer ran a test. An analyst read Blender 5.3's source, the `blender-v5.3-release` branch, for two
  suspicions; the lead settled the others by reading.
  - Notes: BAK-56's crash test fails without its fix only when the set of images visits `_GL` first, a note under
    BAK-56. `test_coat_normal_is_saved_twice_too` also checks two tooltips, which its name doesn't say.
  - Settled as wrong: BAK-59's tooltip unshown in Blender. `Layout::menu` passes the menu type's description, a Python
    menu's `bl_description`, as its button's tip (`interface_layout.cc`), which the tooltip shows.
  - Not worth a fix (AGENTS.md, Keep it simple): a Reset to Default when Base Color is free makes the row Base Color,
    as picking it would; `used` counts any node tree, where its docstring says a material; an image the user swapped
    out of the result's material stays an orphan until the file is saved; an Add from a script that skips the menu
    can make a second row of a map.
- **Not verified:** none.
- **Resolutions assessed:** BAK-55 to BAK-65, PLG-22 and TST-167: all hold, but for the follow-ups below.
- **Findings:** 2 Low: BAK-66 and BAK-67. The round looks converged (step 7): the developer fixes them in one batch,
  then an Opus round reviews the entire branch. The longest chain still growing: generation 2.
- **Checked and found fine:** `delete_result` for a kept copy on `_GL` or `_DX`, a node on `_DX` beside `_GL`, a
  material in two slots, a material another object shares, an image of a material outside the result; every writer of
  a row's map; the disabled Add; the descriptions said once, in `MAP_TABLE_TEXTS`; the README's bullet on a .blend
  never saved against the measurement; each fix's test failing without it, by reading; this record's counts and sums.

### 2026-12-08: the entire branch `plugin`, fiftieth round, Opus

- **Scope:** `git diff main...plugin -- . ':(exclude)PLAN.md' ':(exclude)REVIEW.md'` at 9b67164: the plugin KVE
  Automation and Collection Bake, with step 9's normal maps and menus, their tests, the tooling, the build script, the
  docs and the instructions.
- **How:** five reviewers on Opus, the lead passing `model: opus`, each told to read its file and AGENTS.md from disk:
  the plugin's shell and shared modules; Collection Bake's code; its tests; the tooling and the build; the docs and the
  instructions. Their briefs pointed to a copy of the steps as the user approved them, with their later words. No
  reviewer ran a test. A runner probed BAK-69 in Blender 5.3.0 without a window, and TST-169 in a scratch git
  repository; the lead settled the others by reading.
  - Notes: the reviewer of the docs ran `sed`, which its file doesn't allow, once; it only read, and printed nothing.
    Three tests check a tooltip or an ending their names don't say. `test_a_second_bake_starts_a_new_report` doesn't
    check that either bake finished, as `main`'s didn't. BAK-63's narrowed comment, a note under it. The round-36 note on
    the chosen job after `read_factory_settings` is settled by the tests' order. `files.py`'s docstring line of 152
    characters, which ruff doesn't wrap.
  - Not worth a fix (AGENTS.md, Keep it simple): a file hidden from `git status` by `--assume-unchanged`; AGENTS.md's list
    of the tooling suite, which leaves out the build's tests, as its byte budget is tight.
  - Unspecified, for the user (step 8): whether the build should refuse a Blender app with no version in its name, which
    it takes as the oldest, as the `blender-check` skill's `sort -V` does; and, again, whether README.md's picture, which
    shows Collection Bake's panel, is retaken with the job's (round 47).
- **Not verified:** none.
- **Resolutions assessed:** every finding since the forty-sixth round, PLG-20 to PLG-22, BAK-48 to BAK-67, TST-156 to
  TST-167, AGT-131 and AGT-132: all hold, but for the follow-ups below.
- **Findings:** 7 Low: BAK-68 to BAK-70, PLG-23, PLG-24, TST-168 and TST-169. The round looks converged (step 7): the
  developer fixes them in one batch. Step 10, which the user added during the round, comes next, then its Sonnet
  rounds and an Opus round of the entire branch. The longest chain still growing: generation 2.
- **Decided by the lead:** PLG-24 and TST-168 touch docs alone, so the lead fixed them.
- **Checked and found fine:** the shell, its Reload Scripts handling and the dropdown; the report and Copy; the
  manifest; every setting from its property to its reads; the normal maps' life, names and packing; the bit depths and
  formats; the bake against `main`'s script; each moved test against `main`'s, and every test the steps name; the build
  and the upload's order of calls and guards; the configs; the READMEs against the code and the pictures; the rules'
  pointers; DECISIONS.md unchanged; nothing outside the branch pointing into PLAN.md.

### 2026-12-08: steps 10 to 12, fifty-first round, Sonnet

- **Scope:** `git diff e06e062 14c3eb6 -- . ':(exclude)PLAN.md'`: step 10, Detail Boost's mesh picked from the
  collection's meshes; step 11, Texture Size from a dropdown with UV Padding suggested by it; BAK-71's ranges; step 12,
  the clipboard rule and DECISIONS.md's new wording; ROADMAP.md's items 8 and 9.
- **How:** two reviewers on Sonnet, each told to read its file and AGENTS.md from disk: the code; the tests and the
  docs. Their briefs pointed to a copy of the steps as the user approved them, with their later words. No reviewer ran
  a test. A runner probed BAK-79 and a cutter outside the view layer in Blender 5.3.0 without a window; the lead
  settled the others by reading.
  - Notes: a stored value out of a new range, from a .blend saved before it, a note under BAK-71. The report's
    "padding 25 px around each island" at 4096, against "24 px padding", the old rounding. The tests bake at 512 now,
    four times the pixels.
  - Settled as wrong: `hide_get()` on a Boolean cutter outside the view layer returns False and raises nothing, in the
    panel and in the bake (measured). The README's sentence on a red row is true as written, "if no mesh has its name".
  - Not worth a fix (AGENTS.md, Keep it simple): the mesh lists sorted case first; "Skipped because unticked" listing a
    collection twice when two excluded parents hold it.
  - Unspecified, for the user (step 8): whether the README names the stop for a Texture Size that the dropdown doesn't
    offer, which its message explains.
- **Not verified:** none.
- **Resolutions assessed:** BAK-71: holds, but for the follow-up below.
- **Findings:** 9 Low: BAK-72 to BAK-79 and TST-170. More than the round needs to look converged (step 7): the
  developer fixes them, with the user's change of Detail Boost to the mesh object, and a Sonnet round reviews the fixes.
  The longest chain still growing: generation 2.
- **Decided by the lead:** TST-170 touches docs alone, so the lead fixed it.
- **Checked and found fine:** the list against what the bake takes, through one `taken()`; `open_eyes` not changing it;
  the field refusing a name not offered; the menus' registration; no patterns left; Texture Size's enum reading a size
  saved as a number, its `set_transform`, and the stop for a size it doesn't offer; the ranges against the old
  refusals; the padding by size, 16, 16, 16 and 24 px; each new test failing without what it guards; the 256 to 512
  move, with no tolerance widened; the clipboard rule and DECISIONS.md's wording, and their pins; the pictures.

### 2026-12-08: the fifty-first round's fixes and steps 13 to 15, fifty-second round, Sonnet

- **Scope:** `git diff 6d99a5b 4db6eb0 -- . ':(exclude)PLAN.md'`: the fixes of BAK-72 to BAK-79, with Detail Boost
  holding the mesh object; step 13, Texture Names empty; step 14, Suffix in File Names; step 15, the reset icons,
  Reset All Settings and a deleted mesh's red row.
- **How:** two reviewers on Sonnet, each told to read its file and AGENTS.md from disk: the code; the tests and the
  docs. Their briefs pointed to a copy of the steps as the user approved them, with their later words. No reviewer ran
  a test. An analyst read Blender 5.3's source, the `blender-v5.3-release` branch, for BAK-81; the lead settled the
  others by reading, BAK-82 in Blender 5.3.0's installed `_bpy_types.py`.
  - Notes: BAK-73's resolution names the deleted mesh's case under the wrong test, a note under it. Older resolved
    entries, BAK-23, BAK-25 and BAK-71, name tests renamed or removed since; they are history. A boost of exactly 1
    falls through to the maker's row, where the README says "a mesh without a row".
  - Settled as wrong: a drop from the Outliner and a paste on a row's field reach the poll only through the list, which
    starts from the first object, so the set is rebuilt first (`interface_dropboxes.cc`, `interface_handlers.cc`).
  - Not worth a fix (AGENTS.md, Keep it simple): the setting names typed `str`, where a `Literal` of 37 names would add
    little the tests don't check; Blender's own fuzzy match, which can put a look-alike name in place of a refused drop.
- **Not verified:** none.
- **Resolutions assessed:** BAK-72 to BAK-79: all hold, but for the follow-ups below.
- **Findings:** 10 Low: BAK-80 to BAK-88 and PLG-25. More than the round needs to look converged (step 7): the
  developer fixes them, with the user's later words on steps 10 and 15 (the red rows, the dot, the shared reset), and a
  Sonnet round reviews the fixes. The longest chain still growing: generation 2.
- **Checked and found fine:** Suffix in File Names through every place a file's name is decided or checked; Texture
  Names empty, with no default rows left; `differs`, `default` and `reset` for each kind of setting; Reset All and its
  confirmation; the operators' options; the panel's draw writing nothing; the rows' check by object, inside
  `open_eyes`; every new test failing without what it guards, by reading; the README against the code; the pictures,
  aligned, the dropdown closed and nothing private; this record's figures.

### 2026-12-08: the fifty-second round's fixes, fifty-third round, Sonnet

- **Scope:** `git diff 6c21944 065d0fd -- . ':(exclude)PLAN.md'`: the fixes of BAK-80 to BAK-88 and PLG-25, with the
  resets shared by every job (`plugin/kve_automation/shared/resets.py`), the small reset dot, the red rows of meshes
  the bake doesn't take, and a stop per cause.
- **How:** two reviewers on Sonnet, each told to read its file and AGENTS.md from disk: the code; the tests and the
  docs. Their briefs pointed to a copy of the steps as the user approved them, with their later words. No reviewer ran
  a test. The lead settled every suspicion by reading.
  - Notes: a job whose settings group isn't on the Scene directly would make the reset operators fail on a dotted path;
    a second job that forgets its `job_name` gets a blank confirmation; a vector or pointer setting isn't handled, as
    `SettingsGroup`'s docstring limits a setting to one value, a list or a table. The geometry of the dot's column is
    written in three comments.
  - Not worth a fix (AGENTS.md, Keep it simple): two windows on different collections sharing the poll's cache.
  - Unspecified, for the user (step 8): with no collection picked, every Detail Boost row with a mesh shows red, where
    the bake stops first on the collection; and Blender's own Reset to Default Value on UV Padding gives 0.008 at every
    size, where the plugin's dot gives the size's padding.
- **Not verified:** none.
- **Resolutions assessed:** BAK-80 to BAK-88 and PLG-25: all hold, but for the follow-ups below.
- **Findings:** 5: BAK-91, Low-medium, and BAK-89, BAK-90, BAK-92 and PLG-26, Low. Above Low, so the round doesn't look
  converged (step 7): the developer fixes them, and a Sonnet round reviews the fixes. The longest chain still growing:
  generation 2.
- **Checked and found fine:** the handler's registration, its removal before a reload, and `persistent`; the resets for
  each kind of setting and Reset All's order; the operators finding a job's settings; `SettingsGroup` never registered;
  the red rows and the bake's stops from one set; each message of `left_out` reachable; the root README's Adding a job
  against `resets.py`; `ResetsTest`'s simulated job and its clean-up; the moved test helpers; REVIEW.md's figures.

### 2026-12-08: the fifty-third round's fixes, fifty-fourth round, Sonnet

- **Scope:** `git diff 0aea5c5 9fdb186 -- . ':(exclude)PLAN.md'`: the fixes of BAK-89 to BAK-92 and PLG-26, the deletes
  measured and described, and no red rows without a collection to bake.
- **How:** one reviewer on Sonnet, told to read its file and AGENTS.md from disk, on the whole diff. It ran no test. The
  lead settled its one suspicion by reading.
  - Notes: PLG-26's resolution says `ResetsTest.dots()` checks align and emboss, where it checks emboss, a note under
    PLG-26. The poll's cache now has five sources that forget it; no hole a person would hit is left, and a cache
    without events couldn't see hiding or moving.
  - Not verified by the reviewer, who had no window: the Outliner's deletes and the field's X and Backspace running its
    `update`, which rest on the developer's measurements in a window.
- **Not verified:** none.
- **Resolutions assessed:** BAK-89 to BAK-92 and PLG-26: all hold.
- **Findings:** 1 Low: AGT-133. The round looks converged (step 7): the lead fixed it, a sentence alone, and an Opus
  round reviews the entire branch next. The longest chain still growing: generation 2.
- **Decided by the lead:** AGT-133 narrows a sentence of a skill, so the lead fixed it.
- **Checked and found fine:** the field's `update` and its cost; each new test failing without what it guards, by
  reading; the README's deletes against the comment that records them; the red rows with and without a collection; the
  skill's count; no wait or silenced diagnostic added.

### 2026-12-08: the entire branch `plugin`, fifty-fifth round, Opus

- **Scope:** `git diff main...plugin -- . ':(exclude)PLAN.md' ':(exclude)REVIEW.md'` at ad69dad: the plugin KVE
  Automation and Collection Bake, with steps 9 to 15 since the fiftieth round, their tests, the tooling, the build
  script, the docs and the instructions.
- **How:** five reviewers on Opus, the lead passing `model: opus`, each told to read its file and AGENTS.md from disk:
  the plugin's shell and `shared/`; Collection Bake's code; its tests; the tooling and the build; the docs and the
  instructions. Their briefs pointed to a copy of the steps as the user approved them, with their later words and the
  lead's decisions. No reviewer ran a test. The lead settled every suspicion by reading, BAK-93 with the Mac's disk
  telling no capitals from small letters, as `check_settings` already says.
  - Notes: the reviewer of the code ended a read-only command with a redirect to `/tmp`, which was refused and wrote
    nothing. A future job's enum with items from a function, or a flag enum, may have no default the shared resets can
    give. ROADMAP.md's header still says "these scripts". Four test names don't say all they check. The old texts of
    the README and of `outliner.py`'s hint on a hidden collection, from `main`, were left as they are.
  - Settled as wrong: a hidden mesh's row is red only while Include Hidden is off, as the user's answer was to that
    case (two reviewers raised it).
  - Not worth a fix (AGENTS.md, Keep it simple): README.md's list of the tooling's tests; test helpers left in
    `sys.modules` by a test of `run_tests.py`.
  - Unspecified, for the user (step 8): an Output Folder typed without `//` resolves against Blender's working folder,
    as the old script's did.
- **Not verified:** none.
- **Resolutions assessed:** every finding since the fiftieth round, BAK-68 to BAK-92, PLG-23 to PLG-26, TST-168 to
  TST-170 and AGT-133: all hold, but for the follow-ups below.
- **Findings:** 8: BAK-93, Low-medium, and BAK-94 to BAK-97, PLG-27, TST-171 and TST-172, Low. Above Low, so the round
  doesn't look converged (step 7): the developer fixes them, an Opus round reviews the fixes, then an Opus round the
  entire branch again. The longest chain still growing: generation 2.
- **Checked and found fine:** the move of the script against `main`, function by function; every step's code and its
  tests; the shell, the report and the shared resets; Detail Boost's poll and its cache against every change; the normal
  maps through the bake, the save, the packing and Replace; the build and the upload; the READMEs, the pictures and
  every pointer; nothing pointing into PLAN.md; DECISIONS.md's wording and its pin.

### 2026-12-08: the fifty-fifth round's fixes and step 16, fifty-sixth round, Opus

- **Scope:** `git diff 0811ffe c19ddca -- . ':(exclude)PLAN.md'`: the fixes of BAK-93 to BAK-97, PLG-27, TST-171 and
  TST-172, and step 16, Clear Report beside Copy Report, with its tests, the README and its picture.
- **How:** two reviewers on Opus, the lead passing `model: opus`, each told to read its file and AGENTS.md from disk:
  the plugin's part of the diff, with step 16's text as the user approved it and their later words; the tooling's and
  the records' part. No reviewer ran a test. The lead settled every suspicion by reading.
  - Notes: ROADMAP.md item 1's account of how long the report lasts leaves out a file opened with Load UI, which the
    job's README covers. It records the user's decisions, and was so before this diff.
  - Not worth a fix (AGENTS.md, Keep it simple): `files.py`'s `bpy.path.abspath(image.filepath)` without the image's
    library, so an image linked from another .blend resolves against this .blend's folder: very rare, and a failed
    packing ends with a warning.
  - Unspecified, for the user (step 8): Clear Report asks nothing and can't be undone, and the README doesn't say so;
    Ctrl+Z after a click undoes the last Undo step, often the bake, and the report doesn't come back.
  - The developer's notes, settled by the lead: `must` in both `plugin/tests/plugin_test_case.py` and
    `shared/data.py`, three lines the tests' module keeps of its own, as it loads the plugin from a path: not worth a
    fix (AGENTS.md, Keep it simple). `tests/test_review.py`'s `_git` and the shared `git`: the new test tests `git`
    itself, so it imports it: no defect.
- **Not verified:** none.
- **Resolutions assessed:** BAK-93 to BAK-97, PLG-27, TST-171 and TST-172: all hold, but for the follow-ups below.
- **Findings:** 6, all Low: BAK-98 (two reviewers), TST-173 to TST-177. The round looks converged (step 7): the
  developer fixes them in one batch, then an Opus round reviews the entire branch. The longest chain still growing:
  generation 3, BAK-98.
- **Checked and found fine:** `KVE_PG_report.write` in place of `Report.show`, every caller and no stale name; the
  `ReportButton` Protocol; `CLASSES`' order; the operator's options; the report's tests updated from a button to a row,
  `assertCopies` and `press`; step 16's text against the code, the README, ROADMAP.md item 1 and the picture; nothing
  of the tests reaching GitHub; REVIEW.md's counts, Total and Status; the skill's count of 204 tests.

### 2026-12-08: the entire branch `plugin`, fifty-seventh round, Opus

- **Scope:** `git diff main...plugin -- . ':(exclude)PLAN.md' ':(exclude)REVIEW.md'` at 0de65dc: the plugin KVE
  Automation and Collection Bake, with steps 16 to 18 since the fifty-fifth round, their tests, the tooling, the build
  script, the docs and the instructions.
- **How:** five reviewers on Opus, the lead passing `model: opus`, each told to read its file and AGENTS.md from disk:
  the plugin's shell and `shared/`; Collection Bake's code; its tests; the tooling and the build; the docs and the
  instructions. Their briefs pointed to a copy of the steps as the user approved them, with their later words and the
  lead's decisions. No reviewer ran a test. A runner probed in Blender 5.3.0 the copies of a hidden mesh by each kind of
  instance, a picked collection hidden, and mypy's time; the lead settled the rest by reading.
  - Settled as wrong: the README's "The collection you bake is baked even when it is hidden" (the probe baked a picked
    `Hero` hidden by its eye, monitor or camera; Blender moves the active collection away when one is hidden by its eye
    or monitor, which `outliner.py`'s message on a hidden collection covers); `pytest.ini`'s "about 34 times the
    slowest test's 3.55 s, mypy's (measured 2026-12-07)" (mypy took 3.7 s, three runs, each from an empty cache:
    about 32 times, and the figure is dated).
  - Notes: the developer's measurement of step 18 found a hidden child collection baked before, with Include Hidden
    off. README.md line 105 is unwrapped.
  - Unspecified, for the user (step 8): step 18's text says every child collection is baked unless unticked, where the
    code, the README and the tests leave out one hidden by its eye, monitor or camera too, as the step's title and the
    user's "what you see is what you get" say (three reviewers); the copies of a mesh in a child collection whose
    camera is off are still baked, as only the mesh's own camera counts (`find_instances`).
- **Not verified:** none.
- **Resolutions assessed:** BAK-93 to BAK-98, PLG-27, TST-171 to TST-177: all hold, but for the follow-ups below.
- **Findings:** 6, all Low: BAK-99 (three reviewers, measured), BAK-100 (two reviewers), TST-178 (three reviewers),
  TST-179, TST-180, AGT-134. The round looks converged (step 7): the developer fixes them in one batch, and the reviews
  converge. The longest chain still growing: generation 3, TST-180.
- **Checked and found fine:** the shell's registering, the report and Clear Report, the shared resets and their
  32-bit comparison, `outliner.py`; the job's code against steps 16 to 18, `taken`, `taken_layers` and `left_out`,
  BAK-93 to BAK-98's fixes; each new test failing on the old code, by reading; the build script, nothing of the tests
  reaching GitHub, the configs; the READMEs and both pictures against the code; no leftover of Include Hidden,
  Include Child Collections or What to Bake outside REVIEW.md and PLAN.md.

### 2026-12-08: the fifty-seventh round's fixes and step 19, fifty-eighth round, Opus

- **Scope:** `git diff 872636e a3f55bc -- . ':(exclude)PLAN.md'`: the fixes of BAK-99, BAK-100, TST-178 to TST-180
  and AGT-134, and step 19, the run button shown busy with the wait cursor, shared by every job.
- **How:** two reviewers on Opus, the lead passing `model: opus`, each told to read its file and AGENTS.md from disk:
  the plugin's part, with step 19's text as the user approved it; the tooling's, the docs' and the records' part. No
  reviewer ran a test. The lead settled the suspicions by reading. At the user's word, the loop stops once this
  round's findings are written (2026-12-08: "lets stop the loop after reviewers report their findings and write them
  in review"), so no developer fixes them yet.
  - Settled as wrong: macOS's spinning wheel taking the place of the wait cursor during a long bake: the user checked
    it, "the busy cursor show like a timer, is good enough, the button works as expected".
  - Not worth a fix (AGENTS.md, Keep it simple): another add-on's timer event, sent in the click's own turn, starting
    the job before the busy button is drawn, which then only doesn't show once; a second main window showing the
    panel isn't redrawn at the end.
  - Settled by a runner's probe in a window, on 2026-12-11, when the loop went on: clicks on the frozen "Busy…"
    button, which macOS keeps until the job ends, press the button drawn again and start a second run when a mouse
    move comes with them (PLG-29, measured). The probe's clicks, posted into that Blender's own queue, brought its
    window to the front, where it took a few of the user's keys.
  - Notes: a stop's popup now opens from the modal; the developer's check in a window showed it. Since the
    forty-sixth round, the logs' Resolutions assessed lines didn't name which entry was questioned by which, as
    TEMPLATE.md asks; this round's does.
  - Unspecified, for the user (step 8): Repeat Last and Adjust Last Operation run a bake without the busy button and
    the wait cursor; a script's `INVOKE_DEFAULT` call in a window returns before the bake runs.
- **Not verified:** none.
- **Resolutions assessed:** BAK-99, BAK-100, TST-178, TST-179, TST-180 and AGT-134: all hold. Questioned: BAK-99
  (BAK-101), BAK-100 (BAK-102).
- **Findings:** 7: 1 Low-medium, PLG-29; 6 Low, BAK-101, BAK-102, PLG-28, TST-181 to TST-183. The longest chain
  still growing: generation 2.
- **Checked and found fine:** every way out of the modal, a finish, a stop and an error, and the timer removed
  before the job; one Undo step at a finish and none at a stop; without a window, the job at once; `busy` reset
  between tests; the run button's tests failing on the old code; the `STAYS` entry; README.md's Adding a job and the
  job's README against step 19; round 57's records, counts, Total and Status.

---

### 2026-12-11: the fifty-eighth round's fixes, fifty-ninth round, Opus

- **Scope:** `git diff efc2f24 b2676b7 -- . ':(exclude)PLAN.md'`: the fixes of BAK-101, BAK-102, PLG-28, PLG-29 and
  TST-181 to TST-183, and the records of round 58.
- **How:** two reviewers on Opus, the lead passing `model: opus`: the plugin's part, with step 19's text as the user
  approved it; the tooling's, the docs' and the records' part. No reviewer ran a test. Meanwhile a runner checked in a
  window, with simulated clicks only, what the developer's report left to a person: one Undo still removes a bake run
  through the button, and Redo brings it back; a job's error still shows as Blender's error popup, and the button comes
  back. The lead settled the suspicions by reading and by that check.
  - Settled by the lead: the records reviewer rated AGT-135 Low-medium. The lead rates it Low: the skill describes no
    such clicks, and only a probe of clicks queued during a job would post them.
  - Not worth a fix (AGENTS.md, Keep it simple): a timer of another add-on, made after the click, firing in the job's
    own turn and ending the run before the queued clicks come; the wait cursor that Blender's `progress_end` may
    restore at the bake loop's end, as the user checked the cursor during a real bake (step 19); a click in a second
    main window, an extension of round 58's item.
  - Notes: the lead's brief gave generation 1 to a finding questioning an unmarked entry; the plugin's reviewer used
    generation 2, as `.claude/agents/reviewer.md` says, and the findings keep it.
- **Not verified:** none.
- **Resolutions assessed:** BAK-101, BAK-102, PLG-28, PLG-29, TST-181, TST-182 and TST-183: all hold. Questioned:
  PLG-28 (TST-184), PLG-29 (BAK-103, TST-184).
- **Findings:** 3, all Low: BAK-103, TST-184, AGT-135. The longest chain still growing: generation 2.
- **Checked and found fine:** every way out of a run, a finish, a stop, an error and a file loaded before the job or
  after it, and the error reaching Blender; each new test failing without its change; `STAYS` counting the two
  timers; BAK-101 against `check_boost_rows` and `poll_row_mesh`; BAK-102 against `taken_layers`; round 58's records,
  counts, Total and Status.

### 2026-12-11: the entire branch `plugin`, sixtieth round, Opus

- **Scope:** `git diff main...plugin -- . ':(exclude)PLAN.md' ':(exclude)REVIEW.md'` at 8e7687d: the plugin KVE
  Automation and Collection Bake, with step 19 and the fifty-eighth and fifty-ninth rounds' fixes since the
  fifty-seventh round, their tests, the tooling, the build script, the docs and the instructions.
- **How:** five reviewers on Opus, the lead passing `model: opus`: the plugin's shell and `shared/`; Collection Bake's
  code; its tests; the tooling and the build; the docs and the instructions. Their briefs pointed to a copy of the
  steps as the user approved them, with their later words and the lead's decisions. No reviewer ran a test. An analyst
  read PyPI, and a runner probed the stop's popup in a window, with simulated events only; the lead settled the rest
  by reading.
  - Settled as wrong: the type stubs pinned at `fake-bpy-module-5.2` though a 5.3 package is out (PyPI has no
    `fake-bpy-module-5.3`, and 20260730 is 5.2's latest, read on 2026-12-11); the stop's popup holding back the run's
    second timer, so that "Busy…" stays under it (the probe: `busy` False at the second timer call, the popup still
    open at the fiftieth); the `blender-check` skill's paragraph on posted clicks reading as leave to post them (the
    question whether a check may post them waits for the user, before the merge).
  - Not worth a fix (AGENTS.md, Keep it simple): the implicit `Any` of `vars()` and `re.findall` in two lines of the
    job's tests, at generation 3 after TST-178, which changes no result; `scripts/review_lookup.py` not finding BAK-9
    to BAK-15, which stay in `PLAN_SHAPE_KEYS_AND_MODIFIERS.md` until its branch moves them into REVIEW.md (AGENTS.md).
  - Unspecified, for the user (step 8): whether a check in a window may post clicks into its Blender's own Cocoa
    queue, which takes the focus and the user's keys; with Replace, the bake adopts a collection of the user's named
    like the result, such as `Hero_baked`, tagging it and linking the result into it, and it renames other data named
    like the result with `.001` (`bake.py`), where the README speaks only of an earlier result.
- **Not verified:** none.
- **Resolutions assessed:** BAK-103, TST-184 and AGT-135: all hold.
- **Findings:** 4, all Low: BAK-104, BAK-105, BAK-106, PLG-30. The round looks converged (step 7): the developer fixes
  them in one batch, and the reviews converge. The longest chain still growing: generation 2, BAK-105.
- **Checked and found fine:** every way out of a run and the order of its events; step 19 against its text and
  README.md's Adding a job; the job's code against steps 3 and 7 to 19, every stop's cleanup, and the one Undo step;
  each step's promised tests, and each guard failing without its change, by reading; the build script and its checks
  before any change on GitHub, with nothing of the tests reaching GitHub; `STAYS`; the READMEs against the code, and
  both pictures still true; the rules' `paths:`; the names in `PLAN_SHAPE_KEYS_AND_MODIFIERS.md`.

### 2026-12-11: steps 22 to 24, sixty-first round, Opus

- **Scope:** `git diff 01b8c4b 11deab7 -- . ':(exclude)PLAN.md'`: step 22, the two rules of the workflow, the code kept
  for an earlier version's .blend removed and the rule on backward compatibility in AGENTS.md; step 23, Output Folder
  picked, not typed, through `shared/folder.py`; step 24, `scripts/build_plugin.py --release`.
- **How:** one reviewer on Opus, the lead passing `model: opus`, and no other round: the user, 2026-12-11, "for these
  changes just make an opus reviewer review them bypassing sonnet and not run a full branch review again". Its brief
  pointed to a copy of the three steps as the user approved them, and gave AGENTS.md's two new lines. No reviewer ran
  a test. The lead settled the suspicions by reading.
  - Settled as wrong: an old release `latest`, left by `--upload`, that no step removes: `gh release view latest`
    said "release not found" before step 24 (the lead, 2026-12-11).
  - Notes: the build script's tests never failed first, as against the old script they could only fail on names that
    didn't exist yet; the reviewer read each against what it guards, and found S1. README.md line 169 and a docstring
    line of `tests/test_build_plugin.py` are unwrapped.
  - Not worth a fix (AGENTS.md, Keep it simple), raised by the developer of TST-186: a Ctrl-C during the release's push
    or its `gh release create`, each about a second long against Blender's build of several, leaves a version commit
    not pushed, or pushed with no release.
  - Unspecified, for the user (step 8): README.md's install link gives nothing until the first versioned release, so
    between the merge's push and step 27's release the public README links to nothing.
- **Not verified:** none.
- **Resolutions assessed:** none in scope.
- **Findings:** 5, all Low: TST-185 to TST-188, BAK-109. The round looks converged. The longest chain still growing:
  generation 2, TST-187.
- **Checked and found fine:** the release's order and what each failure leaves and says; no test reaching GitHub, the
  real `origin` or a real release; each other build test failing without its piece, by reading; the folder picker's
  `invoke` and `execute`, the reset dot, Collection Bake's README and both pictures against the panel; step 22's
  removals and its pinned rules; AGENTS.md within its budget; no silenced diagnostic and no measured wait.

### 2026-12-11: step 25, sixty-second round, Opus

- **Scope:** `git diff 0f50a3a c089666 -- . ':(exclude)PLAN.md'`: step 25, a line before Colour Maps and the three
  kinds of map in boxes, with the `Layout` stand-in's `box()` and `separator()`, the README line and both pictures.
- **How:** one reviewer on Opus, the lead passing `model: opus`, as the user asked for the changes made that day. Its
  brief gave the step as the user approved it, and AGENTS.md's new paragraph. No reviewer ran a test. The lead settled
  the suspicion by reading.
  - Notes: README.md's "under a line that sets them apart from the settings above" reads against the panel, not the
    README's bullets above it; not raised. The new test came in the same commit as the code; read against the code, it
    fails without the change.
- **Not verified:** none.
- **Resolutions assessed:** none in scope.
- **Findings:** 1, Low: BAK-110, fixed by the lead. The round looks converged.
- **Checked and found fine:** the step against its text; the stand-in's `box()` and `separator()` against the
  developer's measurements and Blender; every test that walks the panel still seeing each setting once with its dot;
  the new test failing without the line, with a wrong box or out of order; both pictures against the code.

### 2026-12-11: step 26, sixty-third round, Opus

- **Scope:** `git diff 37d9117 f291d9d -- . ':(exclude)PLAN.md'`: step 26, the `blender-check` skill's end of a window
  check, `os._exit` in place of `bpy.ops.wm.quit_blender()`, and its test.
- **How:** one reviewer on Opus, the lead passing `model: opus`, as the user asked for the changes made that day. Its
  brief gave the step as the user approved it. No reviewer ran a test. The lead settled the suspicions by reading:
  Python's documentation says `os._exit` exits "without calling cleanup handlers, flushing stdio buffers, etc."
  - Notes: `run_tests.py` ends with `sys.exit`, so "the test suites keep Blender's own quit" reads as "they don't take
    `os._exit`"; not raised.
- **Not verified:** none.
- **Resolutions assessed:** none in scope.
- **Findings:** 2, Low: AGT-136, AGT-137, fixed by the lead. The round looks converged.
- **Checked and found fine:** the bullet against the step's measurements; no other doc, skill or agent file telling a
  window check to end with `quit_blender`; the test failing without the rule's text.

## High

- [x] **PLG-1 · Blender's Uninstall, or Remove Repository & Files, deletes the plugin's source in the checkout added as a local repository** · `plugin/` · confirmed · found 2026-12-07 by a reviewer (Sonnet)
  - **Defect.** The plugin is worked on with the checkout's `plugin/` added in Blender as a local extensions
    repository. Blender 5.3.0's ▾ menu of an extension in a repository whose Source isn't System has Uninstall
    (`addons_core/bl_pkg/bl_extension_ui.py:2050-2058`), which deletes `<repository>/<id>`, here
    `plugin/kve_automation/` (`uninstall_packages`, `cli/blender_ext.py`). Its Preferences offer Remove Repository &
    Files for such a repository too (`startup/bl_ui/space_userpref.py:2322-2330`), which deletes every extension in
    it. Either also leaves `plugin/.blender_ext/`, which `.gitignore` doesn't name.
  - **Scenario.** To try the zip, the user uninstalls the extension that works from the checkout, and loses
    `plugin/kve_automation/` with every edit not committed.
  - **Fix.** The steps that set the repository up set its Source to System, for which Blender's Uninstall cancels and
    Remove Repository & Files isn't offered (`package_uninstall_system` in `bl_extension_ops.py`, and
    `space_userpref.py:2322`). `.gitignore` names `plugin/.blender_ext/`.
  - **Resolution: done** (2026-12-07).
    - **Test:** `tests/test_docs.py::test_working_on_the_plugin_keeps_its_folder_out_of_blenders_uninstall` failed
      with an IndexError, as README.md had no such section. It checks that the section sets **Source** to
      **System**, that its command gives `--source SYSTEM`, and that `.gitignore` names `plugin/.blender_ext/`.
    - **Measured** in Blender 5.3.0, on copies of `plugin/` in folders of its own:
      - on a System repository, Uninstall runs `extensions.package_uninstall_system`, whose poll refuses, and
        `extension_repo_remove(remove_files=True)` warns and keeps the files;
      - on a User repository, `extensions.package_uninstall` deletes `kve_automation/` and leaves `.blender_ext/`;
      - called from Python, `extensions.package_uninstall` deletes the folder of a System repository too.
    - **Cause:** a local repository's Source is User unless set so, and for User, Blender's Uninstall and Remove
      Repository & Files delete the extension's folder, here the checkout's.
    - **Fix:** README.md's new section, Working on the plugin, sets the repository up in five steps. The second sets
      Source to System, and says what User would risk and what a script can still delete. The section gives steps 1
      and 2 as one command too, `extension repo-add` with `--source SYSTEM`. `.gitignore` names
      `plugin/.blender_ext/`.
    - **Also covered:** no other doc sets a local repository up or removes one. The developer searched for "Local
      Repository", `repo-add` and `.blender_ext`.
    - **Decided by the developer:** the repository's name in the command, `kve_dev`, shown as "KVE dev".
  - Questioned by PLG-12, PLG-13 (2026-12-07).

## Medium-high

## Medium

- [x] **AGT-90 · The hook says all of a failed command's output reached the context when Claude Code's cut lands on a space or a line feed** · `.claude/hooks/large_reads.py:375` · measured · found 2026-12-06 by a reviewer (Opus)
  - **Defect.** `cut = failed and len(outputs[0].encode()) >= FAILURE_CUT`. Claude Code trims the whitespace at the end
    of `error` after its cut at 10,000 bytes, so a cut that lands on a space or a line feed leaves 9,999 bytes, and the
    hook takes the output as whole.
  - **Scenario.** Measured by the lead in its own session, 2026-12-06: `for i in $(seq 200); do printf '%099d\n' 0;
    done; exit 1` printed 200 lines; 100 reached the context, and the note said "9,999 characters and 100 lines, and all
    of it reached your context". `printf '%09999d %s' 0 "$(seq 3000)"; exit 1`, a space at byte 10,000, got the same
    note, the 3,000 numbers dropped. About one byte in six of ordinary text is a space or a line feed, so a failing
    output over 10,000 bytes often gets this note, and the lead reads half of it as all of it: a test run's summary at
    its end, for one.
  - **Fix.** Count a failed output as cut from a little under `FAILURE_CUT`, as the note already says "about", or from
    `FAILURE_CUT` less the whitespace Claude Code may have trimmed. Test both probes' cases, and record the measurement
    in the hook's docstring.
  - **Resolution: done** (2026-12-06).
    - **Test:** `test_a_failing_commands_output_cut_on_whitespace_is_cut_too` (`tests/test_large_reads.py`): the two
      measured outputs, cut on a line feed and on a space, 9,999 bytes each, and the edge, 9,900 bytes cut and 9,899
      not. Before the fix the note said "was 9,999 characters and 100 lines, and all of it".
    - **Cause:** the hook took a failed output as cut only from 10,000 bytes, and Claude Code trims the whitespace
      that ends `error` after its cut.
    - **Fix:** `TRIMMED = 100`: a failed output counts as cut from `FAILURE_CUT - TRIMMED` bytes. The docstring
      records the measurement, made in this repository in the lead's session, and the limit both ways: more than 100
      blank bytes at the cut read as whole, and an uncut output of 9,900 to 9,999 bytes as cut.
    - **Also covered:** `test_hook_docs.py` checks the docstring's 9,900 bytes. A successful output past the cap is
      saved, and gets the other note.
  - Questioned by TST-99 (2026-12-06).
  - Questioned by AGT-96 (2026-12-06).
  - Questioned by AGT-99 (2026-12-07).

## Low-medium

- [x] **TST-1 · mypy skips the code that runs when a lookup by name finds something** · `mypy.ini:14-17` · measured · found 2026-12-04 by two reviewers (Opus)
  - **Defect.** The comment says the stubs make `bpy.data.collections.get()` always find something, so the code for
    "not found" would be unreachable. The stub's `get` (`bpy-stubs/types/__init__.pyi:3664`) returns only the type of
    its default, so mypy takes every such lookup as `None`. The code for "found" is what it skips, silently, as
    `warn_unreachable` is off there.
  - **Scenario.** Probe, in a copy of `collection_bake.py`: `reveal_type(existing)` after line 2100 gave `None`.
    `delete_result(existing, 5, images)` at 2135, the call that deletes the user's earlier result, passed mypy, while
    the same wrong argument outside such a branch was reported. `--warn-unreachable` reported the "found" side at 432,
    709-710, 1018, 2101 and 2135. It also reported 1440, the "not found" side of `get_output_node`, whose stub never
    gives `None`.
  - **Fix.** One small typed helper in the script for a lookup by name, giving the item's type or `None`, used at those
    lookups, and the right type at 1438. Then `warn_unreachable` on for the Blender scripts too, and the comment
    corrected.
  - **Resolution: done** (2026-12-04).
    - **Test:** `test_mypy_strict_finds_nothing` with `warn_unreachable` on reported the 7 lines. With
      `delete_result(existing, 5, images)` put in, it fails on that argument; the lead repeated this in a copy.
    - **Cause:** the stub's `get()` gives the type of its default, so `None`.
    - **Fix:** the helper `by_name(items, name) -> T | None`, and a cast with `None` for `get_output_node`.
      `warn_unreachable` is on for every file, and the comment says why.
    - **Also covered:** all 7 lookups by name in the script. The tests have none.
  - Questioned by TST-138 (2026-12-07).
- [x] **AGT-2 · A suite that crashes partway can count as a passed final check** · `.claude/skills/blender-check/SKILL.md:113-122, 131` · confirmed · found 2026-12-04 by a reviewer (Opus)
  - **Defect.** When the final check fails, the test that failed is rerun alone, and if it passes, the check counts as
    passed for it. Nothing says what a suite that ended before its last test means.
  - **Scenario.** Blender crashes at test 40 of 81. Test 40 passes alone, so it "failed at random" and the merge goes
    ahead, though tests 41 to 81 never ran. `runner.md:19` also forbids the runner to start the suite again.
  - **Fix.** Say that a suite that ended early (no `Ran N tests` line, an exit code over 128, a stopped run) is run
    whole again in the same brief, and that a test that didn't run hasn't passed. Let `runner.md` and DECISIONS.md
    agree.
  - **Resolution: done** (2026-12-04).
    - **Test:** none, as only instructions changed.
    - **Cause:** nothing said what a suite that ended early means.
    - **Fix:** `blender-check`, When the final check fails: such a suite is run whole again by the runner, in the same
      brief, and how to tell one. `runner.md` allows that one rerun. DECISIONS.md: "A test that didn't run hasn't
      passed."
  - Questioned by TST-14 (2026-12-04).
- [x] **AGT-9 · The docs tests, with the types that always run, are the whole tooling suite but one test · follows AGT-4, generation 2** · `.claude/skills/blender-check/SKILL.md:47` · confirmed · found 2026-12-04 by a reviewer (Opus)
  - **Defect.** AGT-4's fix put all of `tests/test_large_reads.py` in the command, 258 tests, of which about seven read
    a doc or the hook's docstring.
  - **Scenario.** A developer changes one comment. By AGENTS.md it runs lint, types and the docs tests: 458 of the 459
    tooling tests, before the reviews have converged. The user, 2026-12-04: "test suites only run when reviews
    converge". The developer had said so in its report, and the lead kept it.
  - **Fix.** The tests there that read a doc go in a file of their own, and the command names that one.
  - **Resolution: done** (2026-12-04).
    - **Test:** `test_the_command_of_the_docs_tests_names_every_file_that_reads_a_doc` failed once the tests had moved.
      It fails again with a docstring read put back into `test_large_reads.py`.
    - **Cause:** seven tests that read a doc or the hook's docstring sat among 251 that don't, and a command names
      files.
    - **Fix:** they are in `tests/test_hook_docs.py`, which the command names. What both files share is in
      `tests/hook_calls.py`. With lint and types, the docs command collects 212 of the suite's 468 tests, where it was
      458 of 459.
    - **Also covered:** the check counts a file that reads a `__doc__` too. No other test file mixes the two.
  - Questioned by AGT-13 (2026-12-04).
- [x] **BAK-5 · A shape key's value outside 0 to 1 is lost, without a warning, when the mesh has a modifier** · `collection_bake/collection_bake.py:911-937` · measured · found 2026-12-04 by a reviewer (Opus)
  - **Defect.** the script rebuilds the keys of such a mesh, and sets each one's `value` before its `slider_min` and
    `slider_max`. Blender cuts the value to the key's range of the moment, 0 to 1 on a new key. The same on `main`: the
    branch didn't cause it.
  - **Scenario.** Probe: a grid with a Subdivision modifier, a key of 1.5 with a maximum of 2, and one of -0.5 with a
    minimum of -1. The result had 1.0 and 0.0, the ranges were kept, and the report had no warning. Without a modifier,
    the values were kept. The original is unchanged. In plain Blender, the value is kept when the range is set first.
    `collection_bake/README.md` says that shape keys are kept.
  - **Fix.** set the range before the value, with a test. It changes what the script does, so it waits for the user's
    word.
  - Note (2026-12-04): it doesn't wait for the user. It is fixed on this branch as any finding is, and the reviews go on,
    as it is above Low.
  - **Resolution: done** (2026-12-04).
    - **Test:** `test_shape_keys_keep_their_value_and_range`, with five keys on a mesh with a modifier, and a second
      mesh with a key of its own. It failed with `'Above 1': (1.0, 0.0, 2.0)` and `'Below 0': (0.0, -1.0, 1.0)`.
    - **Cause:** Blender cuts whatever is set to the limits of the moment, and each limit to the other one. The script
      set the value first. Setting the range first isn't enough: a range of 2 to 3 came out as 0.999 to 3, or one of -3
      to -2 as -3 to 0.001, by the order of the two.
    - **Fix:** the range is set to -10 to 10 first, the widest that Blender allows, so that nothing is cut afterwards.
    - **Also covered:** every other place that sets a key's value or limits, and every `setattr` loop. `merge` sets a
      value after the join: right for keys of different names. For those of the same name: BAK-6.
- [x] **BAK-6 · Keys of the same name in two meshes are mixed without a warning, into a value that neither had** · `collection_bake/collection_bake.py:1210-1220` · measured · found 2026-12-04 by the developer (Opus)
  - **Defect.** Blender's join keeps the first mesh's value and range. `merge` then sets the value of the last mesh
    that has a key of that name, which Blender cuts to the first one's range. The same on `main`.
  - **Scenario.** Measured through the script: 0.5 in 0 to 1 and 1.5 in 0 to 2 gave 1.0 in 0 to 1, and -0.5 in -1 to 0
    with 0.5 in 0 to 1 gave 0.0. A body and its clothes have a key "Smile" that isn't at the same value. The result
    shows neither, and the report says nothing.
  - **Fix.** one key can't hold two values: the result takes the value and the range of one mesh, the first, and the
    report warns when the meshes differ, naming the key.
  - **Resolution: done** (2026-12-04).
    - **Test:** `test_shape_keys_with_the_same_name_are_set_as_on_the_first_mesh`, with six cases, failed with `(1.0,
      0.0, 1.0) != (0.5, 0, 1)`. `test_shape_keys_with_the_same_name_and_settings_give_no_warning` failed too. Both
      fail with a mistake planted: only the value compared, the clone's name in the warning, a much smaller tolerance.
    - **Cause:** the join keeps the settings of the first mesh that has a key, and `merge` then set the value of the
      last one, which Blender cut to the first one's range.
    - **Fix:** `merge` sets no value, as the join is right by itself. `check_same_keys`, before it, compares the value
      and the range, and warns with the name of the key and of the user's object. README.md says what the result uses.
    - **Also covered:** a key that a modifier makes the first mesh lose, instances, and `KEEP_SHAPE_KEYS = False`. A
      key's mute: BAK-7.
  - Questioned by BAK-9, BAK-13 (2026-12-04).
- [x] **BAK-7 · A shape key that was switched off comes back on when only a later mesh has it** · `collection_bake/collection_bake.py` (`merge`) · measured · found 2026-12-04 by the developer (Opus)
  - **Defect.** Blender's join drops the mute of a key that it adds from a mesh after the first. It keeps the value,
    the range, the vertex group and the relative key. The same on `main`.
  - **Scenario.** Measured through the script: a key at 0.5, muted, only on the second of two meshes, isn't muted in
    the result, with and without a modifier, and nothing warns. A shape the user had switched off shows.
  - **Fix.** the third bug in a row in how shape keys go through the script. So every setting of a key is measured
    first, through `apply_modifiers` and the join, and what is lost is fixed at once.
  - **Resolution: done** (2026-12-04).
    - **Test:** `test_shape_keys_that_are_muted_weighted_locked_or_on_top_of_another`,
      `test_shape_keys_that_play_as_a_sequence`, `test_warns_about_a_mesh_that_only_shows_one_shape_key` and
      `test_shape_keys_with_the_same_name_that_work_differently`, each seen failing. Six planted mistakes were each
      caught.
    - **Cause:** `apply_modifiers` and `merge` each had a partial copy of what a key is set to, and Blender's join
      drops a key's mute and lock when only a later mesh has it.
    - **Fix:** `get_key_settings` reads all the settings of a mesh's keys and `set_key_settings` puts them back, after
      the modifiers and after the join. They replace the code of BAK-5 and BAK-6.
    - **Also covered:** 15 cases of settings through 10 paths, measured before and after. Four more silent losses, the
      same on `main`, are fixed: weights applied twice with a modifier, a relative key with a vertex group, a sequence
      of keys (the current shape is frozen in, with a warning), and Solo Active Shape Key (a warning). The lock is
      kept, and for a shared name the first mesh's is used without a warning, as it changes no shape.
    - **Not worth a fix:** weights with a hard edge on a mesh with a Subdivision: the worst vertex is off by 17 to 35%
      of the movement there, 2 to 5% with a soft edge. Exact would melt the weights into the shapes. README.md says it.
  - Questioned by BAK-9, BAK-10, BAK-12, BAK-14, BAK-15 (2026-12-04).
- [x] **AGT-21 · A second plan file at the root reaches the reviewers, is read as a doc and enters main, as every rule names PLAN.md alone** · `.claude/skills/project-code-review/SKILL.md:64-77`, `.claude/skills/project-code-review/TEMPLATE.md:94`, `.claude/agents/reviewer.md:64-65`, `AGENTS.md:60-65`, `tests/test_agents.py:168-176`, `tests/docs_text.py:98-102` · confirmed · found 2026-12-05 by five reviewers (Sonnet)
  - **Defect.** Every diff command of the review leaves out `PLAN.md` only, and
    `test_every_diff_command_the_review_skill_gives_leaves_plan_md_out` pins that string. `PLAN_SHAPE_KEYS_AND_MODIFIERS.md`,
    added on 2026-12-05 at the user's request, holds the lead's account of the shape key work, and says it becomes a
    later branch's PLAN.md. No rule says what such a file is.
  - **Scenario.** `git diff --stat main...HEAD -- . ':(exclude)PLAN.md' ':(exclude)REVIEW.md'` lists it, 274 lines. The
    next Opus round of the entire branch hands it to every reviewer, which breaks Review blind. The docs tests read it
    as a doc. The squash takes it into main, where the `delegate` skill says a plan never goes.
  - **Fix.** The user decides where a plan for a later branch lives, and whether it enters main. Then the diff
    commands, their test, `repo_texts`, `reviewer.md` and AGENTS.md name every plan file, such as `PLAN*.md`, or the
    file moves.
  - **Resolution: won't fix** (the user, 2026-12-05). The user: "that PLAN_* is an exception we dont make plans in
    advance we jusyt have one plan at time in its branch and dies with the brnach being merged, we can have mini plans
    or hints in READMAP. so dont make a rule about other PLAN_* files". AGENTS.md says it, in Every branch has a
    PLAN.md. While the file is on this branch, the lead leaves it out of the diff commands it gives the reviewers.
- [x] **TST-41 · A run of `run_tests.py` that finds no test at all now exits 0** · `run_tests.py:39-46` · measured · found 2026-12-05 by a reviewer (Opus)
  - **Defect.** The check of each test word, added on 2026-12-05, replaced the check of the whole suite (`if not suite.countTestCases():
    ... sys.exit(1)`, at b7e801e). With no words, nothing is checked, and Python 3.13's runner calls an empty run
    successful: `wasSuccessful()` is True with 0 tests run (measured by the lead in `.venv`'s Python).
  - **Scenario.** The plugin moves the tests, and `*/tests/test_*.py` finds none. The final check's Blender suite
    prints `NO TESTS RAN` and exits 0, and the runner reports exit codes. DECISIONS.md: "A test that didn't run hasn't
    passed".
  - **Fix.** Keep the check of each word, and exit 1 when the whole suite is empty, with a test of a run that finds no
    test.
  - **Resolution: done** (2026-12-05).
    - **Test:** `test_a_run_that_finds_no_test_fails` moves the sample's tests away and runs with no words. It
      exited 0 with "NO TESTS RAN" before the fix.
    - **Cause:** the check of each test word replaced the check of the whole suite, and Python 3.13 calls an empty
      run successful.
    - **Fix:** `run_tests.py` exits 0 only when the run succeeded and ran a test. The check of each word stays.
    - **Also covered:** only `run_tests.py` uses `TextTestRunner`; pytest exits 5 when it runs no test.
  - Questioned by AGT-38 (2026-12-05).
  - Questioned by AGT-44 (2026-12-05).
- [x] **AGT-34 · A won't fix, or a finding to move to ROADMAP.md, still stops the loop at once, against the user's answer that such decisions wait for the convergence unless the lead judges otherwise** · `.claude/skills/delegate/SKILL.md:55-58, 79-80`, `.claude/skills/address-review/SKILL.md:147-157`, `.claude/skills/project-code-review/SKILL.md:208-210` · confirmed · found 2026-12-05 by a reviewer (Opus)
  - **Defect.** The skills say both are asked "at once" and that "the loop stops until they answer". The user,
    2026-12-05: "you as a lead decide if a decision that i have to make and you cannot take is that important that
    should stop the loop", and decisions that can wait are written down and asked at the convergence. The finding
    staying open only means the answer is needed before the reviews have converged.
  - **Scenario.** The lead proposes a won't fix for a Low finding mid-loop, and prompts the user, who asked not to be.
  - **Fix.** Both wait with the other decisions, unless the lead judges one important enough to stop the loop, and are
    asked when the reviews look converged. "At once" goes from the four places.
  - **Resolution: done** (2026-12-05).
    - **Test:** none of its own, as a fix of instructions alone (the user, 2026-12-05); the docs tests ran on it.
    - **Fix:** "at once" left the four places. A won't fix and a move to ROADMAP.md wait in PLAN.md with the other
      decisions, and are asked when the reviews look converged, or sooner when the lead judges one important enough
      to stop the loop.
  - Questioned by AGT-39 (2026-12-05).
  - Note (2026-12-07): the review process aligned with `substance-designer-mcp`'s main, at the user's word, brought back
    that repository's text over this fix, which no longer stands.
- [x] **AGT-39 · A fix that follows the user's refusal of a won't fix, or of a move to ROADMAP.md, comes after the last review, and no text sends it to one · follows AGT-34, generation 2** · `.claude/skills/project-code-review/SKILL.md:201-208`, `.claude/skills/delegate/SKILL.md:63-64`, `.claude/skills/address-review/SKILL.md:150-159` · confirmed · found 2026-12-05 by a reviewer (Opus)
  - **Defect.** Since AGT-34, a won't fix and a move to ROADMAP.md are asked when the reviews look converged. A refusal
    then calls for a fix, made beside the last few Low ones. Step 7 counts as the round's only "a finding above Low that
    turns up while those few are fixed", and this fix isn't one. Before AGT-34, such a proposal was asked at once, and
    its fix went through the rounds.
  - **Scenario.** A Medium finding gets a won't fix proposal, as its fix needs much more code. The user refuses it when
    the reviews look converged. The developer writes the large fix with the last Low ones, and the lead reports the
    reviews converged over code no review read.
  - **Fix.** The fix that the user's answer calls for counts as the round's, as a finding above Low that turns up does:
    the Opus rounds on the fixes run again, then one of the entire branch. The lead weighed asking at once instead
    (AGENTS.md, Rethink the design when fixes chain), and kept the user's answer that such decisions wait for the
    convergence.
  - **Resolution: done** (2026-12-05).
    - **Test:** none of its own, as a fix of instructions alone (the user, 2026-12-05); the docs tests ran on it.
    - **Cause:** AGT-34 moved the asking of a won't fix and a move to the time the reviews look converged, after the
      last review. Step 7 counted as the round's only a finding above Low that turns up, and the fix a refusal calls
      for isn't one.
    - **Fix:** step 7 of the `project-code-review` skill: "So does the fix that the user's answer calls for, when they
      refuse a won't fix or a move to ROADMAP.md." The `delegate` skill and the `address-review` skill's step 7 point
      to it. "At once" didn't come back.
    - **Also covered:** no other place says what follows a refusal. The lead's decision on the round's Unspecified
      items went in with it: every decision waiting is asked in one message when the reviews look converged.
  - Questioned by AGT-56 (2026-12-05).
  - Note (2026-12-07): the review process aligned with `substance-designer-mcp`'s main, at the user's word, brought back
    that repository's text over this fix, which no longer stands.
- [x] **AGT-46 · A step the lead adds during the Opus rounds of the entire branch has no point where the user is asked, and can be built after the last review · follows AGT-43, generation 3** · `.claude/skills/delegate/SKILL.md:42-44, 64-65, 78-79` · confirmed · found 2026-12-05 by a reviewer (Opus)
  - **Defect.** AGT-43's fix has the user asked when such a step is "the only work left before the Opus rounds of the
    entire branch". A step added from one of those rounds is past that point. It waits for the one message at the
    end, and step 7 of the `project-code-review` skill sends back to a review only a finding above Low that turns up
    and the fix after a refused won't fix.
  - **Scenario.** The round of the entire branch that looks converged proposes a simplification, and the lead makes it
    a step. The user approves it in the last message, it is built with the last few Low fixes, and the lead reports
    the reviews converged over code no review read.
  - **Fix.** Generation 3, so the claim gets smaller: "before the Opus rounds of the entire branch" goes from the three
    places. When the step is the only work left, it blocks the loop, and the lead asks the user then. The skill's rule
    that the work is reviewed after a step then covers it in every phase.
  - **Resolution: done** (2026-12-05).
    - **Test:** none of its own, as a fix of instructions alone (the user, 2026-12-05); the docs tests ran on it.
    - **Cause:** AGT-43's fix asked about such a step only before the Opus rounds of the entire branch.
    - **Fix:** the phrase left the three places. When the step is the only work left, it blocks the loop, and the lead
      asks the user then.
    - **Also covered:** no other file mentions such a step.
  - Questioned by AGT-53 (2026-12-05).
  - Note (2026-12-07): the review process aligned with `substance-designer-mcp`'s main, at the user's word, replaced the
    rule this fix changed, so its defect can no longer arise.
- [x] **AGT-48 · A change of an agent's tools waits for a message the user is never asked for** · `.claude/skills/delegate/SKILL.md:156-158` · confirmed · found 2026-12-05 by a reviewer (Opus)
  - **Defect.** "A change of its tools, model, preloaded skills or effort takes a new agent, started after the user's
    next message, and the lead tells the user so in one line." The line asks for nothing, the user hears only at the
    convergence, and the list of what stops the loop names only a change of the models.
  - **Scenario.** The developer changes `reviewer.md`'s tools. The lead ends its turn and nothing wakes it, or it
    starts reviewers that still have the old tools.
  - **Fix.** The line asks the user for a message to go on, and the list of what stops the loop names such a change.
  - **Resolution: done** (2026-12-05).
    - **Test:** none of its own, as a fix of instructions alone (the user, 2026-12-05); the docs tests ran on it.
    - **Cause:** the line told the user of the change and asked for nothing, and the list named only the models.
    - **Fix:** the lead asks the user, in one line, for a message to go on, and the list of what stops the loop names
      a change of an agent's tools, preloaded skills or effort.
    - **Also covered:** AGENTS.md only points to the skill, and no other text says otherwise.
  - Questioned by AGT-49 (2026-12-05).
- [x] **AGT-50 · The review skill forbids rewriting an entry, where the lead fixes the findings in its own record by rewording them** · `.claude/skills/project-code-review/SKILL.md:85-86, 179-180`, `.claude/skills/project-code-review/TEMPLATE.md:11-12`, `.claude/skills/address-review/SKILL.md:33-34` · confirmed · found 2026-12-05 by a reviewer (Opus)
  - **Defect.** "Never delete, reorder or rewrite existing entries; if a new finding changes the picture of an old one,
    add a note under the old entry." The `address-review` skill has the lead fix the findings in its own records, and
    says not how. The user's rule against pointers into PLAN.md can only be met by rewording: a note leaves the
    pointer.
  - **Scenario.** TST-43, AGT-44, AGT-47 and TST-59 were each fixed by rewording entries. A lead who follows the rule
    to the word adds a note under a pointer into PLAN.md instead, and the pointer reaches `main`.
  - **Fix.** The skill names the exception: a finding in the lead's own record is fixed in place, and the old entry
    keeps its "Questioned by" line, naming the finding that quotes the old text.
  - **Resolution: done** (2026-12-05).
    - **Test:** none of its own, as a fix of instructions alone (the user, 2026-12-05); the docs tests ran on it.
    - **Cause:** the rule against rewriting an entry had no exception, where the lead's own record is fixed by
      rewording.
    - **Fix:** the review skill (REVIEW.md: append or create, and step 5) and TEMPLATE.md's header name the exception,
      and the `address-review` skill points to it. The lead copied the header's new paragraph into REVIEW.md.
    - **Also covered:** TEMPLATE.md's comment beside "Questioned by" names the case. No other place states the rule.
  - Questioned by AGT-61 (2026-12-05).
  - Questioned by AGT-77 (2026-12-06).
  - Note (2026-12-07): the review process aligned with `substance-designer-mcp`'s main, at the user's word, brought back
    that repository's text over this fix, which no longer stands.
- [x] **AGT-56 · The fix of a refused won't fix on one of the converging round's few Low findings escapes the review · follows AGT-53 and AGT-39, generation 5** · `.claude/skills/project-code-review/SKILL.md:213-215` · confirmed · found 2026-12-05 by a reviewer (Opus)
  - **Defect.** Step 7: "After the round of the entire branch that looks converged, any change but the fixes of its few
    Low findings goes to a review". A refused won't fix on one of those findings calls for a fix that is one of "its
    few Low findings'", so it skips the review. The `address-review` skill (156-158, 163-164), the `delegate` skill
    (74-76) and README.md (73-74) say that fix is reviewed.
  - **Scenario.** The converging round finds 3 Low. One gets a won't fix proposal, as its fix needs much more code. The
    user refuses it, and the large fix reaches the convergence unreviewed.
  - **Fix.** Generation 5, so the claim gets smaller: the exemption covers only the fixes of its few Low findings that
    wait for no answer of the user's.
  - **Resolution: done** (2026-12-05).
    - **Test:** none of its own, as a fix of instructions alone (the user, 2026-12-05); the docs tests ran on it.
    - **Cause:** the exemption named the few Low findings' fixes, a refused won't fix's among them.
    - **Fix:** step 7: only the fixes of that round's few Low findings that wait for no answer of the user's skip the
      review.
    - **Also covered:** the `address-review` and `delegate` skills and README.md already sent that fix to a review.
  - Note (2026-12-07): the review process aligned with `substance-designer-mcp`'s main, at the user's word, brought back
    that repository's text over this fix, which no longer stands.
- [x] **AGT-57 · The interface check takes picture after picture with no limit, so a state that never shows is retried instead of reported · follows AGT-55, generation 2** · `.claude/skills/blender-check/SKILL.md:147-149` · confirmed · found 2026-12-05 by a reviewer (Opus)
  - **Defect.** "the agent reads each picture, checks that it shows the state the step made, and takes another after
    more timer calls if it doesn't". An interface that never reaches that state, the bug the check is for, is never
    reported.
  - **Scenario.** On the plugin's branch, a dropdown fails to open. The agent takes pictures without end.
  - **Fix.** A limit of timer calls, as a safety net (`.claude/rules/python.md`, Never wait a measured time). At the
    limit, the agent reports that the step's state never showed.
  - **Resolution: done** (2026-12-05).
    - **Test:** none of its own, as a fix of instructions alone (the user, 2026-12-05); the docs tests ran on it.
    - **Cause:** AGT-55's fix replaced a count with a check, and gave the check no end.
    - **Fix:** the agent stops at 50 timer calls after the step and reports that its state never showed. The 50 are a
      safety net, many times the few the trial needed, not a measured time.
    - **Also covered:** no other wait in the skills lacks a limit.
- [x] **AGT-58 · The skills copy the developer's choices on findings into PLAN.md, and build the report at the convergence from PLAN.md alone** · `.claude/skills/address-review/SKILL.md:184-186`, `.claude/skills/delegate/SKILL.md:37-38`, `.claude/skills/project-code-review/SKILL.md:216-217` · confirmed · found 2026-12-05 by a reviewer (Opus)
  - **Defect.** "PLAN.md's section What the lead decided alone records it. The lead copies there each such choice a
    developer's report gives." AGENTS.md: whatever comes from the reviews, a finding's fix among them, stays in
    REVIEW.md and never goes in PLAN.md (the user, 2026-12-05). Step 7's report reads only PLAN.md's section.
  - **Scenario.** A developer reports how it fixed a finding. The lead copies it into PLAN.md, the duplication the user
    asked to end, or follows AGENTS.md and leaves it out of the report the user reads.
  - **Fix.** Choices made while addressing findings go in the resolution or the round's log. The report at the
    convergence takes the lead's decisions from both PLAN.md and REVIEW.md's log.
  - **Resolution: done** (2026-12-05).
    - **Test:** none of its own, as a fix of instructions alone (the user, 2026-12-05); the docs tests ran on it.
    - **Cause:** the skills were written before the user's rule that nothing from the reviews goes in PLAN.md.
    - **Fix:** `address-review`, Recording decisions: a choice made while addressing a finding stays in REVIEW.md, in
      its resolution or in the round's log as **Decided by the lead**; any other goes in PLAN.md's What the lead
      decided alone. Step 7's report gives both.
    - **Also covered:** the `delegate` skill's PLAN.md paragraph and its loop, step 8 on the Unspecified items,
      TEMPLATE.md's log entry, README.md's and `.claude/rules/docs.md`'s rows on PLAN.md and REVIEW.md, and the
      `address-review` skill's Show the plan first now agree.
  - Questioned by AGT-64 (2026-12-05).
- [x] **AGT-64 · The report at the convergence reads one of the two places where a choice made on a finding is kept · follows AGT-58 and AGT-60, generation 2** · `.claude/skills/project-code-review/SKILL.md:217-219`, `.claude/agents/developer.md:116-118`, `.claude/skills/address-review/SKILL.md:185-186` · confirmed · found 2026-12-05 by a reviewer (Opus)
  - **Defect.** A choice made in the user's name on a finding goes "in its resolution" (`developer.md`), or "in the
    finding's resolution, or in the round's log as **Decided by the lead**" (`address-review`). Step 7's report reads
    PLAN.md's section and the **Decided by the lead** lines, never the resolutions. AGT-58's resolution says "Step 7's
    report gives both".
  - **Scenario.** AGT-57's limit of 50 timer calls, a choice in the user's name, is only in its resolution, and the
    report at the convergence leaves it out, against the user's "told what decisions the lead already took". The
    twelfth round's severity calls sit in its Findings line, not in **Decided by the lead**.
  - **Fix.** One home for a choice made in the user's name during the reviews, the round's log as **Decided by the
    lead**, which `developer.md` and `address-review` name, and which the report reads.
  - **Resolution: done** (2026-12-06).
    - **Test:** none of its own, as a fix of instructions alone (the user, 2026-12-05); the docs tests ran on it.
    - **Cause:** a choice on a finding had two homes, its resolution and the log, and the report read only the log.
    - **Fix:** one home, the review log, as **Decided by the lead**, never a finding's resolution: the lead's own choice
      in the entry of the round it took it in, a severity set against its reviewer's included; the developer's choice
      on a finding in the entry of the round that reviews the fix, or of the last round when none does. The
      `address-review` skill, `developer.md`, the review skill's step 4 and TEMPLATE.md's log line say so.
    - **Also covered:** the `delegate` skill's loop, and step 7's report, which reads those lines and PLAN.md's What the
      lead decided alone.
  - Questioned by AGT-67, AGT-68, AGT-69, AGT-71 (2026-12-06).
- [x] **AGT-67 · The report at the convergence misses the lead's choices kept outside the Decided by the lead lines · follows AGT-64, generation 3** · `.claude/skills/project-code-review/SKILL.md:221-222`, `.claude/skills/project-code-review/TEMPLATE.md:97-98`, `REVIEW.md` (the ninth and twelfth rounds' log) · confirmed · found 2026-12-06 by a reviewer (Opus)
  - **Defect.** Step 7 reads PLAN.md's What the lead decided alone and the **Decided by the lead** lines only. The
    ninth round's How line and the twelfth round's Findings line hold the lead's severities set against its
    reviewers', and the template's How line holds what the lead names not worth a fix, a choice in the user's name too
    (AGENTS.md, Keep it simple).
  - **Scenario.** The report at this branch's convergence leaves out the TST-55 and AGT-56 to AGT-58 calls, against
    the user's "told what decisions the lead already took".
  - **Fix.** Generation 3: one design in place of the clauses: the report at the convergence gives the lead's decisions from PLAN.md's
    What the lead decided alone and from this branch's entries of REVIEW.md, each round's log and the resolutions.
    No line is the one home: a developer's choice on a finding stays in its resolution, written in the fix's
    commit; the lead's own choices on a round stay in the lines of that round's log that hold them. The rule that
    the reviews' records stay in REVIEW.md and their questions in PLAN.md is stated once, in AGENTS.md, and the
    other places point to it (AGENTS.md, Rethink the design when fixes chain).
  - **Resolution: done** (2026-12-06).
    - **Test:** none of its own, as a fix of instructions alone (the user, 2026-12-05); the docs tests ran on it.
    - **Cause:** three clauses in a row gave the lead's choices one home, the **Decided by the lead** line, which missed
      the Findings and How lines, named every fix a decision, kept a developer's choice out of any commit until the
      next round, and read every branch's log.
    - **Fix:** step 7's report reads the lead's decisions whole from PLAN.md's What the lead decided alone and from this
      branch's entries of REVIEW.md, each round's log and the resolutions. A developer's choice on a finding stays in
      its resolution, written with the fix's commit (`address-review`, `developer.md`). A severity the lead sets
      against its reviewer's goes in the round's Findings line (step 4, TEMPLATE.md), what is not worth a fix in How,
      and **Decided by the lead** is an optional line for the other choices, such as an Unspecified item.
    - **Also covered:** AGENTS.md states the rule on the reviews' records once, with the user's quotes, and
      PLAN_TEMPLATE.md, `.claude/rules/docs.md`, the `delegate` skill, `address-review` and step 8 point to it. The
      developer's choices: AGENTS.md's wording, within its budget; and the won't fix form written out in
      `address-review`'s step 7, `**Resolution: won't fix** (the user, <date>)`, as the lead decided the resolution
      gives no more of the user's answer than its wording, the user and the date.
  - Questioned by AGT-73, AGT-74 (2026-12-06).
  - Note (2026-12-07): the review process aligned with `substance-designer-mcp`'s main, at the user's word, undid part
    of this fix: a severity the lead sets against the reviewer's has no line of its own in step 4 and the log's
    Findings.
- [x] **AGT-69 · A developer's choice on a finding waits in no committed file until the next round is logged · follows AGT-64, generation 3** · `.claude/skills/address-review/SKILL.md:189-190`, `.claude/skills/project-code-review/TEMPLATE.md:112-113` · confirmed · found 2026-12-06 by a reviewer (Opus)
  - **Defect.** The choice goes "in the entry of the round that reviews the fix", which is written after the review,
    while the lead commits before it. Before AGT-64's fix, the resolution, in the fix's commit, held it.
  - **Scenario.** A compaction during that round loses the choice, against AGENTS.md's "loses at most the work since
    the last commit", and the report leaves it out.
  - **Fix.** As AGT-67's: the choice stays in the resolution, written with the fix.
  - **Resolution: done** (2026-12-06).
    - **Test:** none of its own, as a fix of instructions alone (the user, 2026-12-05); the docs tests ran on it.
    - **Cause:** AGT-64's fix sent the choice to a log entry written after the next review.
    - **Fix:** AGT-67's: the resolution holds it, in the fix's commit.
    - **Also covered:** the routing to "the entry of the round that reviews the fix" left `address-review` and
      TEMPLATE.md.
  - Questioned by AGT-74 (2026-12-06).
- [x] **AGT-73 · A won't fix's resolution keeps the user's reason out of every file a later review reads · follows AGT-67, generation 4** · `.claude/skills/address-review/SKILL.md:157-158` · confirmed · found 2026-12-06 by a reviewer (Opus)
  - **Defect.** "The resolution gives no more of the user's answer, which PLAN.md's Answered by the user quotes." A
    reviewer rechecks a won't fix by asking whether its reason still applies (`reviewer.md`), never reads PLAN.md, and
    the branch's last commit deletes it. A won't fix may have no DECISIONS.md entry.
  - **Scenario.** The user agrees to a won't fix and gives a reason. REVIEW.md says only `**Resolution: won't fix**
    (the user, <date>)`, and the reason is gone after the squash. AGT-21's resolution, which gives the user's reason,
    is the form the sentence forbids.
  - **Fix.** Generation 4, so the claim gets smaller: the sentence goes. The resolution gives the user's reason, as
    AGT-21's does.
  - **Resolution: done** (2026-12-06).
    - **Test:** none of its own, as a fix of instructions alone (the user, 2026-12-05); the docs tests ran on it.
    - **Cause:** the lead's choice of the fourteenth round, which the round's Unspecified item asked for.
    - **Fix:** the sentence went. A won't fix is resolved as `**Resolution: won't fix** (the user, <date>)` with the
      user's reason after it, AGT-21's form; the developer chose those words.
    - **Also covered:** TEMPLATE.md's resolution lines say nothing against a reason, and no other place held the
      sentence.
  - Questioned by AGT-75 (2026-12-06).
- [x] **AGT-78 · A round the user asks for after the convergence has its findings reported to the user, not sent to the developer** · `.claude/skills/project-code-review/SKILL.md:197-198` · confirmed · found 2026-12-06 by a reviewer (Opus)
  - **Defect.** "A review the user asks for while no loop runs, on `main` or on another branch, has its findings
    reported to the user instead". The loop stops at the convergence, and AGENTS.md then offers the user another round.
    The user, quoted in the same step: "even if i ask you for a review explicitely the loopgoes on, any findings that
    you consider are real findings go straight to the developer".
  - **Scenario.** At the convergence the user answers "another round". The lead reports its findings and waits, a
    prompt the user asked not to get.
  - **Fix.** The sentence covers `main` and a branch other than the loop's; a round the user asks for after the
    convergence resumes the loop.
  - **Resolution: done** (2026-12-06).
    - **Test:** none of its own, as a fix of instructions alone (the user, 2026-12-05); the docs tests ran on it.
    - **Cause:** the twelfth round's decision named any review "while no loop runs", and the loop stops at the
      convergence.
    - **Fix:** step 7: a round the user asks for after the convergence resumes the loop, its findings going to the
      developer; only a review on `main`, or on a branch other than the loop's, is reported to the user.
    - **Also covered:** no other text routes a review's findings to the user.
  - Note (2026-12-07): the review process aligned with `substance-designer-mcp`'s main, at the user's word, brought back
    that repository's text over this fix, which no longer stands.
- [x] **AGT-84 · A rule moved out of `developer.md` now asks to measure Blender first only before a fix** · `.claude/agents/developer.md:34-35`, `AGENTS.md:49` · confirmed · found 2026-12-06 by a reviewer (Opus)
  - **Defect.** Step 3 said "Measure Blender's behaviour first for every case the code distinguishes", for every unit.
    It now points to AGENTS.md, which says "Before a fix that depends on Blender's behaviour, measure every case", and
    to `blender-check`'s The order, which doesn't measure.
  - **Scenario.** A step adds a setting that depends on colour spaces. The developer measures only the case it builds,
    and the reviews find the next case, round after round.
  - **Fix.** AGENTS.md says it of code that depends on Blender's behaviour, a fix or a feature.
  - Questioned by TST-84 (2026-12-06).
  - **Resolution: done** (2026-12-06).
    - **Test:** none: a fix of the instructions alone.
    - **Cause:** the sweep to one doc moved `developer.md`'s rule to measure every case Blender distinguishes into AGENTS.md as a
      rule before a fix only, which left features out.
    - **Fix:** AGENTS.md, Start with the tests: before code that depends on Blender's behaviour, a feature or a fix,
      measure every case the code distinguishes.
    - **Also covered:** the `address-review` skill's step 3 is about fixes and stays. `developer.md` points to
      AGENTS.md, which now covers features.
  - Questioned by TST-106 (2026-12-06).

- [x] **AGT-105 · The rule for generation 3 forbids the test a defect's fix needs** · `.claude/agents/reviewer.md:143-146` · confirmed · found 2026-12-07 by a reviewer (Opus)
  - **Defect.** "Generation 3 or later, Low or Low-medium, and only about tests or docs [...]: the suggested fix makes
    the claim smaller. [...] It never adds a check or makes one stronger." The same file's Severity makes a test that
    passes on a bug, or a useful test missing, a Low that is a defect. The review skill's step 7 has such a defect
    mean another round, and the address-review skill's step 1 asks its fix a test that fails first. The
    address-review skill's own rule for generation 3 holds only for a sentence that claims more than its test
    measures.
  - **Scenario.** A round finds that AGT-99's test, at generation 2, passes on the bug it guards. The finding is at
    generation 3 and a defect. Its suggested fix, and the entry's, may only narrow, so the stronger test is never
    written, and the next round reports the test missing, at generation 4. Or the developer writes it, against the
    entry. Four chains are at generation 3, two of them on tests.
  - **Fix.** The rule for generation 3 holds for a claim that says more than its check, as its parenthesis lists, and
    for no defect, which keeps its test.
  - **Resolution: done** (2026-12-07).
    - **Test:** none: a fix of the instructions alone, and no test pins the bullet's words.
    - **Fix:** `reviewer.md`'s bullet for generation 3 holds only for a claim that says more than its check, the cases
      its parenthesis lists, so a defect at generation 3 keeps the test its fix needs.
    - **Also covered:** the review skill's Follow-up chains points to what a generation allows, and the
      address-review skill's step 6 already held its rule to a sentence that claims more than its test.
  - Questioned by AGT-107 (2026-12-07).
  - Note (2026-12-07): the review process aligned with `substance-designer-mcp`'s main, at the user's word, brought back
    that repository's text over this fix, which no longer stands.

- [x] **AGT-107 · The narrowed rule for generation 3 still covers a test that passes on its bug · follows AGT-105, generation 2** · `.claude/agents/reviewer.md:143-146`, `.claude/skills/address-review/SKILL.md:105-107` · confirmed · found 2026-12-07 by a reviewer (Opus)
  - **Defect.** `reviewer.md`: "Generation 3 or later, Low or Low-medium, and only about a claim that says more than its
    check (a check that measures less than its sentence says, [...]): [...] It never adds a check or makes one
    stronger." A test that passes on the bug its name says it guards is such a check, and a Low that is a defect. The
    address-review skill's step 6: "For an entry marked generation 3 or later [...], narrowing the claim is the fix.
    Don't add a new check for it." AGT-105's Fix asked the rule to hold for no defect, and its resolution says a
    defect at generation 3 keeps its test.
  - **Scenario.** AGT-105's: at generation 3, a test passes on the bug it guards. The suggested fix, the entry's and
    the developer's narrow its name or docstring, and the test is never written.
  - **Fix.** The rule for generation 3 holds only for a finding that is no defect (`reviewer.md`, Severity), in
    `reviewer.md` and in the address-review skill's step 6.
  - **Resolution: done** (2026-12-07).
    - **Test:** none: a fix of the instructions alone.
    - **Fix:** `reviewer.md`'s bullet holds for "Generation 3 or later, Low or Low-medium, no defect (Severity), and
      only about a claim that says more than its check", without "or drops the extra assertion". The address-review
      skill's step 6 holds its rule for "an entry marked generation 3 or later that is no defect".
    - **Also covered:** a search for "generation" in the agents, the skills, the rules, AGENTS.md and README.md: no
      other text limits a fix by generation. A defect in a script's code stays a suspicion at any generation, and
      the review skill's rule for generation 5 is about wording alone.
  - Questioned by AGT-110 (2026-12-07).
  - Note (2026-12-07): the review process aligned with `substance-designer-mcp`'s main, at the user's word, brought back
    that repository's text over this fix, which no longer stands.

- [x] **TST-118 · `run_tests.py` runs one script's tests twice, and another's none, when two test files share a name · follows TST-116, generation 2** · `run_tests.py:26-29` · confirmed · found 2026-12-07 by a reviewer (Opus)
  - **Defect.** `find_tests` puts each script's `tests` folder on `sys.path` and loads each `test_*.py` by its bare
    name, `loader.loadTestsFromName(file.stem)`. `__import__` returns a module already in `sys.modules`, so a second
    `test_examples.py` in another script's folder loads the first one again. README.md's step 2 asked `test_<script>.py`
    until the twenty-seventh round's batch, and `run_tests.py`'s docstring too until TST-116, so nothing keeps the
    names apart now.
  - **Scenario.** A second script adds `newjob/tests/test_examples.py` beside `collection_bake`'s. The suite runs
    `collection_bake`'s twice and `newjob`'s not at all, and exits 0, as some tests ran.
  - **Fix.** A defect, a wrong result in a rarer case: `find_tests` refuses a test file whose name another script's
    folder has, naming both, with a test of two such folders.
  - **Resolution: done** (2026-12-07).
    - **Test:** `test_two_scripts_modules_of_one_name_stop_the_run` (`tests/test_run_tests.py`), for a test file and
      for a shared helper, each in two scripts' `tests` folders, expects a `ValueError` naming both files. Both cases
      failed before the fix, not raising. A probe in the scratchpad showed the wrong result: two scripts'
      `test_shared.py` gave the first one's test twice and the second's never.
    - **Cause:** `find_tests` loads each file by its bare name, and Python imports a module of a name once.
    - **Fix:** before loading any, `find_tests` walks every `*.py` in the scripts' `tests` folders and raises
      `ValueError` on a second module of a name it has seen, so the run fails. The developer chose to check every
      module, the shared helpers included.
    - **Also covered:** a shared helper such as `bake_test_case.py` had the same issue, which the check covers.
      `collection_bake/tests` has no clash, and a Blender test through the changed runner passed.
  - Note (2026-12-07): no defect after all. The tooling suite refuses two modules of one name already, which
    the lead didn't check before settling this finding (TST-122).
  - Questioned by TST-122 (2026-12-07).
- [x] **PLG-2 · The manifest's exclusions replace Blender's own, so the zip takes hidden files such as `.DS_Store`** · `plugin/kve_automation/blender_manifest.toml:24` · confirmed · found 2026-12-07 by a reviewer (Sonnet)
  - **Defect.** `paths_exclude_pattern = ["__pycache__/", "tests/", "examples/", "README.md"]`. Blender 5.3.0 uses its
    own list, `__pycache__/`, `.*`, `/*.zip` and `*.blend[1-9]`, only for a manifest with no `[build]` table
    (`cli/blender_ext.py:4910-4920`).
  - **Scenario.** Finder leaves a `.DS_Store` in `plugin/kve_automation/`, and the zip the user installs holds it, with
    any other hidden file or backup `.blend`.
  - **Fix.** The list names Blender's four too, and its comment says a `[build]` list replaces them.
  - **Resolution: done** (2026-12-07).
    - **Test:** `test_the_zip_holds_the_plugins_code_and_nothing_else` builds the zip with Blender's `extension
      build`, from a copy that holds `.DS_Store` files, a zip, a `.blend1`, a `__pycache__`, and the tests, examples
      and READMEs of the plugin and of a job. It failed: the zip held `.DS_Store` and `scene.blend1`.
    - **Cause:** with a `[build]` table, Blender takes only the manifest's list, and none of its own four patterns.
    - **Fix:** the manifest's list names Blender's four patterns too. Its comment says that a list of its own
      replaces them.
    - **Also covered:** the test checks the tests, examples and READMEs of a job too, not only those at the top.
  - Questioned by PLG-9, PLG-11 (2026-12-07).

- [x] **BAK-18 · The Output Folder's folder button writes an absolute path, and its default `//baked_textures` will show red** · `plugin/kve_automation/jobs/collection_bake/settings.py:170-175` · confirmed · found 2026-12-07 by a reviewer (Sonnet)
  - **Defect.** `output_folder` is a `StringProperty(subtype="DIR_PATH")` without
    `options={"PATH_SUPPORTS_BLEND_RELATIVE"}`. In Blender 5.3.0, the folder button then always writes an absolute path
    and hides the file browser's Relative Path checkbox, and a value that starts with `//` draws red with a warning that
    `//` isn't supported (`buttons_ops.cc:188-199, 242-270`, `interface_layout.cc:1221-1226`, read at the tag v5.3.0).
    Assigning such a value from Python warns too (`bpy_rna.cc:1910-1920`), as the tests do with `//baked`. The bake
    still reads `//` through `bpy.path.abspath`.
  - **Scenario.** Once the panel draws the setting, its default shows red, and a folder picked with the button is stored
    absolute, so the .blend moved to another computer bakes into the old path. The setting's description says `//` is
    the folder of the .blend.
  - **Fix.** The option on the property, and a test that measures it, such as no warning when `//` is assigned.
  - **Resolution: done** (2026-12-07).
    - **Test:** `Settings.test_the_output_folder_takes_a_path_in_the_folder_of_the_blend` gives the folder `//baked` and
      expects no warning. It failed with `KVE_PG_collection_bake.output_folder: does not support blend relative "//"
      prefix`.
    - **Cause:** a `DIR_PATH` property without `PATH_SUPPORTS_BLEND_RELATIVE`.
    - **Fix:** the option on `output_folder`, with a comment that says what it changes.
    - **Also covered:** `output_folder` is the job's only path property.

- [x] **BAK-24 · Two maps given one file name in Texture Names end the bake with a Python error after the whole bake, and one map is lost** · `plugin/kve_automation/jobs/collection_bake/files.py:56-79` (`save_images`) · measured · found 2026-12-07 by a reviewer (Sonnet)
  - **Defect.** `save_images` writes each texture to `<path>.part`, then renames it. Two maps with the same ending share
    one `.part` file: the second overwrites the first, and its rename finds no file. The error handler then packs an
    image whose file is gone, which raises again. Nothing checks the endings before the bake. The old script did the
    same; the panel's table now makes two equal endings a few clicks away.
  - **Scenario.** Probe: Metallic and Roughness both named `X`, the .blend saved, the bake through the operator (Blender
    5.3.0). The bake ran to its end, then `RuntimeError: Error: Unable to pack file, source path
    '.../Hero_baked_X.png.part' not found`. The folder held `Hero_baked_X.png`, Roughness's map; Metallic's was lost.
    The .blend was cleaned up.
  - **Fix.** A stop before the bake that names the maps sharing an ending (`.claude/rules/blender-scripts.md`, Nothing
    goes wrong silently).
  - **Resolution: done** (2026-12-07).
    - **Test:** `Files.test_two_maps_with_one_file_name_stop_before_the_bake`: Metallic and Roughness both named `X`,
      Metallic named `Roughness`, another map's own ending, and `rough` against `Rough`. Each must stop before the bake,
      with nothing written. It failed with the finding's errors, the bake having run to its end.
    - **Cause:** nothing checked the endings before the bake, and each texture's `.part` file is named by its ending.
    - **Fix:** `check_settings` stops the bake when two maps share an ending, capitals aside, as the Mac's disk doesn't
      tell them apart: "Texture Names gives several maps one file name. Give each map an ending of its own:", then a
      line per ending, such as `Metallic and Roughness end with "X"`.
    - **Also covered:** `delete_result` finds the previous result's images by their endings too, which the same stop
      protects.
    - **Decided by the developer:** the check takes all 31 maps, not only those the bake will bake, so it may stop a
      setting that would never have collided.
  - Questioned by BAK-31 (2026-12-07).

- [x] **TST-156 · With a tag `latest` left without its release, the upload makes the new release on the old tag and commit, and says it succeeded · follows TST-152, generation 2** · `scripts/build_plugin.py:119-143` · confirmed · found 2026-12-08 by a reviewer (Opus)
  - **Defect.** When `gh release view latest` finds no release, the script runs `gh release create latest <zip> --target
    <commit>`. GitHub's API uses `target_commitish` only when the tag doesn't exist yet. A release deleted on GitHub's
    site, or without `--cleanup-tag`, or by TST-152's partial failure, leaves its tag.
  - **Scenario.** The release `latest` was deleted on GitHub's site. The upload makes a release on the old tag: its
    Source code (zip) is the old commit's, while its notes say "built from <new commit>", and the script prints its
    success.
  - **Fix.** When no release is found, the script asks for the tag before any change, and stops naming it, or deletes
    it, with a test through the fake `gh`.
  - **Resolution: done** (2026-12-08).
    - **Test:** the stop test's case of a tag `refs/tags/latest` left without its release failed "DID NOT RAISE", and
      the first upload's test failed, as no tag was asked for; both pass, with no delete or create made.
    - **Cause:** when `view` failed, the upload created the release with `--target`, which GitHub ignores when the tag
      exists (its documentation of `target_commitish`).
    - **Fix:** `_release_found`: when `view` says the release isn't found, the script asks GitHub for the tags matching
      `latest` (`gh api .../git/matching-refs/tags/latest`), and stops before any change when the tag is there, giving
      the command that deletes it.
    - **Also covered:** a tag that only starts with `latest` doesn't count; a failure of `gh api` stops with its words;
      both docstrings say it.
    - **Decided by the developer:** the script stops and gives the command, rather than deleting the tag itself.
  - Questioned by TST-166 (2026-12-08).
- [x] **TST-157 · ROADMAP.md's item 7 leaves out the user's choice of PNG or EXR for the height map, which only PLAN.md holds** · `ROADMAP.md:106` · confirmed · found 2026-12-08 by a reviewer (Opus)
  - **Defect.** Item 7 says "a grayscale map of 16 bit". The user chose "height map as png or exr" (2026-12-08),
    recorded in PLAN.md's step 7 and question 8, which the branch's last commit deletes.
  - **Scenario.** Item 7 is built later as a PNG only, and the user's EXR is lost.
  - **Fix.** Item 7 says PNG of 16 bit or EXR.
  - **Resolution: done** (2026-12-08). Docs alone, so the lead fixed it.
    - **Test:** none: a row's sentence. The docs tests pass.
    - **Fix:** item 7: "a grayscale map saved as a PNG of 16 bit or an EXR, as chosen in step 7 of the plugin's branch,
      where each kind of map got its format".

  - Questioned by TST-167 (2026-12-08).
- [x] **PLG-22 · The test of the dropdown's menus counts the job's Add menus, and fails** · `plugin/tests/test_kve_automation.py:161-165`, `plugin/tests/plugin_test_case.py:372-375` · confirmed · found 2026-12-08 by two reviewers (Sonnet)
  - **Defect.** `menus = self.added(Menu)` takes every menu the plugin registered, and Collection Bake now registers
    `KVE_MT_collection_bake_add_texture_names` and `..._bit_depth_per_map`: 5 menus against the 1 + 2 expected. The
    comment "the dropdown's, and a submenu for each group" is false with them.
  - **Scenario.** The final check's Blender suite fails `test_typing_in_every_menu_of_the_dropdown_searches_it`.
  - **Fix.** Count the dropdown's own menus, the names that start with `KVE_MT_jobs`, and pin `SEARCH_ON_KEY_PRESS` on
    the two Add menus too, in this test's loop or the job's tests, as their docstring promises "Type to search".
  - **Resolution: done** (2026-12-08).
    - **Test:** `test_typing_in_every_menu_of_the_dropdown_searches_it` failed with `5 != 3`, and passes.
    - **Fix:** a `dropdown_menus()` helper keeps the menus named `KVE_MT_jobs`, also for the untranslated test;
      `test_add_opens_a_menu_of_the_maps_a_table_lacks_and_adds_the_one_picked` pins `SEARCH_ON_KEY_PRESS` on both Add
      menus.
    - **Also covered:** the other uses of `added(` count panels or draw the panel.
- [x] **BAK-55 · The test of bumps from a Displacement node still looks for the map `Normal`, and fails** · `plugin/kve_automation/jobs/collection_bake/tests/test_collection_bake.py:383` · confirmed · found 2026-12-08 by a reviewer (Sonnet)
  - **Defect.** `self.assertIn("Normal", self.baked_maps(...))`: `baked_maps` keys the material's images by the end of
    their names, which is now `Normal_GL`.
  - **Scenario.** The final check's Blender suite fails `test_bumps_made_with_a_displacement_node`.
  - **Fix.** `Normal_GL`, and every other test that reads a normal map by its old name, if any.
  - **Resolution: done** (2026-12-08).
    - **Test:** `test_bumps_made_with_a_displacement_node` failed with `'Normal' not found`, and passes.
    - **Fix:** it looks for `Normal_GL`.
    - **Also covered:** no other test reads a normal map by its old name.
- [x] **BAK-56 · Replace removes an earlier result's `_DX` image whoever uses it, and crashes when the result's material uses it** · `plugin/kve_automation/jobs/collection_bake/result.py:38-47` · confirmed · found 2026-12-08 by a reviewer (Sonnet)
  - **Defect.** The check of who uses an image runs on the images of the old result's material, then removes each one's
    `_DX` copy unchecked. When that material also has a node on `_DX`, both are in the set, and the second visited was
    already removed: `user_map` on a removed image raises `ReferenceError`, which is no `BakeError`.
  - **Scenario.** A copy of `Hero_baked` the user kept with its own material, whose Normal Map node uses `_DX`: Replace
    removes `_DX`, and the copy shows pink, though the README says copies keep their own textures. Or a node on `_DX`
    in the result's own material: the bake raises after the old result is half removed.
  - **Fix.** The same check of users on the `_DX` image before removing it, and no image removed twice.
  - **Resolution: done** (2026-12-08).
    - **Test:** `test_replace_keeps_a_directx_normal_map_that_a_copys_own_material_uses` failed with
      `'Hero_baked_Normal_DX' != 'Hero_baked_Normal_DX.001'`, the copy's node moved to the new map;
      `test_replace_when_the_results_own_material_uses_its_directx_normal_map` crashed Blender 5.3.0, exit 139, in
      `bpy_user_map` on the removed image, worse than the entry said. Both pass.
    - **Fix:** `result.py` decides every stale image before removing any: an image no material uses, and a `_DX` copy
      only when its OpenGL map is stale and no material uses the copy, in a set, so none is removed twice.
    - **Also covered:** the old result's materials, removed one by one from the slots, the same defect: BAK-65.
  - Questioned by BAK-67 (2026-12-08).
  - Note (2026-12-08): `test_replace_when_the_results_own_material_uses_its_directx_normal_map` fails without the
    fix only when the set of images visits `_GL` first, about half the runs: with `_DX` first, the old code removed
    it alone, and Blender clears `_GL`'s property pointing to it (Blender 5.3's `BKE_id_delete`, read by an
    analyst). `test_replace_keeps_a_directx_normal_map_that_a_copys_own_material_uses` guards the unchecked removal on
    every run. A test of a fixed order would need more scenery than it is worth (the forty-ninth round's log).

- [x] **BAK-91 · Detail Boost's poll keeps its list when another row's mesh changes, so the eyedropper refuses a mesh just freed, and empties the row · follows BAK-81, generation 2** · `plugin/kve_automation/jobs/collection_bake/settings.py:164-183, 193-206, 221-227` · confirmed · found 2026-12-08 by a reviewer (Sonnet)
  - **Defect.** The cache is forgotten by events (the handler, two settings' `update`, the table's operator), and the
    `mesh` field has no `update`: a row's mesh cleared with the field's X, reset, or set from Python forgets nothing.
  - **Scenario.** Rows A, Head, and B, Body. A's list opened, then B cleared with its X: Body is free, but the
    eyedropper on A's field refuses Body, from the old list, and empties A's row without a word.
  - **Fix.** `update=forget_listed` on the `mesh` field, or the cache keyed on the other rows' meshes, with a test that
    clears a row and asks the poll of another.
  - **Resolution: done** (2026-12-08).
    - **Test:** `test_a_detail_boost_rows_field_takes_a_mesh_that_another_row_let_go_of`: a row's mesh changed from
      Python, with no scene update, then the poll of another row; it failed on the old list, and passes.
    - **Fix:** `update=forget_listed` on the row's `mesh` field; in a window, the field's X and Backspace run it, and a
      Python assignment does (measured in Blender 5.3.0).
    - **Also covered:** every way a row's mesh changes goes through that field or the table's operator, which forgets
      too; a delete that empties a row changes the scene, so the handler forgets then.

- [x] **BAK-93 · Replace overwrites the user's own texture without storing it inside the .blend when its name differs from the bake's in capitals alone** · `plugin/kve_automation/jobs/collection_bake/files.py:140-153` · confirmed · found 2026-12-08 by a reviewer (Opus)
  - **Defect.** `keep_other_textures` compares paths letter for letter, where the Mac's disk tells no capitals from
    small letters (`bake.py`'s `check_settings` says so), so an image of the .blend that reads the same file under other
    capitals isn't packed before `os.replace` overwrites it.
  - **Scenario.** Suffix in File Names off, Replace, collection `Hero`, and a material of the user's reading
    `//baked_textures/hero_basecolor.png`: the bake writes over that file, and the user's texture is lost from the disk
    and from the .blend.
  - **Fix.** The same file found as the disk finds it, such as `os.path.samefile` for a file that exists, with a test.
  - **Resolution: done** (2026-12-08).
    - **Test:** `test_replace_keeps_inside_the_blend_an_image_that_reads_the_file_under_other_capitals` loads
      `hero_basecolor.png`, then bakes again with Replace and the suffix off: it failed with the image not packed, and
      passes. It asserts the disk tells no case, which the tests' temporary folder doesn't (APFS, measured).
    - **Fix:** `keep_other_textures` finds the file as the disk does, `os.path.samefile` against the target files that
      exist.
    - **Also covered:** no other path comparison in the plugin; Stop asks the disk with `os.path.exists`.

- [x] **PLG-29 · A click on the "Busy…" button while a job blocks Blender starts the job again once it ends** · `plugin/kve_automation/shared/run.py:51-65` · measured · found 2026-12-08 by a reviewer (Opus)
  - **Defect.** macOS keeps the clicks made while the job blocks Blender until Blender's next turn. `modal` resets
    `busy` in the job's own turn, so Blender draws the button enabled before that next turn. A mouse move among those
    clicks highlights the button, and the press after it runs the job again. Collection Bake's README says the button
    can't be pressed while it bakes (line 23).
  - **Scenario.** Measured on 2026-12-11 in Blender 5.3.0, in a window, by a runner's probe on a copy of HEAD: a
    scratch job deriving from `RunOperator` blocked Blender for 5 s. Two clicks posted into that Blender's own Cocoa
    queue during the block, each after a small move, started a second run once it ended, in both tries. Two clicks
    with no move started none. For a user, a click during a bake of minutes bakes it all again.
  - **Fix.** `modal` runs the job at the first timer's event, then keeps `busy` and the wait cursor, adds a timer of no
    time and goes on taking every other event. At that timer's event it ends as now. The probe measured this: the
    clicks reached `modal` before the second timer's event and it took them, one run; a later click still started a
    run. The same for a job that finishes, stops or fails, with a test through the click's stand-ins.
  - **Resolution: done** (2026-12-11).
    - **Test:** `test_a_click_made_while_the_job_runs_doesnt_run_it_again`, for a job that finishes, stops and fails:
      after the job's timer event, `modal` returns RUNNING_MODAL, takes a mouse move and a click, and the button stays
      "Busy…" with the wait cursor and one timer; the next timer's event returns the result or raises the error, then
      the button, the cursor and the timers are as before; each job ran once. At HEAD, the job's timer event returned
      FINISHED or CANCELLED, and the failing job raised at once. The first run button test and the Bake click test
      now send two timer events, and failed at HEAD the same way. The test of a stop or a failure is merged into it,
      with all its assertions.
    - **Fix:** `modal` runs the job at the first timer's event and keeps its result or error in `outcome`. It replaces
      the timer by a new one of no time and goes on taking every other event. At that timer's event, `cancel` ends
      the run, and `modal` returns the result or raises the error. `run.py`'s docstrings give the probe's measurement.
    - **Also covered:** Collection Bake's README, "can't be pressed", and README.md's Adding a job still hold.
      `tests/test_lint.py`'s `STAYS` counts the second timer.
    - **Decided by the developer:** the error is kept and raised a turn later, after the button comes back, so
      Blender still shows it; `BaseException` is caught, as the old `finally` covered it. Any timer event ends a wait,
      as before and as Blender's template does: `Event` doesn't say which timer sent it.
  - Questioned by BAK-103 (2026-12-11).
  - Questioned by TST-184 (2026-12-11).
  - Note (2026-12-11, TST-184): the failures at HEAD, before the fix, came from the tests with a stand-in `cancel`
    put in `Click` for that one run. On the code before the fix, the committed tests stop at `AttributeError` in
    `Click.__init__`, as `Click` reads the operator's `cancel`. HEAD, and the Scenario's copy of HEAD, meant efc2f24.

- [x] **BAK-107 · A node group's vector input of two floats, left unlinked, makes the bake fail with a Python error** · `plugin/kve_automation/jobs/collection_bake/materials.py:80, 139, 170` · measured · found 2026-12-11 by the developer (Opus)
  - **Defect.** `fit` takes a group input's default as it is, cut to three: `tuple(float(v) for v in value)[:3]`. A
    node group's vector input can hold two floats, with its `dimensions` at 2, so `fit` gives a colour of two floats.
    `connect` then sets `(*color, 1.0)`, three items, on a socket of four, and `as_number` takes `np.dot` of two floats
    with three weights.
  - **Scenario.** Measured on 2026-12-11 in Blender 5.3.0, without a window, by the developer's probe on
    `BakeTestCase`. A material's node group has a vector input of two floats, left unlinked. Inside the group it feeds
    Base Color: `ValueError: … sequences of dimension 0 should contain 4 items, not 3`, in `connect`. It feeds Roughness:
    `ValueError: shapes (2,) and (3,) not aligned`, in `as_number`. A four-float input is cut to three.
  - **Fix.** `fit` gives a group input's vector the value that Blender's own conversion gives it, as a colour or as a
    number, measured first for vectors of two, three and four floats. Every `Color` then holds three floats, and
    PLG-30's narrowing holds. A test bakes each case.
  - **Resolution: done** (2026-12-11).
    - **Test:** `test_a_node_groups_vector_of_two_floats_bakes_into_a_colour_as_blender_takes_it` failed with the
      `ValueError` of four items, and passes with Base Color (0.2, 0.6, 0.0, 1.0).
      `test_a_node_groups_vector_of_two_floats_bakes_into_a_number_as_blender_takes_it` failed with the `ValueError` of
      shapes, then with the brightness (BAK-108), and passes at 0.8 / 3.
    - **Fix:** `three()` gives every colour or vector value three floats, as Blender takes it into a colour: (x, y)
      gives (x, y, 0), and a fourth float goes. A dated comment beside it gives the measurement.
    - **Also covered:** the four other places that built colours (`scaled`, `mix`, Add Shader, `times`) build three
      floats through `rgb`.

- [x] **BAK-108 · A node group's vector input feeding a number input bakes as the vector's brightness, where Blender takes its average** · `plugin/kve_automation/jobs/collection_bake/materials.py:80, 151-155` · measured · found 2026-12-11 by the developer (Opus)
  - **Defect.** `value`'s branch for a group input turns an unlinked vector input into a colour, and `fit` turns that
    colour into a number for a number input with `as_number`: `np.dot` with the brightness weights. Blender takes the
    average of the vector's floats.
  - **Scenario.** Measured on 2026-12-11 in Blender 5.3.0, without a window, by an EMIT bake of a plane, read back. A
    group's vector input of (0.2, 0.6, 0.9), feeding an Emission's Strength, gave 0.5667, the average; an RGB node of
    the same values gave 0.5366, the brightness. A vector of two floats gave (x + y + 0) / 3, and one of four the
    average of its first three. So a material whose group feeds Roughness from such an input bakes 0.5366 where
    Blender renders 0.5667, without a warning.
  - **Fix.** The branch converts at that link as Blender does, from the outer socket's type to the inner one's: a
    vector into a number gives the average of its three floats, and a colour keeps its brightness. A dated comment
    gives the measurement. `test_a_vector_bakes_into_a_number_as_the_average_of_its_three_floats` fails today, with
    0.5366 against 0.5667.
  - **Resolution: done** (2026-12-11).
    - **Test:** `test_a_vector_bakes_into_a_number_as_the_average_of_its_three_floats`, a group's vector input of
      (0.2, 0.6, 0.9) feeding Roughness, failed with 0.5366 against 0.5667, and passes.
    - **Fix:** the group-input branch calls `fit` with `from_vector`, true when the outer socket is a vector: a vector
      into a number gives the average of its three floats, and a colour keeps its brightness. A dated comment gives
      the measurement.
    - **Also covered:** `value`'s other branches give a number input no vector constant: an input's own default, a
      Value node and an RGB node. Nested groups convert link by link, so only the last link counts.

## Low

- [x] **AGT-1 · The template's example entry wraps its title line, which the checks read only to its end** · `.claude/skills/project-code-review/TEMPLATE.md:113-114` · confirmed · found 2026-12-04 by two reviewers (Opus)
  - **Defect.** The first example's `<who> (<model>)` is on a second line. `tests/test_review.py` reads the title as
    one line.
  - **Scenario.** An entry written as the example shows fails the docs tests with "an entry without its date". A
    `follows X, generation N` wrapped to the second line is never read, so a missing "Questioned by" line passes.
  - **Fix.** The title on one line, and a sentence saying that it stays on one.
  - **Resolution: done** (2026-12-04).
    - **Test:** `test_the_templates_examples_keep_their_title_on_one_line` failed on the first example.
    - **Cause:** the example was wrapped, and the checks read one line.
    - **Fix:** the title is on one line. The template and the review skill's step 5 say it stays there.
    - **Also covered:** the second example was right.
- [x] **BAK-1 · `Any` where a narrower type is known, in functions the branch changes** · `collection_bake/collection_bake.py:800, 1020-1023, 1051, 1201, 1308, 2182` · confirmed · found 2026-12-04 by a reviewer (Opus)
  - **Defect.** `Shape.settings` is `dict[str, Any]` with five known keys. `cast(Any, mesh.materials).append(None)`
    needs no cast. The new attributes' `cast(Any, ...)` can be `FloatVectorAttribute` and `FloatAttribute`, and
    `draw`'s `self` is a `UIPopupMenu`. In the tests, values only stored or compared are `Any`: `SETTINGS`,
    `**options`, `**settings`, `**properties`, `fingerprint`, `crash`.
  - **Scenario.** mypy checks nothing through them. They hide no defect today.
  - **Fix.** The narrower types, where mypy accepts them without another cast.
  - **Resolution: done** (2026-12-04).
    - **Test:** mypy with `disallow_any_explicit` on for every file gave 59 errors in 3 files.
    - **Cause:** the rule exempted the Blender scripts.
    - **Fix:** widened by the user's rule of the day: "no explict Any should be allowed", and narrower types than `Any`
      or `object` where possible. `mypy.ini` refuses an explicit `Any` in every file, with no section per module and no
      mark left. Real types, a `TypedDict` and nine small Protocols replace them. `.claude/rules/python.md`, Typing,
      says it for every file.
    - **Also covered:** `object` narrowed in two places. The others are parsed JSON, or values wrong on purpose. mypy
      doesn't report an `Any` that comes in by itself, such as a custom property.
  - Questioned by BAK-4 (2026-12-04).
  - Questioned by TST-21 (2026-12-04).
- [x] **BAK-2 · Three settings have no explanation, though the rule and the README say each has one** · `collection_bake/collection_bake.py:34, 36, 79` · confirmed · found 2026-12-04 by a reviewer (Opus)
  - **Defect.** `BAKE_PADDING_TYPE`, `FILE_FORMAT` and `ROTATE_ISLANDS` have no comment.
    `.claude/rules/blender-scripts.md` and `collection_bake/README.md` say every setting is explained.
  - **Scenario.** Nothing tells a user what "ADJACENT_FACES" does, or when to choose it.
  - **Fix.** A short comment for each, in plain words, true of what Blender does with the value.
  - **Resolution: done** (2026-12-04).
    - **Test:** `test_padding_is_the_islands_own_colour_or_the_one_across_the_seam` and
      `test_islands_keep_their_angle_when_they_may_not_be_rotated` guard what the comments say. They passed at once, as
      only comments changed, and fail when the script ignores its setting.
    - **Cause:** the three settings had no comment.
    - **Fix:** a comment for each, from Blender's own descriptions and from what was measured.
    - **Also covered:** the other settings have theirs.
  - Questioned by BAK-3 (2026-12-04).
- [x] **TST-2 · `run_tests.py -- bake` runs the whole suite, as the test file's name counts as part of a test's name** · `run_tests.py:26` · confirmed · found 2026-12-04 by a reviewer (Opus)
  - **Defect.** The patterns are matched against `module.Class.method`, and the module is `test_collection_bake`.
  - **Scenario.** A developer working on a test with "bake" in its name runs `-- bake`, and all 81 tests run. The
    user's rule forbids that before the reviews have converged, and `blender-check` says only a missing word runs
    everything.
  - **Fix.** Match the words against the class and the method only, as the runner's docstring and README.md promise.
  - **Resolution: done** (2026-12-04).
    - **Test:** `tests/test_run_tests.py`, with a faked `bpy` and a small sample folder, failed with `bake: 3 != 1`.
    - **Cause:** the pattern matched the file's name too.
    - **Fix:** `find_tests` matches the words against the class and the test only. `bake` now picks 4 of the 83 tests.
    - **Also covered:** `blender-check` says that a word every name has, such as `test`, still runs everything.
  - Questioned by TST-16 (2026-12-04).
- [x] **AGT-3 · The rule for the scripts promises more than the script it calls the nearest example does** · `.claude/rules/blender-scripts.md:19-21` · confirmed · found 2026-12-04 by a reviewer (Opus)
  - **Defect.** It says a script that stops puts back the mode it changed and removes what it made.
    `collection_bake.py:2096` leaves Edit Mode and doesn't go back, and `check_files` makes the textures' folder before
    it looks for meshes.
  - **Scenario.** In Edit Mode with no collection clicked, the script stops and the user is in Object Mode. The script
    did so before this branch too, and the user asked for no change in what it does.
  - **Fix.** Narrow the sentence to what the script does. Going back to the old mode would be a change of its own.
  - **Resolution: done** (2026-12-04).
    - **Test:** none, as only instructions changed.
    - **Cause:** the sentence said more than the script does.
    - **Fix:** it says what the script does: it removes what it added to the `.blend`, the render settings are as they
      were, and it may leave the user in Object Mode and the textures' folder it made.
  - Questioned by AGT-25 (2026-12-05).
- [x] **TST-3 · A test's comment names an installer and an instruction this repository doesn't have** · `tests/test_large_reads.py:1268` · confirmed · found 2026-12-04 by a reviewer (Opus)
  - **Defect.** "a clone without the venv (AGENTS.md: install.py first)" came with the file. The user, 2026-12-04: "we
    dont have an installer".
  - **Scenario.** An agent whose clone has no `.venv` looks for a script and an instruction that don't exist.
  - **Fix.** Name README.md, Editor setup.
  - **Resolution: done** (2026-12-04).
    - **Test:** none, as only instructions changed.
    - **Cause:** the comment came with the file.
    - **Fix:** it names README.md, Editor setup.
- [x] **AGT-4 · The docs tests' command misses tests that read the docs, and nothing would show it** · `.claude/skills/blender-check/SKILL.md:44` · confirmed · found 2026-12-04 by two reviewers (Opus)
  - **Defect.** It names one test of `tests/test_large_reads.py`. Others there read AGENTS.md or the hook's docstring
    (lines 269, 393, 462, 479, 823, 858). The check in `tests/test_docs.py:225` asks only that the files named exist.
  - **Scenario.** Someone rewords AGENTS.md's "read it before anything else" and runs the docs tests as told. They
    pass, and the break shows only in the final check.
  - **Fix.** Name the whole file, and check that every test file that reads a doc is in the command.
  - **Resolution: done** (2026-12-04).
    - **Test:** `test_the_command_of_the_docs_tests_names_every_file_that_reads_a_doc` failed on the missing whole
      file.
    - **Cause:** the old check asked only that the files named exist.
    - **Fix:** the command names the whole file, and the test takes the files from what they import, so a new reader
      counts by itself.
  - Questioned by AGT-9 (2026-12-04).
  - Questioned by TST-62 (2026-12-05).
- [x] **TST-4 · The tests of a refactor can be the whole suite, which may not be started** · `AGENTS.md:41-42, 79-80` · confirmed · found 2026-12-04 by a reviewer (Opus)
  - **Defect.** "run the existing tests of the code it touches before and after" meets "Never start one before that".
    The same words are in `blender-check`, `python.md` and `developer.md`.
  - **Scenario.** A move in a function that every bake goes through touches all 81 tests. The developer breaks one rule
    or the other.
  - **Fix.** Say which wins: the whole suite is never started. The tests nearest the change are picked by name, and the
    final check runs the rest.
  - **Resolution: done** (2026-12-04).
    - **Test:** none, as only instructions changed.
    - **Cause:** two rules met that never met in the source.
    - **Fix:** "the existing tests nearest the change, by name", and the whole suite isn't started for a refactor
      either. The final check runs the rest.
    - **Also covered:** `blender-check`, `python.md`, `developer.md`.
- [x] **TST-5 · "The branch's last commit" names two different commits** · `AGENTS.md:90` · confirmed · found 2026-12-04 by a reviewer (Opus)
  - **Defect.** The final check runs on it (also DECISIONS.md and `blender-check`), and the `delegate` skill deletes
    PLAN.md in it after the final check.
  - **Scenario.** The suites pass on one commit, and the branch that is merged ends with another. By DECISIONS.md that
    is a branch merged without them.
  - **Fix.** The check runs on the last commit before the one that deletes PLAN.md and adds ROADMAP.md's rows, which
    needs only the docs tests.
  - **Resolution: done** (2026-12-04).
    - **Test:** none, as only instructions changed.
    - **Cause:** "the branch's last commit" was added in the move.
    - **Fix:** the check runs on the last commit before the one that deletes PLAN.md and adds ROADMAP.md's rows.
    - **Also covered:** DECISIONS.md, `blender-check`, `delegate`.
- [x] **AGT-5 · The runner is told to report before its run, which it can't** · `.claude/agents/runner.md:20` · confirmed · found 2026-12-04 by a reviewer (Opus)
  - **Defect.** "First report the commit it runs on": its report ends its run, and its SendMessage is for one question
    only.
  - **Scenario.** A runner that takes it literally ends without running the suites. Nothing says what to do when the
    tree isn't clean.
  - **Fix.** Note the commit and `git status --short` first, for the report, and list them there. A tree that isn't
    clean stops the check.
  - **Resolution: done** (2026-12-04).
    - **Test:** none, as only instructions changed.
    - **Cause:** the sentence asked for a report before the run.
    - **Fix:** the runner notes the commit and the tree's state, stops on a tree that isn't clean, and gives both in
      its report.
  - Questioned by AGT-16 (2026-12-04).
- [x] **AGT-6 · The process ID a hung Blender's sample needs isn't there the way the skill starts a long run** · `.claude/skills/blender-check/SKILL.md:132-134` · measured · found 2026-12-04 by a reviewer (Opus)
  - **Defect.** `$!` exists only after `cmd &` in the same shell, and a long run is started as a background task
    without it.
  - **Scenario.** A bake hangs, and the agent has no ID to sample and may not look one up by name. Probe: a background
    task running `"$BLENDER" ... & echo "pid $!"; wait $!` wrote the ID to its output file at once, and TaskStop ended
    that Blender too.
  - **Fix.** Give that form as the way to start a long run.
  - **Resolution: done** (2026-12-04).
    - **Test:** none, as only instructions changed. The form was measured by the probe, and the developer checked that
      it ends with the command's exit code in bash and zsh.
    - **Cause:** the ID was named for a form the skill didn't give.
    - **Fix:** the form `... & echo "pid $!"; wait $!` is the way to start a long run.
    - **Also covered:** `runner.md`, Long runs go in the background.
- [x] **AGT-7 · The crash file isn't always `blender.crash.txt`** · `.claude/skills/blender-check/SKILL.md:126-130` · measured · found 2026-12-04 by a reviewer (Opus)
  - **Defect.** With a `.blend` open, Blender names it after that file.
  - **Scenario.** Probe: a Blender with `x.blend` open, sent a segmentation fault, exited 139 and wrote `x.crash.txt`
    in its `TMPDIR`. An agent looking for `blender.crash.txt` finds nothing, or an older crash.
  - **Fix.** Say both names, and that the `Writing:` line gives the path.
  - **Resolution: done** (2026-12-04).
    - **Test:** none, as only instructions changed. The name was measured by the probe.
    - **Cause:** it was measured with no `.blend` open.
    - **Fix:** both names, and that the `Writing:` line gives the path.
- [x] **TST-6 · The key to the citations is wrong for two of them** · `AGENTS.md:7` · confirmed · found 2026-12-04 by a reviewer (Opus)
  - **Defect.** It says a date in November 2026 cites a decision made in `substance-designer-mcp`. The ones of
    2026-12-01 and 2026-12-02 were made there too.
  - **Scenario.** A reader takes those two for decisions made in this repository, and finds no record of them.
  - **Fix.** "with a date before 2026-12-04".
  - **Resolution: done** (2026-12-04).
    - **Test:** none, as only instructions changed.
    - **Cause:** two decisions of December were made in the other repository.
    - **Fix:** "with a date before 2026-12-04".
- [x] **TST-7 · Two parts of the user's rule on tests were lost in the move** · `AGENTS.md:82-93` · confirmed · found 2026-12-04 by a reviewer (Opus)
  - **Defect.** In the source, a branch of Markdown files alone has the docs tests as its final check (the user,
    2026-11-20), and an agent at work also runs the tests that read the source of the files it changes.
  - **Scenario.** A Markdown branch needs a Blender run that can't show anything. An edit of `.claude/settings.json`
    runs none of the tests that read it, so the break shows only in the final check.
  - **Fix.** Put both back, in AGENTS.md, DECISIONS.md and `blender-check`.
  - **Resolution: done** (2026-12-04).
    - **Test:** none, as only instructions changed.
    - **Cause:** both parts were lost in the move.
    - **Fix:** AGENTS.md, DECISIONS.md and `blender-check` have the final check of a Markdown branch. AGENTS.md and
      `blender-check` have the tooling tests that read a changed file.
  - Questioned by AGT-11 (2026-12-04).
- [x] **AGT-8 · The rule for Python claims more than its tests check** · `.claude/rules/python.md:34-36, 42-43` · confirmed · found 2026-12-04 by two reviewers (Opus)
  - **Defect.** It says `tests/test_lint.py` compares `ruff.toml`, `mypy.ini`, README.md and the rule. The test
    compares the first three with a 3.13 of its own, and never reads the rule. The rule also says that mypy refuses an
    `Any` in a type alias, and where the mark goes on a function. `ANY_PROBE` in `tests/test_types.py` lost those two
    cases in the move.
  - **Scenario.** An agent moving to a newer Python changes the four places it names, and the test fails. If it forgets
    the rule, nothing shows it.
  - **Fix.** Add the test to the list of what to change, have it read the rule, and put the two cases back in the
    probe.
  - **Resolution: done** (2026-12-04).
    - **Test:** `test_everything_is_for_the_python_of_blender` fails with the rule changed to another version, where
      the old one passed. The probe has its two cases back.
    - **Cause:** the test never read the rule, and the probe lost the cases.
    - **Fix:** the rule names the test among what to change, and the test reads the rule.
    - **Also covered:** the probe runs as a file of the tooling and as a Blender script.
      `test_no_file_has_settings_of_its_own` refuses a section per module in `mypy.ini`.
- [x] **TST-8 · Two checks know only today's script folder** · `tests/test_review.py:567`, `tests/test_docs.py:130` · confirmed · found 2026-12-04 by a reviewer (Opus)
  - **Defect.** The first holds the template's whole counter line. The second reads paths only under `collection_bake`
    and the tooling's folders.
  - **Scenario.** Someone adds a script as README.md says, with a new prefix in the template. The first check fails on
    correct work, and the second never reads a path in the new folder.
  - **Fix.** Compare the parsed counters, and take the folders from the repository's files.
  - **Resolution: done** (2026-12-04).
    - **Test:** with a fourth prefix in the template, the counter test failed before and passes now. The case
      `new_job/gone.py` failed before.
    - **Cause:** both checks held today's names.
    - **Fix:** the counters are parsed, and the folders come from the repository's files.
  - Questioned by TST-35 (2026-12-05).
- [x] **TST-9 · The path check fails on a ROADMAP.md item that names a file still to be made** · `tests/test_docs.py:121-133` · confirmed · found 2026-12-04 by a reviewer (Opus)
  - **Defect.** It reads ROADMAP.md as it reads the other docs.
  - **Scenario.** An approved item that says "add `tests/test_plugin.py`" fails the docs tests at once. A checked item
    that names a file moved later fails them too, though it may stay.
  - **Fix.** Leave ROADMAP.md out of the check on paths, and keep it in the one on skills.
  - **Resolution: done** (2026-12-04).
    - **Test:** the case "add `tests/test_plugin.py`" in ROADMAP.md failed before.
    - **Cause:** ROADMAP.md was read as the other docs are.
    - **Fix:** it is left out of the check on paths, and stays in the one on skills.
- [x] **TST-10 · The lookup says an entry never existed when it is in the last commit** · `scripts/review_lookup.py:71-80` · confirmed · found 2026-12-04 by a reviewer (Opus)
  - **Defect.** It reads the file, then the commit before the newest one that added or removed the entry. For an entry
    that was only added, that commit doesn't have it.
  - **Scenario.** REVIEW.md went missing, or a cleanup isn't committed yet. The script says the finding "never existed,
    or a squash lost it", while `git show HEAD:REVIEW.md` has it.
  - **Fix.** Read `HEAD:REVIEW.md` after the file, with a test that removes the file without committing.
  - **Resolution: done** (2026-12-04).
    - **Test:** `test_a_finding_only_the_last_commit_has_is_printed` failed with an empty output, for the entry removed
      and for the file gone.
    - **Cause:** the lookup read only the commit before the newest one.
    - **Fix:** it reads `HEAD:REVIEW.md` after the file.
    - **Also covered:** two sentences of `cleanup-review` that this made untrue.
- [x] **TST-11 · The guard of the user's rule on the whole suites sees much less than its name says** · `tests/test_docs.py:206-222` · confirmed · found 2026-12-04 by a reviewer (Opus)
  - **Defect.** It looks for six phrases in six files named by hand, and passes any sentence with "never" or "final
    check" in it. It doesn't look at commands.
  - **Scenario.** A bare `.venv/bin/python -m pytest -q`, or `run_tests.py` with no word after `--`, in a rule or a
    skill passes. So does anything in a new file.
  - **Fix.** Read every rule, skill and agent file but `blender-check` and `runner.md`, and refuse the commands that
    run a whole suite. Or narrow the name.
  - **Resolution: done** (2026-12-04).
    - **Test:** the cases for both commands failed before, and each command put into a rule fails the guard.
    - **Cause:** it looked for phrases in six files.
    - **Fix:** it reads every file of `.claude/` but `blender-check` and `runner.md`, and refuses `-m pytest` without a
      test file and `run_tests.py` without a word.
    - **Also covered:** not covered: a command in another form, and AGENTS.md, which has to speak of the suites.
  - Questioned by TST-17 (2026-12-04).
  - Questioned by TST-38 (2026-12-05).
- [x] **TST-12 · "Every pointer names a section its file has" holds only for AGENTS.md and DECISIONS.md** · `tests/test_docs.py:1, 111-118` · confirmed · found 2026-12-04 by a reviewer (Opus)
  - **Defect.** Most pointers here go into the skills and `reviewer.md`, and none of those is read. The source's
    comment said so and was lost.
  - **Scenario.** "While working" is renamed in `blender-check`, four pointers lead nowhere, and the docs tests pass.
  - **Fix.** Read the pointers into the skills and the agents' files too, if it stays small. Otherwise say what is
    covered.
  - **Resolution: done** (2026-12-04).
    - **Test:** with "While working" renamed, the old check passed, and the new one names the pointers it breaks.
    - **Cause:** only two files' sections were read.
    - **Fix:** the sections of every doc are read: the skills, the agents, the rules, the template, the READMEs.
  - Questioned by TST-19 (2026-12-04).
- [x] **TST-13 · Leftovers of the move: code without a use, and comments that are false here** · `tests/test_review.py:55-59, 205, 240, 381, 491-493, 510-517` · confirmed · found 2026-12-04 by a reviewer (Opus)
  - **Defect.** Unused: `needs_sh` and `_sh`, `TOOLING` (`tests/test_types.py:14`), `stdin` of `_ruff`
    (`tests/test_lint.py:14`), SIM105 in `ruff.toml:25`, `exclude` in `mypy.ini:8`. False here: the SRV prefix, "older
    paragraphs", "older entries" with `FINDER_FROM`, "an older file", a command this repository never had, the pointer
    on the models in `tests/test_agents.py:38`, "(AGENTS.md, Running the tests, points here.)" in
    `.claude/rules/blender-tests.md:9`, and "your copy may predate that" in `.claude/agents/reviewer.md:65`.
  - **Scenario.** A reader looks for what they speak of. The date condition of `FINDER_FROM` only excuses an entry
    whose date was mistyped.
  - **Fix.** Delete or correct each. With no older paragraphs, the header can be compared with the template whole.
  - **Resolution: done** (2026-12-04).
    - **Test:** none, as only code without a use and comments changed.
    - **Cause:** the move cut what they belonged to.
    - **Fix:** each is deleted or corrected. REVIEW.md's whole header is compared with the template's, and every entry
      names its finder, whatever its date.
    - **Also covered:** `SRV` is gone from the samples too.
- [x] **AGT-10 · The start of an interface check names two folders that nothing creates** · `.claude/skills/blender-check/SKILL.md:126-131` · measured · found 2026-12-04 by a reviewer (Opus)
  - **Defect.** The command sets `TMPDIR` and `BLENDER_USER_RESOURCES` to folders of the scratchpad, without making
    them.
  - **Scenario.** Probe, without a window: with `TMPDIR` missing, Blender used `/tmp`, so the run isn't kept apart.
    With it made, it used it. `BLENDER_USER_RESOURCES` was followed either way, so the user's settings are safe.
  - **Fix.** Make both folders in the command, and say that a missing `TMPDIR` is ignored. `--python-exit-code 1` ends
    the window when the script fails before its timer starts, if that holds with a window.
  - **Resolution: done** (2026-12-04).
    - **Test:** none, as only instructions changed. A Blender with a window, both folders made, whose script raised at
      once, ended by itself with exit code 1.
    - **Cause:** nothing made the two folders.
    - **Fix:** `mkdir -p` and `--python-exit-code 1` in the command, and that Blender ignores a `TMPDIR` that isn't
      there and uses `/tmp`.
  - Questioned by AGT-14 (2026-12-04).
- [x] **AGT-11 · The skill for fixing findings leaves out the tests that read a changed file · follows TST-7, generation 2** · `.claude/skills/address-review/SKILL.md:85-87` · confirmed · found 2026-12-04 by a reviewer (Opus)
  - **Defect.** "Only the tests added or modified for the group's findings" contradicts AGENTS.md and `blender-check`,
    which have them again since TST-7.
  - **Scenario.** A developer fixes a finding in `.claude/settings.json` and follows this step. The break in the hooks'
    tests shows only in the final check.
  - **Fix.** Name them there too, with the pointer to AGENTS.md.
  - **Resolution: done** (2026-12-04).
    - **Test:** none, as only instructions changed.
    - **Cause:** TST-7's fix didn't reach this skill.
    - **Fix:** the step names "the tooling tests that read a file you changed", with the pointer to AGENTS.md.
    - **Also covered:** "added or modified" searched for in every doc: AGENTS.md is right.
  - Questioned by AGT-22 (2026-12-05).
- [x] **AGT-12 · A review's probe may still not have a window** · `.claude/skills/project-code-review/SKILL.md:27-28, 53-58` · confirmed · found 2026-12-04 by a reviewer (Opus)
  - **Defect.** It says a probe runs without a window, and that what only a person at the window can do can't be
    verified. `.claude/agents/developer.md:115` says so too. The user allowed an agent a window to check an interface.
  - **Scenario.** In the plugin's branch, a reviewer suspects that the Bake button stays enabled. By this skill the
    suspicion can't be settled, and it goes to the user.
  - **Fix.** A probe of an interface has a window, as `blender-check`, Checking the interface, says. What only a person
    can do is what that check can't.
  - **Resolution: done** (2026-12-04).
    - **Test:** none, as only instructions changed.
    - **Cause:** the rule on a window came after these sentences.
    - **Fix:** a probe has no window, unless the suspicion is about an interface. What only a person can do is what a
      check of the interface can't.
    - **Also covered:** `developer.md`'s report. `runner.md`, AGENTS.md and `blender-check` were right.
- [x] **TST-14 · A sentence of the day stands inside a decision of an earlier one · follows AGT-2, generation 2** · `DECISIONS.md:48-49` · confirmed · found 2026-12-04 by a reviewer (Opus)
  - **Defect.** "A test that didn't run hasn't passed" was added by AGT-2's fix, before "The user's decision,
    2026-11-21".
  - **Scenario.** A later reader takes it for what the user decided then. The user was shown it, and approved it on
    2026-12-04 ("the decisions are ok").
  - **Fix.** Give it its own date.
  - **Resolution: done** (2026-12-04).
    - **Test:** none, as only instructions changed.
    - **Cause:** the sentence was added before an older date.
    - **Fix:** "A test that didn't run hasn't passed (the user, 2026-12-04)." The rest of the entry is as it was.
- [x] **TST-15 · The README's way to turn the hooks off leaves out what else it turns off** · `README.md:88-94` · confirmed · found 2026-12-04 by a reviewer (Opus)
  - **Defect.** `disableAllHooks` also turns off a custom status line, a custom `@` file suggestion and `/goal` (Claude
    Code's settings reference). Claude Code writes `.claude/settings.local.json` itself when a command is allowed for
    good.
  - **Scenario.** A user with a status line loses it in this folder without knowing why. Pasting the whole `{...}` into
    a file that exists makes it invalid.
  - **Fix.** Say what it turns off, that the line is added to the file if there is one, and the form for one session:
    `claude --settings '{"disableAllHooks": true}'`.
  - **Resolution: done** (2026-12-04).
    - **Test:** none, as only instructions changed.
    - **Cause:** the README named the hooks only.
    - **Fix:** it names the status line, the `@` file suggestion and `/goal`, how to add the line to a file that
      exists, and the form for one session.
  - Questioned by TST-18 (2026-12-04).
- [x] **BAK-3 · The comment on ADJACENT_FACES isn't true of the normal map · follows BAK-2, generation 2** · `collection_bake/collection_bake.py:34-36` · measured · found 2026-12-04 by a reviewer (Opus)
  - **Defect.** It says the padding across a seam gets the colours of the other side, and to try it when the seams
    show. Blender does that for other maps only.
  - **Scenario.** Probe: two faces with a seam between them. With "ADJACENT_FACES", the padding of BaseColor had the
    other face's colour, and that of Normal the island's own, as with "EXTEND", also with one island turned. A user who
    sees a seam in the normal map changes the setting, and nothing happens.
  - **Fix.** Say that the normal map always gets the island's own. The script stays as it is.
  - **Resolution: done** (2026-12-04).
    - **Test:** `test_padding_is_the_islands_own_colour_or_the_one_across_the_seam` checks the Normal map too, with
      normals that lean to opposite sides. It passed at once, as only a comment changed. The other face's colour is far
      outside its tolerance.
    - **Cause:** the first round measured a colour map only.
    - **Fix:** the comment says that the normal map gets the island's own with both.
- [x] **TST-16 · A test's full name, as the output prints it, no longer picks the test · follows TST-2, generation 2** · `run_tests.py:21` · confirmed · found 2026-12-04 by a reviewer (Opus)
  - **Defect.** The pattern needs a dot before the word, and the full name starts with the file's.
  - **Scenario.** The runner reruns a failed test by the name in brackets, `test_collection_bake.Uvs.test_x`. Nothing
    matches, and the exit code is 1, which `blender-check` reads as a failure.
  - **Fix.** Accept the exact full name too, with a case in the test.
  - **Resolution: done** (2026-12-04).
    - **Test:** the case `test_sample_bake.Uvs.test_padding` picked 0 tests, and picks 1 now. In Blender, the full name
      of a test ran that test alone.
    - **Cause:** the pattern needs a dot before the word.
    - **Fix:** `find_tests` also takes each word as an exact full name, and `blender-check` says so.
- [x] **TST-17 · The guard on whole suites refuses correct commands · follows TST-11, generation 2** · `tests/test_docs.py:255` · confirmed · found 2026-12-04 by a reviewer (Opus)
  - **Defect.** It reads line by line, and takes `<` for no word.
  - **Scenario.** A rule that says `-P run_tests.py -- <words>`, or `-m pytest -q tests/<file>`, or a command that the
    line's end wraps, fails the docs tests though it is right.
  - **Fix.** A looser pattern: a placeholder counts as a word or a file, and a command may go on over one line's end.
  - **Resolution: done** (2026-12-04).
    - **Test:** four cases failed: a placeholder and a wrapped line, for each command. A fifth holds that a bare `-m
      pytest -q`, followed by a line that names a test, is still refused.
    - **Cause:** the pattern read to the line's end and wanted a letter.
    - **Fix:** the space before a name may hold a line's end, and `<` starts a name.
- [x] **BAK-4 · A Protocol's docstring says it fits sockets it doesn't · follows BAK-1, generation 2** · `collection_bake/collection_bake.py:262-265` · confirmed · found 2026-12-04 by a reviewer (Opus)
  - **Defect.** `ValueSocket` says "Any socket but a shader's". A menu's or a string's value is a `str`, an image's a
    data-block or None, and a geometry socket has none.
  - **Scenario.** Someone calls `get_default` on a menu socket. mypy passes it as a number, and `fit()` raises. Today's
    callers reach only numbers, colours and vectors.
  - **Fix.** "A socket whose value is a number, a colour or a vector."
  - **Resolution: done** (2026-12-04).
    - **Test:** none, as only a docstring changed.
    - **Cause:** it named what it doesn't fit.
    - **Fix:** "A socket whose value is a number, a colour or a vector."
    - **Also covered:** the other Protocols' docstrings hold.
- [x] **AGT-13 · The search the skill gives for the tests that read the settings finds none · follows AGT-9, generation 3** · `.claude/skills/blender-check/SKILL.md:36-37` · confirmed · found 2026-12-04 by a reviewer (Opus)
  - **Defect.** AGT-9's fix moved the path of `.claude/settings.json` to `tests/hook_calls.py`, which `tests/test_*.py`
    doesn't match.
  - **Scenario.** An agent changes the settings and runs `grep -l settings.json tests/test_*.py` as told. It prints
    nothing, and the three tests that read the file run only in the final check.
  - **Fix.** Name the two files instead of the search, as generation 3 asks for the smaller claim.
  - **Resolution: done** (2026-12-04).
    - **Test:** none, as only a sentence changed. The search printed nothing and exited 1.
    - **Cause:** what both test files share moved to a module of its own.
    - **Fix:** the skill names `tests/test_large_reads.py` and `tests/test_hook_docs.py`.
    - **Also covered:** the same search finds the tests of the hooks, `run_tests.py`, `review_lookup.py`, `mypy.ini`
      and `ruff.toml`.
- [x] **TST-18 · The steps for a settings file that exists can leave it invalid · follows TST-15, generation 2** · `README.md:88-90, 97` · confirmed · found 2026-12-04 by a reviewer (Opus)
  - **Defect.** They say to add the part between the braces and a comma, not where, and to "Delete it" to undo.
  - **Scenario.** Someone adds the line after the file's last brace, or deletes the file with the commands they had
    allowed, or leaves the comma behind.
  - **Fix.** Say where the line goes, and to delete what was added, its comma too.
  - **Resolution: done** (2026-12-04).
    - **Test:** none, as only sentences changed.
    - **Cause:** the steps were written for a new file.
    - **Fix:** the line goes right after the file's first `{`, with its comma, and that is what is deleted to undo it.
- [x] **AGT-14 · The crash section doesn't say that the `TMPDIR` folder must exist · follows AGT-10, generation 2** · `.claude/skills/blender-check/SKILL.md:170-171` · confirmed · found 2026-12-04 by a reviewer (Opus)
  - **Defect.** AGT-10's fix said it for the check of an interface only.
  - **Scenario.** Two probes run with folders that nobody made. Blender ignores both and uses `/tmp`, and the second
    crash overwrites the file of the first.
  - **Fix.** "a folder that exists".
  - **Resolution: done** (2026-12-04).
    - **Test:** none, as only a sentence changed.
    - **Cause:** the other place with the same pattern was missed.
    - **Fix:** the sentence says that the folder exists.
    - **Also covered:** no other `TMPDIR` in the docs.
- [x] **TST-19 · The pointer finder's docstring says only two forms aren't read · follows TST-12, generation 2** · `tests/doc_pointers.py:12-13` · confirmed · found 2026-12-04 by a reviewer (Opus)
  - **Defect.** Others are in use: the section before its file, and "that skill, Checking the interface".
  - **Scenario.** A section is renamed, the failures are followed until the test passes, and three pointers still lead
    nowhere.
  - **Fix.** "Other forms aren't read, such as ...", with no new parsing.
  - **Resolution: done** (2026-12-04).
    - **Test:** none, as only a docstring changed.
    - **Cause:** it listed the forms known then as all there are.
    - **Fix:** it gives them as examples.
- [x] **AGT-15 · The developer is told to add a finding prefix to REVIEW.md, which it may not write** · `.claude/agents/developer.md:56-57` · confirmed · found 2026-12-04 by a reviewer (Opus)
  - **Defect.** The triage of a new script names "a finding prefix (REVIEW.md and its template)" among the developer's
    docs. The same file says that it never writes REVIEW.md.
  - **Scenario.** A step adds the plugin's second job. The developer adds the prefix to the template only, and the docs
    tests that compare the two headers fail.
  - **Fix.** The developer names the prefix, and the lead adds it to both.
  - **Resolution: done** (2026-12-04).
    - **Test:** none, as only instructions changed.
    - **Cause:** the triage was written for a person adding a script.
    - **Fix:** "the finding prefix it needs, which the lead adds to REVIEW.md and its template".
    - **Also covered:** no other place has a subagent write REVIEW.md, PLAN.md, ROADMAP.md or a decision.
- [x] **AGT-16 · PLAN.md may stay uncommitted, and then the runner refuses the final check · follows AGT-5, generation 2** · `.claude/agents/runner.md:21-22`, `.claude/skills/delegate/SKILL.md:36` · confirmed · found 2026-12-04 by a reviewer (Opus)
  - **Defect.** The `delegate` skill says that PLAN.md "may" be committed. Since AGT-5's fix, the runner runs nothing
    when `git status --short` prints anything.
  - **Scenario.** The user asks for the final check, the runner sees `?? PLAN.md`, and its turn is lost.
  - **Fix.** PLAN.md is committed on the branch. The review skill takes a step's approved text from its first commit
    anyway.
  - **Resolution: done** (2026-12-04).
    - **Test:** none, as only instructions changed.
    - **Cause:** the two rules met with AGT-5's fix.
    - **Fix:** "It is committed on the branch, as the final check wants a clean tree".
  - Questioned by TST-26 (2026-12-05).
- [x] **AGT-17 · The user's memory index reaches an agent as the session last loaded it, and no rule says so** · `.claude/skills/delegate/SKILL.md:142-145` · confirmed · found 2026-12-04 by a reviewer (Opus)
  - **Defect.** The skill says it of AGENTS.md only.
  - **Scenario.** Seen in this round: the reviewer's index had one line, and the file two, the second saved hours
    before. An agent started after the user stated a preference doesn't see it.
  - **Fix.** Say it of both, and put what is new in the brief.
  - **Resolution: done** (2026-12-04).
    - **Test:** none, as only instructions changed.
    - **Cause:** only AGENTS.md had been measured.
    - **Fix:** the sentence names `MEMORY.md` too, and saving a memory puts it in the next briefs.
  - Questioned by AGT-23 (2026-12-05).
- [x] **TST-20 · The check on placeholders refuses HTML that GitHub shows** · `tests/docs_text.py:20-24, 71-75` · confirmed · found 2026-12-04 by a reviewer (Opus)
  - **Defect.** Its reason is a tag GitHub doesn't know, such as a bare `<date>`. It took any tag.
  - **Scenario.** The plugin's README says `press <kbd>N</kbd>` or shows a picture with `<img>`, and the docs tests
    fail. The backticks they ask for would show the tag as text.
  - **Fix.** Leave out the tags that docs use and GitHub shows.
  - **Resolution: done** (2026-12-04).
    - **Test:** `test_a_tag_github_shows_is_no_placeholder` failed for `<kbd>` with `<br>`, and for `<img>`.
    - **Cause:** the check had no list of known tags.
    - **Fix:** `SHOWN_TAGS` in `docs_text.py`. A bare `<date>` is still refused.
  - Questioned by TST-25 (2026-12-04).
  - Questioned by TST-40 (2026-12-05).
- [x] **TST-21 · `object` where the few types are known, in the hook tests' helpers · follows BAK-1, generation 2** · `tests/hook_calls.py:80-81`, `tests/notebook_files.py:22, 31` · confirmed · found 2026-12-04 by a reviewer (Opus)
  - **Defect.** The comments beside them name the types themselves.
  - **Scenario.** A test that passes a list as `offset` by mistake passes mypy. The user's rule asks for the narrower
    type.
  - **Fix.** Unions of the types the tests pass.
  - **Resolution: done** (2026-12-04).
    - **Test:** mypy passes with the narrower types, and the tests that use them pass.
    - **Cause:** BAK-1's fix took them for values that are wrong on purpose, whose type is known all the same.
    - **Fix:** `int | float | str | None`, `str | list[str] | int` and `dict[str, str]`.
    - **Also covered:** the other `object`s of the tooling are parsed JSON, the hook's input, or a value only printed.
- [x] **TST-22 · Nothing guards mypy's setting against taking in Claude Code's worktrees** · `tests/test_types.py:40-46` · confirmed · found 2026-12-04 by a reviewer (Opus)
  - **Defect.** `mypy.ini` says why it names `.claude/hooks` and not all of `.claude`. The source's test held that, and
    the move lost the line.
  - **Scenario.** A skill brings a Python file, and the shortest fix of the failing test is `files = ., .claude`. The
    next worktree then stops mypy on duplicate modules.
  - **Fix.** The assertion comes back.
  - **Resolution: done** (2026-12-04).
    - **Test:** `test_mypy_reaches_the_python_files_in_hidden_folders` fails with `files = ., .claude`, where it
      passed.
    - **Cause:** the line was dropped in the move.
    - **Fix:** it is back.
- [x] **BAK-8 · Two warnings on shape keys name the clone instead of the user's object** · `collection_bake/collection_bake.py` (`apply_modifiers`) · measured · found 2026-12-04 by the developer (Opus)
  - **Defect.** they use the clone's `ob.name`. The same on `main`.
  - **Scenario.** `Shape key "Smile" of "LostA.001" was lost`, where the object is called `LostA`. The user looks for
    an object they don't have.
  - **Fix.** the original's name, in every warning about a clone.
  - **Resolution: done** (2026-12-04).
    - **Test:** `test_warnings_name_the_material_as_the_user_does` failed with `Mine.001`, and
      `test_shape_keys_survive_modifiers` asks for the user's name and failed with `Face.001`.
    - **Cause:** five messages used a clone's name: two on shape keys, three on materials in `adapt_material`.
    - **Fix:** both functions get the original's name.
    - **Also covered:** every message that names an object or a material was listed. The others use the original.
- [x] **TST-23 · The rule on PLAN.md has a new one written for a branch whose last commit deleted it** · `AGENTS.md:61-63` · confirmed · found 2026-12-04 by a reviewer (Opus)
  - **Defect.** "On a branch without one, write it first."
  - **Scenario.** The final check passed, the last commit deleted PLAN.md, and the merge waits. A new session is told
    to write a plan for finished work, which would then enter `main`.
  - **Fix.** Leave out the branch whose last commit deleted it.
  - **Resolution: done** (2026-12-04).
    - **Test:** none, as only instructions changed.
    - **Cause:** the rule was written for a branch's start.
    - **Fix:** "unless its last commit deleted it: then only the merge is left".
  - Questioned by TST-46 (2026-12-05).
- [x] **AGT-18 · Two skills still describe work without a PLAN.md** · `.claude/skills/cleanup-review/SKILL.md:27-28, 57`, `.claude/skills/address-review/SKILL.md:27-33` · confirmed · found 2026-12-04 by a reviewer (Opus)
  - **Defect.** A cleanup's branch holds "only the cleanup", and its commit only REVIEW.md. Findings fixed outside the
    loop have their plan in the chat.
  - **Scenario.** The user asks for a cleanup on a branch, and the lead has to break one rule or the other.
  - **Fix.** Both name PLAN.md.
  - **Resolution: done** (2026-12-04).
    - **Test:** none, as only instructions changed.
    - **Cause:** every branch has a PLAN.md only since the user said so that day.
    - **Fix:** a cleanup's branch holds its PLAN.md too, and its commit may update it. The plan shown for single
      findings is written there.
- [x] **AGT-19 · The `delegate` skill has the user told that the reviews converged before the last findings are addressed** · `.claude/skills/delegate/SKILL.md:42-45` · confirmed · found 2026-12-04 by a reviewer (Opus)
  - **Defect.** "The user hears that the reviews converged then", when a round finds only a few Low ones. The user had
    said: "and that they are all addressed".
  - **Scenario.** The lead reports convergence with 4 findings open, and the user asks for the final check.
  - **Fix.** Say it once they are addressed, in every place.
  - **Resolution: done** (2026-12-04).
    - **Test:** none, as only instructions changed.
    - **Cause:** the user's rule reached the review skill only.
    - **Fix:** "once those last findings are addressed too".
    - **Also covered:** `delegate`, The merge; the review skill's step 8; `address-review`; README.md.
- [x] **AGT-20 · A finding above Low that turns up while the last few are fixed doesn't stop convergence** · `.claude/skills/project-code-review/SKILL.md:195-198` · confirmed · found 2026-12-04 by a reviewer (Opus)
  - **Defect.** It belongs to no round, and no review reads its fix.
  - **Scenario.** It happened here: BAK-5's fix turned up BAK-6, and that one BAK-7.
  - **Fix.** It counts as the round's.
  - **Resolution: done** (2026-12-04).
    - **Test:** none, as only instructions changed.
    - **Cause:** the rule speaks of a round's findings.
    - **Fix:** such a finding counts as the round's, so the rounds on the fixes run again, then one of the entire
      branch.
  - Note (2026-12-07): the review process aligned with `substance-designer-mcp`'s main, at the user's word, brought back
    that repository's text over this fix, which no longer stands.
- [x] **TST-24 · ROADMAP.md says that no allowed way declares a plugin's settings** · `ROADMAP.md:41-42` · confirmed · found 2026-12-04 by a reviewer (Opus)
  - **Defect.** The lead had written it without looking for one.
  - **Scenario.** The plugin's planner designs around Blender's usual form, or asks for a looser rule.
  - **Fix.** Give the way that works.
  - **Resolution: done** (2026-12-04).
    - **Test:** the lead ran it: with the plain type under `if TYPE_CHECKING:` and Blender's form under `else:`, mypy
      passed and Blender gave the value.
    - **Cause:** only the plain form had been tried.
    - **Fix:** the item gives that form.
- [x] **TST-25 · Pictures and links written as HTML are read by no link check · follows TST-20, generation 2** · `tests/docs_text.py:27`, `tests/test_docs.py:233-238` · confirmed · found 2026-12-04 by a reviewer (Opus)
  - **Defect.** TST-20's fix lets `<img>` and `<a>` in, and the check on links reads Markdown ones only.
  - **Scenario.** A picture of the plugin's README is renamed. GitHub shows a broken one, and the docs tests pass.
  - **Fix.** Read `src` and `href` too.
  - **Resolution: done** (2026-12-04).
    - **Test:** `test_a_link_leads_to_a_file_only_as_on_github` with both forms: 4 cases failed.
    - **Cause:** no doc could have such a tag before.
    - **Fix:** `_dead_links` reads them.
- [x] **TST-26 · Nothing says to commit before the final check, so the runner refuses what the lead edited after the reviews converged · follows AGT-16, generation 3** · `AGENTS.md:9-11`, `.claude/skills/delegate/SKILL.md:105-110`, `.claude/agents/runner.md:21-22` · confirmed · found 2026-12-05 by two reviewers (Sonnet)
  - **Defect.** The runner stops when `git status --short` prints anything. AGT-16's fix had PLAN.md committed. The
    lead still commits only "as often as it sees fit ... and before each review", and the loop has it edit
    DECISIONS.md, ROADMAP.md and PLAN.md after the reviews converge, before the final check.
  - **Scenario.** The user says "final check" while ROADMAP.md holds an approved row not yet committed. The runner sees
    ` M ROADMAP.md`, refuses, and the turn is lost.
  - **Fix.** Generation 3, so no new check: AGENTS.md's sentence on when the lead commits adds "and before the final
    check".
  - **Resolution: done** (2026-12-05).
    - **Test:** none of its own, as a fix of instructions alone (the user, 2026-12-05); the docs tests ran on it.
    - **Fix:** AGENTS.md's sentence on when the lead commits adds "and before the final check". The runner's clean
      tree and `delegate`'s "the final check wants a clean tree" agree with it.
- [x] **AGT-22 · Three lists of the tests to run while working leave out the tooling tests that read a changed file · follows AGT-11, generation 3** · `.claude/skills/delegate/SKILL.md:121-124`, `.claude/agents/developer.md:89-90`, `.claude/rules/python.md:20-22` · confirmed · found 2026-12-05 by a reviewer (Sonnet)
  - **Defect.** AGT-11 fixed the list in `address-review` only. The brief's criteria in `delegate`, the developer's
    "Before reporting done" and `python.md`'s "After editing" each copy the list, and none names the tooling tests that
    read a changed file, which AGENTS.md, Running the tests, While working, names.
  - **Scenario.** A brief for a change of `.claude/settings.json` copies `delegate`'s criteria. The hook tests that read
    that file aren't run, and a break shows only in the final check, the case TST-7 described.
  - **Fix.** Generation 3, so narrow: each list becomes a pointer to AGENTS.md, Running the tests, While working.
  - **Resolution: done** (2026-12-05).
    - **Test:** none of its own, as a fix of instructions alone (the user, 2026-12-05); the docs tests ran on it.
    - **Fix:** each of the three lists is narrowed to a pointer to the tests AGENTS.md, Running the tests, lists
      under While working: `delegate`'s acceptance criteria, `developer.md`'s Before reporting done and
      `python.md`'s After editing.
  - Questioned by AGT-37 (2026-12-05).
- [x] **AGT-23 · A resumed agent keeps the rules, skills and DECISIONS.md it loaded before they were edited, and nothing says to tell it · follows AGT-17, generation 2** · `.claude/skills/delegate/SKILL.md:144-148` · confirmed · found 2026-12-05 by a reviewer (Sonnet)
  - **Defect.** How changes reach the agents covers agent files, preloaded skills, AGENTS.md and MEMORY.md. AGENTS.md
    says a rule loads once per agent, and `delegate` resumes the same developer for a round of fixes. A rule, a skill
    or DECISIONS.md edited between its rounds stays old in its context.
  - **Scenario.** The user's answers are written into `python.md` and DECISIONS.md mid-branch. The resumed developer
    follows the old texts in its next round.
  - **Fix.** One sentence: the message that resumes an agent names what changed in the rules, the skills and
    DECISIONS.md since its last report.
  - **Resolution: done** (2026-12-05).
    - **Test:** none of its own, as a fix of instructions alone (the user, 2026-12-05); the docs tests ran on it.
    - **Fix:** `delegate`, How changes reach the agents, says the message that resumes an agent names what changed
      in the rules, the skills and DECISIONS.md since its last report.
- [x] **AGT-24 · The cleanup's last check compares the removed IDs with HEAD, which passes on a branch whose findings never reached main** · `.claude/skills/cleanup-review/SKILL.md:25-28, 55-56` · confirmed · found 2026-12-05 by a reviewer (Sonnet)
  - **Defect.** Step 1 says every finding must be on main, and gives only `git status --short REVIEW.md`, which checks
    that the file is committed. Branches are squashed, so "already merged" has no command. Step 7 checks the removed
    IDs against `git show HEAD:REVIEW.md`.
  - **Scenario.** A cleanup on a branch that added findings passes steps 1 and 7. The squash then loses every removed
    finding, which the skill exists to prevent.
  - **Fix.** Step 7 also checks the removed IDs against `git show main:REVIEW.md`.
  - **Resolution: done** (2026-12-05).
    - **Test:** none of its own, as a fix of instructions alone (the user, 2026-12-05); the docs tests ran on it.
    - **Fix:** `cleanup-review`'s step 7 also checks every removed ID against `git show main:REVIEW.md`, and says
      why.
- [x] **AGT-25 · The rule for scripts says the imports come below the marker and the originals stay as they were, and its example script does neither · follows AGT-3, generation 2** · `.claude/rules/blender-scripts.md:15-20` · confirmed · found 2026-12-05 by a reviewer (Sonnet)
  - **Defect.** `collection_bake.py` imports `Literal` above "Nothing to change below this line", for its typed
    settings. With `HIDE_ORIGINALS`, on by default, it hides the original collection in the viewport and the render.
    AGT-3 narrowed only the sentence on stops.
  - **Scenario.** A new script written to the rule has no `Literal` for its settings, or a reviewer reports the
    example script against the rule.
  - **Fix.** Narrow both sentences: the imports the settings' types need come above the marker, and a script may hide
    the originals when a setting says so.
  - **Resolution: done** (2026-12-05).
    - **Test:** none of its own, as a fix of instructions alone (the user, 2026-12-05); the docs tests ran on it.
    - **Fix:** `blender-scripts.md` says the imports the settings' types need, such as `Literal`, come above the
      marker, and the script may hide the originals when a setting says so, as `HIDE_ORIGINALS` does. Checked
      against `collection_bake.py`.
- [x] **AGT-26 · The memory folder's name is derived wrongly for a path with a space or a dot** · `.claude/agents/analyst.md:39-41`, `.claude/agents/developer.md:32-35`, `.claude/agents/reviewer.md:45-47` · confirmed · found 2026-12-05 by a reviewer (Sonnet)
  - **Defect.** The three files say the slug is the repository's path "with each `/` and `_` turned into `-`". Claude
    Code turns every character but a letter or a digit into `-`: `~/.claude/projects` has
    `-Users-catalinenache-Library-Application-Support-...`.
  - **Scenario.** A clone in a folder with a space or a dot in its path. The agent looks for a folder that doesn't
    exist, reads none of the user's memory, and gets no error.
  - **Fix.** "each character that isn't a letter or a digit turned into `-`".
  - **Resolution: done** (2026-12-05).
    - **Test:** none of its own, as a fix of instructions alone (the user, 2026-12-05); the docs tests ran on it.
    - **Fix:** the three agent files say "each character that isn't a letter or a digit turned into `-`". No other
      place derives the slug.
- [x] **AGT-27 · No test holds the rule that every setting of the script is in the tests' SETTINGS** · `.claude/rules/blender-tests.md:21-22` · confirmed · found 2026-12-05 by a reviewer (Sonnet)
  - **Defect.** `BakeTestCase.load` checks that each key of `SETTINGS` is a setting of the script, not the other way.
  - **Scenario.** A setting added to the script and not to `SETTINGS` runs every test with the value typed at the top
    of the script, which the rule exists to prevent, and nothing fails.
  - **Fix.** One test: every setting above the marker is a key of `SETTINGS`, but `OUTPUT_FOLDER`, which each test
    sets.
  - **Resolution: done** (2026-12-05).
    - **Test:** `Settings.test_the_tests_set_every_setting_of_the_script` in `collection_bake/tests/test_collection_bake.py`.
      It failed with `HIDE_ORIGINALS` taken out of `SETTINGS`.
    - **Cause:** `BakeTestCase.load` checked one direction only.
    - **Fix:** the test reads the settings above the marker with `ast`, and asks for `SETTINGS` and `OUTPUT_FOLDER`.
    - **Also covered:** the script's 32 settings and `SETTINGS` agree today.
- [x] **AGT-28 · The Bash refusal leaves `2>&1` and `2>/dev/null` unsized, and the docstring gives only a reason that doesn't hold for them** · `.claude/hooks/command_lines.py:120-121`, `.claude/hooks/large_reads.py:127-129` · confirmed · found 2026-12-05 by a reviewer (Sonnet)
  - **Defect.** `commands()` returns None on any operator token but `;`, `&&` and `||`, so a stderr redirection makes the
    line unsized. The docstring lists "a redirection" with `cat big | grep x`, which "doesn't put the file into the
    context". A stderr redirection does put it there. `_only_reads` already strips these redirections, `_printed`
    doesn't.
  - **Scenario.** The lead runs `cat REVIEW.md 2>&1`, 71 KB, and isn't refused. `bashOutputMaxChars` then saves the
    output to a file and shows 2 KB of it, so the cost is a call.
  - **Fix.** `_printed` sizes the command with the stderr redirections stripped, as `_only_reads` does, and the
    `2>/dev/null` case moves to the sized ones. It waits for the user's answer on whether the Bash refusal stays.
  - Note (2026-12-05): the user chose to drop the Bash refusal, and to have the note after a Bash command also come for
    an output saved to a file. AGT-28 closes with the refusal.
  - **Resolution: done** (2026-12-05).
    - **Test:** none of its own, as the code is gone. Its case, `cat big.py 2>/dev/null`, left with
      `test_a_command_it_cant_size_passes`.
    - **Cause:** `command_lines.commands()` gave up on every operator but `;`, `&&` and `||`, so a stderr redirection
      left the line unsized.
    - **Fix:** the Bash refusal and `command_lines.py` are gone, as the user decided. The note after a Bash command
      now comes for an output Claude Code saved to a file too (`test_a_saved_bash_output_gets_the_note_with_its_size`,
      which failed with `None` before the change), so a large output gets the hint whatever its form, `2>&1` included.
    - **Also covered:** `_only_reads` still strips the discarded redirections before it splits a command, now with
      `_commands()` in `large_reads.py`. Its tests with `2>/dev/null` and `2>&1` pass.
  - Questioned by AGT-33 (2026-12-05).
- [x] **AGT-29 · The hook's docstring and tests describe Read and PyCharm's read_file as they were, not as their schemas are now** · `.claude/hooks/large_reads.py:17-18, 31-37, 184-187`, `tests/test_large_reads.py:194-197, 395-402` · confirmed · found 2026-12-05 by a reviewer (Sonnet)
  - **Defect.** In this session, Read's schema reads "up to 2000 lines by default", takes `allow_large`, and refuses a
    `limit` below 1 and an `offset` below 0. The docstring says Read returns the whole file without a range, and the
    tests size a `limit` of 0 or -1 and an `offset` of -3. PyCharm's `read_file` no longer takes `projectPath`, which
    the docstring names and three tests pass.
  - **Scenario.** A maintainer trusts the "measured" sentences, or keeps test cases that no call can reach.
  - **Fix.** Date or narrow the sentences, and remove the cases the schemas refuse. Settled from the two tools' schemas
    in the lead's session, not by a call.
  - **Resolution: done** (2026-12-05).
    - **Test:** the cases no call can reach left `test_a_range_is_sized_by_the_lines_read_returns` (`offset` -3,
      `limit` 0 and -1), and its boundary is kept with `offset` 108 and 109. A read with `allow_large` is still
      refused. `projectPath` left three tests.
    - **Cause:** the docstring and the tests were written against the schemas of November.
    - **Fix:** the docstring dates what was measured and what the schemas say now, and `read_refusal` no longer
      reads `projectPath`. The lead measured that Read still reads to the end without a `limit`: 2,012 lines from
      `offset` 90 of a 2,100-line file. The docstring says so.
    - **Also covered:** Read's schema asking for an absolute path, dated the same way. `read_file`'s tests out of range
      stay, as its schema has no minimum.
  - Questioned by TST-74 (2026-12-06).
- [x] **AGT-30 · Four claims of the hook's docstring have no test** · `.claude/hooks/large_reads.py:36-37, 52-59, 153-157` · confirmed · found 2026-12-05 by a reviewer (Sonnet)
  - **Defect.**
    - Unicode's line separator, VT, FF and NEL break no line of a notebook. No test notebook holds them.
    - An empty list of cells, no list of cells and a cell of another kind pass. Only invalid JSON and a source that
      isn't text are tested.
    - Read doesn't expand `~user/x`. Only `~/` is tested.
    - The members of `READERS` and `GIT_READS`. The tests use seven of them.
  - **Scenario.** `_notebook` moves to `.splitlines()`, or a reader drops out of the set, and every test passes.
  - **Fix.** One case each in the existing tests, or narrower sentences, the lists pointing at the constants.
  - **Resolution: done** (2026-12-05).
    - **Test:** one case each, each seen failing under its scenario's change: the four separators in a notebook cell
      (under `.splitlines()`), a notebook of format 3 and a cell of another type (sized as plain text), `~root/big.py`
      (`_home` expanding every `~`), and two Bash commands that hold every member of `READERS` and `GIT_READS`
      (`jq` or `blame` dropped).
    - **Cause:** the docstring stated them, and no test held them.
    - **Fix:** the cases, in the existing tests.
    - **Also covered:** a command with a newline, which the docstring says doesn't count as a read: `ls\nrm x` in
      `OTHER_CALLS`.
- [x] **AGT-31 · The skill shows the "Questioned by" line without the bullet the test requires** · `.claude/skills/project-code-review/SKILL.md:143-145` · confirmed · found 2026-12-05 by two reviewers (Sonnet)
  - **Defect.** Step 2 gives the line as `Questioned by <new ID> (<date>)`. `_unquestioned` in `tests/test_review.py`
    requires an indented list item, `^\s+- Questioned by`. TEMPLATE.md shows neither the line nor a note.
  - **Scenario.** The lead writes the line as step 2 shows it, and
    `test_every_entry_a_follow_up_questions_says_so` fails as if the line were missing.
  - **Fix.** Step 2 and the Follow-up chains section show both lines as list items under the entry, and TEMPLATE.md's
    resolved example has one.
  - **Resolution: done** (2026-12-05).
    - **Test:** none of its own, as a fix of instructions alone (the user, 2026-12-05); the docs tests ran on it.
    - **Fix:** step 2 and Follow-up chains show both lines as list items indented under the entry, and TEMPLATE.md's
      resolved example has a "Questioned by" line.
- [x] **AGT-32 · The log entry's template has no place for what the skill requires in it** · `.claude/skills/project-code-review/TEMPLATE.md:91-105`, `.claude/skills/project-code-review/SKILL.md` (step 6) · confirmed · found 2026-12-05 by two reviewers (Sonnet)
  - **Defect.** The skill puts in the log the findings a decision dropped, the longest chain still growing, the notes on
    leftovers and the reviewers' Unspecified items. The template has a line for none of them. Step 6's list leaves out
    **Not verified**, which the template has.
  - **Scenario.** Each round names these lines its own way, and the next lead can't tell whether they are required.
  - **Fix.** The template's entry gets an optional line for each, and step 6's list names **Not verified**.
  - Note (2026-12-05): the Unspecified items no longer go in the log (AGENTS.md, Every branch has a PLAN.md). The
    rest stands.
  - **Resolution: done** (2026-12-05).
    - **Test:** none of its own, as a fix of instructions alone (the user, 2026-12-05); the docs tests ran on it.
    - **Fix:** TEMPLATE.md's log entry has optional lines for the findings a decision dropped, the longest chain and
      the notes, and step 6 names Not verified. The Unspecified items wait in PLAN.md, so they get no line.
  - Note (2026-12-07): the review process aligned with `substance-designer-mcp`'s main, at the user's word, brought back
    that repository's text over this fix, which no longer stands.
- [x] **TST-27 · ROADMAP.md's ideas section invites ideas the user hasn't approved** · `ROADMAP.md:80-82` · confirmed · found 2026-12-05 by a reviewer (Sonnet)
  - **Defect.** "Add ideas here before they are prioritised into a table above." The same file says "The user approves
    each item before it goes in", and `.claude/rules/docs.md` says an idea goes in only once the user approves it.
  - **Scenario.** An agent that reads ROADMAP.md before proposing improvements, as `docs.md` says, adds an idea.
  - **Fix.** "Ideas the user approved but hasn't ranked yet", or delete the section.
  - **Resolution: done** (2026-12-05).
    - **Test:** none of its own, as a fix of instructions alone (the user, 2026-12-05); the docs tests ran on it.
    - **Fix:** the section is "Ideas, not yet ranked", for ideas the user approved but hasn't ranked yet.
- [x] **TST-28 · AGENTS.md's pointer for waiting on an end leads to a 20-minute timer** · `AGENTS.md:137-139` · confirmed · found 2026-12-05 by a reviewer (Sonnet)
  - **Defect.** "waiting for an end is a background Bash that exits on it (the `delegate` skill, ..., A long run)". That
    section gives a timer that ends after about 20 minutes, which asks for the agent's status.
  - **Scenario.** The lead follows the pointer to wait for a run's end, and finds a measured time, which `python.md`
    forbids for a wait.
  - **Fix.** Say what the section gives, a timer for a long run, or point to where a Bash that waits on the end is
    described.
  - **Resolution: done** (2026-12-05).
    - **Test:** none of its own, as a fix of instructions alone (the user, 2026-12-05); the docs tests ran on it.
    - **Fix:** AGENTS.md says the background Bash wakes the lead as it ends, measured in the section it points to.
- [x] **TST-29 · The agents named in README.md and AGENTS.md are compared with no agent file** · `README.md:57-65`, `AGENTS.md:109`, `tests/test_agents.py` · confirmed · found 2026-12-05 by two reviewers (Sonnet)
  - **Defect.** A new agent file fails `test_every_agent_has_its_job_decided` until `delegate` has it. README.md's
    table, its "four subagents" and AGENTS.md's list of the four are checked by nothing.
  - **Scenario.** A fifth agent is added. Both lists go stale and every test passes.
  - **Fix.** The same test compares README.md's table and AGENTS.md's list with the agent files, or "four" goes.
  - **Resolution: done** (2026-12-05).
    - **Test:** `test_every_agent_has_its_job_decided` also compares README.md's table and AGENTS.md's list with the
      agent files. It failed with the `runner` taken out of either.
    - **Fix:** that test, and README.md no longer counts the agents.
    - **Also covered:** the `delegate` skill's table was already checked by
      `test_the_delegate_skill_says_what_to_give_each_agent`.
- [x] **TST-30 · ROADMAP.md's Review hotspots credits address-review step 3 with a rule it doesn't state** · `ROADMAP.md:56-59` · confirmed · found 2026-12-05 by a reviewer (Sonnet)
  - **Defect.** "the way the `address-review` skill's step 3 asks of every fix: ..., test each state once". Step 3 says
    to measure every case and fix the pattern. "Test each state once" is in no skill.
  - **Scenario.** An item written from this paragraph cites a rule that isn't there.
  - **Fix.** Cut the paragraph to what step 3 says.
  - **Resolution: done** (2026-12-05).
    - **Test:** none of its own, as a fix of instructions alone (the user, 2026-12-05); the docs tests ran on it.
    - **Fix:** the paragraph says only what step 3 says: measure every case first, and fix every instance of the
      pattern.
- [x] **TST-31 · The test of two branches' counters conflicts on their entries alone, so it can't see the counter line** · `tests/test_review.py:623-676` · confirmed · found 2026-12-05 by a reviewer (Sonnet)
  - **Defect.** Both branches append their entry after the same last line, so git conflicts whatever the counter line
    does. `!= 0` also takes any failure of git as the conflict.
  - **Scenario.** **Last used** is split into one line per prefix. The `TST-2`/`BAK-2` cases, which the skill's
    sentence is about, still pass.
  - **Fix.** The branches add their entries in different sections, and the test asserts the conflict is in the counter
    line. Or the docstring says "two branches that add a finding conflict".
  - **Resolution: done** (2026-12-05).
    - **Test:** `test_two_branches_raising_different_counters_conflict_on_that_line` and
      `test_two_branches_taking_the_same_number_fail_the_check_of_ids_used_twice`, three kinds of merge each. With
      **Last used** split into one line per prefix, the old test still passed and the new one failed.
    - **Cause:** both branches appended their entry at the same place, so the entries conflicted whatever the counter
      line did.
    - **Fix:** the findings go in different sections, and the conflict is asserted to be on the counter line.
    - **Also covered:** the rebuilt test showed the review skill's claim false for one case. Two branches that raise
      the line to the same numbers merge without a conflict. `test_no_id_is_used_twice_in_review_md` then fails
      instead. The skill's sentence (Numbering a new finding) says so now.
- [x] **TST-32 · The check that the docs copy no commands reads REVIEW.md's entries too** · `tests/test_review.py:84-88` · measured · found 2026-12-05 by a reviewer (Sonnet)
  - **Defect.** It asserts that REVIEW.md holds none of three strings, the lookup's own `git log` forms and a
    three-letter tool name, in its entries and log too. The rule is about the header's pointer to the lookup.
  - **Scenario.** This entry's first draft quoted the strings, and the test failed on the real REVIEW.md
    (2026-12-05). So does a finding on the lookup that quotes its command, or a sentence with an English word that
    holds the tool's name.
  - **Fix.** For REVIEW.md, read its header only, as `_header` gives it.
  - **Resolution: done** (2026-12-05).
    - **Test:** `test_the_lookup_check_reads_the_header_of_review_md_only`, 6 cases, which failed on an entry quoting
      the lookup's command and on an English word holding the tool's name.
    - **Fix:** `_lookup_problems` reads REVIEW.md's header only, and matches the tool's name as a whole word.
- [x] **TST-33 · The git tests inherit GIT_DIR, so under a git hook they would commit to the user's repository** · `tests/test_review.py:26-33` · confirmed · found 2026-12-05 by a reviewer (Sonnet)
  - **Defect.** `GIT_ENV` copies `os.environ`, `GIT_DIR`, `GIT_WORK_TREE` and `GIT_INDEX_FILE` included, and
    `cwd=tmp_path` doesn't override them.
  - **Scenario.** The user adds a pre-commit hook that runs the docs tests. Git sets `GIT_DIR`, and `_commit` and
    `_delete_review` commit and delete REVIEW.md in the real repository. No hook does this today.
  - **Fix.** One line: `GIT_ENV` leaves out the keys that start with `GIT_`.
  - **Resolution: done** (2026-12-05).
    - **Test:** `test_git_in_the_tests_leaves_out_the_variables_a_git_hook_sets`. A decoy repository set as `GIT_DIR`,
      `GIT_WORK_TREE` and `GIT_INDEX_FILE` kept its one commit through two git tests.
    - **Fix:** `GIT_ENV` drops every `GIT_` variable before it sets its own.
    - **Also covered:** `scripts/review_lookup.py` runs in the tests with `GIT_ENV`. `docs_text.repo_files` only reads,
      so it stays as it is.
  - Note (2026-12-05): the test line tells of the developer's probe of a decoy repository. The test itself
    checks the git environment's dict.
- [x] **TST-34 · test_review.py checks less than the rules it holds: a follow-up's generation, a resolution left unchecked, a prefix of other than three letters** · `tests/test_review.py:198, 703-715, 747-754` · confirmed · found 2026-12-05 by a reviewer (Sonnet)
  - **Defect.**
    - `_unquestioned` reads `follows <IDs>` and not `generation N`. The chain limits rest on that number.
    - `_unworded` reads `- [x]` entries only, so a resolution under `- [ ]` passes, and the status table counts it as open.
    - `_prefixes` reads three capitals only. No doc gives a prefix's length.
  - **Scenario.** A title marked `generation 5` after a generation 1 entry, or a four-letter prefix for the plugin,
    passes every check.
  - **Fix.** Check the generation against the old entry's plus one, refuse a resolution under an open box, and read
    `[A-Z]+`.
  - **Resolution: done** (2026-12-05).
    - **Test:** `test_the_generation_check_catches_a_wrong_number_and_skips_a_removed_entry`,
      `test_every_follow_up_has_the_generation_of_its_chain`, and a four-letter prefix in
      `test_the_counter_check_catches`. Each failed before its fix.
    - **Fix:** a follow-up's generation must be the highest of the entries it follows, plus one, and `_prefixes` reads
      `[A-Z]+`.
    - **Not a bug,** the third point: an open box with a resolution under it is the reopened state that the
      `address-review` skill's step 4 describes. A box left open by mistake shows as open in the status table, and
      keeps the reviews from converging, so it can't pass unseen.
  - Note (2026-12-07): the review process aligned with `substance-designer-mcp`'s main, at the user's word, undid part
    of this fix: the check of the follow-ups' generations and its tests are gone, and the prefix check stands.
- [x] **TST-35 · The check of paths in the docs reads only paths whose first folder still exists · follows TST-8, generation 2** · `tests/test_docs.py:144-157` · confirmed · found 2026-12-05 by a reviewer (Sonnet)
  - **Defect.** A backticked path is checked only when its first folder is in the repository's files. A path written
    from the doc's own folder, such as `examples/...` in `collection_bake/README.md`, is never checked.
  - **Scenario.** `collection_bake/` is renamed, as the plugin may do. Every `collection_bake/...` path in the docs goes
    stale, and the test passes.
  - **Fix.** Check every backticked `x/y` path but `.venv/` and `IGNORED`, from the root or from the doc's folder, with
    a case for each form.
  - **Resolution: done** (2026-12-05).
    - **Test:** five new cases in `test_the_check_of_names_finds_what_isnt_there`: a folder renamed away, a path from
      the doc's folder that exists and one that doesn't, a path from the root in a script's doc, and a worktree path.
    - **Fix:** `_not_there` checks every backticked path, from the root or from the doc's folder.
    - **Also covered:** on today's docs, it reads four more paths, all existing or ignored.
- [x] **TST-36 · The test of what the hook says of PLAN.md matches a comment, not the docstring** · `tests/test_hook_docs.py:13-20` · confirmed · found 2026-12-05 by a reviewer (Sonnet)
  - **Defect.** It searches the hook's raw source. The docstring wraps the sentence at "before / anything else", so only
    the one-line comment at `large_reads.py:276` matches.
  - **Scenario.** The docstring's sentence changes to anything, and the test passes.
  - **Fix.** Search the flattened docstring, as the file's other tests do.
  - **Resolution: done** (2026-12-05).
    - **Test:** with the docstring's sentence changed to "read whole", the fixed test failed and the old one passed.
    - **Cause:** the test searched the raw source, where the docstring wraps the sentence, so only a comment matched.
    - **Fix:** `test_the_hook_says_of_plan_md_what_agents_md_does` searches the flattened docstring.
- [x] **TST-37 · `without_code` strips only the fences that start a line, and `blender-check` has eight indented ones** · `tests/docs_text.py:69-71` · confirmed · found 2026-12-05 by a reviewer (Sonnet)
  - **Defect.** `^```` misses a fence inside a list item. Those of `blender-check` pass the placeholder check only
    because the backtick pairing swallows them.
  - **Scenario.** A blank line or a backtick inside one of them, and the check refuses `<scratchpad>`, which GitHub
    shows.
  - **Fix.** One `without_code` that allows the indent, used by every check, with a case for an indented fence.
  - **Resolution: done** (2026-12-05).
    - **Test:** a `bare_tags` case with an indented fence holding a blank line, a lone backtick and `<scratchpad>`, and
      `test_code_in_an_indented_fence_is_no_link`.
    - **Fix:** `without_code` allows the indent, and `_dead_links` uses it instead of its own copy.
- [x] **TST-38 · The guard on whole suites misses "the whole test suite" and "the full suite" · follows TST-11, generation 2** · `tests/test_docs.py:275` · confirmed · found 2026-12-05 by a reviewer (Sonnet)
  - **Defect.** The phrases are "both suites", "tooling suite", "Blender suite", "suites whole" and "whole suite".
    DECISIONS.md's own phrase, "the whole test suites", isn't among them.
  - **Scenario.** A skill tells an agent at work to "run the whole test suite", and the guard passes it.
  - **Fix.** Add `whole (test )?suites?` and `full (test )?suites?`, with a case each.
  - **Resolution: done** (2026-12-05).
    - **Test:** three phrases the guard missed, and one with "Never" that it lets through.
    - **Fix:** the guard also matches "whole suite", "full suite" and "whole test suite". Generation 2: no new check.
- [x] **TST-39 · The checks of the agents' and skills' frontmatter look only for ": "** · `tests/test_agents.py:100`, `tests/test_review.py:903-917` · confirmed · found 2026-12-05 by two reviewers (Sonnet)
  - **Defect.** A plain YAML value also ends at ` #`, and one that starts with a backtick, `*`, `&`, `!`, `[` or `{`
    doesn't parse.
  - **Scenario.** `description: Reviews code #1 first` loses its tail without a failure.
  - **Fix.** Refuse those forms too, or quote the values.
  - **Resolution: done** (2026-12-05).
    - **Test:** `test_the_frontmatter_check_refuses_what_yaml_reads_otherwise`, 19 cases. 13 failed before the fix.
    - **Fix:** `reads_as_written` in `tests/docs_text.py`, used for the agents and the skills.
  - Questioned by TST-42, TST-43 (2026-12-05).
- [x] **TST-40 · The comment on SHOWN_TAGS says it lists the tags GitHub shows · follows TST-20, generation 2** · `tests/docs_text.py:26-27` · confirmed · found 2026-12-05 by a reviewer (Sonnet)
  - **Defect.** It lists nine. GitHub shows many more, such as `b`, `em`, `code` and `table`.
  - **Scenario.** A doc that uses `<b>` fails the check, though GitHub shows it.
  - **Fix.** Generation 2, a smaller claim: "the tags the docs use", one added when a doc needs it.
  - **Resolution: done** (2026-12-05).
    - **Fix:** the comment says these are the tags a doc may use, among the many GitHub shows, one added when a doc
      needs it. Generation 2: a smaller claim, no new check.
- [x] **TST-42 · `reads_as_written` takes any value quoted whole, even one YAML ends early · follows TST-39, generation 2** · `tests/docs_text.py:77-78` · confirmed · found 2026-12-05 by a reviewer (Opus)
  - **Defect.** A value that starts and ends with the same quote passes. In single quotes, YAML ends the value at an
    apostrophe that isn't doubled.
  - **Scenario.** An agent writes `user's` in `blender-check`'s single-quoted description. The frontmatter stops
    parsing, the skill list loses its description, and the check passes.
  - **Fix.** Refuse a lone quote of the value's own kind inside it, with a case each way.
  - **Resolution: done** (2026-12-05).
    - **Test:** four cases: a doubled `''` and an escaped `\"` read as written, a lone quote of either kind doesn't.
      The lone ones failed before the fix. YAML's own answers came from libyaml.
    - **Fix:** `QUOTED` in `tests/docs_text.py`, the one-line quoted form, matched whole.
  - Questioned by TST-47 (2026-12-05).
- [x] **TST-43 · TST-39's resolution says its cases passed before the fix, where they failed · follows TST-39, generation 2** · `REVIEW.md` (TST-39) · confirmed · found 2026-12-05 by a reviewer (Opus)
  - **Defect.** "13 passed before the fix". The old checks took 13 of the 19 forms, so 13 cases failed.
  - **Scenario.** A later recheck reads the test as mostly blind.
  - **Fix.** "13 failed before the fix".
  - **Resolution: done** (2026-12-05).
    - **Test:** none, as a fix of the lead's record.
    - **Fix:** the lead corrected TST-39's resolution.
- [x] **TST-44 · Two new test helpers have types wider than true** · `tests/test_run_tests.py:63`, `tests/test_types.py:39` · confirmed · found 2026-12-05 by a reviewer (Opus)
  - **Defect.** `_run` returns `tuple[object, str]`, where the code is `SystemExit.code`'s `int | str | None`. `pins`
    is a `dict` of what `re.findall` returns, an implicit `Any`.
  - **Scenario.** mypy checks nothing that reads them.
  - **Fix.** `tuple[int | str | None, str]`, and `pins: dict[str, str]` (`.claude/rules/python.md`, Typing).
  - **Resolution: done** (2026-12-05).
    - **Test:** mypy, strict.
    - **Fix:** `tuple[int | str | None, str]` and `dict[str, str]`.
  - Questioned by TST-48 (2026-12-05).
- [x] **AGT-33 · A `#` inside a word makes the count of reading calls drop the rest of a Bash line · follows AGT-28, generation 2** · `.claude/hooks/large_reads.py:401-402` · confirmed · found 2026-12-05 by a reviewer (Opus)
  - **Defect.** shlex starts a comment at a `#` inside a word, as its default `commenters` is `#`. `command_lines.py`
    guarded against it, and the move into `large_reads.py` dropped the guard with its tests.
  - **Scenario.** `grep -c x#y f && rm x` is read as `grep -c x` alone, and counts as a read. The research note comes
    early.
  - **Fix.** `lexer.commenters = ""`, so a line with a comment errs toward not counting, and the case in `OTHER_CALLS`.
  - **Resolution: done** (2026-12-05).
    - **Test:** `grep -c x#y f && rm x` in `OTHER_CALLS`, counted as a read before the fix.
    - **Cause:** shlex's default `commenters` starts a comment inside a word, and the move dropped the guard
      `command_lines.py` had.
    - **Fix:** `lexer.commenters = ""` in `_commands`.
- [x] **TST-45 · AGENTS.md keeps every question for the user out of any report, where the agents' files carry them to the lead in their reports** · `AGENTS.md:69-71` · confirmed · found 2026-12-05 by a reviewer (Opus)
  - **Defect.** "in no other file or report". AGENTS.md itself has a subagent report a question to the lead, and
    `reviewer.md`, `developer.md` and the `address-review` skill do the same.
  - **Scenario.** An agent that follows AGENTS.md leaves its question out of its report, and it never reaches PLAN.md.
  - **Fix.** "in no other file, REVIEW.md included", and a subagent's report hands its questions to the lead, which
    writes them there.
  - **Resolution: done** (2026-12-05).
    - **Test:** none of its own, as a fix of instructions alone (the user, 2026-12-05); the docs tests ran on it.
    - **Fix:** "in no other file, REVIEW.md included", and a subagent's report hands its questions to the lead,
      which writes them in PLAN.md.
- [x] **AGT-35 · A step the lead adds after the approval waits for the user to read it, but the list of what stops the loop leaves it out** · `.claude/skills/delegate/SKILL.md:36-37, 49-72` · confirmed · found 2026-12-05 by a reviewer (Opus)
  - **Defect.** The skill says such a step "is built only once the user has read it", the user's answer of 2026-12-05.
    The list of what stops the loop doesn't name it, and a later sentence says only a step that changes what the
    branch delivers waits.
  - **Scenario.** The lead adds a refactor step mid-loop. Either it is built unread, or it waits without the user
    knowing.
  - **Fix.** The list names it, and the later sentence says every step added after the approval waits to be read.
  - **Resolution: done** (2026-12-05).
    - **Test:** none of its own, as a fix of instructions alone (the user, 2026-12-05); the docs tests ran on it.
    - **Fix:** the list of what stops the loop names a step the lead adds after the approval, until the user has
      read it, and What looks like a ROADMAP proposal says every such step waits to be read.
  - Questioned by AGT-43 (2026-12-05).
  - Questioned by AGT-44 (2026-12-05).
  - Note (2026-12-07): the review process aligned with `substance-designer-mcp`'s main, at the user's word, replaced the
    rule this fix changed, so its defect can no longer arise.
- [x] **AGT-36 · The address-review skill still has the lead fix findings itself, where the user sends every real finding to the developer** · `.claude/skills/address-review/SKILL.md:31-32` · confirmed · found 2026-12-05 by a reviewer (Opus)
  - **Defect.** "by the lead fixing findings itself". The user, 2026-12-05: "any findings that you consider are real
    findings go straight to the developer".
  - **Scenario.** The lead fixes a finding itself, without the developer's `/simplify`, checks or row in the table by
    model.
  - **Fix.** Drop the clause. The lead still corrects its own records, PLAN.md and REVIEW.md, which the developer never
    writes.
  - **Resolution: done** (2026-12-05).
    - **Test:** none of its own, as a fix of instructions alone (the user, 2026-12-05); the docs tests ran on it.
    - **Fix:** the address-review skill says the lead fixes no finding itself, but in its own records, PLAN.md and
      REVIEW.md, which the developer never writes.
  - Note (2026-12-07): the review process aligned with `substance-designer-mcp`'s main, at the user's word, undid part
    of this fix: the lead fixes a trivial finding itself.
- [x] **AGT-37 · Two more copies of the tests run while working leave out the docs tests and the tooling tests that read a changed file · follows AGT-22, generation 4** · `.claude/agents/developer.md:93-94`, `.claude/rules/python.md:69` · confirmed · found 2026-12-05 by a reviewer (Opus)
  - **Defect.** After `/simplify`'s fixes, both say to run the tests nearest them "with lint and types". AGT-22 narrowed
    three other copies and had no Also covered.
  - **Scenario.** A `/simplify` fix changes the hook's docstring, and `tests/test_hook_docs.py` doesn't run again.
  - **Fix.** Generation 4, so narrow: a pointer to AGENTS.md, Running the tests, While working, and no check.
  - **Resolution: done** (2026-12-05).
    - **Test:** none of its own, as a fix of instructions alone (the user, 2026-12-05); the docs tests ran on it.
    - **Fix:** generation 4, narrowed: `developer.md` and `python.md` point to AGENTS.md, Running the tests, While
      working, after `/simplify`'s fixes.
- [x] **TST-46 · "On a branch without one, write it first" takes in `main`, where a plan never goes · follows TST-23, generation 2** · `AGENTS.md:61-64`, `.claude/skills/address-review/SKILL.md:33-34` · confirmed · found 2026-12-05 by a reviewer (Opus)
  - **Defect.** `main` has no PLAN.md, and its last commit didn't delete one. The `delegate` skill says a plan never
    enters `main`.
  - **Scenario.** A session starts on `main` for a cleanup, which `cleanup-review` allows there, and writes a PLAN.md.
  - **Fix.** "On a branch other than `main` without one, write it first".
  - **Resolution: done** (2026-12-05).
    - **Test:** none of its own, as a fix of instructions alone (the user, 2026-12-05); the docs tests ran on it.
    - **Fix:** "On a branch other than `main` without one, write it first", in AGENTS.md and the address-review
      skill.
- [x] **AGT-38 · The `blender-check` skill's exit codes leave out a run that finds no test, which now exits 1 · follows TST-41, generation 2** · `.claude/skills/blender-check/SKILL.md:69` · confirmed · found 2026-12-05 by a reviewer (Opus)
  - **Defect.** "0 passed, 1 a test failed or the script raised." Since TST-41's fix, a run that finds no test exits 1
    too, its output ending `Ran 0 tests` and `NO TESTS RAN`. TST-41's **Also covered** searched the code, not the docs
    that say what the codes mean.
  - **Scenario.** The plugin moves the tests, and the final check's Blender suite finds none. The runner reads exit 1
    and looks for a failed test to rerun alone. When the final check fails has no case for a run with none. Exit 1
    still doesn't count as passed.
  - **Fix.** "0 passed, 1 a test failed, none ran, or the script raised".
  - **Resolution: done** (2026-12-05).
    - **Test:** none of its own, as a fix of instructions alone (the user, 2026-12-05); the docs tests ran on it.
      `test_a_run_that_finds_no_test_fails` guards the code.
    - **Cause:** TST-41's **Also covered** searched the code, not the docs that say what the codes mean.
    - **Fix:** "0 passed, and any other code didn't. The Blender suite exits 1 when a test failed, none ran, or the
      script raised." The line covers both suites, and pytest's code for a run of no test is 5.
    - **Also covered:** the other docs that name an exit code, `runner.md` and README.md, give no meaning that needs a
      change, and `run_tests.py`'s docstring was right.
- [x] **TST-47 · `QUOTED` takes any backslash escape in double quotes, where YAML refuses one it doesn't know · follows TST-42, generation 3** · `tests/docs_text.py:28-29, 76-80` · confirmed · found 2026-12-05 by a reviewer (Opus)
  - **Defect.** The comment says "a backslash escapes a character in double quotes", and `\\.` takes a backslash before
    any character. YAML has a fixed list of escapes, and libyaml stops at another one with "found unknown escape
    character". The docstring says the function tells whether YAML reads the value as written.
  - **Scenario.** An agent writes `description: "Matches \d digits"`. `reads_as_written` returns True, the frontmatter
    doesn't parse, and the check passes. Both quoted values today use single quotes.
  - **Fix.** Generation 3, about a test, so the claim gets smaller: the comment and the docstring say that the escapes
    in double quotes aren't checked against YAML's list. No check is added.
  - **Resolution: done** (2026-12-05).
    - **Test:** none, as generation 3 narrows the claim.
    - **Cause:** the comment and the docstring claimed more than `\\.` checks.
    - **Fix:** the comment on `QUOTED` and the docstring of `reads_as_written` say that the escapes in double quotes
      aren't checked against YAML's list.
    - **Also covered:** the callers' messages claim nothing about escapes, and the test's cases escape only a `"`.
- [x] **TST-48 · The tests reach `run_tests.py` through `ModuleType`, so `find_tests` and `main` are an implicit `Any` · follows TST-44, generation 2** · `tests/test_run_tests.py:45, 68` · confirmed · found 2026-12-05 by a reviewer (Opus)
  - **Defect.** `load_script` returns a `types.ModuleType`, whose attributes are `Any` to mypy. Line 45 gives
    `find_tests` that type, and line 68 calls `main()` through it. TST-44 narrowed the helpers' types and left the
    module's.
  - **Scenario.** `find_tests` takes other parameters. mypy passes, and only a run of the tests shows it.
  - **Fix.** A small Protocol with `find_tests` and `main`, returned by a loader, as `tests/hook_calls.py` does for the
    hook (`Hook`, returned by `load_hook`). `.claude/rules/python.md`, Typing.
  - **Resolution: done** (2026-12-05).
    - **Test:** mypy, strict. A scratch copy of the test calling `find_tests` with a missing argument passed it before
      the fix, and failed it after. So did `find_tests` given a third parameter in `run_tests.py`.
    - **Cause:** a `ModuleType`'s attributes are `Any`, and a `ModuleType` fits any Protocol, so a Protocol alone
      would never be compared with the script.
    - **Fix:** in `tests/test_run_tests.py`, the Protocol `RunTests`, returned by `_load`, and under `TYPE_CHECKING`
      the script assigned to it, so that a changed signature fails mypy.
    - **Also covered:** `Hook` in `tests/hook_calls.py` had the same gap. It gets the same check, and its
      `READING_TOOLS` became a read-only property to match the hook's tuple. `BakeTestCase.load` has the pattern too:
      BAK-16.
- [x] **AGT-40 · The `delegate` skill names no section of PLAN.md for the decisions the lead took, which the user asked for** · `.claude/skills/delegate/SKILL.md:32-34` · confirmed · found 2026-12-05 by a reviewer (Opus)
  - **Defect.** The skill names PLAN.md's sections Where things stand and Waiting for the user, and has the lead record
    its choices "in PLAN.md". The user, 2026-12-05: "told what decisions the lead already took (which are also written
    in the plan in its own secion)".
  - **Scenario.** A lead after a compaction writes its choices inside the steps. The report that the reviews converged
    gathers them from the whole file, and misses one.
  - **Fix.** Name the section, What the lead decided alone, beside Waiting for the user.
  - **Resolution: done** (2026-12-05).
    - **Test:** none of its own, as a fix of instructions alone (the user, 2026-12-05); the docs tests ran on it.
    - **Cause:** the skill named only two of PLAN.md's sections.
    - **Fix:** the `delegate` skill lists the three sections, What the lead decided alone holding each choice taken in
      the user's name with its reason. The loop, step 7 of the `project-code-review` skill and the `address-review`
      skill's Recording decisions name it.
    - **Also covered:** the PLAN.md rows of `.claude/rules/docs.md` and README.md name it too.
- [x] **AGT-41 · A hung tooling suite can't name the test that hung** · `.claude/skills/blender-check/SKILL.md:54-55, 185-189` · confirmed · found 2026-12-05 by a reviewer (Opus)
  - **Defect.** A hung suite is stopped and run again whole. If it passes, "the test it had ended in failed at random",
    and gets its row in ROADMAP.md, which names it. `pytest -q` prints dots, not names, and `sample` on Python shows
    native frames. The Blender suite prints each test's name before running it (`verbosity=2`).
  - **Scenario.** The tooling suite hangs in the final check and passes when run again. The runner can't name the test
    that the row needs.
  - **Fix.** The row of a hung tooling suite names the suite. No new way of running it.
  - **Resolution: done** (2026-12-05).
    - **Test:** none of its own, as a fix of instructions alone (the user, 2026-12-05); the docs tests ran on it.
    - **Cause:** the rule took the test a suite ended in as known, and `pytest -q` prints dots.
    - **Fix:** When the final check fails: the row of a tooling suite that hung names the suite.
    - **Also covered:** the Blender suite prints each name, and is unchanged.
  - Questioned by AGT-45 (2026-12-05).
- [x] **AGT-42 · The review log's Simplifications line puts proposals for the user in REVIEW.md** · `.claude/skills/project-code-review/TEMPLATE.md:105-106` · confirmed · found 2026-12-05 by a reviewer (Opus)
  - **Defect.** The line lists the simplifications "the branch can't take on proposed for `ROADMAP.md`". AGENTS.md:
    every question for the user waits in PLAN.md, "in no other file, REVIEW.md included".
  - **Scenario.** A lead follows the template, and a proposal waits for the user in the review log, where the report
    that the reviews converged doesn't gather it.
  - **Fix.** The line lists the worthwhile refactors only. Those the branch can't take on wait with the other
    questions for the user (the `project-code-review` skill, step 8).
  - **Resolution: done** (2026-12-05).
    - **Test:** none of its own, as a fix of instructions alone (the user, 2026-12-05); the docs tests ran on it.
    - **Cause:** the template's line was written before every question for the user moved to PLAN.md.
    - **Fix:** the line lists refactors for the branch to take on. Those it can't take on wait with the other
      questions for the user, "not here".
    - **Also covered:** step 8 is the only other place in the review skill and the reviewer's file that mentions
      proposals, and it agrees.
  - Note (2026-12-07): the review process aligned with `substance-designer-mcp`'s main, at the user's word, brought back
    that repository's text over this fix, which no longer stands.
- [x] **BAK-16 · `BakeTestCase.load` returns a `ModuleType`, so the tests' calls into the script are an implicit `Any`** · `collection_bake/tests/bake_test_case.py:193-215` · confirmed · found 2026-12-05 by the developer (Opus)
  - **Defect.** `load` returns `types.ModuleType`, whose attributes are `Any` to mypy. `module.main()`,
    `module.report` and `module.bake_channel` (`test_collection_bake.py:141, 143, 892`) are checked against nothing.
    TST-48's pattern, which AGENTS.md has fixed everywhere it occurs.
  - **Scenario.** `main` comes to take a parameter. mypy passes, and only a run of the Blender suite shows it.
  - **Fix.** As TST-48's: a small Protocol for what the tests use of the script, returned by `load`, and under
    `TYPE_CHECKING` the script assigned to it.
  - **Resolution: done** (2026-12-05).
    - **Test:** mypy, strict. Before the fix, `main` given a parameter in the script passed mypy, though the tests call
      `module.main()`. After it, that change, a fifth parameter of `bake_channel` and `report` renamed each fail at
      the assignment under `TYPE_CHECKING`. The five Blender tests that go through `load`, `report` and
      `bake_channel` passed before and after (exit 0, Blender 5.2.3).
    - **Cause:** `load` returned `types.ModuleType`, whose attributes are `Any`, and which fits any Protocol.
    - **Fix:** the Protocol `Script` in `bake_test_case.py`, with `report`, `bake_channel` and `main` as the script
      has them, returned by `load` and taken by `run_script`, and the script assigned to it under `TYPE_CHECKING`.
    - **Also covered:** the only other loader of a script, `load_script` in `tests/hook_calls.py`, serves `Hook` and
      `RunTests`, both checked since TST-48.
  - Questioned by BAK-17 (2026-12-05).
- [x] **BAK-17 · `Script`'s docstring and its check's comment claim more than mypy checks · follows BAK-16, generation 2** · `collection_bake/tests/bake_test_case.py:185-186, 197` · confirmed · found 2026-12-05 by a reviewer (Opus)
  - **Defect.** The comment says "a change of what the tests use fails the check". The tests also set every setting by
    name in `load`, and patch the script's `bpy` by name, outside the Protocol.
  - **Scenario.** A setting's type changes in the script, and `SETTINGS` keeps the old value. mypy passes, and only a
    Blender run shows it.
  - **Fix.** The claim gets smaller, with no check added: a change of a member the Protocol names fails the check, and
    the docstring says the settings are set by name in `load`.
  - **Resolution: done** (2026-12-05).
    - **Test:** none, as the claim was narrowed.
    - **Cause:** the comment took everything the tests use for what the Protocol names.
    - **Fix:** the comment says a change of a member the Protocol names fails the check. `Script`'s docstring says the
      settings, which `load` sets by name, and the `bpy` a test patches by name, are outside it.
    - **Also covered:** the same comment in `tests/hook_calls.py` and `tests/test_run_tests.py` was narrowed the same
      way.
- [x] **TST-49 · `Hook._returned` is typed wider than the hook's return** · `tests/hook_calls.py:53` · confirmed · found 2026-12-05 by a reviewer (Opus)
  - **Defect.** It returns `tuple[int, int, bool] | None`, where the hook returns `Returned | None`, a NamedTuple.
    mypy accepts it, and the tests lose the field names.
  - **Scenario.** A test reads `.size` from the result, and mypy refuses a field the value has.
  - **Fix.** `-> "large_reads.Returned | None"`, `large_reads` being imported under `TYPE_CHECKING` already
    (`.claude/rules/python.md`, Typing).
  - **Resolution: done** (2026-12-05).
    - **Test:** a scratch file reading `.size`, `.lines` and `.whole` from `_returned`'s result: mypy refused it
      before the fix, three errors, and passed it after.
    - **Cause:** `_returned` was typed as a plain tuple.
    - **Fix:** it returns `"large_reads.Returned | None"`.
    - **Also covered:** no other member of `Hook` mirrors a class of the hook.
- [x] **TST-50 · The test of the skills' descriptions reads only the line `description:` is on** · `tests/test_agents.py:3-4, 146-154` · confirmed · found 2026-12-05 by a reviewer (Opus)
  - **Defect.** A description wrapped onto an indented second line passes when its first line reads as written. The
    second line can hold `: `, which YAML refuses, or ` #`, which YAML cuts as a comment. The docstring says each
    description "is one line", and the test's own docstring tells of that break.
  - **Scenario.** An agent wraps a plain description at 120 columns. The frontmatter no longer parses, the skill list
    loses the description, and the test passes.
  - **Fix.** Read each skill with `_frontmatter`, which refuses an indented line under a key that has a value, and
    check its `description` with `reads_as_written`.
  - **Resolution: done** (2026-12-05).
    - **Test:** `test_the_description_check_refuses_a_description_wrapped_onto_a_second_line`, a SKILL.md whose
      description goes on to an indented line holding `: `. It failed before the fix ("DID NOT RAISE").
    - **Cause:** the check read only the line the key is on.
    - **Fix:** each skill is read with `_frontmatter`, and its `description` must be a non-empty value that
      `reads_as_written` accepts.
    - **Also covered:** `_frontmatter` refused a hyphenated key, which a skill may have (`allowed-tools`). It takes one
      now, with a case that failed first.
  - Questioned by TST-56 (2026-12-05).
- [x] **TST-51 · Lists that `re.findall` returns are left as an implicit `Any`** · `tests/review_text.py:53, 65-72, 187`, `tests/test_review.py:468, 561` · confirmed · found 2026-12-05 by a reviewer (Opus)
  - **Defect.** `re.findall` returns `list[Any]`. In `counter_against_history`, which the split changed, `lines`,
    `line`, the pairs and `counters` are `Any` or hold it, as are `_entry_numbers`' pairs and `used_twice`'s `ids`.
    `counter_problems` in the same file shows the narrow form.
  - **Scenario.** mypy checks nothing that reads them.
  - **Fix.** `list[str]`, `list[tuple[str, str]]` and `dict[str, int]` where they hold (`.claude/rules/python.md`,
    Typing), as TST-44 did for `pins`.
  - **Resolution: done** (2026-12-05).
    - **Test:** mypy, strict, and a search with `--disallow-any-expr` over every Python file of the tooling: each
      `findall` result held in a local or a loop variable is gone from it. The tests of the three files that changed
      most passed before and after, 255.
    - **Cause:** typeshed gives `findall` the return type `list[Any]`, and these results went into locals and loops
      without a type.
    - **Fix:** `list[str]`, `list[tuple[str, str]]`, `set[str]` or `dict[str, int]` on each, in `tests/review_text.py`,
      `tests/test_review.py`, `tests/test_docs.py`, `tests/test_agents.py`, `tests/docs_text.py` and
      `scripts/review_lookup.py`, which behaves as before.
    - **Also covered:** the `findall` results left are returned straight from a function that declares its type, or
      added to a typed collection. The hook, `run_tests.py` and the Blender scripts needed nothing.
- [x] **TST-52 · `_conflicts`, a parser of REVIEW.md's text, stays in the test file** · `tests/test_review.py:556-562` · confirmed · found 2026-12-05 by a reviewer (Opus)
  - **Defect.** The split moved the parsers of REVIEW.md's text into `tests/review_text.py`, by
    `.claude/rules/python.md`'s Keep each file to its main logic. `_conflicts` parses git's conflict markers in that
    text, and stayed.
  - **Scenario.** The next parser of the text joins `_conflicts` in the test file, as nothing shows where it goes.
  - **Fix.** The parsing half of `_conflicts` moves to `tests/review_text.py`, and the file read stays.
  - **Resolution: done** (2026-12-05).
    - **Test:** none of its own, as a move: the test of two branches that conflict passed before and after.
    - **Cause:** the split moved the parsers of REVIEW.md's text, and missed this one.
    - **Fix:** `conflicts(text)` in `tests/review_text.py`, typed, and the test reads the file and calls it.
    - **Also covered:** no other parser of REVIEW.md's text is left in the test file. Its other helpers build texts.
- [x] **TST-53 · The check of a missing history names a cause git may not have given** · `tests/test_review.py:418-422` · confirmed · found 2026-12-05 by a reviewer (Opus)
  - **Defect.** Every non-zero exit of `git rev-parse` is reported as "is not a git repository", every output but
    `false` as a shallow clone, and git's own error is dropped.
  - **Scenario.** The repository is on a volume owned by another user, and `safe.directory` is in the user's
    `~/.gitconfig`, which the tests' `GIT_CONFIG_GLOBAL=/dev/null` hides. git refuses with "detected dubious
    ownership", and the test says the folder isn't a repository.
  - **Fix.** The message gives git's error output, and the new test matches git's own words.
  - **Resolution: done** (2026-12-05).
    - **Test:** the plain folder now expects git's "fatal: not a git repository", and a new test gets git's refusal
      of a repository it takes as owned by another user (`GIT_TEST_ASSUME_DIFFERENT_OWNER=1`). Both failed before
      the fix: the refused repository was called no repository. Measured with git 2.50.1.
    - **Cause:** every non-zero exit was given one cause, and git's own error dropped.
    - **Fix:** `true` gives the shallow clone's message, `false` runs the check, and anything else gives what git said.
    - **Also covered:** `scripts/review_lookup.py` has its own messages for the people who run it, and doesn't name a
      cause for a refusal.
  - Questioned by TST-55 (2026-12-05).
- [x] **TST-54 · No test sends a wrong counter through the check of a full history** · `tests/test_review.py:415-424` · confirmed · found 2026-12-05 by a reviewer (Opus)
  - **Defect.** The only call of `_counter_in_full_history` with a full history expects `[]`. Were its last line to
    return `[]`, or a condition inverted so that a full clone returned early, every test would pass.
  - **Scenario.** A later edit stops the check silently, which the change exists to prevent.
  - **Fix.** One assertion: an uncommitted wrong counter in `reviewed` gives the counter's message through
    `_counter_in_full_history`.
  - **Resolution: done** (2026-12-05).
    - **Test:** `test_a_full_history_still_gets_its_counter_checked`, an uncommitted counter one under the highest.
      It passed at once, being the missing guard. It fails with the helper's last line returning `[]`, and with its
      check of git's answer inverted.
    - **Cause:** the only call with a full history expected nothing found.
    - **Fix:** that test.
    - **Also covered:** the shallow clone, the plain folder and the refused repository each have a test.
- [x] **AGT-43 · No text says when the user is asked about a step the lead adds after the approval · follows AGT-35, generation 2** · `.claude/skills/delegate/SKILL.md:40-42, 62, 64-68` · confirmed · found 2026-12-05 by a reviewer (Opus)
  - **Defect.** Such a step now stops only itself, and the list of what stops the loop no longer names it. The only
    way left to the user is the one message sent when the reviews look converged, after the Opus rounds of the entire
    branch.
  - **Scenario.** The lead adds a refactor step mid-loop. The user reads it at the end, it is built, and the Opus
    rounds of the entire branch run again.
  - **Fix.** When such a step is the only work left before the Opus rounds of the entire branch, it blocks them, and
    the lead asks the user then, as a decision that blocks the next step.
  - **Resolution: done** (2026-12-05).
    - **Test:** none of its own, as a fix of instructions alone (the user, 2026-12-05); the docs tests ran on it.
    - **Cause:** once such a step stopped only itself, nothing said when the user hears of it.
    - **Fix:** the `delegate` skill: when the step is the only work left before the Opus rounds of the entire branch, it
      blocks them, and the lead asks the user then. The PLAN.md paragraph, the sentence after the list of what stops
      the loop and What looks like a ROADMAP proposal say so.
    - **Also covered:** no other file mentions such a step.
  - Questioned by AGT-46 (2026-12-05).
  - Note (2026-12-07): the review process aligned with `substance-designer-mcp`'s main, at the user's word, replaced the
    rule this fix changed, so its defect can no longer arise.
- [x] **AGT-44 · REVIEW.md names the plan's questions by number, and the rounds by the plan's steps and units** · `REVIEW.md` (the table by model, the log, TST-41, AGT-35) · confirmed · found 2026-12-05 by a reviewer (Opus)
  - **Defect.** PLAN.md alone defines those numbers and names, and the merge deletes it. AGENTS.md: no file that
    outlives the branch points into its PLAN.md, REVIEW.md neither.
  - **Scenario.** After the merge, the next branch's reviewers read which answers or units were checked, and can't
    tell what that was.
  - **Fix.** Name each answer by what it says, and each round by its number or scope.
  - **Resolution: done** (2026-12-05).
    - **Test:** none, as a fix of the lead's record.
    - **Cause:** the lead wrote its records in the plan's terms again, after an earlier cleanup of the same pattern.
    - **Fix:** the lead named the answers by what they say, and the rounds by their number: the sixth, seventh and
      eighth Opus rounds.
    - **Also covered:** a search of REVIEW.md for numbered questions, answers, units and steps. The steps left are the
      skills' own.
  - Questioned by AGT-47 (2026-12-05).
- [x] **AGT-45 · ROADMAP.md says each row of its random failures is a test, where a hung tooling suite's row names the suite · follows AGT-41, generation 2** · `ROADMAP.md:70-71` · confirmed · found 2026-12-05 by a reviewer (Opus)
  - **Defect.** "Each test here failed in a final check". AGT-41's fix has the row of a tooling suite that hung name
    the suite, and its **Also covered** didn't look at ROADMAP.md.
  - **Scenario.** The tooling suite hangs and passes when run again. The lead adds a row that the table's own text
    doesn't describe.
  - **Fix.** A clause in ROADMAP.md's sentence: or the tooling suite, when it hung, as it names no test.
  - **Resolution: done** (2026-12-05).
    - **Test:** none of its own, as a fix of the docs alone; the docs tests ran on it.
    - **Cause:** AGT-41's **Also covered** didn't look at ROADMAP.md.
    - **Fix:** "A tooling suite that hung names no test, so its row names the suite."
    - **Also covered:** the `blender-check` skill says the same, and no other text describes the table's rows.
- [x] **AGT-47 · The lead's record names answers by their date, and so claims more than the round checked · follows AGT-44, generation 2** · `REVIEW.md` (the sixth round's log, the table by model) · confirmed · found 2026-12-05 by a reviewer (Opus)
  - **Defect.** AGT-44's fix wrote that the sixth round found "the user's answers of 2026-12-05" fine in the texts,
    where it checked some of them. A row of the table by model kept a title the plan gave the work.
  - **Scenario.** A later reviewer skips that date's answers, two of which the seventh and eighth rounds found
    uncovered (AGT-40, AGT-43).
  - **Fix.** Name each answer by what it says, as AGT-44's own fix asks.
  - **Resolution: done** (2026-12-05).
    - **Test:** none, as a fix of the lead's record.
    - **Cause:** AGT-44's fix renamed by date, and its search looked only for numbered names.
    - **Fix:** the sixth round's log names the answers it checked by what they say, and the row names them by that
      log.
    - **Also covered:** no other row or log line names the work by the plan's titles.
- [x] **TST-55 · `scripts/review_lookup.py` says any refusal by git means the folder isn't a repository · follows TST-53, generation 2** · `scripts/review_lookup.py:38-42` · confirmed · found 2026-12-05 by a reviewer (Opus)
  - **Defect.** `if done.returncode != 0: raise CannotAnswer("not inside a git repository: ...")`. TST-53 fixed the
    same pattern in the test's helper, and its **Also covered** said the script names no cause for a refusal, where it
    does.
  - **Scenario.** Someone runs the script in a clone git takes as owned by another user. git refuses with its fix
    (`safe.directory`), and the script says they aren't in a repository.
  - **Fix.** The message gives git's error output, as `_counter_in_full_history` does, with a test of git's refusal
    like TST-53's.
  - **Resolution: done** (2026-12-05).
    - **Test:** `test_the_script_gives_gits_own_reason_when_git_refuses`, a repository git takes as another user's.
      It failed before the fix with "not inside a git repository".
    - **Cause:** the script gave every refusal of `git rev-parse --show-toplevel` one cause.
    - **Fix:** the message names the git command and gives git's error output. The script's other messages stay.
    - **Also covered:** `repo_files` in `tests/docs_text.py` dropped git's words too, as an exit status. It now gives
      them, with a test that failed first. The test of a folder that isn't a repository matches git's own words. The
      script's later `git log` calls, and the test's own history check, still drop git's words when git fails after
      the check of the repository: a rare case, not worth a fix (the tenth Opus round's log).
  - Questioned by TST-58, TST-59 (2026-12-05).
- [x] **TST-56 · The frontmatter reader keeps the spaces after `: `, so a value that starts with them defeats the description check · follows TST-50, generation 2** · `tests/test_agents.py:65` · confirmed · found 2026-12-05 by a reviewer (Opus)
  - **Defect.** `([\w-]+):(?: (.+))?` keeps every space after the first. `reads_as_written` looks at the value's first
    character, so a leading space hides an indicator or a quote. The old check stripped the value.
  - **Scenario.** A description written ``description:  `analyst` reads`` passes, and YAML refuses the backtick. A
    correct `description:  'Use when: x'` fails with "quote it".
  - **Fix.** The reader takes the value without the spaces around it, with a case in its test.
  - **Resolution: done** (2026-12-05).
    - **Test:** a description with two spaces before a backtick must fail the check ("DID NOT RAISE" before the fix),
      and the reader's test reads `name:  a ` as `a` (`' a '` before).
    - **Cause:** the reader kept every space after the first.
    - **Fix:** `_frontmatter` strips the value, as YAML skips the spaces around it.
    - **Also covered:** no other reader of the frontmatter keeps the spaces.
- [x] **TST-57 · Two functions TST-51 rewrote still hold `re.split`'s `str | Any`** · `tests/docs_text.py:94`, `tests/test_docs.py:301` · confirmed · found 2026-12-05 by a reviewer (Opus)
  - **Defect.** typeshed gives `re.split` the return type `list[str | Any]`. `bare_tags`' `part`, and
    `_whole_suites`' `sentences` and `asked`, hold it, where neither pattern has a group and `str` is true.
  - **Scenario.** mypy checks nothing that reads them.
  - **Fix.** `str` and `list[str]`, as `tests/doc_pointers.py:67` does, and the same wherever a `re.split` result
    is held in a local or a loop variable.
  - **Resolution: done** (2026-12-05).
    - **Test:** mypy, strict. `--disallow-any-expr` doesn't flag `str | Any`, so a search for every `split(` over the
      tooling found the sites.
    - **Cause:** `re.split`'s results were held untyped.
    - **Fix:** `parts: list[str]` in `bare_tags`, `sentences: list[str]` in `_whole_suites`.
    - **Also covered:** no other `re.split` result is held untyped. Two locals of `tests/review_text.py` held a
      `Match.group`'s `str | Any` the same way, and are `str` now.
- [x] **TST-58 · The docstring of `refusing_repo` says only the user's settings could trust the repository · follows TST-55, generation 3** · `tests/test_review.py:124-125` · confirmed · found 2026-12-05 by a reviewer (Opus)
  - **Defect.** "only the user's own settings could trust it, and the tests' settings leave them out". The system's
    settings could too, which is why the same change left them out.
  - **Scenario.** A reader takes the system's `safe.directory` as harmless to the tests.
  - **Fix.** Generation 3, so the claim gets smaller: the clause goes, leaving "A repository git refuses, as another
    user owns it."
  - **Resolution: done** (2026-12-05).
    - **Test:** none, as the claim was narrowed.
    - **Cause:** the docstring was written before the tests' git left out the system's settings too.
    - **Fix:** "A repository git refuses, as another user owns it."
    - **Also covered:** no other text in the tooling or the rules makes the claim.
- [x] **TST-59 · TST-55's resolution says no other git call in the tooling drops git's reason, where three do · follows TST-55, generation 3** · `REVIEW.md` (TST-55) · confirmed · found 2026-12-05 by a reviewer (Opus)
  - **Defect.** The script's `git log` calls in `lookup` and `last_used` ignore their exit codes, and the test's
    history check runs git with `check=True`, which shows no git words.
  - **Scenario.** A later review takes the pattern as gone everywhere.
  - **Fix.** Narrow the sentence, or fix the calls.
  - **Resolution: done** (2026-12-05).
    - **Test:** none, as a fix of the lead's record.
    - **Cause:** the developer searched for calls that name a cause, not for those that ignore a failure.
    - **Fix:** the sentence names the calls left, and why they stay: the tenth round's log has the case as not worth a
      fix.
    - **Also covered:** no other resolution makes the claim.
- [x] **AGT-49 · A new agent file waits for the user's next message too, and the skill names only a changed one · follows AGT-48, generation 2** · `.claude/skills/delegate/SKILL.md:61-62, 158-159` · confirmed · found 2026-12-05 by a reviewer (Opus)
  - **Defect.** The skill says "a new or edited agent file reached the agents started after the user's next message",
    measured as "Agent type 'reviewer' not found". AGT-48's fix asks for the user's message only for a change of an
    agent's tools, model, preloaded skills or effort.
  - **Scenario.** A step adds an agent, the developer writes its file, and the lead's first call to it fails, with
    nothing telling the lead to ask the user for a message.
  - **Fix.** Both places name a new agent file too.
  - **Resolution: done** (2026-12-05).
    - **Test:** none of its own, as a fix of instructions alone (the user, 2026-12-05); the docs tests ran on it.
    - **Cause:** AGT-48's fix named only a change of an agent file.
    - **Fix:** the list of what stops the loop and How changes reach the agents name a new agent file. With them, the
      lead's decision on the round's Unspecified item: the lead asks the user for a message only when the next work
      needs that agent, and until then the loop goes on.
    - **Also covered:** AGENTS.md only points to the skill, and no other text says when an agent file reaches the
      agents.
- [x] **TST-60 · ROADMAP.md takes the branch's history as kept after the squash** · `ROADMAP.md:62-63, 73-77` · confirmed · found 2026-12-05 by a reviewer (Opus)
  - **Defect.** Review hotspots: "An ID no longer in REVIEW.md was removed by a cleanup: ... gets the entry from git."
    Six other copies of the fact say "usually", and that the lookup says why when it can't. The table of tests that
    failed at random has a `Commit` column, filled with a commit of the branch that the squash drops, and an
    `Evidence kept` column that no text defines.
  - **Scenario.** BAK-9 to BAK-15 left REVIEW.md at the user's request, and are cited still. After the squash, the
    lookup says a squash lost them. A row's commit no longer resolves.
  - **Fix.** The sentence says what the other copies say. `Commit` goes, as `Last seen` dates the row, and `Evidence
    kept` says what it holds or goes too.
  - **Resolution: done** (2026-12-05).
    - **Test:** none of its own, as a fix of the docs alone; the docs tests ran on it.
    - **Cause:** the sentence and the columns took the branch's history as kept after the squash.
    - **Fix:** the hotspots sentence says the lookup prints the entry or why it can't. The table's columns are Test,
      Times, Last seen and Its last failure line: `Commit` went, as `Last seen` dates the row, and so did `Evidence
      kept`, as nothing a runner keeps outlives its session.
    - **Also covered:** `address-review` and `analyst.md` claimed the lookup's entry without condition, and say why it
      can't now. `blender-check`, `runner.md`, DECISIONS.md and the `delegate` skill name only the row, its count and
      the failure line.
- [x] **AGT-51 · "Measured" and a scratch probe are defined as Blender's, where the tooling's probes run in plain Python** · `.claude/skills/project-code-review/TEMPLATE.md:18-19`, `.claude/skills/project-code-review/SKILL.md:26-31` · confirmed · found 2026-12-05 by a reviewer (Opus)
  - **Defect.** "*Measured*: reading couldn't settle it, and the lead agent's scratch probe in Blender showed it", and
    "run in a Blender of its own". The `blender-check` skill gives a suspicion about the tooling a probe in plain
    Python.
  - **Scenario.** TST-1, TST-32 and TST-41 are marked measured, from probes outside Blender, which neither definition
    fits.
  - **Fix.** "a scratch probe (in Blender, or in plain Python for the tooling)", in both places.
  - **Resolution: done** (2026-12-05).
    - **Test:** none of its own, as a fix of instructions alone (the user, 2026-12-05); the docs tests ran on it.
    - **Cause:** the definitions were written for probes in Blender.
    - **Fix:** TEMPLATE.md's *Measured* and the review skill name a probe in Blender or, for the tooling, in plain
      Python. The lead copied the header's new bullet into REVIEW.md.
    - **Also covered:** TEMPLATE.md's log line **How:** said "scratch probes in Blender", and the review skill that
      reviewers "don't probe Blender": both widened.
  - Questioned by AGT-62 (2026-12-05).
- [x] **AGT-52 · A `/code-review` the user starts may leave its findings out of the loop** · `.claude/skills/project-code-review/SKILL.md:18-20, 187-188` · confirmed · found 2026-12-05 by a reviewer (Opus)
  - **Defect.** Step 7 has "a review the user asks for, of the whole project or an area" join the loop, and the
    skill's opening records `/code-review`'s findings only "when its findings are to be recorded". The user,
    2026-12-05: "even if i ask you for a review explicitely the loopgoes on, any findings that you consider are real
    findings go straight to the developer".
  - **Scenario.** The user runs `/code-review` on the branch, and the lead shows its findings and waits.
  - **Fix.** A review the user asks for, of any kind, joins the loop, and the conditional goes.
  - **Resolution: done** (2026-12-05).
    - **Test:** none of its own, as a fix of instructions alone (the user, 2026-12-05); the docs tests ran on it.
    - **Cause:** step 7 named two kinds of review, and the opening made `/code-review`'s record optional.
    - **Fix:** the opening records every review's findings, a `/code-review`'s included, and step 7 has any review the
      user asks for join the loop, with the user's words.
    - **Also covered:** the skill's description says a review of any kind, which changes when agents load it.
  - Note (2026-12-07): the review process aligned with `substance-designer-mcp`'s main, at the user's word, brought back
    that repository's text over this fix, which no longer stands.
- [x] **AGT-53 · A change made after the round of the entire branch that looks converged, but the last few Low fixes, reaches the convergence unreviewed · follows AGT-46, generation 4** · `.claude/skills/delegate/SKILL.md:79-81`, `.claude/skills/address-review/SKILL.md:205-207`, `.claude/skills/project-code-review/SKILL.md:201-210` · confirmed · found 2026-12-05 by a reviewer (Opus)
  - **Defect.** An idea done "as a fix" after that round waits for neither the user nor a review. Step 7 sends back to
    a review only a finding above Low that turns up and the fix after a refused won't fix, each a clause of its own.
  - **Scenario.** The converging round lists a refactor for the branch to take on. The lead has it done as a fix with
    the last three Low ones, and reports the reviews converged.
  - **Fix.** One rule in step 7, in place of the clauses: after the round of the entire branch that looks converged,
    any change but the fixes of its few Low findings goes to a review, the Opus rounds on the fixes, then one of the
    entire branch. The fourth of a chain, so the rule replaces the clauses rather than adding one (AGENTS.md, Rethink
    the design when fixes chain).
  - **Resolution: done** (2026-12-05).
    - **Test:** none of its own, as a fix of instructions alone (the user, 2026-12-05); the docs tests ran on it.
    - **Cause:** each kind of change after the converging round had a clause of its own, and an idea done as a fix had
      none.
    - **Fix:** step 7's one rule: after the round of the entire branch that looks converged, any change but the fixes
      of its few Low findings goes to a review, the Opus rounds on the fixes, then one of the entire branch. The
      `delegate` and `address-review` skills point to it, and the rule that a step added after the approval waits for
      the user's reading stays.
    - **Also covered:** README.md's account says it too. No "as the round's" clause is left.
  - Questioned by AGT-56, AGT-59 (2026-12-05).
  - Note (2026-12-07): the review process aligned with `substance-designer-mcp`'s main, at the user's word, brought back
    that repository's text over this fix, which no longer stands.
- [x] **AGT-54 · The address-review skill says a won't fix adds a DECISIONS.md entry, where its rules add one only with real weight** · `.claude/skills/address-review/SKILL.md:149-150` · confirmed · found 2026-12-05 by a reviewer (Opus)
  - **Defect.** "a won't fix adds a DECISIONS.md entry that every later review checks". The skill's Recording
    decisions adds one only for a decision with real weight that a reviewer could raise again. AGT-21 is a won't fix
    with none.
  - **Scenario.** A lead adds an entry for every won't fix the user approves.
  - **Fix.** "a won't fix may add a DECISIONS.md entry (Recording decisions)".
  - **Resolution: done** (2026-12-05).
    - **Test:** none of its own, as a fix of instructions alone (the user, 2026-12-05); the docs tests ran on it.
    - **Cause:** the sentence said more than Recording decisions.
    - **Fix:** "a won't fix may add a DECISIONS.md entry that every later review checks (**Recording decisions**,
      below)".
    - **Also covered:** no other mention of a won't fix promises an entry.
- [x] **AGT-55 · The interface check takes its picture after an unnamed number of timer calls** · `.claude/skills/blender-check/SKILL.md:145-146` · confirmed · found 2026-12-05 by a reviewer (Opus)
  - **Defect.** "tag every area for redraw in each of the next few timer calls, then take it". "Few" is a margin,
    which `.claude/rules/python.md` (Never wait a measured time) and the reviewer's rules name.
  - **Scenario.** A dropdown takes one pass more than the agent's few, the picture shows it closed, and the agent
    misjudges the interface.
  - **Fix.** The agent checks that the picture shows the state the step made, and takes another after more calls if
    not, rather than trusting a count.
  - **Resolution: done** (2026-12-05).
    - **Test:** none of its own, as a fix of instructions alone (the user, 2026-12-05); the docs tests ran on it.
    - **Cause:** the trial's margin was written as the method.
    - **Fix:** the skill says what the trial of 2026-12-04 showed, that no count of calls is known to be enough, and
      that the agent checks each picture shows the state its step made, and takes another if not.
    - **Also covered:** no other place names a number of calls.
  - Questioned by AGT-57 (2026-12-05).
- [x] **TST-61 · mypy, as configured, lets an `Any` through a bare `# type: ignore` or a file's own `# mypy:` line** · `mypy.ini:10-12`, `tests/test_types.py:62-64, 99` · measured · found 2026-12-05 by a reviewer (Opus)
  - **Defect.** `strict` with `disallow_any_explicit` refuses an `Any` written, but a bare ignore hides it, and so does
    `# mypy: disable-error-code="explicit-any"` at a file's top. The test of the config's sections sees neither. The
    comment at `test_types.py:99` says a setting for either of two modules would show, where mypy names the second
    probe `collection_bake`, not the script's `collection_bake.collection_bake`.
  - **Scenario.** Probe: with the repository's `mypy.ini`, `a: Any = 1  # type: ignore` and a file headed by that
    `# mypy:` line each pass, exit 0, where a plain `Any` fails. `enable_error_code = ignore-without-code` makes the
    first fail. A section `[mypy-collection_bake.collection_bake]` doesn't reach the test's probe.
  - **Fix.** `enable_error_code = ignore-without-code` in `mypy.ini`, with a bare ignore in `ANY_PROBE`; the sections
    test refuses a `# mypy:` line in any Python file; the comment at line 99 says what the probe's names cover.
  - **Resolution: done** (2026-12-05).
    - **Test:** `ANY_PROBE` gains a bare ignore that must report `ignore-without-code`, and the test of the config's
      sections refuses a file's own settings for mypy. Each failed first, the second with a temporary file.
    - **Cause:** `strict` doesn't enable `ignore-without-code`, and mypy takes two comments as a whole file's settings.
    - **Fix:** `enable_error_code = ignore-without-code` in `mypy.ini`. The guard refuses a `# mypy: ` line and a
      `# type: ignore` on a line of its own, anywhere in the repository. The comment at the probe names the modules
      as mypy does, `counted_reads` and `collection_bake`.
    - **Also covered:** a bare `# type: ignore` before a module's first statement hides every error of the file, even
      with `ignore-without-code` on (measured with mypy 2.4.1, at column 0, indented, after a shebang and spaced
      otherwise). The guard's second form refuses it. No such line or bare ignore is in the repository.
  - Questioned by TST-64 (2026-12-05).
- [x] **TST-62 · The check of the docs tests' command finds a reader of the docs only through `from docs_text import` · follows AGT-4, generation 2** · `tests/test_docs.py:360-366` · confirmed · found 2026-12-05 by a reviewer (Opus)
  - **Defect.** AGT-4's resolution: "the test takes the files from what they import, so a new reader counts by
    itself". A file that writes `import docs_text` and calls `docs_text.read` isn't found.
  - **Scenario.** A new test file reads a README that way. The command in `blender-check` leaves it out, the check
    passes, and a change of that README shows its break only in the final check.
  - **Fix.** Count `import docs_text` too, with any `docs_text.<name>` outside `READ_NO_DOC`.
  - **Resolution: done** (2026-12-05).
    - **Test:** five cases of a reader found by what it takes from `docs_text`. The case of `import docs_text` with
      `docs_text.read` failed first.
    - **Cause:** `_reads_a_doc` parsed only `from docs_text import`.
    - **Fix:** with a line `import docs_text`, each `docs_text.<name>` counts too, and the docstring says so.
    - **Also covered:** `tests/test_review.py` is the one file with that import, and it reads the docs the other way
      too, so the docs tests' command didn't change.
- [x] **TST-63 · The check of the table by model sums its columns by position, from a header it never compares with the template's** · `tests/review_text.py:83-87, 113-118` · confirmed · found 2026-12-05 by a reviewer (Opus)
  - **Defect.** `by_model_rows` skips the header row unread, and `BY_MODEL_HEADER` is used only by the test's sample.
  - **Scenario.** A column is added after Time in the template and REVIEW.md together. Its Total is never checked, and
    every test passes.
  - **Fix.** The check compares the header row it skips with `BY_MODEL_HEADER`, which matches the template's.
  - **Resolution: done** (2026-12-05).
    - **Test:** a sample with a column added to its header, and a test that TEMPLATE.md's header row is the one the
      check sums by. Both failed first.
    - **Cause:** the check skipped the header row and summed by position.
    - **Fix:** the check compares the header's cells with the columns it sums, before any sum, and stops there on a
      mismatch. A table with no rows has its header checked too.
    - **Also covered:** REVIEW.md's header row is pinned to the template's already.
- [x] **AGT-59 · The rule on changes after the converging round has no end, and so takes in the fixes after a failed final check · follows AGT-53, generation 5** · `.claude/skills/project-code-review/SKILL.md:213-215` · confirmed · found 2026-12-05 by a reviewer (Opus)
  - **Defect.** "any change ... goes to a review, whatever it comes from". The `blender-check` skill (168-171) has the
    lead recommend another review or only the suites again after a failed final check, and the user decide.
  - **Scenario.** A test fails alone in the final check. Step 7 sends its fix to the Opus rounds without asking the
    user, against the `blender-check` skill.
  - **Fix.** Generation 5, so the claim gets smaller: the rule runs until the lead reports that the reviews converged.
  - **Resolution: done** (2026-12-05).
    - **Test:** none of its own, as a fix of instructions alone (the user, 2026-12-05); the docs tests ran on it.
    - **Cause:** the rule gave no end.
    - **Fix:** step 7: the rule ends with the report that the reviews converged, and after a failed final check the
      `blender-check` skill says what follows.
    - **Also covered:** no other text runs the rule past the report.
  - Note (2026-12-07): the review process aligned with `substance-designer-mcp`'s main, at the user's word, brought back
    that repository's text over this fix, which no longer stands.
- [x] **AGT-60 · The developer's report asks for no choice made in the user's name** · `.claude/agents/developer.md:107-123` · confirmed · found 2026-12-05 by a reviewer (Opus)
  - **Defect.** The lead records the choices a developer makes in the user's name, and the report's list asks for none.
  - **Scenario.** On a step of the plan, the developer chooses how to do something, and the choice never reaches the
    user's report at the convergence.
  - **Fix.** A report item: the choices made in the user's name, with their reason.
  - **Resolution: done** (2026-12-05).
    - **Test:** none of its own, as a fix of instructions alone (the user, 2026-12-05); the docs tests ran on it.
    - **Cause:** the report's list was written before the lead recorded the developer's choices.
    - **Fix:** `developer.md`'s Report asks for each choice made in the user's name, with its reason: one on a finding
      goes in its resolution, one on a step in PLAN.md, where the lead copies it.
    - **Also covered:** the `address-review` skill's Recording decisions says the same.
  - Questioned by AGT-64 (2026-12-05).
- [x] **AGT-61 · Rewriting the lead's record leaves no "Questioned by" line on the entries AGT-44 rewrote, and the rule asks for a quote that finding doesn't hold · follows AGT-50, generation 2** · `.claude/skills/project-code-review/SKILL.md:88-90`, `.claude/skills/project-code-review/TEMPLATE.md:12-13`, `REVIEW.md` (TST-41, AGT-35) · confirmed · found 2026-12-05 by a reviewer (Opus)
  - **Defect.** The rule: an entry rewritten so "has a 'Questioned by' line ... naming the finding that quotes the old
    text". TST-41 and AGT-35, which AGT-44 rewrote, have no such line, and AGT-44 quotes neither old text. Log entries
    and rows of the table by model, which AGT-44 and AGT-47 rewrote, have no place for such a line.
  - **Scenario.** A later reviewer reads TST-41 and can't tell it was rewritten, or by which finding.
  - **Fix.** The lead adds the two lines. The rule names the finding, not a quote, as git keeps the old text, and
    covers the entries of findings.
  - **Resolution: done** (2026-12-05).
    - **Test:** none of its own, as a fix of instructions alone (the user, 2026-12-05); the docs tests ran on it.
    - **Cause:** AGT-50's rule asked for a quote, and the record it described wasn't checked against it.
    - **Fix:** the lead added "Questioned by AGT-44" under TST-41 and AGT-35. The review skill and TEMPLATE.md's
      header: the entry of a finding rewritten so gets a "Questioned by" line naming that finding, and git keeps the
      old text. The lead copied the header's paragraph into REVIEW.md.
    - **Also covered:** TEMPLATE.md's comment beside "Questioned by", and the `address-review` skill's Show the plan
      first.
  - Note (2026-12-07): the review process aligned with `substance-designer-mcp`'s main, at the user's word, brought back
    that repository's text over this fix, which no longer stands.
- [x] **AGT-62 · *Measured* names two places for a probe, where the lead's own probes run in neither · follows AGT-51, generation 2** · `.claude/skills/project-code-review/TEMPLATE.md:20-21`, `.claude/skills/project-code-review/SKILL.md:28-30` · confirmed · found 2026-12-05 by a reviewer (Opus)
  - **Defect.** *Measured*: a probe "in Blender or, for the tooling, in plain Python". The same skill has the lead
    probe in its own session what its hooks do and what its tools return, which is neither.
  - **Scenario.** A probe of what Read returns settles a finding, and neither mark fits it.
  - **Fix.** Generation 2 on a definition: the place goes, "the lead agent's scratch probe showed it".
  - **Resolution: done** (2026-12-05).
    - **Test:** none of its own, as a fix of instructions alone (the user, 2026-12-05); the docs tests ran on it.
    - **Cause:** AGT-51's fix named the two places it knew.
    - **Fix:** *Measured*: "the lead agent's scratch probe showed it", in TEMPLATE.md's header, which the lead copied
      into REVIEW.md, and the review skill's opening, which points to Who settles what for where a probe runs.
    - **Also covered:** TEMPLATE.md's log line **How:** names the probes without a place.
- [x] **AGT-63 · Reading a copy of the user's `.blend` doesn't stop the loop, but a copy of its textures' folder does** · `.claude/skills/delegate/SKILL.md:59-60` · confirmed · found 2026-12-05 by a reviewer (Opus)
  - **Defect.** The list stops the loop for "anything touching ... their other files outside the repository" but a
    copy of the `.blend`. The `blender-check` skill copies its textures' folder too, when they aren't packed.
  - **Scenario.** A probe on a `.blend` with textures not packed stops the loop, and one with packed textures doesn't.
  - **Fix.** The exception covers the copy of the textures' folder too.
  - **Resolution: done** (2026-12-05).
    - **Test:** none of its own, as a fix of instructions alone (the user, 2026-12-05); the docs tests ran on it.
    - **Cause:** the exception named the `.blend` alone.
    - **Fix:** a copy of its textures' folder, when they aren't packed, doesn't stop the loop either.
    - **Also covered:** the `blender-check` skill's How a probe runs is the only text that copies them.
- [x] **TST-64 · The comment on the guard says more about mypy than mypy does · follows TST-61, generation 2** · `tests/test_types.py:63-66` · confirmed · found 2026-12-05 by a reviewer (Opus)
  - **Defect.** "mypy then reports nothing in the file": true of a bare ignore only; a coded one gets one `[syntax]`
    error. "Elsewhere such a line silences nothing": inside a statement over several lines, such a line silences that
    statement's errors (mypy's `span_from_context`).
  - **Scenario.** Someone narrows the guard on the comment's reason, and lets such a line through.
  - **Fix.** "a bare `# type: ignore`", and the second sentence dropped or made true.
  - **Resolution: done** (2026-12-05).
    - **Test:** none, as the claim was narrowed.
    - **Cause:** the comment generalised from a bare ignore before the first statement.
    - **Fix:** the docstring of the new `_sets_the_whole_file` says "a bare `# type: ignore` on a line of its own
      before the file's first statement", drops the false sentence, and says the check refuses such a line anywhere,
      as `python.md`'s mark goes on the line mypy reports.
    - **Also covered:** no other comment makes the claim.
- [x] **TST-65 · A file saved with a byte-order mark hides its first line from the guard** · `tests/test_types.py:69` · confirmed · found 2026-12-05 by a reviewer (Opus)
  - **Defect.** `read_text(encoding="utf-8")` keeps U+FEFF at the text's start, so `^# mypy: ` can't match line 1.
    mypy strips it before it reads such a line.
  - **Scenario.** An editor saves a file with a BOM and `# mypy: disable-error-code="explicit-any"` on its first
    line. mypy lets an `Any` through, and the guard passes.
  - **Fix.** `encoding="utf-8-sig"`.
  - **Resolution: done** (2026-12-05).
    - **Test:** `test_the_check_of_a_files_own_settings_finds_them`, six sample files; the one with a BOM before a
      `# mypy:` line failed first. Measured first with mypy 2.4.1: such a file let an `Any` through.
    - **Cause:** the `utf-8` codec keeps U+FEFF, so the first line's `# mypy: ` can't match.
    - **Fix:** `_sets_the_whole_file` reads with `utf-8-sig`, and the sections test uses it. The test writes the BOM
      as an escape, so a tool that strips it can't blind the case.
    - **Also covered:** no other reader of Python files in `tests/` matches line starts.
  - Questioned by TST-68 (2026-12-05).
- [x] **TST-66 · `expected` in the test of the probe is typed wider than true** · `tests/test_types.py:115-117` · confirmed · found 2026-12-05 by a reviewer (Opus)
  - **Defect.** A match group is `str | Any` in typeshed, so `expected` is inferred `set[tuple[str, str | Any]]`.
  - **Scenario.** mypy checks nothing that reads it.
  - **Fix.** `expected: set[tuple[str, str]]`.
  - **Resolution: done** (2026-12-05).
    - **Test:** mypy, strict, which an inferred `str | Any` doesn't fail.
    - **Cause:** a match group is `str | Any` in typeshed.
    - **Fix:** `expected: set[tuple[str, str]]`.
    - **Also covered:** the other match groups of the changed functions go into annotated values.
- [x] **TST-67 · AGENTS.md says nothing from the reviews goes in PLAN.md, where the questions the reviews raise for the user wait there** · `AGENTS.md:14-16`, `.claude/skills/delegate/PLAN_TEMPLATE.md:5-6`, `.claude/rules/docs.md:33` · confirmed · found 2026-12-05 by a reviewer (Opus)
  - **Defect.** "Whatever comes from the reviews stays in REVIEW.md and never goes in PLAN.md". Every question for the
    user waits in PLAN.md (AGENTS.md, the user's rule), a won't fix and a move to ROADMAP.md among them, and an
    Unspecified item left to the user.
  - **Scenario.** A lead keeps a reviewer's Unspecified item for the user out of PLAN.md, by the template's comment.
    Step 7's one message, built from what waits in PLAN.md, leaves it out.
  - **Fix.** The sentences say the rounds, their findings and the lead's decisions on them stay in REVIEW.md, and the
    questions they raise for the user, and the user's answers, are in PLAN.md.
  - **Resolution: done** (2026-12-06).
    - **Test:** none of its own, as a fix of instructions alone (the user, 2026-12-05); the docs tests ran on it.
    - **Cause:** the rule was written as absolute, beside the rule that every question for the user waits in PLAN.md.
    - **Fix:** AGENTS.md, PLAN_TEMPLATE.md's comments and `.claude/rules/docs.md`: the rounds, their findings and the
      lead's decisions on them stay in REVIEW.md; the questions the reviews raise for the user, and the user's
      answers, are in PLAN.md. The template's Waiting for the user names a won't fix, a finding to move and an
      Unspecified item left to the user.
    - **Also covered:** README.md's row on PLAN.md and the `delegate` skill already agree.
  - Questioned by TST-107 (2026-12-06).
- [x] **AGT-65 · The `delegate` skill adds "a risk found" to PLAN.md, which has no section for it** · `.claude/skills/delegate/SKILL.md:49` · confirmed · found 2026-12-05 by a reviewer (Opus)
  - **Defect.** "a risk found and the lead's choices are added". The template's five sections have none for a risk,
    and Where things stand is replaced at each commit.
  - **Scenario.** The lead adds a section of risks, against the user's five, or writes the risk where the next commit
    drops it.
  - **Fix.** The risk goes in the step it concerns.
  - **Resolution: done** (2026-12-06).
    - **Test:** none of its own, as a fix of instructions alone (the user, 2026-12-05); the docs tests ran on it.
    - **Cause:** the sentence predates the five sections.
    - **Fix:** "A risk found goes in the step it concerns, and the lead's choices in What the lead decided alone".
    - **Also covered:** no other mention of a risk in the skills or the template.
  - Questioned by AGT-71 (2026-12-06).
- [x] **AGT-66 · The review skills allow a finding located in PLAN.md, whose entry would point into it** · `.claude/skills/project-code-review/SKILL.md:88`, `.claude/skills/address-review/SKILL.md:33` · confirmed · found 2026-12-05 by a reviewer (Opus)
  - **Defect.** The exception for "a finding in the lead's own record, REVIEW.md or PLAN.md". A finding's location
    stays in REVIEW.md after the squash, and no file that outlives the branch points into PLAN.md (AGENTS.md).
  - **Scenario.** The lead records a finding located in PLAN.md, and its entry names PLAN.md after the merge.
  - **Fix.** A finding's location is never PLAN.md: the lead's own record a finding can be about is REVIEW.md, and the
    lead corrects PLAN.md without one.
  - **Resolution: done** (2026-12-06).
    - **Test:** none of its own, as a fix of instructions alone (the user, 2026-12-05); the docs tests ran on it.
    - **Cause:** the exception named both of the lead's records.
    - **Fix:** the review skill and the `address-review` skill: the exception is a finding in REVIEW.md; a finding is
      never located in PLAN.md, and the lead corrects PLAN.md without one.
    - **Also covered:** TEMPLATE.md's header names only "this file's own text".
- [x] **TST-68 · The check of which test files read the docs misses a first line hidden by a byte-order mark · follows TST-65, generation 2** · `tests/docs_text.py:35`, `tests/test_docs.py:363-368` · confirmed · found 2026-12-05 by a reviewer (Opus)
  - **Defect.** `_reads_a_doc` matches line starts in texts that `docs_text.read` gives with the `utf-8` codec, which
    keeps U+FEFF. TST-65's **Also covered** says no other reader of Python files in `tests/` matches line starts.
  - **Scenario.** A new test file is saved with a BOM, its first line `from docs_text import read`. The check passes
    without it in the docs tests' command, and a change of a doc shows its break only in the final check.
  - **Fix.** `encoding="utf-8-sig"` in `docs_text.read`.
  - **Resolution: done** (2026-12-06).
    - **Test:** `test_a_reader_of_the_docs_saved_with_a_byte_order_mark_is_found`, a sample file with a BOM before
      `from docs_text import read`, read through `read`. It failed first.
    - **Cause:** `read` decoded with `utf-8`, which keeps the mark before line 1.
    - **Fix:** `read` decodes with `utf-8-sig`, and its docstring says why. Every reader through it is covered.
    - **Also covered:** the other readers of files in `tests/` that match at a line start fail loudly on a mark: the
      frontmatter, TEMPLATE.md's diff commands, the pins and the hook's JSON.
- [x] **AGT-68 · A finding's fix is named a choice whose only home is the log, where every entry and resolution carries its Fix · follows AGT-64, generation 3** · `.claude/skills/project-code-review/TEMPLATE.md:110-111`, `AGENTS.md:15-16`, `.claude/skills/address-review/SKILL.md:186-187` · confirmed · found 2026-12-06 by a reviewer (Opus)
  - **Defect.** "such as a finding's fix", "and only here, not in a finding's resolution". Every entry has its
    **Fix.** and every resolution its **Fix:**.
  - **Scenario.** Read one way, the thirteenth round's own choices for AGT-65 and AGT-66 are in no log line and the
    report misses them; read the other, the log lists every fix twice.
  - **Fix.** As AGT-67's, and "a finding's fix" and "not in a finding's resolution" go.
  - **Resolution: done** (2026-12-06).
    - **Test:** none of its own, as a fix of instructions alone (the user, 2026-12-05); the docs tests ran on it.
    - **Cause:** AGT-64's fix named a fix a decision only the log records.
    - **Fix:** AGT-67's. "a finding's fix", "only here, not in a finding's resolution" and "Its one home is the review
      log" left AGENTS.md, TEMPLATE.md and `address-review`.
    - **Also covered:** a search for those words, and for "one home" and "round that reviews", finds none left.
- [x] **AGT-70 · The report at the convergence takes the Decided by the lead lines of every branch** · `.claude/skills/project-code-review/SKILL.md:222` · confirmed · found 2026-12-06 by a reviewer (Opus)
  - **Defect.** The thirteenth round decided the report takes this branch's rounds only, and step 7 still reads the
    lines of REVIEW.md's log, which keeps an earlier branch's rounds until a cleanup.
  - **Scenario.** On the next branch, the report gives this branch's decisions as its own.
  - **Fix.** As AGT-67's: this branch's entries.
  - **Resolution: done** (2026-12-06).
    - **Test:** none of its own, as a fix of instructions alone (the user, 2026-12-05); the docs tests ran on it.
    - **Cause:** step 7 named REVIEW.md's log without the branch.
    - **Fix:** AGT-67's: step 7 reads this branch's entries of REVIEW.md.
    - **Also covered:** no other text reads the log for the report.
- [x] **AGT-71 · Two sentences sort the lead's choices by another test than on the reviews or outside them · follows AGT-64 and AGT-65, generation 3** · `.claude/skills/delegate/SKILL.md:49-50`, `.claude/skills/address-review/SKILL.md:186` · confirmed · found 2026-12-06 by a reviewer (Opus)
  - **Defect.** "the lead's choices in What the lead decided alone", read alone, sends every choice to PLAN.md. "a
    choice made during the reviews" is a matter of time: a developer's choice on a step is made during them too.
  - **Scenario.** A lead files a choice on a step in REVIEW.md, or one on a finding in PLAN.md.
  - **Fix.** "the lead's choices outside the reviews", and "a choice on the reviews".
  - **Resolution: done** (2026-12-06).
    - **Test:** none of its own, as a fix of instructions alone (the user, 2026-12-05); the docs tests ran on it.
    - **Cause:** the sentences predate the rule that sorts the choices by the reviews.
    - **Fix:** the `delegate` skill: "the lead's choices outside the reviews in What the lead decided alone", and its
      loop: "A choice on the reviews stays in REVIEW.md, and any other goes in PLAN.md". `address-review`: "a choice on
      the reviews stays in `REVIEW.md` (AGENTS.md)".
    - **Also covered:** no "during the reviews" is left.
- [x] **AGT-72 · The reviewer's file calls an Unspecified item a gap for the lead to raise with the user, where the lead may take it itself** · `.claude/agents/reviewer.md:131-132` · confirmed · found 2026-12-06 by a reviewer (Opus)
  - **Defect.** "That is a gap in the docs for the lead to raise with the user". Step 8 of the review skill has the
    lead take one itself, in the round's log, or leave it to the user.
  - **Scenario.** A reviewer reads its Unspecified items as questions the user will be asked, and frames them so.
  - **Fix.** "a gap in the docs, which the lead decides or raises with the user".
  - **Resolution: done** (2026-12-06).
    - **Test:** none of its own, as a fix of instructions alone (the user, 2026-12-05); the docs tests ran on it.
    - **Cause:** the sentence predates step 8's rule that the lead may take an Unspecified item itself.
    - **Fix:** `reviewer.md`: "That is a gap in the docs, which the lead decides or raises with the user, not a
      defect."
    - **Also covered:** step 8 and the reviewer's Report section agree.
  - Note (2026-12-07): the review process aligned with `substance-designer-mcp`'s main, at the user's word, brought back
    that repository's text over this fix, which no longer stands.
- [x] **AGT-74 · The address-review skill sends each of the lead's own choices to a line of a round's log, where AGENTS.md allows the resolution too · follows AGT-67 and AGT-69, generation 4** · `.claude/skills/address-review/SKILL.md:187-189` · confirmed · found 2026-12-06 by a reviewer (Opus)
  - **Defect.** "The lead's own goes in the line of the round's log that holds it (TEMPLATE.md)". A choice the lead
    takes while a round's findings are being fixed comes after that round's log is committed.
  - **Scenario.** The lead holds such a choice for the next round's log, and a compaction before that round loses it.
  - **Fix.** Generation 4: the sentence goes, and AGENTS.md's "each in the round's log or in the finding's resolution"
    governs.
  - **Resolution: done** (2026-12-06).
    - **Test:** none of its own, as a fix of instructions alone (the user, 2026-12-05); the docs tests ran on it.
    - **Cause:** AGT-67's fix routed the lead's own choices to one kind of place.
    - **Fix:** the sentence went from Recording decisions, and AGENTS.md's rule governs.
    - **Also covered:** no other place sends the lead's own choice to a single line.
- [x] **AGT-75 · The won't fix form names the user's reason, where the user often only agrees to the lead's · follows AGT-73, generation 5** · `.claude/skills/address-review/SKILL.md:157-158` · confirmed · found 2026-12-06 by a reviewer (Opus)
  - **Defect.** "with the user's reason after it". Recording decisions in the same skill says "the reason the user gave
    or agreed to".
  - **Scenario.** The lead proposes a won't fix for its cost, and the user answers "ok". Read literally, the resolution
    gets no reason, and a later recheck has nothing to check.
  - **Fix.** Generation 5, so the claim gets smaller: "with its reason after it".
  - **Resolution: done** (2026-12-06).
    - **Test:** none of its own, as a fix of instructions alone (the user, 2026-12-05); the docs tests ran on it.
    - **Cause:** AGT-73's fix named the user's reason, where the user may only agree to the lead's.
    - **Fix:** "with its reason after it", the reason the user gave or agreed to, as Recording decisions says.
    - **Also covered:** no other place names the user's reason for a won't fix.
- [x] **TST-69 · REVIEW.md names a step of PLAN.md, and what PLAN.md quotes** · `REVIEW.md` (the sixteenth round's log) · confirmed · found 2026-12-06 by two reviewers (Opus)
  - **Defect.** "step 11's round of the entire branch", and "quoted in PLAN.md's Answered by the user". No skill has a
    step 11, and PLAN.md is deleted at the merge (AGENTS.md, Every branch has a PLAN.md).
  - **Scenario.** After the merge, a reader finds no step 11 anywhere.
  - **Fix.** The lead rewords its own record.
  - **Resolution: done** (2026-12-06).
    - **Test:** none, as a fix of the lead's record.
    - **Cause:** the lead wrote the log in the plan's terms again.
    - **Fix:** "a round of the entire branch comes next", and "in the plan's answers".
    - **Also covered:** a search of every file that outlives the branch for a plan's step, question or unit finds no
      other.
  - Questioned by TST-79 (2026-12-06).
- [x] **TST-70 · ROADMAP.md and AGENTS.md say the shape key plan file becomes the next branch's PLAN.md, without its findings going back to REVIEW.md or the template's form** · `ROADMAP.md:56`, `AGENTS.md:78-79` · confirmed · found 2026-12-06 by a reviewer (Opus)
  - **Defect.** Item 2's Approach and AGENTS.md's exception say the file becomes that branch's PLAN.md. The file holds
    findings, which belong in REVIEW.md, and was written before the five sections. The file's own opening says both
    things, and these two sentences don't.
  - **Scenario.** The next branch's lead follows item 2, renames the file, and the findings are counted nowhere and
    lost at that branch's merge.
  - **Fix.** Both say it becomes PLAN.md in the template's form, with its findings going back to REVIEW.md.
  - **Resolution: done** (2026-12-06).
    - **Test:** none of its own, as a fix of instructions alone (the user, 2026-12-05); the docs tests ran on it.
    - **Cause:** the two sentences predate the template and the rule on the reviews' records.
    - **Fix:** ROADMAP.md's item 2 and AGENTS.md's exception say the file becomes PLAN.md in the template's form, its
      findings going back into REVIEW.md with their IDs.
    - **Also covered:** the plan file's own opening says both.
- [x] **TST-71 · The check of a resolution's wording can read a quote in the Defect or Scenario instead of the resolution line** · `tests/review_text.py:279` · confirmed · found 2026-12-06 by a reviewer (Opus)
  - **Defect.** `re.search(r"\*\*Resolution\b", entry)` takes the first `**Resolution` anywhere in the entry. AGT-73's
    Scenario quotes one before its real resolution line.
  - **Scenario.** A resolution line `**Resolution: fixed**` after such a quote passes the check.
  - **Fix.** Match a resolution list item only, with a case of a quote before a wrong resolution line.
  - **Resolution: done** (2026-12-06).
    - **Test:** a sample entry, BAK-11, whose Scenario quotes `**Resolution: done**` before a resolution line
      `**Resolution: fixed**`. It wasn't reported before the fix.
    - **Cause:** the check took the first `**Resolution` anywhere in the entry.
    - **Fix:** `unworded` matches only a resolution list item, `(?m)^[ \t]+- (\*\*Resolution\b)`, and reads the wording
      from there. The developer chose `[ \t]+` over `\s+`, so a match can't span a blank line.
    - **Also covered:** `unquestioned` already anchors on its list item, and every checked entry of REVIEW.md has such a
      line.
- [x] **TST-72 · `test_lint.py` holds `tomllib.load`'s result as an implicit `Any`** · `tests/test_lint.py:31-32` · confirmed · found 2026-12-06 by a reviewer (Opus)
  - **Defect.** `ruff = tomllib.load(f)` is `dict[str, Any]`. `.claude/rules/python.md`, Typing, item 6 types parsed
    data as `object`, as the tooling does for every parsed JSON.
  - **Scenario.** mypy checks nothing that reads `ruff`.
  - **Fix.** `ruff: dict[str, object] = tomllib.load(f)`.
  - **Resolution: done** (2026-12-06).
    - **Test:** none fails without it, as mypy takes a library's `Any` without a word (`ANY_PROBE`'s
      `json.loads` line, in `tests/test_types.py`); mypy, strict, checks the reads of `ruff` against `object`.
    - **Cause:** a parser's result held untyped.
    - **Fix:** `ruff: dict[str, object] = tomllib.load(f)`.
    - **Also covered:** the only `tomllib` read in the repository.
  - Questioned by TST-78 (2026-12-06).
- [x] **TST-73 · `run_tests.main` is typed to return `None`, where it never returns** · `run_tests.py:33` · confirmed · found 2026-12-06 by a reviewer (Opus)
  - **Defect.** Every path raises or calls `sys.exit`, so `NoReturn` is true.
  - **Scenario.** mypy doesn't report code written after a call of `main()`.
  - **Fix.** `-> NoReturn`.
  - **Resolution: done** (2026-12-06).
    - **Test:** mypy, strict.
    - **Cause:** `main` was typed for a return it never makes.
    - **Fix:** `run_tests.main` returns `NoReturn`, and so does the `RunTests` Protocol, which mypy accepts: the
      developer's choice, so the Protocol matches the script.
    - **Also covered:** no other function of the tooling that never returns is typed `None`.
- [x] **TST-74 · A comment gives the hook's size of a whole Read with `cat -n`'s padded numbers · follows AGT-29, generation 2** · `tests/test_large_reads.py:366-368` · confirmed · found 2026-12-06 by a reviewer (Opus)
  - **Defect.** "about 135 KB". The file is `"x\n" * 15_000`, and the hook sizes each line with its number unpadded:
    about 109 KB. 135 KB is `cat -n`'s size, which the docstring's measurement says Read doesn't use.
  - **Scenario.** A reader checking the sizes against the comment is misled.
  - **Fix.** "about 109 KB".
  - **Resolution: done** (2026-12-06).
    - **Test:** measured with the hook's `_returned` on `"x\n" * 15_000`: 108,900 bytes.
    - **Cause:** AGT-29's fix kept the old figure.
    - **Fix:** "about 109 KB".
    - **Also covered:** the file's other size figures hold.
- [x] **TST-75 · AGENTS.md says the hooks keep large reads out of the lead's context, where two PyCharm tools pass outside them** · `AGENTS.md:159-166`, `.claude/settings.json` · confirmed · found 2026-12-06 by a reviewer (Opus)
  - **Defect.** `mcp__pycharm__read_notebook` and `mcp__pycharm__execute_terminal_command` read or run outside the
    hook's matchers and the Bash cap. No session has called either, and no notebook is in the repository.
  - **Scenario.** The lead reads a big notebook, or runs a command through PyCharm's terminal, and its whole output
    reaches the context.
  - **Fix.** AGENTS.md names the reading tools the hooks cover, by pointing to the docstring's list.
  - **Resolution: done** (2026-12-06).
    - **Test:** none of its own, as a fix of instructions alone (the user, 2026-12-05); the docs tests ran on it.
    - **Cause:** the paragraph claimed all large reads.
    - **Fix:** "Their rules, and the tools they watch: the docstring of `.claude/hooks/large_reads.py`. A tool it
      doesn't name, such as PyCharm's `read_notebook`, passes unchecked."
    - **Also covered:** the limits `test_hook_docs.py` pins are unchanged.
- [x] **AGT-76 · No text says the lead copies a change of TEMPLATE.md's header into REVIEW.md** · `.claude/agents/developer.md:89-90, 99-100` · confirmed · found 2026-12-06 by a reviewer (Opus)
  - **Defect.** `test_review_md_explains_itself_as_the_template_does` pins REVIEW.md's header to TEMPLATE.md's, and the
    developer never writes REVIEW.md. AGT-50, AGT-51, AGT-61 and AGT-62 each needed the lead to copy the header.
  - **Scenario.** A developer fixes TEMPLATE.md's header, its docs tests fail, and it reports a blocker or writes
    REVIEW.md against its file.
  - **Fix.** One clause: that test fails until the lead copies the header in the same commit, and the developer reports
    the failure as expected, with the new text.
  - **Resolution: done** (2026-12-06).
    - **Test:** none of its own, as a fix of instructions alone (the user, 2026-12-05); the docs tests ran on it.
    - **Cause:** the copy was done four times and written nowhere.
    - **Fix:** `developer.md`, Leave these to the lead, and the review skill's REVIEW.md: append or create say it.
    - **Also covered:** the lead copied this unit's header changes into REVIEW.md.
  - Questioned by AGT-82 (2026-12-06).
- [x] **AGT-77 · The skills give opposite rules for a fixed finding whose test fails alone in the final check · follows AGT-50, generation 2** · `.claude/skills/project-code-review/SKILL.md:87-88, 149-150`, `.claude/skills/project-code-review/TEMPLATE.md:11-12` · confirmed · found 2026-12-06 by a reviewer (Opus)
  - **Defect.** The review skill: never rewrite an entry, and don't uncheck a resolution that isn't satisfactory. The
    `address-review` skill's step 4 unchecks it and adds a note, and `blender-check` writes "a new finding or a
    reopened one".
  - **Scenario.** Two leads record the same failure differently, by the file they read last.
  - **Fix.** The review skill and TEMPLATE.md's header name the reopen after a failed final check as an exception,
    pointing to `address-review` step 4, and `blender-check` drops "a new finding or".
  - **Resolution: done** (2026-12-06).
    - **Test:** none of its own, as a fix of instructions alone (the user, 2026-12-05); the docs tests ran on it.
    - **Cause:** AGT-50's fix named one exception, and the reopen was a second.
    - **Fix:** the review skill and TEMPLATE.md's header name two cases, the reopen after a failed final check pointing
      to `address-review` step 4; step 2 and step 5 point to them; `blender-check` reopens the finding whose test it is.
      The lead copied the header's paragraph into REVIEW.md.
    - **Also covered:** a test that fails alone but guards no fixed finding was left without a line in `blender-check`:
      AGT-80.
  - Questioned by AGT-81 (2026-12-06).
  - Note (2026-12-07): the review process aligned with `substance-designer-mcp`'s main, at the user's word, brought back
    that repository's text over this fix, which no longer stands.
- [x] **AGT-79 · The table by model calls its tokens what each round cost, where the figure is an agent's context at its end** · `.claude/skills/project-code-review/TEMPLATE.md` (Reviews by model), `README.md:82` · measured · found 2026-12-06 by a reviewer (Opus)
  - **Defect.** "The figures are the usage each agent's completion notice gives", and README.md says REVIEW.md keeps
    "what each round cost". For a resumed developer, the row takes the growth since its previous notice.
  - **Scenario.** Probe: an agent that made ten tiny Bash calls reported 21,262 tokens, about one context, not ten. The
    figure is the context's size at the end, not the tokens the run cost, and a resumed run's row is only its growth.
  - **Fix.** The explanation says what the figure measures, and README.md doesn't call it the cost.
  - **Resolution: done** (2026-12-06).
    - **Test:** none of its own, as a fix of instructions alone (the user, 2026-12-05); the docs tests ran on it.
    - **Cause:** the table was written as a record of cost, and the figure was never measured.
    - **Fix:** TEMPLATE.md's explanation, which the lead copied into REVIEW.md: the Tokens are the agents' contexts at
      their end, not what the run cost, with the measurement; a resumed developer's row is its context's growth.
      README.md's row names the time and tokens of each round's agents.
    - **Also covered:** `address-review`'s After a group says "with its tokens and time", not its cost.
- [x] **AGT-80 · The `blender-check` skill has no line for a test that fails alone in the final check but guards no fixed finding** · `.claude/skills/blender-check/SKILL.md` (When the final check fails) · confirmed · found 2026-12-06 by the developer (Opus)
  - **Defect.** AGT-77's fix has the lead reopen "the finding whose test it is". An older test, or one that guards no
    finding, fails alone too.
  - **Scenario.** Such a test fails in the final check, and the skill gives the lead no step: the review skill's rule
    would make it a new finding, which `blender-check` no longer says.
  - **Fix.** `blender-check` says a test that guards no fixed finding becomes a new finding.
  - **Resolution: done** (2026-12-06).
    - **Test:** none of its own, as a fix of instructions alone (the user, 2026-12-05); the docs tests ran on it.
    - **Cause:** AGT-77's fix named the reopen alone, and left no step for a test that guards no fixed finding.
    - **Fix:** `blender-check`'s It fails alone too: the lead reopens the fixed finding the test guards (the
      `address-review` skill, step 4) or, when it guards none, writes it as a new finding.
    - **Also covered:** it agrees with the review skill's two cases and with `address-review` step 4.
  - Note (2026-12-07): the review process aligned with `substance-designer-mcp`'s main, at the user's word, brought back
    that repository's text over this fix, which no longer stands.
- [x] **TST-76 · `requirements-dev.txt` says what mypy reports depends on four pins, where it reads pytest's types too** · `requirements-dev.txt:3-9`, `tests/test_types.py:37-45` · confirmed · found 2026-12-06 by a reviewer (Opus)
  - **Defect.** "Pinned: what mypy and ruff report depends on these four", while pytest stays `>=8,<10`. pytest ships
    `py.typed`, so mypy checks the tests' calls of pytest against pytest's own annotations. The test's name, "the
    checkers and what they read", says more than the four names it checks.
  - **Scenario.** A pytest 9.x release changes an annotation, such as the `bool` that `pytest.raises`'s `__exit__`
    returns, which keeps `_run`'s return reachable in `tests/test_run_tests.py`. `uv pip install -r
    requirements-dev.txt` takes it, and `test_mypy_strict_finds_nothing` fails with no change in the repository.
  - **Fix.** Pin pytest to the version installed, 9.2.0, as the four others, and add it to the names the test checks.
  - **Resolution: done** (2026-12-06).
    - **Test:** the pins test, with `pytest` among its names, failed with `{'pytest': None} != {'pytest': '9.2.0'}`,
      and passes with the pin.
    - **Cause:** pytest stayed on a range, and the test didn't check it, though mypy reads pytest's types.
    - **Fix:** `pytest==9.2.0` in `requirements-dev.txt`, whose comment says these five, as mypy reads the types of
      the stubs, numpy and pytest; `pytest` is among the test's names.
    - **Also covered:** the third-party modules the repository imports are the stubs' `bpy`, `bmesh` and `mathutils`,
      numpy and pytest, all five pinned. The packages pytest and mypy depend on stay unpinned, as only a lock file
      would pin them (AGENTS.md, Keep it simple).
- [x] **TST-77 · The test of the pins quotes the user's "Fix them" for mypy and ruff, which the lead pinned** · `tests/test_types.py:38-40` · confirmed · found 2026-12-06 by a reviewer (Opus)
  - **Defect.** "the user, 2026-12-04: "Fix them". What mypy reports depends on the stubs and numpy, and on mypy itself,
    and what ruff reports on ruff". The user's words were on the stubs and numpy. The seventeenth round's log records
    the pins of mypy and ruff as the lead's decision.
  - **Scenario.** An agent that wants mypy on a range again reads the quote as the user's own pin, and asks the user
    instead of weighing the lead's choice.
  - **Fix.** The quote stays with the stubs and numpy, and the comment says the lead pinned the others for the same
    reason.
  - **Resolution: done** (2026-12-06).
    - **Test:** none of its own, as a comment's fix; the docs tests ran.
    - **Cause:** the comment opened with the user's "Fix them" for all four pins.
    - **Fix:** the comment says the stubs and numpy are pinned on the user's word, and that the lead pinned mypy, ruff
      and pytest for the same reason.
    - **Also covered:** "Fix them" is in no other file but REVIEW.md and PLAN.md.
- [x] **TST-78 · TST-72's Test line says mypy, strict, guards its fix, which mypy doesn't fail without · follows TST-72, generation 2** · `REVIEW.md` (TST-72's resolution) · confirmed · found 2026-12-06 by a reviewer (Opus)
  - **Defect.** "**Test:** mypy, strict." mypy takes a library's `Any` without a word: `ANY_PROBE`'s line
    `f = json.loads("1")`, in `tests/test_types.py`, is not reported. So `ruff = tomllib.load(f)` passes it too.
  - **Scenario.** A reader takes the line for a guard, and a revert of the fix passes every test.
  - **Fix.** The lead narrows its own record, as TST-66's resolution reads.
  - **Resolution: done** (2026-12-06).
    - **Test:** none, as a fix of the lead's record.
    - **Cause:** the lead wrote "mypy, strict" without asking whether mypy fails without the fix.
    - **Fix:** "none fails without it, as mypy takes a library's `Any` without a word"; mypy, strict, checks the reads
      of `ruff` against `object`.
    - **Also covered:** TST-73's line holds, as its Protocol fails mypy on a revert. TST-44's was questioned already,
      by TST-48.
- [x] **AGT-81 · Step 2's exception reads as an order to add a new finding after a failed final check · follows AGT-77, generation 3** · `.claude/skills/project-code-review/SKILL.md:153-154` · confirmed · found 2026-12-06 by a reviewer (Opus)
  - **Defect.** "don't uncheck or rewrite the old entry, but after a failed final check (**REVIEW.md: append or
    create**): add a new finding (...) that names the old ID". The clause sits before the colon, so "after a failed
    final check: add a new finding" reads as one instruction, the opposite of the reopen it points to.
  - **Scenario.** A lead that reaches step 2 after a failed final check writes a new finding instead of unchecking the
    old one, and the same failure is recorded in two ways: AGT-77's scenario.
  - **Fix.** The lead's redesign, which makes the rule smaller (the round's log, Decided by the lead). A fixed finding
    whose test fails alone in the final check becomes a new finding that names it, and its entry gets a "Questioned
    by" line, as step 2 and the reviewer's rule for a regression already do. The second case goes from REVIEW.md:
    append or create, step 5 and TEMPLATE.md's header, and step 2 loses the clause. `blender-check` and the
    `address-review` skill's step 4 say so.
  - **Resolution: done** (2026-12-06).
    - **Test:** none of its own, as a fix of instructions alone (the user, 2026-12-05); the docs tests ran.
    - **Cause:** a chain of fixes on a second exception to never rewriting an entry, the reopen.
    - **Fix:** the review skill's REVIEW.md: append or create keeps the lead's own record as its one exception; step 2
      loses its clause, and step 5 points to the one case. TEMPLATE.md's header says "in one case", which the lead
      copied into REVIEW.md. The `address-review` skill's step 4 and `blender-check` have the lead write a test that
      fails alone in the final check as a new finding, naming the finding it guards, whose entry gets a "Questioned
      by" line.
    - **Also covered:** a search for "reopen", "unchecks", "open again", "two cases", "note under" and "below the
      note" in `.claude`, AGENTS.md, README.md and DECISIONS.md finds only DECISIONS.md's **Reopen if**. The `runner`'s
      file and the `delegate` skill don't describe the reopen. The developer's choice: `address-review` names the
      finding the test guards without "if any", as its tests are the findings' own.
  - Note (2026-12-07): the review process aligned with `substance-designer-mcp`'s main, at the user's word, undid part
    of this fix: the lead no longer rewrites its own record, and a test that fails in the final check reopens its
    finding.
- [x] **AGT-82 · The developer's file names a change of TEMPLATE.md's header alone as the test's expected failure, where the test compares its section titles and the table's explanation too · follows AGT-76, generation 2** · `.claude/agents/developer.md:100-102`, `.claude/skills/project-code-review/SKILL.md:95-96` · confirmed · found 2026-12-06 by a reviewer (Opus)
  - **Defect.** "A change of the header of the `project-code-review` skill's TEMPLATE.md fails
    `test_review_md_explains_itself_as_the_template_does`", and "A change of TEMPLATE.md's header goes into REVIEW.md's
    header". `explanations` in `tests/review_text.py` compares the header, every `## ` title and the explanation of
    the table by model.
  - **Scenario.** AGT-79's fix changed the table's explanation, not the header. A developer making such a change sees
    the test fail, and its file doesn't say the failure is expected: it reports a blocker, or writes REVIEW.md.
  - **Fix.** Both sentences name the three parts the test compares.
  - **Resolution: done** (2026-12-06).
    - **Test:** none of its own, as a fix of instructions alone (the user, 2026-12-05); the docs tests ran.
    - **Cause:** both sentences named the header alone, where `explanations` compares the header, every `## ` title
      and the explanation of the table by model.
    - **Fix:** `developer.md` names the three parts, and asks for the new text of each part changed; the review skill
      says a change of any of them goes into REVIEW.md in the same commit.
    - **Also covered:** no other text names the header test or what it compares.
  - Questioned by AGT-86 (2026-12-06).
- [x] **AGT-83 · The report at the convergence has an analyst list the lead's decisions, where the resolutions hold the developer's choices in the user's name too** · `.claude/skills/project-code-review/SKILL.md:225-229` · confirmed · found 2026-12-06 by a reviewer (Opus)
  - **Defect.** "It gives the decisions taken alone in the user's name (...) so an analyst lists the lead's decisions
    in those entries". The `address-review` skill's Recording decisions counts "A choice the lead or the developer
    makes in the user's name", and the developer's goes in its finding's resolution.
  - **Scenario.** An analyst briefed with "the lead's decisions" leaves out the resolutions' "the developer's choice"
    lines, and the user never sees those choices.
  - **Fix.** The analyst lists the choices taken in the user's name in those entries, the developer's included.
  - **Resolution: done** (2026-12-06).
    - **Test:** none of its own, as a fix of instructions alone (the user, 2026-12-05); the docs tests ran.
    - **Cause:** step 7 had the analyst list the lead's decisions alone.
    - **Fix:** the analyst lists the choices taken in the user's name in those entries, the developer's included.
    - **Also covered:** README.md's account of the loop says what the lead and the developer decided alone in the
      user's name. PLAN_TEMPLATE.md, the `delegate` skill and TEMPLATE.md's **Decided by the lead** are about the
      lead's own choices, and stay.
- [x] **TST-79 · The fourteenth round's log still names a section of PLAN.md, which TST-69's search called free of it · follows TST-69, generation 2** · `REVIEW.md` (the fourteenth round's log) · confirmed · found 2026-12-06 by an analyst (Sonnet)
  - **Defect.** "the user's answer on a finding is quoted in PLAN.md's Answered by the user", in the fourteenth round's
    Decided by the lead: the pointer TST-69 removed from the sixteenth round's log.
  - **Scenario.** After the merge, PLAN.md is gone, and the line points to nothing.
  - **Fix.** The lead rewords its own record, as TST-69's fix did.
  - **Resolution: done** (2026-12-06).
    - **Test:** none, as a fix of the lead's record.
    - **Cause:** TST-69's search looked for a plan's steps, questions and units, not its sections' names.
    - **Fix:** "is quoted in the plan's answers".
    - **Also covered:** the other mentions of PLAN.md's sections in REVIEW.md quote a finding's defect or name the
      rule, not where an answer is.
  - Questioned by TST-106 (2026-12-06).
- [x] **TST-80 · Two checks of docs that outlive the branch went with REVIEW.md's checks** · `tests/test_review.py:112-114, 236-239` · confirmed · found 2026-12-06 by a reviewer (Opus)
  - **Defect.** The counter check ran on TEMPLATE.md too: a prefix in its **IDs** without a 0 on its **Last used**
    failed. And the check that a doc copies no `git log` or `awk` command of the lookup ran on the review skill too.
    Both went with REVIEW.md's checks; what is left checks three fixed prefixes, and TEMPLATE.md alone.
  - **Scenario.** A new script's prefix goes in TEMPLATE.md's **IDs** but not in its **Last used**. A REVIEW.md made
    from the template then has no counter for it, against the skill's "starts every counter at 0", and no test fails.
  - **Fix.** The template's test checks that the prefixes of **IDs** and of **Last used** are the same, each at 0, and
    the copies-no-command check runs over the review skills too.
  - **Resolution: done** (2026-12-06), its second half.
    - **Test:** `test_no_review_skill_copies_the_lookups_commands`, over the three review skills. Before the fix, the
      skills added to the old check failed with "no command that runs the script". The new test failed on a skill
      given a copied `git log -p`, and passes on the skills.
    - **Cause:** the sweep to one doc moved the lookup's command to TEMPLATE.md. The check required that command in every doc it
      read, so the review skills left its list, and the check that they copy none of the lookup's commands went too.
    - **Fix:** `copied_commands(text)` in `tests/review_text.py`, used by `lookup_problems` and by the new test.
    - **Also covered:** the first half came back with REVIEW.md's tests (`test_the_header_counters_cover_every_finding` on the
      template). No other doc copies those commands.
  - Questioned by TST-106 (2026-12-06).
- [x] **TST-81 · The test of the files only the lead writes catches a name dropped from the list, not one added** · `tests/test_docs.py:38-43` · confirmed · found 2026-12-06 by a reviewer (Opus)
  - **Defect.** "so that the test pins that list", where `leads & {repo_texts' names} == set()` passes when another name
    joins `LEADS_OWN`. The test's name, "no check of the docs reads", also says more than `repo_texts()`.
  - **Scenario.** An agent adds ROADMAP.md to `LEADS_OWN`, as the lead checks its rows. ROADMAP.md loses every check of
    the docs, and the test passes.
  - **Fix.** Assert `set(LEADS_OWN) == leads`, and name the test after what it checks.
  - **Resolution: done** (2026-12-06).
    - **Test:** with ROADMAP.md added to `LEADS_OWN` for the test, the old assertion held and the new one failed.
      Restored, it passes.
    - **Cause:** the test intersected fixed names with `repo_texts()`, which catches a name dropped from the list,
      not one added.
    - **Fix:** `test_repo_texts_leaves_out_the_three_files_only_the_lead_writes` asserts that `LEADS_OWN` is exactly
      the three files.
    - **Also covered:** no other list of left-out files.
- [x] **TST-82 · AGENTS.md and DECISIONS.md state the same rules in full, each pointing to the other** · `DECISIONS.md:29-31, 36-38`, `AGENTS.md:101-120` · confirmed · found 2026-12-06 by a reviewer (Opus)
  - **Defect.** The user's Blender, and the tests that run while working, are written whole in both, against AGENTS.md,
    Say each thing in one doc. DECISIONS.md's copy of the tests already leaves out the tooling tests that read a
    changed file. DECISIONS.md's introduction has each entry stand on its own.
  - **Scenario.** A later fix cuts one copy to a pointer. If it cuts AGENTS.md's, agents lose a rule from the file they
    always load; if neither, reviewers raise the pair again.
  - **Fix.** One sentence says where a decision's instruction lives: the entry gives the decision and its reason, and
    points to the doc with the instruction. Trimming DECISIONS.md's entries to that takes the user's word.
  - **Resolution: done** (2026-12-06).
    - **Test:** none: docs.
    - **Cause:** DECISIONS.md's introduction had each entry stand on its own, so entries restated rules other docs
      hold.
    - **Fix:** DECISIONS.md's introduction: an entry that overlaps a rule points to it by file and section, and keeps
      only its date, its reason and its Reopen if. Five entries now point to their rules, which took what only
      DECISIONS.md said. The pointers back into DECISIONS.md were removed or repointed.
    - **Also covered:** every entry of DECISIONS.md. No agent has a write guard is that rule's home, and stays.
  - Questioned by TST-89 (2026-12-06).
- [x] **TST-83 · Review Chains leaves out a chain of 6 follow-ups, and its line says more than its entries** · `REVIEW.md` (Review Chains) · confirmed · found 2026-12-06 by a reviewer (Opus)
  - **Defect.** BAK-6 and BAK-7 carry "Questioned by" lines for BAK-9, BAK-10 and BAK-12 to BAK-15: 6 follow-ups, which
    left this file for the shape key plan. The line under the table said every follow-up was Markdown wording in the
    skills, where AGT-60 and AGT-64 are in `developer.md`, and AGT-43 and AGT-53 are missing rules.
  - **Scenario.** The user reads the inventory as if every long chain were on wording.
  - **Fix.** The lead adds the chain and narrows the line, in its own record.
  - **Resolution: done** (2026-12-06).
    - **Test:** none, as a fix of the lead's record.
    - **Cause:** the analyst's map left out the entries no longer in the file, and the lead wrote the line from the
      count of generations 3 and more.
    - **Fix:** the table has the shape key chain: 8 findings, 6 follow-ups, 1 Medium, 4 Low-medium, 3 Low, all BAK.
      The line lists each chain's IDs and says no more.
    - **Also covered:** the other `Questioned by` lines in the file belong to chains of 5 follow-ups or fewer.
  - Note (2026-12-07): the review process aligned with `substance-designer-mcp`'s main, at the user's word, brought back
    that repository's text over this fix, which no longer stands.
- [x] **AGT-85 · Two bullets of Follow-up chains use "follow-up" for a depth and for a count** · `.claude/skills/project-code-review/SKILL.md:249-262` · confirmed · found 2026-12-06 by a reviewer (Opus)
  - **Defect.** "its chain's fourth follow-up or later, generation 5 or more", then "each chain of more than 5
    follow-ups", which Review Chains counts across a chain's branches.
  - **Scenario.** A lead that reads the second as a depth lists no chain, as none reaches generation 7. One that reads
    the first as a count drops a generation-3 suspicion in a long chain.
  - **Fix.** The first says "generation 5 or more" alone; the second, "more than 5 findings that follow its first ones,
    across its branches".
  - **Resolution: done** (2026-12-06).
    - **Test:** none.
    - **Cause:** "follow-up" stood for a depth in one bullet and for a count in the other.
    - **Fix:** the first says "generation 5 or more". The second counts the findings that follow a chain's first
      ones, across its branches.
    - **Also covered:** no other count of follow-ups.
  - Note (2026-12-07): the review process aligned with `substance-designer-mcp`'s main, at the user's word, brought back
    that repository's text over this fix, which no longer stands.
- [x] **AGT-86 · The list of TEMPLATE.md's parts that REVIEW.md copies leaves out Review Chains · follows AGT-82, generation 3** · `.claude/skills/project-code-review/SKILL.md:90-91` · confirmed · found 2026-12-06 by a reviewer (Opus)
  - **Defect.** "A change of TEMPLATE.md's header, of its section titles or of its explanation of the table by model
    goes into REVIEW.md", where REVIEW.md copies Review Chains' line and its table's header row too. With the test gone,
    the list is the only guard.
  - **Scenario.** The chains table's columns change in TEMPLATE.md. The developer reports only the parts the list
    names, and REVIEW.md keeps the old columns.
  - **Fix.** Generation 3, smaller: "A change of TEMPLATE.md's explanations or section titles goes into REVIEW.md in
    the same commit."
  - **Resolution: done** (2026-12-06).
    - **Test:** none, as at generation 3: the claim is narrowed, and no check is added.
    - **Cause:** the list named three of TEMPLATE.md's parts, while REVIEW.md copies Review Chains too.
    - **Fix:** a change of TEMPLATE.md's explanations or section titles goes into REVIEW.md in the same commit. The
      test's claim names the three parts it compares.
- [x] **AGT-87 · The sweep to one doc left copies beside their pointers, and two pointers that lead to each other** · `.claude/skills/cleanup-review/SKILL.md:13`, `.claude/skills/address-review/SKILL.md:160-161, 176-177`, `DECISIONS.md:18-20` · confirmed · found 2026-12-06 by a reviewer (Opus)
  - **Defect.** "A cleanup moves nothing to DECISIONS.md" is in four files; the review skill says twice that reviewers
    don't probe; the runner's report of its probes is in `runner.md` and the review skill; the steps of Before
    reporting done in `developer.md` and the `delegate` skill; `blender-check` keeps "The tooling suite prints dots"
    without its consequence. DECISIONS.md cites `address-review` for a rule that skill now points back to DECISIONS.md
    for.
  - **Scenario.** None misleads an agent: the copies agree. Each is a copy to keep in step, against AGENTS.md, Say each
    thing in one doc.
  - **Fix.** A bare pointer in each place but the home; the orphan sentence goes; DECISIONS.md's citation goes.
  - **Resolution: done** (2026-12-06).
    - **Test:** none.
    - **Cause:** the sweep to one doc left copies beside their pointers.
    - **Fix:** the review skill says once that reviewers don't probe. The runner's report, the developer's checks
      before reporting and a cleanup's rule are pointers. `blender-check`'s stray sentence and DECISIONS.md's copy
      are gone.
- [x] **AGT-88 · Moving the list of silenced diagnostics forbids any ruff or mypy setting, not a loosened one** · `.claude/rules/python.md:63-65` · confirmed · found 2026-12-06 by a reviewer (Opus)
  - **Defect.** The reviewer's file listed "a loosened ruff or mypy setting"; the new home, from `developer.md`, says
    "Don't add ... a ruff or mypy setting", and `reviewer.md` now points there.
  - **Scenario.** README.md's Adding a script has the new folder added to `ruff.toml` and `mypy.ini`. A reviewer
    reports it as a silenced diagnostic, or a developer holds back.
  - **Fix.** "a ruff or mypy setting that loosens a check".
  - **Resolution: done** (2026-12-06).
    - **Test:** none.
    - **Fix:** `.claude/rules/python.md`, Never silence a diagnostic: a ruff or mypy setting that loosens a check.
    - **Also covered:** `reviewer.md` and `developer.md` point there.
- [x] **AGT-89 · The hook's docstring sends every web fetch to the analyst, where AGENTS.md says the lead's** · `.claude/hooks/large_reads.py:77` · confirmed · found 2026-12-06 by a reviewer (Opus)
  - **Defect.** "Every web fetch and search goes to the `analyst` (AGENTS.md, Delegating to subagents)", where AGENTS.md
    says "The lead never fetches or searches the web", and the docstring then lets the developer's calls through.
  - **Scenario.** It misleads no agent in practice: at worst a developer hands a fetch to an analyst.
  - **Fix.** "The lead's web fetches and searches go to the `analyst`".
  - **Resolution: done** (2026-12-06).
    - **Test:** none.
    - **Fix:** the hook's docstring sends the lead's web fetches and searches to the analyst.
- [x] **TST-84 · AGT-84, a Low-medium, was written under Low** · `REVIEW.md` (AGT-84) · confirmed · found 2026-12-06 by the developer (Opus)
  - **Defect.** The nineteenth round's 10 findings went at the end of the file, AGT-84 among them, so the status table's
    1 open Low-medium had no entry in its section.
  - **Scenario.** The restored test of the status table fails on REVIEW.md as it is.
  - **Fix.** The lead moves AGT-84 to the end of the Low-medium section.
  - **Resolution: done** (2026-12-06).
    - **Test:** `test_the_status_table_counts_the_entries_in_review_md` failed on the file, and passes.
    - **Cause:** the lead appended the round's entries at the end of the file, without sorting them by section.
    - **Fix:** AGT-84 is the last entry of Low-medium.
    - **Also covered:** the round's other 9 entries are Low.

- [x] **AGT-91 · REVIEW.md's Review Chains counts findings per prefix, which TEMPLATE.md and the review skill don't say, and no test compares that section** · `.claude/skills/project-code-review/TEMPLATE.md:88-90`, `.claude/skills/project-code-review/SKILL.md:253-255`, `REVIEW.md:149`, `tests/review_text.py:192` · confirmed · found 2026-12-06 by two reviewers (Opus)
  - **Defect.** REVIEW.md's table has the columns BAK, TST and AGT, which the user asked for ("the number findings per
    category"). TEMPLATE.md's header row hasn't them, and the skill asks only for the counts per severity: the quote
    that carried the per-prefix counts left with the attributions. `explanations()` compares the header, the section titles and
    the table by model, not this section.
  - **Scenario.** A REVIEW.md made from TEMPLATE.md, or a lead filling the table from the skill on a later branch,
    drops the counts per prefix the user asked for, and no test notices.
  - **Fix.** Put the three columns in TEMPLATE.md's header and example row, and "how many findings of each prefix and
    of each severity" in the skill's Follow-up chains. Extend `explanations()` to the section's explanation and header
    row, as for the table by model.
  - **Resolution: done** (2026-12-06).
    - **Test:** `test_review_md_explains_itself_as_the_template_does`, with `explanations()` extended to the Review
      Chains explanation and header row. It failed on the two header rows.
    - **Cause:** the template's table had no column per prefix, and no test compared that section.
    - **Fix:** TEMPLATE.md's header and example row take BAK, TST and AGT. The skill's Follow-up chains asks for the
      findings of each prefix and of each severity, and REVIEW.md: append or create names both tables the test
      compares.
    - **Also covered:** a new prefix's column (AGT-95).
  - Questioned by TST-106 (2026-12-06).
  - Note (2026-12-07): the review process aligned with `substance-designer-mcp`'s main, at the user's word, brought back
    that repository's text over this fix, which no longer stands.

- [x] **AGT-92 · The review skill says a review runs no tests, and its step 6 has the lead run the docs tests** · `.claude/skills/project-code-review/SKILL.md:16, 180-183` · confirmed · found 2026-12-06 by a reviewer (Opus)
  - **Defect.** Line 16: "**A review runs no tests,** of either suite". Step 6: "update the status table [...] and run
    the docs tests".
  - **Scenario.** The lead skips step 6's run, as line 16 forbids any, and a wrong count in the status table waits for
    the final check.
  - **Fix.** Line 16 says what it means: no reviewer runs a test, and no test settles a suspicion. The lead's edit of
    REVIEW.md gets the docs tests (step 6).
  - **Resolution: done** (2026-12-06).
    - **Test:** none: a fix of the instructions alone.
    - **Fix:** the review skill: no reviewer runs a test, of either suite, and no test settles a suspicion. AGENTS.md,
      Running the tests: in a review, only the lead's edit of REVIEW.md gets a test run, the docs tests (step 6).
    - **Also covered:** `reviewer.md` says a reviewer runs none, which holds.
  - Questioned by TST-93 (2026-12-06).

- [x] **AGT-93 · "Notes" names both the reviewer's list of wording and the review log's notes on leftovers in tests** · `.claude/agents/reviewer.md:161-162`, `.claude/skills/project-code-review/TEMPLATE.md:112`, `.claude/skills/project-code-review/SKILL.md:174-175` · confirmed · found 2026-12-06 by a reviewer (Opus)
  - **Defect.** The reviewer's report has **Notes** for wording that misleads no one, which REVIEW.md doesn't record.
    The log's **Notes:** line is for the notes on leftovers in tests, which are recorded under entries.
  - **Scenario.** The lead copies a reviewer's **Notes** into the log's **Notes:** line, so REVIEW.md records wording
    step 4 keeps out of it; or a reviewer files a leftover under **Notes**, and it goes to the batch instead of under
    its entry.
  - **Fix.** Give the reviewer's list of wording a name of its own, such as **Wording**, in `reviewer.md` and step 4.
  - **Resolution: done** (2026-12-06).
    - **Test:** none.
    - **Fix:** `reviewer.md` names its list of wording **Wording**, in What to hunt for, the severities and Report;
      step 4 takes the lines under the reviewers' **Wording**.
    - **Also covered:** the log's **Notes:** line stays for the notes on leftovers in tests.
  - Note (2026-12-07): the review process aligned with `substance-designer-mcp`'s main, at the user's word, brought back
    that repository's text over this fix, which no longer stands.

- [x] **AGT-94 · The review skill's step 4 restates `reviewer.md`'s rule on wording beside its pointer** · `.claude/skills/project-code-review/SKILL.md:171-173` · confirmed · found 2026-12-06 by two reviewers (Opus)
  - **Defect.** "a suspicion on the words of a doc, a docstring or a comment that would make no agent, and no person
    running a script, act wrongly, and that says nothing another doc says (`.claude/agents/reviewer.md`, What to hunt
    for)" restates `reviewer.md:89-92`.
  - **Scenario.** `reviewer.md`'s rule changes; the lead's copy keeps the old one and writes as findings what reviewers
    were told to leave out (AGENTS.md, Say each thing in one doc).
  - **Fix.** "Wording that misleads no one (`.claude/agents/reviewer.md`, What to hunt for) is no finding, whoever
    reports it", then the lead's actions only. They include that the batch needs no test of its own, and the docs tests
    run (the round's Decided by the lead).
  - **Resolution: done** (2026-12-06).
    - **Test:** none. `test_wording_that_misleads_no_one_drives_no_review_round` still finds the rule in step 4.
    - **Fix:** step 4 gives the pointer to `reviewer.md`, then the lead's actions only, and says that the batch needs
      no test of its own, and the docs tests run on it.
  - Note (2026-12-07): the review process aligned with `substance-designer-mcp`'s main, at the user's word, brought back
    that repository's text over this fix, which no longer stands.

- [x] **TST-85 · The waits finder misses Blender's `event_timer_add`, and no case tests `setitimer`** · `tests/test_lint.py:31-35, 45` · confirmed · found 2026-12-06 by a reviewer (Opus)
  - **Defect.** `WAITING = ("sleep", "Timer", "call_later", "alarm", "setitimer")`, with `timers.register` beside it.
    `context.window_manager.event_timer_add(0.1, window=...)`, a modal operator's timer, isn't found. Dropping
    `setitimer` from `WAITING` would fail no test.
  - **Scenario.** The plugin's first modal operator adds a timer to poll a state, unlisted, and the test passes.
  - **Fix.** Add `event_timer_add` to `WAITING`, and cases for it and for `signal.setitimer`.
  - **Resolution: done** (2026-12-06).
    - **Test:** two cases of `test_the_finder_finds_each_sleep_and_timer`: `wm.event_timer_add(0.1, window=w)`, which
      found nothing before the fix, and `signal.setitimer(...)`, the coverage asked for.
    - **Cause:** `WAITING` lacked `event_timer_add`.
    - **Fix:** `event_timer_add` in `WAITING`, whose comment says it holds the last part of each call's name.
    - **Also covered:** `python.md` names `_waits` for what the test finds.

- [x] **TST-86 · One entry of `STAYS` covers any number of identical waits in its file** · `tests/test_lint.py:69-70` · confirmed · found 2026-12-06 by a reviewer (Opus)
  - **Defect.** `found` is a set of (file, call), compared with `set(STAYS)`. The precedent the step named,
    `substance-designer-mcp`'s `tests/unit/test_waits.py`, counts each wait.
  - **Scenario.** `STAYS` keeps a `time.sleep(0.1)` in `x.py` as a poll; a second one, added later in `x.py` as a fixed
    wait, passes under the first one's reason.
  - **Fix.** Count the waits (`collections.Counter`), and key `STAYS` to a count and a reason.
  - **Resolution: done** (2026-12-06).
    - **Test:** `test_each_wait_of_a_file_counts`, on `_found_waits`, which merged two identical waits before the fix.
    - **Cause:** a set of (file, call).
    - **Fix:** `_found_waits` returns a `Counter`, and `STAYS` gives each wait its count and its reason.
    - **Also covered:** `python.md` says each wait is listed, counted, with its reason.

- [x] **TST-87 · Test comments restate the hook docstring's measurements beside their pointer to it** · `tests/test_large_reads.py:661-662, 683-685, 693, 981-982`, `tests/test_hook_docs.py:72-73` · confirmed · found 2026-12-06 by a reviewer (Opus)
  - **Defect.** The figures of 2026-12-06 (7,500 `C` and 2,500 `D`, 12,001 bytes, the `�`, the first 10,000 bytes,
    between 9,001 and 12,001 bytes) are in the hook's docstring and again in these comments.
  - **Scenario.** A new measurement changes the docstring, and the copies keep the old figures (AGENTS.md, Say each
    thing in one doc).
  - **Fix.** Each comment keeps what its fixture needs and points to the docstring's measurements.
  - **Resolution: done** (2026-12-06).
    - **Test:** none: comments.
    - **Fix:** the comments keep what their fixtures need and point to the docstring's measurements;
      `test_hook_docs.py`'s copy of the 9,001 to 12,001 bytes is gone.
    - **Also covered:** the older dated comments state what their fixtures rely on, and stay.
  - Questioned by TST-105 (2026-12-06).

- [x] **TST-88 · `tests/test_types.py` and `requirements-dev.txt` give the same reason for the pins** · `tests/test_types.py:37-39`, `requirements-dev.txt:3-5` · confirmed · found 2026-12-06 by a reviewer (Opus)
  - **Defect.** Both say that what mypy and ruff report depends on these packages, so a new release could fail lint or
    the types with no change here.
  - **Scenario.** The reason changes in one, and the other keeps the old one (AGENTS.md, Say each thing in one doc).
  - **Fix.** The reason stays in `requirements-dev.txt`, beside the pins; the test's comment points there.
  - **Resolution: done** (2026-12-06).
    - **Test:** none.
    - **Fix:** the test's comment points to `requirements-dev.txt`, which keeps the reason beside the pins.
  - Questioned by TST-111 (2026-12-07).

- [x] **TST-89 · DECISIONS.md still restates two rules, one of which it contradicts · follows TST-82, generation 2** · `DECISIONS.md:43-45, 48-49`, `ROADMAP.md:72-78` · confirmed · found 2026-12-06 by two reviewers (Opus)
  - **Defect.** "A review doesn't report a defect in the tests' scaffolding that shows only after two failures at once
    and whose worst is a leftover temporary folder", where `reviewer.md`, Follow-up chains, makes a leftover a note.
    The test-suite entry restates in short `blender-check`'s rule on a suite that crashed or hung. ROADMAP.md's header
    and `blender-check` both say that a test that passes alone counts as passed and the merge goes ahead.
  - **Scenario.** A reviewer finds a leftover temporary folder after two failures at once: DECISIONS.md says to report
    nothing, its own file a note. The short copies go stale when `blender-check` changes.
  - **Fix.** The entries point to `reviewer.md`, Follow-up chains, and to `blender-check`, When the final check fails,
    keeping only their dates, reasons and Reopen if. A note is no finding, so the user's decision still holds. ROADMAP.md's
    header keeps what its table holds and points to `blender-check` for when a test counts as passed. Within generation
    2: pointers only, no new check.
  - **Resolution: done** (2026-12-06).
    - **Test:** none: docs.
    - **Fix:** "Low-value findings" points to `reviewer.md`, Follow-up chains, for a leftover in a test; the entry on
      the suites keeps only the dates of the user's additions; ROADMAP.md's Tests that failed at random points to
      `blender-check`, When the final check fails. DECISIONS.md's introduction says once what an entry holds.
    - **Also covered:** no entry of DECISIONS.md restates a rule now.
  - Questioned by TST-95 (2026-12-06).
  - Questioned by TST-96 (2026-12-06).
  - Questioned by TST-121 (2026-12-07).

- [x] **TST-90 · The tests of facts and of attributions read a line broken across comment markers, which `doc_pointers.py` already joins** · `tests/test_docs.py:54, 73-74`, `tests/doc_pointers.py:51` · confirmed · found 2026-12-06 by a reviewer (Opus)
  - **Defect.** The facts test matches `\b5 to 7\b` and `\b20 minutes\b` in the raw text, and `_attributions` in
    `flat(text)`, which keeps a comment's `#` at a wrap. `dangling_pointers` strips those markers first.
  - **Scenario.** "about 5 to\n   7" in a copy escapes the facts test, and its home re-wrapped so fails it with the
    fact still there once. `# rule (the\n# user, 2026-11-19)` escapes the attribution test.
  - **Fix.** Move the unwrapping into `tests/docs_text.py` as one function, used by `dangling_pointers`, the facts test
    and `_attributions`. Add a case wrapped across `#` lines to the attribution finder's cases.
  - **Resolution: done** (2026-12-06).
    - **Test:** `test_a_fact_wrapped_across_lines_is_stated`, which failed with `0 == 1`, and a case of the
      attribution finder wrapped across `#` lines, which failed.
    - **Cause:** only `dangling_pointers` unwrapped a comment's markers.
    - **Fix:** `unwrapped()` in `tests/docs_text.py`, used by `dangling_pointers`, `_stated` and `_attributions`.
    - **Also covered:** the repository's texts, read unwrapped, hold no new copy of a fact and no attribution.
  - Questioned by TST-100 (2026-12-06).
  - Questioned by TST-135 (2026-12-07).

- [x] **TST-91 · The check of the `python3` command reads REVIEW.md's entries, which keep their quotes** · `tests/test_lint.py:89` · confirmed · found 2026-12-06 by a reviewer (Opus)
  - **Defect.** `("REVIEW.md", read("REVIEW.md"))` reads the whole file. `lookup_problems` reads only its header, as
    "its entries keep their wording, a quoted command included".
  - **Scenario.** A finding quotes a doc that runs the lookup with `python3`, as a reviewer's report must; the entry is
    never rewritten, and the test fails on the record of the bug. This entry's first draft, which quoted that command
    whole, failed the test, so it names the command in other words.
  - **Fix.** Read `header(read("REVIEW.md"))`, as `lookup_problems` does.
  - **Resolution: done** (2026-12-06).
    - **Test:** `test_the_check_of_python3_reads_the_header_of_review_md_only`, which flagged an entry quoting the
      command before the fix.
    - **Cause:** the check read the whole of REVIEW.md.
    - **Fix:** `instructions()` in `tests/review_text.py` gives REVIEW.md's header alone and any other doc whole, for
      this check and `lookup_problems`.

- [x] **TST-92 · The pattern of an entry's title is written six times in `tests/review_text.py`** · `tests/review_text.py:38, 74, 189, 203, 220, 303`, `tests/test_review.py` · confirmed · found 2026-12-06 by a reviewer (Opus)
  - **Defect.** Six forms of `^- \[.\] \*\*([A-Z]+)-(\d+) `. `tests/test_review.py` also spells out `git init -q`
    seven times beside its `_git`.
  - **Scenario.** The entry's format changes: `used_twice`, `entry_titles` and `counter_problems` find nothing, and
    their tests pass with nothing checked.
  - **Fix.** One constant for an entry's title, the others built from it; `_git` for every `git init`.
  - **Resolution: done** (2026-12-06).
    - **Test:** none new, a refactor: `tests/test_review.py` passed before and after.
    - **Fix:** `CHECKBOX`, `ENTRY` and `TITLE` in `tests/review_text.py` replace the six patterns; `_git` runs every
      git call of `tests/test_review.py` but the one that needs `encoding="utf-8"`.
    - **Also covered:** `scripts/review_lookup.py` spells the patterns too, and stands alone.
  - Questioned by TST-97 (2026-12-06).
  - Questioned by TST-98 (2026-12-06).
  - Questioned by TST-104 (2026-12-06).

- [x] **AGT-95 · A new prefix gets no column in the Review Chains table** · `.claude/skills/project-code-review/SKILL.md:107-108` · confirmed · found 2026-12-06 by the developer (Opus)
  - **Defect.** "A new prefix starts at 1 and is added to the header's **IDs** and to that line." Since AGT-91, the
    Review Chains table has one column per prefix, in TEMPLATE.md and REVIEW.md, and nothing says a new prefix gets one.
  - **Scenario.** A new script's prefix is added without its column, and the chains table can't count its findings.
  - **Fix.** The same sentence names the column.
  - **Resolution: done** (2026-12-06).
    - **Test:** none: a fix of the instructions alone.
    - **Fix:** the review skill's Numbering a new finding: a new prefix starts at 1 and is added to the header's
      **IDs**, to **Last used**, and as a column of the Review Chains table, in TEMPLATE.md too.
  - Questioned by TST-94 (2026-12-06).
  - Note (2026-12-07): the review process aligned with `substance-designer-mcp`'s main, at the user's word, brought back
    that repository's text over this fix, which no longer stands.

- [x] **TST-93 · AGENTS.md says which tests step 6 of the review skill runs, which step 6 says · follows AGT-92, generation 2** · `AGENTS.md:108-109` · confirmed · found 2026-12-06 by a reviewer (Opus)
  - **Defect.** "In a review, only the lead's edit of REVIEW.md gets a test run: the docs tests (that skill, step 6)."
    Step 6 of the review skill says the same: "run the docs tests, which check the entries, the counts and the sums".
  - **Scenario.** Step 6 changes what it runs, and AGENTS.md, which every agent loads, keeps the old tests (AGENTS.md,
    Say each thing in one doc).
  - **Fix.** Keep the exception and its pointer: "In a review, the lead's edit of REVIEW.md is the exception (that
    skill, step 6)."
  - **Resolution: done** (2026-12-06).
    - **Test:** none: a fix of a doc alone.
    - **Fix:** AGENTS.md: "In a review, the lead's edit of REVIEW.md is the exception (that skill, step 6)."
    - **Also covered:** no other doc says which tests step 6 runs.

- [x] **TST-94 · README.md's Adding a script names the files a new prefix goes in, and misses the Review Chains column · follows AGT-95, generation 2** · `README.md:107-108` · confirmed · found 2026-12-06 by a reviewer (Opus)
  - **Defect.** Step 5: "Give it a prefix for its review findings, in `REVIEW.md` and in
    `.claude/skills/project-code-review/TEMPLATE.md`." Since AGT-95, the review skill's Numbering a new finding says
    where a new prefix goes, the Review Chains column included.
  - **Scenario.** The lead adds a script by this step. The prefix goes in the header's **IDs** and **Last used**, not
    in the chains table, and `test_review_md_explains_itself_as_the_template_does` passes with both files lacking the
    column: AGT-95's own scenario.
  - **Fix.** Step 5 points to the review skill's Numbering a new finding instead of naming the files.
  - **Resolution: done** (2026-12-06).
    - **Test:** none: a fix of a doc alone.
    - **Fix:** README.md, Adding a script, step 5: "Give it a prefix for its review findings, as the
      `project-code-review` skill's Numbering a new finding says."
    - **Also covered:** TEMPLATE.md's and REVIEW.md's **IDs** point to README.md, so the skill's sentence is the one
      place.

- [x] **TST-95 · Three docs say when the lead adds the row of a test that failed at random · follows TST-89, generation 3** · `ROADMAP.md:74`, `.claude/skills/blender-check/SKILL.md:167-168`, `.claude/skills/delegate/SKILL.md:120-123` · confirmed · found 2026-12-06 by a reviewer (Opus)
  - **Defect.** ROADMAP.md: "The lead adds its row after the final check and before the merge". `blender-check`: "in
    the branch's last commit (the `delegate` skill, The merge)". `delegate`, The merge: "After the final check, the
    lead lists or counts each test that failed at random [...] in one last commit".
  - **Scenario.** One of the three changes, as TST-89's fix changed this section, and the lead follows another.
  - **Fix.** At generation 3, a smaller claim and no new check: drop the timing from ROADMAP.md and from
    `blender-check`. `delegate`'s The merge stays the one place that says it.
  - **Resolution: done** (2026-12-06).
    - **Test:** none: generation 3, a smaller claim.
    - **Fix:** ROADMAP.md's Tests that failed at random and the `blender-check` skill no longer say when the row is
      added. The `delegate` skill's The merge is the one place.
    - **Also covered:** DECISIONS.md's final check runs "on the commit before the branch's last one", and ROADMAP.md's
      header checks an item off "in the commit that the `delegate` skill's The merge names": both gave the last
      commit's timing too.

- [x] **TST-96 · DECISIONS.md's introduction asks each entry for a bold line of its decision, then forbids restating a rule even in short · follows TST-89, generation 3** · `DECISIONS.md:10-13` · confirmed · found 2026-12-06 by a reviewer (Opus)
  - **Defect.** "An entry is a bold one-line decision, then the reason, then `Reopen if`", then: "Where a rule [...]
    says what was decided, the entry doesn't restate it, even in short". The bold line of an entry that points to a
    rule is that rule in short: "**Only the latest Blender is supported.**", beside `blender-scripts.md`'s "The latest
    Blender only". Five of the six Project rules entries give no reason, as the user gave none.
  - **Scenario.** A reviewer reports every such bold line as a restated rule, or a developer deletes them. TST-89's
    Also covered, "no entry of DECISIONS.md restates a rule now", is false by the introduction's own words.
  - **Fix.** At generation 3, a smaller claim and no new check: "beside its bold line, the entry doesn't restate it",
    and "then the reason, if one was given".
  - **Resolution: done** (2026-12-06).
    - **Test:** none: generation 3, a smaller claim.
    - **Fix:** DECISIONS.md's introduction: "then the reason, if one was given", and "beside its bold line, the entry
      doesn't restate it". The bold lines stay.

- [x] **TST-97 · `_git` hides git's error message when a test's git setup fails · follows TST-92, generation 2** · `tests/test_review.py:98-100, 316-318` · confirmed · found 2026-12-06 by a reviewer (Opus)
  - **Defect.** `subprocess.run(["git", *args], ..., capture_output=True, text=True, check=check)`. TST-92's fix moved
    the setup calls into `_git(..., check=True)`, which captures git's stderr. They ran without `capture_output`
    before, so git's message reached pytest's captured stderr. `CalledProcessError` prints only "returned non-zero
    exit status N", and the message stays in its `stderr`. `_counter_in_full_history`, at lines 316-318, was like this
    already.
  - **Scenario.** `git init` or `git commit` fails in a fixture, refused by a git setting or by `safe.directory`. The
    test shows an exit status and not git's reason, which `tests/docs_text.py`'s `repo_files` and TST-53's fix give
    elsewhere.
  - **Fix.** With `check`, `_git` asserts `done.returncode == 0, done.stderr` instead of passing `check` on, and so
    does the history's call.
  - **Resolution: done** (2026-12-06).
    - **Test:** `test_a_git_call_that_fails_fails_the_test_with_gits_reason` (`tests/test_review.py`): `_git` outside
      a repository must raise an `AssertionError` with "not a git repository". It failed with "DID NOT RAISE".
    - **Cause:** `_git` handed a failure to `check`, whose `CalledProcessError` gives only the exit status.
    - **Fix:** `_git` checks by default and asserts the return code with git's stderr as the message.
      `_counter_against_history` goes through it. `check=False` stays only where a test reads the return code.
    - **Also covered:** `_two_branches`' eleven setup calls, unchecked before, and two merges. No other
      `subprocess.run(... check=True)` is left in `tests/` or `scripts/`.

- [x] **TST-98 · `unworded` spells a checked entry's checkbox by hand · follows TST-92, generation 2** · `tests/review_text.py:296` · confirmed · found 2026-12-06 by a reviewer (Opus)
  - **Defect.** `if entry.startswith("- [x] ") and not (...)`, beside `CHECKBOX = r"- \[%s\] \*\*"`, from which
    TST-92's fix built the other patterns. Its Also covered doesn't name this one.
  - **Scenario.** The checkbox's format changes in `CHECKBOX`. `_entries` follows it, and `unworded` skips every entry;
    its fixture test fails, so nothing passes unchecked, but the fix TST-92 asked for is incomplete.
  - **Fix.** `re.match(CHECKBOX % "x", entry)`.
  - **Resolution: done** (2026-12-06).
    - **Test:** none: a refactor. The tests nearest it passed before and after.
    - **Fix:** `unworded` uses `re.match(CHECKBOX % "x", entry)`.
    - **Also covered:** the other `"- [x]"` in `tests/` are fixture texts. `scripts/review_lookup.py` stands alone,
      as TST-92 says.

- [x] **TST-99 · The case of a U+FFFD at the end of a cut output no longer tests it · follows AGT-90, generation 2** · `tests/test_large_reads.py:692-694` · confirmed · found 2026-12-06 by a reviewer (Opus)
  - **Defect.** `"é" * 4_999 + "\ufffd"`, commented "U+FFFD, 3 bytes, brings the output over 10,000". Since AGT-90's
    fix, the hook counts 9,900 bytes or more as cut, and `"é" * 4_999` alone, 9,998 bytes, is past it.
  - **Scenario.** The case passes whether the U+FFFD counts 3 bytes or none: it is the `"é" * 5_000` case above it
    again, under a comment that claims more.
  - **Fix.** Drop the case and its comment. The edge cases at 4,950 `é`, noted at 9,900 bytes and not at 9,899, test
    the count in bytes.
  - **Resolution: done** (2026-12-06).
    - **Test:** none: a vacuous case dropped.
    - **Fix:** the U+FFFD case and its comment are gone. The edge cases at 9,900 and 9,899 bytes test the count in
      bytes.

- [x] **TST-100 · `READ_NO_DOC` lacks `unwrapped`, `HTML_TAG`, `SHOWN_TAGS` and `QUOTED`, none of which reads a doc · follows TST-90, generation 2** · `tests/test_docs.py:426-436` · confirmed · found 2026-12-06 by a reviewer (Opus)
  - **Defect.** The set's comment: "the names of docs_text.py that read no doc: any other makes a test file one that
    reads the docs". TST-90's fix added `unwrapped` to `tests/docs_text.py`, and the three constants were missing from
    before.
  - **Scenario.** A test file takes only `flat` and `unwrapped`. It counts as reading the docs, and
    `test_the_command_of_the_docs_tests_names_every_file_that_reads_a_doc` demands it in the docs tests' command.
  - **Fix.** Add the four names.
  - **Resolution: done** (2026-12-06).
    - **Test:** `test_a_reader_of_the_docs_is_found_by_what_it_takes_from_docs_text` takes a case that imports
      `HTML_TAG`, `QUOTED`, `SHOWN_TAGS` and `unwrapped`, which reads no doc. It failed with `True == False`.
    - **Fix:** the four names are in `READ_NO_DOC`.
    - **Also covered:** every other name of `docs_text.py` that reads no doc is in the set.

- [x] **TST-101 · The rule for picking tests by word is written out in `run_tests.py` twice and in the `blender-check` skill** · `run_tests.py:6-7, 20-22`, `.claude/skills/blender-check/SKILL.md:28-31` · confirmed · found 2026-12-06 by a reviewer (Opus)
  - **Defect.** The module docstring: "only runs the tests that have "uv_map" in their name or their class's name, or
    whose full name it is. A word that picks no test stops the run before any test runs, and is named." `find_tests`'s
    docstring says the first part again, and the skill says both: "each word after `--` adds the tests with that text
    in their name, their class included [...] When a word picks no test, `run_tests.py` runs none".
  - **Scenario.** The rule changes in `find_tests`, and the module docstring or the skill keeps the old one (AGENTS.md,
    Say each thing in one doc).
  - **Fix.** Say the rule once, in `find_tests`'s docstring. The module docstring keeps its two commands and points to
    it, and the skill keeps what an agent must do, always give a word, with the pointer.
  - **Resolution: done** (2026-12-06).
    - **Test:** none: a fix of docs alone.
    - **Fix:** the rule is in `find_tests`'s docstring alone. `run_tests.py`'s module docstring keeps its two
      commands and points to it. The `blender-check` skill keeps what an agent must do, give a word only some tests'
      names have, with the pointer.
    - **Also covered:** README.md:42 points to `find_tests` too.

- [x] **AGT-96 · The hook's docstring gives the margin of a cut in figures no test checks · follows AGT-90, generation 2** · `.claude/hooks/large_reads.py:100-101` · confirmed · found 2026-12-06 by a reviewer (Opus)
  - **Defect.** "So the hook counts an output of 9,900 bytes or more as cut (TRIMMED)" is checked by
    `tests/test_hook_docs.py` against `FAILURE_CUT - TRIMMED`. The next sentence, "A cut that ends in more than 100
    bytes of whitespace reads as whole, and an output of 9,900 to 9,999 bytes that wasn't cut reads as cut", is not.
  - **Scenario.** `TRIMMED` changes, the test still passes, and the docstring gives the lead the wrong outputs on
    which the note is wrong.
  - **Fix.** Say the second sentence without figures, by the margin: "more whitespace than that margin", "an uncut
    output within it".
  - **Resolution: done** (2026-12-06).
    - **Test:** none: a docstring narrowed.
    - **Fix:** "A cut output shorter than that reads as whole, and an uncut output that long reads as cut", "that"
      being the 9,900 bytes `tests/test_hook_docs.py` checks.

- [x] **AGT-97 · The address-review skill still asks a failing test of a Low that is no defect, and limits its fix only where it narrows a claim** · `.claude/skills/address-review/SKILL.md:56-60, 82-85, 107-110` · confirmed · found 2026-12-06 by two reviewers (Opus)
  - **Defect.** Step 1: "Reproduce it with a test that fails", whose one exception is "A fix of the agents'
    instructions alone". Step 3: "Fix each one that has the defect, with its test". Only step 6 spoke of a Low that is
    no defect, inside a sentence on claims: "or a Low that is no defect [...], narrowing the claim is the fix. Don't
    add a new check for it." `reviewer.md`'s Severity says the fix of such a Low "only deletes or narrows: it adds no
    sentence and no check".
  - **Scenario.** The developer gets a Low that is no defect, in code or tests and not about a claim. It follows step 1
    and adds a test, or a sentence, which step 6 doesn't forbid: lines for the next round to review, the chain the
    rule meant to stop. TST-97, with no wrong result, got a new test.
  - **Fix.** No defect, so a fix that only narrows: step 1's exception takes the Low that is no defect too, pointing to
    `reviewer.md`'s Severity for what its fix may do, and step 6's clause goes.
  - **Resolution: done** (2026-12-06).
    - **Test:** none: a Low that is no defect.
    - **Fix:** the address-review skill's step 1 takes the exception on its title: "Reproduce it with a test that
      fails, but for a Low that is no defect", pointing to `reviewer.md`'s Severity for what its fix may do. Step 6's
      clause is gone, and step 3's "with its test" reads "where step 1 asks for one".
    - **Also covered:** All the findings' tests first sends each test to step 1, so it follows the exception.
  - Questioned by TST-106 (2026-12-06).
  - Questioned by AGT-100 (2026-12-07).
  - Note (2026-12-07): the review process aligned with `substance-designer-mcp`'s main, at the user's word, brought back
    that repository's text over this fix, which no longer stands.

- [x] **TST-102 · `run_tests.py` refuses a Blender with a window, and no test checks it** · `run_tests.py:34-38`, `tests/test_run_tests.py:53` · confirmed · found 2026-12-06 by a reviewer (Opus)
  - **Defect.** `main()` starts with `if not bpy.app.background: raise RuntimeError(...)`. `tests/test_run_tests.py`'s
    `_sample` fakes only `SimpleNamespace(background=True)`, and no test in `tests/` or `collection_bake/tests/` runs
    `main` with `background=False`.
  - **Scenario.** A refactor of `main` drops or inverts the check, and every test passes. A person who runs
    `run_tests.py` from Blender's Text Editor then has their open scene emptied by `BakeTestCase.setUp`, and their
    unsaved work lost (AGENTS.md, The Blender the user has open is theirs).
  - **Fix.** A defect, a useful test missing: a test in `tests/test_run_tests.py` that fakes `bpy.app.background` as
    `False` and checks that `main()` raises `RuntimeError` and runs no test.
  - **Resolution: done** (2026-12-06).
    - **Test:** `test_a_blender_with_a_window_runs_no_test` (`tests/test_run_tests.py`): with `bpy.app.background`
      faked `False`, `main()` must raise `RuntimeError` and print no "Ran ". With the guard broken it failed, the
      sample tests having run; with the guard back, `run_tests.py` unchanged, it passes.
    - **Cause:** no test ran `main()` with `background=False`.
    - **Fix:** the test, and `_sample` takes `background`, `True` by default.
    - **Also covered:** `main()`'s other refusal, a run that finds no test, had its test.

- [x] **TST-103 · ruff's ignores for the script cover its tests and examples too** · `ruff.toml:27-32`, `README.md:105-106` · confirmed · found 2026-12-06 by a reviewer (Opus)
  - **Defect.** `"collection_bake/*" = ["E402", "B905", "RUF005"]`, each reason about the script itself: its settings
    come before its imports, and its arithmetic is numpy's. The key also covers `collection_bake/tests/` and
    `collection_bake/examples/`, and README.md's Adding a script, step 4, gives every new script's folder the same.
  - **Scenario.** A test helper gets an import after code, or a `zip` of unequal lengths, and ruff says nothing
    (`.claude/rules/python.md`, Never silence a diagnostic). Nothing is hidden today.
  - **Fix.** No defect, so a narrowing: key the ignores to `collection_bake/collection_bake.py`, and README.md's step 4
    names the script's file. What ruff then reports in the tests and the examples is fixed, not ignored.
  - **Resolution: done** (2026-12-06).
    - **Test:** none: no defect.
    - **Fix:** `ruff.toml` keys the ignores to `collection_bake/collection_bake.py`. ruff then found two `zip` without
      `strict=` in the tests, `bake_test_case.py` and `test_collection_bake.py`, whose lengths are equal by
      construction: both take `strict=True`, and the four Blender tests through them pass. README.md's step 4 names
      the script's file for `ruff.toml` and its `tests` folder for `mypy.ini`'s `mypy_path`.
    - **Also covered:** `ruff.toml` has no other per-file ignore, and `mypy.ini` none.
  - Questioned by TST-109 (2026-12-07).

- [x] **TST-104 · The tests of REVIEW.md write the pattern of the Last used line, and of an ID, several times · follows TST-92, generation 2** · `tests/review_text.py:36, 58, 77, 79, 81, 204`, `tests/test_review.py:542` · confirmed · found 2026-12-06 by a reviewer (Opus)
  - **Defect.** `r"(?m)^\*\*Last used:\*\* (.*)\.$"` at lines 36 and 81, parsed the same way in `counter_problems`
    and `counter_against_history`. `r"([A-Z]+)-(\d+)"` at lines 58 and 79, which `TITLE` spells a third time. The
    Last used line written by hand at lines 77 and 204, and in `test_review.py`. TST-92's fix built only the entry's
    patterns from one constant.
  - **Scenario.** The line's format changes. `counter_problems` fails loudly, so nothing passes unchecked, but the fix
    takes five places.
  - **Fix.** No defect, so an extraction, which deletes the copies: one constant for the line and one for an ID, the
    others built from them.
  - **Resolution: done** (2026-12-06).
    - **Test:** none: a refactor. `tests/test_review.py` passed before and after.
    - **Fix:** `tests/review_text.py` has `ID`, `LAST_USED` and `LAST_USED_LINE`, and every pattern of an ID or of
      the Last used line is built from them, in `tests/test_review.py` too.
    - **Also covered:** the other Last used lines and IDs in `tests/test_review.py` are fixture texts.
      `scripts/review_lookup.py` keeps its own patterns, as the tests run it as an independent check.
  - Questioned by TST-108 (2026-12-07).

- [x] **TST-105 · The hook tests' docstring restates the hook's rules and figures · follows TST-87, generation 2** · `tests/test_large_reads.py:1-5` · confirmed · found 2026-12-06 by a reviewer (Opus)
  - **Defect.** "a read that returns over 20 KB is refused, whole or ranged [...] A Bash output of 8,000 characters or
    more [...] The lead's 8th reading call of a turn, and each 8th after it, gets a note", which the hook's docstring
    holds. TST-87's Also covered spared only the dated comments on fixtures.
  - **Scenario.** A limit changes in the hook, and its docstring and the assertions follow, but not this copy
    (AGENTS.md, Say each thing in one doc). The change that added "or cut" to the docstring had to add it here too.
  - **Fix.** No defect, so a narrowing: keep the first clause, and point to the hook's docstring for its rules and
    limits.
  - **Resolution: done** (2026-12-06).
    - **Test:** none: no defect.
    - **Fix:** the docstring names the hook and points to its docstring for the rules and limits.
    - **Also covered:** the hook's other test modules restate none of its limits.

- [x] **TST-106 · REVIEW.md names the plan's steps again, in the table by model, the log and four entries · follows TST-79, generation 3** · `REVIEW.md` (the table by model, three rounds' log entries, AGT-84, TST-80, AGT-91, AGT-97) · confirmed · found 2026-12-06 by a reviewer (Opus)
  - **Defect.** Rows such as "2026-12-06, step 17" and "twentieth, steps 14 to 17", log titles such as "steps 14 to
    17 of the plan", and in entries "step 12 moved", "came back with step 14", "left with step 16" and "Step 18 put
    the rule". The lead wrote them since the nineteenth round, naming the work after the plan's numbered steps.
  - **Scenario.** The merge deletes PLAN.md and REVIEW.md stays, so the next branch reads a "step 18" that nothing
    defines, or takes it for a step of its own plan (AGENTS.md, Every branch has a PLAN.md).
  - **Fix.** No defect, so a narrowing: name each row, title and cause by what the work did, as AGT-44's fix did, and
    search the whole file.
  - **Resolution: done** (2026-12-06), by the lead, as REVIEW.md is its record.
    - **Test:** none: generation 3.
    - **Fix:** the rows, three log titles, three log lines and the four entries name the work: the docs tests that
      leave out the lead's files, the sweep to one doc, REVIEW.md's tests back, the user's rules on the reviews, the
      comparison with `substance-designer-mcp`, the reviews converging on defects.
    - **Also covered:** a search of the file for a step numbered past the skills' steps, "of the plan" and "Step 18"
      finds none left, but in the quoted defects of AGT-44, TST-69 and this entry.
  - Note (2026-12-07): the twenty-fourth round found two more, which the lead fixed in place: "unit
    P" in the nineteenth round's Scope, and AGT-97's Defect, garbled by this fix.
  - Questioned by TST-133 (2026-12-07).

- [x] **TST-107 · ROADMAP.md's header and Review hotspots, and docs.md's row for PLAN.md, restate other docs · follows TST-67, generation 2** · `ROADMAP.md:11-12, 61-66`, `.claude/rules/docs.md:29` · confirmed · found 2026-12-06 by a reviewer (Opus)
  - **Defect.**
    - ROADMAP.md's header: "by the rule on the final check, which is the user's", which says who asked for a rule
      outside the records (AGENTS.md).
    - ROADMAP.md's Review hotspots: "the way the `address-review` skill's step 3 asks of every fix: measure every case
      the code distinguishes first, and fix every instance of the pattern", that step's words. Then three sentences on
      an ID no longer in REVIEW.md, word for word REVIEW.md's header, Findings no longer here.
    - docs.md's row for PLAN.md: "the questions for the user and their answers, those the reviews raise included, and
      the choices the lead took alone outside the reviews. The reviews' records stay in REVIEW.md", which AGENTS.md
      says.
  - **Scenario.** One copy changes, the other doesn't, and an agent follows the stale one (AGENTS.md, Say each thing
    in one doc).
  - **Fix.** No defect, so deletions with pointers: ", which is the user's" goes; the hotspots' text after the
    `address-review` skill's step 3 goes, and the sentences on an ID point to REVIEW.md's header; docs.md's row keeps
    its kinds and points to AGENTS.md for what of the reviews goes in PLAN.md.
  - **Resolution: done** (2026-12-06).
    - **Test:** none: no defect.
    - **Fix:** ROADMAP.md's header loses ", which is the user's"; the Review hotspots keep the pointer to the
      `address-review` skill's step 3 without its words, and point to REVIEW.md, Findings no longer here; docs.md's
      row for PLAN.md keeps its kinds and ends "What of the reviews goes in it: AGENTS.md". No item's text changed.
    - **Also covered:** the other places with these texts are their homes.

- [x] **AGT-98 · The review skill gives a diff command whose `git merge-base` the reviewers may not run** · `.claude/skills/project-code-review/SKILL.md:65-67` · confirmed · found 2026-12-06 by a reviewer (Opus)
  - **Defect.** "With the branch checked out, `git diff $(git merge-base main HEAD) -- . [...]` and `git status
    --short` add its uncommitted work and new files", and a brief names the command that prints a reviewer's diff.
    `reviewer.md` and `analyst.md` let Bash run only git `log`, `show`, `diff`, `blame`, `grep`, `ls-files` and
    `status`.
  - **Scenario.** A brief names it. The reviewer runs a command its file doesn't allow, or stops to name it for the
    lead, a run lost. The lead commits before each review, so the case is rare.
  - **Fix.** No defect, so a deletion: the sentence goes. "a PLAN.md that `git status --short` lists is never read"
    stands alone.
  - **Resolution: done** (2026-12-06).
    - **Test:** none: no defect.
    - **Fix:** the sentence with `git merge-base` is gone.
    - **Also covered:** no other doc gives `merge-base`.
  - Note (2026-12-07): the review process aligned with `substance-designer-mcp`'s main, at the user's word, undid part
    of this fix: the reviewer may now run `git merge-base`, which closes the defect the other way.

- [x] **TST-108 · `counter_problems` loops over the `list[Any]` of `re.findall` again · follows TST-104, generation 3** · `tests/review_text.py:44` · confirmed · found 2026-12-07 by a reviewer (Opus)
  - **Defect.** `for finding in re.findall("(?m)^" + TITLE, text):`. typeshed gives `findall` the return type
    `list[Any]`, so `finding` is `Any`. Before TST-104's refactor, the result was held in
    `entries: list[tuple[str, str]]`. So the loop brings back what TST-51 removed: its fix left no `findall` result in
    a local or a loop variable.
  - **Scenario.** No wrong result. mypy checks nothing that reads `finding` (`.claude/rules/python.md`, Typing).
  - **Fix.** No defect, so a narrowing: `findings: list[str] = re.findall("(?m)^" + TITLE, text)`, and the loop over
    `findings`, as `used_twice` does.
  - **Resolution: done** (2026-12-07).
    - **Test:** none: no defect. `tests/test_review.py` passed before and after, 116.
    - **Cause:** TST-104's refactor looped straight over the `list[Any]` that `re.findall` returns.
    - **Fix:** `counter_problems` holds the result in `findings: list[str]` and loops over it. mypy with
      `--disallow-any-expr` on `tests/review_text.py` no longer reports the loop's lines.
    - **Also covered:** a search of every Python file finds no other `findall` result in a local or a loop variable
      without a type.

- [x] **TST-109 · README.md's step for a new script doesn't say which ruff code its file is ignored for · follows TST-103, generation 2** · `README.md:105-106` · confirmed · found 2026-12-07 by a reviewer (Opus)
  - **Defect.** Step 4: "Add the script's file to `ruff.toml`, and its `tests` folder to `mypy.ini`'s `mypy_path`".
    `ruff.toml`'s one entry is `"collection_bake/collection_bake.py" = ["E402", "B905", "RUF005"]`. E402 is for the
    settings that come before the imports, which every script has (`.claude/rules/blender-scripts.md`). B905 and
    RUF005 are for `collection_bake`'s numpy code.
  - **Scenario.** A developer adds a second script and copies the entry. B905 and RUF005 then go silent in a script
    that may not need them, the ignore TST-103 narrowed (`.claude/rules/python.md`, Never silence a diagnostic). No
    second script exists yet.
  - **Fix.** No defect, so a narrowing: step 4 adds the script's file to `ruff.toml` for E402.
  - **Resolution: done** (2026-12-07).
    - **Test:** none: no defect.
    - **Fix:** README.md's step 4 adds the script's file to `ruff.toml` for E402.
    - **Also covered:** outside REVIEW.md, E402, B905 and RUF005 are named only in `ruff.toml`, beside their reasons,
      and in this step.

- [x] **TST-110 · The docs tests skip every file whose name git quotes** · `tests/docs_text.py:113-117` · confirmed · found 2026-12-07 by a reviewer (Opus)
  - **Defect.** `repo_files()` runs `git ls-files --cached --others --exclude-standard` and keeps each line for which
    `Path(ROOT, name).is_file()`. With git's default `core.quotePath`, which this clone doesn't change, git prints a
    name with a byte past ASCII quoted and escaped, such as `"examples/not\304\203.md"`. `is_file()` is then False,
    and the file is dropped without a word.
  - **Scenario.** A doc or a module whose name has a letter such as `ă` leaves `repo_texts()`, `repo_docs()` and
    `_python_files()`. The docs checks, the waits check and the check on settings then pass without reading it. No
    file has such a name today.
  - **Fix.** A defect, a wrong result: `git ls-files -z`, split on the null byte, with a test on a file so named.
  - **Resolution: done** (2026-12-07).
    - **Test:** `test_the_list_of_the_repositorys_files_keeps_a_name_past_ascii` (`tests/test_review.py`): in a
      temporary repository holding an untracked `notă.md`, with the tests' git settings, it failed before the fix
      with `[] == ['notă.md']`, and passes after.
    - **Cause:** `repo_files` read `git ls-files` line by line, and git quotes such a name by default.
    - **Fix:** `git ls-files -z`, decoded as UTF-8 and split on the null byte. The test reaches `repo_files` through
      `docs_text.ROOT`, as the test of git's refusal does, and the two share a helper.
    - **Also covered:** every docs check reads git's list through `repo_files`.
  - Questioned by TST-113 (2026-12-07).

- [x] **TST-111 · Test comments restate the comments of the code, the configs and the rules they test · follows TST-88, generation 2** · `tests/test_types.py:53-56`, `tests/test_run_tests.py:138-139`, `tests/test_lint.py:90`, `tests/counted_reads.py:16-17` · confirmed · found 2026-12-07 by two reviewers (Opus)
  - **Defect.**
    - `tests/test_types.py`: "mypy's search of `files = .` skips every folder whose name starts with a dot", and
      "Claude Code makes its worktrees there, copies of every module, which stop mypy", which `mypy.ini`'s comment on
      `files` says.
    - `tests/test_run_tests.py`: "Python 3.13's runner calls a run of no test successful, and a test that didn't run
      hasn't passed", which `run_tests.py`'s comment says beside its line.
    - `tests/test_lint.py`: "3.13, Blender 5.2's own", which `.claude/rules/python.md`, One Python, says.
    - `tests/counted_reads.py`: "Python's default changed in 3.14", the reason the hook's comment gives for `BLOCK`.
  - **Scenario.** One copy changes and the other doesn't (AGENTS.md, Say each thing in one doc). TST-88 fixed the same
    for the pins, in `tests/test_types.py`, and looked no further.
  - **Fix.** No defect, so deletions: each comment keeps what its test checks, and points to the comment or the rule
    that gives the reason.
  - **Resolution: done** (2026-12-07).
    - **Test:** none: no defect.
    - **Fix:** the four comments keep what their tests check, and point to `mypy.ini`'s comment on `files`,
      `run_tests.py`'s comment beside the exit, `.claude/rules/python.md`'s One Python and the hook's comment on
      `BLOCK`.
    - **Also covered:** a search of the test comments finds no other reason copied from another file, but the dated
      comments on fixtures that TST-87 kept.
  - Questioned by TST-113 (2026-12-07).
  - Questioned by TST-114 (2026-12-07).

- [x] **TST-112 · AGENTS.md says a Bash print of a file loads its rule, which a compound command didn't** · `AGENTS.md:25-27` · measured · found 2026-12-07 by a reviewer (Opus)
  - **Defect.** "Claude Code loads one [...] when a Read or a Write touches a file the rule's `paths:` match, or a Bash
    `cat`, `head`, `tail`, `sed -n` or `grep` prints its lines unpiped." No record says it was measured. In the lead's
    session on 2026-12-07, after a compaction:
    - `sed -n '1,3p' <the repository>/tests/conftest.py`, alone, loaded `python.md`;
    - an earlier `cd <the repository> && sed -n 1,3p tests/test_run_tests.py; ...` loaded none;
    - `cd <the repository> && sed -n 670,675p REVIEW.md; ...` loaded `docs.md`;
    - a reviewer's four `cd ... && sed -n` or `grep` commands on Python files loaded none.
  - **Scenario.** An agent prints a Python file with a compound command, and takes `python.md` for loaded. The
    paragraph's last sentence still has it read the rule, so no wrong action follows.
  - **Fix.** No defect, so a narrowing: the Bash clause says only what was measured, or goes.
  - **Resolution: done** (2026-12-07).
    - **Test:** none: no defect.
    - **Fix:** AGENTS.md says a rule loads when a Read or a Write touches a file its `paths:` match, "and sometimes
      when a Bash command prints its lines". The list of commands and the sentence on piped ones are gone.
    - **Also covered:** no other doc says when a rule loads.

- [x] **AGT-99 · No test checks the note on a successful output just under the cap · follows AGT-90, generation 2** · `.claude/hooks/large_reads.py:391`, `tests/test_large_reads.py:637-665, 922` · confirmed · found 2026-12-07 by a reviewer (Opus)
  - **Defect.** `cut = failed and len(outputs[0].encode()) >= FAILURE_CUT - TRIMMED`. The tests' successful outputs
    that no file holds are at most 9,000 bytes, below `FAILURE_CUT - TRIMMED`, 9,900. The one larger,
    `_bash("x" * 10_000)` in `test_a_subagents_bash_output_gets_none`, is checked only for having a note. AGT-90's
    tests cover the failed outputs, at 9,900 and 9,899 bytes.
  - **Scenario.** A refactor drops `failed and`, and every test passes. A successful output of 9,950 bytes, which the
    cap lets through whole, then gets a note saying only its first 10,000 bytes reached the context. The lead runs the
    command again, or hands it off, for nothing.
  - **Fix.** A defect, a useful test missing: a successful output of 9,950 bytes, with no saved file, gets the note
    that all of it reached the context.
  - **Resolution: done** (2026-12-07).
    - **Test:** `test_a_successful_output_just_under_the_cap_reached_the_context_whole` (`tests/test_large_reads.py`):
      a successful output of 9,950 bytes, with no saved file, gets "was 9,950 characters" and "all of it reached
      your context". It passed with the hook as it is, and failed with `failed and` dropped, the note saying "at
      least".
    - **Cause:** no test covered the case. The hook's code was right.
    - **Fix:** the test.

- [x] **AGT-100 · AGENTS.md and the skills still ask a failing test of every fix, a Low that is no defect included · follows AGT-97, generation 2** · `.claude/skills/address-review/SKILL.md:3, 20`, `.claude/skills/project-code-review/SKILL.md:258`, `.claude/agents/developer.md:94`, `AGENTS.md:41-48`, `README.md:63` · confirmed · found 2026-12-07 by two reviewers (Opus)
  - **Defect.** The address-review skill's step 1 spares a Low that is no defect the failing test, but:
    - AGENTS.md: "Every new feature or fix comes with a test", whose one exception is a fix of the instructions alone,
      and "fixing an issue, write the tests [...] run them and watch them fail";
    - the address-review skill's description, "Each finding is handled test first", and its "each finding gets its own
      test and its own fix";
    - the review skill's "test first, then the fix", README.md's "fixes findings, test first", and `developer.md`'s
      "the failing run before the fix included".
  - **Scenario.** The developer gets a Low that is no defect in code, such as TST-103, follows AGENTS.md and adds a
    test, or a reviewer reports the test missing: the chain that AGT-97 closed in step 1 alone.
  - **Fix.** No defect, so narrowings: AGENTS.md's rule asks its test of the fix of a defect
    (`.claude/agents/reviewer.md`, Severity), and the other texts say the same, or drop "test first".
  - **Resolution: done** (2026-12-07).
    - **Test:** none: no defect.
    - **Fix:** AGENTS.md: "Every new feature or fix of a defect comes with a test", and its rule on tests first
      speaks of fixing a defect, pointing once to `.claude/agents/reviewer.md`, Severity. The address-review skill's
      description and steps ask a test of each defect. The review skill drops "test first, then", `developer.md`
      asks the failing run before the fix of a defect, and README.md's row drops "test first".
    - **Also covered:** a search for "test first", "failing test", "failing run" and "every fix": the other hits
      point to AGENTS.md's narrowed rule, or are about settling a finding.
  - Questioned by AGT-103 (2026-12-07).
  - Note (2026-12-07): the review process aligned with `substance-designer-mcp`'s main, at the user's word, undid part
    of this fix: AGENTS.md, the `address-review` skill and `developer.md` ask a failing test of every fix again.

- [x] **AGT-101 · The plan template says when and why Where things stand is replaced, which AGENTS.md says** · `.claude/skills/delegate/PLAN_TEMPLATE.md:11-12` · confirmed · found 2026-12-07 by a reviewer (Opus)
  - **Defect.** "replaced whole before each commit, never added to [...] A compaction may come at any time, so this is
    enough to go on from." AGENTS.md: "Before each commit on a branch, the lead replaces PLAN.md's section Where things
    stand [...] so that a compaction, which can come without warning, loses at most the work since the last commit."
  - **Scenario.** The moment of the update changes in one, and the lead follows the other (AGENTS.md, Say each thing
    in one doc).
  - **Fix.** No defect, so a deletion: the comment keeps what the section holds, and points to AGENTS.md for when it
    is replaced.
  - **Resolution: done** (2026-12-07).
    - **Test:** none: no defect.
    - **Fix:** the template's comment: "Where the work is now: what is done, what runs now, what comes next. When
      the lead replaces it: AGENTS.md."

- [x] **AGT-102 · Two skills restate what AGENTS.md says** · `.claude/skills/address-review/SKILL.md:104-105`, `.claude/skills/blender-check/SKILL.md:193-194` · confirmed · found 2026-12-07 by a reviewer (Opus)
  - **Defect.**
    - The address-review skill lists, "beyond" AGENTS.md's Review your own work, a test that "cleans up only when every
      step succeeds (no `addCleanup`, no `finally`)". AGENTS.md asks: "does every test clean up on failure too".
    - The `blender-check` skill: "a command still running then goes on in the background (Claude Code's tools
      reference, "Foreground commands that move to the background")", which AGENTS.md says, with the same citation.
  - **Scenario.** One copy changes and the other doesn't (AGENTS.md, Say each thing in one doc).
  - **Fix.** No defect, so deletions: the clause goes from the address-review skill, and `blender-check` points to
    AGENTS.md, Delegating to subagents.
  - **Resolution: done** (2026-12-07).
    - **Test:** none: no defect.
    - **Fix:** the address-review skill's clause on cleanup is gone. `blender-check` points to AGENTS.md, Delegating
      to subagents, for what a command does past its timeout.
    - **Also covered:** the tools reference's "Foreground commands that move to the background" is left only in
      AGENTS.md.
  - Questioned by AGT-104 (2026-12-07).

- [x] **TST-113 · The test of a name past ASCII restates the comment of the code it tests · follows TST-111 and TST-110, generation 3** · `tests/test_review.py:211` · confirmed · found 2026-12-07 by a reviewer (Opus)
  - **Defect.** "git quotes and escapes such a name by default (core.quotePath), and no file has the quoted name",
    beside `tests/docs_text.py`'s "-z: a name past ASCII as it is, not quoted (core.quotePath)". TST-110's fix brought
    the pattern TST-111 removed in four places.
  - **Scenario.** One copy changes and the other doesn't (AGENTS.md, Say each thing in one doc).
  - **Fix.** No defect, so a deletion: the comment goes, as the test's name says what it checks.
  - **Resolution: done** (2026-12-07).
    - **Test:** none: no defect.
    - **Fix:** the test's comment is gone. The comment on `-z` in `tests/docs_text.py` is the only one.

- [x] **AGT-103 · `reviewer.md` and the developer's description still say every fix adds a test · follows AGT-100, generation 3** · `.claude/agents/reviewer.md:136`, `.claude/agents/developer.md:3` · confirmed · found 2026-12-07 by a reviewer (Opus)
  - **Defect.** `reviewer.md`'s Follow-up chains: "Every fix here adds a test and often a sentence in the docs". The
    developer's description: "It works test first", the words AGT-100 dropped from README.md's row for it. AGT-100's
    search missed both.
  - **Scenario.** None acts on them: AGENTS.md and the address-review skill's step 1 say it right. One copy of the rule
    still says otherwise (AGENTS.md, Say each thing in one doc).
  - **Fix.** No defect, so narrowings: "Every fix of a defect here adds a test", and the description drops "test
    first".
  - **Resolution: done** (2026-12-07).
    - **Test:** none: no defect.
    - **Fix:** `reviewer.md`: "Every fix of a defect here adds a test". The developer's description drops "It works
      test first".
    - **Also covered:** a search, case ignored, for "every fix", "test first", "its test" and "failing test" in the
      agents, the skills, AGENTS.md and README.md narrowed two more: the review skill's Who settles what speaks of
      the failing test of a defect, and the address-review skill's Recording decisions drops "its test". The other
      hits ask nothing of a Low that is no defect.
  - Questioned by AGT-111 (2026-12-07).
  - Note (2026-12-07): the review process aligned with `substance-designer-mcp`'s main, at the user's word, undid part
    of this fix: `reviewer.md` and the review skill speak of every fix's test again.

- [x] **AGT-104 · The address-review skill's review of the tests restates the lists it points to · follows AGT-102, generation 2** · `.claude/skills/address-review/SKILL.md:43-45` · confirmed · found 2026-12-07 by a reviewer (Opus)
  - **Defect.** "(step 6's lists apply to tests too): would each one fail on the bug, or would it pass on state an
    earlier check left, a value already there, a comparison any rule satisfies? Does it clean up when a step fails?"
    The cleanup question is AGENTS.md's, which AGT-102 removed from step 6. "a value already there" is AGENTS.md's
    too, and the comparison is step 6's.
  - **Scenario.** One copy changes and the other doesn't (AGENTS.md, Say each thing in one doc).
  - **Fix.** No defect, so a deletion: the point keeps its first clause and the pointer to step 6's lists.
  - **Resolution: done** (2026-12-07).
    - **Test:** none: no defect.
    - **Fix:** the point keeps its first clause and the pointer to step 6's lists. The questions are gone.

- [x] **AGT-106 · The hook doesn't count a reading call that starts with `cd` or holds an `echo`** · `.claude/hooks/large_reads.py:291, 468-477`, `tests/test_large_reads.py:732-781` · confirmed · found 2026-12-07 by a reviewer (Opus)
  - **Defect.** `READERS` lacks `cd` and `echo`, and `_only_reads` counts a call only when every simple command in it
    reads. So `cd <the repository> && sed -n 1,3p tests/test_run_tests.py`, which TST-112 records among the lead's
    commands, or `sed -n 1,9p a.py; echo ---; sed -n 1,9p b.py`, is no reading call.
  - **Scenario.** The lead researches with a dozen such commands in a turn. The count stays at 0, and the note that
    sends that research to the `analyst` never comes, while the same commands with absolute paths get it at the
    eighth. The count the note gives is short by each such call.
  - **Fix.** A defect, a wrong result in common use: `cd` and `echo` count as reading, with a reading call and a writing
    one that each starts with `cd` in the tests' cases.
  - **Resolution: done** (2026-12-07).
    - **Test:** `test_each_reading_call_counts` (`tests/test_large_reads.py`), with `cd tests && sed -n 1,3p
      conftest.py`, `sed -n 1,9p a.py; echo ---; sed -n 1,9p b.py`, and `cd` and `echo` added to the case of every
      reader. The three failed before the fix, uncounted. `cd tests && rm x`, added to the other calls, stays
      uncounted.
    - **Cause:** `READERS` lacked `cd` and `echo`, and a call counts only when each of its commands reads.
    - **Fix:** `cd` and `echo` are in `READERS`, the developer's choice over a set of their own, and the module
      docstring names them.
    - **Also covered:** a redirection into a file still leaves a call uncounted, `echo x > f` included.
  - Questioned by AGT-109 (2026-12-07).

- [x] **TST-114 · Comments in the tests and the configs still give reasons other files give · follows TST-111, generation 3** · `tests/test_docs.py:297, 472`, `tests/test_review.py:743, 751-752`, `tests/test_agents.py:196`, `tests/test_run_tests.py:97`, `tests/test_large_reads.py:743`, `ruff.toml:4` · confirmed · found 2026-12-07 by two reviewers (Opus)
  - **Defect.**
    - "GitHub drops a tag it doesn't know, such as a bare `<date>`", in `tests/test_docs.py` and twice in
      `tests/test_review.py`: the comment on `HTML_TAG` in `tests/docs_text.py` gives it.
    - "an agent with Bash gets no Grep or Glob tool: it searches with grep and find", in `tests/test_agents.py` and
      `tests/test_large_reads.py`: `reviewer.md` and `analyst.md` say it.
    - "an editor may save a file with a byte-order mark", in `tests/test_docs.py`: `read`'s docstring gives it.
    - "the tests empty the open file, which in a Blender with a window is the user's", in `tests/test_run_tests.py`:
      `run_tests.py`'s message gives it.
    - "Blender 5.2's own Python", in `ruff.toml`: `.claude/rules/python.md`, One Python, says it.
  - **Scenario.** One copy changes and the other doesn't (AGENTS.md, Say each thing in one doc). TST-88, TST-111 and
    TST-113 each found a few more of these.
  - **Fix.** No defect, so deletions, in one sweep of every comment and docstring in `tests/` and the configs: each
    keeps what its test or setting does, or goes. The dated measurements TST-87 kept, and the repeats within one file,
    stay.
  - **Resolution: done** (2026-12-07).
    - **Test:** none: no defect.
    - **Fix:** one sweep of the comments and docstrings in `tests/` and the configs. Each that gave a reason another
      file holds keeps what its test or setting does, and points to that file, in `ruff.toml`, `tests/test_docs.py`,
      `tests/test_review.py`, `tests/test_agents.py`, `tests/test_lint.py` and `tests/test_large_reads.py`. The
      comment in `tests/test_run_tests.py` is gone.
    - **Also covered:** left as they are: the dated measurements TST-87 kept, comments whose reason no other file
      gives, the homes other files point to, and the repeats within one file. The fact about Grep and Glob stays in
      `reviewer.md`, `analyst.md` and the hook's comment, outside the sweep.
  - Questioned by TST-119 (2026-12-07).

- [x] **TST-115 · The root docs say facts that other docs hold** · `README.md:60-68`, `AGENTS.md:85-86`, `DECISIONS.md:14-15`, `.claude/rules/python.md:46-47` · confirmed · found 2026-12-07 by a reviewer (Opus)
  - **Defect.**
    - README.md's table of agents restates each agent's `description:`, and its sentence on the loop has drifted from
      the review skill's step 7: "each step is built and reviewed, round after round, until the reviews converge".
    - AGENTS.md: "DECISIONS.md is the memory for the whole project, and ROADMAP.md holds the work for later", which
      DECISIONS.md's opening and `.claude/rules/docs.md`'s table say.
    - DECISIONS.md: "Measured Blender behaviour lives in a comment beside the code that relies on it", a narrower copy
      of `docs.md`'s table.
    - `python.md`: "mypy can take code that runs as unreachable, and checks nothing in it", which `mypy.ini`'s comment
      on `warn_unreachable` says beside the setting.
    - The sweep to one doc dropped `docs.md`'s note that two repeats were deliberate, README.md's account of the workflow
    one of them, but left the repeats.
  - **Scenario.** One copy changes and the other doesn't. AGT-100 changed README.md's row for the developer and missed
    its description, which AGT-103 then fixed.
  - **Fix.** No defect, so deletions with pointers: README.md's table keeps the agents' names and points to their
    files, and the sentence on the loop goes; AGENTS.md drops the two clauses; DECISIONS.md points to `docs.md`'s
    table; `python.md` points to `mypy.ini`'s comment.
  - **Resolution: done** (2026-12-07).
    - **Test:** none: no defect.
    - **Fix:** README.md's table keeps the agents' names, links each one's file and points to its description; the
      sentences on the loop are gone. AGENTS.md drops its clauses on DECISIONS.md and ROADMAP.md. DECISIONS.md points
      to `.claude/rules/docs.md`'s table, and `.claude/rules/python.md` to `mypy.ini`'s comment on
      `warn_unreachable`.
  - Questioned by TST-120 (2026-12-07).

- [x] **AGT-108 · The rule for the Blender scripts still has a new script's folder join its `paths:`** · `.claude/rules/blender-scripts.md:8-9` · confirmed · found 2026-12-07 by a reviewer (Opus)
  - **Defect.** "A new script's folder joins this rule's `paths:` (README.md, Adding a script)." README.md's step 4,
    since the twenty-seventh round's batch, adds a glob of the script's Python files, as `collection_bake/*.py` is.
  - **Scenario.** An agent adds `newscript/**`. The rule then loads for the script's tests too, where it says the
    script imports no module beside it, while the tests import theirs.
  - **Fix.** No defect, so a deletion: "A new script joins this rule's `paths:`", with its pointer.
  - **Resolution: done** (2026-12-07).
    - **Test:** none: no defect.
    - **Fix:** the rule says "A new script joins this rule's `paths:` (README.md, Adding a script)".
    - **Also covered:** only README.md's step 4 says what a new script adds to a `paths:`, a glob of its Python files.

- [x] **AGT-109 · The hook doesn't count a reading call that runs `awk` · follows AGT-106, generation 2** · `.claude/hooks/large_reads.py:291` · measured · found 2026-12-07 by a reviewer (Opus)
  - **Defect.** `READERS` lacks `awk`, so `awk '/^## Steps/,/^## Waiting/' f | grep -n x | cut -c1-130` is no reading
    call. AGT-106 added `cd` and `echo` alone. The lead measured its one-line Bash calls in this project's four
    transcripts on 2026-12-07: of 426, the programs that read are all in `READERS` but `awk`, in 43.
  - **Scenario.** AGT-106's: the count is short by each such call, and the note comes late or never.
  - **Fix.** A defect, a wrong result in common use: `awk` counts as reading, in the case of every reader too. An
    `awk` that writes to a file joins `sed -i` among the docstring's approximate cases.
  - **Resolution: done** (2026-12-07).
    - **Test:** `test_each_reading_call_counts` (`tests/test_large_reads.py`): the case of every reader ends in
      `; awk 1 f`. It failed before the fix with `[] == [8]`, uncounted, and passes after. The case's comment no
      longer calls `cd` and `echo` programs that read.
    - **Cause:** `READERS` lacked `awk`.
    - **Fix:** `awk` is in `READERS`, and the docstring's approximate cases include an `awk` that writes to a file.
    - **Also covered:** the lead's measurement found `awk` the only reader missing, and no other list of readers
      exists.
  - Note (2026-12-07): `GIT_READS` lists the git commands that read. The thirtieth round's
    measurement found five more of them, with `pwd` and `date`, in 12 of the lead's 450 calls.

- [x] **TST-116 · `run_tests.py`'s docstring says where a script's tests go, which README.md says** · `run_tests.py:8` · confirmed · found 2026-12-07 by a reviewer (Opus)
  - **Defect.** "Every script keeps its tests in its own folder: <script>/tests/test_*.py", which README.md's Adding a
    script, step 2, says since the twenty-seventh round's batch fixed both.
  - **Scenario.** One copy changes and the other doesn't (AGENTS.md, Say each thing in one doc).
  - **Fix.** No defect, so a deletion: the line goes. `find_tests` shows the glob.
  - **Resolution: done** (2026-12-07).
    - **Test:** none: no defect.
    - **Fix:** the line is gone from `run_tests.py`'s docstring.
  - Questioned by TST-117 (2026-12-07).
  - Questioned by TST-118 (2026-12-07).

- [x] **TST-117 · The tooling tests' shared module says where the Blender tests live, which README.md says · follows TST-116, generation 2** · `tests/conftest.py:2` · confirmed · found 2026-12-07 by a reviewer (Opus)
  - **Defect.** "The tests of the Blender scripts are in each script's folder (run_tests.py)." README.md's Adding a
    script, step 2, says where a script's tests go, and TST-116 removed the same copy from `run_tests.py`, whose
    docstring the pointer led to.
  - **Scenario.** One copy changes and the other doesn't (AGENTS.md, Say each thing in one doc).
  - **Fix.** No defect, so a deletion: the sentence goes.
  - **Resolution: done** (2026-12-07).
    - **Test:** none: no defect.
    - **Fix:** the sentence is gone from `tests/conftest.py`'s docstring.
    - **Also covered:** a search outside README.md for where a script's tests go finds the code, pointers to
      README.md, and paths of one script's folder, but no other copy of the rule.

- [x] **TST-119 · Two test comments still restate a rule · follows TST-114, generation 4** · `tests/test_lint.py:37-38`, `tests/test_agents.py:210` · confirmed · found 2026-12-07 by a reviewer (Opus)
  - **Defect.** `STAYS`'s comment: "a poll of a state nothing announces, or a limit that is a safety net", which
    `.claude/rules/python.md`, Never wait a measured time, says. `tests/test_agents.py`: "every agent loads AGENTS.md,
    so", which AGENTS.md says. TST-114's sweep missed both.
  - **Scenario.** One copy changes and the other doesn't (AGENTS.md, Say each thing in one doc).
  - **Fix.** No defect, so deletions: each comment keeps what its test checks, with a pointer to the rule.
  - **Resolution: done** (2026-12-07).
    - **Test:** none: no defect.
    - **Fix:** `STAYS`' comment points to `.claude/rules/python.md`, Never wait a measured time, for the reason, and
      `tests/test_agents.py` drops "every agent loads AGENTS.md, so".
  - Questioned by TST-126 (2026-12-07).

- [x] **TST-120 · The docs still say three things in two or three places · follows TST-115, generation 2** · `.claude/skills/address-review/SKILL.md:64-66`, `.claude/skills/blender-check/SKILL.md:84-88`, `.claude/rules/python.md:47-48`, `.claude/rules/blender-tests.md:10`, `ruff.toml:1-3` · confirmed · found 2026-12-07 by a reviewer (Opus)
  - **Defect.**
    - What a test that passes before the fix means: AGENTS.md's Start with the tests, "either the defect isn't real
      or the test can't see it: read the test against the defect to tell which", which the address-review skill's
      step 2 and `blender-check`'s The order each say again.
    - Why a lookup by name goes through `by_name`: `python.md`'s "as the stubs' `get()` never finds anything", which
      `by_name`'s docstring gives.
    - `blender-tests.md`'s "Load it before running one", AGENTS.md's instruction, and `ruff.toml`'s header, which
      gives ruff's commands that `python.md`'s After editing gives.
  - **Scenario.** One copy changes and the others don't (AGENTS.md, Say each thing in one doc).
  - **Fix.** No defect, so deletions with pointers: the two skills point to AGENTS.md's Start with the tests for what
    a passing test means and keep their own steps; `python.md` drops the reason; `blender-tests.md` drops the sentence;
    `ruff.toml`'s header drops the commands.
  - **Resolution: done** (2026-12-07).
    - **Test:** none: no defect.
    - **Fix:** the address-review skill's step 2 and `blender-check`'s The order point to AGENTS.md's Start with the
      tests for what a passing test means, and keep their own steps. `python.md` drops the reason for `by_name`,
      `blender-tests.md` its "Load it before running one", and `ruff.toml`'s header its commands.
    - **Also covered:** `mypy.ini`'s command is given nowhere else, so it stays. README.md's commands stay.

- [x] **TST-121 · DECISIONS.md's bold line on low-value findings says more than its entry · follows TST-89, generation 3** · `DECISIONS.md:45` · confirmed · found 2026-12-07 by a reviewer (Opus)
  - **Defect.** "**Low-value findings about the tests and docs are not raised.**" The entry covers two cases since
    TST-89: a leftover in a test, and wording that misleads no one. `reviewer.md`'s Severity has a reviewer report a
    test weaker than it says, and counts a test that passes on a bug a defect.
  - **Scenario.** DECISIONS.md drops a finding that contradicts an entry. A reviewer who reads the bold line alone drops
    a Low on a test that is a defect.
  - **Fix.** No defect, so a narrowing: the bold line names the entry's two cases.
  - **Resolution: done** (2026-12-07).
    - **Test:** none: no defect.
    - **Fix:** the bold line reads "**Leftovers in tests, and wording that misleads no one, are not findings.**".
    - **Also covered:** no doc or test quotes the old line.
  - Questioned by TST-123 (2026-12-07).

- [x] **AGT-110 · The rule for generation 3 is now a narrower copy of Severity's · follows AGT-107, generation 3** · `.claude/agents/reviewer.md:143-146`, `.claude/skills/address-review/SKILL.md:106-108`, `.claude/skills/project-code-review/SKILL.md:237-241` · confirmed · found 2026-12-07 by a reviewer (Opus)
  - **Defect.** `reviewer.md`'s Severity: "The suggested fix of a Low that is no defect only deletes or narrows: it
    adds no sentence and no check", at every generation. The bullet for generation 3 asks the same of a subset, a Low
    that is no defect and about a claim, and the address-review skill's step 6 says it a third time. The twenty-sixth
    round decided every finding above Low is a defect, so nothing about a fix depends on its generation now.
  - **Scenario.** The copy drifts from Severity again, as AGT-105 and AGT-107 each found (AGENTS.md, Rethink the design
    when fixes chain).
  - **Fix.** No defect, so deletions: the bullet and step 6's sentence go, and the review skill keeps the mark of a
    generation, without limiting what a fix may do by it.
  - **Resolution: done** (2026-12-07).
    - **Test:** none: no defect.
    - **Fix:** the bullet for generation 3 is gone from `reviewer.md`, and its sentence from the address-review
      skill's step 6. The review skill's Follow-up chains keeps the mark of a generation, without a limit on a fix.
    - **Also covered:** a search for "generation" in `.claude/`, AGENTS.md, DECISIONS.md, README.md and ROADMAP.md
      finds texts that mark or report one, the rule for generation 5 on wording, and a defect in a script's code at
      any generation. None ties a fix to a generation.
  - Questioned by TST-124 and AGT-113 (2026-12-07).
  - Note (2026-12-07): the review process aligned with `substance-designer-mcp`'s main, at the user's word, brought back
    that repository's text over this fix, which no longer stands.

- [x] **AGT-111 · The developer's file still says to write the tests first for every unit · follows AGT-103, generation 4** · `.claude/agents/developer.md:34` · confirmed · found 2026-12-07 by a reviewer (Opus)
  - **Defect.** "3. **Write the tests first** (AGENTS.md, Start with the tests; [...])", for every unit, while
    AGENTS.md asks a test of a new feature and the fix of a defect. AGT-103's search for "test first" missed the plural.
  - **Scenario.** The developer gets a Low that is no defect in code and writes a test for it. Its next step sends
    findings to the address-review skill, which says it right.
  - **Fix.** No defect, so a narrowing: the tests first where AGENTS.md's Start with the tests asks for them.
  - **Resolution: done** (2026-12-07).
    - **Test:** none: no defect.
    - **Fix:** "**Write the tests first** where they are asked for (AGENTS.md, Start with the tests; [...])".
  - Note (2026-12-07): the review process aligned with `substance-designer-mcp`'s main, at the user's word, brought back
    that repository's text over this fix, which no longer stands.

- [x] **AGT-112 · The `delegate` skill says who asked for a rule** · `.claude/skills/delegate/SKILL.md:24-26` · confirmed · found 2026-12-07 by a reviewer (Opus)
  - **Defect.** "The user asked for one already: the Opus rounds after the last step [...]". Who asked for a rule is
    only in the records (AGENTS.md, second paragraph). The test of attributions catches only dated forms.
  - **Scenario.** The record and the skill drift apart on who asked, and when.
  - **Fix.** No defect, so a narrowing: the skill names the Opus rounds as the exception, pointing to the review
    skill's step 7, without saying who asked.
  - **Resolution: done** (2026-12-07).
    - **Test:** none: no defect.
    - **Fix:** "The Opus rounds after the last step, on the entire branch and on its fixes, are the exception (the
      `project-code-review` skill, step 7)."
    - **Also covered:** a search of the agents, the skills, the rules, AGENTS.md and README.md finds no other
      sentence saying who asked for a rule. The rest say who decides or approves something.

- [x] **TST-122 · `run_tests.py` refuses two test modules of one name, which the tooling suite refuses already · follows TST-118, generation 3** · `run_tests.py:27-31`, `tests/test_run_tests.py:84` · measured · found 2026-12-07 by a reviewer (Opus)
  - **Defect.** TST-118's fix made `find_tests` raise `ValueError` on a second module of one name in the scripts'
    `tests` folders, with `test_two_scripts_modules_of_one_name_stop_the_run`. mypy refuses such a pair already:
    `mypy.ini` puts every script's `tests` folder on its path, which `test_mypy_knows_every_scripts_tests_folder`
    checks.
  - **Scenario.** A runner's probe gave two scripts a `tests/test_shared.py` each. The tooling suite failed three ways:
    `test_mypy_knows_every_scripts_tests_folder` while `mypy.ini` lacked the new folder, then mypy's "Duplicate module
    named "test_shared"", exit 2, and `test_mypy_strict_finds_nothing`. Types run with every change (AGENTS.md, Running
    the tests), so such a pair never reaches a wrong result, and the check in `run_tests.py` adds nothing.
  - **Fix.** No defect, so deletions: the check, its test, and the docstring's words on it.
  - **Resolution: done** (2026-12-07).
    - **Test:** none: no defect. `tests/test_run_tests.py` passed before and after, 8 then 6, without the deleted
      test's two cases, and so did `tests/test_types.py` and a Blender test by name through `run_tests.py`.
    - **Fix:** `run_tests.py` and `tests/test_run_tests.py` are as before TST-118's fix: the check, its comment, the
      `folders` local and the test are gone.
    - **Also covered:** no other text speaks of the check. `tests/test_types.py`'s "by its bare name" is about mypy's
      path, and holds.

- [x] **TST-123 · DECISIONS.md's bold line still spares every leftover in a test · follows TST-121, generation 4** · `DECISIONS.md:45` · confirmed · found 2026-12-07 by a reviewer (Opus)
  - **Defect.** The bold line says "Leftovers in tests, and wording that misleads no one, are not findings." The rule
    it points to, `.claude/agents/reviewer.md`, Follow-up chains, spares only a leftover that no later check depends
    on.
  - **Scenario.** A reviewer who reads the bold line alone drops a leftover that a later test reads, which reviewer.md
    makes a suspicion.
  - **Fix.** No defect, so a narrowing: "Leftovers in tests that no later check depends on, and wording that misleads
    no one, are not findings."
  - **Resolution: done** (2026-12-07).
    - **Test:** none: no defect.
    - **Fix:** the bold line reads "**Leftovers in tests that no later check depends on, and wording that misleads no
      one, are not findings.**".

- [x] **TST-124 · A test comment points to chain limits that AGT-110 deleted · follows AGT-110, generation 4** · `tests/test_review.py:692` · confirmed · found 2026-12-07 by a reviewer (Opus)
  - **Defect.** `test_every_follow_up_has_the_generation_of_its_chain` says "the chain limits rest on that number
    (`.claude/agents/reviewer.md`, Follow-up chains)". AGT-110 deleted the rule for generation 3, the last limit
    there. The number now gives the review log's longest chain (the `project-code-review` skill, Follow-up chains).
  - **Scenario.** An agent looks for the limits in reviewer.md and finds none.
  - **Fix.** No defect, so a narrowing: the comment points to the review skill's Follow-up chains, or goes.
  - **Resolution: done** (2026-12-07).
    - **Test:** none: no defect.
    - **Fix:** the comment is deleted.

- [x] **AGT-113 · The `address-review` skill still lets the fix of a Low that is no defect add a test · follows AGT-110, generation 4** · `.claude/skills/address-review/SKILL.md:104-105` · confirmed · found 2026-12-07 by a reviewer (Opus)
  - **Defect.** Step 6: "When a sentence claims more than its test measures, prefer narrowing the sentence to writing
    a stronger test, unless the extra claim is something an agent needs in order to act." The fix of a Low that is no
    defect adds no check (`.claude/agents/reviewer.md`, Severity). AGT-110 deleted the sentence of step 6 that held
    such a fix to its generation.
  - **Scenario.** The developer fixes a Low that is no defect, judges the extra claim needed, and writes a stronger
    test, which the next round reviews as one more link of the chain.
  - **Fix.** No defect, so a narrowing: the sentence speaks of the fix of a defect.
  - **Resolution: done** (2026-12-07).
    - **Test:** none: no defect.
    - **Fix:** step 6's sentence begins "In the fix of a defect, when a sentence claims more than its test
      measures".
  - Note (2026-12-07): the review process aligned with `substance-designer-mcp`'s main, at the user's word, brought back
    that repository's text over this fix, which no longer stands.
- [x] **TST-125 · Rules of the review process and the loop that no test pins, though AGENTS.md asks one of every fix of the agents' instructions** · `tests/test_agents.py:1-5` · confirmed · found 2026-12-07 by a reviewer (Opus)
  - **Defect.** AGENTS.md, Every new feature or fix comes with a test: "a fix of their instructions one that pins the
    rule". No test here names:
    - seven rules worded here as in `substance-designer-mcp`, whose tests pin them: "A false finding stays in",
      "never for a false finding", "is no decision and stays in", "Read `DECISIONS.md` (repo root) first", "The header
      ends before" and "The user decides: another round" (its `tests/unit/test_review_lookup.py`), and the rule on
      tests that fail at random (its `tests/unit/test_agents.py`);
    - the changes of instructions since the thirty-first round: the `delegate` skill's stop list ending "blocks the
      next step.", `developer.md`'s step 3, the `cleanup-review` skill's step 3 and `docs.md`'s row for PLAN.md.
  - **Scenario.** A later edit drops "never for a false finding", or brings back the stop list's dropped reason, and
    every test still passes.
  - **Fix.** A test that pins each rule, the other repository's adapted as the earlier ports in
    `tests/test_agents.py` were.
  - **Resolution: done** (2026-12-07).
    - **Test:** in `tests/test_agents.py`, from the other repository's: `test_a_false_finding_gets_no_decisions_entry`,
      `test_a_review_reads_decisions_first_then_review`, `test_the_cleanup_says_where_the_header_ends`,
      `test_the_user_decides_another_round_or_the_final_check` and
      `test_the_users_rule_on_tests_that_fail_at_random_keeps_its_wording`. For the four changes:
      `test_the_loop_stops_for_the_users_blocking_decisions_only`, `test_the_developer_writes_the_tests_first`,
      `test_a_cleanup_removes_the_checked_entries_and_the_review_logs_entries` and
      `test_docs_md_says_what_plan_md_holds`. The rules were in place already, so each pin failed on a scratch copy:
      with its phrase deleted, or with the file as the thirty-first round's fixes left it.
    - **Fix:** the tests alone. The other repository's checks that wording this repository never had stays out are
      left out.
  - Questioned by TST-137 (2026-12-07).
- [x] **TST-126 · The ported rule tests' comments restate the skills, and one contradicts step 7 · follows TST-119, generation 5** · `tests/test_agents.py:341-342` · confirmed · found 2026-12-07 by a reviewer (Opus)
  - **Defect.** `tests/test_agents.py:341-342`: "a change after the converging round goes to no review of its own, and
    a review the user asks for doesn't join the loop. Every finding counts towards the convergence, but none needs to
    be closed for it". No doc says the first two, and the review skill's step 7 has the reviews converge once "the
    developer has fixed its findings". Four other comments give the skills' reasons (AGENTS.md, Say each thing in one
    doc): `:270` (the `delegate` skill's How changes reach the agents), `:366-368` (the review skill's Follow-up
    chains), `:430-431` (its Scope) and `:441-442` (its step 3).
  - **Scenario.** An agent reads the test as the rule, and takes the reviews as converged with the round's findings
    still open.
  - **Fix.** Generation 5, on tests: each comment is deleted or narrowed to what its test asserts, and no check is
    added.
  - **Resolution: done** (2026-12-07).
    - **Test:** none: generation 5, on tests.
    - **Fix:** the comments at `:270`, `:366-368` and `:441-442` deleted; `:341-342` narrowed to "wording step 7 no
      longer has", and `:430-431` to "the two whole-branch commands leave REVIEW.md out too".
    - **Also covered:** two more comments that said more than their tests, above
      `test_a_few_lows_drive_no_review_round` and `test_the_user_decides_each_unspecified_item`, deleted by the lead.
- [x] **TST-127 · AGENTS.md asks a pinning test of every fix of instructions, which a late fix may not add** · `AGENTS.md:39-41` · confirmed · found 2026-12-07 by two reviewers (Opus)
  - **Defect.** AGENTS.md: "a fix of their instructions one that pins the rule". `.claude/agents/reviewer.md`,
    Follow-up chains, on a Low or Low-medium at generation 3 or later, only about tests or docs: "It never adds a
    check or makes one stronger". The `address-review` skill's step 6: "Don't add a new check for it".
    `substance-designer-mcp`'s AGENTS.md has no clause on fixes of instructions, so it never meets the two together.
  - **Scenario.** The developer narrows an instruction for a generation-3 Low. Following AGENTS.md it adds a pin, and
    the chain grows. Following the skill it adds none, and the next round reports the missing pin.
  - **Fix.** AGENTS.md's clause names that exception, by a pointer to `reviewer.md`, Follow-up chains.
  - **Resolution: done** (2026-12-07).
    - **Test:** `test_every_fix_starts_with_a_failing_test_and_a_late_follow_up_only_narrows` failed without the
      exception in AGENTS.md.
    - **Fix:** AGENTS.md: "A late follow-up adds no check when its fix only narrows a claim
      (`.claude/agents/reviewer.md`, Follow-up chains)." The conditions stay behind the pointer.
    - **Also covered:** `tests/test_agents.py`'s docstring, which restated the clause, points to AGENTS.md. AGENTS.md's
      Start with the tests and the `address-review` skill's step 1 name no exception, and its step 6 does, as in the
      other repository: left as they are.
- [x] **TST-128 · REVIEW.md doesn't say which fixes the alignment with `substance-designer-mcp` undid** · `REVIEW.md:4129` · confirmed · found 2026-12-07 by two reviewers (Opus)
  - **Defect.** On 2026-12-07, at the user's word, the other repository's text came back over the fixes of several
    findings, AGT-100, AGT-110, AGT-111 and AGT-113 among them, and over items of the logs' Decided by the lead lines.
    No line of REVIEW.md says so. Only PLAN.md does, which the merge deletes.
  - **Scenario.** A reviewer rechecking AGT-111 finds `developer.md` saying "Write the tests first" again, and reports
    a regression. The report at the convergence reads the lead's choices from the logs, and shows reversed ones as
    standing.
  - **Fix.** A note under each entry whose fix the alignment undid, and a line in this round's log naming the Decided
    by the lead items it reversed. REVIEW.md is the lead's, so the lead writes both.
  - **Resolution: done** (2026-12-07).
    - **Test:** none: the lead's record.
    - **Fix:** a note under each of the 37 entries whose fix the alignment undid in whole or in part, from an analyst's
      check of each resolution against the four commits of the alignment, and a line under this round's Resolutions
      assessed naming the Decided by the lead items it reversed.
- [x] **TST-129 · The table by model has no rows for the developer's four runs that aligned the review process** · `REVIEW.md:170` · confirmed · found 2026-12-07 by a reviewer (Opus)
  - **Defect.** REVIEW.md's header: "The developer gets a row for each run". The table's last developer row is the
    thirty-first round's fixes. The four runs after it, which aligned the review process with
    `substance-designer-mcp`, have none: 496,627 tokens in all, by their completion notices.
  - **Scenario.** The Total row leaves out half a million tokens of the branch, in the column the user kept for its
    measured figures.
  - **Fix.** Four developer rows, from the completion notices, and the Total row updated.
  - **Resolution: done** (2026-12-07).
    - **Test:** none: the lead's record. The docs tests check the Total row's sums.
    - **Fix:** four developer rows, of 121,815, 156,321, 104,296 and 114,195 tokens, from the completion notices, and
      the Total row.
- [x] **AGT-114 · Three rules on reviews still differ from `substance-designer-mcp`'s main, and the alignment named none of them to the user** · `.claude/agents/reviewer.md:74-76, 86-87`, `.claude/skills/project-code-review/SKILL.md:170`, `AGENTS.md:105` · confirmed · found 2026-12-07 by a reviewer (Opus)
  - **Defect.** The user, 2026-12-07: "lets perfectly align", and "from my decisions keep the 5th entry only". Three
    rules have neither the other repository's text nor a kept word of the user's, and the comparison the alignment
    started from listed none of them:
    - `reviewer.md:74-76`, "**Code and tests, in depth:**", from the user's rules on reviews of 2026-12-06 (code
      reviewed as deeply as before). The other repository's `reviewer.md` has no such bullet;
    - `reviewer.md:86-87`, "A sentence is reported only when it misleads, or when it says what another doc already
      says", from the same rules (information said in more than one place). The other repository's ends "never for
      its style alone";
    - the review skill's step 6, "and run the docs tests", with AGENTS.md:105's exception for it, from the lead's fix
      of AGT-92. The other repository's step 6 ends at the status table, and its AGENTS.md says a review runs none.
  - **Scenario.** Reviewers here report copies between docs, and how deep the tests go, where the other repository's
    don't, so rounds here gather more Lows toward the convergence's limit. The lead runs tests in a review, where the
    other repository's runs none.
  - **Fix.** Step 6's docs tests and AGENTS.md's exception go, under the user's "Align all" on the lead's choices. The
    two rules from the user's words of 2026-12-06 go or stay as the user decides.
  - **Resolution: done** (2026-12-07).
    - **Test:** `test_a_review_runs_no_test_and_its_log_ends_at_the_status_table`,
      `test_a_sentence_is_reported_only_when_it_misleads` and
      `test_the_reviewers_hunt_list_has_no_bullet_on_code_and_tests_in_depth` failed on the old texts.
    - **Fix:** step 6 ends "Then update the status table.", and AGENTS.md drops the review's exception for it. The
      user, 2026-12-07, on the other two: "do as you reccommend, drop both". `reviewer.md` loses the "Code and tests,
      in depth" bullet, and its rule on sentences is the other repository's: "**A sentence is reported only when it
      misleads,** never for its style alone".
    - **Also covered:** no other text pointed to the exception or to the two rules.
  - Questioned by AGT-126 (2026-12-07).
- [x] **AGT-115 · The stop list leaves out a change of an agent's model** · `.claude/skills/delegate/SKILL.md:60-61` · confirmed · found 2026-12-07 by a reviewer (Opus)
  - **Defect.** The bullet: "a new agent file, or a change of an agent's tools, preloaded skills or effort, once the
    next work needs that agent". The same skill's How changes reach the agents: "A new agent file, or a change of an
    agent's tools, model, preloaded skills or effort, takes an agent started after the user's next message."
  - **Scenario.** The user approves a new default model for the reviewer. The lead edits its file and starts a round
    in the same turn, which runs on the old model, while the table by model records the new one.
  - **Fix.** The bullet names the model too.
  - **Resolution: done** (2026-12-07).
    - **Test:** `test_the_delegate_skill_says_how_an_edited_agent_file_reaches_an_agent` failed without the model in
      the stop list.
    - **Fix:** the bullet reads "a change of an agent's tools, model, preloaded skills or effort".
- [x] **AGT-116 · The `blender-check` skill gives no command for a suite run in the background, nor what the runner reports when a suite ends by its limit** · `.claude/skills/blender-check/SKILL.md:70-78, 191-195` · confirmed · found 2026-12-07 by two reviewers (Sonnet)
  - **Defect.** The hang bullet: "The runner starts each suite as a background task, in the form above, with its output
    sent to a file (The suites, above)." The form above is a probe's, `... -P <scratchpad>/probe.py & echo "pid $!";
    wait $!`. The suites give the Blender suite in the foreground, followed by `echo "exit $?"; tail -5`, and the
    tooling suite with no file. After a hang, the file ends with the stack, whose last lines are `run_tests.py`'s
    `main` and `<module>`, not the stuck test. No line says what the runner reports for a suite ended by its limit, and
    the crash bullet asks for a crash file that such a suite doesn't leave.
  - **Scenario.** A runner splices the two forms its own way, or runs a suite in the foreground until Bash's timeout
    moves it to the background. After a hang it reports the file's last 5 lines, which don't name the test.
  - **Fix.** The suites give each suite's command in the background form, its output sent to a file, the exit code
    arriving with the notification. The hang bullet says what the runner reports: the last test the suite printed
    before `Timeout (`, and the stack's line in that test.
  - **Resolution: done** (2026-12-07).
    - **Test:** `test_each_suite_runs_in_the_background_and_a_suite_its_limit_ended_names_its_test` failed on the
      skill without a background command for the Blender suite.
    - **Fix:** The suites run each suite as a background task, its output in a file in the scratchpad, the task's
      notification giving the exit code, with one command per suite. The hang bullet says that a suite its limit ended
      leaves no crash file, and that the runner reports the name the suite printed last before `Timeout (` and the
      stack's line in the test's file, the stack's last lines being those of the code that runs the tests.
    - **Also covered:** Read the exit code reads the end of the file with `tail` after the task ends.
  - Questioned by AGT-119 (2026-12-07).
- [x] **AGT-117 · "The lead's timer on a long run finds" a suite that hangs outside any test, which the timer doesn't do** · `.claude/skills/blender-check/SKILL.md:195-197` · confirmed · found 2026-12-07 by a reviewer (Sonnet)
  - **Defect.** The skill: "A suite that hangs outside any test, as it starts or quits, runs on: the lead's timer on a
    long run finds it (the `delegate` skill, A long run). Sample it and stop it, as above." The `delegate` skill's
    timer ends after about 20 minutes, and the lead then asks the agent for its status and tells the user. It tells a
    hang from a slow run no better than the runner does, and no text says who samples the suite or who stops it.
  - **Scenario.** The runner answers the lead's question that the suite is still running. Nobody samples it, and a
    suite hung as it quits runs on through one timer after another.
  - **Fix.** The sentence narrows to what the timer does, and says who samples the suite and who decides to stop it.
  - **Resolution: done** (2026-12-07).
    - **Test:** `test_a_suite_that_hangs_outside_any_test_is_sampled_by_the_runner_and_stopped_on_the_leads_word`
      failed on "timer on a long run finds".
    - **Fix:** when the lead's timer ends, the lead asks the runner for its status, and the runner samples the suite and
      answers with where it is. The lead decides whether the suite hung, and has the runner stop it with TaskStop.
  - Questioned by AGT-118 (2026-12-07).
- [x] **TST-130 · The pin that the 10 minutes are gone reads the skill's raw text, where a line break hides them** · `tests/test_agents.py:638` · confirmed · found 2026-12-07 by a reviewer (Sonnet)
  - **Defect.** `check = skill("blender-check")`, the file as written, then
    `assert "10 minutes" not in check and "600000" not in check`. The next lines read the skill through `flat()`.
  - **Scenario.** An edit brings the old rule back with "10" at the end of a line and "minutes" on the next, and the
    test still passes.
  - **Fix.** The check reads `flat(check)`.
  - **Resolution: done** (2026-12-07).
    - **Test:** with "10\nminutes" appended to a copy of the skill, the old pin passed and the new one failed.
    - **Fix:** the pin reads `flat(skill("blender-check"))`, for "600000" too.
    - **Also covered:** every other `not in` pin of `tests/test_agents.py` reads flat text already.
  - Questioned by TST-135 (2026-12-07).
- [x] **TST-131 · A tooling test paused in PyCharm's debugger for over 120 s ends its pytest process** · `pytest.ini:6-7` · confirmed · found 2026-12-07 by a reviewer (Sonnet)
  - **Defect.** `faulthandler_timeout = 120` and `faulthandler_exit_on_timeout = true` hold for every pytest run, a
    debugged one included. pytest cancels the limit only for pdb (`pytest_enter_pdb` and `pytest_exception_interact`
    in `_pytest/faulthandler.py`), and PyCharm's debugger isn't pdb.
  - **Scenario.** Someone debugs a tooling test in PyCharm and stays at a breakpoint for more than two minutes. The
    process exits 1 in the middle of the session, printing a stack.
  - **Fix.** The comment in `pytest.ini` says that a debugged run turns the limit off, with `-o faulthandler_timeout=0`.
  - **Resolution: done** (2026-12-07).
    - **Test:** `test_pytest_ini_says_how_a_run_in_a_debugger_turns_the_limit_off` failed on the committed `pytest.ini`.
    - **Fix:** `pytest.ini`'s comment says that pytest stops the limit only for its own debugger, and that a run in
      another, such as PyCharm's, turns it off with `-o faulthandler_timeout=0`. A scratch probe measured it on
      2026-12-07, with the limit at 1 s: a 3 s test exited 1 with the stack, and exited 0 with the limit off.
    - **Also covered:** `run_tests.py`'s limit is left as it is: nothing here debugs the Blender suite.
- [x] **TST-132 · `_waits` doesn't find `faulthandler.dump_traceback_later`, a timer like the `alarm` and `setitimer` it finds** · `tests/test_lint.py:36` · confirmed · found 2026-12-07 by a reviewer (Sonnet)
  - **Defect.** `.claude/rules/python.md`: "`tests/test_lint.py` finds the sleeps and timers in the repository's
    Python (`_waits`), and fails unless its `STAYS` lists each, counted, with its reason." `tests/test_lint.py:36`:
    `WAITING = ("sleep", "Timer", "call_later", "alarm", "setitimer", "event_timer_add")`. `run_tests.py`'s
    `WatchedResult` arms `faulthandler.dump_traceback_later`, which `STAYS` doesn't list.
  - **Scenario.** A later change adds a `dump_traceback_later` whose limit is the time something should take, against
    Never wait a measured time, and `tests/test_lint.py` still passes.
  - **Fix.** `WAITING` names `dump_traceback_later`, and `STAYS` lists `run_tests.py`'s, with its reason: the limit per
    test, a safety net.
  - **Resolution: done** (2026-12-07).
    - **Test:** a case `faulthandler.dump_traceback_later(5, exit=True)` in
      `test_the_finder_finds_each_sleep_and_timer` failed, as `_waits` found nothing.
    - **Fix:** `WAITING` names `dump_traceback_later`, and `STAYS` lists `run_tests.py`'s once, with its reason: the
      limit of one test, a safety net.
    - **Also covered:** the comments' multiples now match their figures, 55 times 2.15 s in `run_tests.py` and 34 times
      3.55 s in `pytest.ini`.
- [x] **AGT-118 · The final check isn't named a long run, so nothing may catch a suite that hangs outside any test · follows AGT-117, generation 2** · `.claude/skills/blender-check/SKILL.md:199-203`, `.claude/skills/delegate/SKILL.md:94` · confirmed · found 2026-12-07 by a reviewer (Opus)
  - **Defect.** The `blender-check` skill: "A suite that hangs outside any test, as it starts or quits, runs on. When
    the lead's timer on a long run ends, the lead asks the runner for its status". The `delegate` skill: "**A long
    run** of the developer or the runner gets a timer". `runner.md` names the final check apart from long runs: "the
    suites, long runs and a review's probes". And When the final check fails runs again "A suite that ended before its
    last test", which leaves out a suite stopped as it quit, after its last test.
  - **Scenario.** The final check is expected to take about a minute, so the lead starts no timer. Blender hangs as it
    quits after its last test. The runner waits on it, the lead waits on the runner, and nothing wakes either.
  - **Fix.** Generation 2. The final check always gets the lead's timer, however short it is expected to be, and the
    skill says what follows a suite stopped outside any test.
  - **Resolution: done** (2026-12-07).
    - **Test:** `test_the_delegate_skill_says_how_a_long_run_is_timed` and
      `test_a_suite_that_hangs_outside_any_test_is_sampled_by_the_runner_and_stopped_on_the_leads_word` pin the two
      sentences, and failed without them.
    - **Fix:** the `delegate` skill's A long run: "The final check always gets one, however short it is expected to
      be." The `blender-check` skill: a suite so stopped runs again whole once, as one that ended before its last test
      does, even when it stopped after its last test, as it quit.
- [x] **AGT-119 · `runner.md` has the runner read the task's output file, which for a suite holds only its PID · follows AGT-116, generation 2** · `.claude/agents/runner.md:31-33` · confirmed · found 2026-12-07 by a reviewer (Opus)
  - **Defect.** "When it ends, a notification wakes you with its exit code and the path of its output file: read that
    file." Since AGT-116, each suite sends its output to a file of its own in the scratchpad (the `blender-check`
    skill, The suites).
  - **Scenario.** The runner reads the task's file, finds one line, and has to find the suite's file in the skill.
  - **Fix.** Generation 2: for a suite, the sentence names the file its command writes to.
  - **Resolution: done** (2026-12-07).
    - **Test:** `test_the_runner_reads_a_suites_own_file` failed on the old sentence.
    - **Fix:** "read that file, or for a suite, the file its command writes to (the `blender-check` skill, The
      suites)".
- [x] **AGT-120 · Two of `substance-designer-mcp`'s latest changes to the workflow aren't here: `git merge-base` for the analyst, and the merged branch's local copy deleted** · `.claude/agents/analyst.md:16-17`, `.claude/skills/delegate/SKILL.md:115-123` · confirmed · found 2026-12-07 by a reviewer (Opus)
  - **Defect.** That repository's commit 0c68ca1 (2026-12-07) adds `git merge-base` to the analyst's commands that
    read, as to the reviewer's, and to its `delegate` skill's The merge: "After the squash commit, the lead deletes the
    branch's local copy with `git branch -D <branch>`, once `git diff <branch> main` prints nothing." The user: "lets
    perfectly align".
  - **Scenario.** An analyst checking a conclusion on the branch's uncommitted work can't run the review skill's Scope
    command. The local copies of merged branches pile up, as `git branch -d` refuses a squashed one.
  - **Fix.** Both, worded as there.
  - **Resolution: done** (2026-12-07).
    - **Test:** the analyst's line beside the reviewer's `git merge-base` pin, and
      `test_a_squashed_branchs_local_copy_is_deleted_once_it_matches_main`, both failed first.
    - **Fix:** both changes of `substance-designer-mcp`'s commit 0c68ca1, worded as there: `git merge-base` in the
      analyst's commands that read, and The merge's four sentences on `git branch -D <branch>`.
- [x] **AGT-121 · What only a person can check: AGENTS.md's sentence can be read as Answered by user and takes in every subagent, the template gives it no form, and step 7 asks only decisions** · `AGENTS.md:79-81`, `.claude/skills/delegate/PLAN_TEMPLATE.md:34-44`, `.claude/skills/project-code-review/SKILL.md:185-186` · confirmed · found 2026-12-07 by two reviewers (Opus)
  - **Defect.** AGENTS.md: "An answered question moves to its section Answered by user. A subagent's report hands its
    questions to the lead, which writes them there, with what the report says only a person can check." The nearest
    "there" is Answered by user. "A subagent's report" takes in the reviewers', whose checks only a person can do go
    under Not verified in REVIEW.md (the `project-code-review` skill), and the user approved the developer's report
    only. The template's comment on Waiting for the user names questions and proposals, with a form for each. Step 7
    asks "every decision waiting".
  - **Scenario.** The lead writes a developer's check of a panel in Answered by user, or in Waiting for the user as no
    decision, and step 7 never asks it. Or it copies a reviewer's Not verified item into PLAN.md, beside REVIEW.md.
  - **Fix.** AGENTS.md names Waiting for the user and the developer's report. The template gives such a check a form,
    and step 7 asks everything waiting.
  - **Resolution: done** (2026-12-07).
    - **Test:** `test_what_only_a_person_can_check_waits_for_the_user_in_plan_md`, updated, failed on the old text.
    - **Fix:** AGENTS.md: the lead writes in Waiting for the user what the developer's report says only a person can
      check, and "there" follows that section's name. The template's comment on Waiting for the user names such a
      check, with a form of its own. Step 7 asks "everything waiting in PLAN.md, Waiting for the user".
    - **Also covered:** a reviewer's check that only a person can do stays under Not verified.
  - Questioned by AGT-123 (2026-12-07).
- [x] **AGT-122 · The rule on trivial findings sits in a step that says it applies only outside the loop** · `.claude/skills/address-review/SKILL.md:29-42` · confirmed · found 2026-12-07 by a reviewer (Opus)
  - **Defect.** Show the plan first: "During the lead's loop the developer skips this step", then the rule on trivial
    findings and the one on REVIEW.md's text, then "This step applies when the user asks for findings to be fixed
    outside the loop." The `delegate` skill and the review skill's step 7 point here for the loop's trivial fixes. In
    `substance-designer-mcp`, the sentence on when the step applies follows the exemption, which also covers the lead
    fixing findings itself.
  - **Scenario.** Read as written, the lead shows the user its plan before a trivial fix during the loop, or sends a
    typo to a developer.
  - **Fix.** As there: the sentence on when the step applies follows the exemption, which covers the lead's trivial
    fixes, and the rule on trivial findings holds throughout.
  - **Resolution: done** (2026-12-07).
    - **Test:** `test_the_lead_fixes_only_trivial_findings` failed on the old order, and pins the order and the scope.
    - **Fix:** as `substance-designer-mcp` orders it: during the loop the step is skipped by the developer and by the
      lead fixing findings itself, and it applies when the user asks for findings to be fixed outside the loop. The
      rule on trivial findings follows in a paragraph of its own, "in the loop and outside it".
- [x] **TST-133 · REVIEW.md names a step of the plan again, in the thirty-third round's log title and row · follows TST-106, generation 4** · `REVIEW.md:179, 1095` · confirmed · found 2026-12-07 by a reviewer (Opus)
  - **Defect.** "| 2026-12-07, thirty-third, step 21 | Sonnet |" and "### 2026-12-07: step 21, thirty-third round,
    Sonnet".
  - **Scenario.** The merge deletes PLAN.md, and the next branch reads a "step 21" that nothing defines, or takes it
    for a step of its own plan.
  - **Fix.** Generation 4, on the record: the round named by its work. No check is added.
  - **Resolution: done** (2026-12-07), by the lead, as REVIEW.md is its record.
    - **Test:** none: generation 4.
    - **Fix:** the row and the title name the work: "a limit per test for a hang, the trivial finding and Answered by
      user".
    - **Also covered:** a search of the file for a step numbered past the skills' steps finds none left, but in the
      quoted defects of TST-106, AGT-44 and this entry.
- [x] **TST-134 · REVIEW.md doesn't say that the user replaced the sixth round's choice on a hung suite** · `REVIEW.md:338-341` · confirmed · found 2026-12-07 by a reviewer (Opus)
  - **Defect.** The sixth round's Decided by the lead: "a suite in the final check counts as hung when it hasn't ended
    10 minutes after it started". The user replaced it on 2026-12-07 with a limit per test, and no line says so.
  - **Scenario.** At the next convergence, the analyst listing the lead's choices shows the 10 minutes as standing.
  - **Fix.** A line in the next log entry, naming the choice as replaced.
  - **Resolution: done** (2026-12-07), by the lead, as REVIEW.md is its record.
    - **Test:** none: the lead's record.
    - **Fix:** the thirty-fourth round's How names the sixth round's choice as replaced by the user's limit per test.
- [x] **TST-135 · Two checks that something is absent read the raw text, where a line break hides it · follows TST-90, TST-130, generation 2** · `tests/review_text.py:32-34`, `tests/test_lint.py:110-112` · confirmed · found 2026-12-07 by a reviewer (Opus)
  - **Defect.** `copied_commands` runs `re.findall(r"git log --format|git log -p|\bawk\b", text)` on the raw text, at
    `tests/test_review.py:150` and `:156`. `_runs_python3` checks `"python3 scripts/" in instructions(name, text)`,
    which `test_the_docs_run_the_lookup_script_with_that_python` gives the raw texts.
  - **Scenario.** An edit wraps `` `git log`` at a line's end and `` -p` `` on the next, or `` `python3`` and
    `` scripts/review_lookup.py BAK-56` ``. Both tests still pass, though the doc copies the lookup's command, or runs
    it with a Python other than `.venv`'s.
  - **Fix.** Generation 2: both match against `flat(...)` of the text, each with a case wrapped across a line.
  - **Resolution: done** (2026-12-07).
    - **Test:** a case wrapped across a line in `test_the_lookup_check_reads_the_header_of_review_md_only` and in
      `test_the_check_of_python3_reads_the_header_of_review_md_only`, each failed first.
    - **Fix:** `instructions()` in `tests/review_text.py` returns flat text, which covers `lookup_problems` and
      `_runs_python3`, and `copied_commands` flattens what it is given.
    - **Also covered:** `lookup_problems`' check that the run command is there reads flat text too. A search finds no
      other check of an absence on raw text.
- [x] **TST-136 · No test checks that ruff leaves Claude Code's worktrees out, as `substance-designer-mcp`'s does** · `ruff.toml:4-5` · confirmed · found 2026-12-07 by a reviewer (Opus)
  - **Defect.** `extend-exclude = [".claude/worktrees"]` and `force-exclude = true  # they stay left out when a
    command names one of their files`. No test in `tests/` checks either. That repository's
    `tests/unit/test_lint.py` has `test_ruff_skips_claude_codes_worktrees`, which runs `check` and `format --check` on
    a worktree's path and on a path in `tests/`.
  - **Scenario.** A cleanup drops `force-exclude` as redundant with `.gitignore`. A later `ruff format` that names a
    worktree's file rewrites another agent's working copy, and every test still passes.
  - **Fix.** That test, ported.
  - **Resolution: done** (2026-12-07).
    - **Test:** `test_ruff_skips_claude_codes_worktrees`, ported, without the command line's `--force-exclude`, so that
      `ruff.toml`'s setting is what it tests. It passed on `ruff.toml`, and failed with either setting removed.
    - **Fix:** the test alone: `ruff.toml` was right.
  - Questioned by TST-140 (2026-12-07).
- [x] **AGT-123 · The lists of what PLAN.md holds leave out the checks only a person can do, and Answered by user gives a done check no place · follows AGT-121, generation 2** · `.claude/rules/docs.md:28`, `.claude/skills/delegate/SKILL.md:41-42`, `.claude/skills/delegate/PLAN_TEMPLATE.md:51-53` · confirmed · found 2026-12-07 by two reviewers (Opus)
  - **Defect.** AGENTS.md and the template's comment on Waiting for the user hold the developer's checks that only a
    person can do. `docs.md`'s row: "the questions and proposals waiting for the user and those the user answered".
    The `delegate` skill's list of what the plan keeps current says the same. The template's comment on Answered by
    user: "Every question and proposal the user answered", with a form for a question only, while the one on Waiting
    for the user says "An answered one moves to Answered by user".
  - **Scenario.** The user reports how a panel looked. The lead has no form for it in Answered by user, or drops the
    check as it updates the plan. Someone who looks up `docs.md`'s table finds no place for such a check.
  - **Fix.** Generation 2: the three name the checks, and Answered by user takes a done check with the user's result.
  - **Resolution: done** (2026-12-07).
    - **Test:** `test_docs_md_says_what_plan_md_holds` and
      `test_an_answered_question_moves_to_answered_by_user_with_the_answer`, updated, failed first.
    - **Fix:** `docs.md`'s row and the `delegate` skill's list name "the questions, proposals and checks waiting for
      the user and those the user answered". The template's comment on Answered by user takes a check the user did,
      with what the user found, and gives it a form.
- [x] **AGT-124 · A change of DECISIONS.md's text that needs a test is the developer's to leave and the lead's to refuse** · `.claude/agents/developer.md:83-84`, `.claude/skills/address-review/SKILL.md:34-40` · confirmed · found 2026-12-07 by a reviewer (Opus)
  - **Defect.** `developer.md`: "Leave these to the lead: ... a change to `DECISIONS.md` beyond names and paths."
    The `address-review` skill: "A finding goes to the developer when: its fix needs a test". Tests pin DECISIONS.md's
    wording, such as `tests/test_agents.py:751-757`.
  - **Scenario.** A finding narrows an entry's wording, and its pin changes with it. The developer leaves it to the
    lead, and the lead sends it to the developer.
  - **Fix.** One of the two names who makes such a change: the developer, when the brief names it, or the lead.
  - **Resolution: done** (2026-12-07).
    - **Test:** `test_the_developer_changes_decisions_md_as_its_brief_names` failed first.
    - **Fix:** `developer.md` leaves to the lead "a change to `DECISIONS.md` beyond names and paths that the brief
      doesn't name", as the change's pinning test is the developer's work.
- [x] **AGT-125 · The reviewer's hunt list leaves out security, which `substance-designer-mcp`'s has** · `.claude/agents/reviewer.md:64-66, 140-141` · confirmed · found 2026-12-07 by a reviewer (Opus)
  - **Defect.** That repository's `reviewer.md`: "Look for correctness, the user's work at risk, security,
    misreported results", and among the defects always reported, "a security hole". Here: "Look for correctness, the
    user's scene and files at risk", and "(a wrong or misreported result, lost or changed user work, a hang)". No
    word of the user's keeps the difference.
  - **Scenario.** No reviewer is asked to look for a security hole, in the hook that runs in every main session, for
    one.
  - **Fix.** Security in both places, as there.
  - **Resolution: done** (2026-12-07).
    - **Test:** `test_the_reviewer_looks_for_security` failed first.
    - **Fix:** as in `substance-designer-mcp`: What to hunt for names security, and Follow-up chains a security hole
      among a script's defects that are always raised.
- [x] **AGT-126 · DECISIONS.md credits the user with a rule on the docs that the user dropped, and lacks `substance-designer-mcp`'s case for the docs · follows AGT-114, generation 2** · `DECISIONS.md:44-48` · confirmed · found 2026-12-07 by a reviewer (Opus)
  - **Defect.** "On the docs, the rule: `.claude/agents/reviewer.md`, What to hunt for. The user's decision,
    2026-12-06." That rule, a sentence reported when it repeats another doc, went on 2026-12-07 (AGT-114), and
    `reviewer.md` has that repository's text again. The entry had replaced that repository's case: "nor a follow-up at
    generation 3 or later on the docs that changes nothing anyone does (two places that agree, a figure in a plan).
    Still raised: any defect in a script, anything that can touch the user's scene or files, and a doc that says
    something false." AGT-114's Also covered found no other text that pointed to the dropped rules.
  - **Scenario.** A reader takes the sentence rule for a decision of the user's of 2026-12-06, which only its Reopen
    if changes. A follow-up at generation 3 on docs that changes nothing anyone does is raised here, and not there.
  - **Fix.** The docs half goes, and that repository's case comes back, adapted as before.
  - **Resolution: done** (2026-12-07).
    - **Test:** `test_low_value_findings_on_the_tests_and_docs_are_not_raised` failed first. It pins the bold line,
      the case at generation 3 and "Still raised", and that "misleads no one" is gone.
    - **Fix:** the entry is "**Low-value findings about the tests and docs are not raised.**", adapted from
      `substance-designer-mcp`'s, with its case for the docs at generation 3 and its "Still raised" line. The docs half
      dated 2026-12-06 is gone.
    - **Also covered:** no other text names the entry's old title.
- [x] **TST-137 · Rules worded here as in `substance-designer-mcp`, which its tests pin, have no pin here · follows TST-125, generation 2** · `tests/test_agents.py`, `tests/test_review.py` · confirmed · found 2026-12-07 by a reviewer (Opus)
  - **Defect.** In the same words in both repositories, and pinned there only: "memory per branch" (there
    `test_the_docs_say_what_each_file_remembers`); "This is the memory for the whole project"
    (`test_decisions_says_it_is_the_memory_for_the_whole_project`); "A cleanup moves nothing to `DECISIONS.md` or
    `ROADMAP.md`" and "**Propose to the user**"
    (`test_decisions_and_roadmap_are_proposed_while_reviewing_and_addressing_never_at_a_cleanup`); TEMPLATE.md's
    Found by (`test_a_finding_names_who_found_it_and_the_model_it_ran_on`); the rows of the table by model
    (`test_each_review_round_adds_its_rows_to_the_table_by_model`,
    `test_the_table_by_model_has_the_developers_row_and_the_severities_in_its_cells`); "*not a bug* or *not
    reproducible*" (`test_a_false_finding_is_reported_for_the_lead_to_check`); "Nothing lowers a committed number",
    "merges second", "never edits or removes a decision on its own" and "if a reviewer could raise it again"
    (`test_the_wording_of_the_rules_agreed_on`, `test_the_wording_of_the_smaller_points_agreed_on`).
  - **Scenario.** An edit drops "The developer gets a row for each run" from TEMPLATE.md and REVIEW.md together, and
    every test passes.
  - **Fix.** Those tests, ported and adapted as the earlier ports were.
  - **Resolution: done** (2026-12-07).
    - **Test:** nine tests ported under `substance-designer-mcp`'s names into `tests/test_agents.py`, each pinning only
      the phrases worded the same here. With each of the 25 phrases deleted in turn from a scratch copy, its test
      failed.
    - **Fix:** the tests alone.
- [x] **TST-138 · `mypy.ini`'s `strict` and `warn_unreachable` can go with every test passing · follows TST-1, generation 2** · `mypy.ini:11, 18`, `tests/test_types.py:47` · confirmed · found 2026-12-07 by a reviewer (Opus)
  - **Defect.** TST-1's fix turned `warn_unreachable` on, so that mypy checks the code after a lookup by name.
    `test_mypy_strict_finds_nothing` passes without it, and without `strict`: `--strict` doesn't include
    `--warn-unreachable`, and `ANY_PROBE` exercises only `disallow_any_explicit` and the code of an ignore.
  - **Scenario.** A cleanup takes `warn_unreachable` as part of `strict` and drops it. TST-1's kind of bug passes mypy
    again.
  - **Fix.** Probe lines that each setting reports: an untyped `def`, and a branch that can't happen.
  - **Resolution: done** (2026-12-07).
    - **Test:** the probe in `tests/test_types.py` gains an untyped `def`, reported `no-untyped-def`, and a branch
      that can't happen, reported `unreachable`. It failed on a copy of `mypy.ini` without `strict`, and on one
      without `warn_unreachable`.
    - **Fix:** the probe lines, with the test renamed
      `test_mypy_refuses_what_mypy_ini_asks_in_the_tooling_and_in_a_blender_script`.
- [x] **TST-139 · `mypy.ini` and `reviewer.md` say no `Any` can be written unmarked, but mypy lets one inside an expression through** · `mypy.ini:12`, `.claude/agents/reviewer.md:70` · confirmed · found 2026-12-07 by a reviewer (Opus)
  - **Defect.** `mypy.ini`: "No Any is written anywhere, the Blender scripts included". `reviewer.md`: "mypy refuses
    an unmarked `Any`." `substance-designer-mcp`'s `mypy.ini` says "An Any inside an expression, such as
    defaultdict[str, Any](int) ... isn't reported", and its probe holds that line as one mypy doesn't report. Here
    the probe's line became the case of an ignore's code.
  - **Scenario.** A change writes `counts = defaultdict[str, Any](int)`. mypy passes, no mark is asked, and a reviewer
    who trusts the two texts doesn't look.
  - **Fix.** As there: the comment says what mypy refuses, the probe holds the unreported line, and `reviewer.md`'s
    sentence narrows.
  - **Resolution: done** (2026-12-07).
    - **Test:** `test_mypy_ini_and_the_reviewer_say_which_any_mypy_refuses` failed on the old texts. The probe holds
      `defaultdict[str, Any](int)` as a line mypy doesn't report, measured here.
    - **Fix:** `mypy.ini`'s comment says that an `Any` inside an expression, or one that comes in implicitly, isn't
      reported, and points to `.claude/rules/python.md`, Typing, for where one is. `reviewer.md` points to that
      comment, and asks a reviewer to report an unmarked `Any` that mypy lets through.
- [x] **TST-140 · The worktree test's comment says `ruff check --fix .` would reach the worktrees, which `.gitignore` already keeps it from · follows TST-136, generation 2** · `tests/test_lint.py:31-33` · confirmed · found 2026-12-07 by a reviewer (Opus)
  - **Defect.** "`ruff check --fix .` would lint and rewrite their files, and so would a command that names one of
    them (ruff.toml)". `.gitignore:21` lists `.claude/worktrees/`, and ruff skips what git ignores when it walks a
    folder. That repository has no such line, so the comment holds there.
  - **Scenario.** A maintainer takes `extend-exclude` as what keeps a walk out of the worktrees, and reads the test
    as guarding it.
  - **Fix.** Generation 2: the comment narrows to a command that names a worktree's file. No check is added.
  - **Resolution: done** (2026-12-07).
    - **Test:** none: generation 2, a claim narrowed.
    - **Fix:** the comment says a command that names a worktree's file would lint and rewrite it. The claim about
      `ruff check --fix .` is gone.
- [x] **TST-141 · `colors_in` returns `set[tuple[float, ...]]` where each colour is 3 floats** · `collection_bake/tests/bake_test_case.py:411` · confirmed · found 2026-12-07 by a reviewer (Opus)
  - **Defect.** It slices `[..., :3]` of the pixels and reshapes to 3 columns, so each item has 3 floats, and the file
    has `type Rgb = tuple[float, float, float]`. The branch changed the function.
  - **Scenario.** A test that unpacks a colour into 3 names gets no help from mypy, and one that indexes a fourth item
    isn't caught.
  - **Fix.** `set[Rgb]` (`.claude/rules/python.md`, Typing).
  - **Resolution: done** (2026-12-07).
    - **Test:** none new: a type, which mypy checks. The 13 Blender tests that call `colors_in` passed before and
      after, in Blender 5.2.3.
    - **Fix:** `colors_in` returns `set[Rgb]`.
    - **Also covered:** the file's other `tuple[float, ...]` are inputs of 3 or 4 floats.
- [x] **PLG-3 · No test checks what the dropdown and its group's submenu show, nor that adding a job leaves the panel as it is** · `plugin/tests/test_kve_automation.py:30-42` · confirmed · found 2026-12-07 by a reviewer (Sonnet)
  - **Defect.** The tests read `JOBS` and the menus' labels, and call the operator. None runs `draw_jobs` or the
    panel's `draw`, and none adds a job or a group. `plugin/kve_automation/__init__.py:4` says adding a job changes
    nothing there.
  - **Scenario.** A group's row goes missing from the dropdown, or a job lands in another group's submenu, and every
    test passes.
  - **Fix.** A test of what each menu draws, with a layout that records its calls, and one that adds a job in a new
    group to a copy and checks its submenu, and that unregistering leaves nothing.
  - **Resolution: done** (2026-12-07).
    - **Test:** three new tests, with a layout that records what is drawn in it:
      - `test_the_dropdown_shows_collection_bake_then_a_group_whose_submenu_shows_two_fake_jobs`;
      - `test_the_panel_shows_the_dropdown_with_the_chosen_job_then_its_body`;
      - `test_a_job_added_in_a_new_group_shows_in_its_submenu_and_unregisters`.

      They passed before any change, as the code was right. Each failed under a mutation of a copy: the group's
      submenu row removed, every group opening the first group's submenu, or the panel drawing no body.
    - **Also measured:** the chosen job doesn't outlive `read_factory_settings`, after which it reads `''` (Blender
      5.3.0, without a window). This answers the thirty-sixth round's note: no test depends on the tests' order.
  - Questioned by PLG-8, PLG-10 (2026-12-07).
- [x] **PLG-4 · The list of jobs says a new job adds a line there, but it needs its import too** · `plugin/kve_automation/jobs/__init__.py:26-27` · confirmed · found 2026-12-07 by a reviewer (Sonnet)
  - **Defect.** "A new job adds a line here, and its folder beside this file". The job's module is also named in
    `from . import collection_bake, fake_job_a, fake_job_b`.
  - **Scenario.** Someone adds the folder and the line, and the plugin fails to load with a `NameError`.
  - **Fix.** The comment names both, or the list needs no import.
  - **Resolution: done** (2026-12-07).
    - **Test:** PLG-3's new-job test adds a job as the comment says: its folder, its import and its line.
    - **Fix:** the comment names the three.
- [x] **PLG-5 · A job's name that isn't in the list is taken without a word, and nothing checks the list itself** · `plugin/kve_automation/__init__.py:49, 66-69, 89` · confirmed · found 2026-12-07 by a reviewer (Sonnet)
  - **Defect.** `kve.choose_job` stores any name and returns `FINISHED`; the panel then shows the first job. Nothing
    checks that the jobs' names differ, that the list isn't empty (`JOBS[0][0]` raises at each redraw), or that a
    group is `None` or a name (an empty string raises in `menu_name`).
  - **Scenario.** A job is renamed, a script or an old key map still chooses the old name, and the panel shows
    Collection Bake with no word of why.
  - **Fix.** The operator reports a name it doesn't know and cancels, and a test checks the list: names that differ, at
    least one job, each group `None` or a name.
  - **Resolution: done** (2026-12-07).
    - **Test:** `test_choosing_a_job_that_isnt_in_the_list_says_so_and_changes_nothing` failed with "RuntimeError not
      raised". `test_every_job_has_a_name_of_its_own_and_no_group_or_a_named_one` passes on today's list, and failed
      under two mutations: two jobs of the same name, and a group of `""`.
    - **Cause:** the operator stored any name, and `chosen_job` then fell back to the first job without a word.
    - **Fix:** `BY_NAME` maps each job's name to the job. The operator reports `There is no job called "<name>", so
      the panel shows the same job` and cancels, and `chosen_job` reads `BY_NAME`.
    - **Measured:** through `bpy.ops` without a window, an operator's ERROR report raises a `RuntimeError` (Blender
      5.3.0).
- [x] **PLG-6 · Two facts about Blender and mypy in comments say neither when nor where they were found** · `plugin/kve_automation/__init__.py:11-12`, `ruff.toml:32-33` · confirmed · found 2026-12-07 by a reviewer (Sonnet)
  - **Defect.** "Reload Scripts unregisters the plugin before" and "Blender reads a class's `bl_options` once, as it
    registers it ... mypy refuses the `ClassVar` and the `frozenset`" have no date and no source, unlike the plugin's
    other facts.
  - **Scenario.** A later Blender changes how it reloads, and nobody can tell which version the comment was true of.
  - **Fix.** Each says its date and where it was read or measured: Blender 5.3.0's `bpy/utils/__init__.py`
    (`load_scripts`), and the stub's `Menu.bl_options` in `fake-bpy-module-5.2`.
  - **Resolution: done** (2026-12-07).
    - **Test:** none: comments only.
    - **Fix:** the reload comment cites Cycles' `__init__.py`, whose `if "bpy" in locals():` it follows, and
      `load_scripts` in `bpy/utils/__init__.py`, both read 2026-12-07 in Blender 5.3.0. `ruff.toml`'s comment says
      what was measured that day. An operator kept `INTERNAL` after its class's set changed, and mypy refuses
      `ClassVar` and `frozenset` against `fake-bpy-module-5.2`.
- [x] **PLG-7 · The test's `ChooseJob` returns `set[str]` where the operator's result type is known** · `plugin/tests/plugin_test_case.py:43` · confirmed · found 2026-12-07 by a reviewer (Sonnet)
  - **Defect.** `def __call__(self, *, job: str) -> set[str]`, where the plugin itself uses `OperatorReturnItems`.
  - **Scenario.** A test that compares the result with a misspelt state gets no help from mypy.
  - **Fix.** `set[OperatorReturnItems]`, imported under `TYPE_CHECKING` as the plugin does (`.claude/rules/python.md`,
    Typing).
  - **Resolution: done** (2026-12-07).
    - **Test:** mypy, through `tests/test_types.py`, which passes. The choosing test asserts `{"FINISHED"}`.
    - **Fix:** `ChooseJob.__call__` and `choose()` return `set[OperatorReturnItems]`, imported under `TYPE_CHECKING`.
- [x] **PLG-8 · The new-job test checks only the dropdown's first row, so a group that opens another group's submenu passes it · follows PLG-3, generation 2** · `plugin/tests/test_kve_automation.py:101` · confirmed · found 2026-12-07 by a reviewer (Sonnet)
  - **Defect.** `self.assertEqual(self.dropdown()[0], ("New Group", [("New Job", "New Job")]))`. The other dropdown
    test has one group, so it can't tell one group's submenu from another's. PLG-3's resolution says the new-job test
    fails when every group opens the first group's submenu, but there "New Group" is first, so its row opens its own
    submenu either way.
  - **Scenario.** `draw_jobs` opens `menu_name(GROUPS[0])` for every group (`plugin/kve_automation/__init__.py:99`).
    The Fake Group row then opens New Group's submenu, and both dropdown tests pass.
  - **Fix.** The new-job test asserts the whole dropdown: New Group, Collection Bake, then Fake Group with its two
    jobs.
  - **Resolution: done** (2026-12-07).
    - **Test:** `test_a_job_added_in_a_new_group_shows_in_its_submenu_and_unregisters`. With the finding's mutation in
      a copy, `draw_jobs` opening `menu_name(GROUPS[0])` for every group, all 11 tests passed against the old test,
      and the new one fails.
    - **Cause:** the test checked one row, and its new group came first, so that row opened its own submenu whatever
      `draw_jobs` did.
    - **Fix:** the test takes the dropdown of the checkout's plugin first, then loads the copy with the new job, and
      asserts the whole dropdown: New Group's row, then every row from before. So Fake Group's row must open its own
      submenu, and the test holds once the fake jobs go.
    - **Also covered:** the other dropdown test checks its whole list, and no other test takes part of `dropdown()`.
- [x] **PLG-9 · The zip test takes its expected files from the checkout, so a `.DS_Store` or a job's README there fails it while the zip is right · follows PLG-2, generation 2** · `plugin/tests/test_kve_automation.py:119-120` · confirmed · found 2026-12-07 by a reviewer (Sonnet)
  - **Defect.** `code` lists every file of the copied `plugin/kve_automation/`, which `copy()` takes whole but for
    `__pycache__`, before the test adds the files to leave out. A file there that the manifest leaves out is expected
    in the zip.
  - **Scenario.** Finder leaves a `.DS_Store` in `plugin/kve_automation/`, as it did in `plugin/`, or the next step
    gives Collection Bake its README and tests. The test fails, and the zip is right.
  - **Fix.** The expected list leaves out what the manifest leaves out, from a copy without those files or from the
    files git tracks.
  - **Resolution: done** (2026-12-07).
    - **Test:** `test_the_zip_holds_the_plugins_code_and_nothing_else`, with its files to leave out written before
      the expected list is read, failed: the expected list held `.DS_Store`, `README.md` and the others, and the zip
      was right.
    - **Cause:** the expected list was every file of the copied `plugin/kve_automation/`.
    - **Fix:** the expected list is the plugin's code: `blender_manifest.toml` and every `.py` file outside a `tests`
      or `examples` folder. With a `.DS_Store` and a job's README.md in the checkout's folder, the 11 tests pass. With
      Blender's four patterns taken out of the manifest, the test still fails.
    - **Also covered:** no other test compares a list of files.
    - **Decided by the developer:** a file of the plugin's that isn't Python, such as an icon, joins that definition
      when it comes.
- [x] **PLG-10 · `Row.kind` is a `str` where it is one of three names · follows PLG-3, generation 2** · `plugin/tests/plugin_test_case.py:65` · confirmed · found 2026-12-07 by a reviewer (Sonnet)
  - **Defect.** `kind: str`. `Layout` writes only `"operator"`, `"menu"` and `"label"`, and `dropdown()` compares
    with them.
  - **Scenario.** A test that compares a row's kind with `"menus"` gets no help from mypy.
  - **Fix.** `Literal["operator", "menu", "label"]` (`.claude/rules/python.md`, Typing).
  - **Resolution: done** (2026-12-07).
    - **Test:** mypy, through `tests/test_types.py`. A scratch line comparing `Row(...).kind == "menus"` passed mypy
      with `kind: str`, and fails with the `Literal` (`comparison-overlap`).
    - **Fix:** `kind: Literal["operator", "menu", "label"]`.
    - **Also covered:** `Row`'s other fields hold open sets, operators' and menus' names and texts, and no other field
      of the test helpers holds one of a few names.
- [x] **PLG-11 · The manifest's comment says Blender's exclusions apply to a manifest without a list of its own, but they apply only without a `[build]` table · follows PLG-2, generation 2** · `plugin/kve_automation/blender_manifest.toml:22-25` · confirmed · found 2026-12-07 by a reviewer (Sonnet)
  - **Defect.** Blender 5.3.0 makes its four patterns only when the manifest has no `[build]` table
    (`cli/blender_ext.py:4882-4919`). A `[build]` table without `paths_exclude_pattern` gets none of them (`:359-368`).
  - **Scenario.** Someone keeps the `[build]` table but drops the list, trusting the comment, and the zip takes
    `.DS_Store` again.
  - **Fix.** The comment says "without a `[build]` table".
  - **Resolution: done** (2026-12-07). Trivial, so the lead fixed it.
    - **Test:** none: a comment.
    - **Fix:** the comment says that Blender leaves those files out "only for a manifest without a `[build]` table".
- [x] **PLG-12 · README.md says Blender's interface refuses to uninstall from a System repository, but only the extension's Uninstall was measured · follows PLG-1, generation 2** · `README.md:63-64` · confirmed · found 2026-12-07 by a reviewer (Sonnet)
  - **Defect.** "With System, Blender's interface refuses to uninstall it". The measurement covers the extension's
    Uninstall and the removal of the repository. Uninstall Marked, which Experimental > Extensions Debug adds to the
    same menu, reads no Source (`bl_extension_ops.py:2669-2760`), and wasn't measured.
  - **Scenario.** A developer with that flag on trusts the sentence and runs Uninstall Marked.
  - **Fix.** The sentence says what was measured: the Uninstall in the extension's menu.
  - **Resolution: done** (2026-12-07). Trivial, so the lead fixed it.
    - **Test:** none: a sentence narrowed. PLG-1's docs test passes.
    - **Fix:** "With System, Blender refuses the Uninstall in the extension's menu, and removing the repository keeps
      its files."
- [x] **PLG-13 · The README's docs test is named for what Blender's Uninstall does, but checks only the README's words and `.gitignore` · follows PLG-1, generation 2** · `tests/test_docs.py:374-379` · confirmed · found 2026-12-07 by a reviewer (Sonnet)
  - **Defect.** `test_working_on_the_plugin_keeps_its_folder_out_of_blenders_uninstall`, with a comment on what
    Blender's Uninstall deletes, asserts that the section holds `**Source** to **System**` and `--source SYSTEM`,
    and that `.gitignore` names `plugin/.blender_ext/`.
  - **Scenario.** A later Blender changes what Uninstall does in a System repository, and the test, by its name a
    guard of that, still passes.
  - **Fix.** The test's name and comment say what it checks: the section sets the repository's Source to System, and
    `.gitignore` names `.blender_ext/`. The measurement stays in PLG-1's resolution (AGENTS.md, Keep it simple).
  - **Resolution: done** (2026-12-07).
    - **Test:** the renamed test passed before and after the rename.
    - **Fix:** the test is `test_the_readme_sets_the_plugins_repository_to_system_and_gitignore_names_blender_ext`.
      Its comment points to README.md's Working on the plugin, step 2, for why Source must be System. The
      measurement stays in PLG-1's resolution.
    - **Also covered:** no other test reads that section of README.md or `.gitignore`.
- [x] **BAK-19 · No test bakes with Auto Bake Padding off, so the padding in pixels that the split added is unguarded** · `plugin/kve_automation/jobs/collection_bake/settings.py:378` · confirmed · found 2026-12-07 by a reviewer (Sonnet)
  - **Defect.** `settings.bake_padding_px = "AUTO" if group.bake_padding_auto else group.bake_padding_px`. The tests set
    `bake_padding_auto` only to True, and the default of `bake_padding_px`, 32, is pinned nowhere. The split of one
    setting into two properties is new code.
  - **Scenario.** The pixel value stops reaching `padding_px`, or its default changes, and every test passes.
  - **Fix.** A test of `load` with Auto off and a pixel value, and the default in the test of the defaults.
  - **Resolution: done** (2026-12-07).
    - **Test:** `Uvs.test_bake_padding_in_pixels_with_auto_off` bakes with Auto Bake Padding on, which gives 4 px at 256
      px, and off with 7 px, which gives 7 px. The test of the defaults pins Auto on and 32 px. Both passed at once, as
      the finding was a missing test, and both failed when `load` always gave Auto and the default was 16.
    - **Fix:** the tests.
- [x] **BAK-20 · No test saves and reopens a default table the user emptied, which the code says stays empty** · `plugin/kve_automation/jobs/collection_bake/settings.py` (`fill_defaults`) · confirmed · found 2026-12-07 by a reviewer (Sonnet)
  - **Defect.** `fill_defaults`'s comment says a table stays empty once emptied, "in the .blend saved too (measured
    2026-12-07 in Blender 5.3.0)". `test_a_table_holds_todays_rows_until_it_changes` checks the session only, and
    `test_the_blend_saves_the_settings` saves `never_bake`, a table with no default rows.
  - **Scenario.** Always Bake or Texture Names emptied, saved and reopened. If the claim fails, today's rows come back
    without a word, and no test sees it.
  - **Fix.** An emptied default table in the test of the saved settings.
  - **Resolution: done** (2026-12-07).
    - **Test:** `test_the_blend_saves_the_settings` empties Always Bake, saves the file and opens it again, and `load`
      reads it empty. It passed at once, and failed with `['Base Color'] != []` when `load` counted the rows instead of
      asking whether the table was set.
    - **Fix:** the test.
    - **Also covered:** Texture Names, the other table with default rows, is read the same way, and the panel's test
      changes it.
- [x] **BAK-21 · The job's README sets the settings from Python by their panel labels, which the dropdowns and tables don't take** · `plugin/kve_automation/jobs/collection_bake/README.md:26-27` · confirmed · found 2026-12-07 by a reviewer (Sonnet)
  - **Defect.** It says the settings are set in Python, as `bpy.context.scene.kve_collection_bake.texture_size = 4096`,
    then names them by their labels, and the dropdowns' values by theirs (OpenGL/DirectX, Replace/Stop). Python takes
    the identifiers (`"DIRECTX"`, `"STOP"`), and Detail Boost and Bit Depth per Map are tables that need `.add()`.
  - **Scenario.** Someone types `normal_format = "DirectX"` and gets Blender's TypeError, or can't set a table at all.
  - **Fix.** The README describes the settings in the panel, once its second part draws them.
  - **Resolution: done** (2026-12-07).
    - **Test:** the panel's tests and the pictures of step 3's second part show what the README now says.
    - **Fix:** the README describes the settings in the panel: its sections, the lists to tick, the tables with their
      buttons, the button that names the collection, and the reason under it when none is picked. The line that set a
      setting from Python is gone.
  - Questioned by BAK-22 (2026-12-07).
  - Questioned by BAK-23, BAK-33 (2026-12-07).
- [x] **PLG-14 · The manifest declares no permission to write files, though the job writes the baked textures** · `plugin/kve_automation/blender_manifest.toml` · confirmed · found 2026-12-07 by a reviewer (Sonnet)
  - **Defect.** No `[permissions]` table. Blender's validator takes `files` as an add-on's permission and shows it when
    installing (`cli/blender_ext.py:81-96`).
  - **Scenario.** A person installing the zip isn't told that the plugin writes files beside the .blend.
  - **Fix.** `[permissions]` with `files` and its reason, validated by `extension validate`.
  - **Resolution: done** (2026-12-07).
    - **Test:** `PluginTest.test_the_manifest_says_that_the_plugin_writes_files` expects the permissions `["files"]`. It
      failed with `[]`.
    - **Fix:** `[permissions]` with `files = "Saves the baked textures, beside the .blend by default"`, at most 64
      characters as Blender 5.3.0 asks. `extension validate` exits 0.
    - **Also covered:** the plugin uses neither the network nor the clipboard, the other permissions.
- [x] **TST-142 · The moved ignores of B905 and RUF005 reach the job's tests and examples again, which TST-103 had narrowed** · `ruff.toml:26` · confirmed · found 2026-12-07 by a reviewer (Sonnet)
  - **Defect.** `"plugin/kve_automation/jobs/collection_bake/*.py" = ["B905", "RUF005"]`. Ruff's `*` crosses `/`, as
    TST-103's entry measured, so the key takes `tests/` and `examples/` too. TST-103 keyed the ignores to the script
    alone, so that what ruff reports in the tests and examples is fixed, not ignored.
  - **Scenario.** A `zip` without `strict=` in a test goes unreported. Nothing is hidden today.
  - **Fix.** The key takes only the job's modules that need each ignore (`.claude/rules/python.md`, Never silence a
    diagnostic).
  - **Resolution: done** (2026-12-07).
    - **Test:** `tests/test_lint.py::test_ruff_reports_in_a_jobs_tests_and_examples_what_it_ignores_in_its_modules`
      gives ruff a file with a bare `zip` and a list joined with `+`, in the job's `tests` and `examples`. It failed
      with "All checks passed!" in both.
    - **Cause:** the key `jobs/collection_bake/*.py`, whose `*` crosses `/`.
    - **Fix:** B905 is ignored only in `clone_materials.py`, `clone_objects.py`, `materials.py` and `shape_keys.py`, and
      RUF005 only in `uvs.py`, the one module whose `+` is numpy's addition.
    - **Also covered:** the narrower keys showed two joins that aren't numpy's, in `bake.py` and `materials.py`, now
      written as unpacking.
- [x] **TST-143 · A comment of the types' test names the script's folder, which the move removed** · `tests/test_types.py:143-146` · confirmed · found 2026-12-07 by a reviewer (Sonnet)
  - **Defect.** It says the probes are `counted_reads` and "`collection_bake`, the script's folder", and writes
    `collection_bake/collection_bake.py`. Neither exists, and the job's modules are named otherwise.
  - **Scenario.** A maintainer reads the comment as what the probe stands for, and looks for a folder that is gone.
  - **Fix.** The comment says what the probe stands for now, or the probe takes a job's path.
  - **Resolution: done** (2026-12-07).
    - **Test:** none: a comment.
    - **Fix:** the comment says the probes stand for a file of the tooling and a module of a job, and that the other
      test refuses any section of `mypy.ini`.
  - Questioned by TST-147 (2026-12-07).
- [x] **TST-144 · README.md's Adding a script asks for an E402 ignore in `ruff.toml`, which the move removed** · `README.md:126-128` · confirmed · found 2026-12-07 by two reviewers (Sonnet)
  - **Defect.** "Add the script's file to `ruff.toml` for E402". The move removed the only E402 ignore, as a job's
    imports come first.
  - **Scenario.** Someone adding a job adds an ignore that loosens a check no job needs.
  - **Fix.** Step 4 asks only for the `tests` folder in `mypy.ini` and the rule's `paths:`.
  - **Resolution: done** (2026-12-07). Trivial, so the lead fixed it.
    - **Test:** none: a sentence. The docs tests pass.
    - **Fix:** step 4 asks for the `tests` folder in `mypy.ini`'s `mypy_path` and a glob in the rule's `paths:`.
  - Questioned by TST-148 (2026-12-07).
  - Questioned by TST-149 (2026-12-07).
- [x] **TST-145 · `PLAN_SHAPE_KEYS_AND_MODIFIERS.md` names a setting by its old variable, and the rule's `paths:` as they were** · `PLAN_SHAPE_KEYS_AND_MODIFIERS.md:280, 341-342` · confirmed · found 2026-12-07 by a reviewer (Sonnet)
  - **Defect.** "It already exists as `KEEP_SHAPE_KEYS = False`", and "its `paths:` and its test take only
    `<folder>/<folder>.py`". The setting is the property Keep Shape Keys, and the `paths:` take a job's modules and the
    shared ones.
  - **Scenario.** The shape key branch starts from this plan and looks for a variable and a pattern that are gone.
  - **Fix.** Both say what is there now.
  - **Resolution: done** (2026-12-07). Trivial, so the lead fixed it.
    - **Test:** none: two sentences. The docs tests pass.
    - **Fix:** "It already exists as Keep Shape Keys turned off", and the `paths:` "take a job's modules and the shared
      ones, not an `examples/` folder".
  - Questioned by TST-164 (2026-12-08).
- [x] **TST-146 · ROADMAP.md names a test's old path, and an item after a file that is gone** · `ROADMAP.md:100, 105` · confirmed · found 2026-12-07 by a reviewer (Sonnet)
  - **Defect.** Item 1 names `collection_bake/tests/bake_test_case.py`, and item 2 is "Shape keys and modifiers in
    `collection_bake.py`". The docs test leaves ROADMAP.md's paths out, as an old item may name one that moved since.
  - **Scenario.** Someone follows the path, or looks for the file, and finds neither.
  - **Fix.** The path and the title name what is there now.
  - **Resolution: done** (2026-12-07). Trivial, so the lead fixed it.
    - **Test:** none: a path and a title. The docs tests pass.
    - **Fix:** item 1 names `plugin/kve_automation/jobs/collection_bake/tests/bake_test_case.py`, and item 2 is "Shape
      keys and modifiers in Collection Bake".
- [x] **AGT-127 · `python.md` names Blender 5.2 as the source of the Python version** · `.claude/rules/python.md:51` · confirmed · found 2026-12-07 by a reviewer (Sonnet)
  - **Defect.** "One Python: 3.13, Blender 5.2's own." The plugin is for Blender 5.3.0, whose Python is 3.13.13
    (measured 2026-12-07).
  - **Scenario.** An agent upgrading the tooling checks the Python of the wrong Blender.
  - **Fix.** "Blender 5.3's own".
  - **Resolution: done** (2026-12-07). Trivial, so the lead fixed it.
    - **Test:** none: a version in a sentence. The lint and docs tests pass.
    - **Fix:** "One Python: 3.13, Blender 5.3's own."
- [x] **BAK-22 · The job's README says each setting has a tooltip, but the lists to tick and the tables show their setting's description nowhere · follows BAK-21, generation 2** · `plugin/kve_automation/jobs/collection_bake/README.md:30`, `plugin/kve_automation/jobs/collection_bake/panel.py` · confirmed · found 2026-12-07 by a reviewer (Sonnet)
  - **Defect.** "Each setting has a tooltip that explains it." Always Bake, Never Bake, Texture Names, Bit Depth per Map
    and Detail Boost are drawn under a plain label (`section`, `draw_table`), and their buttons' tooltips say only "Tick
    this map, or untick it", "Add a row" or "Remove this row". Their properties' descriptions, such as Detail Boost's
    `*` and Never Bake's advice for game engines, show nowhere, and the README doesn't explain them either.
  - **Scenario.** A person hovers Detail Boost to learn what a name may hold, and learns nothing.
  - **Fix.** The lists' and tables' buttons show their setting's description in their tooltip, with a test, or the
    README narrows its sentence and explains those settings.
  - **Resolution: done** (2026-12-07).
    - **Test:** `Body.test_the_buttons_of_a_list_or_a_table_explain_its_setting` asks each of the nine buttons the panel
      draws for its tooltip, and expects its setting's description in it. It failed with "Tick this map, or untick it"
      alone.
    - **Cause:** the tables' operator said only what its action does.
    - **Fix:** the tooltip is the action's text, then the setting's label and description, read from its property. The
      README says that a list's or a table's tooltip is its buttons'.
    - **Also covered:** these five settings are the only ones drawn without a field of their own.
- [x] **BAK-23 · The README and a tooltip call Texture Names' default rows "today's", and any table's button fills them, not only Texture Names'** · `plugin/kve_automation/jobs/collection_bake/README.md:36`, `plugin/kve_automation/jobs/collection_bake/operators.py:22, 84` · confirmed · found 2026-12-07 by two reviewers (Sonnet)
  - **Defect.** "Until you change Texture Names, its rows are today's: a click on one makes them fields", and the
    tooltip "Change today's rows of the table". "Today's" is the move's word for the script's defaults, and reads as a
    date; the README names neither those rows nor Always Bake's. Every table button runs `fill_defaults`, which writes
    the default rows of every unchanged table.
  - **Scenario.** A tick in Never Bake turns Texture Names into fields, though the person didn't change it, and the
    README said it wouldn't.
  - **Fix.** A button fills only its own table, and the README and the tooltip say "the default rows" and name them.
  - **Resolution: done** (2026-12-07).
    - **Test:** `Body.test_a_button_writes_the_default_rows_of_its_own_table_only`: a tick in Never Bake and an Add in
      Detail Boost leave Always Bake and Texture Names as they were. It failed with `['always_bake', 'texture_names'] !=
      []`.
    - **Cause:** `fill_defaults` wrote the default rows of every table never changed.
    - **Fix:** `fill_defaults` takes the table's name, and the operator passes its own. The README and the tooltip say
      "the default rows" and name them: Always Bake ticks Base Color, and Texture Names has Base Color as BaseColor and
      Specular IOR Level as Specular.
    - **Also covered:** "today's" is gone from every docstring and comment of the job.
  - Note (2026-12-07): it follows BAK-21, generation 2, as its README half came with BAK-21's fix (the fortieth round's log).
  - Questioned by BAK-29 (2026-12-07).
- [x] **BAK-25 · The panel draws map names and endings with Blender's translation on, so another language shows names the bake doesn't write** · `plugin/kve_automation/jobs/collection_bake/panel.py:75-105` · measured · found 2026-12-07 by a reviewer (Sonnet)
  - **Defect.** The tick boxes, the table buttons and the lists' titles pass data as text with `translate` on. The
    plugin's dropdown passes `translate=False` for the same reason (`plugin/kve_automation/__init__.py:95`).
  - **Scenario.** Probe: Blender 5.3.0 in French translates "Base Color" to "Couleur de base", "Specular IOR Level" to
    "Niveau IDR de spéculaire", "Specular" to "Spéculaire". A default Texture Names button then reads "Spéculaire",
    while the bake writes `_Specular`.
  - **Fix.** `translate=False` wherever the text is data: a map's name, an ending, a collection's name.
  - **Resolution: done** (2026-12-07).
    - **Test:** `Body.test_names_and_endings_show_untranslated`: the Bake button, every tick and default row's button,
      and the lists' titles have translation off. The recording layout now records `translate`. It failed with the texts
      drawn translated.
    - **Cause:** these texts were drawn with Blender's translation on.
    - **Fix:** `translate=False` for every button but Add, whose word is the interface's, for the lists' titles, and for
      the Bake button and its reason.
    - **Also covered:** the section titles and Add stay translated, being the interface's own words; the tables' fields
      show what was typed.
  - Questioned by BAK-30 (2026-12-07).
  - Questioned by PLG-17 (2026-12-07).
- [x] **BAK-26 · The Bake button can name an original collection that the click then says is gone** · `plugin/kve_automation/jobs/collection_bake/source.py:22-41` · confirmed · found 2026-12-07 by two reviewers (Sonnet)
  - **Defect.** `baked_name` returns the original's name from a result's tag without looking the collection up, while
    `find_source` looks it up and stops when it is gone, not in the scene, or unticked. The two read the tag
    differently.
  - **Scenario.** `Hero` baked, then renamed `Knight`, and `Hero_baked` picked: the button reads `Bake "Hero"`, and the
    click stops with `"Hero_baked" is already a baked result, and its original collection "Hero" is gone`.
  - **Fix.** One function gives the collection a bake would bake, or the reason it can't, and the button and the bake
    both use it.
  - **Resolution: done** (2026-12-07).
    - **Test:** `Body.test_the_bake_button_names_the_collection_it_bakes_or_says_why_it_is_disabled` adds a result whose
      original is out of the scene, and one whose original was renamed: each shows "Bake" with the reason, and the Bake
      operator's poll refuses. It failed with `Bake "Hero"`.
    - **Cause:** the button read the result's tag without the checks `find_source` makes.
    - **Fix:** `source_of` gives the collection a bake would bake, or the reason it can't, with `find_source`'s own
      messages. `find_source`, the button and the Bake operator's poll use it.
    - **Also covered:** a result whose original is unticked now disables the button, where the click used to stop:
      `test_unticked_collection` follows. The README lists the button's reasons.
    - **Decided by the developer:** the button is disabled whenever a bake would only stop, which goes beyond "enabled
      only when a collection is picked".
  - Questioned by BAK-32, BAK-34 (2026-12-07).
- [x] **BAK-27 · Three things the panel does have no test: Bake Padding greyed out under Auto, a table drawn once, and the table buttons' tooltip** · `plugin/kve_automation/jobs/collection_bake/panel.py:71`, `plugin/kve_automation/jobs/collection_bake/operators.py:79-81`, `plugin/kve_automation/jobs/collection_bake/tests/test_collection_bake.py:1267-1279` · confirmed · found 2026-12-07 by a reviewer (Sonnet)
  - **Defect.** `row.active = not (name == "bake_padding_px" and group.bake_padding_auto)` is read by no test.
    `test_every_setting_shows_once_in_the_section_of_its_group` counts a property drawn twice, but holds a section's
    tables as a set, so a table drawn twice isn't seen. No test reaches the `description` classmethod, whose wrong key
    would raise only when a person hovers.
  - **Scenario.** The greying is removed or inverted, a table is drawn twice, or a tooltip raises, and every test
    passes.
  - **Fix.** The tests read the row's `active` with Auto on and off, count the tables' rows as a list, and call
    `description` for each action.
  - **Resolution: done** (2026-12-07).
    - **Test:** `Body.test_bake_padding_in_pixels_is_greyed_out_while_auto_is_on` reads the row's `active` with Auto on
      and off, the recording layout recording it. `test_every_setting_shows_once_in_the_section_of_its_group` counts
      each setting as a list. BAK-22's test calls every action's tooltip. The first two passed at once, as the finding
      was missing tests, and failed with the row always active and with a table drawn twice.
    - **Fix:** the tests.
- [x] **BAK-28 · A table's name, a button's action and an icon are typed `str`, where each is one of a few names** · `plugin/kve_automation/jobs/collection_bake/operators.py:18, 53, 68`, `plugin/kve_automation/jobs/collection_bake/panel.py:86, 99, 120`, `plugin/kve_automation/jobs/collection_bake/settings.py:408`, `plugin/kve_automation/jobs/collection_bake/tests/test_collection_bake.py:1248-1260`, `plugin/tests/plugin_test_case.py:77` · confirmed · found 2026-12-07 by two reviewers (Sonnet)
  - **Defect.** The five tables' names, the four actions (`Action` exists) and an icon (`IconItems`) are `str` in the
    operator, the panel, `ticked` and the tests' helpers, and `ACTIONS` is `list[tuple[str, str, str]]`.
  - **Scenario.** A misspelt table or action passes mypy and fails only when the button is pressed.
  - **Fix.** `Literal` types for the tables and the lists, `Action` in `ACTIONS` and the tests, `IconItems` for the icon
    (`.claude/rules/python.md`, Typing).
  - **Resolution: done** (2026-12-07).
    - **Test:** mypy, through `tests/test_types.py`.
    - **Fix:** `settings.py` has `TickList`, `TableName` and `Rows` as `Literal` types, with guards the panel dispatches
      on without a cast. The operator's table is an enum of the five settings, `ACTIONS` is typed with `Action`, the
      recording layout's icons are `IconItems`, and the tests' helpers take the same types.
    - **Also covered:** the type is `TableName`, so that it isn't taken for `shared/arrays.Table`.
- [x] **TST-147 · The types' test still says its second probe is named as the job's folder, which it doesn't stand for · follows TST-143, generation 2** · `tests/test_types.py:143-146` · confirmed · found 2026-12-07 by a reviewer (Sonnet)
  - **Defect.** The probe `collection_bake/collection_bake.py` is named `collection_bake` by mypy from its file's name,
    as its folder has no `__init__.py`. No module of the job is named so: they are
    `plugin.kve_automation.jobs.collection_bake.*`.
  - **Scenario.** A maintainer reads the probe as guarding the job's modules, which it doesn't.
  - **Fix.** The comment says only what the probe is, a file in a folder of its own, without "as the job's folder is
    named": the claim narrows, and no check is added.
  - **Resolution: done** (2026-12-07).
    - **Test:** none: a comment narrowed, as its generation asks.
    - **Fix:** the comment calls the probe a file in a folder of its own, which mypy names from the file, as the folder
      has no `__init__.py`.
- [x] **TST-148 · README.md's Adding a script still starts with a folder for a script, while its step 4 is for a job · follows TST-144, generation 2** · `README.md:121-125` · confirmed · found 2026-12-07 by a reviewer (Sonnet)
  - **Defect.** "1. Make a folder named after the script, with the `.py` file and a `README.md` in it." A job is a
    folder of modules in `plugin/kve_automation/jobs/`, named in the list of `jobs/__init__.py`, and step 4 already
    names the jobs' glob.
  - **Scenario.** Someone adds a folder at the repository's root, whose job never shows in the panel.
  - **Fix.** Step 1 asks for the job's folder in `plugin/kve_automation/jobs/`, and its line in the list of jobs.
  - **Resolution: done** (2026-12-07). Trivial, so the lead fixed it.
    - **Test:** none: a sentence. The docs tests pass.
    - **Fix:** step 1 says to make a folder for the job in `plugin/kve_automation/jobs/`, with its modules and a
      `README.md`, and to add the job to the list in `plugin/kve_automation/jobs/__init__.py`, as its comment says. The
      full rewrite of the section comes with the step on the rules and docs.
  - Questioned by TST-149 (2026-12-07).
- [x] **BAK-29 · Two docstrings of the settings say the default rows come from `fill_defaults`, which only the buttons call · follows BAK-23, generation 3** · `plugin/kve_automation/jobs/collection_bake/settings.py:65-66, 456` · confirmed · found 2026-12-07 by a reviewer (Sonnet)
  - **Defect.** `load`: "A table that never changed gives its default rows (`fill_defaults`)"; the class's docstring
    says the same. `load` reads them through `ticked` and `endings`, from `DEFAULT_ALWAYS_BAKE` and
    `DEFAULT_TEXTURE_NAMES`, and `fill_defaults` writes them into the scene, called only by the table's buttons.
  - **Scenario.** A maintainer reads `load` as writing rows into the scene when a bake starts.
  - **Fix.** Each docstring names what it relies on: `ticked` and `endings`, and the two defaults that `fill_defaults`
    writes in. A claim narrowed, as its generation asks.
  - **Resolution: done** (2026-12-07).
    - **Test:** none: two docstrings narrowed, as the generation asks.
    - **Fix:** the class's docstring says a table never changed holds its default rows in code, in `DEFAULT_ALWAYS_BAKE`
      and `DEFAULT_TEXTURE_NAMES`, which a bake reads through `ticked` and `endings`, and a button of the table writes
      in before it changes it (`fill_defaults`). `load`'s says it reads them in code and writes nothing into the scene.
- [x] **BAK-30 · The table button's docstring says its text shows untranslated, but Add's is translated · follows BAK-25, generation 2** · `plugin/kve_automation/jobs/collection_bake/panel.py:105-108` · confirmed · found 2026-12-07 by a reviewer (Sonnet)
  - **Defect.** "Its text shows as it is, untranslated, as it is a map's name or an ending", while the code passes
    `translate=action == "ADD"`, and only REVIEW.md says why.
  - **Scenario.** A maintainer makes Add untranslated to match the docstring.
  - **Fix.** The docstring says Add's word is the interface's, and stays translated.
  - **Resolution: done** (2026-12-07).
    - **Test:** none: a docstring.
    - **Fix:** `button`'s docstring says that only Add's word is the interface's, and shows translated.
- [x] **BAK-31 · Texture Names' description doesn't say that each map needs an ending of its own · follows BAK-24, generation 2** · `plugin/kve_automation/jobs/collection_bake/settings.py:200-205` · confirmed · found 2026-12-07 by a reviewer (Sonnet)
  - **Defect.** "The end of each texture's file name, by map. A map not listed ends with its name without spaces." The
    bake now stops when two maps share an ending, capitals aside, and the setting's description is where a setting's
    rule goes (`.claude/rules/docs.md`).
  - **Scenario.** A person gives two maps one ending, and learns the rule only from the stop.
  - **Fix.** A sentence in the description: each map needs an ending of its own, capitals aside.
  - **Resolution: done** (2026-12-07).
    - **Test:** `Files.test_two_maps_with_one_file_name_stop_before_the_bake` also checks that Texture Names'
      description holds "Each map needs an ending of its own, capitals aside". It failed with the old description.
    - **Cause:** the description didn't say the rule that BAK-24's stop enforces.
    - **Fix:** that sentence in the description of `texture_names`.
    - **Also covered:** no other setting has a rule that a stop enforces without its description saying so; Detail
      Boost's states its range.
- [x] **BAK-32 · The longer reasons under the disabled Bake button are cut off at the sidebar's usual width · follows BAK-26, generation 2** · `plugin/kve_automation/shared/layout.py:33` (`run_button`) · confirmed · found 2026-12-07 by a reviewer (Sonnet)
  - **Defect.** Each reason is one label, and Blender clips a label that doesn't fit, as this repository measured for
    the dropdown's label. The reasons BAK-26 added run to about 85 characters, such as `"Hero_baked" is already a baked
    result, and its original collection "Hero" is gone.`, where the sidebar shows about 40.
  - **Scenario.** The end of the reason, the part that says what is wrong, is cut away. The disabled button's tooltip
    still holds it whole.
  - **Fix.** `run_button` draws a long reason over as many lines as it needs, with a test.
  - **Resolution: done** (2026-12-07).
    - **Test:** `Body.test_the_bake_button_names_the_collection_it_bakes_or_says_why_it_is_disabled` expects each reason
      over several lines, such as `"Hero_baked" is already a baked` / `result, and its original collection` / `"Hero" is
      gone.`. It failed with the reason as one label.
    - **Measured** in a window at the sidebar's usual width, 280 px (Blender 5.3.0): a reason of 41 characters with an
      icon showed whole, one of 55 was cut in the middle.
    - **Cause:** each line of a reason was one label, which Blender cuts when it doesn't fit.
    - **Fix:** `run_button` wraps each line of a reason at 36 characters, the measurement in a comment. A picture at 280
      px showed both wrapped reasons whole.
    - **Also covered:** the other messages with several lines go to popups, which size to their text.
    - **Decided by the developer:** 36 characters a line, from the 41 measured whole.
- [x] **BAK-33 · The job's README says each input of the Principled BSDF has a box to tick, and Emission besides · follows BAK-21, generation 2** · `plugin/kve_automation/jobs/collection_bake/README.md:34` · confirmed · found 2026-12-07 by a reviewer (Sonnet)
  - **Defect.** "one box for each input of the Principled BSDF, and Emission". Weight, Tangent, Emission Color and
    Emission Strength have no box, and Emission stands for the last two.
  - **Scenario.** A person looks for a box for Emission Strength, and thinks a map is missing.
  - **Fix.** The README says one box for each map, and that Emission is one box for both.
  - **Resolution: done** (2026-12-07). Trivial, so the lead fixed it.
    - **Test:** none: a sentence. The docs tests pass.
    - **Fix:** "one box for each map of the Principled BSDF. Emission is one box for Emission Color and Emission
      Strength."
- [x] **BAK-34 · The job's README says the Bake button is disabled when there is nothing to bake, wider than its list of reasons · follows BAK-26, generation 2** · `plugin/kve_automation/jobs/collection_bake/README.md:16-17` · confirmed · found 2026-12-07 by a reviewer (Sonnet)
  - **Defect.** "When there is nothing to bake, the button says **Bake**". A collection without meshes is nothing to
    bake, and its button stays enabled, the click then stopping with its message.
  - **Scenario.** A person reads an enabled button as a collection with something to bake.
  - **Fix.** The lead-in says what the list after it holds. A claim narrowed.
  - **Resolution: done** (2026-12-07). Trivial, so the lead fixed it.
    - **Test:** none: a sentence. The docs tests pass.
    - **Fix:** "When a bake can't start from the button, the button says **Bake**".
- [x] **PLG-15 · No test checks that the plugin's dropdown draws the jobs' names untranslated** · `plugin/kve_automation/__init__.py:95, 99, 145`, `plugin/tests/plugin_test_case.py` (`Layout.menu`) · confirmed · found 2026-12-07 by a reviewer (Sonnet)
  - **Defect.** The dropdown and its rows pass `translate=False`, as the jobs' names are data. The recording layout's
    `menu` drops `translate`, and no test reads it on the rows' operators.
  - **Scenario.** Someone removes a `translate=False`, and a job's name shows translated in another language.
  - **Fix.** The recording layout records `translate` in `menu` too, and the dropdown's test checks it.
  - **Resolution: done** (2026-12-07).
    - **Test:** `PluginTest.test_the_dropdown_shows_the_jobs_and_groups_names_untranslated` draws the dropdown and every
      menu, and checks that no row is drawn translated, among rows of both kinds. It passed at once, as the finding was
      a missing test, and failed with `translate=False` taken from the dropdown's button.
    - **Fix:** the recording layout's `menu` records `translate`, as `operator` and `label` do.
- [x] **TST-149 · README.md's Adding a script asks for a glob in the rule's `paths:` that is already there · follows TST-144, TST-148, generation 3** · `README.md:126-128` · confirmed · found 2026-12-07 by a reviewer (Sonnet)
  - **Defect.** "Add a glob of its Python files, as `plugin/kve_automation/jobs/*/*.py` is, to the `paths:` of
    `.claude/rules/blender-scripts.md`." The `paths:` hold that glob, which takes every job.
  - **Scenario.** Someone adding a job writes the glob in a second time.
  - **Fix.** The sentence goes. A claim narrowed, as its generation asks.
  - **Resolution: done** (2026-12-07). Trivial, so the lead fixed it.
    - **Test:** none: a sentence removed. The docs tests pass.
    - **Fix:** step 4 asks only for the `tests` folder in `mypy.ini`'s `mypy_path`. The rule's own sentence on a new
      script's `paths:` waits for the step on the rules, as a rule takes the user's word.
- [x] **BAK-35 · The Copy tests never read what Copy Report puts on the clipboard** · `plugin/kve_automation/jobs/collection_bake/tests/test_collection_bake.py:1581-1599` · confirmed · found 2026-12-07 by a reviewer (Sonnet)
  - **Defect.** `assertCopies` compares the report's `text()` with the expected text, and checks that the button runs
    and prints "Copied the report to the clipboard". No test reads the operator's one effect, `window_manager.clipboard
    = kept(...).text()` (`plugin/kve_automation/shared/report.py:111`), as the clipboard stays empty without a window.
    Its docstring says the test reads the text the button copies.
  - **Scenario.** Copy Report puts only the result line on the clipboard, and every test passes.
  - **Fix.** The test runs the operator's `execute` with a stand-in window manager and reads what it wrote, or the
    docstring and the test's name say only what they measure.
  - **Resolution: done** (2026-12-07).
    - **Test:** `test_copy_puts_the_whole_report_on_the_clipboard` and
      `test_a_stop_replaces_the_report_with_why_and_the_status_bar_says_it_too`, through `assertCopies`. Both failed
      with Copy putting only the result line on the clipboard.
    - **Cause:** the tests compared the report's text, and never read what the operator wrote, as Blender's clipboard is
      empty without a window and the user's own in one.
    - **Fix:** `copied(button)` in `plugin/tests/plugin_test_case.py` runs the Copy operator's `execute` with a stand-in
      window manager that holds the report the button names, and the test reads what it wrote.
    - **Also covered:** the other operators' effects are read: the tables' rows, the chosen job, the bake's result.
- [x] **PLG-16 · The warnings' list's reset, its guard and its number of rows are in no test** · `plugin/kve_automation/shared/report.py:186, 214-218`, `plugin/tests/plugin_test_case.py:133-147` · confirmed · found 2026-12-07 by a reviewer (Sonnet)
  - **Defect.** `show` sets `active_warning` to 0, `draw` shows the selected warning only when `active_warning` is below
    the number of warnings, and the list draws `min(len(warnings), 5)` rows. The tests select warnings but never bake
    again with a later one selected, and the recording layout drops `rows`.
  - **Scenario.** Without the reset, a new report opens on its third warning; with one warning and the third selected,
    the text under the list goes, or, without the guard, the panel's `draw` raises at every redraw.
  - **Fix.** A test that selects the third warning and bakes again with one, and the recording layout records `rows`.
  - **Resolution: done** (2026-12-07).
    - **Test:** `test_a_new_report_selects_its_first_warning_and_shows_a_row_for_each` selects the third of three
      warnings and bakes again with one: one row, and its warning shows whole.
      `test_the_list_shows_five_rows_at_most_and_no_text_for_a_selection_past_its_end` shows seven warnings in five
      rows, and a selection past the end draws no text. Each failed on a version without the reset, without the guard,
      or with another number of rows.
    - **Fix:** the tests, and the recording layout records `rows`. The code was right.
- [x] **BAK-36 · No test reads that the report is drawn under the Bake button, before the settings** · `plugin/kve_automation/jobs/collection_bake/panel.py:73-74`, `plugin/kve_automation/jobs/collection_bake/README.md:30, 43` · confirmed · found 2026-12-07 by a reviewer (Sonnet)
  - **Defect.** The README says the report shows under the Bake button, and the settings under the button and the
    report. The tests find the report's column by its Copy button, and the Bake button by its name, so their order is
    read nowhere.
  - **Scenario.** The report is drawn after the settings' sections, and every test passes.
  - **Fix.** A test reads the order of the panel's rows: the Bake button's, the report's, then the sections.
  - **Resolution: done** (2026-12-07).
    - **Test:** `test_the_report_shows_under_the_bake_button_and_above_the_settings` reads the panel's rows: the
      dropdown, the Bake button, the report, then the sections in the README's order. It failed with the report drawn
      after the sections, and with two sections swapped.
    - **Fix:** the test.
    - **Also covered:** the sections' order, which the README lists and no test read, as the other test compares dicts.
- [x] **BAK-37 · `assertShown` types the report's icon `str`, where it is one of Blender's icons** · `plugin/kve_automation/jobs/collection_bake/tests/test_collection_bake.py:1511` · confirmed · found 2026-12-07 by a reviewer (Sonnet)
  - **Defect.** `icon: str`, while the recording layout's `Row.icon` is `IconItems`, and the callers pass "NONE",
    "CHECKMARK" and "CANCEL".
  - **Scenario.** A misspelt icon passes mypy, and the test fails with a less clear message.
  - **Fix.** `IconItems`, imported under `TYPE_CHECKING` as `plugin_test_case.py` does (`.claude/rules/python.md`,
    Typing).
  - **Resolution: done** (2026-12-07).
    - **Test:** mypy, through `tests/test_types.py`: a misspelt icon passed with `str`, and fails with `IconItems`.
    - **Fix:** `icon: "IconItems"`, imported under `TYPE_CHECKING`.
    - **Also covered:** no other icon of the tests is typed `str`.
  - Questioned by BAK-50 (2026-12-08).
- [x] **BAK-38 · The README and a docstring say a file opened shows no report, which holds only when its UI is loaded** · `plugin/kve_automation/jobs/collection_bake/README.md:30-31`, `plugin/kve_automation/shared/report.py:33-34` · measured · found 2026-12-07 by two reviewers (Sonnet)
  - **Defect.** "when you open a file, the panel shows no report", and "a file opened starts without a report". The test
    opens a file with Load UI on, Blender's default.
  - **Scenario.** Probe (Blender 5.3.0, without a window): after a bake, `open_mainfile(load_ui=False)` kept the
    report's result, "Done: Hero_baked, no warnings", and so did a revert after it; an open with Load UI on emptied it.
  - **Fix.** Both sentences say the report goes with Load UI on, and stays with it off. No handler clears it on a load,
    as the step says the report lasts until the next bake.
  - **Resolution: done** (2026-12-07). Trivial, so the lead fixed it.
    - **Test:** none: two sentences narrowed. The docs tests pass, and the test of an open with Load UI on still holds.
    - **Fix:** the README says a file opened with Load UI on, Blender's default, shows no report, and one opened with
      Load UI off shows the report of the file left; `KVE_PG_report`'s docstring says the same, both measured.
  - Questioned by BAK-51 (2026-12-08).
- [x] **PLG-17 · The popup of a stop draws its lines translated, though they hold names · follows BAK-25, generation 2** · `plugin/kve_automation/shared/report.py:236` (`show_message`) · confirmed · found 2026-12-07 by a reviewer (Sonnet)
  - **Defect.** `label(text=line)` keeps Blender's translation on, while the lines of a stop name collections, maps and
    endings. BAK-25 measured that Blender translates such names, and its fix took `translate` off for the panel's data
    but not here.
  - **Scenario.** In Blender set to French, a stop's popup reads "Couleur de base" where the report and the settings say
    "Base Color". The whole sentences, not in Blender's dictionary, stay English.
  - **Fix.** `translate=False` on the popup's lines.
  - **Resolution: done** (2026-12-07).
    - **Test:** `test_the_popup_of_a_stop_says_why_untranslated` draws a stop's popup in the recording layout, through a
      stand-in for the window, and makes the bake stop on two maps given one file name. It failed with both lines
      translated.
    - **Cause:** `show_message` drew its lines with Blender's translation on; BAK-25's fix missed it.
    - **Fix:** `translate=False` on the popup's lines, and the docstring says why.
    - **Also covered:** every `label` and `text=` of the plugin: the data is untranslated, and the interface's own
      words, such as Copy Report, stay translated.
- [x] **AGT-128 · Six instructions still say "the Blender scripts", and the test of the scripts' words checks nine phrases** · `.claude/rules/python.md:20, 24, 55`, `.claude/agents/reviewer.md:65, 69`, `.claude/agents/analyst.md:46`, `tests/test_docs.py:153-174` · confirmed · found 2026-12-07 by two reviewers (Sonnet)
  - **Defect.** "the Blender scripts included", "The Blender scripts run on Blender's", "the scripts support" and the
    like mean the plugin's code, which no file calls scripts any more.
    `test_no_instruction_speaks_of_the_scripts_the_plugin_replaced` checks nine phrases, and these pass it; the tests'
    own names and comments say "a script's tests" too (`tests/test_types.py:96-97, 161`, `tests/test_run_tests.py:1,
    51`).
  - **Scenario.** An agent reads "the Blender scripts" and looks for files that are gone.
  - **Fix.** Each says the plugin, or its code; the tests' names and comments follow; the test's name says what it
    checks.
  - **Resolution: done** (2026-12-08).
    - **Test:** `test_no_instruction_uses_a_phrase_of_the_scripts_the_plugin_replaced`, renamed for what it checks, with
      "blender script", "the scripts support" and "a script's" added to its phrases. It failed on `analyst.md`,
      `reviewer.md` and `python.md`.
    - **Cause:** step 5 renamed the scripts' own phrases, but not "the Blender scripts" for the plugin's code.
    - **Fix:** the instructions say the plugin, its code or a job; the tests' names, comments and docstrings follow.
    - **Also covered:** a search of the repository, records aside, finds only the phrase list. DECISIONS.md's "any
      defect in a script" waits for the user's word.
- [x] **AGT-129 · The rule of `shared/` leaves out the user's "only if it makes sense", and README.md restates two rules** · `.claude/rules/blender-scripts.md:16`, `README.md:132-136` · confirmed · found 2026-12-07 by two reviewers (Sonnet)
  - **Defect.** "what more than one job can use is in `plugin/kve_automation/shared/`" makes a duty of what the user
    asked "of course only if it makes sense" (2026-12-07). README.md's Adding a job restates that sentence, and that a
    job's settings are properties on the Scene, both the rule's.
  - **Scenario.** A developer moves every generic helper to `shared/` with no second job to use it, and no sentence lets
    a reviewer say otherwise; the two copies then drift.
  - **Fix.** The rule says what goes to `shared/` when moving it there makes sense, as the user said, with a pin;
    README.md points to the rule instead of restating it.
  - **Resolution: done** (2026-12-08).
    - **Test:** `test_what_jobs_share_goes_in_shared_only_if_it_makes_sense`, and
      `test_adding_a_job_names_the_places_listed_here_and_restates_no_rule`, which asserts README.md's pointer and that
      the section no longer restates the rule. Both failed before the fix.
    - **Cause:** the rule made a duty of the user's "of course only if it makes sense", and README.md copied two of its
      sentences.
    - **Fix:** the rule: "What more than one job can use goes in `plugin/kve_automation/shared/`, only if moving it
      there makes sense." README.md's Adding a job points to the rule for what a job shares and how it keeps its
      settings.
    - **Also covered:** no other doc restates the rule.
  - Questioned by TST-161 (2026-12-08).
- [x] **AGT-130 · The `blender-check` skill tells a probe to load the plugin, which a probe on `BakeTestCase` does already** · `.claude/skills/blender-check/SKILL.md:107-113` · confirmed · found 2026-12-07 by a reviewer (Sonnet)
  - **Defect.** "A probe of Collection Bake can use `BakeTestCase`", then: a probe of the plugin puts `plugin` on
    `sys.path`, imports `kve_automation` and calls its `register`. `BakeTestCase`'s `setUp` loads it already
    (`plugin/tests/plugin_test_case.py:249-265`).
  - **Scenario.** A probe on `BakeTestCase` that follows both registers every class twice, and Blender refuses.
  - **Fix.** The second says a `PluginTestCase` loads the plugin in its `setUp`.
  - **Resolution: done** (2026-12-08).
    - **Test:** `test_a_probe_and_a_check_in_a_window_load_the_plugin_from_the_checkout` asserts the new sentence. It
      failed before the fix.
    - **Cause:** the skill told every probe of the plugin to load it, one on `BakeTestCase` included.
    - **Fix:** a probe on `PluginTestCase`, or on `BakeTestCase`, gets the plugin from that class's `setUp`, and loads
      it no other way; another probe loads it from the checkout.
    - **Also covered:** the window check loads the plugin in its own script, which no test case runs.
- [x] **TST-150 · README.md's Adding a job leaves out three places a job touches** · `README.md:127-144` · confirmed · found 2026-12-07 by a reviewer (Sonnet)
  - **Defect.** The plugin's dropdown tests list today's rows by hand (`plugin/tests/test_kve_automation.py:49` and its
    neighbours); the manifest's `[permissions]` give reasons that name Collection Bake's uses, which Blender shows at
    install; and the tests of every job load by their file's name from one `sys.path`, so two jobs' `test_settings.py`
    would clash.
  - **Scenario.** Someone adds Clone as the section says, and the dropdown's tests fail, the install says the plugin
    saves only the baked textures, or a test file of the new job hides another's.
  - **Fix.** Adding a job names the three: the dropdown's tests to follow, the permissions' reasons, and test files
    named apart from every other job's.
  - **Resolution: done** (2026-12-08).
    - **Test:** `test_adding_a_job_names_the_places_listed_here_and_restates_no_rule` requires the dropdown's tests,
      `[permissions]` and test files named apart. It failed before the fix.
    - **Measured** (2026-12-08): `find_tests`, given two jobs that each hold a `test_settings.py`, loaded the first's
      twice and the second's never; mypy, with both folders on `mypy_path`, reported `Duplicate module named
      "test_settings"` and exited 2, which fails `tests/test_types.py`.
    - **Cause:** the section listed only the files a job itself touches.
    - **Fix:** Adding a job has eight steps: the dropdown's tests in `plugin/tests/test_kve_automation.py`, the
      manifest's permissions and their reasons, and test files named apart from every other job's, as mypy otherwise
      fails.
- [x] **TST-151 · Two pin tests of README.md claim the whole section in their names, and check a phrase** · `tests/test_docs.py:177-196` · confirmed · found 2026-12-07 by a reviewer (Sonnet)
  - **Defect.** `test_the_readme_says_how_to_install_the_plugin_from_its_zip` checks the one clause "choose **Install
    from Disk...** and pick the plugin's zip", and `test_adding_a_job_names_every_place_a_job_goes` checks nine phrases.
  - **Scenario.** Step 1 of Installing the plugin is deleted, or a place a job goes is left out, as TST-150's are, and
    the tests pass.
  - **Fix.** Their names say what they check. A claim narrowed, no check added.
  - **Resolution: done** (2026-12-08).
    - **Test:** none: two names narrowed, as the finding asks.
    - **Fix:** `test_installing_the_plugin_says_to_install_its_zip_from_disk` and
      `test_adding_a_job_names_the_places_listed_here_and_restates_no_rule`.
  - Questioned by TST-161 (2026-12-08).
- [x] **BAK-39 · The Targa stop tells a person to set Bit Depth to 8 when the 16 is in Bit Depth per Map** · `plugin/kve_automation/jobs/collection_bake/bake.py:28-31` · confirmed · found 2026-12-08 by the developer (Opus)
  - **Defect.** The check stops a bake when File Format is Targa and 16 is in Bit Depth or in any row of Bit Depth per
    Map, with one message: "Targa files cannot be 16 bit. Use PNG or TIFF, or a Bit Depth of 8." It names neither Bit
    Depth per Map nor the map whose row says 16.
  - **Scenario.** Bit Depth is 8, and Normal's row of Bit Depth per Map says 16, as its first Add gives. The bake stops,
    telling the person to set to 8 what is already 8.
  - **Fix.** The message says which setting holds the 16: Bit Depth, or Bit Depth per Map and its map, with a test of
    each.
  - **Resolution: done** (2026-12-08).
    - **Test:** none of its own: the stop and its test went with Targa, as step 7, at the user's word, keeps PNG and
      JPEG only.
    - **Fix:** step 7 removed Targa, the stop and its message, and the Targa greying of step 6's commit. No setting can
      now ask for a bit depth its format can't hold: a JPEG is always saved at 8 bit, a colour row of Bit Depth per Map
      doesn't apply while colour maps are JPEG, and every other map is PNG, at 8 or 16 bit.
- [x] **TST-152 · The upload's failure messages say what became of the release as if each `gh` step were all or nothing** · `scripts/build_plugin.py:106-137` · confirmed · found 2026-12-08 by a reviewer (Sonnet)
  - **Defect.** "gh could not delete the release %s, so it is as it was", and "gh deleted the release %s, then could not
    create it again: run the upload again." `gh release create` with a file makes a draft, uploads the file and
    publishes it, in separate requests (`gh`'s manual, 2.106.1); `delete --cleanup-tag` removes the release, then its
    tag.
  - **Scenario.** The upload of the zip fails after the delete: a draft `latest` stays, which the message doesn't name.
    Or the tag's removal fails after the release's: the message says the release is as it was, and a run again puts the
    new release on the old tag.
  - **Fix.** Each message names the step that failed, and asks to look at the repository's releases and tags before
    running again. A claim narrowed.
  - **Resolution: done** (2026-12-08).
    - **Test:** `tests/test_build_plugin.py::test_a_failure_of_gh_names_its_step_and_what_it_may_have_left`, the old
      test with its expected words changed, as the claim narrows. It failed in its three cases on the old messages.
    - **Cause:** each message stated one outcome per step, while `gh release delete --cleanup-tag` deletes the release,
      then its tag (`gh`'s source, `pkg/cmd/release/delete/delete.go`), and `gh release create` with a file makes a
      draft, uploads, then publishes, in separate requests (`gh`'s manual), both read 2026-12-08.
    - **Fix:** each message names the step that failed and what it may have left, a release and its tag, its tag alone,
      or a draft, and asks to look at the repository's releases and tags before running again.
    - **Also covered:** no other wording of the script or the docs states one outcome per step.
  - Questioned by TST-156, TST-158 (2026-12-08).
- [x] **TST-153 · The build script's docstring says the zip is the commit's code, while git's ignored files escape its guard** · `scripts/build_plugin.py:98` · confirmed · found 2026-12-08 by a reviewer (Sonnet)
  - **Defect.** The guard asks `git status` for changes in `plugin/` and LICENSE, which hides the files git ignores, the
    person's own git-ignore included; the zip takes every file the manifest doesn't leave out.
  - **Scenario.** A file that a person's git-ignore hides, such as a merge's `.orig`, reaches the zip of a clean, pushed
    commit.
  - **Fix.** The docstring says the zip holds the commit's files and any untracked one git ignores, very unlikely in
    `plugin/`. A claim narrowed; no check added (the round's log).
  - **Resolution: done** (2026-12-08).
    - **Test:** none: a claim narrowed, as the finding asks.
    - **Fix:** the docstring says the zip holds the commit's files, and any file in `plugin/` that git ignores and the
      manifest doesn't leave out, very unlikely there.
    - **Also covered:** the manifest's `[build]` comment narrows the same way, to the files of the plugin's folder its
      list doesn't leave out.
- [x] **TST-154 · Some behaviours the build script and README.md state have no test** · `scripts/build_plugin.py:17`, `README.md` (Installing the plugin, Building the zip) · confirmed · found 2026-12-08 by a reviewer (Sonnet)
  - **Defect.** No test reaches `main`'s exit 1 with its message, or 2 for a bad argument, nor `_run`'s message when
    `gh` or `git` can't be run, nor that `main` hands the newest Blender to the build. Nothing ties README.md's `dist/`,
    which git ignores, to `.gitignore`, nor its release `latest` to the script's; and the release's title is the zip's
    name, which README.md doesn't say.
  - **Scenario.** One of them changes, and every test passes.
  - **Fix.** A small test of each, or the sentence narrowed; README.md says the release is tagged `latest`.
  - **Resolution: done** (2026-12-08).
    - **Test:** `test_the_script_says_why_it_cant_build_and_exits_1`, `test_the_script_exits_2_for_a_bad_argument`,
      `test_a_program_that_cant_be_run_stops_the_upload_and_is_named`, the upload's test also checking that `main` hands
      the newest Blender to the build, and
      `tests/test_docs.py::test_readme_names_the_build_scripts_release_and_folder_which_git_ignores`, which ties
      README.md to the script's `RELEASE` and `DIST` and `.gitignore`. Each passed at once, as the finding was missing
      tests, and failed with its behaviour broken in a copy of the script; the README's failed first on the missing
      sentence.
    - **Fix:** the tests, the script's loader moved to `tests/build_script.py` for both, and README.md says the release
      is tagged `latest`, its title the zip's name.
    - **Also covered:** the script's `extension validate` has no test of its own outcome, as `extension build` runs the
      same checks, and only a test of the route could tell, which guards nothing.
  - Questioned by TST-187 (2026-12-11).
- [x] **BAK-40 · Every map is saved with the colour maps' JPEG quality, and the README's PNG compression and JPEG's 16 px blocks have no test** · `plugin/kve_automation/jobs/collection_bake/files.py:102-104`, `plugin/kve_automation/jobs/collection_bake/README.md:65, 104-106` · confirmed · found 2026-12-08 by two reviewers (Sonnet)
  - **Defect.** `image.save(quality=settings.color_quality)` for data and normal PNGs too, on the one measurement that a
    PNG ignores it. The README's "PNG files are saved at Blender's own compression" and "JPEG keeps the colours of
    blocks of 16 px together", which sets the warning's threshold, rest on comments of one measurement, at one quality.
  - **Scenario.** A Blender that lets `quality` set a PNG's compression, or a JPEG quality at which Blender stops
    sampling colour at half size: the PNGs change with the colour maps' quality, or the warning's threshold is wrong,
    and no test fails.
  - **Fix.** `quality` only for a JPEG's save; a test of JPEG's colour sampling at several qualities, read from the file
    as `saved_as` reads it, or the README's sentences narrowed.
  - **Resolution: done** (2026-12-08).
    - **Test:** `test_a_jpeg_is_saved_at_its_quality_with_its_colours_in_blocks_of_16_px` bakes at qualities 5 and 100
      and reads each file's quality and colour sampling; the test of JPEG colour maps expects the 16 px blocks too. No
      test can see the quality passed to a PNG, as Blender wrote the same PNG bytes at any quality (measured).
    - **Cause:** the save passed the colour maps' quality to every map, and the README's 16 px blocks rested on one
      measurement.
    - **Fix:** the quality goes only to a JPEG's save. Measured at every quality from 1 to 100 in Blender 5.3.0: colour
      is sampled at half size, 4:2:0, so the 16 px holds at every quality. The README says PNG has no compression
      setting, Blender saving at its own.
    - **Also covered:** `image.save` is called nowhere else; BAK-47, found on the way.
- [x] **BAK-41 · Picking the colour maps' format they already have resets their options** · `plugin/kve_automation/jobs/collection_bake/settings.py:66-70, 179` · confirmed · found 2026-12-08 by a reviewer (Sonnet)
  - **Defect.** `reset_color_options` is the property's update, which Blender calls on every set, the same value
    included; the step says a kind's options reset when its format changes. The developer's report says a re-pick resets
    them too.
  - **Scenario.** Colour maps at PNG with their Bit Depth at 16: the dropdown re-opened and PNG picked again sets the
    Bit Depth to 8, without a word.
  - **Fix.** The options reset only when the format really changes, with a test.
  - **Resolution: done** (2026-12-08).
    - **Test:** `test_picking_the_colour_maps_format_they_have_keeps_their_options` failed before the fix with `'8' !=
      '16'`.
    - **Cause:** a property's `update` runs on every set, the same value included, and can't see the value it replaces
      (measured).
    - **Fix:** the reset moves to the property's `set_transform`, which Blender gives the stored value on every set, so
      the options reset only when the format changes; `is_property_set` and `property_unset` still work, which a
      `get`/`set` pair would have broken (measured).
    - **Also covered:** the plugin has no other `update` or setter.
- [x] **BAK-42 · If Result Exists' Replace says it overwrites the earlier files, but leaves those of another format, and no test puts a JPEG in the way of Stop** · `plugin/kve_automation/jobs/collection_bake/settings.py:136`, `plugin/kve_automation/jobs/collection_bake/README.md:80, 111`, `plugin/kve_automation/jobs/collection_bake/files.py:59` · confirmed · found 2026-12-08 by two reviewers (Sonnet)
  - **Defect.** Replace is "Delete the previous result, overwrite its files and bake again". A bake in the other format
    writes `.jpg` where `.png` was, and the `.png` stays, as only the result's data is deleted. The only test of Stop
    over an existing file uses PNG.
  - **Scenario.** Colour maps baked as PNG, then as JPEG with Replace: the folder holds `Hero_baked_BaseColor.png` and
    `.jpg`, and a game's import sees two of one name. Or `check_files` looks at `.png` for every map, and a JPEG bake in
    Stop overwrites another .blend's `.jpg`, with every test passing.
  - **Fix.** The description and the README say an earlier bake's files in another format stay, to delete by hand; a
    test of Stop over an existing `.jpg`, and one of what Replace leaves when the format changes.
  - **Resolution: done** (2026-12-08).
    - **Test:** `test_stop_does_not_overwrite_a_jpeg_of_another_blend` and
      `test_replace_leaves_the_files_of_an_earlier_bake_in_another_format` passed at once, as the code already did what
      the docs now say; the first failed with `check_files` looking only for `.png`.
    - **Cause:** Replace's description said it overwrites its files, and Stop was tested over a PNG only.
    - **Fix:** Replace's description, README.md's row and a Good to know bullet say a file of an earlier bake in another
      format stays, to delete by hand, as it may be someone else's.
    - **Also covered:** `check_files`' message names files of the same names, and stays true.
- [x] **BAK-43 · A .blend never saved stores its colour maps as PNG while the report warns that they are JPEG** · `plugin/kve_automation/jobs/collection_bake/files.py:92-124`, `plugin/kve_automation/jobs/collection_bake/bake.py:126` · measured · found 2026-12-08 by a reviewer (Sonnet)
  - **Defect.** `save_images` sets each image's format and quality only when it saves to disk; otherwise the images are
    packed as Blender made them. `warn_of_jpeg_blocks` runs before, whatever is saved.
  - **Scenario.** Probe (Blender 5.3.0): a .blend never saved, Output Folder `//baked`, colour maps JPEG at 256 px: the
    Base Color image packed as PNG (`89 50 4e 47`), and the report warned "Colour Maps are JPEG, and the bake's padding
    is 4 px..." beside "The .blend was never saved...".
  - **Fix.** The colour maps are packed in their format when nothing is saved, or the JPEG warning comes only when a
    JPEG is written, with a test.
  - **Resolution: done** (2026-12-08).
    - **Test:** `test_blend_that_was_never_saved` bakes the colour maps as JPEG: the packed Base Color is a PNG, "never
      saved" is warned, and no warning names JPEG. It failed with the JPEG warning.
    - **Cause:** the warning came whatever was saved; and Blender packs an 8-bit image it made as PNG whatever its
      `file_format` (measured), so packing as JPEG would need a temporary file.
    - **Fix:** the JPEG warning comes only when the bake saves to disk; its docstring and README.md say why.
    - **Also covered:** a failed save still warns, as its colour maps may be packed from the JPEGs written.
  - Questioned by BAK-53 (2026-12-08).
- [x] **BAK-44 · `Settings` types the formats of data and normal maps `FileFormat`, where each is only PNG** · `plugin/kve_automation/jobs/collection_bake/settings.py:487-489` · confirmed · found 2026-12-08 by a reviewer (Sonnet)
  - **Defect.** The properties are `Literal["PNG"]`, a dropdown of one value, and `Settings` widens them to PNG or JPEG.
  - **Scenario.** A test or a change that gives data maps JPEG passes mypy.
  - **Fix.** `Literal["PNG"]` for both on `Settings` (`.claude/rules/python.md`, Typing).
  - **Resolution: done** (2026-12-08).
    - **Test:** mypy: a scratch file giving data and normal maps JPEG passed before, and failed after with
      `[assignment]`.
    - **Fix:** `Literal["PNG"]` for both on `Settings`, and on the `FileFormats` Protocol, which had the same widening.
    - **Also covered:** no other field of `Settings` is wider than its property.
- [x] **BAK-45 · The JPEG warning, with Auto Bake Padding, sends the person to a larger Texture Size only** · `plugin/kve_automation/jobs/collection_bake/files.py:74-78` · confirmed · found 2026-12-08 by a reviewer (Sonnet)
  - **Defect.** "Use PNG, or a larger Texture Size, as Auto Bake Padding grows with it." Auto's padding is UV Padding
    times Texture Size, so a larger UV Padding fixes it too.
  - **Scenario.** At 4096 px with a UV Padding of 0.002, the warning sends the person to 8192 px, four times the bake
    and the files, where a UV Padding of 0.004 would do.
  - **Fix.** The message names a larger UV Padding too.
  - **Resolution: done** (2026-12-08).
    - **Test:** `test_colour_maps_as_jpeg_warn_when_the_padding_is_under_16_px` expects "PNG, or a larger Texture Size
      or UV Padding". It failed before the fix.
    - **Fix:** with Auto, the warning names a larger Texture Size or UV Padding, as Auto Bake Padding grows with both;
      README.md says the same.
    - **Also covered:** no other message advises a larger texture alone.
- [x] **BAK-46 · No test bakes colour maps at 16 bit through their own Bit Depth, and two comments are garbled** · `plugin/kve_automation/jobs/collection_bake/tests/test_collection_bake.py:871-874`, `plugin/kve_automation/jobs/collection_bake/settings.py:374-375` · confirmed · found 2026-12-08 by a reviewer (Sonnet)
  - **Defect.** Colour maps reach 16 bit in the tests only through a row of Bit Depth per Map, as the test of each
    kind's bit depth sets `color_bit_depth` to 8. "Base Color's row of Bit Depth per Map applies to Roughness's only"
    and "In Blender 5.3, which a test reads them from" say other than they mean.
  - **Scenario.** `bit_depth` ignores `color_bit_depth`, and every test passes; a reader of the comment thinks Base
    Color's row applies to Roughness.
  - **Fix.** A test with colour maps at 16 bit and a Base Color row at 8, which also shows a row can lower a kind; the
    two comments say what they mean.
  - **Resolution: done** (2026-12-08).
    - **Test:** `test_the_bit_depth_of_each_kind_of_map_and_its_exceptions` sets colour maps at 16 bit through their own
      Bit Depth, with rows lowering Emission to 8 and raising Roughness to 16. It passed at once, as the code was right,
      and failed with `bit_depth` ignoring `color_bit_depth`.
    - **Fix:** the test, and the garbled comments of the test, `COLOR_MAPS` and `MAPS` say what they mean.
    - **Decided by the developer:** the lowered row is Emission's, not Base Color's, so that a 16-bit colour map with a
      colour stays to check.
  - Questioned by BAK-48 (2026-12-08).
- [x] **PLG-18 · The recording layout's comment says a child of a disabled layout starts disabled, which was measured only for `active`** · `plugin/tests/plugin_test_case.py:116-123` · confirmed · found 2026-12-08 by a reviewer (Sonnet)
  - **Defect.** "A child layout starts as its parent... and so for a disabled one": the measurement cited, in a window
    of Blender 5.3.0, was of `active`. No panel draws a child in a disabled layout, and no test reads it.
  - **Scenario.** Someone relies on the recording layout for a disabled parent's child, which Blender may draw
    otherwise.
  - **Fix.** The comment says only what was measured, or the measurement is made.
  - **Resolution: done** (2026-12-08).
    - **Test:** none: a comment.
    - **Fix:** the comment says a child layout starts active as its parent, which was seen in a window, and enabled the
      same way, which nothing measured, as no panel draws in a disabled layout.
- [x] **BAK-47 · A JPEG Quality of 1 to 9 is written at quality 90** · `plugin/kve_automation/jobs/collection_bake/settings.py` (`color_quality`) · measured · found 2026-12-08 by the developer (Opus)
  - **Defect.** JPEG Quality took 1 to 100, and Blender 5.3.0's `Image.save` writes a quality of 1 to 9 at 90.
  - **Scenario.** Measured at every quality from 1 to 100: a bake at JPEG Quality 5 wrote a JPEG of quality 90, with no
    word.
  - **Fix.** JPEG Quality's minimum is 10.
  - **Resolution: done** (2026-12-08).
    - **Test:** `test_a_jpeg_is_saved_at_its_quality_with_its_colours_in_blocks_of_16_px` failed with a quality of 5
      written as 90.
    - **Fix:** `min=10` on JPEG Quality, with the measurement in a comment.
- [x] **PLG-19 · The zip test leaves out a job's pictures but not the plugin's own, which the manifest's comment names too** · `plugin/tests/test_kve_automation.py:138-148`, `plugin/kve_automation/blender_manifest.toml:33` · confirmed · found 2026-12-08 by a reviewer (Sonnet)
  - **Defect.** The comment says the zip leaves out "the READMEs and the pictures they show, of the plugin and of its
    jobs"; the test's list has `jobs/collection_bake/pictures/x.png` only.
  - **Scenario.** A pattern that leaves out a job's pictures and keeps the plugin's own passes the test.
  - **Fix.** A picture at the plugin's top in the test's list.
  - **Resolution: done** (2026-12-08). Trivial, so the lead fixed it.
    - **Test:** the zip test, with `pictures/x.png` added, passes (`run_tests.py -- build_script`, OK).
    - **Fix:** the line in the test's list of files the zip leaves out.
- [x] **TST-155 · The docs test of the pictures is named for showing them, and counts a plain link** · `tests/test_docs.py:466-476` · confirmed · found 2026-12-08 by a reviewer (Sonnet)
  - **Defect.** `test_the_readme_and_each_jobs_readme_show_every_picture_beside_them` takes every link target, a plain
    link as well as an image.
  - **Scenario.** `[the panel](pictures/panel.png)` passes, though no picture shows.
  - **Fix.** The name says what it checks. A claim narrowed.
  - **Resolution: done** (2026-12-08). Trivial, so the lead fixed it.
    - **Test:** the docs tests pass.
    - **Fix:** `test_the_readme_and_each_jobs_readme_link_every_picture_beside_them`.
- [x] **BAK-48 · No test bakes data maps at 16 bit through their own Bit Depth · follows BAK-46, generation 2** · `plugin/kve_automation/jobs/collection_bake/tests/test_collection_bake.py:875-895` · confirmed · found 2026-12-08 by a reviewer (Opus)
  - **Defect.** Data maps are at 8 bit in every test, but through a row of Bit Depth per Map; `data_bit_depth` is set to
    16 nowhere. BAK-46 closed the same gap for colour maps.
  - **Scenario.** `bit_depth` stops reading `data_bit_depth`, and a person who sets Data Maps to 16 gets 8-bit
    Roughness, with every test passing.
  - **Fix.** The test of each kind's bit depth sets data maps at 16 through their own Bit Depth, keeping a row that
    lowers and one that raises.
  - **Resolution: done** (2026-12-08).
    - **Test:** the test of each kind's bit depth bakes a second time, data maps at 16 through their own Bit Depth, with
      rows raising and lowering both colour and data maps. It passed at once, as the finding was a missing test, and
      failed with `bit_depth` reading 8 for data maps.
    - **Fix:** the test.
- [x] **BAK-49 · A table's rows are read untyped in the panel and the table's operator** · `plugin/kve_automation/jobs/collection_bake/panel.py:174`, `plugin/kve_automation/jobs/collection_bake/operators.py:112, 129` · confirmed · found 2026-12-08 by a reviewer (Opus)
  - **Defect.** `enumerate(getattr(group, name))` gives an implicit `Any`, and the operator types its rows as the base
    `PropertyGroup` with a `cast` after, which says no more.
  - **Scenario.** A misspelt attribute of a row passes mypy and fails only when the panel draws.
  - **Fix.** The rows' true types, a union of the row classes, or one typed accessor beside `ticked`
    (`.claude/rules/python.md`, Typing).
  - **Resolution: done** (2026-12-08).
    - **Test:** mypy: a misspelt attribute of a row passed before, and is refused after.
    - **Fix:** `SettingRow`, the union of the row classes, and `rows_of` in `settings.py`, used by the panel and the
      table's operator, which narrows with `isinstance` instead of a `cast`; `ticked` reads its two lists by name.
    - **Also covered:** the tests' helpers use `rows_of`.
  - Questioned by BAK-54 (2026-12-08).
- [x] **BAK-50 · The popup's stand-in in a test types its icon `str` · follows BAK-37, generation 2** · `plugin/kve_automation/jobs/collection_bake/tests/test_collection_bake.py:1847, 1850` · confirmed · found 2026-12-08 by a reviewer (Opus)
  - **Defect.** `popup_menu(draw, *, title: str, icon: str)` and its list, where `show_message` passes `icon="ERROR"`;
    BAK-37's Also covered says no other icon of the tests is typed `str`.
  - **Scenario.** A misspelt icon in that test passes mypy.
  - **Fix.** `IconItems`, imported under `TYPE_CHECKING`.
  - **Resolution: done** (2026-12-08).
    - **Test:** mypy: a misspelt icon passed before, and is refused after.
    - **Fix:** the popup's stand-in types its icon `IconItems`.
    - **Also covered:** no other icon is typed `str`.
- [x] **BAK-51 · A test's name and a comment of the plugin still say a file opened starts without the window manager's data · follows BAK-38, generation 2** · `plugin/kve_automation/jobs/collection_bake/tests/test_collection_bake.py:1921`, `plugin/kve_automation/__init__.py:31-34` · confirmed · found 2026-12-08 by a reviewer (Opus)
  - **Defect.** `test_opening_a_file_starts_without_a_report_as_the_blend_doesnt_save_it`, and the comment on `CHOSEN`:
    "a file opened ... shows the first job again". BAK-38 measured that a file opened with Load UI off keeps the window
    manager, its report and so its chosen job.
  - **Scenario.** A reader believes the report and the job never outlive an open.
  - **Fix.** Both say a file opened with Load UI on. A claim narrowed.
  - **Resolution: done** (2026-12-08).
    - **Test:** none: a name and a comment narrowed. The renamed test opens with `load_ui=True`, and passes.
    - **Fix:** `test_opening_a_file_with_load_ui_on_starts_without_a_report`, and the comment on `CHOSEN`: "a file
      opened with Load UI on ... shows the first job again".
- [x] **BAK-52 · The test that no message names a setting as the script did no longer looks for three of the script's names** · `plugin/kve_automation/jobs/collection_bake/tests/test_collection_bake.py:1369-1381` · confirmed · found 2026-12-08 by a reviewer (Opus)
  - **Defect.** It takes the names from `TODAY`, which step 7 rid of `file_format` and `bit_depth`; `SOURCE_COLLECTION`
    was never in it. `FILE_FORMAT`, `BIT_DEPTH` and `SOURCE_COLLECTION` are no longer looked for.
  - **Scenario.** A message naming `FILE_FORMAT` as the script did passes the test. None does today.
  - **Fix.** The test looks for the old script's names, or its name says the current settings.
  - **Resolution: done** (2026-12-08).
    - **Test:** the test looks for the old script's names too; a module holding "Set FILE_FORMAT, BIT_DEPTH or
      SOURCE_COLLECTION" passed the old test and fails the new one.
    - **Fix:** `SOURCE_COLLECTION`, `FILE_FORMAT` and `BIT_DEPTH` added to the names looked for.
- [x] **BAK-53 · The job's README and a docstring say a .blend never saved gets no JPEG warning, which holds only with an Output Folder starting with `//` · follows BAK-43, generation 2** · `plugin/kve_automation/jobs/collection_bake/README.md:118-119`, `plugin/kve_automation/jobs/collection_bake/files.py:70-72` · confirmed · found 2026-12-08 by a reviewer (Opus)
  - **Defect.** The warning is off when nothing saves to disk, `saves_to_disk()` being false only for a .blend never
    saved and an Output Folder starting with `//`.
  - **Scenario.** In a .blend never saved, an absolute Output Folder: the JPEGs are written and warned of, as the README
    says they aren't.
  - **Fix.** Both sentences name the Output Folder starting with `//`.
  - **Resolution: done** (2026-12-08). Docs alone, so the lead fixed it.
    - **Test:** none: two sentences narrowed. The docs and lint tests pass.
    - **Fix:** "A `.blend` never saved, with an Output Folder that starts with `//`, saves no file and stores its colour
      maps inside it as PNG", and the docstring the same.
- [x] **PLG-20 · The warnings' list's `draw_item` types `data` and `active_data` as `object`** · `plugin/kve_automation/shared/report.py:78, 81` · confirmed · found 2026-12-08 by a reviewer (Opus)
  - **Defect.** Both are always the report, `KVE_PG_report`, or None, and the stubs accept the narrower type, as for
    `item`.
  - **Scenario.** A use of either later goes unchecked.
  - **Fix.** `KVE_PG_report | None` for both (`.claude/rules/python.md`, Typing).
  - **Resolution: done** (2026-12-08).
    - **Test:** mypy.
    - **Fix:** `KVE_PG_report | None` for `data` and `active_data`.
    - **Also covered:** the plugin's only `draw_item`.
  - Questioned by PLG-23 (2026-12-08).
- [x] **TST-158 · The upload's message says `gh release view` found no release whenever it failed · follows TST-152, generation 2** · `scripts/build_plugin.py:145-152` · confirmed · found 2026-12-08 by a reviewer (Opus)
  - **Defect.** "`gh release view` found no release latest", whatever made `view` fail; only `create`'s words are shown.
  - **Scenario.** `gh` isn't logged in: `view` fails, then `create`, and the message states a missing release and a
    possible draft, neither of which it knows.
  - **Fix.** The message says `view` failed, with its words, or the script tells a missing release from another failure.
  - **Resolution: done** (2026-12-08).
    - **Test:** the stop test's case of a `view` that fails otherwise failed "DID NOT RAISE"; it passes, with the
      message and only the `view` call.
    - **Cause:** every failure of `view` was read as a missing release.
    - **Fix:** `_release_found` tells `gh`'s own "release not found" (`ErrReleaseNotFound` in `gh`'s source) from any
      other failure, which stops: "`gh release view` failed, and the upload changed nothing on GitHub. gh said: ...".
    - **Also covered:** the message after a failed `create` says the release wasn't found only when `view` said so.
  - Note (2026-12-08): its stop test checks the message and that no `release delete` or `release create` ran, but
    not that `gh api` didn't run, as the resolution's "only the `view` call" says. At generation 3, no check is
    added (the forty-seventh round's log).
- [x] **TST-159 · Parsed JSON and TOML go on as an implicit `Any` in the build script's tests and the plugin's** · `tests/test_build_plugin.py:54-59`, `plugin/tests/test_kve_automation.py:129, 166` · confirmed · found 2026-12-08 by a reviewer (Opus)
  - **Defect.** `json.loads` and `tomllib.load` give `Any`, which the tests pass on as typed lists and dicts.
  - **Scenario.** A wrong key or shape of the fake `gh`'s log or the manifest passes mypy.
  - **Fix.** `object`, narrowed with `isinstance` (`.claude/rules/python.md`, Typing, 6).
  - **Resolution: done** (2026-12-08).
    - **Test:** mypy: a wrong key of the fake `gh`'s log and of the manifest passed before, and is refused after.
    - **Fix:** the fake `gh`'s log narrowed to `list[str]` through `_strings`, and the manifest read as `dict[str,
      object]`, its permissions narrowed with `isinstance`.
    - **Also covered:** every other `json.loads` and `tomllib.load` is already narrowed.
- [x] **TST-160 · The test of README.md's list of jobs is weaker than `main`'s: a job without a README passes** · `tests/test_docs.py:454-476` · confirmed · found 2026-12-08 by a reviewer (Opus)
  - **Defect.** `main`'s test took the scripts from their code. `test_the_readme_lists_every_job_with_a_readme` and the
    pictures' test take only the jobs that have a README, so a job with none, no row and no picture passes, while Adding
    a job asks all three. The fake jobs have no README.
  - **Scenario.** A new job comes without a README, and every test passes.
  - **Fix.** The tests take the jobs from `plugin/kve_automation/jobs/*/__init__.py`, once the fake jobs go.
  - **Resolution: done** (2026-12-08).
    - **Test:** the tests of README.md's list of jobs and of the pictures take every job from
      `plugin/kve_automation/jobs/*/__init__.py`; they failed on the fake jobs, which had no README, and pass now.
    - **Fix:** `_jobs`, and the fake jobs gone from the plugin at the user's word (2026-12-08), the tests of the
      dropdown simulating three jobs in two groups in a copy of the plugin; PLG-8's and PLG-15's mutations still fail
      them.
  - Questioned by PLG-21 (2026-12-08).
- [x] **TST-161 · A pin test's name says Adding a job restates no rule, and it checks two phrases · follows TST-151, AGT-129, generation 2** · `tests/test_docs.py:197-220` · confirmed · found 2026-12-08 by a reviewer (Opus)
  - **Defect.** `test_adding_a_job_names_the_places_listed_here_and_restates_no_rule` checks "properties on the Scene"
    and "more than one job".
  - **Scenario.** Another rule restated passes it.
  - **Fix.** Its name says the two rules it checks. A claim narrowed.
  - **Resolution: done** (2026-12-08).
    - **Test:** none: a name narrowed.
    - **Fix:**
      `test_adding_a_job_names_the_places_listed_here_and_restates_neither_where_settings_go_nor_what_jobs_share`.
- [x] **TST-162 · ROADMAP.md's item 4 reads Example 9's measured gap as an error** · `ROADMAP.md:76` · confirmed · found 2026-12-08 by a reviewer (Opus)
  - **Defect.** "a shirt was 0.045 off at half a key": the plan measured the shirt's gap to the body, 0.050 at rest and
    0.045 at half a key, so the shirt kept it within about 0.005; no loose clothing was measured.
  - **Scenario.** The user weighs a warning against an error the measurement doesn't show.
  - **Fix.** The bullet says the shirt kept its gap, and that loose clothing isn't measured.
  - **Resolution: done** (2026-12-08). Docs alone, so the lead fixed it.
    - **Test:** none: a sentence. The docs tests pass.
    - **Fix:** "may follow the body less exactly, which nothing measured: Example 9's shirt kept its gap to the body
      within about 0.005, 0.050 at rest and 0.045 at half a key".
- [x] **TST-163 · ROADMAP.md and the shape key plan say a Subdivision gives up to 8 bones, and Smooth raises a vertex's count** · `ROADMAP.md:84, 103`, `PLAN_SHAPE_KEYS_AND_MODIFIERS.md:135` · measured · found 2026-12-08 by a reviewer (Opus)
  - **Defect.** "up to 8 bones from two vertices of 4" and "Subdivision, Smooth and Data Transfer can raise a vertex's
    count".
  - **Scenario.** Probe (Blender 5.3.0): a quad whose 4 corners each hold 4 bones of their own, subdivided at level 1,
    in Catmull-Clark or Simple: the centre vertex holds 16 groups, the edges' middles 8; Smooth, factor 1 and 10
    repeats, changed no weight.
  - **Fix.** The sentences say what was measured.
  - **Resolution: done** (2026-12-08). Docs alone, so the lead fixed it.
    - **Test:** none: three sentences. The docs tests pass.
    - **Fix:** a Subdivision gives a new vertex the bones of the vertices it comes from, up to 8 at an edge's middle and
      16 at a quad's centre, from corners of 4; Smooth changes no weight; both with the measurement's date.
- [x] **TST-164 · The shape key plan cites line numbers of `collection_bake.py`, which the branch removed · follows TST-145, generation 2** · `PLAN_SHAPE_KEYS_AND_MODIFIERS.md:101-124` · confirmed · found 2026-12-08 by a reviewer (Opus)
  - **Defect.** `(:1049-1056, attach)`, `(:1053 against :1061)`, `(:1394-1403)`, `(:1128-1138)` and "The setting's
    comment". TST-145 fixed two other stale names of the file.
  - **Scenario.** The shape key branch takes this file as its plan and can't find the code it cites.
  - **Fix.** Each names the module and the function.
  - **Resolution: done** (2026-12-08). Docs alone, so the lead fixed it.
    - **Test:** none: pointers. The docs tests pass.
    - **Fix:** `clone_object` in `clone_objects.py`, `attach` in `result.py`, `make_baked_uvs` in `uvs.py`,
      `prepare_clone` in `clone_objects.py`, and Apply Modifiers' description.
- [x] **TST-165 · The shape key plan still says the bake makes the clothes' keys, which the job Copy shape keys does since** · `PLAN_SHAPE_KEYS_AND_MODIFIERS.md:19-21, 305-322` · confirmed · found 2026-12-08 by a reviewer (Opus)
  - **Defect.** "So the script makes the keys of the other meshes: the proposal ... is this branch's work", and the
    proposal's list to decide still places the work in the bake. The next bullet, of 2026-12-07, gives it to the job
    Copy shape keys.
  - **Scenario.** The shape key branch builds the keys into Collection Bake, which ROADMAP.md's item 4 owns.
  - **Fix.** The consequence follows the decision of 2026-12-07, and the proposal's list is that job's. The user's
    quotes stay.
  - **Resolution: done** (2026-12-08). Docs alone, so the lead fixed it.
    - **Test:** none: two sentences. The docs tests pass.
    - **Fix:** "So the other meshes get the main mesh's keys. Who makes them changed on 2026-12-07: the next bullet, a
      job of its own"; the proposal's list is for that job to decide when it starts (ROADMAP.md, item 4).
- [x] **AGT-131 · The `blender-check` skill's count of tests is stale** · `.claude/skills/blender-check/SKILL.md:63` · confirmed · found 2026-12-08 by a reviewer (Opus)
  - **Defect.** "144 tests (counted 2026-12-08)": step 8 added 4, and the Blender suite holds 148.
  - **Scenario.** The final check's runner reads 148 against 144 and looks for a mismatch that isn't one.
  - **Fix.** 148.
  - **Resolution: done** (2026-12-08). Docs alone, so the lead fixed it.
    - **Test:** none: a figure. The docs tests pass.
    - **Fix:** "148 tests (counted 2026-12-08)".
- [x] **PLG-21 · No test of the dropdown puts a job of no group after a group, so a group's submenu drawn after every such job passes · follows TST-160, generation 2** · `plugin/tests/test_kve_automation.py:29, 178-186`, `plugin/tests/plugin_test_case.py:246-259` · confirmed · found 2026-12-08 by a reviewer (Opus)
  - **Defect.** `draw_jobs`'s docstring says each group's submenu shows "at the place of the group's first job". Since
    the fake jobs went, `add_jobs` adds its lines after Collection Bake's, and in every test each job of no group comes
    before every group. Also, `add_jobs`'s docstring says README.md's Adding a job puts the line "at the end of
    `JOBS`", which its step 3 doesn't say.
  - **Scenario.** `draw_jobs` rewritten as two loops, the jobs of no group first, then each group's submenu: every
    test of the dropdown passes. A second real job of no group, listed after a group, then shows above it.
  - **Fix.** A job of no group between a group's jobs in `GROUPED_JOBS`, with the dropdown expected; `add_jobs`'s
    docstring without the claim.
  - **Resolution: done** (2026-12-08).
    - **Test:** `DropdownTest.test_the_dropdown_shows_each_groups_submenu_with_its_jobs_at_the_place_of_its_first_job`.
      On a two-loop `draw_jobs`, in a copy in the scratchpad, the old tests passed, 7 tests OK, and the new one fails:
      "First differing element 1", Job D before Group A. It passes on the real code.
    - **Fix:** `GROUPED_JOBS` holds Job D, of no group, between Group A's jobs, and the expected dropdown has Job D
      between Group A's submenu and Group B's; `add_jobs` takes `str | None` for a group; its docstring says the new
      lines go after the lines already in `JOBS`, in the order given. `draw_jobs` is unchanged.
    - **Also covered:** a submenu drawn at its group's last job fails the new test too; the other tests of the dropdown
      pass on the new data.
- [x] **BAK-54 · A test helper still reads a table's rows as the base `PropertyGroup` · follows BAK-49, generation 2** · `plugin/kve_automation/jobs/collection_bake/tests/bake_test_case.py:195-203` · confirmed · found 2026-12-08 by a reviewer (Opus)
  - **Defect.** `set_property(group: PropertyGroup, ...)` and `rows: bpy_prop_collection_idprop[PropertyGroup]`, where
    BAK-49's Also covered says the tests' helpers use `rows_of`. Its only caller passes the job's properties.
  - **Scenario.** A misspelt attribute of a row added to the helper passes mypy.
  - **Fix.** `group` typed as the job's `KVE_PG_collection_bake`, the rows as `SettingRow`'s.
  - **Resolution: done** (2026-12-08).
    - **Test:** a change of types: mypy, and 13 Blender tests that go through `set_settings`, among them
      `test_never_bake_and_always_bake` and `test_detail_boost`, pass before and after.
    - **Fix:** `set_property(group: "KVE_PG_collection_bake", ...)` with
      `rows: bpy_prop_collection_idprop[SettingRow]`, as `rows_of` types them; `rows_of` itself would make the helper
      take the job's module, loaded per test.
    - **Also covered:** no other helper of the tests types the job's properties or rows as the base class.
- [x] **TST-166 · The upload's stop says GitHub would make the release at another commit, when the tag may be at the same one · follows TST-156, generation 3** · `scripts/build_plugin.py:126-130` · confirmed · found 2026-12-08 by a reviewer (Opus)
  - **Defect.** "it would make the new release at the tag's commit instead of <commit>": false when the tag `latest`
    points at the commit being uploaded.
  - **Scenario.** The release deleted on GitHub's site, its tag left at X, and X uploaded again: the stop says the
    release would land elsewhere. Stopping is still safe.
  - **Fix.** At generation 3, the claim narrowed only, with no check added: "which may not be <commit>".
  - **Resolution: done** (2026-12-08).
    - **Test:** the stop case of
      `tests/test_build_plugin.py::test_the_upload_stops_before_any_change_when_gh_fails_or_the_tag_is_left_without_its_release`
      failed on the old message and passes after.
    - **Fix:** the stop message and `_release_found`'s docstring say "at the tag's commit, which may not be
      <commit>".
- [x] **AGT-132 · The rule on the pictures says every README picture shows the dropdown closed, which a render can't, and the user didn't ask** · `.claude/rules/docs.md:20-21`, `tests/test_agents.py:912` · confirmed · found 2026-12-08 by a reviewer (Opus)
  - **Defect.** "A README's pictures show the plugin's dropdown of jobs closed.", false of Collection Bake's
    `before_and_after.png`, a render with no sidebar. The user said: "we dont need to show the top menu open in any
    README for any job".
  - **Scenario.** An agent writing a new job's README puts the sidebar in every picture.
  - **Fix.** "No README's picture shows the plugin's dropdown of jobs open.", and its pin.
  - **Resolution: done** (2026-12-08).
    - **Test:** `tests/test_agents.py::test_a_change_of_what_a_jobs_pictures_show_retakes_them_and_no_picture_shows_the_dropdown_open`
      failed on the old sentence and passes after.
    - **Fix:** the new sentence; the next one says "How to take the pictures", as "them" could be read as the jobs.
- [x] **BAK-57 · Reset to Default on a row's map dropdown makes the row Base Color, whatever the dropdown offers** · `plugin/kve_automation/jobs/collection_bake/settings.py:38-55` · confirmed · found 2026-12-08 by a reviewer (Sonnet)
  - **Defect.** `set_row_map(row, number)` writes `MAPS[number]` without checking that the dropdown offered it. Blender's
    Reset to Default Value, from the right-click menu or Backspace over the button, calls it with the enum's default, 0,
    unchecked: Blender 5.3.1's `RNA_property_reset`, `RNA_property_enum_get_default` and `bpy_prop_enum_set_fn`, and
    the User Interface keymap's Backspace, read by an analyst.
  - **Scenario.** Backspace over a Roughness row of Texture Names whose ending is `Rough`: the row becomes a second Base
    Color row, and Base Color's files end with `Rough`. In Bit Depth per Map, the row becomes Base Color, and the bake
    stops.
  - **Fix.** `set_row_map` ignores a map that the row's dropdown doesn't offer.
  - **Resolution: done** (2026-12-08).
    - **Test:** `test_resetting_a_rows_map_to_its_default_leaves_the_row_as_it_was` calls the dropdown's setter with 0,
      as Reset to Default does: it failed with `('Base Color', 'Rough') != ('Roughness', 'Rough')`, and passes.
    - **Fix:** `set_row_map` leaves the row as it is when its dropdown doesn't offer the map, another row's included.
    - **Also covered:** the rows of both tables, through the one setter.
- [x] **BAK-58 · A table's Add opens an empty menu once the table has every map** · `plugin/kve_automation/jobs/collection_bake/panel.py:216` · confirmed · found 2026-12-08 by a reviewer (Sonnet)
  - **Defect.** `column.menu(ADD_MENU + name, text="Add", icon="ADD")` is drawn whatever `lacked()` returns.
  - **Scenario.** Texture Names with all 31 maps: Add opens a popup with nothing in it.
  - **Fix.** Add drawn disabled when the table lacks no map, as an option that doesn't apply shows (step 7).
  - **Resolution: done** (2026-12-08).
    - **Test:** `test_add_is_disabled_once_its_table_has_every_map_it_takes` failed with both Adds enabled, and passes.
    - **Fix:** `draw_table` draws Add in a row disabled when `lacked()` is empty.
- [x] **BAK-59 · The Add of Texture Names and Bit Depth per Map no longer explains its setting** · `plugin/kve_automation/jobs/collection_bake/panel.py:152-168, 216`, `plugin/kve_automation/jobs/collection_bake/tests/test_collection_bake.py:1764-1786` · confirmed · found 2026-12-08 by two reviewers (Sonnet)
  - **Defect.** The button is now the menu's, whose tooltip is its docstring, "Add a row for a map that the table
    lacks. Type to search the maps", without the setting's description. The README says each setting's tooltip, for a
    table that of its buttons, explains it. `test_the_buttons_of_a_list_or_a_table_explain_its_setting` reads the
    operator's description, not what the panel draws for these two.
  - **Scenario.** Bit Depth per Map, empty by default, shows only Add: hovering it says nothing of the setting.
  - **Fix.** Each Add menu's `bl_description` with the setting's label and description, and the test on the drawn menu.
  - **Resolution: done** (2026-12-08).
    - **Test:** `test_the_buttons_of_a_list_or_a_table_explain_its_setting` reads the two Add menus the panel draws: it
      failed with no `bl_description`, and passes.
    - **Fix:** each Add menu's `bl_description` is its action, then the table's label and description, from
      `MAP_TABLE_TEXTS` in `settings.py`, which the properties take too: a PropertyGroup's labels are unknown before it
      is registered, and the menus are made at import (measured in Blender 5.3.0).
  - Questioned by BAK-66 (2026-12-08).
- [x] **BAK-60 · In a .blend never saved, the 16-bit maps are stored inside it as EXR, where the README says PNG** · `plugin/kve_automation/jobs/collection_bake/files.py:131-137`, `plugin/kve_automation/jobs/collection_bake/README.md` · measured · found 2026-12-08 by a reviewer (Sonnet)
  - **Defect.** `image.pack()` on a float image, which a 16-bit map is, packs it as EXR, and the image's format becomes
    `OPEN_EXR`. Normal maps are 16 bit by default, and only 8 bit was tested on this path.
  - **Scenario.** Measured in Blender 5.3.0: a never-saved .blend, Output Folder `//baked`, Normal at 16 bit: both
    images packed with the EXR signature, `file_format` `OPEN_EXR`, unpacked as `..._Normal_GL.exr` and `_DX.exr`;
    the green exact. At 8 bit, PNGs of 8 bit.
  - **Fix.** Say it in the README, and in the warning if it names PNG, with a test at 16 bit of what is stored.
  - **Resolution: done** (2026-12-08).
    - **Test:** `test_a_blend_never_saved_stores_its_8_bit_maps_as_png_and_its_16_bit_maps_as_exr` checks Base Color,
      `Normal_GL` and `Normal_DX` packed as PNG at 8 bit and EXR at 16 bit. It passed before the fix, as the defect was
      the README's claim.
    - **Fix:** the README's sentence on a .blend never saved is a bullet of its own: each map is stored as PNG at 8 bit
      and as EXR at 16 bit, whatever its format, so colour maps are no JPEG and get no JPEG warning. The warning names
      no format, so it stays.
- [x] **BAK-61 · The descriptions of Texture Names say an ending ends the file name, which `_GL` and `_DX` follow for normal maps** · `plugin/kve_automation/jobs/collection_bake/settings.py:74, 309-310` · confirmed · found 2026-12-08 by a reviewer (Sonnet)
  - **Defect.** "The end of the file name of the map's texture", and "The end of each texture's file name, by map".
  - **Scenario.** Someone types `Norm` for Normal and looks for `..._Norm.png`; the files are `_Norm_GL` and `_Norm_DX`.
  - **Fix.** Both descriptions say that a normal map's two files end with `_GL` and `_DX` after it.
  - **Resolution: done** (2026-12-08).
    - **Test:** `test_coat_normal_is_saved_twice_too` checks both descriptions: it failed on the missing sentence, and
      passes.
    - **Fix:** "A normal map's two files end with _GL and _DX after it", in Texture Names' description and the row's
      Ending.
- [x] **BAK-62 · No test bakes with Pack into .blend on, so the `_DX` image's way through it is unguarded** · `plugin/kve_automation/jobs/collection_bake/files.py:133` · confirmed · found 2026-12-08 by a reviewer (Sonnet)
  - **Defect.** Every test sets `pack_into_blend` False; `save_images` packs `images`, the `_DX` one now included, only
    when the .blend is unsaved or the setting is on.
  - **Scenario.** A change that leaves `_DX` out of the packing passes every test.
  - **Fix.** A test that bakes a normal map in a saved .blend with the setting on, and checks both images packed.
  - **Resolution: done** (2026-12-08).
    - **Test:** `test_pack_into_blend_stores_both_normal_maps_inside_it` bakes in a saved .blend with the setting on,
      and checks Base Color, `Normal_GL` and `Normal_DX` packed. It passed before, as the code packs `_DX`; with `_DX`
      left out of the packing, it fails.
    - **Fix:** the test.
- [x] **BAK-63 · Three tests are weaker than their comments since the step's removals** · `plugin/kve_automation/jobs/collection_bake/tests/test_collection_bake.py:1503-1507` and the JPEG and Bit Depth per Map tests · confirmed · found 2026-12-08 by a reviewer (Sonnet)
  - **Defect.** `test_colour_maps_as_jpeg_at_their_quality_and_the_other_maps_as_png` lost the row asking 16 bit of a
    JPEG, so nothing shows that a JPEG is saved at 8 whatever is asked, as its docstring says;
    `test_bit_depth_per_map_offers_only_data_maps` says no colour row shows greyed out, but makes none;
    `test_no_text_of_the_job_names_a_setting_as_the_script_did` no longer searches `NORMAL_FORMAT`, which left `TODAY`,
    and still says three of the script's settings.
  - **Scenario.** `bit_depth`'s JPEG branch removed: every test passes.
  - **Fix.** `color_bit_depth="16"` in the JPEG test's bake; the comment narrowed; `NORMAL_FORMAT` added, and four.
  - **Resolution: done** (2026-12-08).
    - **Test:** the JPEG test bakes with `color_bit_depth="16"`, and fails with `bit_depth`'s JPEG branch removed;
      `NORMAL_FORMAT` is searched, and no text names it.
    - **Fix:** that bake; the comment of `test_bit_depth_per_map_offers_only_data_maps` says only what it shows; four of
      the script's settings.
  - Note (2026-12-08): the comment it narrowed says a row of Bit Depth per Map always applies, where a colour or
    normal row from an old .blend stops the bake. At generation 2, no check is added (the fiftieth round's log).
- [x] **BAK-64 · New test helpers take a wider type than they are given** · `plugin/kve_automation/jobs/collection_bake/tests/test_collection_bake.py:1671-1690` · confirmed · found 2026-12-08 by a reviewer (Sonnet)
  - **Defect.** `offered(self, data: object, ...)` always gets a row of a map table, and `add_menu`, `menu` and `add`
    take `TableName`, where only the two tables of maps have menus: Detail Boost would raise `StopIteration`.
  - **Scenario.** A call with Detail Boost passes mypy and fails at run time.
  - **Fix.** `MapRow` and `MapTable`, under `TYPE_CHECKING` (`.claude/rules/python.md`, Typing).
  - **Resolution: done** (2026-12-08).
    - **Test:** mypy.
    - **Fix:** `offered` takes a `MapRow`, and `add_menu`, `menu` and `add` a `MapTable`, under `TYPE_CHECKING`.
    - **Also covered:** mypy then found a too-wide argument in the untranslated test, which passes the two rows by
      name.
- [x] **TST-167 · ROADMAP.md's item 7 cites a step of the branch's plan, and states a measurement that nothing shows · follows TST-157, generation 2** · `ROADMAP.md:108` · confirmed · found 2026-12-08 by a reviewer (Sonnet)
  - **Defect.** "as chosen in step 7 of the plugin's branch, where each kind of map got its format": the plan goes with
    the branch, and step 7 gave no map EXR, the user's choice for the height map came later. The sentence "Measured
    2026-12-08 in Blender 5.3.0: `Image.save` writes an EXR at full float ..." has no test or code behind it.
  - **Scenario.** After the merge, a reader looks for step 7 and finds no plan, and takes EXR as offered already.
  - **Fix.** The user's choice of 2026-12-08 for the height map, without the step; the measurement said to be a probe's
    that item 7 measures again, or removed.
  - **Resolution: done** (2026-12-08). At generation 2, the fix narrows the claims.
    - **Test:** none: the wording of a ROADMAP.md item. The docs tests pass.
    - **Fix:** "the user's choice of 2026-12-08" for the EXR, without the step, and the measurement as "A probe of
      2026-12-08 in Blender 5.3.0, not kept, found that ...: item 7 measures it again".
- [x] **BAK-65 · Replace removes an earlier result's material once per slot, and raises when two slots hold it** · `plugin/kve_automation/jobs/collection_bake/result.py:25-37` · measured · found 2026-12-08 by the developer (Opus)
  - **Defect.** The old result's materials were taken from `mesh.materials` as a list, and removed one by one: a
    material in two slots was removed twice.
  - **Scenario.** A result whose mesh has its material in a second slot: Replace raises `ReferenceError: StructRNA of
    type Material has been removed` halfway, the old result half removed.
  - **Fix.** The materials as a set.
  - **Resolution: done** (2026-12-08).
    - **Test:** `test_replace_when_the_result_has_its_material_twice` failed with that `ReferenceError`, and passes.
    - **Fix:** the old result's materials are a set.
    - **Also covered:** `delete_temporary` in `names.py` removes each item once.
- [x] **BAK-66 · The texts of the tables of maps are typed as a dict of strings, where their keys are known · follows BAK-59, generation 2** · `plugin/kve_automation/jobs/collection_bake/settings.py:31-43` · confirmed · found 2026-12-08 by a reviewer (Sonnet)
  - **Defect.** `MAP_TABLE_TEXTS`, inferred as `dict[str, dict[str, str]]`: its keys are the two `MapTable`s, and each
    value has exactly `name` and `description`.
  - **Scenario.** A misspelt key read from it passes mypy.
  - **Fix.** A `TypedDict` of `name` and `description`, and `dict[MapTable, ...]` (`.claude/rules/python.md`, Typing).
  - **Resolution: done** (2026-12-08).
    - **Test:** mypy: a scratch probe with the repository's `mypy.ini` passed `MAP_TABLE_TEXTS["texture_name"]` and a
      `["label"]` before, and refuses both after; the nearest tests by name passed before and after.
    - **Fix:** `MapTableTexts(TypedDict)` of `name` and `description`, and `MAP_TABLE_TEXTS: dict["MapTable",
      MapTableTexts]`.
    - **Also covered:** the `**` into `CollectionProperty` passes mypy with it, outside `TYPE_CHECKING`'s `else:` in the
      probe; no other module-level dict of the plugin has values with known keys.
- [x] **BAK-67 · Nothing shows that Replace moves an open view of an old texture to the new one, `_DX` included · follows BAK-56, generation 2** · `plugin/kve_automation/jobs/collection_bake/result.py:41-44` · confirmed · found 2026-12-08 by a reviewer (Sonnet)
  - **Defect.** `image.user_remap(new)  # an open Image Editor now shows the new texture`, run on each stale image,
    `_GL` and `_DX` alike since BAK-56: no test has a user of the old images outside a material.
  - **Scenario.** A wrong match of `_DX`'s ending leaves an open Image Editor on a removed image, and every test passes.
  - **Fix.** A test where an Image Empty holds the old `_GL` and another the old `_DX`, each showing the new one after
    Replace.
  - **Resolution: done** (2026-12-08). A missing test.
    - **Test:** `test_replace_moves_an_image_empty_from_each_old_normal_map_to_the_new_one`: two Image Empties show the
      old `_GL` and `_DX`, and after Replace the new ones. It passes on the code; with the remap removed it fails with
      `[None, None]`, and with the match skipping `_DX` with `[GL, None]`.
    - **Fix:** the test. Blender 5.3.0 refuses `bpy.data.objects.new(name, image)`, so each empty is an empty with
      display type Image and its `data` set.
    - **Also covered:** a probe without a window: an area switched to the Image Editor shows the new image after
      `user_remap`, and None without it, as the comment says.
- [x] **BAK-68 · The tests' table of today's settings is typed `dict[str, object]`, where a union of its values' types is true** · `plugin/kve_automation/jobs/collection_bake/tests/test_collection_bake.py:1430` · confirmed · found 2026-12-08 by a reviewer (Opus)
  - **Defect.** `TODAY: dict[str, object]`: its values are bools, numbers, strings, lists of strings and dicts of
    strings, the types of the job's `Settings` fields. `.claude/rules/python.md`'s Typing takes a union before `object`.
  - **Scenario.** A later reader of a value of `TODAY` gets no help from mypy.
  - **Fix.** `dict[str, float | str | list[str] | dict[str, str]]`.
  - **Resolution: done** (2026-12-08).
    - **Test:** mypy, and the tests that read `TODAY`, before and after.
    - **Fix:** `TODAY: dict[str, float | str | list[str] | dict[str, str]]`.
    - **Also covered:** no other table of the tests is typed `dict[str, object]`.
- [x] **BAK-69 · Bake Padding takes a negative number, which the bake uses as 0 and the report states** · `plugin/kve_automation/jobs/collection_bake/settings.py:240-244` · measured · found 2026-12-08 by a reviewer (Opus)
  - **Defect.** `bake_padding_px` has no `min`, and `check_settings` doesn't check it, where the bake's `margin` has a
    minimum of 0.
  - **Scenario.** Measured in Blender 5.3.0: Auto Bake Padding off and Bake Padding -5: the bake finishes, its Base Color
    equals a bake at 0 to the pixel, and the Details line says "BAKED at 256 px, -5 px padding". The JPEG warning gets the
    negative margin too.
  - **Fix.** `min=0` on the property, as the bake's own margin has.
  - **Resolution: done** (2026-12-08).
    - **Test:** `test_bake_padding_in_pixels_with_auto_off` bakes at 7 and at -5: it failed with the report's
      `BAKED at 256 px, -5 px padding`, and passes with `0 px padding`.
    - **Fix:** `min=0` on Bake Padding, which Blender 5.3.0 clamps -5 to when it is set.
    - **Also covered:** Smart UV Angle, the same defect: `uv.smart_project`'s angle has a hard range of 0 to 90°, and an
      angle outside it unwrapped as the nearer limit while the field showed -10° or 120° (measured in Blender 5.3.0). It
      gets that range, and `test_smart_uv_angle_goes_from_0_to_90_degrees_as_smart_uv_project_does` failed with -10°
      kept, and passes. The other number settings feed no operator out of range, or `check_settings` refuses it: BAK-71.
- [x] **BAK-70 · The Principled BSDF's two dropdowns pass between functions as a dict of strings, where its keys and values are known** · `plugin/kve_automation/jobs/collection_bake/materials.py:385, 395, 402`, `plugin/kve_automation/jobs/collection_bake/maps.py:101` · confirmed · found 2026-12-08 by a reviewer (Opus)
  - **Defect.** `shader_modes(...) -> dict[str, str]` returns `distribution` and `subsurface_method` or nothing, and
    `new_principled`, `list_channels` and `build_material` take it so, then `setattr` each.
  - **Scenario.** A misspelt key, or a value of another dropdown, passes mypy and fails when a bake runs.
  - **Fix.** A `TypedDict`, not total, of the two keys with the stubs' `Literal` types, set by name.
  - **Resolution: done** (2026-12-08).
    - **Test:** mypy before and after, and the new
      `test_the_result_keeps_the_distribution_and_subsurface_method_of_the_principled_bsdf`, which passes before and
      after and fails with the setter removed.
    - **Fix:** `ShaderModes(TypedDict, total=False)` with the stubs' `Literal`s, which Blender 5.3.0 offers; `new_principled`
      sets each key by name.
    - **Also covered:** the plugin's other `dict[str, str]` hold free names.
- [x] **PLG-23 · The recording layout of the tests types Blender's data as `object`, where it is always a Blender struct · follows PLG-20, generation 2** · `plugin/tests/plugin_test_case.py:71, 104, 147, 166, 169` · confirmed · found 2026-12-08 by a reviewer (Opus)
  - **Defect.** `DrawItem`'s data, item and active data, `Row.data`, `Layout.prop`'s `data` and `template_list`'s two
    pointers are `object`. Every caller passes the job's settings, a table's row or the report. PLG-20 narrowed the real
    `draw_item`, of which `DrawItem` is the tests' copy.
  - **Scenario.** None today: the values are compared, read with `getattr` and passed on. The rule asks for the
    narrowest type that is true.
  - **Fix.** `bpy_struct`, and `bpy_struct | None` for `Row.data`; `Row.given()` stays `object`.
  - **Resolution: done** (2026-12-08).
    - **Test:** mypy, and `PluginTest`, `DropdownTest`, `Body`, `Report`, `Settings` and `Maps` by name, before and after.
    - **Fix:** `bpy_struct` for `DrawItem`'s data, item and active data, `Layout.prop`'s `data` and `template_list`'s two
      pointers; `bpy_struct | None` for `Row.data`, which `list_items` asserts set.
- [x] **PLG-24 · "Reload Scripts (F3)" reads as if F3 reloaded the scripts, where it opens the search** · `plugin/kve_automation/__init__.py:9`, `README.md:82` · confirmed · found 2026-12-08 by a reviewer (Opus)
  - **Defect.** In Blender 5.3.0's default keymap, F3 is `wm.search_menu`; Reload Scripts is in the Blender menu,
    System, which the search finds.
  - **Scenario.** Someone working on the plugin presses F3 for a reload and gets the search.
  - **Fix.** Say how to reach it.
  - **Resolution: done** (2026-12-08). Docs alone, so the lead fixed it.
    - **Test:** none: a sentence and a comment. The docs tests pass.
    - **Fix:** README.md: "run **Reload Scripts** to see it: in the Blender menu, System > Reload Scripts, or press F3
      and type its name"; the comment says "Reload Scripts".
- [x] **TST-168 · The shape key plan still lists the normal map in both conventions as work to do, which step 9 built** · `PLAN_SHAPE_KEYS_AND_MODIFIERS.md:86-87, 91-92` · confirmed · found 2026-12-08 by a reviewer (Opus)
  - **Defect.** "The normal map in both conventions: OpenGL, linked in the result's material, and DirectX ..." among the
    design to build, and "the normal maps' conventions" among what an analyst checks first.
  - **Scenario.** The shape key branch, taking this file as its plan, plans the two maps again.
  - **Fix.** The bullet says it is built, and the check drops it.
  - **Resolution: done** (2026-12-08). Docs alone, so the lead fixed it.
    - **Test:** none: two sentences. The docs tests pass.
    - **Fix:** "built on the plugin's branch on 2026-12-08. Collection Bake saves each normal map as `_GL`, OpenGL, which
      the result's material links, and `_DX`, DirectX, its green flipped (the job's README, Good to know)"; the check
      ends with how engines triangulate.
- [x] **TST-169 · The upload's check of uncommitted files misses a new file in `plugin/` when git hides untracked files** · `scripts/build_plugin.py:140` · measured · found 2026-12-08 by a reviewer (Opus)
  - **Defect.** `git status --porcelain -- plugin LICENSE` obeys `status.showUntrackedFiles`.
  - **Scenario.** Measured with git 2.50.1: with the setting at `no`, from `-c` or the repository's config, it prints
    nothing for an untracked `plugin/b.py`; with `--untracked-files=all` it prints `?? plugin/b.py`. A person with the
    setting uploads a zip holding a file that isn't in the commit, with no warning.
  - **Fix.** `--untracked-files=all`, and the test's untracked case with the setting at `no` in its own repository.
  - **Resolution: done** (2026-12-08).
    - **Test:** `test_the_upload_refuses_a_plugin_whose_changes_are_not_committed` sets `status.showUntrackedFiles no` in
      its own repository: its untracked case failed with `DID NOT RAISE CannotBuild`, and passes.
    - **Fix:** `git status --porcelain --untracked-files=all -- plugin LICENSE`.
    - **Also covered:** no other git call that decides anything depends on that setting.
- [x] **BAK-71 · Six of the bake's refusals of a setting have no test** · `plugin/kve_automation/jobs/collection_bake/bake.py:28-37` · confirmed · found 2026-12-08 by the developer (Opus)
  - **Defect.** `check_settings` stops on a UV Padding outside 0 to 0.2, a Detail Boost outside 0.05 to 20, an empty UV
    Name or Suffix, a Texture Size under 16 and Samples under 1; no test sets one of them.
  - **Scenario.** A change that drops one of these checks passes every test, and the bake runs on a value it can't use.
  - **Fix.** A test of each refusal, or a range on the property where Blender clamps it, as BAK-69's fix did, and the
    refusal gone where it can no longer happen.
  - **Resolution: done** (2026-12-08), with steps 10 and 11.
    - **Test:** `test_uv_padding_samples_and_boosts_stay_in_the_range_the_bake_takes` failed with a UV Padding of -0.1
      kept, and passes; `test_an_empty_uv_name_or_suffix_stops_the_bake` passes, and failed with the refusals removed;
      `test_a_texture_size_that_the_dropdown_does_not_offer_stops_the_bake` failed, the old code baking at 300, and passes.
    - **Fix:** UV Padding 0 to 0.2, Detail Boost's boost 0.05 to 20 and Samples from 1 take a range on their property,
      where Blender clamps them, and their refusals go; Texture Size, a dropdown of 512 to 4096 since step 11, can't be
      under 16, and the bake stops instead on a size the dropdown doesn't offer, from a .blend saved before; an empty UV
      Name or Suffix still stops the bake, now tested.
    - **Also covered:** no other number of `check_settings` is left; Min UV Fill needs no range.
  - Questioned by BAK-72 (2026-12-08).
  - Note (2026-12-08): a range clamps a value when it is set; a value out of it, stored in a .blend saved before
    the ranges, is read as it is. The plugin isn't released, so no check is added (the fifty-first round's log).
- [x] **BAK-72 · Min UV Fill has no range, and the bake's docstring says the ranges keep every number it takes · follows BAK-71, generation 2** · `plugin/kve_automation/jobs/collection_bake/settings.py:408-413`, `plugin/kve_automation/jobs/collection_bake/bake.py:27-29` · confirmed · found 2026-12-08 by a reviewer (Sonnet)
  - **Defect.** Min UV Fill, "0.35 is 35 %", takes any number; BAK-71's Also covered says it needs no range.
    `check_settings`' docstring: "UV Padding, Samples and the boosts need no check here: Blender keeps each in the
    range the bake takes", which holds for values set, not for values stored before.
  - **Scenario.** Min UV Fill typed as 35: the islands never fill 35 times the texture, so the bake halves the padding
    down to under 4 px, and the report blames many small islands.
  - **Fix.** Min UV Fill from 0 to 1, with a test; the docstring says the ranges hold for values set in the panel or
    from Python.
  - **Resolution: done** (2026-12-08).
    - **Test:** `test_uv_padding_min_uv_fill_samples_and_boosts_stay_in_the_range_the_bake_takes` failed with Min UV
      Fill's -0.5 kept, and passes, 35 kept at 1.
    - **Fix:** Min UV Fill from 0 to 1; `check_settings`' docstring says Blender keeps each range as a value is set, in
      the panel or from Python.
    - **Also covered:** every other number the bake reads unchecked has a range.
- [x] **BAK-73 · Detail Boost's stop says no mesh is called the row's name, where the bake only leaves the mesh out, and says nothing to do** · `plugin/kve_automation/jobs/collection_bake/source.py:174-180` · confirmed · found 2026-12-08 by a reviewer (Sonnet)
  - **Defect.** `f'{label("detail_boost")}: no mesh is called "{name}". The meshes are: ...'`, raised for a row whose
    mesh the bake doesn't take.
  - **Scenario.** A row for a hidden mesh, then Include Hidden off: the bake says no mesh is called so, while one is,
    and not to remove the row or pick another mesh.
  - **Fix.** The message says the bake takes no such mesh, and what to do.
  - **Resolution: done** (2026-12-08), with step 10's mesh object.
    - **Test:** `test_a_detail_boost_row_whose_mesh_the_bake_does_not_take_stops_it` (a hidden mesh with Include Hidden
      off, a mesh moved out, a collection instance's copy from outside, a mesh deleted that the row keeps) and
      `test_a_detail_boost_row_without_a_mesh_stops_the_bake`, which failed on the old message.
    - **Fix:** `check_boost_rows`: "a row has no mesh. Pick a mesh in it, or remove the row.", and "the bake doesn't take
      "<mesh>" from "<collection>". Pick another mesh in its row, or remove the row."
  - Note (2026-12-08): since step 15, the deleted mesh's case is in
    `test_a_detail_boost_row_whose_mesh_was_deleted_stops_the_bake`, not in the test this resolution names (the
    fifty-second round's log).
  - Questioned by BAK-88 (2026-12-08).
- [x] **BAK-74 · The README says a Detail Boost row boosts its own mesh only, where the copies that instances make of it are boosted too, and no test shows either** · `plugin/kve_automation/jobs/collection_bake/README.md:76`, `plugin/kve_automation/jobs/collection_bake/clone_objects.py:155-158` · confirmed · found 2026-12-08 by a reviewer (Sonnet)
  - **Defect.** An instance takes its source's row, or its maker's: a collection instance inside the baked collection,
    and the copies a mesh scatters by Geometry Nodes or particles.
  - **Scenario.** Someone boosts a rock that a scatter copies, expecting the rock alone, and the copies take the space.
  - **Fix.** The README says so, with a test of an instance taking its source's row and its maker's.
  - **Resolution: done** (2026-12-08).
    - **Test:** `test_a_detail_boost_row_reaches_the_copies_that_instances_make`: a row reaches the copies a scatter
      makes of its mesh, and a scatter's row the copies of a mesh outside the collection; it fails without the maker's
      row, and with the maker's row first.
    - **Fix:** the README says a row boosts its mesh and the copies instances make of it, and a copy of a mesh without a
      row takes the row of the mesh that makes it. Particles are not claimed: no test covers them.
- [x] **BAK-75 · `meshes_lacked`'s docstring says it returns None with no collection to bake, where it returns an empty list** · `plugin/kve_automation/jobs/collection_bake/source.py:155-158` · confirmed · found 2026-12-08 by a reviewer (Sonnet)
  - **Defect.** "None when there is no collection to bake", for a function typed `list[str]` that returns `[]`.
  - **Scenario.** A caller tests for None and never sees the empty list.
  - **Fix.** "Empty when there is no collection to bake".
  - **Resolution: done** (2026-12-08), with step 10's mesh object.
    - **Fix:** `meshes_lacked` went; its successor, `boost_meshes`, says "Empty when there is no collection to bake",
      which the picker's test checks.
- [x] **BAK-76 · No test picks a result collection for Detail Boost's list, which follows the collection the Bake button names** · `plugin/kve_automation/jobs/collection_bake/tests/test_collection_bake.py:1948-1992` · confirmed · found 2026-12-08 by a reviewer (Sonnet)
  - **Defect.** The list goes through `source_of`, which takes a result to its original; no test picks a result.
  - **Scenario.** `picked_collection` in place of `source_of`: the list offers the result's one joined mesh, and every
    test passes.
  - **Fix.** The test picks `Hero_baked`, a result of `Hero`, and expects Hero's meshes; a result whose original is gone
    gives an empty list.
  - **Resolution: done** (2026-12-08).
    - **Test:** `test_detail_boost_offers_the_meshes_of_the_original_while_its_result_is_picked`: with `Hero_baked`
      picked, Add's menu and a row's field offer Hero's meshes, and nothing once the original is gone. It fails with
      `picked_collection` in place of `source_of`.
- [x] **BAK-77 · Three comments of the tests still say the Add menus are the tables of maps'** · `plugin/kve_automation/jobs/collection_bake/tests/test_collection_bake.py:1742, 1831, 2063` · confirmed · found 2026-12-08 by a reviewer (Sonnet)
  - **Defect.** "the menu of the Add of a table of maps", "The row of a table of maps' Add holds no field", "the Add
    of a table of maps is the button of a menu" above a count of 3 menus: Detail Boost's is one.
  - **Scenario.** A reader takes Detail Boost's Add for a plain button.
  - **Fix.** "a table's Add".
  - **Resolution: done** (2026-12-08).
    - **Test:** none: three comments.
    - **Fix:** "a table's Add".
- [x] **BAK-78 · The README's picture of a bake's texture shows the old default UV Padding** · `plugin/kve_automation/jobs/collection_bake/pictures/before_and_after.png` · confirmed · found 2026-12-08 by a reviewer (Sonnet)
  - **Defect.** The picture's Base Color texture was baked at the scene's defaults, a UV Padding of 0.016 (the lead's
    retake script sets none); step 11 made it 0.008, so a bake now packs the islands closer.
  - **Scenario.** A reader compares a new bake with the picture and finds wider gaps there.
  - **Fix.** Retake it at the new defaults (`.claude/rules/docs.md`, Keeping the docs current).
  - **Resolution: done** (2026-12-08).
    - **Test:** none: a picture.
    - **Fix:** retaken at the defaults, the bake's report saying "BAKED at 2048 px, 16 px padding"; the README's text
      on it still holds.
- [x] **BAK-79 · Detail Boost's fields walk the collection at every redraw, about 60 ms for 2000 meshes and 10 rows** · `plugin/kve_automation/jobs/collection_bake/settings.py:140-145`, `plugin/kve_automation/jobs/collection_bake/panel.py:229-231` · measured · found 2026-12-08 by a reviewer (Sonnet)
  - **Defect.** Each row's search and Add's `enabled` call `taken()`, which walks every object of the collection and
    its Boolean cutters.
  - **Scenario.** Measured in Blender 5.3.0: one `taken()` is 0.5 ms for 200 meshes and 4.9 ms for 2000, two thirds of
    it in `hidden_cutters`; with 10 rows, about 6 ms and 62 ms a redraw, by the comment that the search runs at each
    redraw. The panel lags on a large collection.
  - **Fix.** The user's change of 2026-12-08: a row holds the mesh object, whose field lists the meshes only when it
    opens; what is left at each redraw stays one walk, for Add.
  - **Resolution: done** (2026-12-08), with step 10's mesh object.
    - **Test:** measured in Blender 5.3.0: a row's object field asks its poll only when its list opens, 0 times at a
      redraw; one redraw of the job's body at 2000 meshes and 10 rows is 2.8 ms, 2.5 of them Add's `enabled`, and one
      list of a row's field 3.1 ms.
    - **Fix:** the rows hold the mesh object, whose poll reads a set built once per list.
  - Questioned by BAK-82 (2026-12-08).
- [x] **TST-170 · ROADMAP.md's items 8 and 9 state as their approach what the block above the table leaves to decide, and repeat its decisions** · `ROADMAP.md:132-133` · confirmed · found 2026-12-08 by a reviewer (Sonnet)
  - **Defect.** Item 8 "saves one PNG of the name and bit depth picked" and item 9 "saved as PNG, and replaces the
    files of the maps it holds ... through a Separate Color node", where the block lists the format, a packed map's own
    file and the material's reading as open; the sizes and ratios said twice; "Blender has no tool that packs
    channels", where its nodes can.
  - **Scenario.** An agent starting item 9 takes an open question for a decision.
  - **Fix.** The rows say what is decided, and point to the block for the rest.
  - **Resolution: done** (2026-12-08). Docs alone, so the lead fixed it.
    - **Test:** none: two rows of ROADMAP.md. The docs tests pass.
    - **Fix:** item 8 "Blender packs channels only through nodes, with no one step that saves a packed texture", and its
      approach points to the block; item 9 keeps ORM by default and ambient occlusion as a new map, and points to the
      block for what is left.
- [x] **BAK-80 · Two Detail Boost rows can hold one mesh, and the bake keeps the later row's boost without a word** · `plugin/kve_automation/jobs/collection_bake/settings.py:795`, `plugin/kve_automation/jobs/collection_bake/source.py:178-194` · confirmed · found 2026-12-08 by a reviewer (Sonnet)
  - **Defect.** `settings.detail_boost = {row.mesh: row.boost for row in group.detail_boost}` folds two rows of one
    mesh into one key, and `check_boost_rows` sees only the dict. A Python assignment, or the table operator's ADD with
    a mesh a row has, makes such rows; BAK-81 is a way from the panel.
  - **Scenario.** Rows Head 2 and Head 0.5: the bake gives Head 0.5, and nothing says so.
  - **Fix.** The bake stops on a mesh two rows hold, with a message to remove one.
  - **Resolution: done** (2026-12-08).
    - **Test:** `test_two_detail_boost_rows_of_one_mesh_stop_the_bake` failed with "the bake should have stopped".
    - **Fix:** `settings.detail_boost` is a list of pairs, and `check_boost_rows` stops: 'Detail Boost: two rows hold
      the mesh "Head". Remove one of them.'
    - **Also covered:** `detail_boost()` and `uvs.py` read the list.
- [x] **BAK-81 · The eyedropper asks a row's poll about one object, which the poll answers from the last list, or from none** · `plugin/kve_automation/jobs/collection_bake/settings.py:145-165` · confirmed · found 2026-12-08 by a reviewer (Sonnet)
  - **Defect.** `poll_row_mesh` rebuilds its set only when Blender asks about `bpy.data.objects[0]`. A click, typing,
    a drop and a paste walk the list from that first object; the eyedropper (E over the field) asks about the object
    under the cursor alone, and on a refusal sets the row to None without a warning (Blender 5.3's
    `eyedropper_datablock.cc:166-224`, read by an analyst).
  - **Scenario.** A session where no row's list was opened: E over a row's field and a click on a mesh the bake takes
    empties the row. After a list, the eyedropper can give a row a mesh another row took since.
  - **Fix.** The poll answers a single object rightly: its set rebuilt when the scene changed, or another way measured.
  - **Resolution: done** (2026-12-08).
    - **Test:** `test_a_detail_boost_row_takes_a_mesh_picked_with_the_eyedropper_as_its_list_would` failed with
      `[False, False, False] != [True, False, True]`; in a window, the eyedropper left the row None before the fix, and
      gave it the mesh after.
    - **Fix:** the poll's cache holds the row it was found for, and is forgotten by a `depsgraph_update_post` handler, by
      Include Hidden's and Include Child Collections' `update`, and by the table's operator; a list still finds the
      meshes again at the first object. A list costs 3.3 ms at 2000 meshes and 10 rows.
  - Questioned by BAK-89, BAK-91 (2026-12-08).
  - Questioned by TST-179 (2026-12-08).
- [x] **BAK-82 · The red row's check walks every collection's objects, for each Detail Boost row, at every redraw · follows BAK-79, generation 2** · `plugin/kve_automation/jobs/collection_bake/panel.py:266`, `plugin/kve_automation/jobs/collection_bake/source.py:172-175` · confirmed · found 2026-12-08 by a reviewer (Sonnet)
  - **Defect.** `deleted(ob)` reads `ob.users_collection`, which Blender 5.3.0 computes in Python by slicing the
    objects of every collection (`_bpy_types.py:286-297`); BAK-79's resolution says a redraw is left with one walk.
  - **Scenario.** A large file, with many collections and objects, and ten rows: each redraw makes ten such passes.
  - **Fix.** A cheaper test, or the one the draw already makes for Add, measured.
  - **Resolution: done** (2026-12-08).
    - **Test:** the red rows' test; measured at 2000 meshes, 10 rows and 200 more collections, a redraw is 3.1 ms, against
      3.9 ms before.
    - **Fix:** the red rows come from the one walk the draw makes for Add; `deleted()` and `users_collection` went.
- [x] **BAK-83 · With Suffix in File Names off, a bake can overwrite the user's own texture files, which nothing says** · `plugin/kve_automation/jobs/collection_bake/settings.py:271-276`, `plugin/kve_automation/jobs/collection_bake/README.md:72-74, 159-160` · confirmed · found 2026-12-08 by two reviewers (Sonnet)
  - **Defect.** Off, the files are named as exported textures often are, `Hero_BaseColor.png`; the setting's
    description and the README speak only of the images in Blender, and If Result Exists, Replace by default,
    overwrites a file of that name in the Output Folder.
  - **Scenario.** An Output Folder that holds the user's `Hero_BaseColor.png`: the bake writes over it.
  - **Fix.** The description and the README say so: Replace overwrites such a file, and Stop refuses.
  - **Resolution: done** (2026-12-08).
    - **Test:** none new: `test_replace_overwrites_the_files_named_without_the_suffix` and
      `test_stop_looks_for_the_files_by_their_names_without_the_suffix_when_it_is_left_out` show what the docs now say.
    - **Fix:** Suffix in File Names' description and the README: off, the files get a name exported textures often
      have, which Replace overwrites and Stop stops on.
  - Questioned by BAK-94 (2026-12-08).
- [x] **BAK-84 · "Suffix cannot be empty." says neither why nor what to do** · `plugin/kve_automation/jobs/collection_bake/bake.py:32-33` · confirmed · found 2026-12-08 by a reviewer (Sonnet)
  - **Defect.** The stop names the rule only, where its cause is that the suffix keeps the result apart from the
    original, and someone who empties it to drop `_baked` from the files wants Suffix in File Names.
  - **Scenario.** Someone empties Suffix to name the files `Hero_BaseColor.png`, and the stop doesn't point them on.
  - **Fix.** The message says why, and to turn off Suffix in File Names for the files' names.
  - **Resolution: done** (2026-12-08).
    - **Test:** `test_an_empty_uv_name_or_suffix_stops_the_bake` failed on the old text, and passes.
    - **Fix:** "Suffix cannot be empty, as it keeps the result's name apart from the original's in Blender. To leave it
      out of the texture files' names, turn off Suffix in File Names."
  - Questioned by BAK-105 (2026-12-11).
- [x] **BAK-85 · UV Padding's reset and its icon ignore the size picked** · `plugin/kve_automation/jobs/collection_bake/settings.py:653-680` · confirmed · found 2026-12-08 by a reviewer (Sonnet)
  - **Defect.** UV Padding's default is 2048's, 0.008: picking 4096 sets it to 0.006, so its reset icon shows though
    the user didn't touch it, and a click sets 0.008 at 4096, not the padding step 11 suggests for the size.
  - **Scenario.** Texture Size 4096: UV Padding shows changed, and its reset gives a padding meant for 2048.
  - **Fix.** UV Padding differs from, and resets to, the padding the size picked suggests.
  - **Resolution: done** (2026-12-08).
    - **Test:** `test_uv_padding_differs_from_and_resets_to_the_padding_that_the_texture_size_suggests` failed, UV
      Padding showing a reset at 4096, and passes.
    - **Fix:** the job's `default("uv_padding")` is the size's padding (`TEXTURE_SIZES`), compared in 32 bits; Reset All
      resets Texture Size first, in the properties' order.
  - Questioned by BAK-90 (2026-12-08).
- [x] **BAK-86 · The README says what a typed name and the field's X do, which no test shows** · `plugin/kve_automation/jobs/collection_bake/README.md:87-88` · confirmed · found 2026-12-08 by a reviewer (Sonnet)
  - **Defect.** "A name that isn't in the list leaves the row as it was, and the field's X empties the row": Blender's
    own field does that, measured once in a window; a test without a window can't show it.
  - **Scenario.** A change of Blender's field makes the sentence false, and every test passes.
  - **Fix.** The sentence says what the plugin's code shows, the list and its narrowing, or names the measurement.
  - **Resolution: done** (2026-12-08).
    - **Test:** none: a sentence.
    - **Fix:** the README says the row's mesh is in Blender's own field of objects, whose click lists the meshes the bake
      takes and no other row has, typing narrowing it; the sentence on a typed name and the X went.
- [x] **BAK-87 · No test checks that a table's rows and its Add end with the reset icons' empty place** · `plugin/kve_automation/jobs/collection_bake/panel.py:265, 271`, `plugin/kve_automation/jobs/collection_bake/tests/test_collection_bake.py` · confirmed · found 2026-12-08 by a reviewer (Sonnet)
  - **Defect.** `Body.ends()` reads the settings' rows, the lists' headers and the tables' titles; the rows of a table
    and its Add are unchecked, and every picture shows the tables empty.
  - **Scenario.** A table's row drawn with a plain `row()`: its fields end 16 px further right than the rest, and every
    test passes, against the user's word that nothing misaligns.
  - **Fix.** A test that each row of a table, and its Add, ends with the empty place.
  - **Resolution: done** (2026-12-08).
    - **Test:** `test_a_tables_rows_and_its_add_end_with_the_empty_place_of_the_reset_dot` passes, and fails with a
      table's row drawn by a plain `row(align=True)`.
    - **Fix:** the test.
- [x] **BAK-88 · One stop message for every cause of a row whose mesh the bake doesn't take · follows BAK-73, generation 2** · `plugin/kve_automation/jobs/collection_bake/source.py:192-197` · confirmed · found 2026-12-08 by a reviewer (Sonnet)
  - **Defect.** "the bake doesn't take ... Pick another mesh in its row, or remove the row" for a hidden mesh with
    Include Hidden off, a mesh in a child collection left out, and a mesh moved out (`.claude/rules/docs.md`, Outcome
    lines say what happened).
  - **Scenario.** A row for a hidden mesh: the user removes the row, where turning on Include Hidden was the fix.
  - **Fix.** Each cause its message, naming the setting that leaves the mesh out.
  - **Resolution: done** (2026-12-08).
    - **Test:** `test_a_detail_boost_row_whose_mesh_the_bake_does_not_take_stops_it_and_says_why` failed on the one
      message, and passes.
    - **Fix:** `left_out` says each cause: deleted, not in the collection, a child collection with Include Child
      Collections off, a child collection unticked, not a mesh, a hidden cutter, hidden with Include Hidden off, and a
      last line for any other.
- [x] **PLG-25 · The tests' stand-in for a confirmation types its texts as `object`** · `plugin/tests/plugin_test_case.py:324-336` · confirmed · found 2026-12-08 by a reviewer (Sonnet)
  - **Defect.** `confirmation(...) -> dict[str, object]` and `invoke_confirm(..., **given: object)`, where the stubs
    type `title`, `message` and `confirm_text` as `str`, and the rest as `str | bool | None` or a `Literal`.
  - **Scenario.** A test reading a text as a number passes mypy.
  - **Fix.** The narrower types (`.claude/rules/python.md`, Typing).
  - **Resolution: done** (2026-12-08).
    - **Test:** mypy on a scratch use: a misspelt key passed before, and is refused after.
    - **Fix:** a `Confirmation` TypedDict, typed as the stubs type `invoke_confirm`.
- [x] **BAK-89 · No test fails without the handler that forgets the poll's list after a change of the scene · follows BAK-81, generation 2** · `plugin/kve_automation/jobs/collection_bake/tests/test_collection_bake.py:2262-2266`, `plugin/kve_automation/jobs/collection_bake/__init__.py:31` · confirmed · found 2026-12-08 by a reviewer (Sonnet)
  - **Defect.** The test's "change of the scene" also sets Include Hidden, whose `update` forgets the list by itself.
  - **Scenario.** The handler's registration removed: every test passes, and a mesh moved out of the collection stays in
    the eyedropper's list.
  - **Fix.** A test of a change of the scene alone, a mesh unlinked from the collection, then the poll.
  - **Resolution: done** (2026-12-08).
    - **Test:** the eyedropper test's change of the scene is a mesh moved out of the collection alone; it fails with
      the handler's registration removed.
    - **Fix:** the test.
- [x] **BAK-90 · UV Padding's default for a Texture Size the dropdown doesn't offer has no test, and the README calls the size's padding its default, which Blender's own reset doesn't give · follows BAK-85, generation 2** · `plugin/kve_automation/jobs/collection_bake/settings.py:544-549`, `plugin/kve_automation/jobs/collection_bake/README.md` · confirmed · found 2026-12-08 by a reviewer (Sonnet)
  - **Defect.** `if name == "uv_padding" and self.texture_size:` keeps a stored size the dropdown lacks, which reads
    "", from `int("")`; no test draws the panel in that state. Blender's Reset to Default Value, on the field, gives 0.008
    at every size, where the README says UV Padding's default is the size's.
  - **Scenario.** The guard dropped: the panel raises as it draws for a .blend with such a size, and every test passes.
  - **Fix.** A test drawing the panel with a stored size of 300, its dots and their resets; the README says the size's
    padding is what the plugin's dot and Reset All give.
  - **Resolution: done** (2026-12-08).
    - **Test:** `test_a_texture_size_that_the_dropdown_does_not_offer_shows_its_reset_dot`, a stored size of 300: both
      dots show, and their resets and Reset All give 2048 and 0.008; it raises `ValueError` with the guard dropped.
    - **Fix:** the test; the README says UV Padding's dot gives the padding the size picked suggests, no longer calling
      it UV Padding's default.
- [x] **BAK-92 · `forget_listed` types its two parameters as `object`, where the handler and the `update` give known types** · `plugin/kve_automation/jobs/collection_bake/settings.py:194` · confirmed · found 2026-12-08 by a reviewer (Sonnet)
  - **Defect.** The handler gets a Scene and a Depsgraph, the `update` the job's settings and a Context.
  - **Scenario.** None today: the parameters are unused. The rule asks for the narrowest type that is true.
  - **Fix.** `Scene | KVE_PG_collection_bake | None` and `Depsgraph | Context | None` (`.claude/rules/python.md`,
    Typing).
  - **Resolution: done** (2026-12-08).
    - **Test:** mypy, before and after.
    - **Fix:** `"Scene | KVE_PG_collection_bake | KVE_PG_mesh_boost | None"` and `Depsgraph | Context | None`, a row
      being an owner too since BAK-91.
- [x] **PLG-26 · The README and `reset_dot` say a row's fields touch the dot, which no test can see** · `plugin/kve_automation/shared/resets.py:199`, `plugin/tests/plugin_test_case.py:171`, `README.md` · confirmed · found 2026-12-08 by a reviewer (Sonnet)
  - **Defect.** The recording layout's `row(align=...)` drops `align`, and its `operator` drops `emboss`, so a row drawn
    without `align=True`, or the dot drawn embossed, passes every test.
  - **Scenario.** A row drawn with `layout.row()`: a gap opens between each field and its dot, against the user's word
    that nothing misaligns.
  - **Fix.** The recording layout records `align` and `emboss`, and the tests of the ends check them.
  - **Resolution: done** (2026-12-08).
    - **Test:** the recording layout records `align` and `emboss`; `Body.ends()`, the table rows' test, `Body.resets()`
      and `ResetsTest.dots()` check them, and fail with `setting_row` unaligned or the dot embossed.
    - **Fix:** the recording layout, and the checks.
  - Note (2026-12-08): `ResetsTest.dots()` checks the dot's `emboss`, not `align`; the job's rows are pinned in
    Collection Bake's tests (the fifty-fourth round's log).
- [x] **AGT-133 · The `blender-check` skill says a simulated E didn't start the eyedropper, which the keys' own place may explain** · `.claude/skills/blender-check/SKILL.md:168-171` · confirmed · found 2026-12-08 by a reviewer (Sonnet)
  - **Defect.** "a simulated E didn't start it", measured before the finding, two bullets above it, that a simulated
    key goes to its own `x` and `y`, the window's corner when left out, not to the mouse.
  - **Scenario.** An agent told E can't be simulated takes the operator's way, which skips the key's binding.
  - **Fix.** The sentence narrowed to what was measured.
  - **Resolution: done** (2026-12-08). A sentence alone, so the lead fixed it.
    - **Test:** none: the claim is narrowed. The docs tests pass.
    - **Fix:** "a simulated E didn't start it, perhaps as it was sent without the mouse's place (above)".
- [x] **BAK-94 · With Suffix in File Names off, Stop's message offers Replace to overwrite files that may be the user's own textures, and not the setting that avoids them · follows BAK-83, generation 2** · `plugin/kve_automation/jobs/collection_bake/files.py:70-76` · confirmed · found 2026-12-08 by a reviewer (Opus)
  - **Defect.** "They can belong to another .blend. Use another Output Folder, or set If Result Exists to Replace to
    overwrite them.", where BAK-83 made the description and the README say the files may be the user's own textures.
  - **Scenario.** The user's exported `Hero_BaseColor.png` in the folder: the popup offers to overwrite it.
  - **Fix.** While the suffix is left out, the message says the files may be the user's own textures, and offers
    turning on Suffix in File Names.
  - **Resolution: done** (2026-12-08).
    - **Test:** `test_stop_looks_for_the_files_named_without_the_suffix_and_says_they_can_be_your_own` checks the whole
      message, and no Replace in it: it failed on the old message, and passes.
    - **Fix:** while Suffix in File Names is off, Stop says the files can be your own textures, and to turn on Suffix in
      File Names or use another Output Folder.
  - Questioned by BAK-98 (2026-12-08).
- [x] **BAK-95 · An empty Output Folder stops the bake with a message that names neither the setting nor what to do** · `plugin/kve_automation/jobs/collection_bake/files.py:52-61`, `plugin/kve_automation/jobs/collection_bake/bake.py:27-71` · confirmed · found 2026-12-08 by a reviewer (Opus)
  - **Defect.** `os.makedirs("")` raises, and the popup reads "The folder for the textures cannot be made:", an empty
    line, then "No such file or directory"; `check_settings` refuses an empty UV Name and Suffix, not this.
  - **Scenario.** The field cleared in the panel, then Bake.
  - **Fix.** `check_settings` stops on it: Output Folder cannot be empty, and `//` is the folder of the .blend.
  - **Resolution: done** (2026-12-08).
    - **Test:** `test_an_empty_output_folder_stops_the_bake_and_says_what_it_takes` failed on "No such file or
      directory", and passes.
    - **Fix:** "Output Folder cannot be empty. Pick a folder for the textures. // is the folder of the .blend."
  - Questioned by BAK-105 (2026-12-11).
- [x] **BAK-96 · The README says what Blender's eyedropper takes, not that it empties the row when it picks anything else** · `plugin/kve_automation/jobs/collection_bake/README.md:90-92` · confirmed · found 2026-12-08 by a reviewer (Opus)
  - **Defect.** "Blender's eyedropper, E over the field, takes a mesh that the list offers", where the measurement in
    `settings.py` says it empties the row on a refusal.
  - **Scenario.** E over Head's row and a click on the floor: the row empties, where the README suggests nothing
    changes.
  - **Fix.** The sentence says the row empties, as after the field's X.
  - **Resolution: done** (2026-12-08).
    - **Test:** none: a sentence, from the measurement recorded in `settings.py`.
    - **Fix:** "An object it picks that the list doesn't offer empties the row, as the field's X does."
- [x] **BAK-97 · The comment of the tests' table of today's settings leaves out steps 13 and 14** · `plugin/kve_automation/jobs/collection_bake/tests/test_collection_bake.py:1657-1658` · confirmed · found 2026-12-08 by a reviewer (Opus)
  - **Defect.** "the settings at the top of collection_bake.py before it became this job, the formats by kind of map
    that came after, and the UV Padding that Texture Size suggests at 2048": Texture Names empty and Suffix in File
    Names came later.
  - **Scenario.** A reader finds Texture Names empty against the script's rows, which the comment doesn't explain.
  - **Fix.** The comment names them, or says "and the settings added or changed since".
  - **Resolution: done** (2026-12-08).
    - **Test:** none: a comment.
    - **Fix:** "..., and the settings added or changed since".
- [x] **PLG-27 · The reset operators' tooltip casts away the `None` the stubs give the properties, and a resets' value is typed `object`** · `plugin/kve_automation/shared/resets.py:88, 134`, `plugin/kve_automation/jobs/collection_bake/operators.py:106` · confirmed · found 2026-12-08 by two reviewers (Opus)
  - **Defect.** `button = cast(ResetButton, properties)` and `cast(TableButton, properties)` hide `properties`' `None`,
    where the same functions send `context` through `must`; `value: object` where the module's `Value` is true.
  - **Scenario.** None today: Blender passes the button's properties. The rule forbids a `cast` that hides a
    mismatch (`.claude/rules/python.md`).
  - **Fix.** `cast(..., must(properties))`, and `Value`.
  - **Resolution: done** (2026-12-08).
    - **Test:** mypy, before and after.
    - **Fix:** `cast(ResetButton, must(properties))`, `cast(TableButton, must(properties))`, and `value: Value`.
    - **Also covered:** no other `cast(..., properties)` in the plugin.
- [x] **TST-171 · The tests' time limit is said to be 55 times a slowest test of 2.15 s, measured before the tests baked at 512 px and one at 4096** · `run_tests.py:19-21` · confirmed · found 2026-12-08 by a reviewer (Opus)
  - **Defect.** The figure dates from `main`'s tests at 256 px; the tests now bake at 512 px, and one bakes at 2048 and
    4096 to show a padding another test checks without a bake.
  - **Scenario.** The comment misleads whoever sets the limit; the safety net still holds.
  - **Fix.** The slowest test measured by name and the comment's figure with it; the 2048 and 4096 bakes kept only if
    worth their time (`.claude/rules/blender-tests.md`, Small and fast).
  - **Resolution: done** (2026-12-08).
    - **Test:** the padding test now bakes no map, as the bake works out the padding first: 0.09 s, from 2.7 s, most of it
      the 4096 bake; it fails with `round` for the truncation, or a 2048 padding under 16 px.
    - **Fix:** `TEST_LIMIT`'s comment names the slowest test timed by name, the bit depths' test at 0.85 s (measured in
      Blender 5.3.0); the limit stays 120 s. The JPEG threshold stays shown by its own test.
  - Questioned by TST-177 (2026-12-08).
- [x] **TST-172 · The fake `gh`, the parser of its log and the repository's setup are kept in the build script's test file** · `tests/test_build_plugin.py:22-102` · confirmed · found 2026-12-08 by a reviewer (Opus)
  - **Defect.** `FAKE_GH`, `_gh`, `_strings`, `_calls` and the `repo` fixture's setup sit with the tests, where the rule
    puts the setup a test needs in a module of its own (`.claude/rules/python.md`, Keep each file to its main logic).
  - **Scenario.** The next test that needs a fake `gh` copies them.
  - **Fix.** A module beside the tests, such as `tests/fake_gh.py`, the setup in `tests/git_env.py`; the build's tests
    by name before and after.
  - **Resolution: done** (2026-12-08).
    - **Test:** the build's 19 tests, by name before and after.
    - **Fix:** the fake `gh` and its log's parser in `tests/fake_gh.py`; `git` and `pushed_repository` in
      `tests/git_env.py`.
  - Questioned by TST-175 (2026-12-08).
  - Questioned by TST-176 (2026-12-08).

- [x] **BAK-98 · With Suffix in File Names off, Stop's message for a result that exists still offers Replace, which overwrites files that may be the user's own textures · follows BAK-94, generation 3** · `plugin/kve_automation/jobs/collection_bake/bake.py:174-178` · confirmed · found 2026-12-08 by two reviewers (Opus)
  - **Defect.** `"Hero_baked" already exists. Delete or rename it, or set If Result Exists to Replace.` This stop comes
    before `check_files`, so BAK-94's message, which offers no Replace while the suffix is off, isn't reached.
  - **Scenario.** An earlier bake made `Hero_baked`. The user's exported `Hero_BaseColor.png`, which the .blend doesn't
    use, is in the Output Folder. With Suffix in File Names off and Stop, the bake stops and offers Replace; with
    Replace, the bake overwrites `Hero_BaseColor.png` on the disk, and `keep_other_textures` doesn't keep it.
  - **Fix.** A defect of the plugin's code, so not narrowed by its generation (`.claude/agents/reviewer.md`, Follow-up
    chains). While the suffix is off, this stop doesn't offer Replace, as BAK-94's doesn't; a test on the whole
    message, like BAK-94's.
  - **Resolution: done** (2026-12-08).
    - **Test:** `test_stop_when_the_result_exists_offers_no_replace_while_the_files_are_named_without_the_suffix`
      bakes, then presses Bake with Stop and the suffix off, and checks the whole message and no Replace in the
      output: it failed on the old message, and passes.
    - **Fix:** the stop offers Replace only while Suffix in File Names is on, and says `"Hero_baked" already exists.
      Delete or rename it.` while it is off.
    - **Also covered:** `test_stop_when_the_result_exists` checks the whole message with the suffix on. No other message
      offers Replace, but BAK-94's.

- [x] **TST-173 · The test of Clear Report beside Copy Report can't tell a row from a column** · `plugin/kve_automation/jobs/collection_bake/tests/test_collection_bake.py:2779-2783, 2942` · confirmed · found 2026-12-08 by a reviewer (Opus)
  - **Defect.** `buttons()` asserts the buttons' layout is "a row of their own", and the test's name says "beside", but
    the recording layout makes `column` the same method as `row` (`plugin/tests/plugin_test_case.py:178`).
  - **Scenario.** `report.py` draws the buttons in `column.column()`: Clear shows under Copy, where the README says
    "beside it", and the test passes.
  - **Fix.** The recording layout tells a column from a row, without changing what other tests compare, and the test
    asserts a row; or, if that weighs more than it is worth, the test's name and message stop claiming a row.
  - **Resolution: done** (2026-12-08).
    - **Test:** `buttons()` asserts a row, not a column: with `report.py` drawing `column.column()`, the old test
      passed and the new one fails; with the code as it is, it passes.
    - **Fix:** the recording layout's `Row` has a `column` field, left out of comparisons, which `Layout.column` sets.
    - **Also covered:** the table's rows (`test_a_tables_rows_and_its_add_end_with_the_empty_place_of_the_reset_dot`)
      and the settings' rows (`Body.ends()`), which claimed rows too, each seen failing on a column.

- [x] **TST-174 · A test of Clear Report finds its operator with an untyped `getattr`, an implicit `Any`** · `plugin/kve_automation/jobs/collection_bake/tests/test_collection_bake.py:2955` · confirmed · found 2026-12-08 by a reviewer (Opus)
  - **Defect.** `operator = getattr(getattr(bpy.ops, category), name)`, then `operator.get_rna_type()` and
    `operator.bl_options`, unchecked by mypy (`.claude/rules/python.md`, Typing). `names.py:30`'s
    `data = getattr(bpy.data, list_name)` is the same pattern, older.
  - **Scenario.** A misspelt attribute on `operator` passes mypy, and fails only when the test runs.
  - **Fix.** Typed as the precedents are, such as `operator: type[Operator] = getattr(bpy.types, RESET_TYPE)`
    (`plugin/tests/test_kve_automation.py`), or a small Protocol; `names.py:30` too.
  - **Resolution: done** (2026-12-08).
    - **Test:** mypy (`tests/test_types.py`): a misspelt attribute on the operator and in `names.py` passed it before,
      and fails it after.
    - **Fix:** the operator typed as the stubs' `_BPyOpsSubModOp`; `names.py`'s loop over `bpy.data`'s lists replaced
      by a typed `delete_tagged` called once per list. Shape keys leave that list: `bpy.data.shape_keys` has no
      `remove`, so they were skipped every time (measured in Blender 5.3.0).
    - **Also covered:** every `getattr(` in the repository: two untyped ones in the tests go through a typed
      `BakeTestCase.everything()`.
  - Questioned by TST-178 (2026-12-08).

- [x] **TST-175 · The tests' shared `git` runs git in the environment of the test's process, safe only after `set_git_env` · follows TST-172, generation 2** · `tests/git_env.py:37-41` · confirmed · found 2026-12-08 by a reviewer (Opus)
  - **Defect.** `subprocess.run(["git", *args], cwd=root, ...)` passes no `env`, and its docstring doesn't say it needs
    `set_git_env`, where `tests/test_review.py`'s `_git` passes `env=GIT_ENV`.
  - **Scenario.** A later test imports `git` without `set_git_env`. Run under a git hook, which sets GIT_DIR, its
    `init`, `add` and `commit` act on the user's repository, the case `tests/test_review.py:71-76` guards against.
  - **Fix.** `git` passes `env=git_env(os.environ)`, which changes nothing after `set_git_env`.
  - **Resolution: done** (2026-12-08).
    - **Test:** `test_the_shared_git_leaves_out_the_variables_a_git_hook_sets_without_set_git_env` sets `GIT_DIR`
      without `set_git_env`: git made the repository there before, and in the test's folder after.
    - **Fix:** `git` passes `env=git_env(os.environ)`; the build's tests pass.

- [x] **TST-176 · The pushed repository's docstrings say its remote `origin` has the commit, where it has no remote · follows TST-172, generation 2** · `tests/git_env.py:45-46`, `tests/test_build_plugin.py:20-21` · confirmed · found 2026-12-08 by a reviewer (Opus)
  - **Defect.** "pushed: its remote `origin` has the commit", where `git update-ref refs/remotes/origin/main HEAD` makes
    only a remote-tracking branch, which is all `git branch --remotes --contains` in `upload` reads.
  - **Scenario.** A test that runs `git fetch` or `git remote get-url origin` there fails with "'origin' does not
    appear to be a git repository".
  - **Fix.** Both docstrings say what it is: a remote-tracking branch `origin/main` at the commit, as after a push, and
    no remote, so nothing can be pushed from it.
  - **Resolution: done** (2026-12-08).
    - **Test:** `test_the_pushed_repository_has_origin_main_at_its_commit_and_no_remote` pins the new docstrings' claim.
    - **Fix:** both docstrings say the repository has a remote-tracking branch `origin/main` at the commit, as after a
      push, and no remote, so nothing can be pushed from it.
  - Questioned by TST-180 (2026-12-08).

- [x] **TST-177 · The tests' time limit is said to be about 140 times the slowest of the tests timed by name, which aren't named · follows TST-171, generation 2** · `run_tests.py:19-21` · confirmed · found 2026-12-08 by a reviewer (Opus)
  - **Defect.** "about 140 times the 0.85 s of test_the_bit_depth_of_each_kind_of_map_and_its_exceptions, the slowest
    of the tests timed by name": which tests were timed is said nowhere, and slower ones were left out, such as the
    test of JPEG's padding warning, with 5 bakes.
  - **Scenario.** The slowest test takes 4 s: the limit is 30 times it, not 140, and the comment overstates the
    margin.
  - **Fix.** The comment drops the factor and the test, and says the limit is a safety net far above any test's time,
    which each run shows in its list of its 5 slowest tests (`durations=5`).
  - **Resolution: done** (2026-12-08).
    - **Test:** none: generation 2, and the fix only narrows a claim.
    - **Fix:** the comment drops the factor and the test's name: a safety net far above any test's time, which each
      run's list of its 5 slowest tests shows.

- [x] **BAK-99 · The README's account of copies of a hidden mesh: a collection instance makes none of a mesh whose monitor is off, and a Detail Boost row can't hold such a mesh** · `plugin/kve_automation/jobs/collection_bake/README.md:96-98, 139-140` · measured · found 2026-12-08 by three reviewers (Opus)
  - **Defect.** "The copies of a mesh whose eye or monitor is off are baked, but not the mesh": a collection instance
    of a mesh whose monitor is off made no copy, where particles and Geometry Nodes did (probe, Blender 5.3.0: faces
    12, 6 with the monitor off). And "A copy that a collection instance makes of a mesh outside the collection can't
    be boosted": since step 18, a hidden mesh in the collection, or one in a hidden or unticked child collection, isn't
    offered to a row either, so its copies take their maker's row, or none for a collection instance's.
  - **Scenario.** `Hero` holds a hidden child collection `Rivet` and Empties that instance it: the README says the
    rivets can be boosted, and no row can hold `Rivet`.
  - **Fix.** The README says what the probe and the code show, in both places; README.md's line 105 wrapped as the
    others.
  - **Resolution: done** (2026-12-08).
    - **Test:** `test_the_copies_that_instances_make_of_a_hidden_mesh` bakes copies made by Geometry Nodes, a
      collection instance and particles of meshes hidden by their eye, monitor, then camera: [85, 79, 7] faces;
      written to the old claim, it failed on the collection instance's copy with the monitor off.
    - **Fix:** What is included says it per kind of instance: with the eye off, every instance gives its copies; with
      the monitor off, Geometry Nodes and particles do and a collection instance doesn't; with the camera off, none
      does. Detail Boost says a row holds only a mesh the bake takes, so a collection instance's copy of a mesh outside
      the collection, hidden, or in a hidden or unticked child collection can't be boosted. Line 105 wrapped.
  - Questioned by BAK-101 (2026-12-08).

- [x] **BAK-100 · Text that steps 17 and 18 left stale: a comment, a docstring and the shape key plan** · `plugin/kve_automation/jobs/collection_bake/settings.py:519`, `plugin/kve_automation/jobs/collection_bake/source.py:101`, `PLAN_SHAPE_KEYS_AND_MODIFIERS.md:116-120` · confirmed · found 2026-12-08 by two reviewers (Opus)
  - **Defect.** `# Meshes` heads Hide Originals with the settings of What the Meshes Keep; `Taken` holds "the names of
    what it leaves out or warns of", where nothing warns of them any more; the shape key plan says a hidden helper is
    baked in "with only "Hidden, but included"", and a cutter in a hidden collection is baked as geometry.
  - **Scenario.** The shape key branch's lead plans and probes a defect that step 18 removed.
  - **Fix.** The comment names What the Meshes Keep, Hide Originals under Result; the docstring says what it leaves
    out; the plan keeps only what is still true: a helper shown solid is baked as geometry.
  - **Resolution: done** (2026-12-08).
    - **Test:** none: comments, a docstring and a plan.
    - **Fix:** `# What the Meshes Keep`, and Hide Originals under `# Result` in `settings.py`'s four lists, in the
      panel's order; `Taken` holds "the names of what it leaves out"; the shape key plan says Boolean operands hidden
      or shown as Wire or Bounds are left out, and other helpers are baked unless they or their child collection are
      hidden.
    - **Also covered:** `operators.py`'s comment on `forget_listed()` names Remove too.
  - Questioned by BAK-102 (2026-12-08).

- [x] **TST-178 · Untyped `getattr`s that TST-174's search missed · follows TST-174, generation 2** · `plugin/tests/plugin_test_case.py:378`, `plugin/kve_automation/jobs/collection_bake/tests/bake_test_case.py:419`, `plugin/kve_automation/jobs/collection_bake/tests/test_collection_bake.py:2033, 2077, 2166`, `plugin/kve_automation/jobs/collection_bake/maps.py:113` · confirmed · found 2026-12-08 by three reviewers (Opus)
  - **Defect.** Each is an implicit `Any`, which mypy lets through: an iteration over `getattr(row.data, row.text)`, an
    operator called from `getattr(bpy.ops.mesh, ...)`, a menu class from `getattr(bpy.types, ...)`, two values
    compared, and `setattr(mat, name, getattr(biggest, name))` in the plugin's code.
  - **Scenario.** A misspelt keyword of `primitive_*_add`, or attribute, passes mypy.
  - **Fix.** Each typed as the precedents are (`.claude/rules/python.md`, Typing): `Iterable[bpy_struct]`, the stubs'
    `_BPyOpsSubModOp`, `type[Menu]`, `str`, `str | int`; `maps.py`'s copy as direct assignments.
  - **Resolution: done** (2026-12-08).
    - **Test:** mypy's `reveal_type` at each site, inserted by a scratch script and taken out: 12 sites revealed `Any`
      before, the 6 named and 6 more of the pattern, and each its own type after.
    - **Fix:** `Iterable[bpy_struct]`; an `AddPrimitive` Protocol for `primitive_*_add`, as the stubs' operator type
      can't be called; `type[Menu]`; direct reads of a row's columns; `str | int`; `maps.py`'s copy as five direct
      assignments; the recording `Layout` declares `ui_units_x`.
    - **Also covered:** every `getattr(` in the repository is the value of an annotated assignment or inside one.

- [x] **TST-179 · The eyedropper test's hides of a mesh ask about the file's first object, whose ask always finds the meshes again, and no test asks after a Remove · follows BAK-81, generation 2** · `plugin/kve_automation/jobs/collection_bake/tests/test_collection_bake.py:2343-2362` · confirmed · found 2026-12-08 by a reviewer (Opus)
  - **Defect.** The mesh's eye, monitor and camera cases, and the check after Add, ask about `Arm`, which is
    `bpy.data.objects[0]`, so `poll_row_mesh` rebuilds its list for it whether or not anything forgot it. No test asks
    the poll after Remove, the only change that `operators.py`'s `forget_listed()` alone answers.
  - **Scenario.** The depsgraph handler stops forgetting on an object's hide, or the operator's `forget_listed()`
    goes: every test passes, and the eyedropper refuses a mesh that shows, or takes one another row holds.
  - **Fix.** The object cases ask about a mesh that isn't the first, such as `Head`; a Remove case: Body's row removed,
    then Head's field takes Body.
  - **Resolution: done** (2026-12-08).
    - **Test:** the mesh's eye, monitor and camera ask about Head, the check after Add about Sandal, and a new case
      removes Body's row, then Head's field takes Body. In a scratch copy without `operators.py`'s `forget_listed()`,
      the new test failed at Remove and the old one passed; without the handler, the new one failed at the mesh's eye
      and the old one only at the collection's.
    - **Fix:** the test as above.

- [x] **TST-180 · The pushed repository's docstring says nothing can be pushed from it · follows TST-176, generation 3** · `tests/git_env.py:48-49` · confirmed · found 2026-12-08 by a reviewer (Opus)
  - **Defect.** "It has no remote, so nothing can be pushed from it": a push with a destination named still works.
  - **Scenario.** A later test takes the repository for a guard against any push.
  - **Fix.** Generation 3, so the claim is narrowed, with no new check: a plain `git push` there has nowhere to go.
  - **Resolution: done** (2026-12-08).
    - **Test:** none: generation 3, and the fix only narrows a claim.
    - **Fix:** "It has no remote, so a plain `git push` there has nowhere to go", and the same narrowing in
      `tests/test_build_plugin.py`'s comment.

- [x] **AGT-134 · The skill's count of the Blender suite's tests is stale again, 204 where the suite has 207** · `.claude/skills/blender-check/SKILL.md:63` · confirmed · found 2026-12-08 by a reviewer (Opus)
  - **Defect.** "204 tests (counted 2026-12-08)": `git grep -c "^    def test_"` counts 187, 3 and 17. The figure has
    gone stale with nearly every step (95, 144, 148, 199, 204), AGT-131's pattern.
  - **Scenario.** The final check's runner reads "Ran 207 tests" against 204 and looks for a mismatch that isn't one.
  - **Fix.** The skill gives no count, which the run's own line gives (AGENTS.md, Rethink the design when fixes
    chain); its time is measured again at the final check.
  - **Resolution: done** (2026-12-08).
    - **Test:** none: no test reads the line.
    - **Fix:** the skill's line on the Blender suite gives no count, and keeps its dated time.

- [x] **BAK-101 · The README says a Detail Boost row can hold only a mesh the bake takes, and the field's description that it offers any mesh of the collection · follows BAK-99, generation 2** · `plugin/kve_automation/jobs/collection_bake/README.md:98-100`, `plugin/kve_automation/jobs/collection_bake/settings.py:230-231` · confirmed · found 2026-12-08 by a reviewer (Opus)
  - **Defect.** "A row can hold only a mesh that the bake takes", where the next bullets and the tests say a row keeps
    a mesh hidden or moved out, shows red and stops the bake; and "picked from the meshes of the collection that no
    other row has", where the field offers only those the bake takes, not a hidden one.
  - **Scenario.** A user hides `Head`, whose row is set: the README says the row can't hold it, and it does, in red.
  - **Fix.** Both say the field offers only the meshes the bake takes, and a row of any other stops the bake; no new
    check (generation 2, a narrowed claim).
  - **Resolution: done** (2026-12-11).
    - **Test:** none: generation 2, the fix only narrows a claim.
    - **Fix:** the README says the row's field offers only the meshes the bake takes, and a row of any other mesh
      stops the bake. The field's description says it picks from the meshes the bake takes that no other row has.
    - **Also covered:** no other copy of either claim.

- [x] **BAK-102 · The shape key plan says a helper is baked unless it or its child collection is hidden, leaving out an unticked one · follows BAK-100, generation 2** · `PLAN_SHAPE_KEYS_AND_MODIFIERS.md:118-119` · confirmed · found 2026-12-08 by a reviewer (Opus)
  - **Defect.** "unless it, or the child collection that holds it, is hidden": `taken_layers` leaves out an unticked
    child collection too.
  - **Scenario.** The shape key branch's lead probes a Shrinkwrap target in an unticked collection, expecting it
    baked.
  - **Fix.** "is hidden or unticked".
  - **Resolution: done** (2026-12-11).
    - **Test:** none: generation 2, the fix only narrows a claim.
    - **Fix:** "unless it is hidden, or the child collection that holds it is hidden or unticked".
    - **Also covered:** no other copy of the claim.

- [x] **PLG-28 · The run operator has no `cancel`, so a modal that Blender ends without its timer's event leaves every run button busy** · `plugin/kve_automation/shared/run.py:28-65` · confirmed · found 2026-12-08 by a reviewer (Opus)
  - **Defect.** Blender calls only an operator's `cancel` when it removes its modal handler, as a file loaded does.
    `RunOperator` has none, so `busy`, the wait cursor and the timer of no time stay.
  - **Scenario.** A file loads in the one turn between the click and the timer's event, such as from another add-on's
    timer: every job's button shows "Busy…", disabled, until Blender restarts. Very rare; the fix is Blender's own
    modal template.
  - **Fix.** A `cancel` that does what `modal`'s `finally` does and removes the timer, with a test through the click's
    stand-ins.
  - **Resolution: done** (2026-12-11).
    - **Test:** `test_the_run_button_and_the_cursor_come_back_when_a_file_loads_before_the_run_ends`, through
      `Click.remove_handler`, which calls `cancel` as Blender does when a file loads: before the job, and between the
      job and the next timer (PLG-29). At HEAD, "Busy…", the wait cursor and the timer stayed.
    - **Fix:** `RunOperator.cancel` removes the timer, resets `busy`, restores the cursor and redraws. `modal` calls it
      at the end, as Blender's modal timer template does, so a run ends in one place.
    - **Measured:** loading a file called a modal operator's `cancel`, with the window and the window manager in its
      context (2026-12-11, Blender 5.3.0, without a window); `cancel`'s docstring says so.
    - **Also covered:** the plugin has no other modal operator.
    - **Decided by the developer:** a file loaded between the job and the next timer's event ends the run through
      `cancel`, and a job's error is then never raised: a window of one turn (AGENTS.md, Keep it simple).
  - Questioned by TST-184 (2026-12-11).
  - Note (2026-12-11, TST-184): the failure at HEAD, before the fix, came from the tests with a stand-in `cancel` put
    in `Click` for that one run. On the code before the fix, the committed tests stop at `AttributeError` in
    `Click.__init__`, as `Click` reads the operator's `cancel`. HEAD meant efc2f24.

- [x] **TST-181 · The click's stand-in for `modal_handler_add` records nothing, so the tests pass when `invoke` adds no handler** · `plugin/tests/plugin_test_case.py:541` · confirmed · found 2026-12-08 by a reviewer (Opus)
  - **Defect.** `modal_handler_add=lambda _operator: True`, and `Click.send` calls `modal` directly.
  - **Scenario.** `window_manager.modal_handler_add(self)` is deleted from `run.py`: every test passes, and in a
    window the job never runs and the button stays "Busy…".
  - **Fix.** The stand-in records the operator it is given, and a test asserts it is the click's.
  - **Resolution: done** (2026-12-11).
    - **Test:** the stand-in records the operator in `Click.handlers`, and the first run button test asserts it is the
      click's. With `window_manager.modal_handler_add(self)` deleted from `run.py`, it failed:
      `Lists differ: [] != [namespace(…)]`.
    - **Fix:** `modal_handler_add=self.handlers.append`.
    - **Also covered:** `confirmation`'s stand-in already records what it is given.

- [x] **TST-182 · The test of a click on Bake says the bake shows its report as without a window, and nothing measures it; the click's reports are never read** · `plugin/kve_automation/jobs/collection_bake/tests/test_collection_bake.py:2783-2784`, `plugin/tests/plugin_test_case.py:533, 546, 567-568` · confirmed · found 2026-12-08 by a reviewer (Opus)
  - **Defect.** The comment claims the report; the test bakes through `press_bake` and asserts none. `Click.report`
    and `Click.reports`, which the docstring describes, are never read.
  - **Scenario.** The report through the run button breaks, and the comment says it is covered.
  - **Fix.** The claim made smaller: the comment's clause, and `report` and `reports` with their docstring, go.
  - **Resolution: done** (2026-12-11).
    - **Test:** none: code removed and a claim narrowed.
    - **Fix:** the comment's clause, `Click.report`, `Click.reports` and their docstring's words are gone; nothing read
      them.

- [x] **TST-183 · Strings where the stubs give a `Literal`, and an implicit `Any`, in the click's helpers** · `plugin/tests/plugin_test_case.py:447, 450, 455, 530, 552, 556, 570` · confirmed · found 2026-12-08 by a reviewer (Opus)
  - **Defect.** `execution_context: str`, `cursor: str` and `send(event: str)`, where the stubs give
    `OperatorContextItems`, `WindowCursorItems` and `EventTypeItems`; `**vars(button.properties)`, an implicit `Any`.
  - **Scenario.** A misspelt cursor or event name passes mypy.
  - **Fix.** Each typed as the stubs' `Literal` (`bpy.stub_internal.rna_enums`), and the properties as
    `dict[str, str | int]` (`.claude/rules/python.md`, Typing).
  - **Resolution: done** (2026-12-11).
    - **Test:** a misspelt context, event and cursor appended to the file passed mypy before the fix, and gave three
      `[arg-type]` errors after it; then removed.
    - **Fix:** `OperatorContextItems`, `WindowCursorItems` and `EventTypeItems` from the stubs, and
      `dict[str, str | int]` for the button's properties.
    - **Also covered:** `copied` and `confirmation` pass the properties to a `SimpleNamespace`, where a type would check
      nothing; `bake_test_case.py`'s `kind: str` are node and primitive names, which the stubs type as `str`.

- [x] **BAK-103 · The one Undo step's comment rests on a measurement of the run before it ended a turn after the bake · follows PLG-29, generation 2** · `plugin/kve_automation/jobs/collection_bake/operators.py:48-50` · measured · found 2026-12-11 by a reviewer (Opus)
  - **Defect.** "and again on 2026-12-08 with the bake run from `RunOperator.modal`": that `modal` returned FINISHED
    in the job's own turn, and Blender pushes the Undo step at FINISHED, which now comes a turn later. PLG-29's Also
    covered left the comment out, which backs the README's "Edit > Undo removes the whole bake at once".
  - **Scenario.** A maintainer reads the comment as measured on the run as it is, where it wasn't.
  - **Fix.** Measure it again and date the comment; no new check (generation 2).
  - **Resolution: done** (2026-12-11).
    - **Test:** none: generation 2. A runner measured it in a window, on b2676b7, with simulated clicks: a bake run
      through the button, then one Undo, left the scene as before the bake but for the texture file; one Redo gave
      the bake back.
    - **Fix:** the comment says it was measured again on 2026-12-11 with the bake run from the button, whose run ends
      a turn after the bake.

- [x] **TST-184 · PLG-28's and PLG-29's resolutions record failures at HEAD that the committed tests can't show · follows PLG-28 and PLG-29, generation 2** · `REVIEW.md`, PLG-28's and PLG-29's Test lines · confirmed · found 2026-12-11 by a reviewer (Opus)
  - **Defect.** "At HEAD, the job's timer event returned FINISHED or CANCELLED", and "At HEAD, "Busy…", the wait
    cursor and the timer stayed": the code before the fix has no `cancel`, and `Click` reads it
    (`inspect.getattr_static(kind, "cancel")`), so there every test through `Click` stops at `AttributeError`. The
    developer's report says it put a stand-in `cancel` in `Click` for that one run. "At HEAD" also means `main` once
    the branch is merged.
  - **Scenario.** Someone checks the guard again on the old code, gets an `AttributeError`, not the recorded failure,
    and concludes the tests don't see the bug.
  - **Fix.** A note under each entry, as the lead never rewrites an entry; no new check (generation 2).
  - **Resolution: done** (2026-12-11).
    - **Test:** none: generation 2, a record.
    - **Fix:** a note under PLG-28 and under PLG-29 says how the failures were obtained, what the committed tests do on
      the old code, and that HEAD meant efc2f24.

- [x] **AGT-135 · The `blender-check` skill doesn't say that clicks posted into Blender's own queue took the focus and the user's keys** · `.claude/skills/blender-check/SKILL.md`, Checking the interface · confirmed · found 2026-12-11 by a reviewer (Opus)
  - **Defect.** The skill's window starts with `--no-window-focus` and sends its input with `Window.event_simulate`,
    which can't click while a job blocks Blender. PLG-29's probe posted its clicks into that Blender's own Cocoa queue
    instead, which brought the window to the front, where it took a few of the user's keys (round 58's log). No doc
    says so.
  - **Scenario.** The next probe of clicks made during a job posts them the same way, and takes the user's keys again.
  - **Fix.** The skill gives the measured fact. Whether such clicks need the user's word is a rule, so the user's.
  - **Resolution: done** (2026-12-11).
    - **Test:** none: a measured fact, no rule.
    - **Fix:** Checking the interface says that clicks made while a job blocks Blender can't come from the steps, how
      the probe posted them, and that they took the focus and the user's keys (measured 2026-12-11).

- [x] **BAK-104 · The test that no message names a setting as the script did no longer looks for Include Child Collections and Include Hidden** · `plugin/kve_automation/jobs/collection_bake/tests/test_collection_bake.py:1955` · confirmed · found 2026-12-11 by a reviewer (Opus)
  - **Defect.** `names = {name.upper() for name in TODAY} | {"SOURCE_COLLECTION", "FILE_FORMAT", "BIT_DEPTH",
    "NORMAL_FORMAT"}`: step 18 took `include_child_collections` and `include_hidden` out of `TODAY`, and their names in
    capitals left the test with them. The same happened at step 7 (BAK-52) and step 9 (BAK-63): each setting that
    leaves `TODAY` has to be added to the list by hand.
  - **Scenario.** A message saying "Turn on INCLUDE_HIDDEN" passes
    `test_no_text_of_the_job_names_a_setting_as_the_script_did`. No text names either setting today.
  - **Fix.** The test lists the script's setting names once, from the script on `main`, as a constant that no change of
    `TODAY` touches (AGENTS.md, Rethink the design when fixes chain), with a check that it fails on such a message.
  - **Resolution: done** (2026-12-11).
    - **Test:** with a text "Turn on INCLUDE_HIDDEN" planted in `source.py`, the old test passed and the changed one
      failed, `[('source.py', 'Turn on INCLUDE_HIDDEN')] != []`; then the text was removed.
    - **Fix:** `SCRIPT_SETTINGS` lists the 32 setting names of the script on `main`, checked against it. The test looks
      for those and for today's names in capitals; its comment says a dropped setting leaves `TODAY`, not the list.

- [x] **BAK-105 · Five stop messages say what is wrong but not what to do · follows BAK-84 and BAK-95, generation 2** · `plugin/kve_automation/jobs/collection_bake/source.py:27-30, 34`, `files.py:61, 63`, `clone_objects.py:250` · confirmed · found 2026-12-11 by a reviewer (Opus)
  - **Defect.** "… and its original collection "Hero" is gone.", "… is not in the current scene.", "The folder for the
    textures cannot be made: …", "Blender is not allowed to save files in this folder: …" and "There are no meshes to
    bake in …". `.claude/rules/blender-scripts.md`, Nothing goes wrong silently, asks that a stop's message say what to
    do about it. BAK-84 and BAK-95 each fixed one message of this pattern.
  - **Scenario.** The user renames `Hero` to `Hero_v2` and picks `Hero_baked`: the disabled button says the original
    is gone, where it was renamed, and nothing says to pick it instead. A parent collection whose child collections are
    all hidden stops with "There are no meshes to bake", and the report keeps only that line.
  - **Fix.** Each message adds what to do, such as picking the original collection, or another Output Folder. The
    no-meshes stop says that hidden or unticked meshes and child collections are left out, when any were. The tests
    that pin these texts follow them.
  - **Resolution: done** (2026-12-11).
    - **Test:** `test_the_bake_button_names_the_collection_it_bakes_or_says_why_it_is_disabled`,
      `test_folder_that_cannot_be_used_stops_before_the_bake`, which also makes a folder that can't be made, and
      `test_no_meshes` pin the new texts, and failed on the old ones. The new
      `test_no_meshes_left_after_what_the_bake_skips_stops_it_and_names_what_it_skipped` failed, and passes.
    - **Fix:** each message says what to do: click another collection in the Outliner, add the collection to the
      scene, pick another Output Folder, put meshes in the collection. The no-meshes stop names what the bake left out,
      with the report's own lines, only when it left anything out, and says to tick it or turn on its eye, monitor and
      camera. The README's line on the button's reasons says "gone or renamed".
    - **Also covered:** every `BakeError` and `poll_message_set` of the plugin. Three more stops said only what was
      wrong, and each got a test that failed first: an empty UV Name, a mesh whose materials use too many UV maps, and
      meshes without faces.
    - **Decided by the developer:** the texts of the eight messages.

- [x] **BAK-106 · `button`'s `translate` is always false, and its docstring describes an Add that it no longer draws** · `plugin/kve_automation/jobs/collection_bake/panel.py:145-151` · confirmed · found 2026-12-11 by a reviewer (Opus)
  - **Defect.** `translate=action == "ADD" and not map_name`, under "Only Add's word is the interface's, and shows
    translated": every caller passes a name with ADD (line 195), or draws TICK or REMOVE (215, 247). Since round 51's
    fixes, Add's word comes from the menu at line 251, not from `button`.
  - **Scenario.** A maintainer reads `button` as the place that draws a translated Add, and changes it there.
  - **Fix.** `translate=False`, and the sentence goes, or moves to `draw_table`, which draws the menu. It changes no
    behaviour, so the existing tests of the tables run before and after.
  - **Resolution: done** (2026-12-11).
    - **Test:** none: no behaviour changes. The tables' tests, by name, passed before and after (9 tests).
    - **Fix:** `translate=False`. The sentence on Add's word moved to a comment beside `add.menu` in `draw_table`.

- [x] **PLG-30 · `Color` is any number of floats, where every colour holds three** · `plugin/kve_automation/shared/nodes.py:11` · confirmed · found 2026-12-11 by a reviewer (Opus)
  - **Defect.** `type Color = tuple[float, ...]  # red, green, blue`: every `Color` in Collection Bake holds three
    floats (`UNLIT`, `fit` at `materials.py:139`, `as_color` at 86), and only `set_default` is given four
    (`materials.py:170`). `.claude/rules/python.md`, Typing, asks for the narrowest type that is true.
  - **Scenario.** A caller unpacks a colour into three names, or reads a fourth item, and mypy says nothing.
  - **Fix.** `Color` as three floats, `set_default`'s value taking four too, and the colours that `materials.py` builds
    from generators written as three. First measure whether a vector socket can give `fit` other than three floats.
  - Note (2026-12-11): not three floats yet. A node group's vector input gives two to four floats, and `fit` keeps
    two (measured in Blender 5.3.0, BAK-107). The narrowing waits for BAK-107's fix.
  - **Resolution: done** (2026-12-11).
    - **Test:** none: a narrowing of types, checked by mypy strict, with no cast and no ignore.
    - **Fix:** `Color` is three floats, which BAK-107's `three` makes true. `set_default` also takes four, for
      `connect`'s `(*color, 1.0)`. The colours that `materials.py` built from generators go through `rgb`, which
      unpacks exactly three floats.

- [x] **TST-185 · The test of the version raised by each part starts at 1.0.0, where a raise that leaves the later parts as they are gives the same versions** · `tests/test_build_plugin.py:148-158` · confirmed · found 2026-12-11 by a reviewer (Opus)
  - **Defect.** `MANIFEST_TEXT` holds `version = "1.0.0"`, and the test expects 1.0.1, 1.1.0 and 2.0.0: a `_raised` that
    adds one to the part named without setting the later parts to 0 gives the same. The module's docstring, `_raised`'s
    and README.md say the later parts go back to 0.
  - **Scenario.** A regression in `_raised`: `--release minor` from 1.0.3 releases 1.1.3, and every test passes.
  - **Fix.** The test starts from 1.2.3, committed and pushed, and expects 1.2.4, 1.3.0 and 2.0.0.
  - **Resolution: done** (2026-12-11).
    - **Test:** the test starts from 1.2.3, committed and pushed, and expects 1.2.4, 1.3.0 and 2.0.0. With `_raised`
      leaving the later parts as they are, it failed: minor gave 1.3.3, major 2.2.3; `_raised` was put back.
    - **Fix:** in the test only; `MANIFEST_TEXT` stays at 1.0.0, so its `schema_version` line still guards the anchored
      match.

- [x] **TST-186 · A release stopped by Ctrl-C or by an error other than `CannotBuild` during the build leaves the manifest's version raised and not committed** · `scripts/build_plugin.py:196-206` · confirmed · found 2026-12-11 by a reviewer (Opus)
  - **Defect.** The manifest is written raised, then `except CannotBuild` alone puts it back: a `KeyboardInterrupt`
    during Blender's build, a `StopIteration` from finding the zip, or an `OSError` from the rename go past it. The
    module's docstring says a failed build or commit puts the version back.
  - **Scenario.** The user presses Ctrl-C during the build. The next run refuses, as plugin/ has changes not committed,
    and following its advice puts an unreleased version on `main`.
  - **Fix.** The manifest goes back on any exception before the commit, a `CannotBuild` alone getting the message; a
    test with a build that raises `KeyboardInterrupt`.
  - **Resolution: done** (2026-12-11).
    - **Test:** `test_a_build_stopped_by_ctrl_c_puts_the_manifest_back_and_commits_nothing`, a build that raises
      `KeyboardInterrupt`: it failed with the manifest left at 1.0.1, and passes.
    - **Fix:** `except BaseException` around the build, the rename and the commit puts the manifest back, re-raises what
      isn't a `CannotBuild`, and gives a `CannotBuild` its message as before. The module's docstring says so.
    - **Also covered:** a Ctrl-C during the push or the release's creation, named not worth a fix in the round's log.

- [x] **TST-187 · README.md's new text on `--release` and on the folder setting is pinned by no test · follows TST-154, generation 2** · `tests/test_docs.py:187, 200` · confirmed · found 2026-12-11 by a reviewer (Opus)
  - **Defect.** The test of Building the zip no longer ties it to the script's release, as TST-154's fix did with the
    release `latest`: `--release`, `minor`, `major` and `kve_automation.zip` are pinned by nothing. The test of Adding a
    job lists `shared/resets.py`, `reset_dot`, `shared/run.py` and `run_button`, not the new
    `shared/folder.py` and `folder_setting`.
  - **Scenario.** The flag or the folder module is renamed, and README.md goes stale with every test passing.
  - **Fix.** The first test asserts `--release minor` and the zip's name from `script.RELEASE_ZIP` in Building the zip;
    the second lists the two folder places.
  - **Resolution: done** (2026-12-11).
    - **Test:** the two docs tests, run against README.md with each pinned word changed, failed on that word: "`--release
      minor`", "`kve_automation.zip`" in Building the zip, "`plugin/kve_automation/shared/folder.py`" and
      "`folder_setting`"; README.md was then put back.
    - **Fix:** the first test asserts `--release minor` and the zip's name from `script.RELEASE_ZIP` in Building the
      zip; the second lists the two folder places.

- [x] **TST-188 · README.md says the folder setting's rows end with its reset dot, where only its label's row does** · `README.md:177` · confirmed · found 2026-12-11 by a reviewer (Opus)
  - **Defect.** "whose rows end with the setting's reset dot": the folder's row, `setting_row(column, group,
    align=True)` in `shared/folder.py`, ends with the empty place, as `test_kve_automation.py` asserts.
  - **Scenario.** A person adding a job looks for the dot on the folder's row.
  - **Fix.** "whose label's row ends with the setting's reset dot", as `folder_setting`'s docstring says.
  - **Resolution: done** (2026-12-11).
    - **Test:** none: a sentence made true; the docs test that pins "`folder_setting`" in Adding a job passes.
    - **Fix:** "The job's body draws it with `folder_setting`, which shows the setting's label on a row that ends with
      the setting's reset dot, then the button and the folder on a row of their own."

- [x] **BAK-109 · A test's name says Pack into .blend shows under Output Folder, and the test checks only its alignment** · `plugin/kve_automation/jobs/collection_bake/tests/test_collection_bake.py:2182` · confirmed · found 2026-12-11 by a reviewer (Opus)
  - **Defect.** `test_pack_into_blend_shows_its_box_on_the_left_under_output_folder` checks the rows' split only; no
    test checks the order of a section's settings.
  - **Scenario.** The box moves above the folder, and the name still claims it is under it.
  - **Fix.** The name says what the test checks; no new check.
  - **Resolution: done** (2026-12-11).
    - **Test:** none: a name narrowed. It passed before and after.
    - **Fix:** `test_pack_into_blend_alone_shows_its_box_on_the_left`.

- [x] **BAK-110 · "box" means a checkbox in comments beside the new layout boxes** · `plugin/kve_automation/jobs/collection_bake/panel.py:221, 231`, `plugin/tests/plugin_test_case.py:115, 314`, `plugin/kve_automation/jobs/collection_bake/tests/test_collection_bake.py:2121, 2183, 2717` · confirmed · found 2026-12-11 by a reviewer (Opus)
  - **Defect.** Step 25 adds Blender's box layout (`body.box()`, `Row.box`), and comments and docstrings a few lines
    away still say "box" for a checkbox, such as "as Blender's own boxes show" in `draw_ticks`.
  - **Scenario.** An agent reads "A box not split shows on the row's left" beside the new `Row.box`, and takes it for
    the layout box.
  - **Fix.** "checkbox" where a checkbox is meant (`.claude/rules/docs.md`, Name what you mean).
  - **Resolution: done** (2026-12-11).
    - **Test:** none: comments and docstrings; the docs, lint and types tests pass.
    - **Fix:** the seven places say "checkbox". The test name of BAK-109 stays, as its record cites it.

- [x] **AGT-136 · A window check's end flushes "its files" before `os._exit`, not what it printed, which `os._exit` drops** · `.claude/skills/blender-check/SKILL.md`, Checking the interface, The end · confirmed · found 2026-12-11 by a reviewer (Opus)
  - **Defect.** "once the check has flushed and closed its files": `os._exit` doesn't flush stdio buffers (Python's
    documentation), and a check's printed values sit in `sys.stdout`'s buffer when its output goes to a file.
  - **Scenario.** A check prints its measured widths, then exits: its output file is empty or cut short, and the check
    has to run again.
  - **Fix.** The end names the output too.
  - **Resolution: done** (2026-12-11).
    - **Test:** the pinned sentence in `test_a_check_in_a_window_ends_with_a_direct_exit_and_the_suites_with_blenders_own_quit`
      follows the new text.
    - **Fix:** "once the check has flushed what it printed (`sys.stdout.flush()`) and closed its files: `os._exit`
      flushes neither".

- [x] **AGT-137 · The start of a window check explains its own folders by a write in Blender's own quit, which a check no longer runs** · `.claude/skills/blender-check/SKILL.md`, Checking the interface, The start · confirmed · found 2026-12-11 by a reviewer (Opus)
  - **Defect.** "overwrites the file of their last session (`quit.blend`) as it quits", where the check now ends with
    `os._exit`, which skips that write.
  - **Scenario.** A reader takes the start and the end for a contradiction; nothing goes wrong.
  - **Fix.** The sentence names Blender's own quit.
  - **Resolution: done** (2026-12-11).
    - **Test:** none: a sentence narrowed.
    - **Fix:** "and, when it quits through Blender's own quit, overwrites the file of their last session".
