"""Context packs: the slice of a PRD one task needs, and nothing else."""
import json
import re
import subprocess
from dataclasses import asdict, dataclass
from itertools import groupby
from pathlib import Path

from . import stacks
from .deps import require
from .markdown import Row, sections, tables
from .model import ADOPTION_FILE, UNMIGRATED, Prd, ReqBlock, _field_lines
from .rules.contracts import _custom_types

yaml = require("yaml", "pyyaml")

PARTS = ("Header", "Stack", "Glossary", "Area notes", "Requirements", "Components", "Code", "Practices", "Levels", "Harness defaults", "Rubric conventions", "Cited", "Upstream contracts", "Known defects", "Open questions", "History")
PARTS_REPO = ("Header", "Stack", "Areas")
MODES = ("decide", "implement")

_NFR = re.compile(r"(?<![\w-])NFR-\d+(?![\w-])")
_UJ = re.compile(r"(?<![\w-])UJ-\d+(?![\w-])")
_ASSUMPTION = re.compile(r"\[ASSUMPTION\b(?: (A-\d+):)?")
_TYPED = re.compile(r"(?<![\w-])([A-Za-z][\w-]*):([^\s`'\",;()\[\]]+)")  # <type>:<name>
_FEATURE = re.compile(r"features/([^/]+)\.md")
_SUB_ID = re.compile(r"(?:AC|T)-\d+\.\d+")
_ENTRY = re.compile(r"E-\d+")
_T_NUMBER = re.compile(r"T-(\d+)\.\d+")
_SOURCE_REF = re.compile(r"(?P<path>[^\s@]+):(?P<line>\d+)\s+@(?P<sha>[0-9a-fA-F]{4,40})")


@dataclass
class Item:
    part: str
    id: str | None
    file: str  # PRD-relative; repo-relative for Code items
    line: int | None
    text: str
    stale: bool = False  # the item is STALE, counted or not
    counted: bool = True  # false for a block pulled in through another block's Traces:
    moved: int | None = None  # a MOVED cited line's line number now


class ContextError(Exception):
    """A usage or input error: exit 2, nothing on stdout."""


def _word(term: str, flags: int = 0) -> re.Pattern:
    return re.compile(rf"(?<![\w-]){re.escape(term)}(?![\w-])", flags)


def _trim(lines: list[str]) -> str:
    while lines and not lines[-1].strip():
        lines = lines[:-1]
    return "\n".join(lines)


def _lines(prd: Prd, rel: str) -> list[str]:
    return prd.docs[rel].split("\n")


def _section(prd: Prd, number: int):
    return next((s for s in prd.sections if s.number == number), None)


def _table_text(prd: Prd, rows: list[Row], first_row: int) -> str:
    """A prd.md table's header and separator (the two lines above `first_row`) followed by `rows`."""
    lines = _lines(prd, "prd.md")
    return "\n".join(lines[first_row - 3 : first_row - 1] + [lines[r.line - 1] for r in rows])


def _plain(v):
    if isinstance(v, dict):
        return {k: _plain(x) for k, x in v.items()}
    if isinstance(v, list):
        return [_plain(x) for x in v]
    return v


def _dump(key, value) -> str:
    return yaml.safe_dump({key: _plain(value)}, sort_keys=False, allow_unicode=True).rstrip("\n")


def _none(part: str, file: str) -> Item:
    return Item(part, None, file, None, "None.")


def _block_text(prd: Prd, b: ReqBlock, area: str, label: bool = True, other: "stacks.Stack | None" = None) -> str:
    """A block's item. `other` is the stack of the pack when it is not the asked area's main stack: the block's
    `Status:` line then gives its status in that stack (AC-581.3) and its `Source:` lines are left out (AC-581.4)."""
    heading = _lines(prd, b.file)[b.line - 1]
    m = _FEATURE.fullmatch(b.file)
    if label and m and m.group(1) != area:
        heading += f" (area: {m.group(1)})"
    lines = b.lines
    if other is not None:
        source = {n for n, _ in _field_lines(b.lines, "Source")}  # the line and its continuation lines
        status: dict[int, str] = {}
        at = _field_lines(b.lines, "Status")[:1]
        if at and stacks.area_of(b) in other.areas:  # a block of an area the stack's file lists
            there, behind = stacks.status_in(prd, other, b)
            if there != "removed":
                status[at[0][0]] = f"Status: {there}" + (" (behind)" if behind else "")
        lines = [(n, status.get(n, t)) for n, t in b.lines if n not in source]
    return _trim([heading] + [t for _, t in lines])


