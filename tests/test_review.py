"""A finding removed from REVIEW.md by a cleanup stays findable in git (scripts/review_lookup.py), and the rules the
review docs agree on. What the checks read in REVIEW.md's text is in review_text.py."""

import os
import re
import subprocess
import sys
from collections.abc import Callable, Mapping
from pathlib import Path

import docs_text
import pytest
from docs_text import bare_tags, flat, read, skill
from review_text import (
    BY_MODEL_HEADER,
    ENTRY,
    ID,
    LAST_USED,
    LAST_USED_LINE,
    SEVERITIES,
    WORDINGS,
    by_model_problems,
    by_model_rows,
    conflicts,
    copied_commands,
    counter_against_history,
    counter_problems,
    entry_titles,
    explanations,
    header,
    lookup_problems,
    prefixes,
    status_problems,
    unquestioned,
    unworded,
    used_twice,
)

from conftest import ROOT

SKILLS = os.path.join(".claude", "skills")
SCRIPT = os.path.join(ROOT, "scripts", "review_lookup.py")
TEMPLATE = os.path.join(SKILLS, "project-code-review", "TEMPLATE.md")
LOOKUP_DOCS = ("REVIEW.md", TEMPLATE)
REVIEW_SKILLS = ("address-review", "cleanup-review", "project-code-review")


def _git_env(environ: Mapping[str, str]) -> dict[str, str]:
    """`environ` for git in a test's own repository, with an author, in English, and without the user's settings or the
    system's. The variables of git's own are left out, such as the GIT_DIR a git hook sets: they lead git to another
    repository than the folder it runs in."""
    return {
        **{name: value for name, value in environ.items() if not name.startswith("GIT_")},
        "GIT_AUTHOR_NAME": "t",
        "GIT_AUTHOR_EMAIL": "t@example.com",
        "GIT_COMMITTER_NAME": "t",
        "GIT_COMMITTER_EMAIL": "t@example.com",
        "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_CONFIG_NOSYSTEM": "1",
        "LC_ALL": "C",  # the tests match git's own words
    }


GIT_ENV = _git_env(os.environ)
FULL = """# REVIEW.md

## Low

- [x] **BAK-5 · a shorter id** · `a.py`
  - **Resolution: done.**
- [x] **BAK-56 · the finding** · `b.py`
  - **Defect.** Its body.
  - **Resolution: not reproduced.**
- [x] **TST-9 · the next one** · `c.py`
  - **Resolution: done.**

## Other

- [x] **TST-10 · last in its section** · `d.py`
  - **Resolution: done.**

## Next section
"""


def test_git_in_the_tests_leaves_out_the_variables_a_git_hook_sets() -> None:
    # under a git hook, GIT_DIR leads git to the repository the hook runs in, whatever the folder it runs in: the tests
    # would commit to the user's repository, and delete its REVIEW.md
    hook = {"GIT_DIR": "/elsewhere/.git", "GIT_WORK_TREE": "/elsewhere", "GIT_INDEX_FILE": "/elsewhere/.git/index"}
    env = _git_env({**hook, "PATH": "/usr/bin"})
    assert env["PATH"] == "/usr/bin" and set(hook).isdisjoint(env)


def test_git_in_the_tests_speaks_english_and_reads_no_system_settings() -> None:
    # the tests match git's own words: a translated git, or a safe.directory in the system's settings, would change them
    env = _git_env({"LC_ALL": "fr_FR.UTF-8"})
    assert env["LC_ALL"] == "C" and env["GIT_CONFIG_NOSYSTEM"] == "1"


def _git(repo: str | Path, *args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    """Git's `args`, run in `repo` with GIT_ENV. With `check`, a failure fails the test with git's own words."""
    done = subprocess.run(["git", *args], cwd=repo, env=GIT_ENV, capture_output=True, text=True, encoding="utf-8")
    assert done.returncode == 0 or not check, done.stderr
    return done


def test_a_git_call_that_fails_fails_the_test_with_gits_reason(tmp_path: Path) -> None:
    # a fixture's setup that git refuses says why, not only an exit status
    with pytest.raises(AssertionError, match="not a git repository"):
        _git(tmp_path, "log")


def _script(cwd: Path | str, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, SCRIPT, *args], cwd=cwd, env=GIT_ENV, capture_output=True, text=True, encoding="utf-8"
    )


def _lookup(repo: Path, finding: str) -> str:
    return _script(repo, finding).stdout


def _last_used(repo: Path) -> list[str]:
    return re.findall(ID, _script(repo, "--last-used").stdout)


def _commit(repo: Path, content: str, message: str = "change") -> None:
    (repo / "REVIEW.md").write_text(content, encoding="utf-8")
    _git(repo, "add", "REVIEW.md")
    _git(repo, "commit", "-qm", message)


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    _git(tmp_path, "init", "-q")
    _commit(tmp_path, FULL)
    return tmp_path


