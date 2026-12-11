"""Every Python file in the repository passes ruff's lint rules, is formatted by ruff (ruff.toml), and has no sleep or
timer that isn't listed with its reason (`.claude/rules/python.md`, Never wait a measured time)."""

import ast
import configparser
import os
import subprocess
import sys
import tomllib
from collections import Counter
from collections.abc import Iterable

import pytest
from docs_text import read, repo_docs, repo_texts, rule
from review_text import instructions

from conftest import ROOT


def _ruff(*args: str, stdin: str | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, "-m", "ruff", *args], cwd=ROOT, capture_output=True, text=True, input=stdin)


def test_ruff_check_finds_nothing() -> None:
    result = _ruff("check", "--no-cache", ".")
    assert result.returncode == 0, result.stdout + result.stderr


@pytest.mark.parametrize(("args", "source"), [(("check",), "import os\n"), (("format", "--check"), "x=1\n")])
def test_ruff_skips_claude_codes_worktrees(args: tuple[str, ...], source: str) -> None:
    # Claude Code makes its worktrees in `.claude/worktrees/`, copies of every file: a command that names one of their
    # files would lint and rewrite it (ruff.toml). The source, sent as a file of that path, fails the command anywhere
    # else. mypy skips them too (mypy.ini)
    for path, skipped in ((".claude/worktrees/w/x.py", True), ("tests/x.py", False)):
        result = _ruff(*args, "--no-cache", "--stdin-filename", path, "-", stdin=source)
        assert (result.returncode == 0) == skipped, (path, result.stdout + result.stderr)


@pytest.mark.parametrize("folder", ["tests", "examples"])
def test_ruff_reports_in_a_jobs_tests_and_examples_what_it_ignores_in_its_modules(folder: str) -> None:
    # ruff.toml ignores B905 and RUF005 in some modules of Collection Bake, for reasons about their code. What ruff
    # reports in the job's tests and examples is fixed instead (`.claude/rules/python.md`, Never silence a diagnostic)
    source = "a = [1]\nb = list(zip(a, a))\nc = a + [2]\n"
    path = "plugin/kve_automation/jobs/collection_bake/%s/x.py" % folder
    result = _ruff("check", "--no-cache", "--select", "B905,RUF005", "--stdin-filename", path, "-", stdin=source)
    assert "B905" in result.stdout and "RUF005" in result.stdout, result.stdout + result.stderr


def test_every_file_is_formatted() -> None:
    result = _ruff("format", "--check", "--no-cache", ".")
    assert result.returncode == 0, result.stdout + result.stderr + "\nRun: .venv/bin/ruff format ."


# the last part of the name of each call that waits a time: a sleep, a timer, an alarm, a modal operator's timer,
# `faulthandler`'s limit. `_waits` also finds Blender's timer, `bpy.app.timers.register`
WAITING = ("sleep", "Timer", "call_later", "alarm", "setitimer", "event_timer_add", "dump_traceback_later")
# the waits that stay, each keyed by its file and the call as `ast.unparse` writes it, and given how many times the file
# has it and the reason (`.claude/rules/python.md`, Never wait a measured time)
STAYS: dict[tuple[str, str], tuple[int, str]] = {
    ("run_tests.py", "faulthandler.dump_traceback_later(TEST_LIMIT, exit=True)"): (
        1,
        "the limit of one test, past which the Blender suite ends as hung: a safety net (TEST_LIMIT's comment)",
    ),
    ("plugin/kve_automation/shared/run.py", "window_manager.event_timer_add(0.0, window=window)"): (
        2,
        "no time: each timer's event comes at Blender's next turn of its loop. The first comes after Blender drew the"
        " busy run button, and starts the job. The second comes after the clicks made during the job, and ends the run"
        " (`RunOperator`'s `invoke` and `modal`)",
    ),
}


def _waits(code: str) -> list[str]:
    """The calls in the Python `code` that wait a time (WAITING), each as `ast.unparse` writes it."""
    waits: list[str] = []
    for node in ast.walk(ast.parse(code)):
        if isinstance(node, ast.Call):
            callee = ast.unparse(node.func)
            if callee.rsplit(".", 1)[-1] in WAITING or callee.endswith("timers.register"):
                waits.append(ast.unparse(node))
    return waits


