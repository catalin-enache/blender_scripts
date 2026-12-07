"""The docs hold together: every pointer names a section its file has, every link and path leads to a file, the rules load
for the files they are about, the figures agents act on are stated once, and AGENTS.md stays small."""

import functools
import posixpath
import re
from collections.abc import Set
from pathlib import Path, PurePosixPath

import pytest
from doc_pointers import dangling_pointers, labels
from docs_text import (
    DOC_SUFFIXES,
    LEADS_OWN,
    agents_md,
    bare_tags,
    flat,
    read,
    repo_docs,
    repo_files,
    repo_texts,
    rule,
    skill,
    unwrapped,
    without_code,
)

from conftest import ROOT

AGENTS_MD_BUDGET = 15_000  # bytes: every session and every subagent loads the whole file
RULES = sorted(path.name for path in Path(ROOT, ".claude", "rules").glob("*.md"))
SKILLS = sorted(path.parent.name for path in Path(ROOT, ".claude", "skills").glob("*/SKILL.md"))


def test_agents_md_stays_within_its_budget() -> None:
    size = len(agents_md().encode())
    assert size <= AGENTS_MD_BUDGET, "%d bytes: move what only some work needs to a rule or a skill" % size


# figures agents act on, each with the one file that states it (AGENTS.md, Say each thing in one doc). No pattern
# matches its own text here, which would count this file as a copy
STATED_ONCE = [
    # when a review round looks converged
    (r"\b5 to 7\b", ".claude/skills/project-code-review/SKILL.md"),
    # the timer of a long run
    (r"\b20 minutes\b", ".claude/skills/delegate/SKILL.md"),
    # AGENTS_MD_BUDGET, in code or in a doc: its figure before "bytes", or before a comment that starts with it
    (r"\b%s(?=\s*(?:#\s*)?bytes)" % f"{AGENTS_MD_BUDGET:,}".replace(",", "[,_]"), "tests/test_docs.py"),
]


def _stated(fact: str, text: str) -> int:
    """How many times `text`, unwrapped, states `fact`, a pattern of STATED_ONCE."""
    return len(re.findall(fact, unwrapped(text)))


def test_a_fact_wrapped_across_lines_is_stated() -> None:
    # across a comment's lines, and across a Markdown line's end
    assert _stated(r"\bsix sides\b", "# a die has six\n# sides") == 1
    assert _stated(r"\bsix sides\b", "A die has six\n   sides.") == 1


@pytest.mark.parametrize(("fact", "home"), STATED_ONCE)
def test_facts_are_stated_once_in_the_docs(fact: str, home: str) -> None:
    # every doc, docstring and comment counts: any other that needs the fact points to its home
    found = {name: n for name, text in repo_texts() if (n := _stated(fact, text))}
    assert found == {home: 1}, found


def test_repo_texts_leaves_out_the_three_files_only_the_lead_writes() -> None:
    # the lead's own files (docs_text.py's comment on LEADS_OWN). The names are written here, not taken from
    # LEADS_OWN, so that a name added to that list fails too: that file would lose every check of the docs
    leads = {"PLAN.md", "PLAN_SHAPE_KEYS_AND_MODIFIERS.md", "REVIEW.md"}
    assert set(LEADS_OWN) == leads
    assert leads & {name for name, _ in repo_texts()} == set()


# the records (AGENTS.md's second paragraph): DECISIONS.md, and LEADS_OWN, which repo_texts leaves out
RECORDS = ("DECISIONS.md",)
# who asked for a rule: "(the user, <date>)", "the user's decision, <date>", "as the user asked (<date>)", or the user's
# words quoted after a colon. A date or a quote right after "the user" or one word more
ATTRIBUTION = re.compile(r"""(?i)\bthe user(?:'s \w+| \w+)?(?:,? ?\(?20\d\d-\d\d-\d\d|: ")""")


def _attributions(text: str) -> list[str]:
    return ATTRIBUTION.findall(unwrapped(text))