def _tests_for(prd: Prd, b: ReqBlock, text: str, stack: str) -> str:
    """A block's item for a pack whose stack is `stack` (AC-594.2): when that stack leaves out T-ids of the block,
    its Tests field holds no entry of theirs, as the block's digest in the stack reads it, and one line after the
    field names them; else the item as it is."""
    lines = text.split("\n")
    tests = stacks.tests_in(prd, b, lines, stack)
    if tests is None or not tests[4]:
        return text
    at, end, field, _, left = tests
    lines[at:end] = field + [f"Not for stack {stack}: {', '.join(left)}"]
    return "\n".join(lines)


def _relied_text(prd: Prd, b: ReqBlock, area: str, own: "stacks.Stack") -> str:
    """The item of a component's block in the pack of the stack `own` (AC-594.6): the block's item with its status in
    that stack, and without its Source: and Tests: fields."""
    lines = _block_text(prd, b, area, other=own).split("\n")
    tests = stacks.tests_in(prd, b, lines, own.name)
    if tests is not None:
        del lines[tests[0]:tests[1]]
    return _trim(lines)


def _components(prd: Prd, area: str, stack: str | None) -> list[Item]:
    """The Components part: the requirements of each component the area itself relies on in the pack's stack
    (AC-594.6); none for a pack with no stack and for an area that relies on no component there."""
    own = stacks.load(prd)[0].get(stack)
    if own is None:
        return []
    return [Item("Components", b.id, b.file, b.line, _relied_text(prd, b, area, own))
            for component in stacks.relied_on(prd, stack, area) for b in stacks.kept_blocks(prd, component)]


def _areas_known(prd: Prd) -> list[str]:
    known = [r.area for r in prd.adoption or []]
    return known + [m.group(1) for rel in prd.docs if (m := _FEATURE.fullmatch(rel)) and m.group(1) not in known]


def _sub_id_hint(prd: Prd, sid: str) -> str:
    """For an AC or T ID passed to --req: name the requirement it belongs to."""
    owners = [b.id for b in prd.blocks if any(a.id == sid for a in b.acs) or any(t == sid for t, _, _ in b.tests)]
    return f"pass the requirement ID ({', '.join(owners) or 'UJ-, FR- or NFR-nnn'}), not {sid}"


def _entry_reqs(prd: Prd, eid: str) -> list[str]:
    """The requirement IDs an errors.md entry reaches: its `Touches:` IDs, then the parent block
    of each test case `known-failing` on it (the owner of its `ac:`, else the T-id's number)."""
    ids = [t for t, _ in prd.errors_ledger[eid].touches]
    for tc in prd.test_cases:
        if not isinstance(tc.data, dict) or tc.data.get("known-failing") != eid:
            continue
        ac = str(tc.data.get("ac", ""))
        owner = next((b.id for b in prd.blocks if any(a.id == ac for a in b.acs)), None)
        if owner is None and (m := _T_NUMBER.fullmatch(tc.id)):
            owner = next((b.id for b in prd.blocks if b.kind in ("FR", "NFR") and int(b.id.split("-")[1]) == int(m.group(1))), None)
        if owner:
            ids.append(owner)
    return list(dict.fromkeys(ids))


def _select(prd: Prd, area: str, req: list[str] | None) -> tuple[list[ReqBlock], set[str], set[str]]:
    """The selected blocks, the errors.md entries --req named, and the IDs asked for (the rest were pulled in by Traces:)."""
    if req is None:
        blocks = [b for b in prd.blocks if b.file == f"features/{area}.md" and b.kind in ("UJ", "FR")]
        return blocks, set(), {b.id for b in blocks}
    by_id = {}
    for b in prd.blocks:
        by_id.setdefault(b.id, b)
    entries = [i for i in req if _ENTRY.fullmatch(i)]
    unknown = [i for i in req if i not in by_id and i not in entries]
    problems = [f"no requirement block defines {', '.join(unknown)}"
                + "".join(f"; {_sub_id_hint(prd, i)}" for i in unknown if _SUB_ID.fullmatch(i))] if unknown else []
    missing = [i for i in entries if i not in prd.errors_ledger]
    if missing:
        problems.append(f"errors.md has no entry {', '.join(missing)}")
    if problems:
        raise ContextError("; ".join(problems))
    roots = [i for i in req if i not in entries] + [r for e in entries for r in _entry_reqs(prd, e) if r in by_id]
    wanted = set(roots)
    for i in roots:
        for _, text in _field_lines(by_id[i].lines, "Traces"):
            wanted |= {u for u in _UJ.findall(text) if u in by_id}
    return [b for b in by_id.values() if b.id in wanted], set(entries), set(roots)


