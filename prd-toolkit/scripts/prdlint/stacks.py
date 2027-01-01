"""Stacks: the languages a PRD configures for its areas, one file `stacks/<stack>.md` each (FR-569 to FR-574,
FR-601).

A stack is a name and a file; this library knows the name of no language. `project_main` and `main_stack` give the
main stack of the project and of an area, and `load` reads every stack file: its Profile, and its Levels,
Deliverables, Areas, Components and Built tables, with the findings the lint rule `stacks` reports for them.
`components_of` gives what supplies an area's needs in a stack (FR-601), and `relied_on` the components among them;
`undeployed_areas` gives the components a deploy leaves out (FR-602).
`variants` gives the variants the PRD offers, the rows of the Variants table of `operations.md`, and `blockers` the
requirements that block one (FR-578, FR-579). `builds`, `builders`, `commands`, `roots` and `boundary` say which
stacks build an area, with which test commands and test roots and under which globs (FR-584), `applies` whether a
test case applies to a stack (FR-585), and `case_findings` and `level_findings` give what lint
reports for the test cases (FR-585, FR-586). `missing_tools`, `tool_problems`, `to_build`, `in_force` and `record`
keep the books of a build in a stack, for the stacks command (FR-589 to FR-592); `has_built` and `not_ready` say
whether a build in a stack may start (FR-598)."""
import hashlib
import os
import re
import shlex
from dataclasses import dataclass, field
from pathlib import Path

from . import projectrun
from .findings import Finding
from .markdown import strip_code
from .model import STACK_NAME, Prd, ReqBlock, TestCase

RULE = "stacks"
DIR = "stacks"
NAME_FORM = "a lowercase letter, then lowercase letters, digits or hyphens"
SECTIONS = ("Profile", "Levels", "Deliverables", "Areas", "Components", "Built")
LEVELS_HEADERS = (["Level", "Harness command"], ["Level", "Harness command", "Timeout"])
LEVELS_HEADER_NEEDED = "Levels header must be '| Level | Harness command |' or '| Level | Harness command | Timeout |'"
SUBJECT_NEEDED = "Profile needs a '- Subject: <text>' line: shared tests run against this stack's build"
ROOTS_NEEDED = "Profile needs a '- Test roots: <directories>' line: this stack's unit tests need their own place"
UNIT = "unit"  # the level whose tests are a stack's own (AC-582.7, AC-583.6, AC-583.8)
DELIVERABLES_HEADER = ["Deliverable", "Step", "Output", "Runs on"]
AREAS_HEADER = ["Area", "Boundary"]
COMPONENTS_HEADER = ["Need", "Answer", "Where", "Areas"]
COMPONENT = "component"  # the answer whose Where cell names an area (AC-601.6)
ANSWERS = ("standard", "library", COMPONENT)
BUILT_HEADER = ["ID", "Status", "Digest", "Commit"]
BUILT_STATUSES = ("built", "verified", "live")
STATUSES = ("live", "verified", "built", "approved")  # the statuses a Stacks line counts, in its order (AC-577.1)
LANGUAGE_NEEDED = "Profile needs a '- Language: <text>' line"
OPERATIONS = "operations.md"
VARIANTS = "Variants"  # the title of the section of operations.md that holds the Variants table
VARIANTS_HEADER = ["Variant", "Stack", "Deliverables", "Needs"]
NEEDS_STACK = ("verified", "live", "as-built")  # what a block's own Status: text starts with for AC-579.3
RECORDED = ("built", "verified")  # the statuses `record` writes (AC-592.1)
NOT_RECORDED = {"removed": "a removed", "as-built": "an as-built"}  # a Status word -> how its refusal names the block
STATES = {"approved": "not built", "built": "built"}  # a status -> the state of a block that is to build (FR-590)

_FILE = re.compile(r"([a-z][a-z0-9-]*)\.md")
_HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*$")
_PROFILE_LINE = re.compile(r"^- ([A-Z][^:]*): (.*)$")  # AC-571.6: `- <Key>: <text>`
_CODE_SPAN = re.compile(r"`([^`]+)`")  # a code span: the text between two backticks on one line
_NEEDED = re.compile(r" +([0-9]+(?:\.[0-9]+)*) or later(?![^\W_])")  # after a checked tool's closing backtick (FR-589)
_VERSIONS = (re.compile(rb"(?<![0-9])[0-9]+(?:\.[0-9]+)+"), re.compile(rb"[0-9]+"))  # AC-589.5: a run with a dot first
_GLOBS = re.compile(r"`[^`]+`(?:\s*,\s*`[^`]+`)*")  # AC-573.5: code spans separated by a comma and any white space
_NO_PRACTICES = re.compile(r"none \((.*\S.*)\)")  # AC-583.10: `none (<reason>)`, with a reason that is not blank
_DIGEST = re.compile(r"[0-9a-f]{12}")
_WHOLE = re.compile(r"[0-9]+")  # a whole number written in digits alone (AC-582.6)
_TID = re.compile(r"T-\d+\.\d+")
_HEADINGS = ("# ", "## ", "### ")  # what a line that ends a requirement block starts with (AC-575.1)
_GAP = " \t\n"  # what may stand between two entries of a Tests field beside the comma (AC-575.5)
_GAP_BEFORE_PAREN = re.compile(r"[ \t\n]+(?=\()")  # a run of them that a `(` follows directly


@dataclass
class Deliverable:
    name: str
    step: str | None  # the command of the Step cell; None for `none`, and for the deliverable `code` of AC-572.6
    output: str | None = None  # the path or glob of the Output cell
    runs_on: str | None = None  # the Runs on cell, prose


@dataclass
class BuiltRow:
    status: str
    digest: str
    commit: str


@dataclass
class Component:
    """One row of a Components table that gives no finding: what supplies a need to some of a stack's areas (FR-601)."""
    need: str
    answer: str  # one of ANSWERS
    where: str  # the Where cell as written; for the answer `component`, the area's name
    areas: list[str]  # the areas whose need it is, in the cell's order
    line: int  # the row's line in the stack file


@dataclass
class Tool:
    """One code span of a Tools line that holds a word."""
    program: str  # its first word
    text: str  # the text between the backticks
    needs: str | None  # the version a checked tool needs; None for a span checked for its program alone (AC-589.3)


@dataclass
class Level:
    """One level of a stack: a row of its Levels table that names a level of testing.md, once (AC-582.8)."""
    command: str | None  # the text between the backticks of its Harness command cell; None when AC-582.5 reports it
    timeout: int | None  # the whole number of its Timeout cell; None with no such column, an empty or a faulty cell
    line: int  # the row's line in the stack file


@dataclass
class Stack:
    name: str
    file: str  # the stack file, relative to the PRD folder
    profile: dict[str, str] = field(default_factory=dict)  # key -> text
    deliverables: dict[str, Deliverable] = field(default_factory=dict)  # name -> deliverable
    areas: dict[str, list[str]] = field(default_factory=dict)  # listed area -> its Boundary globs
    built: dict[str, BuiltRow] = field(default_factory=dict)  # requirement ID -> its Built row
    levels: dict[str, Level] | None = None  # AC-582.8: None with no Levels section, in the table's order otherwise
    tools: list[str] = field(default_factory=list)  # AC-583.9: the first word of each code span of the Tools line
    tool_spans: list[Tool] = field(default_factory=list)  # the same code spans, each with the version it needs
    subject: str | None = None  # the text of the Subject line
    build: str | None = None  # the command of a Build line that gives no finding
    test_roots: list[str] | None = None  # the entries of the Test roots line, as written; None with no readable line
    runner_setup: list[str] = field(default_factory=list)  # the commands of a Runner setup line that gives no finding
    no_practices: str | None = None  # AC-583.11: the reason of a Practices line that gives no finding
    profile_line: int | None = None  # the line of the `## Profile` heading; None when the file holds no such section
    levels_line: int | None = None  # the header line of the Levels table its levels are read from; None with none
    boundary_spans: dict[str, list[str]] = field(default_factory=dict)  # listed or born area -> its cell's code spans
    born: dict[str, list[str]] = field(default_factory=dict)  # born area -> its Boundary globs; never in `areas`
    components: list[Component] | None = None  # AC-601.10: None with no Components section, in table order otherwise


