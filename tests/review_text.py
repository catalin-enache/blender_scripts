"""What the tests of REVIEW.md (test_review.py) read in its text, the template's or another doc's. The module holds:

- header(markdown), instructions(path, text), entry_titles(text), explanations(markdown), prefixes(text),
  by_model_rows(text), conflicts(text): parts of a REVIEW.md, or of another doc;
- the checks, each the list of what it finds wrong: lookup_problems(path, text), copied_commands(text),
  counter_problems(text), counter_against_history(history, current), by_model_problems(text), used_twice(text),
  unquestioned(text), unworded(text), status_problems(text).

It runs no git and reads no file: the tests give it the texts."""

import re

from docs_text import flat

SEVERITIES = ("High", "Medium-high", "Medium", "Low-medium", "Low")
# how an entry starts: its checkbox, whose mark is the pattern given for `%s`, then the bold of its title
CHECKBOX = r"- \[%s\] \*\*"
ENTRY = CHECKBOX % "."  # an entry, open or checked
ID = r"[A-Z]+-\d+"  # a finding's ID: its prefix and its number
# how an entry's title starts: ENTRY, then its ID, and a space
TITLE = ENTRY + "(%s) " % ID
LAST_USED = "**Last used:**"  # how the header's line of the last numbers starts
LAST_USED_LINE = re.escape(LAST_USED) + " "  # the pattern of that start, before the numbers


def lookup_problems(path: str, text: str) -> list[str]:
    """What is wrong with how the doc `path`, whose text is `text`, sends to the lookup: it doesn't run the script, or it
    copies one of the script's commands (copied_commands), in its `instructions`."""
    text = instructions(path, text)
    runs = ".venv/bin/python scripts/review_lookup.py BAK-56" in text
    return ([] if runs else ["no command that runs the script"]) + copied_commands(text)


def copied_commands(text: str) -> list[str]:
    """The commands of the lookup script that `text` copies, git's or the tool's it parses with, a command wrapped
    across a line's end included."""
    return re.findall(r"git log --format|git log -p|\bawk\b", flat(text))


def counter_problems(text: str) -> list[str]:
    """What is wrong with the header's **Last used** line, given the file's entries."""
    lines = _last_used_lines(text)
    if len(lines) != 1:
        return ["expected one **Last used** line, found %d" % len(lines)]
    counters = _counters(lines[0])
    problems = []
    findings: list[str] = re.findall("(?m)^" + TITLE, text)
    for finding in findings:
        prefix, number = _parts(finding)
        if number > counters.get(prefix, -1):
            problems.append("%s is above **Last used**" % finding)
    for prefix in prefixes(text):
        if prefix not in counters:
            problems.append("**IDs** names %s, which **Last used** lacks" % prefix)
    return problems


def prefixes(text: str) -> list[str]:
    """The prefixes the header's **IDs** paragraph names, one ending a line too."""
    return re.findall(r"\*\*([A-Z]+)\*\*\s", text.split(LAST_USED)[0].split("**IDs.**")[-1])


def _last_used_lines(text: str) -> list[str]:
    """What follows LAST_USED on each **Last used** line of `text`, up to the full stop that ends the line."""
    return re.findall(r"(?m)^%s(.*)\.$" % LAST_USED_LINE, text)


def _parts(finding: str) -> tuple[str, int]:
    """The prefix and the number of the ID `finding`."""
    prefix, number = finding.split("-")
    return prefix, int(number)


def _counters(line: str) -> dict[str, int]:
    """The numbers of a **Last used** line, each by its prefix."""
    return dict(map(_parts, re.findall(ID, line)))


def _highest(found: list[str]) -> dict[str, int]:
    """The highest number of each prefix among the IDs `found`."""
    highest: dict[str, int] = {}
    for prefix, number in map(_parts, found):
        highest[prefix] = max(highest.get(prefix, 0), number)
    return highest