def _components_table(prd: Prd, area: str, stack: str | None) -> list[Item]:
    """The Stack part's last item: the rows of the Components table of the pack's stack that name the area
    (AC-594.5); none for a pack with no stack and for a stack whose file holds no Components section."""
    section = stacks.file_section(prd, stack, "Components") if stack in stacks.configured(prd) else None
    if section is None:
        return []
    line, body = section
    rows = [body[row.line - line - 1].rstrip() for row in stacks.components_of(prd, stack, area)]
    header = stacks.COMPONENTS_HEADER
    table = [f"| {' | '.join(header)} |", "|" + "---|" * len(header)] + rows if rows else ["None for this area."]
    rel = f"{stacks.DIR}/{stack}.md"
    return [Item("Stack", None, rel, line, "\n".join([f"### Components ({rel})", ""] + table))]


def _stack(prd: Prd, stack: str | None = None, area: str | None = None, of: str | None = None) -> list[Item]:
    """The Stack part: sections 1 and 4 of prd.md, the Profile of `stack`, which is --stack's, and for an area pack
    the area's Components rows in `of`, the pack's stack."""
    items = []
    for number in (1, 4):
        s = _section(prd, number)
        if s:
            heading = "#" + _lines(prd, "prd.md")[s.line - 1]  # demoted under the part heading
            items.append(Item("Stack", None, "prd.md", s.line, _trim([heading] + [t for _, t in s.body])))
    profile = stacks.file_section(prd, stack, "Profile") if stack is not None else None
    if profile is not None:  # AC-581.2: the stack's Profile; none for a file with no Profile
        rel = f"{stacks.DIR}/{stack}.md"
        items.append(Item("Stack", None, rel, profile[0], _trim([f"### Profile ({rel})"] + profile[1])))
    if area is not None:
        items += _components_table(prd, area, of)
    return items or [_none("Stack", "prd.md")]


def _glossary(prd: Prd, text: str) -> list[Item]:
    s3 = _section(prd, 3)
    ts = tables(s3.body) if s3 else []
    if not ts or not ts[0].rows:
        return [_none("Glossary", "prd.md")]
    hits = [r for r in ts[0].rows if r.cells and r.cells[0].strip("`").strip()
            and _word(r.cells[0].strip("`").strip(), re.I).search(text)]
    first = ts[0].rows[0].line
    return [Item("Glossary", None, "prd.md", first - 2, _table_text(prd, hits, first))] if hits else [_none("Glossary", "prd.md")]


def _cited(prd: Prd, area: str, blocks: list[ReqBlock], text: str) -> list[Item]:
    items: list[Item] = []
    chosen = {b.id for b in blocks}
    nfrs = set(_NFR.findall(text)) - chosen
    seen: set[str] = set()
    for b in prd.blocks:
        if b.id in nfrs and b.id not in seen:
            seen.add(b.id)
            items.append(Item("Cited", b.id, b.file, b.line, _block_text(prd, b, area)))

    codes = {c for b in blocks for c, _ in b.errors}
    errors = prd.yaml.get("contracts/errors.yaml")
    errors = errors if isinstance(errors, dict) else {}
    for code in [c for c in errors if c in codes] + sorted(codes - set(errors)):
        if code in errors:
            items.append(Item("Cited", code, "contracts/errors.yaml", errors.key_lines.get(code), _dump(code, errors[code])))
        else:
            items.append(Item("Cited", code, "contracts/errors.yaml", None, f"{code}: not in contracts/errors.yaml"))

    from .rules.contracts import pack_kinds
    kinds = pack_kinds(prd)  # a pack's target kind (`doc`) resolves to its contract type (`outline`)
    typed = {(kinds.get(m.group(1), m.group(1)), m.group(2).rstrip(".:")) for m in _TYPED.finditer(text)}
    tests = {t for b in blocks for t, _, _ in b.tests}
    for tc in prd.test_cases:  # the targets of the selected requirements' tests, when a pack names their kind
        target = tc.data.get("target") if isinstance(tc.data, dict) else None
        m = _TYPED.fullmatch(target) if isinstance(target, str) else None
        if tc.id in tests and m and m.group(1) in kinds:
            typed.add((kinds[m.group(1)], m.group(2)))
    for kind, _, files, _ in _custom_types(prd):  # resolved as contracts-valid resolves custom_items
        for f in files:
            data = prd.yaml.get(f)
            for key in data if isinstance(data, dict) else []:
                tid = f"{kind}:{key}"
                if (kind, str(key)) in typed and tid not in seen:
                    seen.add(tid)
                    items.append(Item("Cited", tid, f, data.key_lines.get(key), _dump(key, data[key])))

    aids = {m.group(1) for m in _ASSUMPTION.finditer(text) if m.group(1)}
    if prd.assumptions:
        first = prd.assumptions[0].line
        for r in prd.assumptions:
            aid = r.cells[0].strip("`") if r.cells else ""
            if aid in aids and aid not in seen:
                seen.add(aid)
                items.append(Item("Cited", aid, "prd.md", r.line, _table_text(prd, [r], first)))
    return items or [_none("Cited", "prd.md")]


