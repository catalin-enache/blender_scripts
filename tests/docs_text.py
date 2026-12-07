"""The repository's docs, read for the tests that check them. The module holds:

- read(*parts): the text of any file of the repository;
- agents_md(), skill(name), rule(name), agent(name): the text of AGENTS.md, a skill, a rule or an agent file;
- flat(text), unwrapped(text), section(text, heading), without_frontmatter(markdown), without_code(markdown),
  bare_tags(markdown), reads_as_written(value): what a test reads in a text;
- repo_files(), repo_texts(), repo_docs(): the repository's files, and the texts read as docs.

It imports no test module, so a test file that imports these loads no other test file with them."""

import functools
import re
import subprocess
from pathlib import Path

from conftest import ROOT

# the files whose text, comments included, is read as docs: `repo_texts`, and `docs.md`'s paths
DOC_SUFFIXES = (".md", ".py", ".ini", ".toml")
# the files only the lead writes, which repo_texts leaves out: REVIEW.md, the branch's PLAN.md and the next branch's
# plan. The tests that read REVIEW.md name it: test_review.py, the table cells' test in test_docs.py, and test_lint.py's
# check of the `python3` command, which reads its header
LEADS_OWN = ("REVIEW.md", "PLAN.md", "PLAN_SHAPE_KEYS_AND_MODIFIERS.md")
# an HTML open tag as CommonMark reads one, such as `<date>` or `<new ID>`: GitHub drops one it doesn't know. A
# placeholder that isn't a tag's form, such as `<scope, e.g. a diff>`, shows as written
HTML_TAG = re.compile(
    r'<[A-Za-z][A-Za-z0-9-]*(?:\s+[A-Za-z_:][\w.:-]*(?:\s*=\s*(?:[^\s"\'=<>`]+|\'[^\']*\'|"[^"]*"))?)*\s*/?>'
)

# the tags a doc may use. GitHub shows these and others: add one here when a doc needs it
SHOWN_TAGS = frozenset({"a", "br", "details", "img", "kbd", "p", "sub", "summary", "sup"})
# a YAML value quoted whole: `''` is a quote in single quotes, and a backslash escapes a character in double quotes. Any
# character passes after the backslash: the escapes aren't checked against YAML's list
QUOTED = re.compile(r"'(?:[^']|'')*'|\"(?:[^\"\\]|\\.)*\"")


def read(*parts: str) -> str:
    """The text of the repository's file at the path `parts` make, without the byte-order mark an editor may save
    before its first line, so that a check of line starts sees that line."""
    return Path(ROOT, *parts).read_text(encoding="utf-8-sig")


def agents_md() -> str:
    return read("AGENTS.md")


def skill(name: str) -> str:
    """The text of the skill `name`."""
    return read(".claude", "skills", name, "SKILL.md")


def rule(name: str) -> str:
    """The text of `.claude/rules/<name>`."""
    return read(".claude", "rules", name)


def agent(name: str) -> str:
    """The text of the agent `name`'s file."""
    return read(".claude", "agents", "%s.md" % name)


def flat(text: str) -> str:
    """`text` with each run of whitespace made one space."""
    return " ".join(text.split())


def unwrapped(text: str) -> str:
    """`text` flat, with the comment markers (`#`) and quote markers (`>`) taken off the start of each line first, so
    that a sentence wrapped across a comment or a quote reads as one."""
    return flat(re.sub(r"(?m)^[ \t]*(?:#+|>+)[ \t]?", "", text))


def section(text: str, heading: str) -> str:
    """The part of `text` after the line `heading`, up to the next level-2 heading."""
    return text.split("\n%s\n" % heading, 1)[1].split("\n## ", 1)[0]


def without_frontmatter(markdown: str) -> str:
    """`markdown` without the `---` block that a rule, a skill or an agent's file starts with."""
    return re.sub(r"(?s)\A---\n.*?\n---\n", "", markdown)


def without_code(markdown: str) -> str:
    """`markdown` without its fenced code blocks, those indented under a list item too."""
    return re.sub(r"(?ms)^[ \t]*```.*?^[ \t]*```", "", markdown)


def reads_as_written(value: str) -> bool:
    """Whether YAML reads `value`, written on one line after its key's `: ` in a frontmatter, as written: quoted whole,
    or plain with no `: ` or ` #` in it, no `:` at its end, and no first character YAML reads as an indicator. Quoted
    whole, each quote of its kind inside it is doubled in single quotes, and escaped in double quotes: YAML ends the
    value at any other. The escapes in double quotes aren't checked against YAML's list of escapes."""
    if QUOTED.fullmatch(value):
        return True
    indicator = re.match(r"[-?:](?:\s|$)|[,\[\]{}#&*!|>'\"%@`]", value)
    return not (indicator or ": " in value or " #" in value or value.endswith(":"))


def bare_tags(markdown: str) -> list[str]:
    """The HTML tags (HTML_TAG) of `markdown` outside its code, inline code and comments that aren't of SHOWN_TAGS: what
    GitHub reads as tags and may drop.
    Inline code is read per paragraph, as it can't span a blank line: a lone backtick then pairs no later one."""
    shown = re.sub(r"(?s)<!--.*?-->", "", without_code(markdown))
    tags: list[str] = []
    parts: list[str] = re.split(r"\n[ \t]*\n", shown)
    for part in parts:
        tags += HTML_TAG.findall(re.sub(r"`[^`]*`", "", part))
    return [tag for tag in tags if re.split(r"[\s/>]", tag[1:], maxsplit=1)[0].lower() not in SHOWN_TAGS]


def repo_files() -> list[str]:
    """The repository's files that are on disk: git's list, tracked and untracked, without what it ignores. Where git
    refuses, the assertion gives git's own words."""
    done = subprocess.run(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
        cwd=ROOT,
        capture_output=True,
        encoding="utf-8",
    )
    assert done.returncode == 0, done.stderr
    # -z: a name past ASCII as it is, not quoted (core.quotePath), each ended by a null byte
    return [name for name in done.stdout.split("\0") if Path(ROOT, name).is_file()]


@functools.cache
def repo_texts() -> tuple[tuple[str, str], ...]:
    """The repository's files of DOC_SUFFIXES, each with its text. Left out: LEADS_OWN."""
    return tuple((name, read(name)) for name in repo_files() if name.endswith(DOC_SUFFIXES) and name not in LEADS_OWN)


def repo_docs() -> tuple[tuple[str, str], ...]:
    """The Markdown files of `repo_texts`, each with its text."""
    return tuple((name, text) for name, text in repo_texts() if name.endswith(".md"))