@pytest.mark.parametrize(
    ("code", "waits"),
    [
        ("import time\ntime.sleep(0.5)\n", ["time.sleep(0.5)"]),
        ("from time import sleep\nsleep(2)\n", ["sleep(2)"]),
        ("async def f():\n    await asyncio.sleep(1)\n", ["asyncio.sleep(1)"]),
        ("threading.Timer(\n    2, f\n).start()\n", ["threading.Timer(2, f)"]),  # a call over several lines
        ("bpy.app.timers.register(step, first_interval=0.1)\n", ["bpy.app.timers.register(step, first_interval=0.1)"]),
        ("loop.call_later(1, f)\nsignal.alarm(5)\n", ["loop.call_later(1, f)", "signal.alarm(5)"]),
        ("signal.setitimer(signal.ITIMER_REAL, 0.5)\n", ["signal.setitimer(signal.ITIMER_REAL, 0.5)"]),
        # a limit that ends the process, such as `run_tests.py`'s on each test
        ("faulthandler.dump_traceback_later(5, exit=True)\n", ["faulthandler.dump_traceback_later(5, exit=True)"]),
        # a modal operator's timer
        ("wm.event_timer_add(0.1, window=w)\n", ["wm.event_timer_add(0.1, window=w)"]),
        # a process's end, waited for with a limit; a sleep named in a comment or a string
        ("subprocess.run(['ls'], timeout=60)\n", []),
        ("# time.sleep(1)\nx = 'time.sleep(1)'\n", []),
    ],
)
def test_the_finder_finds_each_sleep_and_timer(code: str, waits: list[str]) -> None:
    assert sorted(_waits(code)) == sorted(waits)


def _found_waits(texts: Iterable[tuple[str, str]]) -> Counter[tuple[str, str]]:
    """The waits (`_waits`) of the Python files of `texts`, each a file's name and its text, keyed as STAYS is and
    counted."""
    return Counter((name, wait) for name, text in texts if name.endswith(".py") for wait in _waits(text))


def test_each_wait_of_a_file_counts() -> None:
    # an entry of STAYS gives its reason to as many waits as it counts, not to a later copy of its call in its file
    assert _found_waits([("x.py", "time.sleep(0.1)\ntime.sleep(0.1)\n")]) == {("x.py", "time.sleep(0.1)"): 2}


def test_nothing_waits_a_measured_time_but_the_waits_that_stay() -> None:
    assert _found_waits(repo_texts()) == {wait: count for wait, (count, _) in STAYS.items()}, "found, then listed"


def test_everything_is_for_the_python_of_blender() -> None:
    # `.claude/rules/python.md`, One Python: no file is checked as another version, and the environment the README
    # makes, which runs these tests, has that Python too
    with open(os.path.join(ROOT, "ruff.toml"), "rb") as f:
        ruff: dict[str, object] = tomllib.load(f)
    mypy = configparser.ConfigParser()
    mypy.read(os.path.join(ROOT, "mypy.ini"), encoding="utf-8")
    assert ruff["target-version"] == "py313" and "per-file-target-version" not in ruff
    assert mypy["mypy"]["python_version"] == "3.13"
    assert "uv venv --python 3.13\n" in read("README.md")
    assert "**One Python: 3.13,**" in rule("python.md")
    assert sys.version_info[:2] == (3, 13)


def _runs_python3(name: str, text: str) -> bool:
    """Whether the `instructions` of the doc `name`, whose text is `text`, run a script of `scripts/` with `python3`."""
    return "python3 scripts/" in instructions(name, text)


@pytest.mark.parametrize(
    "name, text, runs",
    [
        ("REVIEW.md", "# REVIEW.md\n\n## Status\n\n- [ ] **TST-1 · quotes `python3 scripts/x.py`** · `a`\n", False),
        ("REVIEW.md", "# REVIEW.md\n\nRun `python3 scripts/x.py`.\n\n## Status\n", True),
        ("README.md", "# README.md\n\n## Status\n\nRun `python3 scripts/x.py`.\n", True),
        ("README.md", "# README.md\n\nRun `python3\nscripts/x.py`, wrapped across a line.\n", True),
    ],
)
def test_the_check_of_python3_reads_the_header_of_review_md_only(name: str, text: str, runs: bool) -> None:
    assert _runs_python3(name, text) == runs


def test_the_docs_and_the_scripts_run_the_scripts_with_that_python() -> None:
    # (`.claude/rules/python.md`, One Python). A script's docstring says how to run it
    scripts = [(name, text) for name, text in repo_texts() if name.startswith("scripts/")]
    assert {"scripts/review_lookup.py", "scripts/build_plugin.py"} <= {name for name, _ in scripts}
    texts = (*repo_docs(), ("REVIEW.md", read("REVIEW.md")), *scripts)
    assert [name for name, text in texts if _runs_python3(name, text)] == []
