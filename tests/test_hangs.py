"""A test that hangs ends its suite. Once the test runs past its suite's limit (`TEST_LIMIT` in `run_tests.py`,
`faulthandler_timeout` in `pytest.ini`), the suite prints every thread's stack, which names the test and its line, and
exits 1, rather than waiting forever. Each test here runs a suite of one test that never ends, with the limit at LIMIT."""

import configparser
import shutil
import subprocess
import sys
from pathlib import Path

from conftest import ROOT

# a test that never ends, for unittest and pytest alike
STUCK = """\
import threading
from unittest import TestCase

class Stuck(TestCase):
    def test_waits_forever(self):
        threading.Event().wait()
"""
LIMIT = 1  # seconds, the limit each suite runs with here
TIMED_OUT = "Timeout (0:00:%02d)!" % LIMIT  # what Python's `faulthandler` prints first, past the limit
STUCK_LINE = 'test_stuck.py", line 6 in test_waits_forever'  # the stuck test's line, in the stack


def _hung(command: list[str], root: Path) -> str:
    """What `command`, run in the folder `root`, printed on stdout. `root` holds a copy of the suite and STUCK, and the
    run must end as hung: it exits 1, and its stack shows the stuck test's line."""
    # a safety net, many times the limit: without the suite's watchdog, the run never ends
    result = subprocess.run(command, cwd=root, capture_output=True, text=True, timeout=60)
    assert result.returncode == 1 and TIMED_OUT in result.stderr and STUCK_LINE in result.stderr, result.stderr
    return result.stdout


def test_the_blender_suite_ends_when_a_test_runs_past_its_limit(tmp_path: Path) -> None:
    # `run_tests.py` runs inside Blender. Here a copy of it runs with a fake `bpy`, and with its limit set to LIMIT
    shutil.copy(Path(ROOT, "run_tests.py"), tmp_path)
    (tmp_path / "bpy.py").write_text("import types\n\napp = types.SimpleNamespace(background=True)\n", encoding="utf-8")
    folder = tmp_path / "sample" / "tests"
    folder.mkdir(parents=True)
    (folder / "test_stuck.py").write_text(STUCK, encoding="utf-8")
    limited = (
        f"import run_tests\nassert run_tests.TEST_LIMIT > {LIMIT}\nrun_tests.TEST_LIMIT = {LIMIT}\nrun_tests.main()\n"
    )
    printed = _hung([sys.executable, "-c", limited, "--", "Stuck"], tmp_path)
    # the name the suite printed before the test hung shows too, and the suite ended before its count
    assert "test_waits_forever (test_stuck.Stuck.test_waits_forever) ... " in printed and "Ran " not in printed, printed


def test_the_tooling_suite_ends_when_a_test_runs_past_its_limit(tmp_path: Path) -> None:
    # pytest's own watchdog, which `pytest.ini` sets. Here a copy of `pytest.ini` runs, with its limit set to LIMIT
    shutil.copy(Path(ROOT, "pytest.ini"), tmp_path)
    (tmp_path / "test_stuck.py").write_text(STUCK, encoding="utf-8")
    _hung([sys.executable, "-m", "pytest", "-q", "-o", f"faulthandler_timeout={LIMIT}", "test_stuck.py"], tmp_path)
    # the limit set above hides the one of `pytest.ini`, which must be there too
    ini = configparser.ConfigParser()
    ini.read(Path(ROOT, "pytest.ini"), encoding="utf-8")
    assert float(ini["pytest"]["faulthandler_timeout"]) > LIMIT