def is_name(text: str) -> bool:
    """Is the text a stack name?"""
    return bool(STACK_NAME.fullmatch(text))


def entries(prd: Prd) -> list[str]:
    """The names of the entries directly in `stacks/`, as the folder lists them, sorted, without those that start
    with `.` (AC-571.2); none when the PRD folder holds no folder `stacks/`."""
    try:
        return sorted(n for n in os.listdir(Path(prd.root) / DIR) if not n.startswith("."))
    except OSError:
        return []


def has_folder(prd: Prd) -> bool:
    """Does the PRD have a stacks folder: a folder `stacks/` that holds one or more entries not starting with `.`?"""
    return bool(entries(prd))


def stack_of(prd: Prd, entry: str) -> str | None:
    """The stack name of an entry of `stacks/` that is a stack file, a regular file named `<stack>.md`; else None."""
    m = _FILE.fullmatch(entry)
    return m.group(1) if m and (Path(prd.root) / DIR / entry).is_file() else None


def configured(prd: Prd) -> list[str]:
    """The stacks the PRD configures: the stack name of each stack file, sorted."""
    return sorted(s for s in (stack_of(prd, e) for e in entries(prd)) if s is not None)


def project_main(prd: Prd) -> str | None:
    """The project's main stack: the text of the Main stack line when it is a stack name, else None (AC-569.5)."""
    lines = prd.main_stack_lines
    return lines[0][1] if lines and is_name(lines[0][1]) else None


def main_stack(prd: Prd, area: str) -> str | None:
    """An area's main stack: the stack part of its `Target:` line, else the project's main stack (AC-570.1).

    The area `nfr`, an area with no stack part, with no `Target:` line or with a malformed one takes the project's."""
    target = prd.targets.get(area) if area != "nfr" else None
    return target.stack if target is not None and target.stack else project_main(prd)


def _is_area(prd: Prd, name: str) -> bool:
    """Is the name an area of the PRD: `nfr`, or the name of a features file without `.md`?"""
    return name == "nfr" or ("/" not in name and f"features/{name}.md" in prd.docs)


def cells(line: str) -> list[str]:
    """The cells of a table line: the texts between its `|` characters, the white space around each removed. `\\|` is
    a `|` inside a cell and never a separator."""
    parts: list[str] = []
    cur: list[str] = []
    i = 0
    while i < len(line):
        if line[i] == "\\" and line[i + 1:i + 2] == "|":
            cur.append("|")
            i += 2
            continue
        if line[i] == "|":
            parts.append("".join(cur))
            cur = []
        else:
            cur.append(line[i])
        i += 1
    return [p.strip() for p in parts[1:]]  # the text before the first `|` and after the last is between no two


def simple_command(text: str) -> list[str] | None:
    """The words of a cell, or of a Profile line's text, that is one simple command in backticks by error-replay's
    definition for a One test cell; None for any other text."""
    from .errorreplay import simple_command as words  # here, not at the top: error-replay imports half the package

    return words(text)


def _words(command: str | None) -> list[str] | None:
    """The words of a Harness command of testing.md, split as a POSIX shell splits them; None for a level it gives
    no command, or one whose command cannot be split, which is compared with nothing (AC-582.7)."""
    if command is None:
        return None
    try:
        return shlex.split(command)
    except ValueError:
        return None


def root_path(entry: str) -> str:
    """The path of a test root as it is written: the text with every leading `./` and every trailing `/` removed."""
    while entry.startswith("./"):
        entry = entry[2:]
    return entry.rstrip("/")


def roots_overlap(a: str, b: str) -> bool:
    """Do two paths overlap: are they equal, or is one inside the other, starting with it followed by `/`?"""
    return a == b or a.startswith(b + "/") or b.startswith(a + "/")


def testing_roots(prd: Prd) -> list[str]:
    """The test roots of testing.md, as they are written there and in its order; none when it names none."""
    return list(prd.testing.harness.test_roots or [])


@dataclass
class _Line:
    n: int
    text: str  # the line as written
    shown: str  # the line with code blanked: all spaces inside a fenced code block, so no heading, list or table line


@dataclass
class _Section:
    title: str
    line: int
    body: list[_Line] = field(default_factory=list)


@dataclass
class _Table:
    line: int
    header: list[str]
    rows: list[tuple[int, list[str]]]  # (line, cells): as many cells as the header has


def _table(section: _Section) -> _Table | None:
    """The section's table: its first line that starts with `|` is the header, the delimiter line after it is
    skipped, and each line that follows directly and starts with `|` is a row."""
    body = section.body
    head = next((i for i, ln in enumerate(body) if ln.shown.startswith("|")), None)
    if head is None:
        return None
    header = cells(body[head].text)
    at = head + 1
    if at < len(body) and body[at].shown.startswith("|") and all(set(c) <= {"-", ":"} for c in cells(body[at].text)):
        at += 1  # the delimiter line: each of its cells holds only `-`, `:` and white space
    rows = []
    while at < len(body) and body[at].shown.startswith("|"):
        rows.append((body[at].n, (cells(body[at].text) + [""] * len(header))[:len(header)]))
        at += 1
    return _Table(body[head].n, header, rows)


def _lines(text: str) -> list[_Line]:
    """A file's lines, each with its number and its text with code blanked."""
    return [_Line(n, orig, shown) for n, (orig, shown)
            in enumerate(zip(text.split("\n"), strip_code(text).split("\n")), 1)]


def _level2(lines: list[_Line]) -> list[_Section]:
    """Every section of a file, in order: each runs from a level-2 heading line to the line before the next one, or
    to the end of the file."""
    every: list[_Section] = []
    for ln in lines:
        m = _HEADING.match(ln.text) if _HEADING.match(ln.shown) else None
        if m and len(m.group(1)) == 2:
            every.append(_Section(m.group(2), ln.n))
        elif every:
            every[-1].body.append(ln)
    return every


def _span(cell: str) -> str | None:
    """The text of a cell that is exactly one code span, with nothing before or after it; else None."""
    m = _CODE_SPAN.fullmatch(cell)
    return m.group(1) if m else None


def _bare(text: str) -> str:
    """A name without the one pair of backticks it may stand in (FR-601)."""
    span = _span(text)
    return text if span is None else span


def _way(relies: dict[str, list[str]], start: str, end: str) -> list[str] | None:
    """The areas on the way from one area to another, both included, each relying on the next: a way with the fewest
    areas, the first found when each area's components are taken in their order; None when there is none (AC-601.8)."""
    ways = [[start]]
    seen = {start}
    for way in ways:  # grows while it is read: breadth first
        if way[-1] == end:
            return way
        for area in relies.get(way[-1], []):
            if area not in seen:
                seen.add(area)
                ways.append([*way, area])
    return None


def _tools(text: str) -> list[Tool]:
    """The tools of a Tools line's text, in its order. A span is a checked tool when it holds two or more words and
    `<version> or later` follows its closing backtick."""
    out = []
    for span in _CODE_SPAN.finditer(text):
        words = span.group(1).split()
        if words:
            needed = _NEEDED.match(text, span.end()) if len(words) > 1 else None
            out.append(Tool(words[0], span.group(1), needed.group(1) if needed else None))
    return out


