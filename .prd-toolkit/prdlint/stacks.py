"""Stacks: the languages a PRD configures for its areas, one file `stacks/<stack>.md` each (FR-569 to FR-574).

A stack is a name and a file; this library knows the name of no language. `project_main` and `main_stack` give the
main stack of the project and of an area, and `load` reads every stack file: its Profile, and its Deliverables, Areas
and Built tables, with the findings the lint rule `stacks` reports for them. `variants` gives the variants the PRD
offers, the rows of the Variants table of `operations.md`, and `blockers` the requirements that block one (FR-578,
FR-579)."""
import hashlib
import os
import re
from dataclasses import dataclass, field
from pathlib import Path

from .findings import Finding
from .markdown import strip_code
from .model import STACK_NAME, Prd, ReqBlock

RULE = "stacks"
DIR = "stacks"
NAME_FORM = "a lowercase letter, then lowercase letters, digits or hyphens"
SECTIONS = ("Profile", "Deliverables", "Areas", "Built")
DELIVERABLES_HEADER = ["Deliverable", "Step", "Output", "Runs on"]
AREAS_HEADER = ["Area", "Boundary"]
BUILT_HEADER = ["ID", "Status", "Digest", "Commit"]
BUILT_STATUSES = ("built", "verified", "live")
STATUSES = ("live", "verified", "built", "approved")  # the statuses a Stacks line counts, in its order (AC-577.1)
LANGUAGE_NEEDED = "Profile needs a '- Language: <text>' line"
OPERATIONS = "operations.md"
VARIANTS = "Variants"  # the title of the section of operations.md that holds the Variants table
VARIANTS_HEADER = ["Variant", "Stack", "Deliverables", "Needs"]
NEEDS_STACK = ("verified", "live", "as-built")  # what a block's own Status: text starts with for AC-579.3

_FILE = re.compile(r"([a-z][a-z0-9-]*)\.md")
_HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*$")
_PROFILE_LINE = re.compile(r"^- ([A-Z][^:]*): (.*)$")  # AC-571.6: `- <Key>: <text>`
_CODE_SPAN = re.compile(r"`([^`]+)`")  # a code span: the text between two backticks on one line
_GLOBS = re.compile(r"`[^`]+`(?:\s*,\s*`[^`]+`)*")  # AC-573.5: code spans separated by a comma and any white space
_DIGEST = re.compile(r"[0-9a-f]{12}")
_WILDCARD = re.compile(r"[*?\[]")
_TID = re.compile(r"T-\d+\.\d+")
_HEADINGS = ("# ", "## ", "### ")  # what a line that ends a requirement block starts with (AC-575.1)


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
class Stack:
    name: str
    file: str  # the stack file, relative to the PRD folder
    profile: dict[str, str] = field(default_factory=dict)  # key -> text
    deliverables: dict[str, Deliverable] = field(default_factory=dict)  # name -> deliverable
    areas: dict[str, list[str]] = field(default_factory=dict)  # listed area -> its Boundary globs
    built: dict[str, BuiltRow] = field(default_factory=dict)  # requirement ID -> its Built row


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


def fixed_prefix(glob: str) -> str:
    """A glob's text before its first `*`, `?` or `[`, and the whole glob when it holds none (AC-573.6)."""
    return _WILDCARD.split(glob, maxsplit=1)[0]


def overlap(a: str, b: str) -> bool:
    """Do two globs overlap: does the fixed prefix of one start with the fixed prefix of the other?"""
    pa, pb = fixed_prefix(a), fixed_prefix(b)
    return pa.startswith(pb) or pb.startswith(pa)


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


