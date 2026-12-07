"""The lead's hook (`.claude/hooks/large_reads.py`) loaded or run as Claude Code runs it, its settings, and the calls
Claude Code sends it, for test_large_reads.py and test_hook_docs.py. `load_script` loads any script, such as
`run_tests.py` for test_run_tests.py."""

import functools
import importlib.util
import json
import os
import subprocess
import types
from pathlib import Path
from typing import TYPE_CHECKING, Protocol, TypedDict

from conftest import ROOT

HOOK = Path(ROOT, ".claude", "hooks", "large_reads.py")
SETTINGS = Path(ROOT, ".claude", "settings.json")


def load_script(path: str | os.PathLike[str]) -> types.ModuleType:
    """The Python file at `path`, loaded as a module named after it: for a script no folder on the path holds, such as
    `.claude/hooks/large_reads.py`."""
    spec = importlib.util.spec_from_file_location(Path(path).stem, path)
    assert spec and spec.loader, path
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Hook(Protocol):
    """What the tests use of the hook's module."""

    BIG: int
    BLOCK: int
    FAILURE_CUT: int
    OUTPUT_LIMIT: int
    PLAN: str
    PROJECT: str
    PYCHARM_LIMIT: int
    READ_LIMIT: int
    RESEARCH_NOTE: str
    RESEARCH_READS: int
    STATE_FOLDER: str
    TRIMMED: int

    @property  # read only, so that the hook's tuple, of a fixed length, fits
    def READING_TOOLS(self) -> tuple[str, ...]: ...

    def read_refusal(self, call: object) -> str | None: ...

    def bash_note(self, call: object) -> str | None: ...

    def web_refusal(self, call: object) -> str | None: ...

    def _returned(self, path: str, pycharm: bool, offset: object, limit: object) -> "large_reads.Returned | None": ...

    def research_note(self, call: object) -> str | None: ...

    def main(self) -> int: ...


@functools.cache
def load_hook() -> Hook:
    return load_script(HOOK)


if TYPE_CHECKING:  # mypy checks the protocol against the hook: a change of a member it names fails the check
    import large_reads

    _hook: Hook = large_reads


def hook_settings() -> dict[str, object]:
    """`.claude/settings.json`, parsed."""
    settings: object = json.loads(SETTINGS.read_text(encoding="utf-8"))
    assert isinstance(settings, dict)
    return settings


class HookInput(TypedDict, total=False):
    """A call's `tool_input`: a Bash command's, a Read's, a PyCharm `read_file`'s or search's, or a web fetch's or
    search's."""

    command: str
    run_in_background: bool
    file_path: str
    offset: int | float | str | None  # a test passes values the tools refuse too: a string, a bool, a float
    limit: int | float | str | None
    allow_large: bool  # Read's, to read past its own size limits (its schema, 2026-12-05)
    url: str
    prompt: str
    query: str
    q: str  # PyCharm's searches
    pattern: str  # Grep's and Glob's


class HookResponse(TypedDict, total=False):
    """A Bash call's `tool_response`, which PostToolUse carries."""

    stdout: str
    stderr: str
    interrupted: bool
    isImage: bool
    noOutputExpected: bool
    persistedOutputPath: str
    persistedOutputSize: int


class HookCall(TypedDict, total=False):
    """A hook's call, as Claude Code sends it on stdin: the fields of PreToolUse, PostToolUse and PostToolUseFailure
    that `.claude/hooks/large_reads.py` reads or the tests send, and a subagent's `agent_id` and `agent_type`."""

    session_id: str
    prompt_id: str  # the same for every call made in one turn
    cwd: str
    hook_event_name: str
    tool_name: str
    tool_input: HookInput
    tool_use_id: str  # sent by the tests, read by no hook
    tool_response: HookResponse
    error: str  # PostToolUseFailure: "Exit code N", then the output
    is_interrupt: bool  # sent by the tests, read by no hook
    agent_id: str
    agent_type: str


def run_hook(command: str, project: str, payload: HookCall) -> subprocess.CompletedProcess[str]:
    """A hook's command run as Claude Code runs it: through sh, for the project at `project`, with `payload` as JSON on
    stdin."""
    env = {"PATH": "/usr/bin:/bin", "CLAUDE_PROJECT_DIR": project}
    return subprocess.run(
        ["sh", "-c", command], input=json.dumps(payload), env=env, capture_output=True, text=True, timeout=60
    )