class _Reader:
    """One stack file, read into a Stack, with its findings."""

    def __init__(self, prd: Prd, name: str, rel: str, text: str):
        self.prd = prd
        self.stack = Stack(name, rel)
        self.rel = rel
        self.findings: list[Finding] = []
        self.lines = _lines(text)
        self.profile_lines: dict[str, int] = {}  # a Profile key -> the line of its `<Key>` line

    def report(self, line: int, message: str) -> None:
        self.findings.append(Finding(self.rel, line, RULE, message))

    def read(self) -> tuple[Stack, list[Finding]]:
        self._heading()
        found = self._sections()
        self._profile(found.get("Profile"))
        self._build_lines()
        if "Levels" in found:
            self._levels(found["Levels"])
        self._needed_lines()
        if "Deliverables" in found:
            self._deliverables(found["Deliverables"])
        else:
            self.stack.deliverables["code"] = Deliverable("code", None)  # AC-572.6
        if "Areas" in found:
            self._areas(found["Areas"])
        if "Components" in found:
            self._components(found["Components"])  # after the Areas table, which says what the stack builds
        if "Built" in found:
            self._built(found["Built"])
        return self.stack, self.findings

    def _heading(self) -> None:
        """AC-571.3: the first level-1 heading line is `# Stack: <stack>`."""
        for ln in self.lines:
            m = _HEADING.match(ln.text) if _HEADING.match(ln.shown) else None
            if m and len(m.group(1)) == 1:
                if m.group(2) != f"Stack: {self.stack.name}":
                    self.report(ln.n, f"heading must be '# Stack: {self.stack.name}'")
                return
        self.report(1, f"heading must be '# Stack: {self.stack.name}'")

    def _sections(self) -> dict[str, _Section]:
        """The file's sections by title, each from a level-2 heading line to the line before the next one; a title
        that is none of the six, or one of them a second time, is reported and read as none of them (AC-571.4)."""
        found: dict[str, _Section] = {}
        for section in _level2(self.lines):
            if section.title in SECTIONS and section.title not in found:
                found[section.title] = section
            else:
                self.report(section.line, f"unexpected section '## {section.title}'")
        return found

    def _profile(self, section: _Section | None) -> None:
        if section is None:
            self.report(1, LANGUAGE_NEEDED)  # AC-571.5
            return
        self.stack.profile_line = section.line
        first = self.profile_lines
        listed = [ln for ln in section.body if ln.shown.startswith("- ")]
        if not any(ln.text.startswith("- Language:") for ln in listed):
            self.report(section.line, LANGUAGE_NEEDED)  # AC-571.5
        for ln in listed:
            m = _PROFILE_LINE.match(ln.text)
            if not m or not m.group(2).strip():
                self.report(ln.n, "Profile line must be '- <Key>: <text>'")  # AC-571.6
            elif m.group(1) in first:
                self.report(ln.n, f"Profile: {m.group(1)}: repeated (first at line {first[m.group(1)]})")  # AC-571.7
            else:
                first[m.group(1)] = ln.n
                self.stack.profile[m.group(1)] = m.group(2).strip()

    def _build_lines(self) -> None:
        """The Profile lines a build in the stack reads, each the first line of its key, with their findings
        (FR-583): Tools, Subject, Build, Test roots, Runner setup and Practices."""
        stack, profile, at = self.stack, self.stack.profile, self.profile_lines
        stack.tool_spans = _tools(profile.get("Tools", ""))
        stack.tools = [tool.program for tool in stack.tool_spans]
        stack.subject = profile.get("Subject")
        text = profile.get("Build")
        if text is not None:
            if simple_command(text) is None:  # AC-583.1
                self.report(at["Build"], f"Profile: Build: must be one simple command in backticks; got '{text}'")
            else:
                stack.build = text[1:-1]
        text = profile.get("Test roots")
        if text is not None:
            if not _GLOBS.fullmatch(text):  # AC-583.2
                self.report(at["Test roots"], "Profile: Test roots: must be one or more backticked directories, "
                                              f"comma-separated; got '{text}'")
            else:
                stack.test_roots = self._test_roots(at["Test roots"], _CODE_SPAN.findall(text))
        text = profile.get("Runner setup")
        if text is not None:
            if not _GLOBS.fullmatch(text):  # AC-583.5
                self.report(at["Runner setup"], "Profile: Runner setup: must be one or more backticked commands, "
                                                f"comma-separated; got '{text}'")
            else:
                stack.runner_setup = _CODE_SPAN.findall(text)
        text = profile.get("Practices")
        if text is not None:
            m = _NO_PRACTICES.fullmatch(text)
            if m is None:  # AC-583.10
                self.report(at["Practices"], f"Profile: Practices: must be 'none (<reason>)'; got '{text}'")
            else:
                stack.no_practices = m.group(1).strip()

    def _test_roots(self, line: int, entries: list[str]) -> list[str]:
        """The entries of a Test roots line that name a directory inside the repository, as they are written and in
        the line's order (AC-583.9)."""
        theirs = [(root, root_path(root.strip())) for root in testing_roots(self.prd)]
        kept: list[str] = []
        for entry in entries:
            path = root_path(entry)
            if path in ("", ".") or path.startswith("/") or ".." in path.split("/"):  # AC-583.3
                self.report(line, f"Profile: Test roots: '{entry}' is not a directory inside the repository")
                continue
            kept.append(entry)
            root = next((written for written, its in theirs if roots_overlap(path, its)), None)
            if root is not None:  # AC-583.4
                self.report(line, f"Profile: Test roots: '{entry}' overlaps testing.md's test root '{root}'")
        return kept

    def _levels(self, section: _Section) -> None:
        """The stack's levels, one for each row of its Levels table that names a level of testing.md, once
        (FR-582); an empty mapping when the section is the project's main stack's or its table has another header."""
        stack, testing = self.stack, self.prd.testing
        stack.levels = {}
        main = project_main(self.prd)
        if stack.name == main:  # AC-582.1
            self.report(section.line, f"Levels: {stack.name} is the project's main stack; its levels are testing.md's")
            return
        table = _table(section)
        if table is None or table.header not in LEVELS_HEADERS:  # AC-582.2
            self.report(table.line if table else section.line, LEVELS_HEADER_NEEDED)
            return
        stack.levels_line = table.line
        for n, row in table.rows:
            level, cell = row[0], row[1]
            if level not in testing.levels:  # AC-582.3
                self.report(n, f"level '{level}' is not a level of testing.md")
                continue
            if level in stack.levels:  # AC-582.4
                self.report(n, f"level '{level}' appears twice")
                continue
            words = simple_command(cell)
            if words is None:  # AC-582.5
                self.report(n, f"level {level}: Harness command must be one simple command in backticks; got '{cell}'")
            timeout = None
            if len(row) > 2 and row[2]:  # the Timeout column, and a cell that is not empty
                if _WHOLE.fullmatch(row[2]) and int(row[2]) >= 1:
                    timeout = int(row[2])
                else:  # AC-582.6
                    self.report(n, f"level {level}: Timeout '{row[2]}' is not a whole number of seconds of at least 1")
            if words is not None and level != UNIT and main is not None and words == _words(testing.commands.get(level)):
                self.report(n, f"level {level}: Harness command is testing.md's own, "
                               f"so it would test the build of {main}")  # AC-582.7
            stack.levels[level] = Level(cell[1:-1] if words is not None else None, timeout, n)

    def _needed_lines(self) -> None:
        """The Profile lines the stack's levels need: a Subject line for a level other than `unit` (AC-583.6) and a
        Test roots line for the level `unit` (AC-583.8). A file with no Profile section gets neither finding."""
        stack = self.stack
        if stack.profile_line is None or not stack.levels:
            return
        if any(level != UNIT for level in stack.levels) and "Subject" not in stack.profile:
            self.report(stack.profile_line, SUBJECT_NEEDED)
        if UNIT in stack.levels and "Test roots" not in stack.profile:
            self.report(stack.profile_line, ROOTS_NEEDED)

    def _rows(self, section: _Section, title: str, header: list[str]) -> list[tuple[int, list[str]]]:
        """The rows of the section's table; none, with the header finding, when it holds no table or its header is
        another (AC-572.1, AC-573.1, AC-574.1, AC-601.1)."""
        table = _table(section)
        if table is None or table.header != header:
            self.report(table.line if table else section.line, f"{title} header must be '| {' | '.join(header)} |'")
            return []
        return table.rows

    def _deliverables(self, section: _Section) -> None:
        seen: set[str] = set()
        for n, (name, step_cell, output_cell, runs_on) in self._rows(section, "Deliverables", DELIVERABLES_HEADER):
            twice = name in seen
            seen.add(name)
            if not is_name(name):
                self.report(n, f"deliverable '{name}' is not a name: {NAME_FORM}")  # AC-572.2
                continue
            if twice:
                self.report(n, f"deliverable '{name}' appears twice")  # AC-572.3
                continue
            step = None if step_cell == "none" else _span(step_cell)
            output = _span(output_cell)
            if step_cell != "none" and step is None:  # AC-572.4
                self.report(n, f"deliverable {name}: Step must be one backticked command or none; got '{step_cell}'")
            if output is None:  # AC-572.5
                self.report(n, f"deliverable {name}: Output must be one backticked path or glob; got '{output_cell}'")
            if output is not None and (step_cell == "none" or step is not None):
                self.stack.deliverables[name] = Deliverable(name, step, output, runs_on)  # AC-572.6

    def _areas(self, section: _Section) -> None:
        prd, stack = self.prd, self.stack
        seen: set[str] = set()
        for n, (area, boundary) in self._rows(section, "Areas", AREAS_HEADER):
            twice = area in seen
            seen.add(area)
            if not _is_area(prd, area):
                self.report(n, f"area '{area}' is not an area of this PRD")  # AC-573.2
                continue
            if twice:
                self.report(n, f"area '{area}' appears twice")  # AC-573.4
                continue
            main = main_stack(prd, area) == stack.name
            if main and (prd.adoption is not None or stack.name == project_main(prd)):  # AC-573.3
                self.report(n, f"area '{area}' has {stack.name} as its main stack; its Boundary is its adoption.md row")
                continue
            globs = _CODE_SPAN.findall(boundary) if _GLOBS.fullmatch(boundary) else []
            (stack.born if main else stack.areas)[area] = globs  # a born area (AC-573.7), else a listed area
            stack.boundary_spans[area] = _CODE_SPAN.findall(boundary)  # AC-594.4: every code span, in the cell's order
            if not globs:  # AC-573.5; lint compares no Boundary cell with adoption.md
                self.report(n, f"area {area}: Boundary must be one or more backticked globs, comma-separated; got '{boundary}'")

    def _builds(self, area: str) -> bool:
        """Is the name an area of the PRD that this stack builds, its Areas table read?"""
        return _is_area(self.prd, area) and (main_stack(self.prd, area) == self.stack.name or area in self.stack.areas)

    def _components(self, section: _Section) -> None:
        """The stack's components, one for each row of its Components table that gives no finding (FR-601)."""
        self.stack.components = []
        given: set[tuple[str, str]] = set()  # each need with each area an earlier entry gives it to
        relies: dict[str, list[str]] = {}  # an area -> the components it relies on, in the table's order
        for n, (need, answer, where, areas_cell) in self._rows(section, "Components", COMPONENTS_HEADER):
            if not need:  # AC-601.2
                self.report(n, "Components: Need is empty")
                continue
            before = len(self.findings)
            areas = [_bare(entry.strip()) for entry in areas_cell.split(",")] if areas_cell else []
            unbuilt = [area for area in areas if not self._builds(area)]
            for area in areas:
                if area in unbuilt:
                    continue
                if (need, area) in given:  # AC-601.3
                    self.report(n, f"need '{need}' appears twice for the area {area}")
                given.add((need, area))
            if answer not in ANSWERS:  # AC-601.4
                self.report(n, f"need '{need}': Answer '{answer}' is not one of {', '.join(ANSWERS)}")
            if not where:  # AC-601.5
                self.report(n, f"need '{need}': Where is empty")
            elif answer == COMPONENT:
                where = _bare(where)
                if not self._builds(where):  # AC-601.6
                    self.report(n, f"need '{need}': component '{where}' is not an area this stack builds")
            if not areas:  # AC-601.7
                self.report(n, f"need '{need}': Areas is empty")
            for area in unbuilt:  # AC-601.7
                self.report(n, f"need '{need}': area '{area}' is not an area this stack builds")
            if answer == COMPONENT and len(self.findings) == before:
                self._rely(n, need, where, areas, relies)
            if len(self.findings) == before:
                self.stack.components.append(Component(need, answer, where, areas, n))

    def _rely(self, line: int, need: str, component: str, areas: list[str], relies: dict[str, list[str]]) -> None:
        """Count each area of a row as relying on the row's component, but one that closes a circle (AC-601.8)."""
        for area in areas:
            way = _way(relies, component, area)
            if way is None:
                relies.setdefault(area, []).append(component)
            else:
                self.report(line, f"need '{need}': component {component} relies on itself: "
                                  f"{' -> '.join([*way, component])}")

    def _built(self, section: _Section) -> None:
        listed: dict[str, list] = {}  # requirement ID -> its blocks in the areas this stack lists
        for block in self.prd.blocks:
            area = "nfr" if block.file == "nfr.md" else Path(block.file).stem
            if area in self.stack.areas:
                listed.setdefault(block.id, []).append(block)
        seen: set[str] = set()
        for n, (ident, status, digest, commit) in self._rows(section, "Built", BUILT_HEADER):
            twice = ident in seen
            seen.add(ident)
            if ident not in listed:
                self.report(n, f"'{ident}' is not a requirement of an area this stack lists")  # AC-574.2
                continue
            if any(block.status == "removed" for block in listed[ident]):
                continue  # AC-574.6: a removed requirement's row is not checked
            if twice:
                self.report(n, f"{ident} appears twice")  # AC-574.3
                continue
            fine = True
            if status not in BUILT_STATUSES:  # AC-574.4
                fine = False
                self.report(n, f"{ident}: Status '{status}' is not one of built, verified, live")
            if not _DIGEST.fullmatch(digest):  # AC-574.5
                fine = False
                self.report(n, f"{ident}: Digest '{digest}' must be 12 hexadecimal digits")
            if fine:
                self.stack.built[ident] = BuiltRow(status, digest, commit)