def _upstream_contracts(prd: Prd, blocks: list[ReqBlock], text: str) -> list[Item]:
    """One item per prefixed upstream reference the selected requirements touch (by ID, AC, T-id or prose), with its snapshot text."""
    from . import citations, snapshot

    mine = {b.id for b in blocks} | {ac.id for b in blocks for ac in b.acs} | {t for b in blocks for t, _, _ in b.tests}
    items: list[Item] = []
    seen: set[str] = set()
    for c in citations.cites(prd):
        label = f"{c.kind}:{c.upstream}/{c.name}"
        if label in seen or not (c.label in mine or c.ref in text):
            continue
        seen.add(label)
        snaps = prd.snapshots.get(c.upstream)
        body = snapshot.item_text(snapshot.contracts_of_snapshot(snaps), c.kind, c.name) if snaps else None
        items.append(Item("Upstream contracts", label, f"contracts/upstream/{c.upstream}", None,
                          body if body is not None else f"{label}: not in the snapshot"))
    return items or ([_none("Upstream contracts", "links.md")] if prd.links is not None else [])


def _defects(prd: Prd, ids: set[str], entries: set[str]) -> list[Item]:
    """Each entry --req named, whole, and each open entry whose `Touches:` names a selected ID."""
    items, loose = [], 0
    lines = _lines(prd, "errors.md") if "errors.md" in prd.docs else []
    for e in prd.errors_ledger.values():
        if e.id in entries or (e.open and any(t in ids for t, _ in e.touches)):
            items.append(Item("Known defects", e.id, "errors.md", e.line, _trim(lines[e.line - 1 : e.end])))
        elif e.open and not e.touches:
            loose += 1
    return items + [Item("Known defects", None, "errors.md", None, f"{loose} open errors.md entries name no requirement")]


def _questions(prd: Prd, patterns: list[re.Pattern]) -> list[Item]:
    s13 = _section(prd, 13)
    found: list[tuple[int, list[str]]] = []
    for n, text in s13.body if s13 else []:
        if text.startswith("- "):
            found.append((n, [text]))
        elif found and text.startswith((" ", "\t")) and text.strip() and found[-1][0] + len(found[-1][1]) == n:
            found[-1][1].append(text)
    items = [Item("Open questions", None, "prd.md", n, "\n".join(q)) for n, q in found
             if any(p.search("\n".join(q)) for p in patterns)]
    rest = len(found) - len(items)
    return items + [Item("Open questions", None, "prd.md", None, f"{rest} other open questions in prd.md §13")]


def _history(prd: Prd, area: str) -> list[Item]:
    s14 = _section(prd, 14)
    ts = tables(s14.body) if s14 else []
    lines = _lines(prd, "prd.md")
    slug = _word(area)
    rows = [r for r in (ts[0].rows if ts else []) if slug.search(lines[r.line - 1])][-3:]
    if not rows:
        return [_none("History", "prd.md")]
    first = ts[0].rows[0].line
    return [Item("History", None, "prd.md", first - 2, _table_text(prd, rows, first))]


def _areas(prd: Prd) -> list[Item]:
    if prd.adoption is not None:
        items = [Item("Areas", r.area, ADOPTION_FILE, r.line,
                      f"- {r.area} ({r.state}; Boundary: {', '.join(r.boundary)})" if r.boundary else f"- {r.area} ({r.state})")
                 for r in prd.adoption]
    else:
        items = [Item("Areas", m.group(1), rel, None, f"- {m.group(1)}") for rel in prd.docs if (m := _FEATURE.fullmatch(rel))]
    return items or [_none("Areas", ADOPTION_FILE if prd.adoption is not None else "prd.md")]


