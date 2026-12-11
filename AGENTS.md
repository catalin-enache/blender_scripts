# AGENTS.md: changing this project

For AI agents working on this repository: KVE Automation, a plugin for Blender, in `plugin/kve_automation/`. Each of its
jobs is a folder of modules in `plugin/kve_automation/jobs/`. What each job does and how people run it is in README.md
and in the job's own README.md.

The way of working here (the lead and its subagents, PLAN.md, REVIEW.md, DECISIONS.md, ROADMAP.md, the hooks) comes from
the user's `substance-designer-mcp` repository. The rules of this file, of `.claude/rules/`, of the skills and of the
agents' files are the user's: a fix may make one clearer, but changing what one asks for takes the user's word. Who
asked for each, and when, is only in the records: REVIEW.md, the plans and DECISIONS.md. There, "the user" with a date
before 2026-12-04 cites what they decided in that repository.

Push, merge into `main`, or release the plugin on GitHub (`scripts/build_plugin.py --release`), only when the user
asks; the repository is public. The lead commits on a branch other than `main` as often as it sees fit, without asking,
before each review (the `project-code-review` skill, Scope) and before
the final check. A commit to `main` waits for the user's request. No other agent commits. Before each commit on a
branch, the lead replaces PLAN.md's section Where things stand, the plan's one account of the state of the work, with
the latest state, so that a compaction, which can come without warning, loses at most the work since the last commit.
The reviews' records stay in REVIEW.md and never go in PLAN.md: the rounds, their findings and resolutions, and the
choices taken in the user's name on them, each in the round's log or in the finding's resolution. The questions the
reviews raise for the user are in PLAN.md, as every question for the user is (below). PLAN.md's decisions are the lead's
architectural ones. There is no CI: don't add GitHub Actions or other CI unless the user asks for it.

## Working on this project

**Rules for some files only** are in `.claude/rules/`. Claude Code loads one, once per agent and again after a
compaction, when a Read or a Write touches a file the rule's `paths:` match, and sometimes when a Bash command prints
its lines. PyCharm's `read_file` loads none. So read the one for the files you work on:

- `python.md`: every Python file (PyCharm's tools first for navigating and checking code, the commands after editing,
  typing, `Any`, waits, `/simplify` once the tests pass);
- `blender-scripts.md`: the plugin's code that runs in Blender (a job's modules, the settings, the user's scene left as
  it was);
- `blender-tests.md`: the tests of the plugin and its jobs, and `run_tests.py`;
- `docs.md`: every `.md`, `.py`, `.ini` and `.toml` file (where each kind of knowledge goes, keeping the docs current,
  writing docs, docstrings and comments).

**Say each thing in one doc.** A fact, rule or figure is written in one doc, and any other doc that needs it points
there, by file and section, instead of restating it: copies drift apart, and become review findings. Every agent loads
AGENTS.md, so the agents' own files need no copy of this rule.

**Every new feature or fix comes with a test, in the same change.** What a job does gets a test that runs it inside
Blender on a small scene and measures the result; the agents' tooling gets one in `tests/`, and a fix of their
instructions one that pins the rule. A fix that changes no rule, such as a typo, needs none (the `address-review` skill,
Show the plan first). A late follow-up adds no check when its fix only narrows a claim
(`.claude/agents/reviewer.md`, Follow-up chains). A claim in the docs without a test is a guess: test it or remove it.

**Start with the tests, always (TDD).** Before implementing anything (a job, a setting, a change in behaviour) or
fixing an issue, write the tests that describe what it must do or reproduce the issue, run them and watch them fail;
only then write the code, until they pass. A test written after the code tends to check what the code happens to do, and
one never seen failing may not test anything. Before code that depends on Blender's behaviour, a feature or a fix,
measure every case the code distinguishes. A fix covers the pattern everywhere it occurs, not just the reported instance
(the `address-review` skill, step 3). If the test passes before any fix, either the issue isn't real or the test can't
see it: read the test against the issue to tell which; fix a blind test and run it again before any fix, and say an
issue that isn't real is so rather than "fixing" it. Code that changes no behaviour (a rename, a move) needs no new
failing test: run the existing tests nearest the change, by name, before and after; they must pass both times.

