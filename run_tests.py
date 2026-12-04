"""Run the tests of all the scripts, inside Blender but without a window.

    blender -b --factory-startup --python-exit-code 1 -P run_tests.py
    blender -b --factory-startup --python-exit-code 1 -P run_tests.py -- uv_map

The second one only runs the tests that have "uv_map" in their name.
Every script keeps its tests in its own folder: <script>/tests/test_<script>.py
"""

import sys
import unittest
from pathlib import Path

import bpy


def main() -> None:
    if not bpy.app.background:
        raise RuntimeError("The tests empty the open file again and again, so they only run without a "
                           "window. Use the command at the top of run_tests.py.")
    arguments = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    loader = unittest.TestLoader()
    if arguments:
        loader.testNamePatterns = [f"*{text}*" for text in arguments]
    suite = unittest.TestSuite()
    for folder in sorted(Path(__file__).resolve().parent.glob("*/tests")):
        sys.path.insert(0, str(folder))
        for file in sorted(folder.glob("test_*.py")):
            suite.addTests(loader.loadTestsFromName(file.stem))
    if not suite.countTestCases():
        print("No test has that in its name.")
        sys.exit(1)
    result = unittest.TextTestRunner(stream=sys.stdout, verbosity=2, durations=5).run(suite)
    sys.exit(0 if result.wasSuccessful() else 1)


main()