@pytest.fixture
def refusing_repo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A repository git refuses, as another user owns it."""
    _git(tmp_path, "init", "-q")
    monkeypatch.setitem(GIT_ENV, "GIT_TEST_ASSUME_DIFFERENT_OWNER", "1")
    return tmp_path


@pytest.mark.parametrize("path", LOOKUP_DOCS)
def test_every_doc_runs_the_script_and_copies_no_commands(path: str) -> None:
    assert lookup_problems(path, read(path)) == []


@pytest.mark.parametrize("name", REVIEW_SKILLS)
def test_no_review_skill_copies_the_lookups_commands(name: str) -> None:
    # a skill sends to the template's command, and copying the script's own would leave two places to keep in step
    assert copied_commands(skill(name)) == []


LOOKUP_HEADER = "# REVIEW.md\n\nRun `.venv/bin/python scripts/review_lookup.py BAK-56`.\n"


@pytest.mark.parametrize(
    "path, text, problems",
    [
        # only REVIEW.md's header counts (review_text.instructions)
        ("REVIEW.md", LOOKUP_HEADER + "\n## Status\n\n- [ ] **TST-1 · quotes `git log -p`** · `a`\n", []),
        ("REVIEW.md", LOOKUP_HEADER + "\n## Status\n\n- [ ] **TST-1 · quotes `awk`** · `a`\n", []),
        ("REVIEW.md", LOOKUP_HEADER + "Or `git log -p`.\n\n## Status\n", ["git log -p"]),
        ("REVIEW.md", "# REVIEW.md\n\n## Status\n\n" + LOOKUP_HEADER, ["no command that runs the script"]),
        (TEMPLATE, LOOKUP_HEADER + "\n## Status\n\n- [ ] **ID · quotes `git log -p`** · `a`\n", ["git log -p"]),
        (TEMPLATE, LOOKUP_HEADER + "An awkward word, then `awk`.\n", ["awk"]),
        (TEMPLATE, LOOKUP_HEADER + "Or `git log\n-p`, wrapped across a line.\n", ["git log -p"]),
    ],
)
def test_the_lookup_check_reads_the_header_of_review_md_only(path: str, text: str, problems: list[str]) -> None:
    assert lookup_problems(path, text) == problems


def test_the_script_works_from_any_folder_of_the_repo(repo: Path) -> None:
    (repo / "sub" / "folder").mkdir(parents=True)
    assert "the finding" in _lookup(repo / "sub" / "folder", "BAK-56")
    _commit(repo, "# REVIEW.md\n")
    assert "the finding" in _lookup(repo / "sub" / "folder", "BAK-56")
    assert _last_used(repo / "sub" / "folder") == ["BAK-56", "TST-10"]


def test_the_script_says_when_it_isnt_in_a_repo(tmp_path: Path) -> None:
    done = _script(tmp_path, "BAK-56")
    assert done.returncode == 1 and done.stdout == "" and "fatal: not a git repository" in done.stderr, done.stderr


def _list_files_of(repo: Path, monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """docs_text.repo_files of `repo`. It runs git in the tests' own process, so the tests' git settings go there."""
    for name in [name for name in os.environ if name.startswith("GIT_")]:
        monkeypatch.delenv(name)
    for name, value in GIT_ENV.items():
        monkeypatch.setenv(name, value)
    monkeypatch.setattr(docs_text, "ROOT", str(repo))
    return docs_text.repo_files()


def test_the_list_of_the_repositorys_files_gives_gits_own_reason_when_git_refuses(
    refusing_repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    with pytest.raises(AssertionError, match="dubious ownership"):
        _list_files_of(refusing_repo, monkeypatch)


def test_the_list_of_the_repositorys_files_keeps_a_name_past_ascii(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _git(tmp_path, "init", "-q")
    (tmp_path / "not\u0103.md").write_text("x\n", encoding="utf-8")
    assert _list_files_of(tmp_path, monkeypatch) == ["not\u0103.md"]


def test_the_script_gives_gits_own_reason_when_git_refuses(refusing_repo: Path) -> None:
    done = _script(refusing_repo, "BAK-56")
    assert done.returncode == 1 and done.stdout == "" and "dubious ownership" in done.stderr, done.stderr


@pytest.mark.parametrize("finding", ["hlp-56", "BAK", "56", "BAK-5x", "../REVIEW"])
def test_the_script_refuses_what_isnt_an_id(tmp_path: Path, finding: str) -> None:
    done = _script(tmp_path, finding)
    assert done.returncode == 2 and done.stdout == "" and "BAK-56" in done.stderr


def test_a_removed_finding_comes_back_whole_and_alone(repo: Path) -> None:
    _commit(repo, "# REVIEW.md\n")
    found = _lookup(repo, "BAK-56")
    assert found.startswith("- [x] **BAK-56 · the finding**")
    assert "Its body." in found and "Resolution: not reproduced." in found
    assert "TST-9" not in found and "BAK-5 ·" not in found


def test_a_shorter_id_doesnt_match_a_longer_one(repo: Path) -> None:
    _commit(repo, "# REVIEW.md\n")
    found = _lookup(repo, "BAK-5")
    assert "a shorter id" in found and "the finding" not in found


def test_the_last_finding_of_a_section_stops_at_the_section(repo: Path) -> None:
    _commit(repo, "# REVIEW.md\n")
    found = _lookup(repo, "TST-10")
    assert "last in its section" in found and "Next section" not in found


def test_a_later_cleanup_still_finds_what_an_earlier_one_removed(repo: Path) -> None:
    _commit(repo, "# REVIEW.md\n")
    _commit(repo, "# REVIEW.md\n\n- [ ] **NEW-1 · a later finding** · `e.py`\n  - Its body.\n")
    _commit(repo, "# REVIEW.md\n\nagain\n")
    assert "the finding" in _lookup(repo, "BAK-56")
    assert "a later finding" in _lookup(repo, "NEW-1")


def test_checking_a_finding_off_doesnt_hide_its_removal(repo: Path) -> None:
    _commit(repo, FULL.replace("- [x] **BAK-56", "- [ ] **BAK-56"))
    _commit(repo, FULL)
    _commit(repo, "# REVIEW.md\n")
    assert "the finding" in _lookup(repo, "BAK-56")


def test_a_finding_still_in_the_file_is_printed_as_it_is_now(repo: Path) -> None:
    """Before any cleanup the newest commit is the one that added it, and the commit before that doesn't have it."""
    assert "the finding" in _lookup(repo, "BAK-56"), "added in the only commit"
    _commit(repo, FULL.replace("Its body.", "Its newer body."))
    assert "Its newer body." in _lookup(repo, "BAK-56")
    (repo / "REVIEW.md").write_text(FULL.replace("Its body.", "Not committed yet."), encoding="utf-8")
    assert "Not committed yet." in _lookup(repo, "BAK-56")


