"""Every Python file in the repository is typed: mypy, strict (mypy.ini), finds nothing."""

import configparser
import importlib.metadata
import re
import subprocess
import sys
from pathlib import Path
from textwrap import dedent

import pytest
from docs_text import repo_files

from conftest import ROOT


def _mypy(cache: Path, *args: str) -> subprocess.CompletedProcess[str]:
    """mypy run from the repository's root, where it finds mypy.ini."""
    return subprocess.run(
        [sys.executable, "-m", "mypy", "--no-color-output", "--cache-dir", str(cache), *args],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )


def _config() -> configparser.ConfigParser:
    config = configparser.ConfigParser()
    config.read(Path(ROOT, "mypy.ini"), encoding="utf-8")
    return config


def _python_files() -> list[str]:
    return [name for name in repo_files() if name.endswith(".py")]


def test_the_checkers_and_what_they_read_are_pinned_to_the_versions_installed() -> None:
    # requirements-dev.txt pins the checkers and what they read, and says why. The environment it made has those
    # versions
    pins: dict[str, str] = dict(
        re.findall(r"(?m)^([\w.-]+)==(\S+)$", Path(ROOT, "requirements-dev.txt").read_text(encoding="utf-8"))
    )
    names = ("fake-bpy-module-5.2", "numpy", "mypy", "ruff", "pytest")
    assert {name: pins.get(name) for name in names} == {name: importlib.metadata.version(name) for name in names}


def test_mypy_strict_finds_nothing(tmp_path: Path) -> None:
    result = _mypy(tmp_path)
    assert result.returncode == 0, result.stdout + result.stderr


def test_mypy_reaches_the_python_files_in_hidden_folders() -> None:
    # mypy.ini names the hidden folders that hold Python files, and not .claude/worktrees (its comment on `files`)
    named = [entry.strip().rstrip("/") + "/" for entry in _config()["mypy"]["files"].split(",") if entry.strip() != "."]
    assert [entry for entry in named if ".claude/worktrees/".startswith(entry)] == []
    hidden = [name for name in _python_files() if any(part.startswith(".") for part in name.split("/")[:-1])]
    assert ".claude/hooks/large_reads.py" in hidden
    assert [name for name in hidden if not name.startswith(tuple(named))] == []


def _sets_the_whole_file(path: Path) -> bool:
    """Whether the Python file at `path` holds a comment that mypy reads as settings of the whole file.

    One is a line starting with `# mypy: `. Another is a bare `# type: ignore` on a line of its own before the file's
    first statement: mypy then reports nothing in the file, `ignore-without-code` included (measured 2026-12-05). The
    check refuses a `# type: ignore` on a line of its own anywhere, as the mark `.claude/rules/python.md` gives goes on
    the line mypy reports."""
    return bool(re.search(r"(?m)^(?:# mypy: |[ \t]*#[ \t]*type:[ \t]*ignore)", path.read_text(encoding="utf-8-sig")))


def test_no_file_has_settings_of_its_own() -> None:
    # the rules of `.claude/rules/python.md`, Typing, are for every file: no section of mypy.ini for some modules, and
    # no comment that sets mypy for a whole file (_sets_the_whole_file)
    assert _config().sections() == ["mypy"]
    assert [name for name in _python_files() if _sets_the_whole_file(Path(ROOT, name))] == []


@pytest.mark.parametrize(
    ("text", "sets"),
    [
        ('# mypy: disable-error-code="explicit-any"\n', True),
        # an editor's byte-order mark: mypy reads the line past it (measured 2026-12-05)
        ('\ufeff# mypy: disable-error-code="explicit-any"\n', True),
        ("#!/usr/bin/env python\n  # type: ignore\nimport json\n", True),
        ("#type:ignore\nimport json\n", True),
        ("a = 1  # type: ignore[explicit-any]  # the mark, on the line mypy reports\n", False),
        ("a = 1  # mypy: on a line of code, no setting\n", False),
    ],
)
def test_the_check_of_a_files_own_settings_finds_them(tmp_path: Path, text: str, sets: bool) -> None:
    path = tmp_path / "probe.py"
    path.write_text(text, encoding="utf-8")
    assert _sets_the_whole_file(path) == sets


