"""Build the zip of the plugin KVE Automation, and release a new version of it on GitHub when asked to.

Usage, on a Mac, from the repository's root:
    .venv/bin/python scripts/build_plugin.py                  checks the plugin and builds its zip into dist/
    .venv/bin/python scripts/build_plugin.py --release        also releases it, with its version's last number raised
    .venv/bin/python scripts/build_plugin.py --release minor  raises the middle number instead, and `major` the first

The build:
- checks the plugin with Blender's `extension validate`, then builds the zip with Blender's `extension build`. The
  manifest's `[build]` says what the zip leaves out. Blender is the newest app installed in /Applications;
- deletes the zips that dist/ held before. Blender names the new one after the plugin's id and version;
- adds the repository's LICENSE to the zip: the MIT license asks its notice to go with every copy.

The release needs `gh`, logged in to GitHub. It stops before any change when:
- the branch checked out is not `main`;
- plugin/ or LICENSE has changes that are not committed;
- main has commits that are not pushed, or origin/main has commits that main doesn't;
- the manifest's version is not three numbers;
- GitHub has the tag of the new version already.

Then the release:
1. raises the manifest's version. The part named goes up by one, and the parts after it go back to 0;
2. builds the zip, and names it kve_automation.zip, the name it has on every release;
3. commits the manifest alone, and pushes the commit to origin/main;
4. makes the GitHub release `v<version>`, such as `v1.0.1`, at that commit, with the zip as its one file, and makes it
   GitHub's Latest. The release's text says the version, the Blender it needs, read from the manifest, and the commit.

The zip holds the commit's files, and any file in plugin/ that git ignores and the manifest doesn't leave out, such as a
merge's `.orig`, which is very unlikely there.

A step that fails says what it left:
- the build or the commit: the release puts the manifest's version back, and nothing is committed. It does so too when
  the build is stopped with Ctrl-C;
- the push: the commit stays on this computer only, and the message says how to undo it;
- `gh release create`, after the push: the message gives the command that finishes the release by hand.

Exit status: 0 when it built the zip, and released it if asked to; 1 when it can't (it says why); 2 for a bad argument.
"""

import argparse
import re
import shlex
import subprocess
import sys
import tomllib
import zipfile
from pathlib import Path
from typing import Literal, Protocol, get_args

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugin" / "kve_automation"
DIST = ROOT / "dist"
LICENSE = ROOT / "LICENSE"
APPLICATIONS = Path("/Applications")
# The zip's name on every release, so that the address `releases/latest/download/<name>` gives the newest version's
RELEASE_ZIP = PLUGIN.name + ".zip"
MANIFEST = PLUGIN.relative_to(ROOT) / "blender_manifest.toml"  # in the repository

Part = Literal["major", "minor", "patch"]  # the part of the version that a release raises
PARTS: tuple[Part, ...] = get_args(Part)
VERSION_LINE = re.compile(r'^version = "(\d+)\.(\d+)\.(\d+)"$', re.MULTILINE)  # the manifest's line of the version


class CannotBuild(Exception):
    """The zip can't be built or released on GitHub, and the message says why."""