**Review your own work before calling it done**, as a reviewer, not its author: does it cover the neighbouring cases (a
texture as well as a flat value, the other setting, the other code path); would each test fail without the change it
guards (not pass on a value already there, or within a tolerance the bug fits in); does every test clean up on failure
too; did the change weaken an older test; does any comment, docstring or doc say more than the code and tests show? Fix
what you find and look again, until a fresh look finds nothing a reviewer could report that is worth a fix (**Keep it
simple**, below).

**Keep it simple** when you decide in the user's name how something is done: choose the way that won't make the code
complex in the long run. Don't address very extreme cases that won't likely happen and need complex code. Prefer
simplicity whenever the complexity weighs far more than the value added.

**No backward compatibility.** A developer or a reviewer never spends effort on backward compatibility with the
plugin's older functionality, including a .blend saved while the older functionality was in use.

**Rethink the design when fixes chain.** When a fix exists to handle a side effect of an earlier fix, stop before the
next fix: ask whether another design would need none of them, and bring the rewrite to the user if it changes the plan.
`/simplify` and the reviews judge each change inside its design, so they don't catch this.

**Every branch has a PLAN.md** (repo root), however small its work, the lead's. It is the branch's first commit, and
nothing is built before the user has read and approved it. At the start of a session and after a compaction, read it
before anything else, and continue from it. On a branch other than `main` without one, write it first, unless its last
commit deleted it: then only the merge is left. How the lead writes it, adds a step only once the user approves it,
keeps it current and ends it with the branch: the `delegate` skill. Its form:
`.claude/skills/delegate/PLAN_TEMPLATE.md`. A subagent never writes PLAN.md. It reads it only when its brief names it,
and a reviewer never: it holds the lead's own account of the work, its verdicts included. One plan at a time: none is
written in advance for a later branch, whose work waits in ROADMAP.md, as an item or hints.
`PLAN_SHAPE_KEYS_AND_MODIFIERS.md`, from before this rule, is the one exception: it becomes the shape key branch's
PLAN.md, in the template's form, its findings going back to REVIEW.md. **Every question for the user waits in PLAN.md,**
in its section Waiting for the user, and in no other file, REVIEW.md included. A subagent's report hands its questions
to the lead, which writes them there. The lead writes there too what the developer's report says only a person can
check. An answered question moves to its section Answered by user. No file that outlives the branch points into its
PLAN.md, which the branch's last commit deletes: REVIEW.md neither.

**Reviews go in REVIEW.md** (repo root, committed with the changes it records), the memory per branch: the lead writes
it from the reviewers' and the developer's reports. The skills hold their rules: `project-code-review`
(`.claude/skills/project-code-review/`) to review, `address-review` (`.claude/skills/address-review/`) to fix or answer
findings, and `cleanup-review` (`.claude/skills/cleanup-review/`) for a cleanup, which only the user starts, by asking
for one explicitly.

### Running the tests

There are two suites: the **Blender suite** (`run_tests.py`, the tests of the plugin and its jobs, inside a Blender
without a window) and the **tooling suite** (`pytest`, over `tests/`: lint, types, the docs, the agent files, the hooks,
the lookup of review findings, REVIEW.md). **Load the `blender-check` skill** (`.claude/skills/blender-check/SKILL.md`)
before running either: it has the commands.

**The whole suites run only once the reviews have converged.** Never start one before that: not for TDD, not after a
fix, not before a report, not between reviews, not for a refactor that every test goes through.

- **While working,** the agent that changes the code runs only the tests of its own work, by name, as often as useful:
  - those added or modified for the change, or for a refactor the existing tests nearest it. The final check runs the
    rest;
  - the tooling tests that read a file it changed, such as `.claude/settings.json`;
  - lint and types, always;
  - the docs tests, the ones that check the docs, with a change of Markdown, a comment or a docstring.
- **A review runs none,** the built-in `/code-review` included: what reading can't settle is settled as the
  `project-code-review` skill's Who settles what says.