def _header(prd: Prd, area: str | None, mode: str, display: str, body: list[Item], stack: str | None = None) -> Item:
    n = len(render_text(body).encode())
    size = f"pack {n:,} bytes (~{n / 4 / 1000:.1f}k tokens, bytes / 4); prd.md {(prd.root / 'prd.md').stat().st_size:,}"
    lines = [f"PRD: {display or prd.root.as_posix()} version {prd.frontmatter.get('version', '-')} mode {mode}"]
    if area is not None:
        feature = prd.root / f"features/{area}.md"
        if feature.is_file():
            size += f"; features/{area}.md {feature.stat().st_size:,}"
        row = next((r for r in prd.adoption or [] if r.area == area), None)
        state = f"{row.state}; Boundary: {', '.join(row.boundary)}" if row and row.boundary else (row.state if row else "-")
        main = stacks.main_stack(prd, area)
        own = stacks.load(prd)[0].get(stack if stack is not None else main)  # the file of the pack's stack
        if own is not None and area in own.boundary_spans:
            # AC-594.4: a listed or a born area of that file: the area's state, and the Boundary of its Areas row there
            globs = own.boundary_spans[area]
            state = (row.state if row else "-") + (f"; Boundary: {', '.join(globs)}" if globs else "")
        lines.append(f"Area: {area} ({state})")
        lines.append(_profile_text(prd, area))
        if stack is not None:  # AC-581.1: between the profile line and the size line
            lines.append(f"Stack: {stack} (main)" if main == stack else f"Stack: {stack}")
    return Item("Header", None, "prd.md", None, "\n".join(lines + [size]))


def _profile_text(prd: Prd, area: str) -> str:
    from . import packs

    ref, lang = packs.profile(prd, area)
    which = f"pack {ref.name} {ref.version} ({ref.source})" if ref.version else f"pack {ref.name} (default)"
    return f"Target: {which}, output language {lang}"


def _harness(prd: Prd, area: str) -> list[Item]:
    from . import packs

    pack = packs.pack_for(prd, area)
    slots = pack.harness if pack else {}
    if not slots:
        return []
    text = "\n".join(f"- **{slot}.** {value}" for slot, value in slots.items())
    return [Item("Harness defaults", None, f"pack {pack.name} {pack.version}", None, text)]


def _rubrics(prd: Prd, area: str) -> list[Item]:
    from . import packs
    from .rules.testcases import is_judged

    pack = packs.pack_for(prd, area)
    judged = any(tc.file == f"test-cases/{area}.yaml" and isinstance(tc.data, dict) and is_judged(tc) for tc in prd.test_cases)
    if not (pack and pack.rubrics and judged):
        return []
    try:
        text = pack.rubrics.read_text(encoding="utf-8").rstrip("\n")
    except OSError:
        return []
    return [Item("Rubric conventions", None, f"pack {pack.name} {pack.version}", None, text)]


def _git(root: Path, *args: str) -> subprocess.CompletedProcess | None:
    """A git call in `root`; None when git cannot run or times out."""
    try:
        return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True,
                              encoding="utf-8", errors="replace", timeout=30)
    except (OSError, subprocess.SubprocessError):
        return None


def _stale_reason(root: Path, path: str, sha: str, target: Path) -> str | None:
    """The whole-file rule, for a blank cited line: changed since the commit, or uncommitted changes."""
    log = _git(root, "log", "--format=%H", f"{sha}..HEAD", "--", path)
    if log is None or log.returncode != 0:
        return f"cannot compare with {sha}"
    if log.stdout.strip():
        return f"changed since {sha}"
    diff = _git(root, "diff", "--quiet", "HEAD", "--", path)
    if diff is None or diff.returncode not in (0, 1):
        return f"cannot compare with {sha}"
    return "uncommitted changes" if diff.returncode else None


def _rows(data: bytes) -> list[str]:
    rows = data.decode("utf-8", errors="replace").split("\n")
    return [r.rstrip("\r") for r in (rows[:-1] if rows and rows[-1] == "" else rows)]