def _run(command: list[str], cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    """Runs a program and keeps what it printed. Raises CannotBuild when the program can't be run."""
    try:
        return subprocess.run(command, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    except OSError as e:
        raise CannotBuild("%s could not be run: %s" % (command[0], e)) from e


def _said(done: subprocess.CompletedProcess[str]) -> str:
    """What a program printed about its failure."""
    return (done.stderr.strip() + "\n" + done.stdout.strip()).strip()


def newest_blender(applications: Path = APPLICATIONS) -> Path:
    """Blender's program in the Blender app of the highest version: 5.10 comes after 5.3. Raises CannotBuild when there
    is none."""
    apps = sorted(applications.glob("Blender*.app"), key=lambda app: [int(n) for n in re.findall(r"\d+", app.name)])
    if not apps:
        raise CannotBuild("No Blender app in %s." % applications)
    return apps[-1] / "Contents" / "MacOS" / "Blender"


def _extension(blender: Path, *args: str) -> None:
    """Runs Blender's `extension` command, without the user's settings and add-ons. Raises CannotBuild with Blender's
    words when it fails."""
    done = _run([str(blender), "--factory-startup", "--command", "extension", *args])
    if done.returncode != 0:
        raise CannotBuild("Blender's extension %s failed:\n%s" % (args[0], _said(done)))


def build(blender: Path, plugin: Path = PLUGIN, output: Path = DIST) -> Path:
    """Checks the plugin, builds its zip into `output`, in place of the zips there, and returns the zip's path. Raises
    CannotBuild with Blender's words when Blender refuses the plugin."""
    _extension(blender, "validate", str(plugin))
    output.mkdir(exist_ok=True)
    for old in output.glob("*.zip"):
        old.unlink()
    _extension(blender, "build", "--source-dir", str(plugin), "--output-dir", str(output))
    built = next(output.glob("*.zip"))  # Blender names it after the plugin's id and version
    with zipfile.ZipFile(built, "a", zipfile.ZIP_DEFLATED) as zip_file:
        zip_file.write(LICENSE, LICENSE.name)
    return built


def _git(root: Path, *args: str) -> str:
    """What git printed for `args`, run in `root`. Raises CannotBuild with git's words when it fails."""
    done = _run(["git", *args], root)
    if done.returncode != 0:
        raise CannotBuild("git %s failed: %s" % (args[0], _said(done)))
    return done.stdout.strip()


def _raised(numbers: list[int], part: Part) -> str:
    """The version of three `numbers`, with `part` raised by one and the parts after it 0: 1.2.3 gives 1.2.4, 1.3.0 or
    2.0.0."""
    at = PARTS.index(part)
    return ".".join(str(n) for n in [*numbers[:at], numbers[at] + 1, *[0] * (2 - at)])


def _check_checkout(root: Path) -> None:
    """Raises CannotBuild unless `root` is on main, with plugin/ and LICENSE committed, and main where origin/main is."""
    if _git(root, "branch", "--show-current") != "main":
        raise CannotBuild(
            "The release is made from the branch main, which is not checked out. Switch to main, then run this again."
        )
    if _git(root, "status", "--porcelain", "--untracked-files=all", "--", "plugin", "LICENSE"):
        raise CannotBuild(
            "plugin/ or LICENSE has changes that are not committed, so the zip would be no commit's code. Commit and "
            "push them, then run this again."
        )
    # the commits that origin/main has and main doesn't, then those that main has and origin/main doesn't
    behind, ahead = _git(root, "rev-list", "--left-right", "--count", "origin/main...HEAD").split()
    if ahead != "0":
        raise CannotBuild("main has commits that are not pushed. Push them, then run this again.")
    if behind != "0":
        raise CannotBuild("origin/main has commits that main doesn't. Pull them, then run this again.")


def _check_tag(root: Path, gh: str, tag: str) -> None:
    """Raises CannotBuild when GitHub has the tag `tag`, or `gh` can't say whether it has. GitHub would make the release
    at that tag's commit: `--target` is "Unused if the Git tag already exists" (GitHub's REST API, Create a release,
    `target_commitish`, read 2026-12-08)."""
    # GitHub lists the refs whose name starts with the one asked for, and `--jq` prints each `ref` on a line of its own
    refs = _run([gh, "api", "repos/{owner}/{repo}/git/matching-refs/tags/" + tag, "--jq", ".[].ref"], root)
    if refs.returncode != 0:
        raise CannotBuild(
            "`gh api` failed as it looked for the tag %s on GitHub, so the release changed nothing. gh said: %s"
            % (tag, _said(refs))
        )
    if "refs/tags/" + tag in refs.stdout.splitlines():
        raise CannotBuild(
            "GitHub has the tag %s already, so the release changed nothing. Look at the repository's tags and releases"
            " on GitHub before you run this again." % tag
        )


def _notes(manifest: dict[str, object], version: str, commit: str) -> str:
    """The release's text: the version, the Blender it needs, read from `manifest`, and the commit."""
    needs = "It needs Blender %s or newer" % manifest["blender_version_min"]
    if "blender_version_max" in manifest:
        # Blender refuses the plugin from that version on: "This Blender version (...) must be less than the maximum
        # version" (`blender_ext.py` of `addons_core/bl_pkg/cli/`, read 2026-12-11 in Blender 5.3.0)
        needs += ", older than %s" % manifest["blender_version_max"]
    return "%s %s, built from the commit %s.\n\n%s.\n\nREADME.md says how to install it." % (
        manifest["name"],
        version,
        commit,
        needs,
    )


def release(part: Part, blender: Path, root: Path, gh: str) -> None:
    """Releases the next version of the plugin of `root` on GitHub, with `part` of its version raised, as the module's
    docstring says, and prints each step it has done. `gh` runs in `root`, so it works on that repository's GitHub.
    Raises CannotBuild, before any change, when a check fails. Raises it too when a later step fails, saying what that
    step left and how to go on."""
    _check_checkout(root)
    manifest = root / MANIFEST
    text = manifest.read_text(encoding="utf-8")
    data: dict[str, object] = tomllib.loads(text)
    line = VERSION_LINE.search(text)
    if not line:
        raise CannotBuild(
            'The manifest has no line such as version = "1.0.0", of three numbers, so the release can\'t raise its'
            " version."
        )
    version = _raised([int(n) for n in line.groups()], part)
    tag = "v" + version
    _check_tag(root, gh, tag)
    manifest.write_text(VERSION_LINE.sub('version = "%s"' % version, text, count=1), encoding="utf-8")
    try:
        built = build(blender, manifest.parent, root / DIST.relative_to(ROOT))
        zip_path = built.rename(built.with_name(RELEASE_ZIP))
        _git(root, "commit", "-q", "-m", "Version %s, for the release %s" % (version, tag), "--", MANIFEST.as_posix())
    except BaseException as e:  # Ctrl-C during Blender's build too
        manifest.write_text(text, encoding="utf-8")
        if not isinstance(e, CannotBuild):
            raise
        raise CannotBuild(
            "%s\nThe release stopped before its commit, and put the manifest's version back to %s."
            % (e, ".".join(line.groups()))
        ) from e
    commit = _git(root, "rev-parse", "HEAD")
    pushed = _run(["git", "push", "origin", "main"], root)
    if pushed.returncode != 0:
        raise CannotBuild(
            "git push failed, so the commit %s, which raises the version to %s, is on this computer only, and nothing"
            " changed on GitHub. Undo the commit with `git reset --keep HEAD~1`, then run this again. git said: %s"
            % (commit[:7], version, _said(pushed))
        )
    print(
        "Pushed the commit %s, which raises the version to %s, and built %s."
        % (commit[:7], version, zip_path.relative_to(root))
    )
    # With a file, `gh release create` creates a draft, uploads the file, then publishes the release, in separate
    # requests, which a failure can stop halfway (`gh release create --help`, read 2026-12-11 in gh 2.106.1)
    create = [gh, "release", "create", tag, str(zip_path), "--target", commit]
    create += ["--title", "%s %s" % (data["name"], version), "--notes", _notes(data, version, commit), "--latest"]
    created = _run(create, root)
    if created.returncode != 0:
        raise CannotBuild(
            "`gh release create` failed after the push of the commit %s, which raises the version to %s. GitHub may"
            " have a draft of the release %s. To finish the release by hand, delete that draft on the repository's"
            " releases page if it is there, then run, in the repository: %s\ngh said: %s"
            % (commit[:7], version, tag, shlex.join(create), _said(created))
        )
    print("Made the GitHub release %s, now its Latest: %s" % (tag, created.stdout.strip()))


class _Args(Protocol):
    """The command line: the part of the version a release raises, or None for the build alone."""

    release: Part | None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument(
        "--release",
        nargs="?",
        const="patch",
        choices=PARTS,
        help="also release the zip on GitHub, with this part of the version raised: patch when none is named",
    )
    args: _Args = parser.parse_args()
    try:
        blender = newest_blender()
        if args.release:
            release(args.release, blender, ROOT, "gh")
        else:
            print("Built %s." % build(blender).relative_to(ROOT))
    except CannotBuild as e:
        print(e, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
