"""The project's subagents (`.claude/agents/`): each one parses and names only tools and skills that exist, and only the
developer starts agents. The agents that only read get no tool that writes, and none gets a tool that drives the Blender
the user has open. The models and the effort are the user's choice of cost. Each skill's description is one line that
YAML reads as written. The rules of the review process and of the lead's loop keep their wording (AGENTS.md, Every new
feature or fix comes with a test)."""

import functools
import re
from pathlib import Path

import pytest
from docs_text import (
    agent,
    agents_md,
    flat,
    read,
    reads_as_written,
    rule,
    section,
    skill,
    unwrapped,
    without_frontmatter,
)

from conftest import ROOT

AGENTS = Path(ROOT, ".claude", "agents")
SKILLS = Path(ROOT, ".claude", "skills")

# PyCharm's tools that only read (`.claude/rules/python.md`: navigating and checking code)
PYCHARM_READS = {
    "mcp__pycharm__" + name
    for name in (
        "search_symbol",
        "get_symbol_info",
        "analyze_calls",
        "get_file_problems",
        "search_text",
        "search_regex",
        "search_file",
        "read_file",
        "list_directory_tree",
        "lint_files",
        "get_project_dependencies",
    )
}
BUILT_IN_READS = {"Read", "Grep", "Glob", "WebFetch", "WebSearch"}
READS = BUILT_IN_READS | PYCHARM_READS
BUILT_IN = BUILT_IN_READS | {"Agent", "Bash", "Edit", "Write", "Skill", "TaskStop", "SendMessage"}

# Every agent, whether it only reads, and its model and effort, the user's choice (the `delegate` skill, Which agent for
# what). A new agent file fails here until its job is decided
ONLY_READS = {"analyst": True, "reviewer": True, "developer": False, "runner": False}
RUNS_ON = {
    "analyst": ("sonnet", "xhigh"),
    "reviewer": ("sonnet", "xhigh"),
    "developer": ("opus", "xhigh"),
    "runner": ("sonnet", "high"),
}

Fields = dict[str, str | list[str]]


def _frontmatter(path: Path) -> Fields:
    """The fields of an agent's or a skill's frontmatter: the value on the key's line, or else the lines indented under
    the key, each without its first two spaces. A line it doesn't know fails, an indented one under a value too."""
    found = re.match(r"---\n(.*?)\n---\n", path.read_text(encoding="utf-8"), re.S)
    assert found, "%s has no frontmatter" % path.name
    fields: Fields = {}
    key = ""
    lines: list[str] = found.group(1).split("\n")
    for line in lines:
        block = fields.get(key)
        if line.startswith("  ") and isinstance(block, list):
            block.append(line[2:])
            continue
        field = re.fullmatch(r"([\w-]+):(?: (.+))?", line)
        assert field, "%s: a line the frontmatter reader doesn't know: %r" % (path.name, line)
        named: str = field.group(1)  # a fresh local: a reassigned one would take group's `str | Any`
        value: str | None = field.group(2)
        key = named
        fields[key] = value.strip() if value is not None else []  # YAML skips the spaces around a value
    return fields


@functools.cache
def _agents() -> dict[str, Fields]:
    return {path.stem: _frontmatter(path) for path in sorted(AGENTS.glob("*.md"))}


def _body(name: str) -> str:
    """The text of the agent `name`'s file after its frontmatter, with its whitespace made single spaces."""
    return flat(without_frontmatter(agent(name)))


def _tools(name: str) -> set[str]:
    tools = _agents()[name]["tools"]
    assert isinstance(tools, str), "tools as one line, separated by commas"
    return {tool.strip() for tool in tools.split(",")}


def test_every_agent_has_its_job_decided() -> None:
    assert set(_agents()) == set(ONLY_READS) == set(RUNS_ON)
    # and README.md's table of the agents and AGENTS.md's list of them name the same ones
    in_readme: set[str] = set(re.findall(r"(?m)^\| `(\w+)` \|", read("README.md")))
    assert in_readme == set(_agents())
    listed = re.search(r"The project's agents are defined in `\.claude/agents/`: (.*?)\. ", flat(agents_md()))
    assert listed
    in_agents_md: set[str] = set(re.findall(r"`(\w+)`", listed[1]))
    assert in_agents_md == set(_agents())


@pytest.mark.parametrize("name", sorted(ONLY_READS))
def test_an_agent_parses_and_runs_on_its_model(name: str) -> None:
    fields = _agents()[name]
    assert fields.get("name") == name
    for key in ("description", "tools", "model", "effort"):  # without tools, an agent gets every tool the session has
        value = fields.get(key)
        assert isinstance(value, str) and value, "%s: no %s" % (name, key)
        assert reads_as_written(value), "%s: YAML reads its %s otherwise: quote it" % (name, key)
    assert (fields["model"], fields["effort"]) == RUNS_ON[name]


@pytest.mark.parametrize(
    "value, as_written",
    [
        ("Reviews code", True),
        ("Read, Grep, mcp__pycharm__*", True),
        ("Reads C# too", True),  # a `#` ends the value only after a space
        ("'Reviews: code'", True),
        ('"Reviews #1 first"', True),
        ("'Reviews the user''s code'", True),  # a quote doubled, in single quotes
        ('"Reviews \\"code\\" first"', True),  # a quote escaped, in double quotes
        ("'Reviews the user's code'", False),  # YAML ends the value at a lone quote of its kind
        ('"Reviews "code" first"', False),
        ("Reviews: code", False),
        ("Reviews code #1 first", False),  # the rest is a comment
        ("Reviews code:", False),
        ("`analyst` reads", False),  # a first character YAML reads as an indicator
        ("*the* reviewer", False),
        ("&anchor", False),
        ("!tag", False),
        ("[a, b]", False),
        ("{a: b}", False),
        ("- a list", False),
        ("| a block", False),
        ("> a block", False),
        ("@reserved", False),
        ("%reserved", False),
    ],
)
def test_the_frontmatter_check_refuses_what_yaml_reads_otherwise(value: str, as_written: bool) -> None:
    assert reads_as_written(value) == as_written


def _skills() -> list[str]:
    """The names of the skills: the folders in `.claude/skills`, hidden ones left out."""
    return sorted(path.name for path in SKILLS.iterdir() if not path.name.startswith(".") and path.is_dir())