def test_a_finding_only_the_last_commit_has_is_printed(repo: Path) -> None:
    # REVIEW.md went missing, or a cleanup isn't committed yet
    (repo / "REVIEW.md").write_text("# REVIEW.md\n", encoding="utf-8")
    assert "the finding" in _lookup(repo, "BAK-56"), "removed from the file"
    (repo / "REVIEW.md").unlink()
    assert "the finding" in _lookup(repo, "BAK-56"), "the file is gone"


def test_an_id_that_never_existed_prints_nothing(repo: Path) -> None:
    _commit(repo, "# REVIEW.md\n")
    done = _script(repo, "BAK-999")
    assert done.returncode == 1 and done.stdout == ""
    assert "never existed" in done.stderr and "squash" in done.stderr


@pytest.mark.parametrize(
    "text, problem",
    [
        ("# REVIEW.md\n", "expected one"),
        ("**Last used:** BAK-1.\n**Last used:** BAK-2.\n", "expected one"),
        ("**Last used:** BAK-80.\n\n- [ ] **BAK-81 · forgot the counter** · `a.py`\n", "BAK-81 is above"),
        ("**Last used:** BAK-80.\n\n- [ ] **PLG-1 · new prefix, not added** · `a.py`\n", "PLG-1 is above"),
        ("**IDs.** **PLG** the plugin, **BAK** the bake.\n\n**Last used:** BAK-80.\n", "names PLG"),
        ("**IDs.** **BAK** the bake, **PLG**\nthe plugin.\n\n**Last used:** BAK-80.\n", "names PLG"),
        ("**IDs.** **PLUG** the plugin, **BAK** the bake.\n\n**Last used:** BAK-80.\n", "names PLUG"),  # no length set
    ],
)
def test_the_counter_check_catches(text: str, problem: str) -> None:
    assert any(problem in found for found in counter_problems(text))


@pytest.mark.parametrize(
    "text",
    [
        "**Last used:** BAK-80.\n\n- [x] **BAK-80 · the last one** · `a.py`\n",
        "**Last used:** BAK-80, TST-140.\n",  # after a cleanup: no entries, and the numbers stay
        "**Last used:** BAK-80.\n\n- [ ] **BAK-3 · an old open one** · `a.py`\n",
        "**Last used:** BAK-2.\n\n- [x] **BAK-2 · follows BAK-900** · `a.py`\n  - Questioned by TST-900.\n",
    ],
)
def test_the_counter_check_accepts(text: str) -> None:
    assert counter_problems(text) == []


@pytest.mark.parametrize("path", ("REVIEW.md", TEMPLATE))
def test_the_header_counters_cover_every_finding(path: str) -> None:
    assert counter_problems(read(path)) == []


def test_the_template_names_every_prefix_review_md_names() -> None:
    # a REVIEW.md made from the template takes its **IDs**, and its **Last used** covers them
    assert sorted(prefixes(read(TEMPLATE))) == sorted(prefixes(read("REVIEW.md")))


@pytest.mark.parametrize("name", REVIEW_SKILLS)
def test_each_skill_uses_the_counters(name: str) -> None:
    assert "**Last used**" in skill(name)


def test_the_template_says_what_each_prefix_covers() -> None:
    ids = flat(read(TEMPLATE).split("**IDs.**")[1].split(LAST_USED)[0])
    assert "**AGT** everything in `.claude/`" in ids and "takes the prefix of its first location" in ids


def _counter_against_history(repo: str | Path) -> list[str]:
    """`counter_against_history` of the REVIEW.md in the git repository `repo`, against the file's history."""
    history = _git(repo, "log", "-p", "-U0", "--format=", "--no-color", "--no-ext-diff", "--", "REVIEW.md").stdout
    return counter_against_history(history, Path(repo, "REVIEW.md").read_text(encoding="utf-8"))


TWO_ENTRIES = "**Last used:** BAK-81, TST-140.\n\n- [x] **BAK-81 · one** · `a.py`\n- [x] **TST-140 · two** · `b.py`\n"
AFTER_CLEANUP = "**Last used:** BAK-81, TST-140.\n"


@pytest.fixture
def reviewed(tmp_path: Path) -> Path:
    """A repo whose REVIEW.md had two findings, both removed by a committed cleanup."""
    _git(tmp_path, "init", "-q")
    _commit(tmp_path, TWO_ENTRIES)
    _commit(tmp_path, AFTER_CLEANUP)
    return tmp_path