class _Reader:
    """One stack file, read into a Stack, with its findings."""

    def __init__(self, prd: Prd, name: str, rel: str, text: str):
        self.prd = prd
        self.stack = Stack(name, rel)
        self.rel = rel
        self.findings: list[Finding] = []
        self.lines = _lines(text)

    def report(self, line: int, message: str) -> None:
        self.findings.append(Finding(self.rel, line, RULE, message))

    def read(self) -> tuple[Stack, list[Finding]]:
        self._heading()
        found = self._sections()
        self._profile(found.get("Profile"))
        if "Deliverables" in found:
            self._deliverables(found["Deliverables"])
        else:
            self.stack.deliverables["code"] = Deliverable("code", None)  # AC-572.6
        if "Areas" in found:
            self._areas(found["Areas"])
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
        that is none of the four, or one of them a second time, is reported and read as none of them (AC-571.4)."""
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
        first: dict[str, int] = {}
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

    def _rows(self, section: _Section, title: str, header: list[str]) -> list[tuple[int, list[str]]]:
        """The rows of the section's table; none, with the header finding, when it holds no table or its header is
        another (AC-572.1, AC-573.1, AC-574.1)."""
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
        adopted = {}
        for row in prd.adoption or []:
            adopted.setdefault(row.area, row.boundary)
        seen: set[str] = set()
        for n, (area, boundary) in self._rows(section, "Areas", AREAS_HEADER):
            twice = area in seen
            seen.add(area)
            if area != "nfr" and ("/" in area or f"features/{area}.md" not in prd.docs):
                self.report(n, f"area '{area}' is not an area of this PRD")  # AC-573.2
                continue
            if twice:
                self.report(n, f"area '{area}' appears twice")  # AC-573.4
                continue
            if main_stack(prd, area) == stack.name:  # AC-573.3
                self.report(n, f"area '{area}' has {stack.name} as its main stack; its Boundary is its adoption.md row")
                continue
            globs = _CODE_SPAN.findall(boundary) if _GLOBS.fullmatch(boundary) else []
            stack.areas[area] = globs  # a listed area
            if not globs:  # AC-573.5
                self.report(n, f"area {area}: Boundary must be one or more backticked globs, comma-separated; got '{boundary}'")
            for glob in globs:  # AC-573.6
                its = next((g for g in adopted.get(area, []) if overlap(glob, g)), None)
                if its is not None:
                    self.report(n, f"area {area}: Boundary '{glob}' overlaps its adoption.md Boundary '{its}'")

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
    """The stacks the PRD configures, by name, and the findings of FR-571 to FR-574 for them."""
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
    return found, findings


def profile_section(prd: Prd, name: str) -> tuple[int, list[str]] | None:
    """The first `## Profile` section of a configured stack's file: the number of its heading line and the lines after
    it, as written, up to the line before the next level-2 heading line or to the file's end; None when the file
    holds no such section (AC-581.2)."""
    rel = f"{DIR}/{name}.md"
    text = prd.docs[rel] if rel in prd.docs else (Path(prd.root) / rel).read_text(encoding="utf-8")
    section = next((s for s in _level2(_lines(text)) if s.title == "Profile"), None)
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


def _digest(prd: Prd, block: ReqBlock) -> str:
    lines = _block_lines(prd, block)
    own: list[str] = []  # the block's part: without its Status: and Source: lines and their continuation lines
    tids: list[str] = []  # each T-id of the block's Tests: line and its continuation lines, once
    tests_seen = False
    at = 0
    while at < len(lines):
        if lines[at].startswith(("Status:", "Source:")):
            at = _field(lines, at, written=True)  # a line of spaces or tabs alone after it stays in the part
            continue
        if lines[at].startswith("Tests:") and not tests_seen:
            tests_seen = True
            for line in lines[at:_field(lines, at)]:
                tids += [t for t in _TID.findall(line) if t not in tids]
        own.append(lines[at])
        at += 1
    # AC-575.2: the file the block's Tests: line names, the one lint reads its test cases from, else the area's
    cases = Path(prd.root) / (block.tests_file or f"test-cases/{area_of(block)}.yaml")
    case_lines = _file_lines(cases.read_bytes().decode("utf-8")) if cases.is_file() else []
    tids.sort(key=lambda t: tuple(int(n) for n in t[2:].split(".")))  # by the first number, then by the second
    parts = [_part(own)] + [_part(_case_lines(case_lines, tid)) for tid in tids]
    return hashlib.sha256("\n---\n".join(parts).encode("utf-8")).hexdigest()[:12]


def digest(prd: Prd, ident: str) -> str:
    """The digest of the requirement block with that ID: the first 12 hexadecimal digits of the SHA-256 of the
    block's text, without its Status: and Source: lines, and of its test cases (FR-575)."""
    block = next((block for block in prd.blocks if block.id == ident), None)
    if block is None:
        raise KeyError(ident)
    return _digest(prd, block)


def status_in(prd: Prd, stack: Stack, block: ReqBlock) -> tuple[str, bool]:
    """The status of a block of a listed area of a stack file in that file's stack, and whether the block is behind
    there (FR-576): `removed` when its Status: line says so; else its Built row's Status when that row's Digest is the
    block's digest; else `approved`, and behind when it has a Built row, whose Digest is then another."""
    if (block.status or "").startswith("removed"):
        return "removed", False
    row = stack.built.get(block.id)  # the block's Built row: a row that FR-574 reports is not in `built`
    if row is None:
        return "approved", False
    if row.digest == _digest(prd, block):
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
