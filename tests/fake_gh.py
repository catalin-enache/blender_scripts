"""A fake `gh`, which stands in for GitHub's so that no test reaches GitHub, and the log of its calls: what the tests of
the build script, `scripts/build_plugin.py`, share for its release."""

import json
import sys
from collections.abc import Mapping
from pathlib import Path

ADDRESS = (
    "https://github.com/someone/somewhere/releases/tag/v1.0.1"  # what the fake `gh` prints as it creates a release
)

# The fake `gh`, run with the tests' Python: it writes the folder it runs in, then its arguments, as one list in
# `calls.jsonl` beside it. FAILS maps the word of `gh release <word>`, or `api` for `gh api`, to the words that call
# fails with: it prints them and exits 1, as GitHub's `gh` does. `api` prints REFS, the refs of the tags whose name
# starts with the release's, one per line. `create` prints the release's address
FAKE_GH = """\
#!%s
import json, os, sys
from pathlib import Path

FAILS, REFS, ADDRESS = %r, %r, %r
with Path(__file__).with_name("calls.jsonl").open("a", encoding="utf-8") as calls:
    print(json.dumps([os.getcwd(), *sys.argv[1:]]), file=calls)
word = sys.argv[1] if sys.argv[1] == "api" else sys.argv[2]
if word in FAILS:
    sys.exit(FAILS[word])
if word == "api":
    print(REFS, end="")
if word == "create":
    print(ADDRESS)
"""


def fake_gh(folder: Path, fails: Mapping[str, str] = {}, refs: str = "") -> Path:
    """A fake `gh` in `folder` (FAKE_GH): each call in `fails` fails with its words, and `gh api` prints `refs`."""
    gh = folder / "gh"
    gh.write_text(FAKE_GH % (sys.executable, dict(fails), refs, ADDRESS), encoding="utf-8")
    gh.chmod(0o755)
    return gh


def _strings(value: object) -> list[str]:
    """`value`, a list of strings in the fake `gh`'s log: a `list[str]` for mypy, unlike the `list[Any]` that
    `isinstance` narrows to."""
    assert isinstance(value, list), value
    strings = [item for item in value if isinstance(item, str)]
    assert strings == value, value
    return strings


def calls_of(gh: Path, repo: Path) -> list[list[str]]:
    """The arguments of each call of the fake `gh`, in order. Each call ran in the folder `repo`, the repository's."""
    log = gh.with_name("calls.jsonl")
    lines = log.read_text(encoding="utf-8").splitlines() if log.exists() else []
    calls = [_strings(json.loads(line)) for line in lines]
    assert {Path(cwd).resolve() for cwd, *_ in calls} <= {repo.resolve()}
    return [args for _, *args in calls]