def counter_against_history(history: str, current: str) -> list[str]:
    """What is wrong with the **Last used** line of `current`, a REVIEW.md's text, against `history`, the patches of the
    file's git log (`git log -p -U0`). The line must equal the highest number ever used: in the file's entries now, or
    in any commit of its history, whether as an entry or on this line. So a lowered number can't pass by being
    committed, a cleanup's removed entries still count, and so does a finding a squash lost, which only the line
    remembers."""
    entry = "(?m)^[-+]?" + TITLE
    history_lines: list[str] = re.findall(r"(?m)^[-+]%s(.*)$" % LAST_USED_LINE, history)
    found: list[str] = re.findall(entry, history) + re.findall(entry, current)
    found += re.findall(ID, "\n".join(history_lines))
    expected = _highest(found)
    lines = _last_used_lines(current)
    counters = _counters(lines[0]) if len(lines) == 1 else {}
    return [
        "%s: **Last used** says %s, the highest ever used is %s" % (prefix, counters.get(prefix), expected.get(prefix))
        for prefix in sorted(set(expected) | set(counters))
        if counters.get(prefix, 0) != expected.get(prefix, 0)  # a prefix never used may be at 0, as in the template
    ]


def _by_model_table(text: str) -> list[list[str]]:
    """The lines of the table under `## Reviews by model`, each its cells: the header row, the separator, the rows."""
    section = re.search(r"(?ms)^## Reviews by model\n(.*?)(?=^## |\Z)", text)
    lines: list[str] = [line for line in (section.group(1) if section else "").splitlines() if line.startswith("|")]
    return [[cell.strip() for cell in line.strip("|").split("|")] for line in lines]


def by_model_rows(text: str) -> list[list[str]]:
    """The rows of the table under `## Reviews by model`, each its cells, after the header row and the separator."""
    return _by_model_table(text)[2:]


def _number(cell: str) -> int | None:
    """A cell of the table by model as a number: `**1,021,051**` is 1021051, `17 min` is 17. None for anything else."""
    found = re.fullmatch(r"\**([\d,]+)( min)?\**", cell)
    return int(found[1].replace(",", "")) if found else None


def _findings(cell: str) -> tuple[int, dict[str, int]] | None:
    """A findings cell of the table by model: its count, and the count of each severity in its brackets.
    `**9 [1 Low-medium, 8 Low]**` gives 9 and {'Low-medium': 1, 'Low': 8}, and `0` gives 0 and {}. None for a cell in
    another form: a severity unknown, out of order, of no finding or named twice."""
    found = re.fullmatch(r"\**(\d+)(?: \[([^\]]+)\])?\**", cell)
    if not found:
        return None
    brackets: str | None = found[2]
    severities: dict[str, int] = {}
    for part in brackets.split(", ") if brackets else []:
        counted = re.fullmatch(r"([1-9]\d*) (\S+)", part)
        if not counted or counted[2] not in SEVERITIES or counted[2] in severities:
            return None
        severities[counted[2]] = int(counted[1])
    return (int(found[1]), severities) if list(severities) == sorted(severities, key=SEVERITIES.index) else None


# the table by model's header row, the template's: the checks below take each column by its place in it
BY_MODEL_HEADER = "| Review | Model | Instances | Real findings | Found only by this model | Tokens | Time |"
COLUMNS = [cell.strip() for cell in BY_MODEL_HEADER.strip("|").split("|")]
# the columns the Total row sums, by their place in a row: numbers, and counts of findings by severity
SUMMED = {column: COLUMNS[column] for column in (2, 5, 6)}
FINDINGS = {column: COLUMNS[column] for column in (3, 4)}
DEVELOPER = " (developer)"  # ends the model of a developer run's row