def line_state(root: Path, path: str, line: int, sha: str) -> tuple[str, int | None, str | None]:
    """How the cited line stands: ("current", None, None), ("moved", <new line>, None) or ("stale", None, <reason>).

    The text at `<path>:<line>` in commit `sha` is compared, whitespace stripped, with the file as it is now.
    """
    target = (root / path).resolve()
    if not target.is_relative_to(root.resolve()):
        target = root / "<outside repository>"
    ok = _git(root, "cat-file", "-e", f"{sha}^{{commit}}")
    if ok is None or ok.returncode != 0:
        return "stale", None, f"unknown commit {sha}"
    if not target.is_file():
        return "stale", None, "file missing"
    old = _git(root, "show", f"{sha}:{path}")
    if old is None or old.returncode != 0:
        return "stale", None, f"{path} is not in {sha}"
    then = _rows(old.stdout.encode("utf-8", errors="replace"))
    if line < 1 or line > len(then):
        return "stale", None, f"line {line} is past the end ({len(then)} lines)"
    wanted = then[line - 1].strip()
    if not wanted:
        reason = _stale_reason(root, path, sha, target)
        return ("stale", None, reason) if reason else ("current", None, None)
    now = [r.strip() for r in _rows(target.read_bytes())]
    if line <= len(now) and now[line - 1] == wanted:
        return "current", None, None
    hits = [n for n, r in enumerate(now, 1) if r == wanted]
    if len(hits) == 1:
        return "moved", hits[0], None
    return "stale", None, "the cited line's text is gone" if not hits else f"the cited line's text appears {len(hits)} times"


_PULLED = " (pulled in; not counted)"


def _excerpt(root: Path, block: ReqBlock, path: str, line: int, sha: str, context: int, counted: bool = True) -> Item:
    state, moved, reason = line_state(root, path, line, sha)
    target = (root / path).resolve()
    shown: list[str] = []
    centre = moved or line
    if target.is_file() and target.is_relative_to(root.resolve()):
        rows = _rows(target.read_bytes())
        lo, hi = max(1, centre - context), min(len(rows), centre + context)
        shown = [f"{n:>5}  {rows[n - 1]}" for n in range(lo, hi + 1)]
    head = [f"### {path}:{line} @{sha}"]
    if state == "moved":
        head.append(f"MOVED: line {line} is now line {moved}")
    elif reason:
        whole_file = reason.startswith(("changed since", "uncommitted changes", "cannot compare"))
        head.append(f"STALE: {reason}" + ("; the cited line may have moved" if whole_file else "") + ("" if counted else _PULLED))
    return Item("Code", block.id, path, line, "\n".join(head + shown), stale=bool(reason), counted=counted,
                moved=moved if state == "moved" else None)


def _refs(b: ReqBlock) -> list[tuple[str, int, str]]:
    return [(m["path"], int(m["line"]), m["sha"]) for m in _SOURCE_REF.finditer(b.source or "")]


def _code(blocks: list[ReqBlock], area: str, root: Path, context: int, counted: set[str] | None = None) -> list[Item]:
    def mine(b: ReqBlock) -> bool:
        return counted is None or b.id in counted

    owner: dict[tuple[str, int, str], str] = {}  # one excerpt per ref, owned by its first asked block, else its first block
    for b in sorted(blocks, key=lambda b: not mine(b)):  # stable: file order within asked, then pulled in
        for ref in _refs(b):
            owner.setdefault(ref, b.id)
    items = []
    for b in blocks:
        if b.source and not _SOURCE_REF.search(b.source):
            line = _field_lines(b.lines, "Source")[0][0]
            items.append(Item("Code", b.id, b.file, line,
                              f"### {b.id} Source: {b.source}\nSTALE: Source not in <path>:<line> @<sha> form" + ("" if mine(b) else _PULLED),
                              stale=True, counted=mine(b)))
        for ref in _refs(b):
            if owner.get(ref) == b.id:
                del owner[ref]  # a block citing the same ref twice gets one excerpt
                items.append(_excerpt(root, b, *ref[:2], ref[2], context, mine(b)))
    return items or [_none("Code", f"features/{area}.md")]


def _area_paths(prd: Prd, area: str, root: Path, stack: str | None = None) -> list[str]:
    """The paths of an area (AC-055.2): each file git lists that a glob of its Boundary cell matches, and each glob
    with no `*` and no `?` as a path; with no adoption.md, each file git lists outside the PRD folder and .prd-toolkit/.
    For a listed or a born area of the file of `stack`, the pack's stack, the Boundary is the area's row there, and
    each file git lists inside a test root of that stack is a path too (AC-055.6)."""
    from .testerpaths import lies_under
    from .trace import glob_re, in_boundary

    r = _git(root, "ls-files", "-z", "--cached", "--others", "--exclude-standard")
    listed = list(dict.fromkeys(p for p in r.stdout.split("\0") if p)) if r is not None and r.returncode == 0 else []
    own = stacks.load(prd)[0].get(stack) if stack is not None else None
    if own is not None and (area in own.areas or area in own.born):  # AC-055.6
        globs, roots = stacks.boundary(prd, stack, area), [stacks.root_path(r) for r in stacks.roots(prd, stack)]
    elif prd.adoption is None:
        outside = in_boundary(prd, root)  # with no adoption map: outside the PRD folder and .prd-toolkit/
        return [p for p in listed if outside(p)]
    else:
        row = next((a for a in prd.adoption if a.area == area), None)
        if row is None:
            return []
        globs, roots = row.boundary, []
    rxs = [glob_re(g) for g in globs]
    named = [g for g in globs if "*" not in g and "?" not in g]
    return list(dict.fromkeys([p for p in listed if any(rx.match(p) for rx in rxs) or lies_under(p, roots)] + named))