def _shallow_clone(source: Path, tmp_path_factory: pytest.TempPathFactory) -> Path:
    """A clone of the repository `source` that holds only its last commit."""
    clone = tmp_path_factory.mktemp("shallow") / "clone"
    _git(clone.parent, "clone", "-q", "--depth", "1", source.as_uri(), str(clone))
    return clone


def test_a_cleanup_leaves_the_counter_correct(reviewed: Path) -> None:
    assert _counter_against_history(reviewed) == []


@pytest.mark.parametrize(
    "line",
    [
        "**Last used:** BAK-10, TST-140.",  # lowered, with no entry left in the file to contradict it
        "**Last used:** TST-140.",  # a prefix dropped
        "no counter line at all",
    ],
)
def test_lowering_the_counter_fails_even_when_committed(reviewed: Path, line: str) -> None:
    (reviewed / "REVIEW.md").write_text(line + "\n", encoding="utf-8")
    assert _counter_against_history(reviewed), "not committed"
    _commit(reviewed, line + "\n")
    assert _counter_against_history(reviewed), "committing it mustn't make it pass"


@pytest.mark.parametrize("line", ["**Last used:** BAK-82, TST-140.", "**Last used:** BAK-81, TST-140, AGT-5."])
def test_raising_the_counter_with_no_finding_fails_until_committed(reviewed: Path, line: str) -> None:
    """Once committed it can't be told from a finding a squash lost, and all it does is skip a number."""
    (reviewed / "REVIEW.md").write_text(line + "\n", encoding="utf-8")
    assert _counter_against_history(reviewed)
    _commit(reviewed, line + "\n")
    assert _counter_against_history(reviewed) == []


def _squashed_away(repo: Path) -> None:
    """BAK-2 was added and cleaned up on one branch, then squashed: main only ever saw the counter move."""
    _git(repo, "init", "-q")
    _commit(repo, "**Last used:** BAK-1.\n\n- [x] **BAK-1 · old** · `a.py`\n")
    _commit(repo, "**Last used:** BAK-2.\n")


def test_a_finding_lost_in_a_squash_keeps_its_number(tmp_path: Path) -> None:
    _squashed_away(tmp_path)
    assert _counter_against_history(tmp_path) == [], "the counter stays as it is, and that is right"


def test_a_finding_lost_in_a_squash_prints_nothing_but_its_number_isnt_reused(tmp_path: Path) -> None:
    _squashed_away(tmp_path)
    assert _lookup(tmp_path, "BAK-2") == ""
    _delete_review(tmp_path)
    assert _last_used(tmp_path) == ["BAK-2"]


BY_MODEL_SAMPLE = (
    "## Reviews by model\n\n" + BY_MODEL_HEADER + "\n"
    "|---|---|---|---|---|---|---|\n"
    "| 2026-11-20, first | Opus | 4 | 8 [1 Medium, 7 Low] | 5 [1 Medium, 4 Low] | 1,021,051 | 17 min |\n"
    "| 2026-11-20, first | Sonnet | 4 | 7 [2 Low-medium, 5 Low] | 4 [1 Low-medium, 3 Low] | 971,644 | 11 min |\n"
    "| 2026-11-20, the first review's fixes | Opus (developer) | 1 | 2 [2 Low] | 2 [2 Low] | 412,300 | 9 min |\n"
    "| 2026-11-20, second | Sonnet | 2 | 0 | 0 | 373,952 | 8 min |\n"
    "| 2026-11-20, the second review's fixes | Opus (developer) | 1 | 0 | 0 | 158,200 | 4 min |\n"
    "| **Total** | all | **12** | **17 [1 Medium, 2 Low-medium, 14 Low]** | **11 [1 Medium, 1 Low-medium, 9 Low]** "
    "| **2,937,147** | **49 min** |\n"
    "\n## Review log\n"
)


def test_the_table_by_models_total_sums_its_rows() -> None:
    # the lead adds each round's rows and updates the Total by hand
    assert by_model_problems(BY_MODEL_SAMPLE) == []
    assert by_model_problems(read("REVIEW.md")) == []


@pytest.mark.parametrize(
    ("change", "reported"),
    [
        (lambda s: s.replace("**2,937,147**", "**2,937,146**"), "Tokens: the rows sum to 2937147"),
        (
            lambda s: s.replace("| 4 [1 Low-medium, 3 Low] |", "| 5 [1 Low-medium, 4 Low] |"),
            "Found only by this model: the rows sum to 12",
        ),
        (lambda s: s.replace("| 17 min |", "| 17 minutes |"), "Time: a cell that is no number"),
        (lambda s: s.replace("| **Total** |", "| 2026-11-20, third |"), "no **Total** row"),
        # the severities in the findings cells: each one's Total sums the rows' too
        (
            lambda s: s.replace("**17 [1 Medium, 2 Low-medium, 14 Low]**", "**17 [2 Medium, 1 Low-medium, 14 Low]**"),
            "Real findings: the rows' Medium sum to 1, the Total says 2",
        ),
        (lambda s: s.replace("| 8 [1 Medium, 7 Low] |", "| 8 [1 Medium, 6 Low] |"), "its severities sum to 7"),
        (
            lambda s: s.replace("| 2 [2 Low] | 2 [2 Low] |", "| 2 | 2 [2 Low] |"),
            "Real findings: 2: its severities sum to 0",
        ),
        (lambda s: s.replace("7 [2 Low-medium, 5 Low]", "7 [5 Low, 2 Low-medium]"), "no count of findings by severity"),
        (lambda s: s.replace("8 [1 Medium, 7 Low]", "8 [1 Critical, 7 Low]"), "no count of findings by severity"),
        (lambda s: s.replace("8 [1 Medium, 7 Low]", "8 [0 High, 1 Medium, 7 Low]"), "no count of findings by severity"),
        (lambda s: s.replace("| 1 | 2 [2 Low] |", "| 2 | 2 [2 Low] |"), "a developer's row counts 1 instance"),
        # the sums go by the columns' places, so a column added or moved must change the check too
        (lambda s: s.replace("| Tokens | Time |", "| Tokens | Time | Cost |"), "the header row"),
    ],
)
def test_the_table_by_models_check_catches_a_slip(change: Callable[[str], str], reported: str) -> None:
    assert change(BY_MODEL_SAMPLE) != BY_MODEL_SAMPLE, "the sample must hold what this case changes"
    assert any(reported in problem for problem in by_model_problems(change(BY_MODEL_SAMPLE)))


