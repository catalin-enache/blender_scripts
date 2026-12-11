"""The words after `--` pick the tests of the plugin and its jobs by name (`run_tests.py`), and a word that picks none
stops the run. `run_tests.py` runs inside Blender, so the module `bpy` is faked here: finding the tests doesn't use it."""

import shutil
import sys
import unittest
from pathlib import Path
from types import ModuleType, SimpleNamespace
from typing import TYPE_CHECKING, NoReturn, Protocol

import pytest
from hook_calls import load_script

from conftest import ROOT

SAMPLE = """\
from unittest import TestCase

class Uvs(TestCase):
    def test_padding(self): ...

class Maps(TestCase):
    def test_normal(self): ...
    def test_never_bake(self): ...
"""


FULL_NAME = "test_sample_bake.Uvs.test_padding"  # as unittest prints it


class RunTests(Protocol):
    """What the tests use of `run_tests.py`."""

    def find_tests(self, root: Path, words: list[str]) -> unittest.TestSuite: ...

    def main(self) -> NoReturn: ...


if TYPE_CHECKING:  # mypy checks the protocol against the script: a change of a member it names fails the check
    import run_tests

    _run_tests: RunTests = run_tests


def _load(path: Path) -> RunTests:
    """`run_tests.py`, or a copy of it, at `path`, loaded as a module."""
    return load_script(path)


def _sample(root: Path, monkeypatch: pytest.MonkeyPatch, background: bool = True) -> None:
    """A tests folder in `root`, holding SAMPLE, as the plugin's own `plugin/tests` is, and a fake `bpy` for Blender,
    without a window unless `background` is False."""
    bpy = ModuleType("bpy")
    monkeypatch.setattr(bpy, "app", SimpleNamespace(background=background), raising=False)
    monkeypatch.setitem(sys.modules, "bpy", bpy)
    monkeypatch.setattr(sys, "path", [*sys.path])
    folder = root / "sample_bake" / "tests"
    folder.mkdir(parents=True)
    (folder / "test_sample_bake.py").write_text(SAMPLE, encoding="utf-8")


def test_a_word_picks_tests_by_their_class_and_name_and_not_by_their_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # the file's name is in every test's full name, so a word in it ran the whole suite
    _sample(tmp_path, monkeypatch)
    find_tests = _load(Path(ROOT, "run_tests.py")).find_tests
    picked = {
        word: find_tests(tmp_path, word.split()).countTestCases()
        for word in ("", "bake", "sample", "Uvs", "Maps.test_normal", "normal padding", FULL_NAME)
    }
    assert picked == {
        "": 3,
        "bake": 1,
        "sample": 0,
        "Uvs": 1,
        "Maps.test_normal": 1,
        "normal padding": 2,
        FULL_NAME: 1,
    }


JOB_TEST = """\
from unittest import TestCase

from shared_by_the_plugins_tests import SHARED


class Job(TestCase):
    def test_job(self): ...
"""


def test_a_jobs_tests_are_found_in_the_plugin_and_import_what_the_plugins_tests_share(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # a job of the plugin keeps its tests in its own folder, and they import the plugin's test helpers by their bare
    # name, from `plugin/tests`, a folder whose path sorts after the job's
    _sample(tmp_path, monkeypatch)
    (tmp_path / "plugin" / "tests").mkdir(parents=True)
    (tmp_path / "plugin" / "tests" / "shared_by_the_plugins_tests.py").write_text("SHARED = 1\n", encoding="utf-8")
    job = tmp_path / "plugin" / "kve_automation" / "jobs" / "sample_job" / "tests"
    job.mkdir(parents=True)
    (job / "test_sample_job.py").write_text(JOB_TEST, encoding="utf-8")
    # a test that failed to import is found as `unittest.loader._FailedTest.test_sample_job`
    assert _ids(_load(Path(ROOT, "run_tests.py")).find_tests(tmp_path, ["Job"])) == ["test_sample_job.Job.test_job"]


def _ids(tests: unittest.TestSuite | unittest.TestCase) -> list[str]:
    """The full name of each test of a suite, through the suites inside it."""
    if isinstance(tests, unittest.TestCase):
        return [tests.id()]
    return [name for test in tests for name in _ids(test)]


def _run(
    root: Path, words: str, monkeypatch: pytest.MonkeyPatch, capfd: pytest.CaptureFixture[str]
) -> tuple[int | str | None, str]:
    """A copy of run_tests.py in `root` run as Blender runs it, with `words` after `--`: its exit code and its output.
    The output is caught at its file descriptors (`capfd`), as the runner's watchdog writes to that of stderr."""
    shutil.copy(Path(ROOT, "run_tests.py"), root)
    monkeypatch.setattr(sys, "argv", ["blender", "-b", "-P", "run_tests.py", "--", *words.split()])
    with pytest.raises(SystemExit) as exited:
        _load(root / "run_tests.py").main()
    return exited.value.code, capfd.readouterr().out


def test_a_blender_with_a_window_runs_no_test(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    _sample(tmp_path, monkeypatch, background=False)
    shutil.copy(Path(ROOT, "run_tests.py"), tmp_path)
    monkeypatch.setattr(sys, "argv", ["blender", "-P", "run_tests.py"])
    with pytest.raises(RuntimeError):
        _load(tmp_path / "run_tests.py").main()
    assert "Ran " not in capsys.readouterr().out


@pytest.mark.parametrize(
    "words, unmatched",
    [
        ("Uvs typo", ["typo"]),  # another word picks a test
        ("typo Maps.test_nromal", ["typo", "Maps.test_nromal"]),
    ],
)
def test_a_word_that_picks_no_test_stops_the_run_and_is_named(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capfd: pytest.CaptureFixture[str],
    words: str,
    unmatched: list[str],
) -> None:
    # a mistyped word stops the run and is named, rather than the other words' tests running alone
    _sample(tmp_path, monkeypatch)
    code, printed = _run(tmp_path, words, monkeypatch, capfd)
    assert code == 1 and "Ran " not in printed, printed
    assert [word for word in words.split() if word in printed] == unmatched, printed


def test_words_that_each_pick_a_test_run_them(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capfd: pytest.CaptureFixture[str]
) -> None:
    _sample(tmp_path, monkeypatch)
    code, printed = _run(tmp_path, "Uvs test_normal", monkeypatch, capfd)
    assert code == 0 and "Ran 2 tests" in printed, printed


def test_a_run_that_finds_no_test_fails(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capfd: pytest.CaptureFixture[str]
) -> None:
    # the tests moved where run_tests.py doesn't look (why it fails: its comment beside the exit)
    _sample(tmp_path, monkeypatch)
    (tmp_path / "sample_bake" / "tests").rename(tmp_path / "sample_bake" / "moved")
    code, printed = _run(tmp_path, "", monkeypatch, capfd)
    assert code == 1, printed