def _practices(prd: Prd, area: str, root: Path, stack: str | None = None) -> list[Item]:
    """The `code` practices that name no stack and whose glob matches a path of the area (AC-055.1) and, in a pack
    whose stack is `stack`, those that name it, whatever their glob (AC-055.7); no part without practices.md."""
    from . import practices

    if practices.FILE not in prd.docs:
        return []
    found = practices.load(prd).practices
    general = {p.line for p in practices.matching([p for p in found if p.stack is None], _area_paths(prd, area, root, stack))}
    items = []
    for p in found:
        if p.line in general:
            items.append(Item("Practices", p.id, practices.FILE, p.line, f"{p.id} ({p.source}): {p.practice}"))
        elif p.stack is not None and p.stack == stack and p.applies_to == "code":
            items.append(Item("Practices", p.id, practices.FILE, p.line, f"{p.id} ({p.source}, `{p.glob}`): {p.practice}"))
    return items or [_none("Practices", practices.FILE)]


def _levels(prd: Prd) -> list[Item]:
    if "testing.md" not in prd.docs:
        return [_none("Levels", "testing.md")]
    sec = next((s for s in sections(prd.docs["testing.md"]) if s.title.strip().lower() == "levels"), None)
    ts = tables(sec.body) if sec else []
    if not ts or not ts[0].rows:
        return [_none("Levels", "testing.md")]
    lines = _lines(prd, "testing.md")
    first = ts[0].rows[0].line
    text = "\n".join(lines[first - 3 : first - 1] + [lines[r.line - 1] for r in ts[0].rows])
    return [Item("Levels", None, "testing.md", first - 2, text)]


def _stack_levels(prd: Prd, stack: str) -> list[Item]:
    """The Levels part of a pack whose stack is not the project's main stack (AC-594.3): one row for each level the
    stack gives a command, with the Environment and the Gate of that level's first row in the Levels table of
    testing.md, `-` for a column that table does not hold; or the one `None:` item when the stack gives none."""
    file = f"{stacks.DIR}/{stack}.md"
    commands = stacks.commands(prd, stack)
    if not commands:
        return [Item("Levels", None, file, None, f"None: stack {stack} has no level with a command.")]
    levels = next((s for s in sections(prd.docs.get("testing.md", "")) if s.title.strip().lower() == "levels"), None)
    table = next(iter(tables(levels.body)), None) if levels else None  # the table of AC-218.1
    header = [h.strip().strip("`").lower() for h in table.header] if table else []

    def cell(level: str, column: str) -> str:
        row = next((r for r in table.rows if r.cells and r.cells[0].strip("`") == level), None) if table else None
        if row is None or column not in header:
            return "-"
        at = header.index(column)
        return row.cells[at].strip() if at < len(row.cells) else ""  # a row with fewer cells has an empty one

    rows = [f"| {level} | `{command}` | {cell(level, 'environment')} | {cell(level, 'gate')} |"
            for level, command in commands.items()]
    text = "\n".join(["| Level | Harness command | Environment | Gate |", "|---|---|---|---|"] + rows)
    return [Item("Levels", None, file, stacks.load(prd)[0][stack].levels_line, text)]


def _in_git_work_tree(path: Path) -> bool:
    r = _git(path, "rev-parse", "--is-inside-work-tree")
    return r is not None and r.returncode == 0 and r.stdout.strip() == "true"