@pytest.mark.parametrize(
    "text, attributes",
    [
        # "%s" stands for "user", so that this file holds none of what the test below finds
        ("No agent commits (the %s, 2026-11-19).", True),
        ('In one place (the\n%s, 2026-12-05: "in PLAN").', True),  # across a line's end
        ("# A rule (the\n# %s, 2026-11-19).", True),  # across a comment's lines
        ("Latest installed. The %s's decision, 2026-12-04.", True),
        ("The %s's plan (2026-12-04).", True),
        ("Refused always, as the %s asked (2026-11-19).", True),
        ('The %s\'s words: "i do not want".', True),
        ('Any call passes (the %s: "any other subagent").', True),
        ("Read returned the whole file (measured 2026-11-19).", False),
        ("`moved to ROADMAP.md (item N, the %s, <date>)`", False),  # REVIEW.md's format, with its placeholders
        ("Merge only when the %s asks.", False),
        ("`/agents` printed that (the %s ran it, 2026-11-18).", False),  # who measured, not who asked
    ],
)
def test_the_attribution_finder_finds_who_asked_and_when(text: str, attributes: bool) -> None:
    assert bool(_attributions(text.replace("%s", "user"))) == attributes


def test_only_the_records_say_who_asked_for_a_rule() -> None:
    # every other doc, docstring and comment says what a rule asks, in plain words (AGENTS.md)
    found = {name: said for name, text in repo_texts() if name not in RECORDS and (said := _attributions(text))}
    assert not found, found


def test_nothing_stops_claude_code_from_loading_agents_md() -> None:
    # Claude Code loads AGENTS.md where it finds no CLAUDE.md
    assert [name for name in repo_files() if Path(name).name in ("CLAUDE.md", "CLAUDE.local.md")] == []


def _rule_paths(name: str) -> list[str]:
    """The patterns of a rule's `paths:`, which must be its whole frontmatter."""
    head = re.match(r'---\npaths:\n((?:  - "[^"]+"\n)+)---\n', rule(name))
    assert head, "%s: a rule Claude Code can't parse never loads, silently" % name
    return re.findall(r'"([^"]+)"', head.group(1))


@pytest.mark.parametrize("name", RULES)
def test_a_path_scoped_rule_parses_and_matches_files(name: str) -> None:
    for pattern in _rule_paths(name):
        assert any(Path(ROOT).glob(pattern)), "%s matches no file" % pattern


def test_the_rule_of_the_blender_scripts_is_for_every_script() -> None:
    # a script's folder is one with a Python file of its own name (README.md, Adding a script)
    scripts = {name for name in repo_files() if re.fullmatch(r"(\w+)/\1\.py", name)}
    matched = {
        path.relative_to(ROOT).as_posix()
        for pattern in _rule_paths("blender-scripts.md")
        for path in Path(ROOT).glob(pattern)
    }
    assert scripts and scripts <= matched


def test_the_rule_of_the_docs_is_for_every_file_read_as_docs() -> None:
    assert sorted(_rule_paths("docs.md")) == sorted("**/*" + suffix for suffix in DOC_SUFFIXES)


@pytest.mark.parametrize("name", RULES)
def test_agents_md_lists_every_rule(name: str) -> None:
    # AGENTS.md lists each rule for the agents to read (Working on this project)
    listed = re.search(r"(?ms)^\*\*Rules for some files only\*\*.*?(?=^\*\*)", agents_md())
    assert listed and "- `%s`:" % name in listed.group(0)


@pytest.mark.parametrize("name", SKILLS)
def test_agents_md_names_every_skill_with_its_path(name: str) -> None:
    assert "`.claude/skills/%s/" % name in agents_md()


