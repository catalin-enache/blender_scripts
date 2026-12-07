---
name: address-review
description: 'Use when asked to fix, address or work through findings in REVIEW.md (one entry, a group, or "the next items"), or when the user decides on a finding. Each finding is handled test first: a test that fails and so confirms the bug, then the fix, then the test passing; a finding whose test passes without a fix is answered as false. Either way the lead checks the entry off in REVIEW.md with the resolution reported, once its evidence holds; what the user decides, if a reviewer could raise it again, goes in DECISIONS.md.'
---

# Addressing review findings

`REVIEW.md` (repo root, tracked in git) holds the findings; its format is the `project-code-review`
skill's `TEMPLATE.md`. This skill is how to resolve them. The test-first rule itself is in
AGENTS.md ("Start with the tests, always (TDD)"); this is the procedure.

## Pick the work

- **Read `DECISIONS.md` (repo root) first:** it holds what is already settled. If a finding or its fix
  goes against an entry, don't make the change: tell the user which decision it contradicts, with the evidence if its
  **Reopen if** now holds, and ask.
- An ID cited somewhere but missing from `REVIEW.md`: the file's header says how to get its entry.
- Take the entries named (by the user, or by the lead's brief), or the open ones in the review log's suggested order,
  most severe first. Group related entries (same file, same cause). The findings worked on together share their test
  runs (**All the findings' tests first, run together**, below): each finding gets its own test and its own fix, but
  not runs of its own.
- Read each entry, and the code at its location, before writing anything. The location may have
  moved since the review; find it by the quoted code.

## Show the plan first

Before changing anything, show the user the plan, one finding at a time: the finding in plain words, then how you plan
to fix or answer it. Say where a measurement could change the plan. Then wait for the user's answer, unless they have
already said to go ahead without one. During the lead's loop this step is skipped: by the developer, whose brief is the
plan, and by the lead fixing findings itself, since the loop runs without asking (the `project-code-review` skill, step
7). It applies when the user asks for findings to be fixed outside the loop. On a branch other than `main`, that work is
then a step of PLAN.md, which names the findings by ID and holds nothing else from the reviews (AGENTS.md).

The lead fixes no finding itself unless it is trivial, and every other goes to the developer, in the loop and outside
it. A finding is trivial when it is like a typo or a doc adjustment, and the lead estimates in advance that fixing it
costs the lead fewer tokens than a developer would. A finding goes to the developer when:

- its fix needs a test;
- the lead can't estimate the fix's cost in advance;
- the fix would cost the lead many tokens.

A finding on the text of an entry of REVIEW.md is the lead's too: it adds a note under that entry, and never rewrites it
(the `project-code-review` skill, step 5).

## All the findings' tests first, run together

The whole suites never run while findings are addressed (AGENTS.md, Running the tests). Each finding's tests run by
name instead. All the findings being addressed in one go (the ones the user named, or the batch in the plan) are
handled together:

1. **Write the findings' tests first** (step 1 below, for each finding), and no fix yet.
2. **Review the tests before running them,** as a reviewer would (step 6's lists apply to tests too).
3. **One failing run for all of them:** the findings' tests in one command per suite, the Blender tests by the words
   in their names (load the `blender-check` skill). Read each failure, as steps 1 and 2 say, before any fix.
4. **Measure with a scratch probe** what a fix needs measured in Blender first (step 3): temporary code of your own, as
   the `blender-check` skill's **How a probe runs** says. What it measures goes where the table in
   `.claude/rules/docs.md` says, with a test that measures it again.
5. **Fix everything** (step 3 for each finding), then run the same tests again (step 4), until every
   test passes.

## For each finding

1. **Reproduce it with a test that fails.**
    - A Blender script: a test in its `tests/` folder, which builds a small scene, runs the script and measures the
      result (`.claude/rules/blender-tests.md`).
    - The agents' tooling (hooks, `scripts/`, what the docs and agent files must hold): a test in `tests/`.
    - Run it, in the group's failing run, and **read the failure**. It must fail
      *because of the bug*: compare the failure with the entry's scenario. A test that fails for another reason (a typo,
      a broken query, a wrong fixture) proves nothing. Fix the test and run it again, still before the fix
      (**All the findings' tests first, run together**, point 3).
2. **If the test passes before any change, and it would see the bug, the finding is false** (not a bug, or not
   reproducible). How to tell whether it would: AGENTS.md, Start with the tests. Don't change the code to "fix" it:
    - keep the test as a guard;
    - write down why it doesn't happen, with the evidence (the passing test, the docs or
      behaviour that explain it);
    - report the entry's resolution as *not a bug* or *not reproducible* (step 7).

   If the code path is real but can't be triggered, a small defensive change is fine; say so.
3. **Fix the code**, as small as it can be, in the style of the code around it. Two things first, because skipping them
   is what made findings come back round after round in substance-designer-mcp, one case per round:
    - **Measure before fixing on Blender's behaviour.** When the fix depends on how Blender behaves (modifiers, shape
      keys, node groups, colour spaces, packing, the bake itself), first measure every case the code distinguishes (a
      flat value and a texture, an even and an uneven scale, a mesh with and without UVs...) in one scratch probe
      (**All the findings' tests first, run together**, point 4). Record what it measured where the table in
      `.claude/rules/docs.md` says, with its test, then write the fix for that table. Never fix the one case in the
      finding and leave the next case for the next review.
    - **Fix the pattern, not the instance.** Search for every other place with the same pattern: the other callers of
      the function, the same check or message elsewhere, the sibling map, setting or script. Fix each one that has the
      defect, with its test, and list what you searched and what you found under **Also covered** in the resolution,
      so the next reviewer can see the scope.
4. **Run the tests again: they must pass.** Only the tests of the group's findings, by name, with the others that
   AGENTS.md's While working lists (the commands: the `blender-check` skill, While working).

   If the final check later shows one of those tests failing, and failing alone too (the `blender-check` skill, When
   the final check fails), the finding is open again. The lead unchecks it and adds a note under its resolution
   saying what failed (the entry's earlier text stays). The developer fixes it, and the lead adds the new resolution
   below the note.
5. **Update the docs** the change touches, as the "Keeping the docs current" table of `.claude/rules/docs.md` says:
   the script's README.md, the explanation beside its setting, the header of the script. Add a new sentence only when an
   agent or a user needs it to act, and make it say exactly what its test measures, no more. Every claim is something
   the next review audits against its test.
6. **Review your own fix as a reviewer would, and repeat until nothing is left** (AGENTS.md, Review your own work).
   Before calling the finding done, read the whole change (code, test, docs) as the next review will. Beyond that list,
   reviews keep finding in fixes that were "done":
    - the same unguarded pattern a few lines away;
    - a test that passes without the fix through a comparison that any rule would satisfy, or hashes of data that
      differs run to run;
    - a test that leaves files or state behind for later tests;
    - a name or path in DECISIONS.md that the fix made stale.

   When a sentence claims more than its test measures, prefer narrowing the sentence to writing a stronger test, unless
   the extra claim is something an agent needs in order to act. For an entry marked generation 3 or later
   (`.claude/agents/reviewer.md`, Follow-up chains), narrowing the claim is the fix. Don't add a new check for it.
7. **Report the resolution, for the lead to assess and write in `REVIEW.md`** (the `project-code-review` skill,
   Resolving).
    - The resolution starts with one of the wordings REVIEW.md's header gives (TEMPLATE.md), and details can follow.
      It records no commit (the `project-code-review` skill, REVIEW.md: append or create). It answers:
        - **Test:** which test reproduced it (or showed it doesn't happen), and how it failed;
        - **Cause** (when fixed): why the code failed, the root cause rather than the symptom (for
          example "the normal map was read in the original's UVs after they were repacked");
        - **Fix** (when fixed): how it was fixed, what changed and where;
        - **Also covered** (when fixed): the same pattern searched for elsewhere, where, and what
          was found (fixed too, or not affected and why);
        - **Why not** (when false): why it doesn't happen, with the evidence;
    - **Won't fix is the user's decision.** The developer may propose one in its report, and the lead may propose one
      itself. The lead judges every proposal, its own included, against these criteria, which must all hold:
        - **The finding is real,** settled by reading or a probe. A false finding is *not a bug* or *not
          reproducible* instead.
        - **Fixing it is never worth it, not just "not now".** One of these applies:
            - the fix costs far more than the harm: a rare defect with a small effect, against much more code, a new
              moving part or slower runs. A very unlikely case whose fix needs complex code isn't even a finding (the
              `project-code-review` skill, step 4);
            - the fix goes against a choice of the user's;
            - it can't be fixed from this project: it is Blender's or Claude Code's own behaviour, and stating the limit
              where users or agents read it is all that can be done.
        - **It isn't work for later.** Work worth doing one day that the branch can't take on is a ROADMAP.md item
          instead, which closes the finding (**Moved to ROADMAP.md**, below).

      When **Fixing it is never worth it** fails, or the lead is unsure whether it holds, the finding is fixed, or moved
      to ROADMAP.md (below). A fix closes it for good, while a won't fix may add a DECISIONS.md entry that every later
      review checks (**Recording decisions**, below). When all hold, the lead tells the user at once, and the loop
      stops until they answer (the `delegate` skill, The loop is the lead's), since the finding stays open. The lead
      uses *won't fix* only once the user agrees, as `**Resolution: won't fix** (the user, <date>)` with its reason
      after it, then records it (below).
    - **Moved to ROADMAP.md is the user's decision too.** It closes a real finding whose fix is work worth doing one
      day, which the branch can't take on (the `delegate` skill, What looks like a ROADMAP proposal). A leftover in the
      branch's own code is fixed in the branch instead (the `delegate` skill, The loop is the lead's). The developer may
      propose the item in its report, and the lead may propose one itself. The lead asks the user at once, as for a
      won't fix, since the finding stays open until they answer. Once the user approves the item, the lead adds it to
      ROADMAP.md, citing the finding's ID, so `scripts/review_lookup.py` finds the entry after a cleanup. Then the lead
      checks the entry with `**Resolution: moved to ROADMAP.md** (item N, the user, <date>)`.

## Recording decisions

What goes in `DECISIONS.md`, and in which form, is in its introduction. How an entry gets there:

- **What the user decides goes in, if a reviewer could raise it again, with real weight (below):** their answer when
  asked to decide on a finding, or what they say about one unprompted: won't fix, a rule to follow from now on, one
  option out of several, how something should work. A choice that AGENTS.md, a rule or skill AGENTS.md points to, or
  the code's comments already answer stays in `REVIEW.md` and the code. It can come with a fix: a rule chosen over
  closing a finding as won't fix is both. It goes in when the user decides, not at a cleanup (the `cleanup-review`
  skill).
- **An entry is proposed only when it has real weight.** A choice the lead or the developer makes in the user's name, of
  how to do something, is proposed as an entry only with that weight. That choice takes the simplest way (AGENTS.md,
  Keep it simple). Where it is recorded depends on what it is about:
    - a choice on the reviews stays in `REVIEW.md` (AGENTS.md). The developer's, on a finding, goes in that finding's
      resolution, which the lead writes with the fix's commit;
    - an architectural choice outside the reviews, such as one on a step of the plan, goes in PLAN.md's section The
      lead's decisions (the `delegate` skill, PLAN.md). The lead copies there each such choice a developer's report
      gives.
- **A false finding stays in `REVIEW.md` only** (DECISIONS.md's introduction). If a reviewer raises it again after a
  cleanup, the test kept as its guard (step 2) is the evidence that settles it again.

For what goes in:

- **Add it** in the section it belongs to, in the format that file's introduction gives.
- **Names and paths are yours to keep current** (DECISIONS.md's introduction): when a change renames or moves the code
  or test an entry points at, update the entry. Never leave two entries that contradict each other.
- **If the user gave no reopen condition,** propose one in the entry and show them the entry, so they can
  correct it.
- **An ordinary fix doesn't go in:** the code and `REVIEW.md` record it.

## After a group

- Report per finding its resolution (step 7) and the result; say plainly which
  findings were false and why.
- The lead commits, `REVIEW.md` with the fixes it records (AGENTS.md, Reviews go in REVIEW.md).
- New problems found along the way are reported with their evidence, not silently fixed. The lead settles each (the
  `project-code-review` skill, Who settles what), then writes it as a new entry (that skill's rules: append, the next
  free ID, the header's **Last used**) or rejects it. Every developer run gets a row in the table by model, with its
  tokens and time, and its new findings count there (TEMPLATE.md, Reviews by model).
- Work that isn't a finding (a follow-up, an idea) is first tried in the branch (the `delegate` skill, What looks like
  a ROADMAP proposal): report it for a fix or a step there. Only for that rule's valid reasons, propose it to the user
  for `ROADMAP.md` in your report. A leftover in the branch's own code is reported for a fix in the branch instead (the
  `delegate` skill, The loop is the lead's). When the lead asks the user about the proposals: that section too.
