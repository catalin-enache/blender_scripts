# PLAN.md: the branch `<branch>`

<!-- The template of a branch's PLAN.md (AGENTS.md, Every branch has a PLAN.md; the `delegate` skill, PLAN.md).
It has these five sections, in this order, and no other. The reviews' records stay out of the plan (AGENTS.md). Drop
every comment like this one from the plan itself. -->

*What the branch delivers, in two or three sentences: the user's request, and what it leaves as it is.*

## Where things stand

<!-- Where the work is now: what is done, what runs now, what comes next. When the lead replaces it: AGENTS.md. -->

- ***State.*** *One or two sentences.*
- **Now:** *What runs, or what the lead does next.*

## Steps

Every step of the branch, in order: `[x]` done, `[ ]` left.

<!-- Every step, numbered from the first, its number written beside its checkbox, as `- [x] **1.**`, so that every
viewer shows it. A step done is checked, never removed. A step in full detail: what is built, where, and what shows
it works. One that runs now is marked **Under way.** How a step joins after the approval: the `delegate` skill,
PLAN.md. -->

- [x] **1.** *A step done.*
- [ ] **2.** **Under way.** *The step that runs now.*
- [ ] **3.** *A step left.*
- [ ] **4.** The final check, when the user asks for it (AGENTS.md, Running the tests).
- [ ] **5.** The last commit (the `delegate` skill, The merge).
- [ ] **6.** The squash merge into `main`, then the push, each on the user's word (the `delegate` skill, The merge).

## Waiting for the user

<!-- Every question for the user (AGENTS.md, Every branch has a PLAN.md), every proposal of a ROADMAP.md item or of a
new step, and every check that only a person can do, from the developer's report. Which ones, and when the lead asks
them: the `delegate` skill, The lead's loop. Each with its options and what the lead would do. An answered one moves to
Answered by user. "None now." when there is none. -->

**Question *N*, *what it is about*.** *The question.*
- ***Option.*** *What it means.*
- ***Option.*** *What it means.*

*The lead: what it would do, and why.*

**Proposal *N*, *a ROADMAP.md item or a new step*.** *What it is, and why.*

**Check *N*, *what it is about*.** *What the user looks at or tries, and what it should show.*

## Answered by user

<!-- Every question, proposal and check the user answered, moved from Waiting for the user: what was asked, and the
user's answer quoted word for word with its date. For a check, the answer is what the user found. An answer that changes
a step is quoted in that step too (the `delegate` skill, PLAN.md). "None yet." when there is none. -->

**Question *N*, *what it is about*.** *The question.*
- *The user, YYYY-MM-DD:* "*The answer, word for word.*"

**Check *N*, *what it is about*.** *What the user looked at or tried.*
- *The user, YYYY-MM-DD:* "*What they found, word for word.*"

## The lead's decisions

<!-- Grouped by topic. The user reads them when the reviews converge (the `project-code-review` skill, step 7). -->

Each architectural choice the lead took in the user's name, with its reason. The user can change any of them. The
choices on the reviews are in REVIEW.md, and no history of the reviews is kept here.

***Topic***
- *The choice, and why.*