def build_pack(prd: Prd, area: str | None, req: list[str] | None, mode: str = "decide",
               context: int = 20, repo_root: Path | None = None, display: str = "", stack: str | None = None) -> list[Item]:
    """The pack's items, in part order; with `stack`, the pack of that stack (FR-581). Raises ContextError for every
    exit-2 condition."""
    if prd.adoption_unmigrated:
        raise ContextError(f"{prd.root.as_posix()}/prd.md: {UNMIGRATED}")
    if mode not in MODES:
        raise ContextError(f"--for must be one of {', '.join(MODES)}")
    if req is not None and not req:
        raise ContextError("--req names no ID")
    if area is None:
        if req is not None:
            raise ContextError("--req needs --area")
        if mode == "implement":
            raise ContextError("--for implement needs --area")
        if stack is not None:  # AC-581.7: directly after the check of AC-201.2
            raise ContextError("--stack needs --area")
        body = _stack(prd) + _areas(prd)
        return [_header(prd, None, mode, display, body)] + body
    known = _areas_known(prd)
    if area not in known:
        raise ContextError(f"unknown area '{area}'; areas: {', '.join(known) or 'none'}")
    other = None  # the stack's file, when the stack is not the area's main stack
    if stack is not None:
        if stack not in stacks.configured(prd):
            raise ContextError(f"stack '{stack}' is not a stack of this PRD")  # AC-581.8
        if stacks.main_stack(prd, area) != stack:
            other = stacks.load(prd)[0][stack]
            if area not in other.areas:
                raise ContextError(f"stack '{stack}' neither is the main stack of area '{area}' nor lists it")  # AC-581.9

    if mode == "implement" and not _in_git_work_tree(prd.root):
        raise ContextError("--for implement needs the PRD inside a git work tree")
    blocks, entries, asked = _select(prd, area, req)
    texts = [_block_text(prd, b, area) for b in blocks]
    text = "\n".join(texts)
    own = "\n".join(_block_text(prd, b, area, label=False) for b in blocks)  # FR-209: never the (area: …) label
    ids = {b.id for b in blocks}
    shown = texts if other is None else [_block_text(prd, b, area, other=other) for b in blocks]  # AC-581.3, AC-581.4
    # AC-594.1: the pack's stack is --stack's, else the area's main stack in a PRD that has a stacks folder
    of = stack if stack is not None else (stacks.main_stack(prd, area) if stacks.has_folder(prd) else None)
    if of is not None:
        shown = [_tests_for(prd, b, t, of) for b, t in zip(blocks, shown)]  # AC-594.2
    requirements = [Item("Requirements", b.id, b.file, b.line, t) for b, t in zip(blocks, shown)]
    patterns = [_word(i) for i in sorted(ids | {ac.id for b in blocks for ac in b.acs})] + [_word(area)]
    code = _code(blocks, area, repo_root or prd.root, context, asked) if other is None else []  # AC-581.4: no Code part
    own_levels = of is not None and of != stacks.project_main(prd)  # AC-594.3: the levels of the pack's stack
    implement = (_components(prd, area, of)  # AC-594.6: directly after Requirements
                 + code + _practices(prd, area, repo_root or prd.root, of) + (_stack_levels(prd, of) if own_levels else _levels(prd))
                 + _harness(prd, area) + _rubrics(prd, area)) if mode == "implement" else []
    from . import contextnotes
    notes = contextnotes.part(prd, area)  # FR-072: directly before Requirements, none without area notes
    body = (_stack(prd, stack, area, of) + _glossary(prd, own) + notes + (requirements or [_none("Requirements", f"features/{area}.md")])
            + implement + _cited(prd, area, blocks, text) + _upstream_contracts(prd, blocks, text) + _defects(prd, ids, entries) + _questions(prd, patterns) + _history(prd, area))
    return [_header(prd, area, mode, display, body, stack)] + body


def render_text(items: list[Item]) -> str:
    """Each part under a `## <part>` heading, its items separated by a blank line (Areas: one line each)."""
    return "\n".join(f"## {part}\n\n" + ("\n" if part == "Areas" else "\n\n").join(i.text for i in group) + "\n"
                     for part, group in groupby(items, key=lambda i: i.part))


def render_json(items: list[Item]) -> str:
    return json.dumps([asdict(i) for i in items], indent=2, ensure_ascii=False) + "\n"


def render_document(prd: Prd, area: str | None, req: list[str] | None, mode: str, items: list[Item],
                    stack: str | None = None) -> str:
    from . import interface
    fm = prd.frontmatter
    parts = [{"title": i.part, "id": i.id, "file": i.file, "line": i.line, "text": i.text, "stale": i.stale,
              "counted": i.counted, "moved": i.moved} for i in items]
    named = {} if stack is None else {"stack": stack}  # AC-581.6: directly after `area`, and only with --stack
    return interface.dump("context", {"prd": fm.get("prd"), "mode": mode, "area": area, **named, "ids": list(req or []), "parts": parts})
