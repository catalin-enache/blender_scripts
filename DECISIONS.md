# DECISIONS.md: what is already settled

This is the memory for the whole project, for all time. What `REVIEW.md` holds: AGENTS.md, Reviews go in REVIEW.md.

Won't-fix items and project rules that a reviewer could plausibly raise again.
A finding that contradicts an entry here is dropped, unless the entry's **Reopen if** holds; then it
is a new finding that names the entry and the evidence. Unlike an answer in `REVIEW.md`, an entry can't be questioned
any other way.

An entry is a bold one-line decision, then the reason, if one was given, then `Reopen if: <condition>.`, with who
decided and when if the user did. It points at the code, test or doc it concerns. Where a rule of AGENTS.md, of a skill,
of an agent's file or of `.claude/rules/` says what was decided, the entry doesn't restate it beside its bold line: it
points to that rule by file and section, and keeps only what the rule doesn't say, such as the date, the reason and the
Reopen if. Entries don't cite review findings. "The user" is named only where the record says so. An entry links to
measured Blender behaviour where `.claude/rules/docs.md`'s table puts it, rather than repeating it.

An entry comes from a decision of the user's, on a finding or about the project. A false finding (not a bug, not
reproducible) is no decision and stays in `REVIEW.md` (the user, 2026-11-20). Only what would stop reviewers raising
the same finding again goes in. Agents may update the names and paths an entry points at; changing what was decided, or
removing an entry, takes the user.

## Project rules

- **Only the latest Blender is supported.** The rule: `.claude/rules/blender-scripts.md`, The latest Blender only. The
  user's decision, 2026-12-04.
  Reopen if: the user wants an older version supported.

- **No effort goes into backward compatibility with the plugin's older functionality.** The rule: AGENTS.md, No
  backward compatibility. The user's decision, 2026-12-11.
  Reopen if: the user wants the plugin's older functionality, or a .blend saved while it was in use, supported.

- **The Blender the user has open is theirs, and so are their files.** The rule: AGENTS.md, The Blender the user has
  open is theirs, and the `blender-check` skill, Checking the interface. The user's decision, 2026-12-04. The
  `substance-designer-mcp` repository has the same rule for Designer (the user, 2026-11-05).
  Reopen if: the user changes the rule.

- **The whole test suites run only once the reviews have converged.** The rule: AGENTS.md, Running the tests. The final
  check runs on the commit before the branch's last one (the `delegate` skill, The merge). A branch that changes
  Markdown files alone has the docs tests as its final check (the user, 2026-11-20). A change not having run the whole
  suites before that is not a finding; a branch merged without its final check passing is. That the suites are fast here
  doesn't change it, nor that a change is small. The user's decision, 2026-12-04.
  Reopen if: the user changes the rule.

- **A test that fails in the final check and passes rerun alone failed at random, and counts as passed.** The rule: the
  `blender-check` skill, When the final check fails. The user's decision, 2026-11-21, extended to a suite that crashed
  on 2026-12-04 and to one that hung on 2026-12-05.
  Reopen if: the table grows faster than its tests are fixed, or the user changes the rule.

- **Low-value findings about the tests and docs are not raised.** A review raises no leftover in a test that no later
  check depends on, such as a temporary folder left after two failures at once: the rule, `.claude/agents/reviewer.md`,
  Follow-up chains. Nor does it raise a follow-up at generation 3 or later on the docs that changes nothing anyone does
  (two places that agree, a figure in a plan). Still raised: any defect in the plugin's code or in a script, such as the
  build script, anything that can touch the user's scene or files, and a doc that says something false. The user's
  decision, 2026-11-07, in `substance-designer-mcp`, extended to the plugin's code on 2026-12-08.
  Reopen if: such a finding turns out to have hidden a real break, or the user changes the rule.

- **No agent has a write guard: what each may change rests on its instructions.** The `developer`'s job is changing
  code, and the `runner` writes scratch scripts and probes, so a guard would block their work. The `analyst` and the
  `reviewer` only read because their files tell them to, and no hook enforces it: "only instruct agents that only have
  to read to do so, without having to enforce them by a limiting hook" (the user, 2026-11-19). A review doesn't report
  a missing guard, nor the developer's Agent tool reaching every agent type.
  Reopen if: an agent changes what its instructions forbid.