def load(prd: Prd) -> tuple[dict[str, Stack], list[Finding]]:
    """The stacks the PRD configures, by name, and the findings of FR-571 to FR-574, FR-582, FR-583 and
    FR-601 for them."""
    found: dict[str, Stack] = {}
    findings: list[Finding] = []
    for entry in entries(prd):
        name = stack_of(prd, entry)
        if name is None:
            continue
        rel = f"{DIR}/{entry}"
        text = prd.docs[rel] if rel in prd.docs else (Path(prd.root) / rel).read_text(encoding="utf-8")
        found[name], problems = _Reader(prd, name, rel, text).read()
        findings += problems
    main = found.get(project_main(prd))
    if (main is not None and main.profile_line is not None and "Subject" not in main.profile
            and any(level != UNIT for stack in found.values() for level in stack.levels or {})):
        # AC-583.7: shared tests run against the main stack's build too, so its file says what they reach
        findings.append(Finding(main.file, main.profile_line, RULE, SUBJECT_NEEDED))
    return found, findings


def _builds(prd: Prd, found: dict[str, Stack], stack: str, area: str) -> bool:
    """Does the stack build the area, `found` being the stacks `load` gave: is it the area's main stack, or does
    its file list the area? In a PRD with no stacks folder no stack builds an area."""
    if not (found or has_folder(prd)):  # a PRD that configures a stack has the folder
        return False
    return main_stack(prd, area) == stack or (stack in found and area in found[stack].areas)


def builds(prd: Prd, stack: str, area: str) -> bool:
    """Does the stack build the area: is it the area's main stack, or does its file list the area (AC-584.1)? False
    otherwise, for a PRD with no stacks folder too."""
    return _builds(prd, load(prd)[0], stack, area)


def builders(prd: Prd, area: str) -> list[str]:
    """The stacks that build the area: its main stack first, when it has one, then the stacks whose file lists it,
    in the order of their names; none for a PRD with no stacks folder (AC-584.2)."""
    if not has_folder(prd):
        return []
    found, _ = load(prd)
    main = main_stack(prd, area)
    return ([main] if main is not None else []) + [name for name in sorted(found)
                                                   if name != main and area in found[name].areas]


