"""Run the tests of the plugin and of its jobs, inside Blender but without a window.

    blender -b --factory-startup --python-exit-code 1 -P run_tests.py
    blender -b --factory-startup --python-exit-code 1 -P run_tests.py -- uv_map

The second one runs only the tests that the word "uv_map" picks (`find_tests`). A word that picks no test stops the
run before any test runs, and is named. A run that finds no test fails. A test still running after TEST_LIMIT seconds
ends the run (`WatchedResult`).
"""

import faulthandler
import sys
import unittest
from pathlib import Path
from typing import NoReturn

import bpy

# a test still running after this many seconds has hung. A safety net far above any test's time, not the time a test
# should take (`.claude/rules/python.md`, Never wait a measured time). Each run lists its 5 slowest tests (`durations`
# in `main`)
TEST_LIMIT = 120


def find_tests(root: Path, words: list[str]) -> unittest.TestSuite:
    """The tests in `root`, of the plugin and of each of its jobs. With words, only the tests that have one of them in
    their name or in their class's, or whose full name is one of them. The name of the file alone doesn't count: a word
    in it would pick every test."""
    loader = unittest.TestLoader()
    # of the full name, "file.Class.test"
    loader.testNamePatterns = [*(f"*.*{word}*" for word in words), *words] or None
    suite = unittest.TestSuite()
    # every folder goes on the path before any test loads, as a job's tests import the plugin's (`plugin/tests`)
    folders = sorted([*root.glob("*/tests"), *root.glob("plugin/kve_automation/jobs/*/tests")])
    sys.path[:0] = [str(folder) for folder in folders]
    for folder in folders:
        for file in sorted(folder.glob("test_*.py")):
            suite.addTests(loader.loadTestsFromName(file.stem))
    return suite


class WatchedResult(unittest.TextTestResult):
    """The runner's result, which ends the run when a test runs past TEST_LIMIT: Python's `faulthandler` prints every
    thread's stack, which names the test and its line, and Blender exits 1, rather than waiting forever (measured
    2026-12-07 in Blender 5.2.3)."""

    def startTest(self, test: unittest.TestCase) -> None:
        super().startTest(test)
        faulthandler.dump_traceback_later(TEST_LIMIT, exit=True)

    def stopTest(self, test: unittest.TestCase) -> None:
        faulthandler.cancel_dump_traceback_later()
        super().stopTest(test)


class WatchedRunner(unittest.TextTestRunner):
    """Python's runner, which prints each test's name and outcome and the run's count, with WatchedResult as its result.
    `_makeResult` is the hook Python's docs give for that. mypy refuses `resultclass=WatchedResult`, as typeshed has a
    result class take any stream, where the runner gives it its own."""

    def _makeResult(self) -> WatchedResult:
        return WatchedResult(self.stream, self.descriptions, self.verbosity, durations=self.durations)


def main() -> NoReturn:
    if not bpy.app.background:
        raise RuntimeError(
            "The tests empty the open file again and again, so they only run without a "
            "window. Use the command at the top of run_tests.py."
        )
    words = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    root = Path(__file__).resolve().parent
    unmatched = [word for word in words if not find_tests(root, [word]).countTestCases()]
    if unmatched:
        print("No test is picked by %s, so none ran." % " or ".join('"%s"' % word for word in unmatched))
        sys.exit(1)
    result = WatchedRunner(stream=sys.stdout, verbosity=2, durations=5).run(find_tests(root, words))
    # Python's runner calls a run of no test successful, where a test that didn't run hasn't passed (the `blender-check`
    # skill, When the final check fails)
    sys.exit(0 if result.wasSuccessful() and result.testsRun else 1)


if __name__ == "__main__":
    main()