def _check_description(path: Path) -> None:
    """Fails unless the skill file at `path` has its description on one line that YAML reads as written."""
    name = path.parent.name
    value = _frontmatter(path).get("description")
    assert isinstance(value, str) and value, "%s: the description must stay on the one line" % name
    assert reads_as_written(value), "%s: YAML reads the description otherwise: quote it" % name


@pytest.mark.parametrize("name", _skills())
def test_a_skills_description_is_one_valid_line(name: str) -> None:
    """Wrapped over two lines, the `: ` in address-review's description wasn't valid YAML, and the skill list
    fell back to the file's first heading, so agents no longer saw when to use the skill."""
    _check_description(SKILLS / name / "SKILL.md")


def test_the_description_check_sees_past_the_spaces_before_a_value(tmp_path: Path) -> None:
    # YAML refuses the backtick that starts the value, after the spaces it skips
    path = tmp_path / "SKILL.md"
    path.write_text("---\ndescription:  `analyst` reads\n---\n", encoding="utf-8")
    with pytest.raises(AssertionError, match="quote it"):
        _check_description(path)


def test_the_description_check_refuses_a_description_wrapped_onto_a_second_line(tmp_path: Path) -> None:
    # its first line reads as written, and YAML refuses the `: ` of the second
    path = tmp_path / "SKILL.md"
    path.write_text(
        "---\ndescription: Use it to bake the maps\n  of a collection: colour and normals.\n---\n", encoding="utf-8"
    )
    with pytest.raises(AssertionError, match="doesn't know"):
        _check_description(path)


@pytest.mark.parametrize("name", sorted(ONLY_READS))
def test_every_tool_an_agent_names_exists_and_none_drives_the_users_blender(name: str) -> None:
    assert _tools(name) - BUILT_IN - PYCHARM_READS <= {"mcp__pycharm__*"}


@pytest.mark.parametrize("name", sorted(ONLY_READS))
def test_only_the_developer_starts_agents(name: str) -> None:
    assert ("Agent" in _tools(name)) == (name == "developer")


@pytest.mark.parametrize("name", sorted(name for name, reads in ONLY_READS.items() if reads))
def test_an_agent_that_only_reads_gets_only_tools_that_read(name: str) -> None:
    tools = _tools(name)
    assert tools <= READS | {"Bash", "TaskStop"}
    # it searches with grep and find (its file says why)
    assert "Bash" in tools, "%s has no Bash to search with" % name
    # (DECISIONS.md, No agent has a write guard)
    assert "hooks" not in _agents()[name]
    assert "Nothing enforces it" in _body(name)


def test_the_analyst_reads_the_web_with_curl_a_plain_get_that_writes_and_sends_nothing() -> None:
    # `substance-designer-mcp`'s analyst has no `curl`: a difference made on purpose. The reviewer, which reads no web,
    # has none
    analyst = _body("analyst")
    for said in (
        "- `curl`, for a plain GET (The web, below). Cap its output as any output of unknown size is capped (AGENTS.md,"
        " Delegating to subagents).",
        "`curl` writes nothing and sends nothing:",
        "- no `-o` or another option that writes a file;",
        "- no request that sends data, such as with `-d`, `-F` or an `-X` other than GET;",
        "- no credentials, cookies or headers of the user's.",
        "Read a page with WebFetch, and with `curl` a public page or file that WebFetch can't return whole,",
        "Put no detail of the user or of this project in a query or a URL.",
    ):
        assert said in analyst, said
    assert "curl" not in _body("reviewer")


@pytest.mark.parametrize("name", sorted(ONLY_READS))
def test_only_the_agents_of_long_runs_can_answer_the_lead(name: str) -> None:
    # the `delegate` skill, A long run
    assert ("SendMessage" in _tools(name)) == (name in ("developer", "runner"))


def test_agents_md_says_how_an_agent_answers_the_lead_and_stops_a_command() -> None:
    # the agents with SendMessage find in AGENTS.md how to answer, and those with Bash how to stop a command moved to
    # the background (Delegating to subagents)
    text = flat(agents_md())
    assert "SendMessage is for that answer only" in text
    assert "SendMessage to `main`" in text, "a question may not name its sender"
    assert "moved to the background" in text and "Stop it with TaskStop" in text


@pytest.mark.parametrize("name", sorted(ONLY_READS))
def test_an_agent_with_bash_can_stop_a_command_moved_to_the_background(name: str) -> None:
    assert {"Bash", "TaskStop"} <= _tools(name)


def test_every_skill_an_agent_preloads_exists() -> None:
    for name, fields in _agents().items():
        for item in fields.get("skills", []):
            assert item.startswith("- "), "%s: skills as a list, one per line" % name
            assert Path(SKILLS, item[2:], "SKILL.md").is_file(), "%s preloads %s, which is no skill" % (name, item[2:])
    # the runner reaches the suites' commands and the crash procedure only through the skill its file preloads
    assert "- blender-check" in _agents()["runner"]["skills"]


def test_the_frontmatter_reader_reads_blocks_and_refuses_what_it_doesnt_know(tmp_path: Path) -> None:
    path = tmp_path / "a.md"
    path.write_text("---\nname: a\ntools: Read, Grep\nskills:\n  - blender-check\n---\nBody\n", encoding="utf-8")
    assert _frontmatter(path) == {"name": "a", "tools": "Read, Grep", "skills": ["- blender-check"]}
    path.write_text("---\nname: a\nallowed-tools: Read\n---\n", encoding="utf-8")  # a skill's key may have a hyphen
    assert _frontmatter(path) == {"name": "a", "allowed-tools": "Read"}
    path.write_text("---\nname:  a \n---\n", encoding="utf-8")  # YAML reads a value without the spaces around it
    assert _frontmatter(path) == {"name": "a"}
    path.write_text("---\nname: a\n  nested: b\n---\n", encoding="utf-8")
    with pytest.raises(AssertionError, match="doesn't know"):
        _frontmatter(path)


def test_the_delegate_skill_says_what_to_give_each_agent() -> None:
    # a new agent file fails here until the lead's routing table has a row for it, and a row for no agent fails too
    routing = section(skill("delegate"), "## Which agent for what")
    rows: set[str] = set(re.findall(r"^\| `(\w+)` \|", routing, re.M))
    assert rows == set(ONLY_READS)