def components_of(prd: Prd, stack: str, area: str) -> list[Component]:
    """The rows of a stack's Components table that give no finding and name the area, in the table's order; none for a
    stack with no such section or one the PRD does not configure (AC-601.10)."""
    own = load(prd)[0].get(stack)
    return [row for row in (own.components if own is not None else None) or [] if area in row.areas]


def relied_on(prd: Prd, stack: str, area: str) -> list[str]:
    """The components the area itself relies on in a stack, each once, in the order in which the rows of
    `components_of` first name them."""
    return list(dict.fromkeys(row.where for row in components_of(prd, stack, area) if row.answer == COMPONENT))


def undeployed_areas(prd: Prd) -> set[str]:
    """The names of the undeployed components (AC-602.1): the areas a `component` row of any configured stack names
    whose main stack is not the project's main stack."""
    main = project_main(prd)
    return {row.where for stack in load(prd)[0].values() for row in stack.components or []
            if row.answer == COMPONENT and main_stack(prd, row.where) != main}


def kept_blocks(prd: Prd, area: str) -> list[ReqBlock]:
    """The blocks of an area that are not removed, in the order of their headings."""
    return sorted((b for b in prd.blocks if area_of(b) == area and status_word(b) != "removed"), key=lambda b: b.line)


def commands(prd: Prd, stack: str) -> dict[str, str]:
    """A stack's Harness command for each of its levels, in table order (AC-584.3): for the project's main stack
    the levels of testing.md that have one; for any other stack the PRD configures, its own levels whose command is
    one simple command; none for a stack with no levels or one the PRD does not configure."""
    if stack is not None and stack == project_main(prd):
        return dict(prd.testing.commands)
    other = load(prd)[0].get(stack)
    levels = (other.levels if other is not None else None) or {}
    return {level: row.command for level, row in levels.items() if row.command is not None}


def roots(prd: Prd, stack: str) -> list[str]:
    """A stack's test roots (AC-584.4): for the project's main stack those of testing.md, as written and in its
    order; for any other stack the PRD configures, its own; none for a stack the PRD does not configure."""
    if stack is not None and stack == project_main(prd):
        return testing_roots(prd)
    other = load(prd)[0].get(stack)
    return list(other.test_roots or []) if other is not None else []


def boundary(prd: Prd, stack: str, area: str) -> list[str] | None:
    """The globs of an area's Boundary in a stack the PRD configures (AC-584.5): those of the area's row in the Areas
    table of the stack's file for a listed or a born area of it, none for a cell AC-573.5 reports; else, when the
    stack is the area's main stack, those of the area's adoption.md row. None in every other case."""
    own = load(prd)[0].get(stack)
    if own is None:
        return None
    for rows in (own.areas, own.born):
        if area in rows:
            return list(rows[area])
    if main_stack(prd, area) != stack:
        return None
    row = next((r for r in prd.adoption or [] if r.area == area), None)
    return list(row.boundary) if row is not None else None


def case_area(case: TestCase) -> str:
    """A test case's area: the name of its test-cases file without `.yaml`."""
    return Path(case.file).stem


def _applies(prd: Prd, found: dict[str, Stack], case: TestCase, stack: str) -> bool:
    named = case.data.get("stacks")
    return _builds(prd, found, stack, case_area(case)) and (not isinstance(named, list) or stack in named)


def applies(prd: Prd, case: TestCase, stack: str) -> bool:
    """Does the test case apply to the stack (AC-585.5): does the stack build the case's area, and does the case
    hold no `stacks` key or a list that holds the stack's name? A `stacks` value that is no list is read as no key."""
    return _applies(prd, load(prd)[0], case, stack)


def case_findings(prd: Prd, found: dict[str, Stack]) -> list[Finding]:
    """The findings of FR-585 for the `stacks` key of each test case that holds one, at the key's line; `found` is
    the stacks `load` gave."""
    findings: list[Finding] = []
    folder = has_folder(prd)
    for case in prd.test_cases:
        if "stacks" not in case.data:
            continue
        value = case.data["stacks"]
        report = lambda message, c=case: findings.append(  # noqa: E731
            Finding(c.file, c.data.key_lines.get("stacks", c.line), RULE, f"{c.id}: stacks: {message}"))
        if not folder:  # AC-585.1
            report("needs a stacks/ folder")
        elif not (isinstance(value, list) and value and all(isinstance(v, str) and is_name(v) for v in value)):
            report("must be a list of one or more stack names")  # AC-585.2
        else:
            area = case_area(case)
            for name in dict.fromkeys(value):  # a name written twice counts once
                if name not in found:  # AC-585.3
                    report(f"{name} is not a stack of this PRD")
                elif not _builds(prd, found, name, area):  # AC-585.4
                    report(f"{name} does not build the area {area}")
    return findings


def level_findings(prd: Prd, found: dict[str, Stack]) -> list[Finding]:
    """The findings of FR-586 for each stack that has levels, in the order of the stacks' names: a test case that
    applies to the stack at `unit` or a build-gate level its Levels table lacks (AC-586.1), and a criterion whose
    test cases all leave the stack out (AC-586.2); `found` is the stacks `load` gave."""
    findings: list[Finding] = []
    testing = prd.testing
    for name in sorted(found):
        levels = found[name].levels
        if not levels:
            continue
        covered: dict[str, bool] = {}  # an AC a test case names -> does one of those cases apply to this stack?
        for case in prd.test_cases:
            fits = _applies(prd, found, case, name)
            ac = str(case.data.get("ac"))
            covered[ac] = covered.get(ac, False) or fits
            level = case.data.get("level")
            if (fits and isinstance(level, str) and level in testing.levels and level not in levels
                    and (level == UNIT or testing.gates.get(level) == "build")):  # AC-586.1
                findings.append(Finding(case.file, case.data.key_lines.get("level", case.line), RULE,
                                        f"{case.id}: level {level} has no row in the Levels of stack {name}"))
        for block in prd.blocks:
            if block.status == "removed" or not _builds(prd, found, name, area_of(block)):
                continue
            for ac in block.acs:  # AC-586.2: a criterion no case names at all is ac-has-test's alone
                if not ac.removed and covered.get(ac.id) is False:
                    findings.append(Finding(block.file, ac.line, RULE,
                                            f"{ac.id}: no test case applies to stack {name}"))
    return findings


def file_section(prd: Prd, name: str, title: str) -> tuple[int, list[str]] | None:
    """The first section of a configured stack's file with that title: the number of its heading line and the lines
    after it, as written, up to the line before the next level-2 heading line or to the file's end; None when the
    file holds no such section (AC-581.2, AC-594.5)."""
    rel = f"{DIR}/{name}.md"
    text = prd.docs[rel] if rel in prd.docs else (Path(prd.root) / rel).read_text(encoding="utf-8")
    section = next((s for s in _level2(_lines(text)) if s.title == title), None)
    return None if section is None else (section.line, [ln.text for ln in section.body])


def area_of(block: ReqBlock) -> str:
    """A block's area: its features file's name without `.md`; `nfr` for a block of `nfr.md`."""
    return "nfr" if block.file == "nfr.md" else Path(block.file).stem


def _file_lines(text: str) -> list[str]:
    """A file's lines, each `\\r\\n` and each other `\\r` read as `\\n` (AC-575.3)."""
    return text.replace("\r\n", "\n").replace("\r", "\n").split("\n")


def _part(lines: list[str]) -> str:
    """One part of a digest's text: the spaces and tabs at the end of each line removed, then the empty lines at the
    part's end, so that a part that is not empty ends in exactly one `\\n` and the empty part stays empty (AC-575.3)."""
    kept = [line.rstrip(" \t") for line in lines]
    while kept and not kept[-1]:
        kept.pop()
    return "".join(line + "\n" for line in kept)


def _field(lines: list[str], at: int, written: bool = False) -> int:
    """The index after the field that starts at lines[at]: after it and the lines that follow it directly and start
    with two or more spaces; with `written`, such a line must also hold a character that is neither a space nor a
    tab, so a line of spaces or tabs alone ends the field (AC-575.1)."""
    at += 1
    while at < len(lines) and lines[at].startswith("  ") and (not written or lines[at].strip(" \t")):
        at += 1
    return at