def test_the_templates_table_by_model_has_the_header_row_the_check_sums_by() -> None:
    # the template's table has no rows: its header row is checked all the same
    template = read(TEMPLATE)
    assert by_model_problems(template) == []
    assert by_model_problems(template.replace("| Tokens | Time |", "| Tokens | Time | Cost |")) != []


def test_review_md_explains_itself_as_the_template_does() -> None:
    assert explanations(read("REVIEW.md")) == explanations(read(TEMPLATE))


def test_every_entry_names_who_found_it() -> None:
    found = re.compile(r"· found \d{4}-\d{2}-\d{2} by .+ \([^)]+\)$")
    assert [title for title in entry_titles(read("REVIEW.md")) if not found.search(title)] == []


def test_the_templates_examples_keep_their_title_on_one_line() -> None:
    # the checks read an entry's title only to the end of its line
    titles: list[str] = re.findall("(?m)^" + ENTRY + "ID · .*$", read(TEMPLATE))
    assert len(titles) == 2 and [title for title in titles if not title.endswith("by `<who> (<model>)`")] == []


def test_a_new_finding_must_move_the_counter(reviewed: Path) -> None:
    entry = "- [ ] **BAK-82 · new** · `a.py`\n"
    (reviewed / "REVIEW.md").write_text("%s\n%s" % (AFTER_CLEANUP, entry), encoding="utf-8")
    assert _counter_against_history(reviewed) == ["BAK: **Last used** says 81, the highest ever used is 82"]
    (reviewed / "REVIEW.md").write_text("**Last used:** BAK-82, TST-140.\n\n" + entry, encoding="utf-8")
    assert _counter_against_history(reviewed) == []


def _counter_in_full_history(repo: str | Path) -> list[str]:
    """`_counter_against_history` of `repo`, or why it can't be checked there: the counter needs the file's whole
    history, which a shallow clone lacks. Where git can't tell, the reason is git's own words."""
    done = _git(repo, "rev-parse", "--is-shallow-repository", check=False)
    answer = done.stdout.strip()
    if answer == "true":
        return ["needs a clone with full history: %s is a shallow clone, run git fetch --unshallow" % repo]
    if answer != "false":
        return ["needs a clone with full history: git rev-parse in %s says %s" % (repo, done.stderr.strip())]
    return _counter_against_history(repo)


def test_the_counter_shows_the_highest_number_ever_used_in_review_md() -> None:
    assert _counter_in_full_history(ROOT) == []


def test_the_counter_check_fails_where_the_history_is_missing(
    reviewed: Path, tmp_path_factory: pytest.TempPathFactory
) -> None:
    # why it fails rather than passes: the `blender-check` skill, When the final check fails. The shallow clone's one
    # commit holds the counter as it is now, so the check against its history alone would pass
    clone = _shallow_clone(reviewed, tmp_path_factory)
    assert _counter_in_full_history(clone) == [
        "needs a clone with full history: %s is a shallow clone, run git fetch --unshallow" % clone
    ]
    [plain] = _counter_in_full_history(tmp_path_factory.mktemp("plain"))
    assert plain.startswith("needs a clone with full history") and "fatal: not a git repository" in plain, plain


def test_the_counter_check_gives_gits_own_reason_when_git_refuses(refusing_repo: Path) -> None:
    [refused] = _counter_in_full_history(refusing_repo)
    assert refused.startswith("needs a clone with full history") and "dubious ownership" in refused, refused


def test_a_full_history_still_gets_its_counter_checked(reviewed: Path) -> None:
    (reviewed / "REVIEW.md").write_text("**Last used:** BAK-80, TST-140.\n", encoding="utf-8")
    assert _counter_in_full_history(reviewed) == ["BAK: **Last used** says 80, the highest ever used is 81"]


def _delete_review(repo: Path) -> None:
    _git(repo, "rm", "-q", "REVIEW.md")
    _git(repo, "commit", "-qm", "delete REVIEW.md")


def _recreated(repo: Path) -> str:
    """REVIEW.md made from the template, with **Last used** set as the skill says: each number the script prints in
    place of its prefix's 0."""
    text = read(TEMPLATE)
    for found in _last_used(repo):
        prefix = found.split("-")[0]
        assert "%s-0" % prefix in text or prefix not in prefixes(text)
        text = text.replace("%s-0" % prefix, found)
    return text