- **The final check** is both suites whole, run by the `runner` agent: its commit and a branch of Markdown alone are in
  DECISIONS.md, Project rules, and what passes in the `blender-check` skill, When the final check fails. When it runs:
  the `project-code-review` skill, step 7.

**The Blender the user has open is theirs.** Tests and probes run only in a Blender that the agent started, without a
window. Only to check an interface may it have one (the `blender-check` skill, Checking the interface). No agent quits
the user's. The `mcp__blender__*` tools drive it: the lead uses them only when the user asks for something there, and no
subagent does. A user's `.blend` is read from a copy in the scratchpad.

### Delegating to subagents

The project's agents are defined in `.claude/agents/`: `analyst`, `reviewer`, `developer` and `runner`. Each loads
AGENTS.md and the user's memory index, `MEMORY.md` (not the memory files it links), but not the conversation. The memory
files are in `~/.claude/projects/<slug>/memory/`, where the slug is this repository's absolute path with each character
that isn't a letter or a digit turned into `-`. Each reports to the lead, which decides what comes next. When the lead
asks for its status with SendMessage, an agent answers with SendMessage to `main` in a line or two, what it is doing and
what is left, then goes on: SendMessage is for that answer only. The lead is the main session, the one that talks with
the user. Of these agents, only the `developer` starts others: `/simplify`'s cleanup agents on its own change, and
`analyst` agents for research or a web search. They report to the developer and start none. In a subagent, the messages
come from the agent that started it, not from the user. Where a file tells an agent to ask, tell or propose something to
the user, a subagent reports it to the lead, which asks the user. Where this file, or a rule or skill it points to,
waits for the user's word (the final check, a decision), the lead waits for it before the brief, and the brief says the
user gave it.

**The lead delegates by the `delegate` skill's table without asking the user first each time.** Before an expensive or
long unit starts, the lead still tells the user what it will cost, how long it will take and what comes back: from
outside, a long silent run and a runaway one look the same.

**The lead reads a thing itself when it knows in advance the output will be small:** a tiny file, a few known lines,
an output capped in the call. When it can't tell the size in advance, it asks an `analyst`. An analyst for a tiny
read costs more tokens than the context it saves. **Keep it yourself:**

- a handful of tool calls, or a lookup whose target is known;
- the read a claim depends on: the lines it quotes, which are known and small. Also the one measurement that settles a
  disagreement between two reports. The cost of reading is never a reason to skip it.

The lead never fetches or searches the web, even one known page: it always asks the `analyst`.

**Any other output of unknown size is capped in the call itself,** or measured first: a count (`grep -c`, `wc -l`),
`head` or `tail`, `-q`, `--stat` or `--shortstat`, `git log --oneline -20`, a tool's own limit parameter, or `wc -c`
before the read. When the answer needs more than that cap shows (many files, the history, a long log), ask the
`analyst`. Monitor too: its events land in the lead's context, so the lead filters its command to the few lines it
acts on. A log to read goes to the `analyst`, and waiting for an end is a background Bash that exits on it, which
wakes the lead as it ends (measured: the `delegate` skill, `.claude/skills/delegate/SKILL.md`, A long run).

**Hooks keep large reads out of the lead's context,** in every main session, and let a subagent's calls through. What
they refuse, what gets a note, their limits and the tools they watch: the docstring of `.claude/hooks/large_reads.py`.

`.claude/settings.json` also caps a successful command's output (`bashOutputMaxChars`), in the subagents too: the
figure, and what reaches the context past it, are in that docstring.

A command that outlives its timeout is moved to the background and keeps running (Claude Code's tools reference,
"Foreground commands that move to the background"). Stop it with TaskStop once you don't need it, and before you report.

**Before starting or resuming an agent, and before continuing the loop from PLAN.md (a session's start, a compaction),
load the `delegate` skill** (`.claude/skills/delegate/SKILL.md`): which agent does what, the lead's loop from PLAN.md
to the merge, what a brief holds, and how a changed agent file reaches the agents. Load it, like any skill, again
before following it when its file may have changed, or a compaction came, since it was loaded: the copy in the context
keeps the text as loaded, and a compaction may cut it short or drop it.