def by_model_problems(text: str) -> list[str]:
    """Where the table by model's header row isn't BY_MODEL_HEADER, by which the checks take the columns, and then
    nothing else; where its last row isn't a Total summing the rows above it, each severity of the findings included;
    where a findings cell's severities don't add up to its count; and a developer's row that counts other than 1
    instance. Of a table without rows, as after a cleanup, only the header row is checked."""
    table = _by_model_table(text)
    if table and table[0] != COLUMNS:
        return ["the header row isn't BY_MODEL_HEADER: %s" % table[0]]
    rows = table[2:]
    if not rows:
        return []
    if rows[-1][0] != "**Total**":
        return ["the last row is no **Total** row: %s" % rows[-1]]
    problems = []
    for column, name in SUMMED.items():
        cells = [_number(row[column]) for row in rows]
        numbers = [cell for cell in cells if cell is not None]
        if len(numbers) < len(cells):
            problems.append("%s: a cell that is no number: %s" % (name, [row[column] for row in rows]))
        elif sum(numbers[:-1]) != numbers[-1]:
            problems.append("%s: the rows sum to %d, the Total says %d" % (name, sum(numbers[:-1]), numbers[-1]))
    for column, name in FINDINGS.items():
        counts = [_findings(row[column]) for row in rows]
        parsed = [count for count in counts if count is not None]
        if len(parsed) < len(counts):
            problems.append(
                "%s: a cell that is no count of findings by severity: %s" % (name, [r[column] for r in rows])
            )
            continue
        problems += [
            "%s: %s: its severities sum to %d" % (name, row[column], sum(severities.values()))
            for row, (count, severities) in zip(rows, parsed, strict=True)
            if sum(severities.values()) != count
        ]
        *above, (total, severities) = parsed
        summed = sum(count for count, _ in above)
        if summed != total:
            problems.append("%s: the rows sum to %d, the Total says %d" % (name, summed, total))
        for severity in SEVERITIES:
            summed, said = sum(counted.get(severity, 0) for _, counted in above), severities.get(severity, 0)
            if summed != said:
                problems.append("%s: the rows' %s sum to %d, the Total says %d" % (name, severity, summed, said))
    problems += [
        "%s: a developer's row counts 1 instance: %s" % (row[0], row)
        for row in rows
        if row[1].endswith(DEVELOPER) and _number(row[2]) != 1
    ]
    return problems


def header(markdown: str) -> str:
    """The header of a REVIEW.md, or of the template: what comes before `## Status`."""
    return markdown.split("\n## Status")[0]


def instructions(path: str, text: str) -> str:
    """What the doc `path`, whose text is `text`, tells to do, flat, so that a command wrapped across a line's end reads
    as one: of REVIEW.md, its header alone, as its entries keep their wording, a quoted command included; of any other
    doc, all of `text`."""
    return flat(header(text) if path == "REVIEW.md" else text)


def entry_titles(text: str) -> list[str]:
    """The title line of each entry of a REVIEW.md."""
    return [found[0] for found in re.finditer("(?m)^" + TITLE + ".*$", text)]


def explanations(markdown: str) -> list[str]:
    """What explains a REVIEW.md, or the template: its header without the last numbers, then its section titles, then the
    explanation of the table by model, with its table's header row."""
    return [
        re.sub(r"(?m)^%s.*$" % LAST_USED_LINE, LAST_USED, header(markdown)),
        *re.findall(r"(?m)^## .*$", markdown),
        markdown.split("\n## Reviews by model\n", 1)[1].split("\n|---", 1)[0],
    ]


def used_twice(text: str) -> list[str]:
    ids: list[str] = re.findall("(?m)^" + TITLE, text)
    return sorted({i for i in ids if ids.count(i) > 1})


def conflicts(text: str) -> list[list[str]]:
    """The conflicts git left in a REVIEW.md's text, each the lines between its markers."""
    found: list[str] = re.findall(r"(?ms)^<<<<<<< [^\n]*\n(.*?)^>>>>>>> ", text)
    return [
        [line for line in conflict.splitlines() if line and not line.startswith(("=======", "|||||||"))]
        for conflict in found
    ]


def _entries(text: str) -> dict[str, str]:
    """The entries of a REVIEW.md by ID, each its whole text: its title line, up to the next entry or section."""
    return {found[1]: found[0] for found in re.finditer(r"(?ms)^%s.*?(?=^%s|^## |\Z)" % (TITLE, ENTRY), text)}