def test_the_template_alone_would_reuse_numbers_after_a_deletion(reviewed: Path) -> None:
    _delete_review(reviewed)
    (reviewed / "REVIEW.md").write_text(read(TEMPLATE), encoding="utf-8")
    assert [line.split(":")[0] for line in _counter_against_history(reviewed)] == ["BAK", "TST"]


def test_a_recreated_file_gets_its_counters_from_history(reviewed: Path) -> None:
    _delete_review(reviewed)
    assert _last_used(reviewed) == ["BAK-81", "TST-140"]
    recreated = _recreated(reviewed)
    used: list[str] = re.findall(r"(?m)^%s.*$" % LAST_USED_LINE, recreated)
    assert len(used) == 1, used
    ids: list[str] = re.findall(ID, used[0])
    assert {"BAK-81", "TST-140", "AGT-0"} <= set(ids)
    (reviewed / "REVIEW.md").write_text(recreated, encoding="utf-8")
    assert _counter_against_history(reviewed) == []


def test_a_recreated_file_still_finds_what_was_deleted(reviewed: Path) -> None:
    _delete_review(reviewed)
    _commit(reviewed, _recreated(reviewed))
    assert "one" in _lookup(reviewed, "BAK-81")


def test_the_numbers_survive_a_second_deletion(reviewed: Path) -> None:
    _delete_review(reviewed)
    text = _recreated(reviewed).replace("BAK-81,", "BAK-82,") + "\n- [ ] **BAK-82 · newer** · `a.py`\n"
    _commit(reviewed, text)
    assert _counter_against_history(reviewed) == []
    _delete_review(reviewed)
    assert _last_used(reviewed) == ["BAK-82", "TST-140"]


def test_the_restore_command_ignores_ids_named_in_an_entrys_text(tmp_path: Path) -> None:
    _git(tmp_path, "init", "-q")
    _commit(tmp_path, "- [x] **BAK-2 · follows BAK-900** · `a.py`\n  - Questioned by TST-900.\n")
    assert _last_used(tmp_path) == ["BAK-2"]


def test_a_shallow_clone_says_so_instead_of_guessing(reviewed: Path, tmp_path_factory: pytest.TempPathFactory) -> None:
    """The history that holds the numbers and the removed entries isn't in the clone."""
    _delete_review(reviewed)
    shallow = _shallow_clone(reviewed, tmp_path_factory)
    for args in (["--last-used"], ["BAK-81"]):
        done = _script(shallow, *args)
        assert done.returncode == 1 and done.stdout == "" and "shallow" in done.stderr, args


def test_last_used_prints_a_line_ready_to_paste(reviewed: Path) -> None:
    assert _script(reviewed, "--last-used").stdout == "**Last used:** BAK-81, TST-140.\n"


def test_last_used_with_no_history_says_so(tmp_path: Path) -> None:
    _git(tmp_path, "init", "-q")
    done = _script(tmp_path, "--last-used")
    assert done.returncode == 0 and done.stdout == "" and "stay at 0" in done.stderr


def test_a_prefix_never_used_may_stay_at_zero(tmp_path: Path) -> None:
    """A new project's file made from the template: nothing used yet, and that is correct."""
    _git(tmp_path, "init", "-q")
    _commit(tmp_path, read(TEMPLATE))
    assert _counter_against_history(tmp_path) == []


def _two_branches(repo: Path, theirs: str, mine: str) -> None:
    """Both branches add a finding from the same counters, in different sections; theirs merges into main first."""
    _git(repo, "init", "-q", "-b", "main")
    _commit(repo, _review("BAK-1"))
    _git(repo, "checkout", "-qb", "mine")
    (repo / "mine.py").write_text("# %s\n" % mine, encoding="utf-8")
    _git(repo, "add", "mine.py")
    _commit(repo, _review(mine, low=_finding(mine, "my finding")))
    _git(repo, "checkout", "-q", "main")
    _git(repo, "checkout", "-qb", "theirs")
    (repo / "theirs.py").write_text("# %s\n" % theirs, encoding="utf-8")
    _git(repo, "add", "theirs.py")
    _commit(repo, _review(theirs, medium=_finding(theirs, "their finding")))
    _git(repo, "checkout", "-q", "main")
    _git(repo, "merge", "-q", "--squash", "theirs")
    _git(repo, "commit", "-qm", "their branch, squashed")
    _git(repo, "checkout", "-q", "mine")


def _review(raised: str, medium: str = "", low: str = "") -> str:
    """The REVIEW.md of `_two_branches`: the **Last used** line of main's, BAK-1 and TST-1, with the prefix of `raised`
    raised to it, then the entries `medium` and `low` added to those sections, each away from the other and from the
    line."""
    counters = re.sub(r"%s-\d+" % raised.split("-")[0], raised, "BAK-1, TST-1")
    return "**Last used:** %s.\n\n## Medium\n%s\n## Low\n\n- [x] **BAK-1 · old** · `a.py`\n%s" % (counters, medium, low)


def _finding(finding: str, title: str) -> str:
    return "\n- [ ] **%s · %s** · `x.py`\n" % (finding, title)


MERGES = [("merge", "--no-edit", "main"), ("merge", "--squash", "main"), ("rebase", "main")]