TEMPLATE = (".claude", "skills", "project-code-review", "TEMPLATE.md")
PLAN_TEMPLATE = (".claude", "skills", "delegate", "PLAN_TEMPLATE.md")


def _paragraph(name: str, label: str) -> str:
    """The paragraph of the skill `name` that starts at the bold `label`, flat."""
    return flat(skill(name).split(label, 1)[1].split("\n\n")[0])


def _review_step(number: int) -> str:
    """The review skill's step `number`, flat: from its number to the next step, or to the next section."""
    found = re.search(r"(?ms)^%d\. \*\*.*?(?=^%d\. |^## )" % (number, number + 1), skill("project-code-review"))
    assert found, "the review skill's step %d" % number
    return flat(found[0])


def _stop_list() -> str:
    """The `delegate` skill's list of what stops the loop for the user, flat."""
    return flat(skill("delegate").split("What stops the loop for the user:", 1)[1].split("\n\nIn doubt", 1)[0])


def _crashed_or_hung() -> str:
    """The `blender-check` skill's section When a Blender crashed or hung, flat."""
    return flat(section(skill("blender-check"), "## When a Blender crashed or hung"))


def test_the_delegate_skill_says_how_an_edited_agent_file_reaches_an_agent() -> None:
    edited = _paragraph("delegate", "**How changes reach the agents** (")
    for said in ("or resumes it with SendMessage", "tools, model, preloaded skills or effort, takes an agent started"):
        assert said in edited, said
    stops = "a change of an agent's tools, model, preloaded skills or effort, once the next work needs that agent"
    assert stops in _stop_list()


def test_the_runner_reads_a_suites_own_file() -> None:
    # a suite's task holds only its PID: the suite's output is in the file its command writes to
    assert (
        "read that file, or for a suite, the file its command writes to (the `blender-check` skill, The suites)."
        in _body("runner")
    )


def test_a_squashed_branchs_local_copy_is_deleted_once_it_matches_main() -> None:
    # as in substance-designer-mcp: the local copies of merged branches don't pile up
    merge = _paragraph("delegate", "**The merge**")
    for said in (
        "After the squash commit, the lead deletes the branch's local copy with `git branch -D <branch>`, once"
        " `git diff <branch> main` prints nothing.",
        "If the diff prints anything, the lead keeps the branch and tells the user.",
        "Git doesn't count a squashed branch as merged, so `git branch -d` refuses to delete it.",
        "The lead deletes the branch's copy on GitHub only on the user's word, like a push (AGENTS.md).",
    ):
        assert said in merge, said


def test_a_release_goes_on_github_only_on_the_users_word_as_a_push_does() -> None:
    # the release is public, as the repository is
    assert (
        "Push, merge into `main`, or release the plugin on GitHub (`scripts/build_plugin.py --release`), only when the"
        " user asks; the repository is public." in flat(agents_md())
    )
    assert "\n- the final check, the merge, a push or a release of the plugin;\n" in skill("delegate")


def test_the_delegate_skill_says_how_a_long_run_is_timed() -> None:
    # one timer per long run, stopped when the run ends first, and the answer measured. The final check always gets
    # one: nothing else wakes the lead or the runner when a suite hangs outside any test, as it starts or quits
    run = _paragraph("delegate", "**A long run**")
    for said in (
        "one background command per run",
        "The final check always gets one, however short it is expected to be.",
        "TaskStop",
        "answer `main`",
        "Measured 2026-11-19",
    ):
        assert said in run, said


def test_a_finding_moved_to_roadmap_md_has_its_wording_and_stops_the_loop() -> None:
    # a real finding whose fix is work for later, outside the branch's scope, becomes a ROADMAP.md item once the user
    # approves it. The item cites the finding's ID, and the entry is checked with a wording of its own. The lead asks at
    # once, as for a won't fix, since the finding stays open until the user answers
    address = flat(skill("address-review"))
    for said in (
        "`**Resolution: moved to ROADMAP.md** (item N, the user, <date>)`",
        "**Moved to ROADMAP.md is the user's decision too.**",
        "a ROADMAP.md item instead, which closes the finding (**Moved to ROADMAP.md**, below)",
        "The lead asks the user at once, as for a won't fix, since the finding stays open until they answer.",
    ):
        assert said in address, said
    delegate = flat(skill("delegate"))
    assert (
        "a finding to move to ROADMAP.md instead of a fix (the `address-review` skill, step 7), since it stays open until"
        " the user answers" in delegate
    )
    assert "A finding to move to ROADMAP.md is asked at once" in delegate
    assert "and the findings they moved to ROADMAP.md" in _review_step(7)
    assert "**Moved to ROADMAP.md:** does the item it names cite the finding's ID?" in _body("reviewer")


def test_a_wont_fix_is_the_users_decision_asked_at_once() -> None:
    # it is asked when its criteria hold and recapped at the convergence. A decision that doesn't block the next step
    # waits in PLAN.md
    delegate, address = flat(skill("delegate")), flat(skill("address-review"))
    for text in (delegate, _review_step(8)):
        assert "waits in PLAN.md, Waiting for the user" in text
    assert (
        "a won't fix that meets the `address-review` skill's criteria (step 7), since its finding stays open"
        in delegate
    )
    for said in (
        "**Won't fix is the user's decision.**",
        "the lead may propose one itself",
        "**The finding is real,**",
        '**Fixing it is never worth it, not just "not now".**',
        "**It isn't work for later.**",
        "or the lead is unsure whether it holds, the finding is fixed",
        "When all hold, the lead tells the user at once, and the loop stops until they answer",
    ):
        assert said in address, said
    assert "When the user refuses it" not in address
    assert "It also recaps the won't fixes the user agreed during the loop" in _review_step(7)


