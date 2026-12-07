"""What the docs say of the lead's hooks against large reads agrees with the hook (`.claude/hooks/large_reads.py`): the
hook's docstring, which holds their rules, and AGENTS.md and README.md, which point to it. What the hook does is tested
in test_large_reads.py. The docs tests run this file without that one."""

from docs_text import agents_md, flat, read
from hook_calls import hook_settings, load_hook


def _docstring() -> str:
    return flat(load_hook().__doc__ or "")


def test_the_hook_says_of_plan_md_what_agents_md_does() -> None:
    # AGENTS.md says to read it before anything else, not to read it whole
    assert "read it before anything else" in flat(agents_md())
    docstring = _docstring()
    assert "PLAN.md, which AGENTS.md says to read before anything else" in docstring
    assert "read whole (AGENTS.md)" not in docstring


def test_the_docstring_gives_the_figure_of_a_refused_web_fetch() -> None:
    assert "100,000 characters" in _docstring()  # the refusal points here


def test_the_docstring_says_where_a_background_calls_output_goes() -> None:
    assert (
        "After a call run in the background, the note sizes what the call returned as it started. Its output goes to a"
        " file, not into the context, and the notice of its end carries none (seen by the lead, 2026-11-20)."
    ) in _docstring()


def test_the_docstring_gives_the_ranges_pycharms_read_file_refuses() -> None:
    # the errors that test_a_range_pycharms_read_file_refuses_passes relies on, as measured
    docstring = _docstring()
    assert "An `offset` under 1, or a `limit` under 1 or over 5,000, got an error and no lines." in docstring
    assert (
        "So did an `offset` past the file's last line: `offset=10000, limit=1` on `mypy.ini`, far shorter, got only the"
        " error `offset exceeds file length` (measured by the lead, 2026-11-20)." in docstring
    )
    # where the error starts, as `_has_line` counts the lines
    assert (
        "The first `offset` that got it was one past the last line, the empty line after a last newline counted, as"
        " `_has_line` takes it. On a file of `a`, a newline and `b`, `offset=2` showed `L2: b` and `offset=3` got the"
        " error. With a newline after `b`, `offset=3` showed the empty `L3: ` and `offset=4` got it (measured by the"
        " lead, 2026-11-20)." in docstring
    )


def test_the_docstring_gives_what_read_returned_of_a_long_line() -> None:
    # Read cut its output short of the size the hook names, still over READ_LIMIT: the refusal stands
    returned = 21_247
    assert returned > load_hook().READ_LIMIT
    assert f"Read returned the first {returned:,} characters of a single line of 50,001" in _docstring()


def test_the_hooks_docstring_holds_no_control_character() -> None:
    # in a docstring that isn't raw, `\r` written as two characters reads as a carriage return
    assert [char for char in load_hook().__doc__ or "" if char < " " and char != "\n"] == []


def test_the_docstring_gives_the_limits_the_hook_and_the_settings_apply() -> None:
    # the hook's docstring holds the hooks' rules and limits, and the setting's cap. AGENTS.md (Delegating to subagents)
    # and README.md point there (AGENTS.md, Say each thing in one doc)
    hook = load_hook()
    cap = hook_settings().get("bashOutputMaxChars")
    assert isinstance(cap, int)
    claims = (
        f"a read that returns over {hook.READ_LIMIT // 1000} KB",
        f"an output of {hook.OUTPUT_LIMIT:,} characters or more",
        f"the lead's {hook.RESEARCH_READS}th reading call of a turn, and each {hook.RESEARCH_READS}th after it",
        f"cut in the middle to `limit` lines, {hook.PYCHARM_LIMIT:,} without it",
        # the claim about the setting, not the condition of the measurement dated beside it
        f"so a successful command can't put more than about {cap:,} bytes into the context",
        f"Only the output's first {hook.FAILURE_CUT:,} bytes reached the context",
        f"counts an output of {hook.FAILURE_CUT - hook.TRIMMED:,} bytes or more as cut",
    )
    docstring = _docstring()
    assert [claim for claim in claims if claim not in docstring] == []
    pointer = "the docstring of `.claude/hooks/large_reads.py`"
    pointing = {"AGENTS.md": agents_md(), "README.md": read("README.md")}
    assert [name for name, text in pointing.items() if pointer not in flat(text)] == []