@pytest.mark.parametrize("trigger", ["before starting or resuming an agent", "before continuing the loop from PLAN.md"])
def test_agents_md_and_the_delegate_skill_give_the_same_triggers(trigger: str) -> None:
    # AGENTS.md says when to load the skill, and Claude Code matches the skill's description
    description = re.search(r"(?m)^description: (.*)$", read(".claude", "skills", "delegate", "SKILL.md"))
    assert description and trigger.lower() in description.group(1).lower()
    assert trigger.lower() in flat(agents_md()).lower()


@pytest.mark.parametrize(
    "file, sentence, dangles",
    [
        # "%s" stands for the file's name, so that this file holds no dangling pointer for the test below to find
        ("AGENTS.md", '%s ("Start with the tests, always (TDD)"); this is the procedure', False),
        ("AGENTS.md", '%s\'s "Keep it yourself": the lead', False),
        ("AGENTS.md", "`%s`, Running the tests. The commands", False),
        ("AGENTS.md", "# (%s, Working on this\n# project: Rules for some files only)", False),
        ("AGENTS.md", "%s, Running the tests and the `blender-check` skill", False),
        ("AGENTS.md", "(%s, README.md)", False),
        ("AGENTS.md", "%s, Running the test suites", True),
        ("AGENTS.md", "> (%s, Keeping the\n> docs current)", True),
        ("AGENTS.md", "%s (Working on this project, Rules for all files)", True),
        ("DECISIONS.md", "(%s, No agent has a write guard)", False),
        ("DECISIONS.md", "(%s, Projects rules)", True),
        ("blender-check` skill", "The commands: the `%s, While working.", False),
        ("blender-check` skill", "(the `%s, While at work)", True),
        ("delegate` skill", "as the `%s's What looks like a ROADMAP proposal says", False),
        ("delegate` skill", "as the `%s's What looks like an idea says", True),
        (".claude/agents/reviewer.md", "(`%s`, Review blind)", False),
        ("reviewer.md", "(`%s`, Reviewing blind)", True),
        (".claude/rules/python.md", "(`%s`, One Python)", False),  # a rule's `paths:` hold `**` that is no bold
    ],
)
def test_the_pointer_finder_finds_a_name_its_file_lacks(file: str, sentence: str, dangles: bool) -> None:
    assert bool(dangling_pointers(sentence.replace("%s", file), file, labels(_pointed()[file]))) == dangles


def _pointed() -> dict[str, str]:
    """The docs, each with its text, by what a pointer into them writes before the section's name: the file's path, or its
    name alone for an agent's file, a rule or the template. A skill is "the `<name>` skill", from the name on."""
    pointed = dict(repo_docs())
    for path, text in repo_docs():
        if path.endswith("/SKILL.md"):
            pointed["%s` skill" % path.split("/")[-2]] = text
        elif path.startswith(".claude/"):
            pointed[path.split("/")[-1]] = text
    return pointed


def test_every_pointer_names_a_section_its_file_has() -> None:
    # a pointer names the section by a heading or a bold label of the file (`doc_pointers.py`), so a heading renamed
    # fails here until its pointers follow
    known = {file: labels(pointed) for file, pointed in _pointed().items()}
    dangling = [
        "%s: %s, %s" % (name, file, found)
        for file in known
        for name, text in repo_texts()
        for found in dangling_pointers(text, file, known[file])
    ]
    assert not dangling, dangling


def _not_there(name: str, text: str, paths: Set[str]) -> list[str]:
    """What the doc `text`, the file `name`'s, names that isn't there: a skill, or a path in backticks that is none of
    `paths`, the repository's files and folders, from the repository's folder or from the doc's. ROADMAP.md's paths are
    left out, as an item may name a file still to be made, or one moved since."""
    shown = flat(text)
    known = {*SKILLS, "code-review"}  # the last is Claude Code's own
    named_skills: list[str] = re.findall(r"`([\w-]+)` skill", shown)
    missing = ["the `%s` skill" % named for named in named_skills if named not in known]
    if name != "ROADMAP.md":
        folder = posixpath.dirname(name)
        named_paths: list[str] = re.findall(r"`([\w.-]+/[\w./-]+)`", shown)
        missing += [
            path
            for path in named_paths
            if not path.startswith(IGNORED)
            and posixpath.normpath(path) not in paths
            and posixpath.normpath(posixpath.join(folder, path)) not in paths
        ]
    return missing