def test_sonnet_rounds_review_each_step_and_opus_rounds_the_entire_branch() -> None:
    # Sonnet rounds review each step, and Opus rounds the entire branch after the last, the first of them able to
    # converge. The paragraph on `model` points to step 7, the flow's one home
    rounds = _review_step(7)
    for said in (
        "a Sonnet round reviews the step's diff",
        "The step's reviews are then done, and the loop goes on with the next step",
        'an Opus round, the lead passing `model: opus` on each Agent call, reviews "the entire branch diff against main"',
        "an Opus round reviews the entire branch again",
        "when an Opus round of the entire branch looks converged, the first such round included",
    ):
        assert said in rounds, said
    # wording step 7 no longer has
    for gone in ("any change goes to a review", "joins the loop", "one that `main` has too", "none open in"):
        assert gone not in rounds, gone
    model = _paragraph("delegate", "**Pass `model`")
    assert "only when the user asks for another model for that run" in model
    assert (
        "The Opus rounds after the last step, on the entire branch and on its fixes, are the exception (the"
        " `project-code-review` skill, step 7)" in model
    )


def test_a_few_lows_drive_no_review_round() -> None:
    converged = re.search(r"(?s)\*\*A round looks converged\*\*.*?(?=\n   - )", skill("project-code-review"))
    assert converged, "the review skill's step 7, where a round looks converged"
    text = flat(converged[0])
    assert "when its findings are only Lows" in text
    assert "or none, on code, tests or docs alike" in text
    assert "The developer fixes them in one batch, with no new round" in text
    assert "What counts is the findings, not the number of review rounds." in text


def test_every_fix_starts_with_a_failing_test_and_a_late_follow_up_only_narrows() -> None:
    assert "1. **Reproduce it with a test that fails.**" in skill("address-review")
    agents = flat(agents_md())
    assert "and a fix of their instructions one that pins the rule" in agents
    assert (
        "A late follow-up adds no check when its fix only narrows a claim (`.claude/agents/reviewer.md`, Follow-up"
        " chains)." in agents
    )
    for text in (agents, flat(skill("address-review"))):
        assert "instructions alone" not in text
    chains = flat(section(agent("reviewer"), "## Follow-up chains"))
    assert "Generation 3 or later, Low or Low-medium, and only about tests or docs" in chains
    assert "It never adds a check or makes one stronger" in chains
    assert "generation 5" not in flat(section(skill("project-code-review"), "## Follow-up chains"))


def test_a_sentence_is_reported_only_when_it_misleads() -> None:
    # a sentence that misleads no one is no suspicion, and no batch of wording goes to the developer
    hunt = flat(section(agent("reviewer"), "## What to hunt for"))
    assert (
        "**A sentence is reported only when it misleads,** never for its style alone (`.claude/rules/docs.md`, Writing"
        " docs and comments)." in hunt
    )
    assert "says what another doc already says" not in hunt
    for text in (_body("reviewer"), flat(skill("project-code-review"))):
        assert "misleads no one" not in text and "**Wording**" not in text


def test_the_reviewers_hunt_list_has_no_bullet_on_code_and_tests_in_depth() -> None:
    assert "**Code and tests, in depth:**" not in _body("reviewer")


def test_a_leftover_in_the_branchs_own_code_is_fixed_in_the_branch() -> None:
    # the lead decides it alone, and the review and fix skills send such a leftover there rather than to a ROADMAP.md
    # proposal
    assert "a leftover in the branch's own code is fixed in the branch" in flat(skill("delegate"))
    for name in ("project-code-review", "address-review"):
        assert "leftover in the branch's own code" in flat(skill(name)), name


def test_what_only_a_person_can_check_waits_for_the_user_in_plan_md() -> None:
    # the developer's report lists it (its file, Report), and it reaches the user with the other questions. A reviewer's
    # check that only a person can do stays under Not verified, in REVIEW.md
    assert "what only a person can check" in _body("developer")
    agents = flat(agents_md())
    assert "The lead writes there too what the developer's report says only a person can check." in agents
    assert "with what the report says only a person can check" not in agents
    template = flat(read(*PLAN_TEMPLATE))
    assert "and every check that only a person can do, from the developer's report" in template
    assert "**Check *N*, *what it is about*.** *What the user looks at or tries, and what it should show.*" in template
    assert (
        "the lead asks the user, in one message, everything waiting in PLAN.md, Waiting for the user" in _review_step(7)
    )


def test_the_lead_fixes_only_trivial_findings() -> None:
    # every other goes to the developer, as the review skill's step 7 and the lead's loop point. A trivial one needs no
    # test, and the lead's own fix costs fewer tokens than starting a developer would
    show = flat(section(skill("address-review"), "## Show the plan first"))
    for said in (
        # the step is skipped in the loop, and the rule on trivial findings holds in the loop and outside it
        "During the lead's loop this step is skipped: by the developer, whose brief is the plan, and by the lead"
        " fixing findings itself, since the loop runs without asking (the `project-code-review` skill, step 7). It"
        " applies when the user asks for findings to be fixed outside the loop.",
        "The lead fixes no finding itself unless it is trivial, and every other goes to the developer, in the loop and"
        " outside it.",
        "A finding is trivial when it is like a typo or a doc adjustment, and the lead estimates in advance that fixing"
        " it costs the lead fewer tokens than a developer would. A finding goes to the developer when:",
        "- its fix needs a test;",
        "- the lead can't estimate the fix's cost in advance;",
        "- the fix would cost the lead many tokens.",
    ):
        assert said in show, said
    trivial = "but for a trivial one (the `address-review` skill, Show the plan first)"
    assert trivial in _review_step(7)
    assert trivial in _paragraph("delegate", "**The loop is the lead's.**")


def test_the_review_skill_starts_its_reviewers_as_the_reviewer_agent() -> None:
    # step 3 says what the lead gives each reviewer; the reviewer's own rules (no tests, no probes, the report format,
    # the quoted code) are in its agent file, once
    step = _review_step(3)
    assert "the `reviewer` agent" in step and "`.claude/agents/reviewer.md`" in step
    assert "report format" not in step and "must quote" not in step
    for said in ("run no tests and no probes", "the code, quoted", "Drop only what reading disproves"):
        assert said in _body("reviewer"), said


def _diff_commands(text: str) -> list[str]:
    """The `git diff` commands `text` gives, in backticks."""
    return re.findall(r"`(git diff [^`]*)`", flat(text))


