"""The build script, `scripts/build_plugin.py`: the Blender it runs, and how it releases the plugin on GitHub. A fake
`gh` stands in for GitHub's (`tests/fake_gh.py`), and each test's repository pushes to a bare repository beside it
(`tests/git_env.py`), so no test reaches GitHub or pushes to the real remote. The build of the zip runs Blender, so its
tests are the plugin's (`plugin/tests/test_kve_automation.py`), and a fake build stands in for it here. What README.md
says of the script: `tests/test_docs.py`."""

import os
import re
import shlex
import sys
import tomllib
from pathlib import Path

import pytest
from build_script import BuildPlugin, Part, load_build_script
from fake_gh import ADDRESS, calls_of, fake_gh
from git_env import git, git_env, pushed_repository, set_git_env

MANIFEST = "plugin/kve_automation/blender_manifest.toml"
# The plugin's manifest. The line of the manifest's schema ends as the line of the version does, as in the plugin's,
# and the release leaves it as it is
MANIFEST_TEXT = """\
schema_version = "1.0.0"
id = "kve_automation"
version = "1.0.0"
name = "KVE Automation"
blender_version_min = "5.4.1"
"""
BLENDER = Path("/Applications/Blender.app/Contents/MacOS/Blender")  # what the fake build gets, which runs no Blender
COMMITTED = "Version 1.0.1, for the release v1.0.1"  # the message of the commit that raises the version to 1.0.1


def _at(version: str) -> str:
    """MANIFEST_TEXT, with the plugin's version `version`."""
    return MANIFEST_TEXT.replace('\nversion = "1.0.0"', '\nversion = "%s"' % version)


@pytest.fixture
def repo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A repository on `main` whose plugin, manifest and LICENSE are committed and pushed to a bare repository beside it
    (`pushed_repository`). Git ignores its `dist/`, as the plugin's repository does. Git runs in it with the tests'
    settings, in the test's own process too, where the script runs it. The PATH leaves out GitHub's `gh`, so only the
    fake `gh` that a test gives the script can run."""
    set_git_env(monkeypatch, git_env(os.environ))
    monkeypatch.setenv("PATH", "/usr/bin:/bin")
    root = tmp_path / "repo"
    pushed_repository(
        root,
        {
            MANIFEST: MANIFEST_TEXT,
            "plugin/kve_automation/x.py": "x = 1\n",
            "LICENSE": "MIT License\n",
            ".gitignore": "dist/\n",
        },
    )
    return root


def _fake_build(blender: Path, plugin: Path, output: Path) -> Path:
    """Stands in for the script's build, which runs Blender. It writes the zip into `output`, named as Blender names it,
    with the manifest's text in it, so that a test reads the version it was built with."""
    assert blender == BLENDER
    text = (plugin / "blender_manifest.toml").read_text(encoding="utf-8")
    output.mkdir(exist_ok=True)
    built = output / ("kve_automation-%s.zip" % tomllib.loads(text)["version"])
    built.write_text(text, encoding="utf-8")
    return built


def _script(monkeypatch: pytest.MonkeyPatch) -> BuildPlugin:
    """The build script, with the fake build in place of its own."""
    script = load_build_script()
    monkeypatch.setattr(script, "build", _fake_build)
    return script


def _tags(tag: str) -> list[str]:
    """`gh`'s arguments that list the refs of the tags whose name starts with `tag`."""
    return ["api", "repos/{owner}/{repo}/git/matching-refs/tags/" + tag, "--jq", ".[].ref"]


def _remote_main(repo: Path) -> str:
    """The commit of `main` in the remote of `repo`, the bare repository beside it."""
    return git(repo, "ls-remote", "origin", "refs/heads/main").split()[0]


def _commit_and_push(repo: Path, path: str, text: str) -> None:
    """Writes `text` at `path` in `repo`, then commits and pushes it."""
    (repo / path).write_text(text, encoding="utf-8")
    git(repo, "commit", "-q", "--allow-empty", "-am", "a change")
    git(repo, "push", "-q")


def _refusing_hook(hook: Path) -> None:
    """Makes `hook`, a git hook's path, refuse each time it runs, with the words `<its name>: no`."""
    hook.parent.mkdir(exist_ok=True)
    hook.write_text("#!/bin/sh\necho '%s: no' >&2\nexit 1\n" % hook.name, encoding="utf-8")
    hook.chmod(0o755)


def _stops(script: BuildPlugin, repo: Path, gh: Path, stop: type[BaseException] | None = None) -> str:
    """What the release of the next version says as it stops with the exception `stop`, CannotBuild when none is
    given."""
    with pytest.raises(stop or script.CannotBuild) as raised:
        script.release("patch", BLENDER, repo, str(gh))
    return str(raised.value)