IGNORED = (".claude/settings.local.json", ".claude/worktrees/", ".venv/")  # paths git leaves out, and what is in them


@pytest.mark.parametrize(
    "name, text, missing",
    [
        ("README.md", "`tests/gone.py`", True),
        ("README.md", "`new_job/gone.py`", True),  # a new script's folder
        ("README.md", "`new_job/new_job.py`", False),
        ("README.md", "`gone_job/gone_job.py`", True),  # a folder renamed
        ("new_job/README.md", "`examples/build.py`", False),  # from the doc's own folder
        ("new_job/README.md", "`examples/gone.py`", True),
        ("new_job/README.md", "`tests/test_docs.py`", False),  # from the repository's
        ("README.md", "`.venv/bin/python`", False),  # git ignores the folder
        ("README.md", "`.claude/worktrees/`", False),
        ("README.md", "the `gone` skill", True),
        ("ROADMAP.md", "add `tests/test_plugin.py`", False),  # still to be made
        ("ROADMAP.md", "the `gone` skill", True),
    ],
)
def test_the_check_of_names_finds_what_isnt_there(name: str, text: str, missing: bool) -> None:
    paths = {
        "new_job",
        "new_job/new_job.py",
        "new_job/examples",
        "new_job/examples/build.py",
        "tests",
        "tests/test_docs.py",
    }
    assert bool(_not_there(name, text, paths)) == missing


def test_every_skill_and_path_a_doc_names_exists() -> None:
    # "the `delegate` skill", or a path in backticks: a rename leaves these behind
    missing = {name: lost for name, text in repo_docs() if (lost := _not_there(name, text, _repo_paths()))}
    assert not missing, missing


@pytest.mark.parametrize(
    "text, dropped",
    [
        ("found <date> by <who>", ["<date>", "<who>"]),
        ("press <kbd>N</kbd>, then<br>", []),
        ('<img src="panel.png" width="400">', []),
        # code in a fence indented under a list item, with a blank line and a lone backtick in it
        ("- Run it:\n\n  ```bash\n  echo `date\n\n  run <scratchpad>/probe.py\n  ```\n\n<who>", ["<who>"]),
    ],
)
def test_a_tag_github_shows_is_no_placeholder(text: str, dropped: list[str]) -> None:
    assert bare_tags(text) == dropped


def test_no_doc_writes_a_placeholder_github_drops() -> None:
    # a placeholder of a tag's form goes in backticks (docs_text.py's comment on HTML_TAG)
    found = ["%s: %s" % (name, tag) for name, text in repo_docs() for tag in bare_tags(text)]
    assert not found, found


def _cells(row: str) -> int:
    """The cells of a row of a Markdown table that opens and closes with `|`: every `|` between them ends a cell, one
    in code too, but not one after a backslash (GitHub's tables, GFM)."""
    return row.replace("\\|", "").count("|") - 1


def test_every_row_of_a_docs_table_has_as_many_cells_as_its_header() -> None:
    # REVIEW.md is no doc of `repo_docs`, but its tables before the review log are the lead's to write
    review = read("REVIEW.md").split("\n## Review log\n")[0]
    wrong = []
    for name, text in (*repo_docs(), ("REVIEW.md", review)):
        header = 0
        for line in without_code(text).splitlines():
            row = line.strip()
            if not row.startswith("|"):
                header = 0  # the table ended
            elif not header:
                header = _cells(row)
            elif _cells(row) != header:
                wrong.append("%s: %d of %d cells: %s" % (name, _cells(row), header, row[:80]))
    assert not wrong, wrong


@functools.cache
def _repo_paths() -> frozenset[str]:
    """The repository's files and their folders, with `/` between folders. The repository's own folder is `.`."""
    files = repo_files()
    return frozenset(files) | {str(folder) for name in files for folder in PurePosixPath(name).parents}