def test_every_diff_command_the_review_skill_gives_leaves_plan_md_out() -> None:
    # a reviewer reads its diff from the command its brief names, and never reads PLAN.md (`reviewer.md`, Review
    # blind). The lead copies the template's Scope example too
    scope = section(skill("project-code-review"), "## Scope")
    template = read(*TEMPLATE)
    for where, text in (("the skill's Scope", scope), ("TEMPLATE.md", template)):
        commands = _diff_commands(text)
        assert commands, "%s gives the diff commands" % where
        assert [command for command in commands if " -- . ':(exclude)PLAN.md'" not in command] == [], where
    # the two whole-branch commands leave REVIEW.md out too
    branch = [command for command in _diff_commands(scope) if "main" in command]
    assert len(branch) == 2 and all(command.endswith(" ':(exclude)REVIEW.md'") for command in branch), branch
    assert "REVIEW.md is read as the record" in flat(scope)
    # the command for the uncommitted work runs `git merge-base`, which the reviewer's Bash and the analyst's may run
    assert "$(git merge-base main HEAD)" in branch[1]
    assert "`git status` and `git merge-base`" in _body("reviewer")
    assert "`git ls-files`, `git merge-base` and `git status`, also after `git -C <dir>`" in _body("analyst")


def test_a_step_is_quoted_as_the_user_approved_it() -> None:
    step = _review_step(3)
    assert "taken from the first commit of PLAN.md that holds it" in step
    assert "The user's later instructions that change a step join it, each quoted word for word with its date." in step
    assert "Where two texts differ, the later one stands." in _body("reviewer")


def test_a_reviewer_needs_only_its_file_and_its_brief() -> None:
    # the reviewer's own rules (what it looks for, how it rechecks a resolution, rates a finding and marks a
    # follow-up's generation) are in its file alone, so a reviewer doesn't read the review skill, the lead's procedure
    reviewer, review = _body("reviewer"), flat(skill("project-code-review"))
    for said in (
        "a narrower type is true",
        "the list in the `address-review` skill's step 6",
        "does the fix address the cause it names",
        "don't raise the same finding again",
        "also in `DECISIONS.md`",
        "`follows <old ID>, generation N`: the old entry's own generation plus one",
        "One that questions the resolutions of several entries names each, as `follows <old ID>, <old ID>, generation"
        " N`, and takes the highest of their generations plus one.",
        "Generation 3 or later, Low or Low-medium, and only about tests or docs",
        "a broken reference or a lost finding; say which you can tell",
        "An old resolution's commit hash may no longer resolve",
    ):
        assert said in reviewer and said not in review, said
    assert "project-code-review` skill," not in reviewer, "a rule of its own read from the skill"
    assert "Report nothing on the text of" not in reviewer


def test_the_review_skill_names_the_reviewers_rules_by_file_and_section() -> None:
    # "their rules: step 3" would read as a step of reviewer.md, which has none
    review = flat(skill("project-code-review"))
    assert re.findall(r"rules(?::|\s+say)?\s*\(?step\s+\d", review) == []
    for name in ("Before reviewing", "Rechecking a resolution", "Follow-up chains"):
        assert "(`.claude/agents/reviewer.md`, %s)" % name in review, name
        assert re.search(r"(?m)^## %s$" % name, agent("reviewer")), name


def test_the_user_decides_each_unspecified_item() -> None:
    assert "the user decides each, or leaves it open. The review log lists them." in _review_step(8)
    assert "That is a gap in the docs for the lead to raise with the user, not a defect." in _body("reviewer")


def test_a_test_that_fails_alone_in_the_final_check_reopens_its_finding() -> None:
    # the old entry is unchecked and gets a note, its earlier text staying
    assert (
        "the finding is open again. The lead unchecks it and adds a note under its resolution saying what failed (the"
        " entry's earlier text stays)" in flat(skill("address-review"))
    )
    assert "The lead writes it as a new finding or a reopened one (the `address-review` skill, step 4)" in flat(
        skill("blender-check")
    )


def test_an_entry_of_review_md_is_never_rewritten_but_gets_a_note() -> None:
    # a later finding on an old entry adds a note under it: the lead fixes no text of an entry in place
    append = flat(section(skill("project-code-review"), "## REVIEW.md: append or create"))
    assert "Never delete, reorder or rewrite existing entries." in append
    assert "adds a note under that entry, and never rewrites it" in flat(skill("address-review"))


def test_the_review_log_holds_the_lines_of_the_template_and_not_verified_only_its_suspicions() -> None:
    # the lines of a round's log, the Findings and Simplifications lines as in substance-designer-mcp. A suspicion only
    # a person can check goes under Not verified, and nowhere else
    template = read(*TEMPLATE)
    assert "## Review Chains" not in template
    log = template.split("\n### YYYY-MM-DD", 1)[1].split("\n---\n", 1)[0]
    labels: list[str] = re.findall(r"(?m)^- \*\*([^*]+):\*\*", log)
    assert labels == [
        "Scope",
        "How",
        "Not verified",
        "Resolutions assessed",
        "Findings",
        "Suggested order",
        "Simplifications",
        "Decided by the lead",
        "Checked and found fine",
    ]
    log = flat(log)
    assert "**Findings:** <IDs added, with counts per severity; duplicates merged>." in log
    assert "those the branch can't take on proposed for `ROADMAP.md`" in log
    not_verified = _paragraph("project-code-review", "**Not verified is only for what can't be checked here,**")
    assert "does it go in the review log's entry under **Not verified**" in not_verified
    assert "Waiting for the user" not in not_verified


def test_a_step_joins_the_plan_only_once_the_user_approves_it() -> None:
    # the plan holds the steps written when the branch starts, where things stand, what waits for the user, what the
    # user answered, and the lead's architectural decisions. A new step is proposed, and added once the user approves it
    plan = _paragraph("delegate", "**After the approval, the lead adds no step of its own.**")
    proposed = (
        "It proposes one in Waiting for the user, asks the user at once, and adds it only once the user approves it."
    )
    assert proposed in plan
    assert "adds a step only once the user approves it" in flat(agents_md())
    headings: list[str] = re.findall(r"(?m)^## (.*)$", read(*PLAN_TEMPLATE))
    assert headings == [
        "Where things stand",
        "Steps",
        "Waiting for the user",
        "Answered by user",
        "The lead's decisions",
    ]


