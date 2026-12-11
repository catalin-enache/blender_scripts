---
name: delegate
description: Use in this repository before starting or resuming an agent (the Agent tool, or SendMessage), as the lead or as the developer starting an analyst, and before continuing the loop from PLAN.md (a session's start, a compaction) or while the lead runs it. Says which agent does what, the lead's loop (writing PLAN.md, what stops it for the user, what looks like a ROADMAP proposal, an agent that stops to ask, a long run's timer, what comes back, the merge), what the brief gives the agent (the objective, the read set, the precedents, a developer's acceptance criteria, a reviewer's claim), since the brief is its only context about the task, and how a changed agent file reaches the agents.
---

# Delegating: which agent, the lead's loop, the brief

AGENTS.md, Delegating to subagents, says who reports to whom, what the lead reads itself and where its hooks' rules are.
This skill holds the rest.

## Which agent for what

| Agent | What to give it |
|---|---|
| `analyst` | What its description names. Also a conclusion of the lead's to check (below) |
| `reviewer` | An area or a diff to review, through the `project-code-review` skill |
| `developer` | What its description names. One runs at a time: two would edit the same files |
| `runner` | What its description names |

Claude Code shows the lead each agent's description, from its file in `.claude/agents/`, beside the Agent tool.

**The `analyst` and the `reviewer` only read, by their instructions:** their files say which commands their Bash may
run, and no hook enforces it (DECISIONS.md, No agent has a write guard).

**Pass `model` on an Agent call only when the user asks for another model for that run.** The Opus rounds after the last
step, on the entire branch and on its fixes, are the exception (the `project-code-review` skill, step 7). Otherwise the
agent's file decides. The models are the user's choice of cost, so a change of an agent's default model is proposed to
the user first.

## The lead's loop

**PLAN.md** (AGENTS.md, Every branch has a PLAN.md): when the user asks for work and there is no plan for it, make the
branch, research the work first, with analysts, and write the plan from [PLAN_TEMPLATE.md](PLAN_TEMPLATE.md), in this
folder: every step the work will follow, one by one, in order. The loop runs only once the user has approved the plan.

**After the approval, the lead adds no step of its own.** It proposes one in Waiting for the user, asks the user at
once, and adds it only once the user approves it. The rest of the loop goes on meanwhile. What the user asks for later
joins the plan, as a step or a change of one, before it is built. So does a user's answer that changes a step: the step
quotes it with its date, as Answered by user does. On a branch whose work isn't the workflow, the user's new rules on
the workflow join one step of their own, at the start or at the end, not the rounds' fixes. Otherwise the lead only
keeps the plan current at each commit, in the template's form: the steps done checked off, where things stand, the
questions, proposals and checks waiting for the user and those the user answered, and its architectural decisions. The
reviews' records stay out of it (AGENTS.md). PLAN.md is the branch's memory and dies with the branch. It is committed on
the branch, as the final check wants a clean tree, but never enters `main`.

**The loop is the lead's.** The developer implements a step of PLAN.md, or REVIEW.md findings. The lead has the work
reviewed after a step, or after a group of small steps it judges together, and gives the developer the findings it
writes, but for a trivial one (the `address-review` skill, Show the plan first), round after round, until the reviews
converge (the `project-code-review` skill, step 7). The lead decides alone all but what is the user's. It records a
choice on the reviews in REVIEW.md, and an architectural one in PLAN.md, The lead's decisions, each with its reason
(AGENTS.md; the `address-review` skill, Recording decisions). One of its own decisions: a leftover in the branch's own
code is fixed in the branch. What stops the loop for the user:

- a change to what the branch delivers: a job, a setting or a behaviour a user sees, beyond the plan;
- anything touching the Blender the user has open or their other files outside the repository, and changing or saving
  their `.blend` files. Reading a `.blend` from a copy in the scratchpad doesn't stop it, nor a copy of its textures'
  folder when they aren't packed (the `blender-check` skill, How a probe runs);
- the final check, the merge, a push or a release of the plugin;
- a change of the agents' models, or a cost far over what the lead announced;
- a new agent file, or a change of an agent's tools, model, preloaded skills or effort, once the next work needs that
  agent: only the agents started after the user's next message have it (**How changes reach the agents**, below);
- a won't fix that meets the `address-review` skill's criteria (step 7), since its finding stays open until the user
  answers;
- a finding to move to ROADMAP.md instead of a fix (the `address-review` skill, step 7), since it stays open until the
  user answers;
- any other decision of the user's that blocks the next step.

In doubt whether a decision is its own, the lead asks the user at once. A decision of the user's that doesn't block the
next step waits in PLAN.md, Waiting for the user: a DECISIONS.md entry, a ROADMAP.md item the branch can't take on
(**What looks like a ROADMAP proposal**, below). The lead asks them together when it tells the user the reviews
converged, and adds what the user approves. Independent agents start in one message. During the loop, analysts answer
what needs reading across many files and do the developer's research, but add no detail to a step. No review starts
while the developer edits.

**What looks like a ROADMAP proposal,** a finding included, is first tried in the branch, at every stage of it:
planning, implementation, review and addressing findings. Otherwise ROADMAP.md would fill as fast as it empties. The
lead has it done there, as a fix, or proposes it as a new step of PLAN.md (**PLAN.md**, above). A fix that changes
what the branch delivers stops the loop for the user's word, as the list of what stops the loop says (above). The idea
becomes a ROADMAP.md proposal only for a valid reason, and only the user approves it (ROADMAP.md's header):

- it makes too many changes unrelated to the branch;
- it is too complex for the branch's focus.

Such an idea is proposed only if it makes much sense. An idea that doesn't is neither done nor proposed (AGENTS.md, Keep
it simple). A ROADMAP.md proposal that isn't a finding waits for the report that the reviews converged, as the
`project-code-review` skill's step 8 says. A finding to move to ROADMAP.md is asked at once, as the list of what stops
the loop says.

**An agent that stops to ask** (the developer's triage, a missing criterion, a change to the plan, a decision only the
user can take) ends with its report. The lead brings back the answer with SendMessage to that agent, which goes on with
its context: a new agent would have only its brief (the Agent tool's description). A round of fixes resumes the same
developer while its context helps; a new step starts a new one.

**A long run** of the developer or the runner gets a timer: one background command per run, started with the run, which
ends after about 20 minutes. The final check always gets one, however short it is expected to be. When the timer ends
and the run is still going, the lead asks the agent for its status with SendMessage, tells the user, and starts the
timer again. The lead's line to the user then, like the cost it announces before a long unit (AGENTS.md, Delegating to
subagents), asks nothing and stops nothing. So it isn't one of the messages that wait for the convergence, which are
about decisions (**The loop is the lead's**, above). When the run ends first, the lead stops the timer with TaskStop.
The developer and the runner answer as AGENTS.md's Delegating to subagents says. Measured 2026-11-19: a runner told to
answer `main` did, and its answer reached the lead within seconds. The lead's question moved the runner's foreground
command to the background without stopping it. A background `sleep 120` woke the lead when it ended.

**What comes back is evidence, not a verdict:**

- a claim like "every other bake does X" is a hypothesis: count the cases before it changes anything;
- to trust a conclusion, ask two analysts the same question with the same prompt, at the same time. Agreement is a
  complete result, and a disagreement is settled by measuring it. To cover more ground, split the scope across them
  instead;
- the developer's report, after the steps of its Before reporting done (`.claude/agents/developer.md`): the lead reads
  it and the change's size, not the diff: `git diff --stat <last reviewed commit>`, with `git status --short` for the
  new files. The reviewers read the diff, and the lead the lines each suspicion quotes (the `project-code-review`
  skill).

**The merge** into `main` is a squash, on the user's word, once the final check passed. The lead writes the squash
merge's message. It says what the branch delivers, and names none of the plan's steps or units, which the branch's own
commit messages name. The loop stops when the reviews converge, and the lead reports to the user: the final check, the
merge, the push and any new branch each wait for the user's word. A squash takes the branch's whole tree. So what must
outlast the branch is in DECISIONS.md or ROADMAP.md before the final check: the lead proposes it when the reviews look
converged and adds what the user approves (**The loop is the lead's**, above). After the final check, the lead lists or
counts each test that failed at random (ROADMAP.md, Tests that failed at random), checks off the ROADMAP.md item that
the developer reported its work finished, if any (ROADMAP.md's header), and deletes PLAN.md, in one last commit, which
needs only the docs tests. After the squash commit, the lead deletes the branch's local copy with `git branch -D
<branch>`, once `git diff <branch> main` prints nothing. If the diff prints anything, the lead keeps the branch and
tells the user. Git doesn't count a squashed branch as merged, so `git branch -d` refuses to delete it. The lead deletes
the branch's copy on GitHub only on the user's word, like a push (AGENTS.md).

## The brief

**The brief is the agent's only context about the task.** Don't paste what AGENTS.md says: the agent has it, as the
session last loaded it, so add only the rules edited since (How changes reach the agents, below). Give it what only
the conversation holds:

- the objective: one outcome;
- the read set: the files it needs;
- every precedent by path. A precedent no file can be cited for doesn't exist: don't assert it;
- for the developer, acceptance criteria: at least one of the unit's own, mechanically verifiable (a named test
  passing, a probe exiting 0), beside those always among them, the steps of `.claude/agents/developer.md`'s Before
  reporting done;
- the `.blend` it may work on, if the unit needs one: a copy in the scratchpad, never the user's file (the
  `blender-check` skill, How a probe runs);
- for a review, or a check of the lead's own conclusion: the code and the claim, never a verdict or the lead's
  confidence (`.claude/agents/reviewer.md`, Review blind, says why). For a step of PLAN.md, or a group of steps, the
  claim is what the `project-code-review` skill's step 3 gives.

## How changes reach the agents

**How changes reach the agents** (`.claude/agents/*.md`): a new or edited agent file reached the agents started after
the user's next message, not those started before that message. Measured in the 2026-11-18 session, Claude Code 2.1.326:
a reviewer started 85 s after its new file was written got "Agent type 'reviewer' not found", and an analyst and a
reviewer started 2 to 4 minutes after their files were edited had the old tools. Claude Code's docs (sub-agents, Write
subagent files) say instead that the next delegation uses the new definition. `/agents` only prints that its wizard was
removed (the user ran it, 2026-11-18). So when only an agent's instructions changed, the lead starts it, or resumes it
with SendMessage, with a brief or message that has it read its file (`.claude/agents/<name>.md`) from disk first and
follow it. A new agent file, or a change of an agent's tools, model, preloaded skills or effort, takes an agent started
after the user's next message. When the next work needs that agent, the lead asks the user, in one line, for a message
to go on. Until then the loop goes on, as the request is no decision. An edited skill's text, unlike an agent file,
reaches an agent that preloads it (`skills:`) started in the same turn: a marker line added to the runner's preloaded
skill was in a runner's context, quoted without a tool call (measured 2026-11-20). AGENTS.md and the user's memory
index, `MEMORY.md`, reach an agent as the session last loaded them, not as edited since: three reviewers got AGENTS.md
from before the session's latest edits, which a compaction had loaded (measured 2026-11-19), and a reviewer got the
index without a memory saved that day (2026-12-04). After editing AGENTS.md or saving a memory, put what is new in the
brief of the agents started before the session loads them again. A rule loads once per agent, and a skill's copy in the
context keeps the text as loaded (AGENTS.md, Working on this project). So the message that resumes an agent names what
changed in the rules, the skills and DECISIONS.md since its last report.