@pytest.mark.parametrize("how", MERGES)
def test_two_branches_raising_different_counters_conflict_on_that_line(tmp_path: Path, how: tuple[str, ...]) -> None:
    """Even for different prefixes: it is one line, so a branch can't pass silently with a stale number. Their findings
    are in different sections, so only that line can conflict."""
    _two_branches(tmp_path, "TST-2", "BAK-2")
    assert _git(tmp_path, *how, check=False).returncode != 0
    found = conflicts((tmp_path / "REVIEW.md").read_text(encoding="utf-8"))
    assert len(found) == 1 and all(line.startswith(LAST_USED + " ") for line in found[0]), found


@pytest.mark.parametrize("how", MERGES)
def test_two_branches_taking_the_same_number_fail_the_check_of_ids_used_twice(
    tmp_path: Path, how: tuple[str, ...]
) -> None:
    """Both raise the line the same way, so git takes it without a conflict: the check of IDs used twice catches it."""
    _two_branches(tmp_path, "BAK-2", "BAK-2")
    _git(tmp_path, *how)
    assert used_twice((tmp_path / "REVIEW.md").read_text(encoding="utf-8")) == ["BAK-2"]


def test_the_second_branch_renumbers_from_mains_counters(tmp_path: Path) -> None:
    _two_branches(tmp_path, "BAK-2", "BAK-2")
    own = _git(tmp_path, "diff", "main...HEAD").stdout
    assert "mine.py" in own and "theirs.py" not in own, "this diff shows only the references this branch added"
    _git(tmp_path, "merge", "--no-edit", "main")  # both raised the line the same way
    resolved = _review("BAK-3", medium=_finding("BAK-2", "their finding"), low=_finding("BAK-3", "my finding"))
    (tmp_path / "mine.py").write_text("# BAK-3\n", encoding="utf-8")
    _git(tmp_path, "add", "mine.py")
    _commit(tmp_path, resolved)
    assert _last_used(tmp_path) == ["BAK-3", "TST-1"]
    assert _counter_against_history(tmp_path) == []
    assert "their finding" in _lookup(tmp_path, "BAK-2") and "my finding" in _lookup(tmp_path, "BAK-3")


def test_no_id_is_used_twice_in_review_md() -> None:
    assert used_twice(read("REVIEW.md")) == []


def test_the_twice_check_catches_a_repeat_and_accepts_no_findings() -> None:
    assert used_twice("- [x] **BAK-1 · one** · `a`\n- [ ] **BAK-1 · two** · `b`\n- [x] **BAK-2 · three** · `c`\n") == [
        "BAK-1"
    ]
    assert used_twice("# REVIEW.md\n") == [], "a cleanup with no open findings leaves none"


def test_every_entry_a_follow_up_questions_says_so() -> None:
    # a reader of an old entry takes its resolution as standing, not seeing that a later finding
    # questioned it. The message gives every missing line, as the list's diff shows only the first
    missing = unquestioned(read("REVIEW.md"))
    assert not missing, "; ".join(missing)


def test_the_questioned_check_catches_a_missing_line_and_skips_a_removed_entry() -> None:
    text = (
        "- [x] **BAK-1 · old** · `a`\n  - **Resolution: done.**\n  - Questioned by BAK-3, BAK-4 (2026-11-20).\n"
        "- [x] **BAK-2 · another old one** · `b`\n\n"
        "- [ ] **BAK-3 · new · follows BAK-1 and BAK-2, generation 2** · `c`\n"
        "- [ ] **BAK-4 · newer · follows BAK-1, BAK-9, generation 2** · `d`\n"  # a cleanup removed BAK-9
        "- [ ] **BAK-5 · The check follows BAK-2 in its own words** · `e`\n"  # no mark
        "  - Questioned by BAK-6 (2026-11-20).\n"  # under another entry than the one BAK-6 follows
        "\n## Low\n\n- [ ] **BAK-6 · last · follows BAK-2, generation 3** · `f`\n"
    )
    assert unquestioned(text) == ["BAK-2: Questioned by BAK-3", "BAK-2: Questioned by BAK-6"]


def test_every_checked_entry_starts_its_resolution_with_a_wording() -> None:
    # a finding moved to ROADMAP.md is closed with the fifth wording, which names the item. The message gives every
    # such entry, as the list's diff shows only the first
    found = unworded(read("REVIEW.md"))
    assert not found, ", ".join(found)


def test_the_template_gives_the_wordings_the_check_accepts() -> None:
    # each in backticks (docs_text.py's comment on HTML_TAG)
    template = flat(read(TEMPLATE))
    listed = ", ".join("`%s`" % wording for wording in (*WORDINGS[:-1], WORDINGS[-1] + " (item N, the user, <date>)"))
    assert "with one of these wordings: %s." % listed in template
    assert "**Resolution: %s**" % " | ".join(WORDINGS) in template


def test_review_mds_header_writes_no_placeholder_github_drops() -> None:
    # a placeholder of a tag's form goes in backticks (docs_text.py's comment on HTML_TAG). The template, with every
    # other doc, is test_docs.py's; REVIEW.md's entries keep their wording
    assert bare_tags(header(read("REVIEW.md"))) == []