def test_an_answered_question_moves_to_answered_by_user_with_the_answer() -> None:
    # every answered question, proposal and check, with the answer. An answer that changes a step is quoted in that
    # step too, as the reviewers' briefs take a step's text with its later instructions (the `project-code-review`
    # skill, step 3)
    text = read(*PLAN_TEMPLATE)
    assert "An answered one moves to Answered by user." in flat(text)
    answered = flat(section(text, "## Answered by user"))
    for said in (
        "Every question, proposal and check the user answered, moved from Waiting for the user: what was asked, and the"
        " user's answer quoted word for word with its date. For a check, the answer is what the user found.",
        '**Check *N*, *what it is about*.** *What the user looked at or tried.* - *The user, YYYY-MM-DD:* "*What they'
        ' found, word for word.*"',
    ):
        assert said in answered, said
    plan = _paragraph("delegate", "**After the approval, the lead adds no step of its own.**")
    assert (
        "So does a user's answer that changes a step: the step quotes it with its date, as Answered by user does."
        in plan
    )
    assert "the questions, proposals and checks waiting for the user and those the user answered" in plan
    assert "An answered question moves to its section Answered by user." in flat(agents_md())


def test_simplify_doesnt_repeat_the_last_passing_run() -> None:
    # the run before `/simplify`'s fixes is the change's last passing one, and the run after them follows
    assert "The change's last passing test run is the run before the fixes: don't repeat it." in flat(rule("python.md"))


def test_an_any_marked_with_a_reason_that_holds_is_accepted_and_not_shown_to_the_user() -> None:
    python = flat(rule("python.md"))
    assert "An `Any` so marked, with a reason that holds, is accepted." in python
    assert "the user is shown" not in python
    assert "each `Any`" not in _review_step(7)


def test_a_review_runs_no_test_and_its_log_ends_at_the_status_table() -> None:
    assert _review_step(6).endswith("Then update the status table.")
    agents = flat(agents_md())
    assert "**A review runs none,** the built-in `/code-review` included" in agents
    assert "the lead's edit of REVIEW.md is the exception" not in agents


def test_a_false_finding_gets_no_decisions_entry() -> None:
    assert "A false finding stays in `REVIEW.md` only" in flat(skill("address-review"))
    assert "never for a false finding" in flat(skill("project-code-review"))
    assert "is no decision and stays in `REVIEW.md`" in flat(read("DECISIONS.md"))


def test_a_review_reads_decisions_first_then_review() -> None:
    assert "Read `DECISIONS.md` (repo root) first, then `REVIEW.md`." in flat(skill("project-code-review"))


def test_the_cleanup_says_where_the_header_ends() -> None:
    assert "The header ends before `## Status`" in skill("cleanup-review")


def test_a_cleanup_removes_the_checked_entries_and_the_review_logs_entries() -> None:
    removes = (
        "3. **Remove** every checked entry with its resolution and notes, and the review log's entries. Git history"
    )
    assert removes in flat(skill("cleanup-review"))


def test_the_user_decides_another_round_or_the_final_check() -> None:
    assert "The user decides: another round, or the final check" in _review_step(7)


def test_a_fix_that_changes_no_rule_needs_no_test() -> None:
    # such as a typo: the rule on trivial findings says who fixes it
    assert (
        "A fix that changes no rule, such as a typo, needs none (the `address-review` skill, Show the plan first)."
        in flat(agents_md())
    )


def test_the_developer_changes_decisions_md_as_its_brief_names() -> None:
    # a change of an entry's wording comes with its pin, which the developer writes
    assert "a change to `DECISIONS.md` beyond names and paths that the brief doesn't name" in _body("developer")


def test_the_reviewer_looks_for_security() -> None:
    # as in substance-designer-mcp
    reviewer = _body("reviewer")
    assert "something left behind when a job stops), security, results that go wrong" in reviewer
    assert "(a wrong or misreported result, lost or changed user work, a hang, a security hole)" in reviewer


def test_low_value_findings_on_the_tests_and_docs_are_not_raised() -> None:
    # substance-designer-mcp's entry, adapted: a leftover in a test is a note, and a late follow-up on docs that changes
    # nothing anyone does isn't raised. The rule on a sentence that misleads no one went (AGT-114)
    decisions = flat(read("DECISIONS.md"))
    for said in (
        "**Low-value findings about the tests and docs are not raised.**",
        "Nor does it raise a follow-up at generation 3 or later on the docs that changes nothing anyone does (two"
        " places that agree, a figure in a plan).",
        "Still raised: any defect in the plugin's code or in a script, such as the build script, anything that can touch"
        " the user's scene or files, and a doc that says something false.",
    ):
        assert said in decisions, said
    assert "misleads no one" not in decisions


def test_mypy_ini_and_the_reviewer_say_which_any_mypy_refuses() -> None:
    # an Any inside an expression passes mypy (tests/test_types.py, its probe)
    assert "An Any inside an expression, such as defaultdict[str, Any](int)" in unwrapped(read("mypy.ini"))
    reviewer = _body("reviewer")
    assert (
        "mypy refuses an unmarked `Any` only where `mypy.ini`'s comment on `disallow_any_explicit` says: report an"
        " unmarked one it lets through." in reviewer
    )
    assert "mypy refuses an unmarked `Any`." not in reviewer


def test_the_docs_say_what_each_file_remembers() -> None:
    assert "memory per branch" in flat(agents_md())
    assert "memory per branch" in flat(read(*TEMPLATE))


def test_decisions_says_it_is_the_memory_for_the_whole_project() -> None:
    assert "memory for the whole project" in flat(read("DECISIONS.md"))


def test_decisions_and_roadmap_are_proposed_while_reviewing_and_addressing_never_at_a_cleanup() -> None:
    assert "It moves nothing to DECISIONS.md or ROADMAP.md." in flat(skill("cleanup-review"))
    project = flat(skill("project-code-review"))
    assert "**Propose to the user**" in project and "a `ROADMAP.md` item" in project


def test_a_finding_names_who_found_it_and_the_model_it_ran_on() -> None:
    template = flat(read(*TEMPLATE))
    for said in (
        "`found 2026-11-20 by a reviewer (Sonnet)`",
        "`by two reviewers (Opus, Sonnet)`",
        "its file's, or the one the lead passed on the Agent call",
    ):
        assert said in template, said
    assert "its title line naming both reviewers and their models" in flat(skill("project-code-review"))