def _block_lines(prd: Prd, block: ReqBlock) -> list[str]:
    """The block's lines: from its heading line through the line before the next line that starts `# `, `## ` or
    `### ` and is outside a fenced code block, or through the file's last line (AC-575.1)."""
    lines = _lines("\n".join(_file_lines(prd.docs[block.file])))
    end = block.line
    while end < len(lines) and not lines[end].shown.startswith(_HEADINGS):  # blanked inside a fenced code block
        end += 1
    return [ln.text for ln in lines[block.line - 1:end]]


def _case_lines(lines: list[str], tid: str) -> list[str]:
    """A T-id's lines in its test-case file: from the first line that starts with the T-id and a colon through the
    line before the next line whose first character is neither a space, a tab nor `#`, or through the file's last
    line; none when the file holds no such line (AC-575.2)."""
    start = next((i for i, line in enumerate(lines) if line.startswith(f"{tid}:")), None)
    if start is None:
        return []
    end = start + 1
    while end < len(lines) and lines[end][:1] in ("", " ", "\t", "#"):  # an empty line has no first character
        end += 1
    return lines[start:end]


def _left_out(prd: Prd, cases_file: str, tids: list[str], stack: str) -> list[str]:
    """The T-ids of a block that a stack leaves out, in their order in `tids` (AC-575.4): each whose test case, the
    one lint reads with that T-id from the block's test-case file, holds a `stacks` key whose value is a list that
    does not hold the stack's name. No other T-id: not one whose case holds no `stacks` key or a value that is no
    list, and not one for which lint reads no case from that file."""
    out: list[str] = []
    for tid in tids:
        case = next((c for c in prd.test_cases if c.id == tid and c.file == cases_file), None)
        named = case.data.get("stacks") if case is not None else None
        if isinstance(named, list) and stack not in named:
            out.append(tid)
    return out


def _without_entry(text: str, tid: str) -> str:
    """A Tests field, its lines read as one text with a line feed between each two, without the entry of that T-id
    (AC-575.5). The entry runs from the T-id through the character before the field's next comma, and leaves with
    that comma and the spaces, tabs and line feeds directly after it. Where no comma follows the T-id, the entry runs
    through the character before the first run of spaces, tabs and line feeds after the T-id that a `(` follows
    directly, or through the field's last character, and leaves with the comma before it and the spaces, tabs and
    line feeds between that comma and the entry when nothing else stands between them, else alone."""
    found = next((m for m in _TID.finditer(text) if m.group() == tid), None)  # T-001.50 is not T-001.5
    if found is None:
        return text
    start = found.start()
    comma = text.find(",", found.end())
    if comma != -1:
        end = comma + 1
        while end < len(text) and text[end] in _GAP:
            end += 1
        return text[:start] + text[end:]
    run = _GAP_BEFORE_PAREN.search(text, found.end())
    end = run.start() if run else len(text)
    before = start
    while before > 0 and text[before - 1] in _GAP:
        before -= 1
    if before > 0 and text[before - 1] == ",":
        start = before - 1
    return text[:start] + text[end:]


def _tests_field(lines: list[str]) -> tuple[int, int, list[str]] | None:
    """The Tests field of a block's lines: the index of its `Tests:` line, the index after the field's last line,
    and each T-id of that line and its continuation lines, once and in their order (AC-575.2); None for a block with
    no `Tests:` line. A Tests: line starts with no space, so it is no continuation line of a Status: or Source: line."""
    at = next((i for i, line in enumerate(lines) if line.startswith("Tests:")), None)
    if at is None:
        return None
    end = _field(lines, at)
    tids: list[str] = []
    for line in lines[at:end]:
        tids += [t for t in _TID.findall(line) if t not in tids]
    return at, end, tids


def _numbers(tid: str) -> tuple[int, ...]:
    """A T-id's numbers, to order T-ids by the first and then by the second: `T-001.10` follows `T-001.9`."""
    return tuple(int(n) for n in tid[2:].split("."))


def _cases_file(block: ReqBlock) -> str:
    """AC-575.2: the file the block's Tests: line names, the one lint reads its test cases from, else the area's."""
    return block.tests_file or f"test-cases/{area_of(block)}.yaml"


def tests_in(prd: Prd, block: ReqBlock, lines: list[str], stack: str) -> tuple[int, int, list[str], list[str], list[str]] | None:
    """The Tests field of a block's lines as a stack reads it: the index of its `Tests:` line, the index after the
    field's last line, the field's lines once the entries of the T-ids the stack leaves out are taken off them
    (AC-575.5), the T-ids that stay and the T-ids the stack leaves out (AC-575.4), each in the field's order; None
    for lines with no `Tests:` line. A block's digest in the stack reads this field, and a context pack prints it
    (AC-594.2)."""
    tests = _tests_field(lines)
    if tests is None:
        return None
    at, end, tids = tests
    left = _left_out(prd, _cases_file(block), tids, stack)
    text = "\n".join(lines[at:end])
    for tid in left:  # their entries off the field, one after another in the field's order
        text = _without_entry(text, tid)
    return at, end, text.split("\n"), [t for t in tids if t not in left], left


def _digest(prd: Prd, block: ReqBlock, stack: str) -> str:
    lines = _block_lines(prd, block)
    cases_file = _cases_file(block)
    tids: list[str] = []  # each T-id of the block's Tests: line and its continuation lines, once
    tests = tests_in(prd, block, lines, stack)
    if tests is not None:  # AC-575.4, AC-575.5: the field without the entries the stack leaves out,
        at, end, field_lines, tids, _ = tests
        lines[at:end] = field_lines  # and no part is made for them
    own: list[str] = []  # the block's part: without its Status: and Source: lines and their continuation lines
    at = 0
    while at < len(lines):
        if lines[at].startswith(("Status:", "Source:")):
            at = _field(lines, at, written=True)  # a line of spaces or tabs alone after it stays in the part
            continue
        own.append(lines[at])
        at += 1
    cases = Path(prd.root) / cases_file
    case_lines = _file_lines(cases.read_bytes().decode("utf-8")) if cases.is_file() else []
    tids.sort(key=_numbers)  # by the first number, then by the second
    parts = [_part(own)] + [_part(_case_lines(case_lines, tid)) for tid in tids]
    return hashlib.sha256("\n---\n".join(parts).encode("utf-8")).hexdigest()[:12]


def digest(prd: Prd, ident: str, stack: str) -> str:
    """The digest in that stack of the requirement block with that ID: the first 12 hexadecimal digits of the SHA-256
    of the block's text, without its Status: and Source: lines, and of its test cases, both without the test cases
    the stack leaves out (FR-575). The stack is any stack name, one the PRD does not configure included (AC-575.6)."""
    block = next((block for block in prd.blocks if block.id == ident), None)
    if block is None:
        raise KeyError(ident)
    return _digest(prd, block, stack)


def status_in(prd: Prd, stack: Stack, block: ReqBlock) -> tuple[str, bool]:
    """The status of a block of a listed area of a stack file in that file's stack, and whether the block is behind
    there (FR-576): `removed` when its Status: line says so; else its Built row's Status when that row's Digest is the
    block's digest in that stack; else `approved`, and behind when it has a Built row, whose Digest is then another."""
    if (block.status or "").startswith("removed"):
        return "removed", False
    row = stack.built.get(block.id)  # the block's Built row: a row that FR-574 reports is not in `built`
    if row is None:
        return "approved", False
    if row.digest == _digest(prd, block, stack.name):  # AC-576.1, AC-576.2: the digest in that stack (AC-575.4)
        return row.status, False
    return "approved", True


@dataclass
class AreaStanding:
    """Where the blocks of one listed area of a stack file stand in that file's stack (AC-577.1)."""
    stack: str
    area: str
    counts: dict[str, int]  # live, verified, built and approved, in that order -> the number of blocks
    behind: list[str]  # the IDs of the blocks that are behind, in the order of their headings