def test_the_wording_check_catches_a_resolution_without_one() -> None:
    decided = "2026-11-20"  # apart from "the user, ", so that the test of attributions (test_docs.py) finds none here
    text = (
        "- [x] **BAK-1 · one** · `a`\n  - **Resolution: done** (2026-11-20).\n"
        "- [x] **BAK-2 · two** · `b`\n  - **Resolution: not a bug** (2026-11-20).\n"
        "- [x] **BAK-3 · three** · `c`\n  - **Resolution: not reproducible** (2026-11-20).\n"
        f"- [x] **BAK-4 · four** · `d`\n  - **Resolution: won't fix** (the user, {decided}).\n"
        f"- [x] **BAK-5 · five** · `e`\n  - **Resolution: moved to ROADMAP.md** (item 112, the user, {decided}).\n"
        "- [x] **BAK-6 · no item named** · `f`\n  - **Resolution: moved to ROADMAP.md** (2026-11-20).\n"
        "- [x] **BAK-7 · another word** · `g`\n  - **Resolution: fixed** (2026-11-20).\n"
        "- [x] **BAK-8 · no resolution** · `h`\n  - **Defect.** It fails.\n"
        "- [ ] **BAK-9 · open** · `i`\n"
        # a quote of a resolution, in the text before the entry's own resolution line
        "- [x] **BAK-11 · a quote first** · `k`\n  - **Scenario.** It says `**Resolution: done**`.\n"
        "  - **Resolution: fixed** (2026-11-20).\n"
        "\n## Low\n\n- [x] **BAK-10 · last** · `j`\n  - **Resolution: done** (2026-11-20).\n"
    )
    assert unworded(text) == ["BAK-6", "BAK-7", "BAK-8", "BAK-11"]


def _cleaned_up(text: str) -> str:
    """REVIEW.md as a cleanup with no open findings leaves it: the header kept, the status table reset, the table by model
    emptied to the template's section, everything else gone (the `cleanup-review` skill)."""
    template = read(TEMPLATE)  # its status table counts nothing, and its table by model has no rows
    return (
        text[: text.index("## Status")]
        + template[template.index("## Status\n") : template.index("## Review log")]
        + "## Review log\n\n## High\n\n## Medium-high\n\n## Medium\n\n## Low-medium\n\n## Low\n"
    )


def _status_table(counts: dict[str, tuple[int, int]]) -> str:
    rows = "".join("| %s | %d | %d |\n" % (severity, *counts[severity]) for severity in SEVERITIES)
    opened, resolved = sum(c[0] for c in counts.values()), sum(c[1] for c in counts.values())
    return "## Status\n\n| Severity | Open | Resolved |\n|---|---|---|\n%s| **Total** | **%d** | **%d** |\n" % (
        rows,
        opened,
        resolved,
    )


def test_the_status_table_counts_the_entries_in_review_md() -> None:
    assert status_problems(read("REVIEW.md")) == []


def _sample_review(status: str) -> str:
    return (
        status
        + "\n## Review log\n\n- [x] **BAK-9 · not an entry of a section** · `a`\n"
        + "\n## High\n\n- [ ] **BAK-1 · open** · `a`\n  - **Defect.** A body.\n"
        + "\n## Medium-high\n\n## Medium\n\n- [x] **BAK-2 · resolved** · `b`\n- [x] **BAK-3 · resolved** · `c`\n"
        + "\n## Low-medium\n\n## Low\n"
    )


SAMPLE_COUNTS = {"High": (1, 0), "Medium-high": (0, 0), "Medium": (0, 2), "Low-medium": (0, 0), "Low": (0, 0)}


def test_the_status_check_accepts_a_table_that_matches_its_sections() -> None:
    assert status_problems(_sample_review(_status_table(SAMPLE_COUNTS))) == []


@pytest.mark.parametrize(
    ("change", "reported"),
    [
        (lambda s: s.replace("| High | 1 | 0 |", "| High | 0 | 0 |"), "High: the table says 0 open and 0 resolved"),
        (
            lambda s: s.replace("| Medium | 0 | 2 |", "| Medium | 0 | 3 |"),
            "Medium: the table says 0 open and 3 resolved",
        ),
        (lambda s: s.replace("**1** | **2**", "**1** | **9**"), "Total: the table says 1 open and 9 resolved"),
        (lambda s: s.replace("| Low | 0 | 0 |\n", ""), "Low: no row"),
        (lambda s: s.replace("## Low\n", ""), "Low: no section"),
        (lambda s: s.replace("| **Total** | **1** | **2** |\n", ""), "no Total row"),
        (lambda s: s.replace("## Status\n", ""), "no ## Status"),
    ],
)
def test_the_status_check_catches_a_table_that_does_not_match(change: Callable[[str], str], reported: str) -> None:
    text = _sample_review(_status_table(SAMPLE_COUNTS))
    assert change(text) != text, "the sample must hold what this case changes"
    assert any(reported in problem for problem in status_problems(change(text)))


def test_the_status_check_catches_resolved_counts_a_cleanup_left_behind() -> None:
    stale = _status_table({**dict.fromkeys(SEVERITIES, (0, 0)), "Low": (0, 241)})
    cleaned = _cleaned_up(read("REVIEW.md"))
    fresh = cleaned[cleaned.index("## Status") :].split("\n## ", 1)[0]
    assert any("Low:" in problem for problem in status_problems(cleaned.replace(fresh, stale.rstrip("\n"))))


def test_a_cleaned_up_file_passes_the_checks_on_the_file() -> None:
    cleaned = _cleaned_up(read("REVIEW.md"))
    assert used_twice(cleaned) == [] and counter_problems(cleaned) == [] and status_problems(cleaned) == []
    assert unquestioned(cleaned) == []
    assert ".venv/bin/python scripts/review_lookup.py BAK-56" in cleaned
    # the cleanup leaves the table by model's section with its header row, and no rows
    assert "\n## Reviews by model\n" in cleaned and by_model_rows(cleaned) == []
