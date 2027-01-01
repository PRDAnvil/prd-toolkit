"""The practices loader: the Sources and Practices tables of a PRD folder's practices.md (FR-048).

It reads and never checks: what each cell must be is the lint rule `practices`'s to report (FR-049)."""
from dataclasses import dataclass, field

from . import stacks
from .markdown import Row, Table, sections, tables
from .model import Prd
from .trace import glob_re

FILE = "practices.md"  # directly in the PRD folder; one in a subfolder is not the record (AC-048.1)
SOURCES = "Sources"
PRACTICES = "Practices"
STACK = "Stack"  # the header of the Practices table's sixth column, in a PRD with a stacks folder (AC-048.4)


@dataclass(frozen=True)
class Source:
    id: str
    title: str
    location: str
    covers: str
    read: str
    decision: str
    line: int


@dataclass(frozen=True)
class Practice:
    id: str
    source: str
    glob: str
    applies_to: str
    practice: str
    line: int
    stack: str | None = None  # the stack the practice names, as written; None when it names none (AC-048.4)


@dataclass
class Record:
    sources: list[Source] = field(default_factory=list)
    practices: list[Practice] = field(default_factory=list)
    header: Row = field(default_factory=lambda: Row([], 0))  # the Practices table's header row; no cell without a table


def _table(text: str, heading: str) -> Table:
    """The first pipe table under the level-2 heading `## <heading>`; one with no cell and no row when either is missing."""
    sec = next((s for s in sections(text, 2) if s.number is None and s.title == heading), None)
    found = tables(sec.body) if sec else []
    return found[0] if found else Table([], [])


def _cells(row: Row, count: int) -> list[str]:
    """The row's first `count` cells, by position, stripped; a missing cell is the empty string (AC-048.3)."""
    cells = [c.strip() for c in row.cells][:count]
    return cells + [""] * (count - len(cells))


def _bare(cell: str) -> str:
    return cell.replace("`", "")


def _has_stack_column(prd: Prd, header: list[str]) -> bool:
    """Does the sixth cell of the Practices table's rows name a stack: a PRD with a stacks folder, `Stack` its header?"""
    return len(header) > 5 and header[5].strip() == STACK and stacks.has_folder(prd)


def load(prd: Prd) -> Record:
    """The sources and practices of the PRD folder's practices.md, in file order; an empty record without it."""
    text = prd.docs.get(FILE)
    record = Record()
    if text is None:
        return record
    for r in _table(text, SOURCES).rows:
        sid, title, location, covers, read, decision = _cells(r, 6)
        record.sources.append(Source(_bare(sid), title, _bare(location), covers, _bare(read), _bare(decision), r.line))
    table = _table(text, PRACTICES)
    record.header = Row(table.header, table.line)
    stacked = _has_stack_column(prd, table.header)
    for r in table.rows:
        pid, source, glob, applies_to, practice, stack = _cells(r, 6)
        named = _bare(stack) if stacked and _bare(stack) not in ("", "-") else None
        record.practices.append(Practice(_bare(pid), _bare(source), _bare(glob), _bare(applies_to), practice, r.line, named))
    return record


def matching(practices: list[Practice], paths: list[str]) -> list[Practice]:
    """The `code` practices whose glob matches one or more of `paths`, each once, in the table's order (AC-050.2)."""
    out = []
    for p in practices:
        if p.applies_to == "code" and any(glob_re(p.glob).match(path) for path in paths):
            out.append(p)
    return out


def source_line(s: Source) -> str:
    return f"{s.id} ({s.decision}, read {s.read}): {s.title}, {s.location}; covers {s.covers}"


def practice_line(p: Practice) -> str:
    """A practice's line, with the stack it names after its glob (AC-050.1, AC-050.3)."""
    named = "" if p.stack is None else f", {p.stack}"
    return f"{p.id} ({p.source}, {p.applies_to}, {p.glob}{named}): {p.practice}"


def source_dict(s: Source) -> dict:
    return {"id": s.id, "title": s.title, "location": s.location, "covers": s.covers, "read": s.read,
            "decision": s.decision, "line": s.line}


def practice_dict(p: Practice, stacked: bool) -> dict:
    """A practice's JSON object; `stacked`, whether the PRD has a stacks folder, adds the key `stack` (AC-051.5)."""
    return {"id": p.id, "source": p.source, "glob": p.glob, "applies_to": p.applies_to, "practice": p.practice,
            "line": p.line, **({"stack": p.stack} if stacked else {})}