def _dead_links(name: str, text: str) -> list[str]:
    """The relative links of the Markdown `text`, the file `name`'s, that lead to no file or folder of the repository, in
    the same case, as on GitHub. Code is left out: `defaultdict[str, Any](int)` is no link."""
    folder = Path(name).parent.as_posix()
    shown = re.sub(r"`[^`\n]*`", "", without_code(text))
    targets: list[str] = re.findall(r"\]\(([^)\s:#]+)(?:#[^)]*)?\)", shown)
    targets += re.findall(r"""<(?:a|img)\s[^>]*?\b(?:href|src)=["']([^"':#]+)(?:#[^"']*)?["']""", shown)
    return [target for target in targets if posixpath.normpath(posixpath.join(folder, target)) not in _repo_paths()]


@pytest.mark.parametrize(
    "target, dead",
    [
        ("../ROADMAP.md", False),
        ("../.claude/rules/", False),
        ("../roadmap.md", True),  # dead on GitHub, though `Path.exists` finds it on a case-insensitive volume
        ("../.venv", True),  # a folder git ignores
    ],
)
@pytest.mark.parametrize("link", ["[the link](%s)", '<img src="%s" width="400">', "<a href='%s'>the link</a>"])
def test_a_link_leads_to_a_file_only_as_on_github(link: str, target: str, dead: bool) -> None:
    assert _dead_links("collection_bake/README.md", link % target) == ([target] if dead else [])


def test_code_in_an_indented_fence_is_no_link() -> None:
    assert (
        _dead_links("README.md", "- Count them:\n\n  ```python\n  counts = defaultdict[str, Any](int)\n  ```\n") == []
    )


def test_every_relative_link_in_the_docs_leads_to_a_file() -> None:
    dead = ["%s: %s" % (name, target) for name, text in repo_docs() for target in _dead_links(name, text)]
    assert not dead, dead


def test_the_readme_lists_every_script() -> None:
    scripts = {name.split("/")[0] for name in repo_files() if re.fullmatch(r"(\w+)/\1\.py", name)}
    listed: set[str] = set(re.findall(r"(?m)^\| \[(\w+)\]\(\1/README\.md\) \|", read("README.md")))
    assert scripts == listed


def _whole_suites(text: str) -> list[str]:
    """What in the doc `text` asks for a whole suite: a command that runs one, as it names no test, and a sentence that
    names one, unless it speaks of the final check or forbids it."""
    # a placeholder such as `<file>` names a test too, and the name may come after a line's end
    commands: list[str] = re.findall(
        r"-m pytest\b(?!(?:\s+[^\s/`]+)*\s+tests/(?:test_|<)).*|-P run_tests\.py(?!\s+--\s+[\w<]).*", text
    )
    sentences: list[str] = re.split(r"(?<=[.:;|])\s", flat(text))
    asked = [
        s
        for s in sentences
        if re.search(r"both suites|tooling suite|Blender suite|suites? whole|(?:whole|full) (?:test )?suite", s)
    ]
    return commands + [s for s in asked if not re.search(r"final check|[Nn]ever", s)]


@pytest.mark.parametrize(
    "text, asks",
    [
        ("Run the whole suite before you report.", True),
        ("Run the whole test suite before you report.", True),
        ("Run the full suite before you report.", True),
        ("Run the full test suites before you report.", True),
        ("Never run a whole suite.", False),
        ("Never run the full test suites.", False),
        ("```bash\n.venv/bin/python -m pytest -q\n```", True),
        ("Run `.venv/bin/python -m pytest` again.", True),
        (".venv/bin/python -m pytest -q tests/test_lint.py", False),
        (".venv/bin/python -m pytest -q -k tables tests/<file>", False),
        ("Run `.venv/bin/python -m pytest -q\n  tests/test_lint.py` again.", False),
        (".venv/bin/python -m pytest -q\n.venv/bin/python -m pytest -q tests/test_lint.py", True),
        ('```bash\n"$BLENDER" -b -P run_tests.py\n```', True),
        ("Run `blender -b -P run_tests.py --` again.", True),
        ('"$BLENDER" -b -P run_tests.py -- bumps', False),
        ("Run `blender -b -P run_tests.py -- <words>`.", False),
        ("Run `blender -b -P run_tests.py\n  -- bumps` again.", False),
        ("`run_tests.py` finds them by itself.", False),
    ],
)
def test_the_guard_finds_what_runs_a_whole_suite(text: str, asks: bool) -> None:
    assert bool(_whole_suites(text)) == asks