def test_each_review_round_adds_its_rows_to_the_table_by_model() -> None:
    text = read(*TEMPLATE)
    assert text.index("\n## Status\n") < text.index("\n## Reviews by model\n") < text.index("\n## Review log\n")
    template = flat(text)
    for said in (
        "the lead adds that round's rows, every column filled: one row per model that ran, and a `settling` row when"
        " the lead used agents to settle suspicions",
        "The last row is **Total**, which the lead updates after each round and each developer run to sum every row"
        " above it",
    ):
        assert said in template, said
    project = flat(skill("project-code-review"))
    assert "add the round's rows to the table under `## Reviews by model`, and update its **Total** row" in project
    assert "**Empty the table under `## Reviews by model`** last" in flat(skill("cleanup-review"))


def test_the_table_by_model_has_the_developers_row_and_the_severities_in_its_cells() -> None:
    template = flat(read(*TEMPLATE))
    for said in (
        "The developer gets a row for each run: every Agent call to a `developer`, and every resume of one with"
        " SendMessage that ends in a report",
        "- **Instances:** how many agents the row counts.",
        "then in brackets the count of each severity among them, most severe first: `9 [1 Low-medium, 8 Low]`, or `0`"
        " for none",
        "The **Total** row sums each severity too",
        "how many of those no other row of the round found, written the same way",
    ):
        assert said in template, said
    assert "Every developer run gets a row in the table by model" in flat(skill("address-review"))
    assert "After each developer run, the lead adds its row to the table under `## Reviews by model`" in flat(
        skill("project-code-review")
    )


def test_a_false_finding_is_reported_for_the_lead_to_check() -> None:
    address = flat(skill("address-review"))
    assert "report the entry's resolution as *not a bug* or *not reproducible* (step 7)" in address


def test_the_wording_of_the_rules_agreed_on() -> None:
    project = flat(skill("project-code-review"))
    assert "Nothing lowers a committed number" in project and "merges second" in project


def test_the_wording_of_the_smaller_points_agreed_on() -> None:
    assert "never edits or removes a decision on its own" in flat(skill("project-code-review"))
    assert "what the user decides, if a reviewer could raise it again, goes in DECISIONS.md" in flat(
        skill("address-review")
    )


def test_the_loop_stops_for_the_users_blocking_decisions_only() -> None:
    assert _stop_list().endswith("- any other decision of the user's that blocks the next step.")
    assert "could make the next work be redone" not in flat(skill("delegate"))


def test_the_developer_writes_the_tests_first() -> None:
    first = "3. **Write the tests first** (AGENTS.md, Start with the tests; the `blender-check` skill, The order)."
    assert first in _body("developer")


def test_the_developers_triage_is_of_a_job_or_a_setting_of_the_plugin() -> None:
    # a setting is a property of the job's, and a new job joins the plugin as README.md's Adding a job says
    developer = _body("developer")
    for said in (
        "## A new job or setting: triage first",
        "- the setting: its property, with its label, its values, its default and its description;",
        "- the docs: the job's README.md, and for a new job what README.md's Adding a job lists,",
    ):
        assert said in developer, said


def test_a_jobs_setting_is_typed_for_mypy_under_type_checking() -> None:
    # mypy refuses Blender's form (tests/test_types.py)
    assert (
        "**A job's setting,** a property of a `PropertyGroup`, has two annotations: its plain type under"
        " `if TYPE_CHECKING:`, which mypy reads, and Blender's form under the `else:`, which Blender reads."
        in flat(rule("python.md"))
    )


def test_agents_md_says_the_repository_is_the_plugin() -> None:
    assert (
        "For AI agents working on this repository: KVE Automation, a plugin for Blender, in `plugin/kve_automation/`."
        in flat(agents_md())
    )


def test_a_new_job_joins_the_plugin_as_the_readme_says() -> None:
    # the rule's `paths:` take every job's folder, so a new job no longer joins them by hand
    assert "A new job joins the plugin as README.md's Adding a job says." in flat(rule("blender-scripts.md"))


def test_what_jobs_share_goes_in_shared_only_if_it_makes_sense() -> None:
    # the user's condition, as they asked for the plugin's shared modules
    assert (
        "What more than one job can use goes in `plugin/kve_automation/shared/`, only if moving it there makes sense."
        in flat(rule("blender-scripts.md"))
    )


def test_no_one_spends_effort_on_backward_compatibility_with_the_plugins_older_functionality() -> None:
    # the entry of DECISIONS.md drops a finding that asks for it, such as code for a .blend saved before a change
    assert (
        "**No backward compatibility.** A developer or a reviewer never spends effort on backward compatibility with"
        " the plugin's older functionality, including a .blend saved while the older functionality was in use."
        in flat(agents_md())
    )
    assert (
        "**No effort goes into backward compatibility with the plugin's older functionality.** The rule: AGENTS.md, No"
        " backward compatibility." in flat(read("DECISIONS.md"))
    )


def test_docs_md_puts_what_a_job_does_in_its_readme() -> None:
    docs = rule("docs.md")
    assert "| What a job does, how to run it, what it includes and can't do exactly | **The job's README.md** |" in docs
    assert (
        "| How to install the plugin and work on it, the list of jobs, the editor setup, how to run the tests, how to add"
        " a job |" in docs
    )


def test_a_change_of_what_a_jobs_pictures_show_retakes_them_and_no_picture_shows_the_dropdown_open() -> None:
    current = flat(section(rule("docs.md"), "## Keeping the docs current"))
    assert (
        "A change of what a job's panel shows, or of what the job does as the pictures of its README show, retakes those"
        " pictures in the same change, as it keeps the README's text current." in current
    )
    assert "No README's picture shows the plugin's dropdown of jobs open." in current


def test_a_jobs_tests_go_through_the_plugin() -> None:
    assert (
        "Their test case derives from `PluginTestCase` (`plugin/tests/plugin_test_case.py`), as Collection Bake's"
        " `BakeTestCase` does." in flat(rule("blender-tests.md"))
    )


def test_a_probe_and_a_check_in_a_window_load_the_plugin_from_the_checkout() -> None:
    check = flat(skill("blender-check"))
    assert (
        "A probe on `PluginTestCase`, or on `BakeTestCase`, which derives from it, gets the plugin from that class's"
        " `setUp`, and loads it no other way." in check
    )
    assert "**The plugin** loads in the script that `-P` runs, before the first step, as a probe loads it" in check