def standing(prd: Prd, only: str | None = None) -> list[AreaStanding]:
    """One entry for each listed area of each stack file, the stack files in the order of their stack names as text
    and a file's listed areas in the order of their rows; with `only`, that stack's entries alone. A block whose
    status in the stack is `removed` is in no count."""
    found, _ = load(prd)
    out: list[AreaStanding] = []
    for name in sorted(found):
        if only is not None and name != only:
            continue
        for area in found[name].areas:
            entry = AreaStanding(name, area, dict.fromkeys(STATUSES, 0), [])
            for block in prd.blocks:
                if area_of(block) != area:
                    continue
                status, behind = status_in(prd, found[name], block)
                if status in entry.counts:
                    entry.counts[status] += 1
                if behind:
                    entry.behind.append(block.id)
            out.append(entry)
    return out


@dataclass
class Variant:
    """One variant the PRD offers: a row of the Variants table of operations.md that gives no finding (AC-578.6)."""
    name: str
    stack: str
    deliverables: list[str]  # the names of its Deliverables cell, in their order
    needs: str  # the Needs cell, prose
    line: int  # the row's line in operations.md


def _variants_section(prd: Prd) -> _Section | None:
    """The `## Variants` section of operations.md, the one that starts at the file's first such heading line outside
    a fenced code block; None when the PRD folder holds no operations.md or the file holds no such section."""
    text = prd.docs.get(OPERATIONS)
    if text is None:
        return None
    return next((section for section in _level2(_lines(text)) if section.title == VARIANTS), None)


def has_variants_section(prd: Prd) -> bool:
    """Does the PRD's operations.md hold a `## Variants` section?"""
    return _variants_section(prd) is not None


def read_variants(prd: Prd, found: dict[str, Stack] | None = None) -> tuple[list[Variant], list[Finding]]:
    """The variants of the PRD, one for each row of the Variants table that gives no finding, in the rows' order, and
    the findings of FR-578 for that table; `found` is the stacks `load` gave, read here when it is not given. In a
    PRD that has no stacks folder the section is prose: no row of it is read, so no variant and no finding."""
    if not has_folder(prd):
        return [], []  # AC-578.6, AC-578.7: no stacks folder, whatever operations.md holds
    section = _variants_section(prd)
    if section is None:
        return [], []  # AC-578.6: no operations.md, or no such section in it
    out: list[Variant] = []
    findings: list[Finding] = []
    report = lambda line, message: findings.append(Finding(OPERATIONS, line, RULE, message))  # noqa: E731
    table = _table(section)
    if table is None or table.header != VARIANTS_HEADER:  # AC-578.1
        report(table.line if table else section.line, f"Variants header must be '| {' | '.join(VARIANTS_HEADER)} |'")
        return out, findings
    if found is None:
        found, _ = load(prd)
    seen: set[str] = set()
    for n, (name, stack, deliverables, needs) in table.rows:
        twice = name in seen
        seen.add(name)
        if not is_name(name):
            report(n, f"variant '{name}' is not a name: {NAME_FORM}")  # AC-578.2
            continue
        if twice:
            report(n, f"variant '{name}' appears twice")  # AC-578.3
            continue
        if stack not in found:
            report(n, f"variant {name}: stack '{stack}' has no file stacks/{stack}.md")  # AC-578.4
            continue
        names = [text.strip() for text in deliverables.split(",")]  # a cell with no comma holds one name
        fine = True
        for text in names:
            if text not in found[stack].deliverables:  # AC-578.5
                fine = False
                report(n, f"variant {name}: '{text}' is not a deliverable of stack {stack}")
        if fine:
            out.append(Variant(name, stack, names, needs, n))  # AC-578.6
    return out, findings


def variants(prd: Prd) -> list[Variant]:
    """The variants of the PRD, in the order of their rows; none when the PRD has no stacks folder or operations.md
    holds no Variants section."""
    return read_variants(prd)[0]


def blockers(prd: Prd, variant: Variant) -> list[tuple[str, str]]:
    """The blocks that block a variant, as pairs of ID and reason, in the order of the Matrix part's lines (FR-579);
    a variant with none is releasable."""
    found, _ = load(prd)
    own_file = found.get(variant.stack)
    out: list[tuple[str, str]] = []
    for block in prd.blocks:
        area = area_of(block)
        main = main_stack(prd, area)
        # AC-579.1: the variant's stack when it is the area's main stack, lists the area or the area has none
        mine = main is None or main == variant.stack or (own_file is not None and area in own_file.areas)
        used = variant.stack if mine else main
        own = block.status or ""  # the text of the block's Status: line
        listed = used in found and area in found[used].areas
        if listed:
            status, behind = status_in(prd, found[used], block)
        else:
            status, behind = (own.split() or [""])[0], False
        if status == "built":  # AC-579.2
            out.append((block.id, f"built in {used}; its tests have not passed"))
        elif listed and status == "approved" and own.startswith(NEEDS_STACK):  # AC-579.3
            out.append((block.id, f"behind in {used}" if behind else f"not built in {used}"))
    return out


def missing_tools(prd: Prd, stack: str) -> list[str]:
    """The tools of a stack that are not on the PATH of the project's environment, in the order of its `Tools` line
    and each program once (AC-589.2); none for a stack the PRD does not configure. No version is read."""
    found = load(prd)[0].get(stack)
    env = projectrun.environment()
    tools = found.tools if found is not None else []
    return [tool for tool in dict.fromkeys(tools) if projectrun.find(tool, env) is None]


def tool_problems(prd: Prd, stack: str, repo_root: Path) -> list[str]:
    """The line of each tool of a stack that is missing, too old or of a version that cannot be read, in the order of
    its `Tools` line and each line once (AC-589.7); none for a stack the PRD does not configure. A checked tool whose
    program is on the PATH is run, from `repo_root` and in the project's environment."""
    found = load(prd)[0].get(stack)
    env = projectrun.environment()
    lines = [_tool_problem(tool, repo_root, env) for tool in (found.tool_spans if found is not None else [])]
    return list(dict.fromkeys(line for line in lines if line is not None))


def _tool_problem(tool: Tool, repo_root: Path, env: dict[str, str]) -> str | None:
    """The line AC-589.1 prints for one code span of a Tools line; None when it gives none."""
    if projectrun.find(tool.program, env) is None:
        return f"missing: {tool.program}"
    if tool.needs is None:  # AC-589.3
        return None
    words = simple_command(f"`{tool.text}`")
    printed = projectrun.output(words, repo_root, env) if words is not None else None
    version = _version(*printed) if printed is not None else None
    if version is None:  # AC-589.4
        return f"unknown: {tool.program}, needs {tool.needs}"
    if _parts(version) < _parts(tool.needs):
        return f"old: {tool.program} {version}, needs {tool.needs}"
    return None


def _version(out: bytes, err: bytes) -> str | None:
    """The version a tool printed: in its standard output, and in its standard error only when that holds no digit
    (AC-589.5); None when neither holds one."""
    for text in (out, err):
        for pattern in _VERSIONS:
            m = pattern.search(text)
            if m:
                return m.group().decode("ascii")
    return None


def _parts(version: str) -> list[tuple[int, str]]:
    """A version as a key that compares part by part, each as a whole number of any length, and a missing part as 0:
    a part is its digits' count and its digits without leading zeros (int() refuses a very long text), and the zero
    parts at the end are left out."""
    parts = [(len(digits), digits) for digits in (part.lstrip("0") for part in version.split("."))]
    while parts and parts[-1] == (0, ""):
        parts.pop()
    return parts


def status_word(block: ReqBlock) -> str:
    """A block's Status word: the first word of the text of its `Status:` line; empty for a block with no such text."""
    return ((block.status or "").split() or [""])[0]


def _state(prd: Prd, found: dict[str, Stack], stack: str, block: ReqBlock) -> str | None:
    """The state of a block that is to build in a stack that builds its area: `behind`, `not built` or `built`;
    None for a block that is not to build there."""
    word = status_word(block)
    if main_stack(prd, area_of(block)) == stack:  # AC-590.2: for an area's main stack no block is behind
        return STATES.get(word)
    if word not in STATUSES:  # AC-590.1: a removed or an as-built block is never to build
        return None
    status, behind = status_in(prd, found[stack], block)
    return "behind" if behind else STATES.get(status)