# a follow-up's mark at the end of its title (`.claude/agents/reviewer.md`, Follow-up chains): the IDs it follows, joined
# by `, ` or ` and `
FOLLOWS = re.compile(r"· follows (%s(?:(?:, | and )%s)*)" % (ID, ID))


def unquestioned(text: str) -> list[str]:
    """The "Questioned by" lines a REVIEW.md lacks, each as `<old ID>: Questioned by <new ID>`. The title line of the
    entry <new ID> follows <old ID> (`· follows X, generation N`, or several IDs joined by `, ` or ` and `), and the
    entry <old ID> has no line `- Questioned by` naming <new ID> (the `project-code-review` skill, step 2). An old entry
    a cleanup removed is skipped: there is nothing to add the line under."""
    entries = _entries(text)
    missing = []
    for new, entry in entries.items():
        for old in _followed(entry.partition("\n")[0]):
            if old in entries and not re.search(r"(?m)^\s+- Questioned by .*\b%s\b" % new, entries[old]):
                missing.append("%s: Questioned by %s" % (old, new))
    return missing


def _followed(title: str) -> list[str]:
    """The IDs an entry's title line follows: none without the mark."""
    follows = FOLLOWS.search(title)
    return re.findall(ID, follows[1]) if follows else []


# the wordings a checked entry's resolution starts with (the `address-review` skill, step 7). The last one names the
# ROADMAP.md item, the user and the date
WORDINGS = ("done", "not a bug", "not reproducible", "won't fix", "moved to ROADMAP.md")
WORDED = re.compile(
    r"\*\*Resolution: (?:%s)\*\*" % "|".join(map(re.escape, WORDINGS[:-1]))
    + r"|\*\*Resolution: %s\*\* \(item \d+, the user, \d{4}-\d{2}-\d{2}\)" % re.escape(WORDINGS[-1])
)


def unworded(text: str) -> list[str]:
    """The IDs of the checked entries of a REVIEW.md whose first resolution line starts with none of the wordings. A
    resolution line is a list item of the entry: a `**Resolution` quoted in its text before it isn't one."""
    found = []
    for finding, entry in _entries(text).items():
        resolution = re.search(r"(?m)^[ \t]+- (\*\*Resolution\b)", entry)
        if re.match(CHECKBOX % "x", entry) and not (resolution and WORDED.match(entry, resolution.start(1))):
            found.append(finding)
    return found


def status_problems(text: str) -> list[str]:
    """Where the status table disagrees with the entries in the severity sections, the only place it counts."""
    status = re.search(r"(?ms)^## Status\n(.*?)(?=^## |\Z)", text)
    table: str = status.group(1) if status else ""  # a fresh local: group gives `str | Any`
    problems = [] if status else ["no ## Status section"]
    totals = [0, 0]
    for severity in SEVERITIES:
        section = re.search(r"(?ms)^## %s\n(.*?)(?=^## |\Z)" % severity, text)
        row = re.search(r"(?m)^\| %s \| (\d+) \| (\d+) \|$" % severity, table)
        if not section or not row:
            problems.append("%s: no %s" % (severity, "section" if not section else "row in the status table"))
            continue
        entries: str = section.group(1)
        counted = [len(re.findall("(?m)^" + CHECKBOX % mark, entries)) for mark in (" ", "x")]
        totals = [totals[0] + counted[0], totals[1] + counted[1]]
        if [int(row.group(1)), int(row.group(2))] != counted:
            problems.append(
                "%s: the table says %s open and %s resolved, the section has %s and %s"
                % (severity, *row.groups(), *counted)
            )
    total = re.search(r"(?m)^\| \*\*Total\*\* \| \*\*(\d+)\*\* \| \*\*(\d+)\*\* \|$", table)
    if not total:
        problems.append("no Total row in the status table")
    elif [int(total.group(1)), int(total.group(2))] != totals:
        problems.append(
            "Total: the table says %s open and %s resolved, the sections have %s and %s" % (*total.groups(), *totals)
        )
    return problems
