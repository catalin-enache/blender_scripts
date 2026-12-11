"""The environment for git in a repository a test makes of its own, and the making of one, which the tests of the
tooling share."""

import os
import subprocess
from collections.abc import Mapping
from pathlib import Path

import pytest


def git_env(environ: Mapping[str, str]) -> dict[str, str]:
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


def set_git_env(monkeypatch: pytest.MonkeyPatch, env: Mapping[str, str]) -> None:
    """Gives the test's own process `env`'s variables of git, for the code under test that runs git there, until the
    test ends."""
    for name in [name for name in os.environ if name.startswith("GIT_")]:
        monkeypatch.delenv(name)
    for name, value in env.items():
        monkeypatch.setenv(name, value)


def git(root: Path, *args: str) -> str:
    """Git's `args`, run in `root` with the tests' settings (`git_env`), and what it printed. A failure fails the test
    with git's own words."""
    done = subprocess.run(
        ["git", *args], cwd=root, env=git_env(os.environ), capture_output=True, text=True, encoding="utf-8"
    )
    assert done.returncode == 0, done.stderr
    return done.stdout.strip()


def pushed_repository(root: Path, files: Mapping[str, str]) -> None:
    """Makes `root` a repository on the branch `main`, whose `files`, their texts by their paths in it, are committed
    and pushed. Its remote `origin` is a bare repository beside it, named `root`'s name with `.git` after it, so a push
    from `root` goes there and nowhere else."""
    for path, text in files.items():
        (root / path).parent.mkdir(parents=True, exist_ok=True)
        (root / path).write_text(text, encoding="utf-8")
    remote = root.with_name(root.name + ".git")
    git(root.parent, "init", "-q", "--bare", "-b", "main", str(remote))
    git(root, "init", "-q", "-b", "main")
    git(root, "add", ".")
    git(root, "commit", "-qm", "the files")
    git(root, "remote", "add", "origin", str(remote))
    git(root, "push", "-q", "-u", "origin", "main")