def to_build(prd: Prd, stack: str, area: str | None = None) -> list[tuple[str, str, str]]:
    """The blocks that are to build in a stack, each as its ID, its area and its state (AC-590.3): the areas the
    stack builds in the order of their names, and the blocks of one area in the order of their headings in its file;
    with `area`, the blocks of that area alone. None for a stack the PRD does not configure and for an area the stack
    does not build."""
    found, _ = load(prd)
    if stack not in found:
        return []
    out: list[tuple[str, str, str]] = []
    for block in sorted(prd.blocks, key=lambda b: (area_of(b), b.line)):
        its = area_of(block)
        if (area is not None and its != area) or not _builds(prd, found, stack, its):
            continue
        state = _state(prd, found, stack, block)
        if state is not None:
            out.append((block.id, its, state))
    return out


def _has_built(prd: Prd, found: dict[str, Stack], stack: str) -> bool:
    if stack not in found:
        return False
    return any(block.id in found[stack].built or (main_stack(prd, area_of(block)) == stack and bool(block.source))
               for block in prd.blocks if status_word(block) != "removed")


def has_built(prd: Prd, stack: str) -> bool:
    """Has the stack built something: does its Built table hold a row for a block that is not removed, or does such a
    block of an area whose main stack it is have a `Source:` line with text (AC-598.1)? False for a stack the PRD does
    not configure."""
    return _has_built(prd, load(prd)[0], stack)


def not_ready(prd: Prd, stack: str, area: str) -> list[str]:
    """The reasons why a build of the area in the stack may not start; none when it may (AC-598.2): first the one on
    the stack's practices, then one for each component the area relies on that is not verified there."""
    found, _ = load(prd)
    return _unpracticed(prd, found, stack) + _unverified(prd, found, stack, area)


def _unpracticed(prd: Prd, found: dict[str, Stack], stack: str) -> list[str]:
    """The reason on practices, the same for every area: the stack has built nothing, no `code` practice from an
    approved source names it and its Profile gives no reason to have none. None when one of the three fails."""
    from . import practices  # here, not at the top: practices imports this module

    if _has_built(prd, found, stack) or (stack in found and found[stack].no_practices is not None):
        return []
    record = practices.load(prd)
    approved = {source.id for source in record.sources if source.decision == "approved"}
    if any(p.applies_to == "code" and p.stack == stack and p.source in approved for p in record.practices):
        return []
    return [f"stack {stack} has no approved practices; run /prd-toolkit:prd-practices for it, "
            f"or record '- Practices: none (<reason>)' in {DIR}/{stack}.md"]


def _unverified(prd: Prd, found: dict[str, Stack], stack: str, area: str) -> list[str]:
    """One reason for each component the area relies on in the stack that is not verified there (AC-598.5)."""
    reasons: list[str] = []
    for component in relied_on(prd, stack, area):
        main = main_stack(prd, component) == stack
        blocks = kept_blocks(prd, component)
        waiting = [b.id for b in blocks
                   if (status_word(b) if main else status_in(prd, found[stack], b)[0]) not in ("verified", "live")]
        if waiting or not blocks:
            reasons.append(f"area {area} needs component {component} in {stack}, not verified: "
                           f"{', '.join(waiting) or 'it has no requirement yet'}")
    return reasons


def in_force(prd: Prd, stack: str) -> list[str]:
    """The T-ids of the test cases in force for a stack, each once, in ascending order of their first number and
    then of their second (AC-591.2); none for a stack the PRD does not configure. A test case is in force when it
    applies to the stack and a block lists its T-id on its Tests: line, the stack being the main stack of that
    block's area, or listing that area with the block `built`, `verified` or `live` in it (AC-591.1)."""
    found, _ = load(prd)
    if stack not in found:
        return []
    listed: set[str] = set()  # the T-ids of the blocks whose test cases count for the stack
    for block in prd.blocks:
        area = area_of(block)
        if main_stack(prd, area) == stack or (
                area in found[stack].areas and status_in(prd, found[stack], block)[0] in BUILT_STATUSES):
            tests = _tests_field(_block_lines(prd, block))
            listed.update(tests[2] if tests is not None else [])
    tids = {case.id for case in prd.test_cases if case.id in listed and _applies(prd, found, case, stack)}
    return sorted(tids, key=_numbers)


def record(prd_dir: Path, prd: Prd, stack: str, status: str, commit: str, ids: list[str]) -> list[str]:
    """Write one Built row `| <ID> | <status> | <digest> | <commit> |` for each ID into the stack's file in the PRD
    folder `prd_dir`, the digest the block's digest in the stack, and answer with an empty list; or answer with the
    refusals, one for each ID it refuses, in their order and each ID once, and write nothing (FR-592). A row replaces
    the first row of its ID, in its place; the other rows follow the table's last line, in the order the IDs were
    given, and a file with no `## Built` section gets one at its end. Every other line stays as it is, byte for
    byte. A `status` other than `built` and `verified` raises ValueError."""
    if status not in RECORDED:
        raise ValueError(f"status must be one of {', '.join(RECORDED)}; got {status!r}")
    found, _ = load(prd)
    areas = found[stack].areas if stack in found else {}
    blocks: dict[str, ReqBlock] = {}
    for block in prd.blocks:
        blocks.setdefault(block.id, block)
    wanted = list(dict.fromkeys(ids))  # an ID given twice counts once, at its first place
    refusals: list[str] = []
    for ident in wanted:  # AC-592.1
        block = blocks.get(ident)
        if block is None:
            refusals.append(f"{ident} is not a requirement of this PRD")
            continue
        word, area = status_word(block), area_of(block)
        if word in NOT_RECORDED:
            refusals.append(f"{ident}: {NOT_RECORDED[word]} block is not recorded")
        elif main_stack(prd, area) == stack:
            refusals.append(f"{ident}: {stack} is the main stack of the area {area}; its status is its Status: line")
        elif area not in areas:
            refusals.append(f"{ident}: stack {stack} does not list the area {area}")
    if refusals:
        return refusals
    rel = f"{DIR}/{stack}.md"
    path = Path(prd_dir) / rel
    text = path.read_bytes().decode("utf-8")  # the file as it stands, with no newline translation
    section = next((s for s in _level2(_lines(text)) if s.title == "Built"), None)
    table = _table(section) if section is not None else None
    if section is not None and (table is None or table.header != BUILT_HEADER):  # AC-592.2: AC-574.1's finding
        return [f"{rel}: Built header must be '| {' | '.join(BUILT_HEADER)} |'"]
    rows = {ident: f"| {ident} | {status} | {_digest(prd, blocks[ident], stack)} | {commit} |" for ident in wanted}
    if table is None:  # AC-592.5: no `## Built` section; a last line with no line feed gets one first
        added = ["", "## Built", "", f"| {' | '.join(BUILT_HEADER)} |", "|---|---|---|---|", *rows.values()]
        text += ("" if not text or text.endswith("\n") else "\n") + "".join(line + "\n" for line in added)
    else:
        lines = text.split("\n")
        tail = len(lines) - 1  # the file's last line, when it ends in no line feed; else the empty text after it
        first: dict[str, int] = {}  # an ID -> the index of the first row whose ID cell it is
        for n, row in table.rows:
            first.setdefault(row[0], n - 1)
        last = table.line - 1  # the table's last line: its last row, else its delimiter line, else its header line
        while last + 1 < len(lines) and lines[last + 1].startswith("|"):
            last += 1
        new = [row for ident, row in rows.items() if ident not in first]  # AC-592.4
        at_tail = (bool(new) and last == tail) or any(first.get(ident) == tail for ident in rows)
        for ident, row in rows.items():
            if ident in first:
                lines[first[ident]] = row  # AC-592.3
        lines[last + 1:last + 1] = new
        if at_tail:  # every line record writes ends in a line feed
            lines.append("")
        text = "\n".join(lines)
    path.write_bytes(text.encode("utf-8"))
    return []