def _refusal(
    script: BuildPlugin, repo: Path, gh: Path, calls: list[list[str]], stop: type[BaseException] | None = None
) -> str:
    """What the release of the next version says as it stops with `stop` (`_stops`), once the test has checked that it
    changed nothing: no commit, no push, and the manifest as it was. It checks too that `gh` got `calls` alone, so that
    nothing was created on GitHub."""
    head, pushed, manifest = git(repo, "rev-parse", "HEAD"), _remote_main(repo), (repo / MANIFEST).read_bytes()
    said = _stops(script, repo, gh, stop)
    assert (git(repo, "rev-parse", "HEAD"), _remote_main(repo), (repo / MANIFEST).read_bytes()) == (
        head,
        pushed,
        manifest,
    )
    assert calls_of(gh, repo) == calls
    return said


def test_the_test_repository_is_on_main_and_pushes_to_a_bare_repository_beside_it(repo: Path, tmp_path: Path) -> None:
    # a push from a test's repository stays in the test's own folder
    assert (git(repo, "branch", "--show-current"), git(repo, "remote", "get-url", "origin")) == (
        "main",
        str(tmp_path / "repo.git"),
    )
    assert _remote_main(repo) == git(repo, "rev-parse", "HEAD") == git(repo, "rev-parse", "origin/main")


def test_the_newest_blender_is_the_app_of_the_highest_version(tmp_path: Path) -> None:
    # 5.10 comes after 5.3, and an app without a version comes first, as `sort -V` sorts them (the `blender-check`
    # skill, Finding Blender)
    for name in ("Blender_4.5.9.app", "Blender_5.10.0.app", "Blender_5.3.0.app", "Blender.app", "Other.app"):
        (tmp_path / name).mkdir()
    assert (
        load_build_script().newest_blender(tmp_path)
        == tmp_path / "Blender_5.10.0.app" / "Contents" / "MacOS" / "Blender"
    )


def test_without_a_blender_app_the_build_stops_and_says_where_it_looked(tmp_path: Path) -> None:
    script = load_build_script()
    with pytest.raises(script.CannotBuild, match="No Blender app in %s" % re.escape(str(tmp_path))):
        script.newest_blender(tmp_path)


@pytest.mark.parametrize("part, version", [("patch", "1.2.4"), ("minor", "1.3.0"), ("major", "2.0.0")])
def test_the_release_raises_the_manifests_version_by_the_part_named(
    repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, part: Part, version: str
) -> None:
    # from 1.2.3, where a raise that left the parts after the one named as they are would give other versions
    _commit_and_push(repo, MANIFEST, _at("1.2.3"))
    gh = fake_gh(tmp_path)
    _script(monkeypatch).release(part, BLENDER, repo, str(gh))
    raised = _at(version)
    assert (repo / MANIFEST).read_text(encoding="utf-8") == raised
    # the zip was built from the manifest raised, and the release is that version's
    assert (repo / "dist" / "kve_automation.zip").read_text(encoding="utf-8") == raised
    assert calls_of(gh, repo)[-1][:3] == ["release", "create", "v" + version]