def test_mypy_knows_every_tests_folder_of_the_plugin_and_its_jobs() -> None:
    # the tests of the plugin and of each job import the modules beside them by their bare name, as Blender runs them
    path = _config()["mypy"]["mypy_path"]
    folders = {str(Path(name).parent) for name in _python_files() if re.fullmatch(r".+/tests/[^/]+\.py", name)}
    assert folders and [folder for folder in folders if "$MYPY_CONFIG_FILE_DIR/%s" % folder not in path] == []


# Each line ending in "# reported" must draw mypy's explicit-any error, one ending in "# reported: <code>" the error of
# that code, and no other line any error. `strict` reports an untyped def, and `warn_unreachable` a branch that can't
# happen (mypy.ini). mypy itself refuses a job's setting in Blender's form, and reads the plain type of the form
# `.claude/rules/python.md` gives (A job's setting)
PROBE = dedent("""\
    import json
    from collections import defaultdict
    from collections.abc import Callable
    from typing import TYPE_CHECKING, Any, cast

    from bpy.props import IntProperty
    from bpy.types import PropertyGroup

    a: Any = 1  # reported
    b: dict[str, Any] = {}  # reported
    c: Callable[..., int] = len  # reported
    d = cast(Any, 1)  # reported
    Pair = tuple[str, Any]  # reported
    e: Any = 1  # type: ignore[explicit-any]  # the mark `.claude/rules/python.md` asks for
    f = json.loads("1")
    g: Any = 1  # type: ignore  # reported: ignore-without-code
    j = defaultdict[str, Any](int)  # an Any inside an expression, which mypy doesn't report


    def h(x: Any) -> None: ...  # reported


    def i(  # type: ignore[explicit-any]  # on the def line of a signature over several lines
        x: Any,
    ) -> None: ...


    def k(x):  # reported: no-untyped-def
        return x


    def m(x: int) -> int:
        if x is None:
            return 0  # reported: unreachable
        return x


    class Blenders(PropertyGroup):
        count: IntProperty(name="Count")  # reported: valid-type


    class Both(PropertyGroup):
        if TYPE_CHECKING:
            count: int
        else:
            count: IntProperty(name="Count")


    def read_count(group: Both) -> int:
        return group.count
    """)


def test_mypy_refuses_what_mypy_ini_asks_in_the_tooling_and_in_the_plugins_code(tmp_path: Path) -> None:
    # The probes are a file of the tooling and, for the plugin's code, a file in a folder of its own. mypy names them
    # `counted_reads`, as it names `tests/counted_reads.py`, and `collection_bake`, from the second file's name, as its
    # folder has no `__init__.py`. A section of mypy.ini for either name would show here. One for the job's own modules,
    # `plugin.kve_automation.jobs.collection_bake.*`, wouldn't: test_no_file_has_settings_of_its_own refuses any section
    probes = ("counted_reads.py", "collection_bake/collection_bake.py")
    for name in probes:
        (tmp_path / name).parent.mkdir(exist_ok=True)
        (tmp_path / name).write_text(PROBE, encoding="utf-8")
    result = _mypy(tmp_path / "cache", "--config-file", _probe_config(tmp_path), *(str(tmp_path / p) for p in probes))
    errors: list[tuple[str, str]] = re.findall(r"(\w+\.py:\d+): error: .*\[([a-z-]+)\]$", result.stdout, re.MULTILINE)
    expected: set[tuple[str, str]] = {
        ("%s:%d" % (Path(name).name, n), reported[1] or "explicit-any")
        for name in probes
        for n, line in enumerate(PROBE.splitlines(), 1)
        if (reported := re.search(r"# reported(?:: ([a-z-]+))?$", line))
    }
    assert set(errors) == expected, result.stdout + result.stderr


def _probe_config(folder: Path) -> str:
    """mypy.ini without its paths, which would find the repository's own module of the probe's name first."""
    config = _config()
    for option in ("files", "mypy_path"):
        del config["mypy"][option]
    path = folder / "probe.ini"
    with path.open("w", encoding="utf-8") as f:
        config.write(f)
    return str(path)