def test_no_agent_at_work_is_told_to_run_a_whole_suite() -> None:
    # AGENTS.md, Running the tests. The skill with the suites' commands and the agent that runs them are left out
    theirs = (".claude/skills/blender-check/SKILL.md", ".claude/agents/runner.md")
    docs = {name: text for name, text in repo_docs() if name.startswith(".claude/")}
    assert set(theirs) < set(docs)
    asked = {name: said for name, text in docs.items() if name not in theirs and (said := _whole_suites(text))}
    assert not asked, asked


# the names of docs_text.py that read no doc: any other makes a test file one that reads the docs
READ_NO_DOC = {
    "DOC_SUFFIXES",
    "HTML_TAG",
    "LEADS_OWN",
    "QUOTED",
    "SHOWN_TAGS",
    "bare_tags",
    "flat",
    "reads_as_written",
    "repo_files",
    "section",
    "unwrapped",
    "without_code",
    "without_frontmatter",
}


def _reads_a_doc(test: str) -> bool:
    """Whether the test file `test`, its text, reads a doc through docs_text.py, or a docstring. What it takes from
    docs_text.py is what it imports by name, and with `import docs_text`, each `docs_text.<name>` it writes."""
    if "__doc__" in test:
        return True
    names = re.search(r"(?ms)^from docs_text import (\(.*?\)|.*?$)", test)
    imported: list[str] = re.findall(r"\w+", names[1]) if names else []
    if re.search(r"(?m)^import docs_text\b", test):
        imported += re.findall(r"\bdocs_text\.(\w+)", test)
    return bool(set(imported) - READ_NO_DOC)


@pytest.mark.parametrize(
    ("test", "reads"),
    [
        ("from docs_text import flat, read\n", True),
        ("from docs_text import (\n    flat,\n    repo_files,\n)\n", False),
        ("from docs_text import HTML_TAG, QUOTED, SHOWN_TAGS, unwrapped\n", False),
        ("import docs_text\n\ntext = docs_text.read('README.md')\n", True),
        ("import docs_text\n\nnames = docs_text.repo_files()\n", False),
        ("def f() -> str:\n    return f.__doc__ or ''\n", True),
    ],
)
def test_a_reader_of_the_docs_is_found_by_what_it_takes_from_docs_text(test: str, reads: bool) -> None:
    assert _reads_a_doc(test) == reads


def test_a_reader_of_the_docs_saved_with_a_byte_order_mark_is_found(tmp_path: Path) -> None:
    # a byte-order mark before the first line (read's docstring), which the check reads through read()
    path = tmp_path / "test_new.py"
    path.write_text(chr(0xFEFF) + "from docs_text import read\n", encoding="utf-8")
    assert _reads_a_doc(read(str(path)))


def test_the_command_of_the_docs_tests_names_every_file_that_reads_a_doc() -> None:
    # and no other: a file that does much else, such as the hook's tests, keeps those that read a doc in one of their own
    command = re.search(r"(?m)^ *\.venv/bin/python -m pytest -q (tests/test_docs\.py .*)$", skill("blender-check"))
    assert command
    reading = {name for name, text in repo_texts() if name.startswith("tests/test_") and _reads_a_doc(text)}
    assert set(command[1].split()) == reading
