"""What the tests of the build script, `scripts/build_plugin.py`, share: loading it, typed by what they use of it."""

from pathlib import Path
from typing import TYPE_CHECKING, Literal, Protocol

from hook_calls import load_script

from conftest import ROOT

# The part of the version a release raises: the script's `Part`, which mypy checks through the protocol
Part = Literal["major", "minor", "patch"]


class BuildPlugin(Protocol):
    """What the tests use of the build script."""

    ROOT: Path
    DIST: Path
    RELEASE_ZIP: str

    @property
    def CannotBuild(self) -> type[Exception]: ...

    def newest_blender(self, applications: Path) -> Path: ...

    def release(self, part: Part, blender: Path, root: Path, gh: str) -> None: ...

    def main(self) -> int: ...


if TYPE_CHECKING:  # mypy checks the protocol against the script: a change of a member it names fails the check
    from scripts import build_plugin

    _build_plugin: BuildPlugin = build_plugin


def load_build_script() -> BuildPlugin:
    """The build script, loaded as a module of its own: each test gets a fresh one, which it may change."""
    return load_script(Path(ROOT, "scripts", "build_plugin.py"))