def test_a_check_in_a_window_never_writes_the_clipboard() -> None:
    # the Mac's clipboard is the user's own, and a check of Copy Report in a window once wrote it
    window = _paragraph("blender-check", "**A check in a window never writes the Mac's clipboard,**")
    assert (
        "which the user shares. A report's Copy button, and anything else that writes the clipboard, is checked only by"
        " the tests. They give the operator a clipboard of their own, as `copied` in `plugin/tests/plugin_test_case.py`"
        " does." in window
    )


def test_a_check_posts_clicks_into_its_blenders_own_queue_only_with_the_users_word() -> None:
    # a probe's clicks, posted while a job blocked its Blender, brought its window to the front, and it took a few of the
    # user's keys (PLG-29)
    clicks = _paragraph(
        "blender-check", "**A check posts clicks into its Blender's own Cocoa queue only with the user's word,**"
    )
    assert "as they take the focus and the user's keys (Clicks made while a job blocks Blender, below)." in clicks


def test_a_check_in_a_window_ends_with_a_direct_exit_and_the_suites_with_blenders_own_quit() -> None:
    # `quit_blender` crashed Blenders with a window after their work, and macOS showed the user each crash
    end = _paragraph("blender-check", "**The end**")
    assert (
        "is `os._exit(0)`, or `os._exit(1)` after an error in a step, once the check has flushed what it printed"
        " (`sys.stdout.flush()`) and closed its files: `os._exit` flushes neither."
        " The check judges its success by its own results, not by Blender's exit code." in end
    )
    assert "The test suites, without a window, keep Blender's own quit." in end


def test_docs_md_says_what_plan_md_holds() -> None:
    assert (
        "| The plan of the branch in progress: where the work stands, its steps, the questions, proposals and checks"
        " waiting for the user and those the user answered, and the lead's architectural decisions. What of the reviews"
        " goes in it: AGENTS.md |" in rule("docs.md")
    )


def test_a_suite_hangs_when_one_test_runs_past_its_limit_however_long_the_suite_takes() -> None:
    # a suite takes longer as tests are added, so no time limit is set on a whole suite. Each suite ends itself when one
    # test runs past its limit (tests/test_hangs.py), and the runner waits for the suite's end
    check = flat(skill("blender-check"))
    assert "10 minutes" not in check and "600000" not in check
    hung = _crashed_or_hung()
    for said in (
        "`TEST_LIMIT` in `run_tests.py`",
        "`faulthandler_timeout` in `pytest.ini`",
        "waits for its end however long the suite takes",
    ):
        assert said in hung, said


def test_pytest_ini_says_how_a_run_in_a_debugger_turns_the_limit_off() -> None:
    # pytest stops the limit for its own debugger, pdb, only: a test paused at a breakpoint of PyCharm's past the limit
    # ends its run
    assert "`-o faulthandler_timeout=0`" in read("pytest.ini")


def test_each_suite_runs_in_the_background_and_a_suite_its_limit_ended_names_its_test() -> None:
    # the runner waits for a suite's end with no limit on the suite, so each command is a background task's, its output
    # in a file. After a hang, the end of that file is the stack's last lines, which don't name the test
    suites = flat(section(skill("blender-check"), "## The suites"))
    for command in (
        '"$BLENDER" -b --factory-startup --python-exit-code 1 -P run_tests.py > <scratchpad>/blender.txt 2>&1 & echo'
        ' "pid $!"; wait $!',
        '.venv/bin/python -m pytest -q > <scratchpad>/tooling.txt 2>&1 & echo "pid $!"; wait $!',
    ):
        assert command in suites, command
    assert "the task ends with the suite's exit code, which its notification gives" in suites
    hung = _crashed_or_hung()
    for said in (
        "The runner reports the test that hung:",
        "the name the Blender suite printed last before `Timeout (`",
        "the line of the stack in the test's file, in both suites",
    ):
        assert said in hung, said


def test_a_suite_that_hangs_outside_any_test_is_sampled_by_the_runner_and_stopped_on_the_leads_word() -> None:
    # the lead's timer on a long run tells a hang from a slow run no better than the runner: it asks for the status
    hung = _crashed_or_hung()
    assert "timer on a long run finds" not in hung
    for said in (
        "When the lead's timer on a long run ends, the lead asks the runner for its status and tells the user (the"
        " `delegate` skill, A long run).",
        "The runner then samples the suite, as above, and answers with where it is.",
        "The lead decides whether the suite hung, and has the runner stop it with TaskStop.",
        "A suite so stopped runs again whole once, as one that ended before its last test does (When the final check"
        " fails, above), even when it stopped after its last test, as it quit.",
    ):
        assert said in hung, said


def test_the_users_rule_on_tests_that_fail_at_random_keeps_its_wording() -> None:
    # the places it is written: DECISIONS.md, the `blender-check` skill, the runner's report, the `delegate` skill's
    # merge, AGENTS.md and ROADMAP.md
    assert (
        "**A test that fails in the final check and passes rerun alone failed at random, and counts as passed.** The"
        " rule: the `blender-check` skill, When the final check fails." in flat(read("DECISIONS.md"))
    )
    failed = flat(section(skill("blender-check"), "## When the final check fails"))
    for said in (
        "If it passes, the test it had ended in failed at random (below). If it ends early again, it is a failure",
        "When a test fails in the final check, the runner reruns that test alone, by name, in the same brief",
        "**It passes alone:** it failed at random, and counts as passed. The lead gives it its row in ROADMAP.md's"
        " Tests that failed at random",
        "**It fails alone too:** it is a failure, and goes in `REVIEW.md`.",
    ):
        assert said in failed, said
    assert "its rerun alone (passed or failed)" in _body("runner")
    merge = _paragraph("delegate", "**The merge**")
    assert "the lead lists or counts each test that failed at random (ROADMAP.md, Tests that failed at random)" in merge
    assert "what passes in the `blender-check` skill, When the final check fails" in flat(agents_md())
    roadmap = section(read("ROADMAP.md"), "## Tests that failed at random")
    assert "A test listed here that fails at random again gets its count raised" in flat(roadmap)
    assert "| Test | Times | Last seen | Its last failure line |" in roadmap