def test_the_release_commits_the_version_alone_and_pushes_it(
    repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # a change of another file, staged, stays out of the commit, and stays staged
    (repo / "README.md").write_text("staged\n", encoding="utf-8")
    git(repo, "add", "README.md")
    before = git(repo, "rev-parse", "HEAD")
    _script(monkeypatch).release("patch", BLENDER, repo, str(fake_gh(tmp_path)))
    assert (git(repo, "rev-parse", "HEAD~1"), git(repo, "log", "-1", "--format=%s")) == (before, COMMITTED)
    assert git(repo, "diff", "--name-only", "HEAD~1", "HEAD") == MANIFEST
    assert git(repo, "show", "HEAD:" + MANIFEST) + "\n" == _at("1.0.1")
    assert _remote_main(repo) == git(repo, "rev-parse", "HEAD")
    assert git(repo, "status", "--porcelain") == "A  README.md"


@pytest.mark.parametrize(
    "maximum, needs",
    [
        ("", "It needs Blender 5.4.1 or newer."),
        ('blender_version_max = "6.1.0"\n', "It needs Blender 5.4.1 or newer, older than 6.1.0."),
    ],
)
def test_the_release_is_githubs_latest_with_the_zip_its_tag_and_its_text(
    repo: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    maximum: str,
    needs: str,
) -> None:
    _commit_and_push(repo, MANIFEST, MANIFEST_TEXT + maximum)
    gh = fake_gh(tmp_path, refs="refs/tags/v1.0.10\n")  # another version's tag, whose name starts with the release's
    _script(monkeypatch).release("patch", BLENDER, repo, str(gh))
    commit, zip_path = git(repo, "rev-parse", "HEAD"), repo / "dist" / "kve_automation.zip"
    notes = "KVE Automation 1.0.1, built from the commit %s.\n\n%s\n\nREADME.md says how to install it." % (
        commit,
        needs,
    )
    assert calls_of(gh, repo) == [
        _tags("v1.0.1"),
        [
            *["release", "create", "v1.0.1", str(zip_path), "--target", commit],
            *["--title", "KVE Automation 1.0.1", "--notes", notes, "--latest"],
        ],
    ]
    assert list((repo / "dist").iterdir()) == [zip_path]  # the zip as Blender named it is gone
    assert capsys.readouterr().out == (
        "Pushed the commit %s, which raises the version to 1.0.1, and built dist/kve_automation.zip.\n"
        "Made the GitHub release v1.0.1, now its Latest: %s\n" % (commit[:7], ADDRESS)
    )


@pytest.mark.parametrize(
    "commands, said",
    [
        (
            [["switch", "-q", "-c", "plugin"]],
            "The release is made from the branch main, which is not checked out. Switch to main, then run this again.",
        ),
        (
            [["commit", "-q", "--allow-empty", "-m", "not pushed"]],
            "main has commits that are not pushed. Push them, then run this again.",
        ),
        (
            # the push of the version would be refused
            [
                ["commit", "-q", "--allow-empty", "-m", "pushed from elsewhere"],
                ["push", "-q"],
                ["reset", "-q", "HEAD~1"],
            ],
            "origin/main has commits that main doesn't. Pull them, then run this again.",
        ),
    ],
)
def test_the_release_refuses_a_checkout_that_is_not_main_as_pushed(
    repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, commands: list[list[str]], said: str
) -> None:
    for command in commands:
        git(repo, *command)
    gh = fake_gh(tmp_path)
    assert _refusal(_script(monkeypatch), repo, gh, []) == said


@pytest.mark.parametrize("path", ["plugin/kve_automation/x.py", "plugin/kve_automation/y.py", MANIFEST, "LICENSE"])
def test_the_release_refuses_a_plugin_whose_changes_are_not_committed(
    repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, path: str
) -> None:
    # the zip is built from the checkout: it must be the commit's, which the release's tag names. A new file counts
    # too where git's status hides new files, as a person's setting can make it
    git(repo, "config", "status.showUntrackedFiles", "no")
    (repo / path).write_text("changed\n", encoding="utf-8")
    gh = fake_gh(tmp_path)
    assert _refusal(_script(monkeypatch), repo, gh, []) == (
        "plugin/ or LICENSE has changes that are not committed, so the zip would be no commit's code. Commit and push"
        " them, then run this again."
    )


def test_the_release_refuses_a_manifest_whose_version_it_cant_raise(
    repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _commit_and_push(repo, MANIFEST, _at("1.0"))
    gh = fake_gh(tmp_path)
    assert _refusal(_script(monkeypatch), repo, gh, []) == (
        'The manifest has no line such as version = "1.0.0", of three numbers, so the release can\'t raise its version.'
    )


@pytest.mark.parametrize(
    "fails, refs, said",
    [
        (
            {"api": "gh: api failed"},
            "",
            "`gh api` failed as it looked for the tag v1.0.1 on GitHub, so the release changed nothing. gh said: gh:"
            " api failed",
        ),
        (
            {},
            "refs/tags/v1.0.10\nrefs/tags/v1.0.1\n",
            "GitHub has the tag v1.0.1 already, so the release changed nothing. Look at the repository's tags and"
            " releases on GitHub before you run this again.",
        ),
    ],
)
def test_the_release_refuses_a_tag_that_github_has_or_cant_be_asked_about(
    repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, fails: dict[str, str], refs: str, said: str
) -> None:
    gh = fake_gh(tmp_path, fails, refs)
    assert _refusal(_script(monkeypatch), repo, gh, [_tags("v1.0.1")]) == said


def test_a_build_that_fails_puts_the_manifest_back_and_commits_nothing(
    repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    script = load_build_script()

    def build(blender: Path, plugin: Path, output: Path) -> Path:
        raise script.CannotBuild("Blender's extension validate failed:\nno")

    monkeypatch.setattr(script, "build", build)
    assert _refusal(script, repo, fake_gh(tmp_path), [_tags("v1.0.1")]) == (
        "Blender's extension validate failed:\nno\nThe release stopped before its commit, and put the manifest's"
        " version back to 1.0.0."
    )


def test_a_build_stopped_by_ctrl_c_puts_the_manifest_back_and_commits_nothing(
    repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    script = load_build_script()

    def build(blender: Path, plugin: Path, output: Path) -> Path:
        raise KeyboardInterrupt

    monkeypatch.setattr(script, "build", build)
    _refusal(script, repo, fake_gh(tmp_path), [_tags("v1.0.1")], KeyboardInterrupt)


def test_a_commit_that_fails_puts_the_manifest_back(
    repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _refusing_hook(repo / ".git" / "hooks" / "pre-commit")
    assert _refusal(_script(monkeypatch), repo, fake_gh(tmp_path), [_tags("v1.0.1")]) == (
        "git commit failed: pre-commit: no\nThe release stopped before its commit, and put the manifest's version back"
        " to 1.0.0."
    )


def test_a_push_that_fails_leaves_the_commit_on_this_computer_and_says_how_to_undo_it(
    repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _refusing_hook(tmp_path / "repo.git" / "hooks" / "pre-receive")
    gh, pushed = fake_gh(tmp_path), _remote_main(repo)
    said = _stops(_script(monkeypatch), repo, gh)
    commit = git(repo, "rev-parse", "HEAD")
    assert (git(repo, "log", "-1", "--format=%s"), _remote_main(repo)) == (COMMITTED, pushed)
    assert calls_of(gh, repo) == [_tags("v1.0.1")]
    assert said.startswith(
        "git push failed, so the commit %s, which raises the version to 1.0.1, is on this computer only, and nothing"
        " changed on GitHub. Undo the commit with `git reset --keep HEAD~1`, then run this again. git said: "
        % commit[:7]
    )
    assert "pre-receive hook declined" in said


def test_a_release_that_gh_fails_to_create_after_the_push_says_how_to_finish_it_by_hand(
    repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    gh = fake_gh(tmp_path, {"create": "gh: create failed"})
    said = _stops(_script(monkeypatch), repo, gh)
    commit = git(repo, "rev-parse", "HEAD")
    assert (git(repo, "log", "-1", "--format=%s"), _remote_main(repo)) == (COMMITTED, commit)
    create = calls_of(gh, repo)[-1]
    assert create[:2] == ["release", "create"]
    assert said == (
        "`gh release create` failed after the push of the commit %s, which raises the version to 1.0.1. GitHub may have"
        " a draft of the release v1.0.1. To finish the release by hand, delete that draft on the repository's releases"
        " page if it is there, then run, in the repository: %s\ngh said: gh: create failed"
        % (commit[:7], shlex.join([str(gh), *create]))
    )


def test_a_program_that_cant_be_run_stops_the_release_before_any_change_and_is_named(
    repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    script, missing = _script(monkeypatch), tmp_path / "no_gh"
    assert re.match("%s could not be run: " % re.escape(str(missing)), _refusal(script, repo, missing, []))
    gh = fake_gh(tmp_path)
    monkeypatch.setenv("PATH", str(tmp_path / "no_programs"))
    with pytest.raises(script.CannotBuild, match=r"^git could not be run: "):
        script.release("patch", BLENDER, repo, str(gh))
    assert (repo / MANIFEST).read_text(encoding="utf-8") == MANIFEST_TEXT
    assert calls_of(gh, repo) == []


def test_the_script_builds_the_zip_and_releases_it_only_when_asked_to(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    # the build and the release are the script's own, replaced: the tests above try them
    script = load_build_script()
    built_with: list[Path] = []
    released: list[tuple[Part, Path, Path, str]] = []

    def build(blender: Path) -> Path:
        built_with.append(blender)
        return script.DIST / "kve_automation-0.1.0.zip"

    def release(part: Part, blender: Path, root: Path, gh: str) -> None:
        released.append((part, blender, root, gh))

    monkeypatch.setattr(script, "newest_blender", lambda: tmp_path / "Blender")
    monkeypatch.setattr(script, "build", build)
    monkeypatch.setattr(script, "release", release)
    monkeypatch.setattr(sys, "argv", ["build_plugin.py"])
    assert (script.main(), released, capsys.readouterr().out) == (0, [], "Built dist/kve_automation-0.1.0.zip.\n")
    for words in (["--release"], ["--release", "minor"], ["--release", "major"]):
        monkeypatch.setattr(sys, "argv", ["build_plugin.py", *words])
        assert script.main() == 0
    # the newest Blender, and GitHub's `gh` in the repository the script is in
    blender, root = tmp_path / "Blender", script.ROOT
    assert released == [("patch", blender, root, "gh"), ("minor", blender, root, "gh"), ("major", blender, root, "gh")]
    assert built_with == [blender]


def test_the_script_says_why_it_cant_build_and_exits_1(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    script = load_build_script()
    newest_blender = script.newest_blender
    monkeypatch.setattr(script, "newest_blender", lambda: newest_blender(tmp_path))  # a Mac without Blender
    monkeypatch.setattr(sys, "argv", ["build_plugin.py"])
    assert script.main() == 1
    assert capsys.readouterr() == ("", "No Blender app in %s.\n" % tmp_path)


def test_the_script_exits_2_for_a_bad_argument(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(sys, "argv", ["build_plugin.py", "--release", "minr"])
    with pytest.raises(SystemExit) as exited:
        load_build_script().main()
    assert exited.value.code == 2
