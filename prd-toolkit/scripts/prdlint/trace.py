"""Trace rules: does the code side of a PRD keep up with it? Not lint rules; they are not in registry.RULES."""
import os
import re
import subprocess
from collections.abc import Callable, Iterable, Iterator
from pathlib import Path

from . import stacks
from .findings import Finding
from .model import ADOPTION_FILE, AdoptionRow, Prd, ReqBlock, _adoption, gate_of, git_toplevel

TRACE_RULES = ("t-implemented", "test-cites-live", "commit-refs", "status-current", "known-failing-tags")

CITE = re.compile(r"@prd\s+(T-\d{3}\.\d+)\b")
TAG = re.compile(r"@prd\s+(T-\d{3}\.\d+)\s+known-failing:?\s+(E-\d+)\b")
_REFS = re.compile(r"^Refs:[ \t]*(.*)$", re.MULTILINE)
_CS_LINE = re.compile(r"^Change-set:(.*)$", re.MULTILINE)
_CS_VALUE = re.compile(r"^Change-set:[ \t]*([a-z][a-z0-9-]*/CS-\d{3})[ \t]*$", re.MULTILINE)
_REQ_ID = re.compile(r"(?:UJ|FR|NFR)-\d+")
_ERR_ID = re.compile(r"E-\d+")
UNCONFIRMED = "{} is not confirmed; a commit that changes code may cite it only after prd_error.py confirm"
REFS_NONE = "none (no behaviour change)"
_SHA = re.compile(r"[0-9a-f]{40}|[0-9a-f]{64}")
DEFAULT_TEST_ROOTS = ["tests"]
DRY_RUN_PREFIX = ".prd-dry-run-"


class BadRange(Exception):
    """The --range value is not a revision range git accepts."""


def _rel(prd: Prd, path: Path) -> str:
    """`path` relative to the PRD folder, so the CLI's usual prefix turns it into a cwd-relative path."""
    return Path(os.path.relpath(path, prd.root)).as_posix()


def _roots(prd: Prd, repo_root: Path) -> list[Path]:
    """Every path the command reads citations from: the test roots of testing.md, or `tests`, and the test roots of
    each stack the PRD configures other than the project's main stack (AC-083.6), without those FR-597 reports."""
    roots = _shared_roots(prd, repo_root)
    found, _ = stacks.load(prd)  # no stack without a stacks folder
    main = stacks.project_main(prd)
    for name in sorted(found):
        if name != main:  # the main stack's roots are testing.md's; its file's Test roots line is not read
            roots += _read_roots(prd, repo_root, name, found)
    return roots


def _shared_roots(prd: Prd, repo_root: Path) -> list[Path]:
    """The test roots of testing.md, or `tests` when it names none, resolved against the repository root."""
    roots = prd.testing.harness.test_roots or DEFAULT_TEST_ROOTS
    return [(repo_root / r.strip().rstrip("/")) for r in roots]


def own_roots(prd: Prd, repo_root: Path, stack: str | None, found: dict[str, stacks.Stack] | None = None) -> list[Path]:
    """A stack's own roots: for the project's main stack the test roots of testing.md, or `tests`; for any other
    stack the PRD configures, the test roots of its file; none for a stack the PRD does not configure. `found` is
    the stacks `stacks.load` gave, read here when it is not given."""
    if stack is not None and stack == stacks.project_main(prd):
        return _shared_roots(prd, repo_root)
    other = (stacks.load(prd)[0] if found is None else found).get(stack)
    return [_entry_path(repo_root, entry) for entry in other.test_roots or []] if other is not None else []


def _entry_path(repo_root: Path, entry: str) -> Path:
    """The path of an entry of a stack file's Test roots line, resolved against the repository root."""
    return repo_root / stacks.root_path(entry.strip())


def _met_folders(prd: Prd, repo_root: Path, entries: list[str]) -> list[tuple[str, str, str]]:
    """AC-597.1: (entry, relation, folder) for each entry of a stack's Test roots line and each of the PRD folder and
    `.prd-toolkit/` that it equals, holds or lies inside, the paths compared part by part with their symbolic links
    followed. None when the PRD folder lies in no git checkout (AC-597.3)."""
    folders = (("the PRD folder", _real(prd.root)), (".prd-toolkit/", _real(repo_root / ".prd-toolkit")))
    met: list[tuple[str, str, str]] = []
    for entry in entries:
        root = _real(_entry_path(repo_root, entry))
        for name, folder in folders:
            relation = ("is" if root == folder else "holds" if root in folder.parents
                        else "is inside" if folder in root.parents else None)
            if relation:
                met.append((entry, relation, name))
    return met if met and git_toplevel(prd.root) is not None else []


def _real(path: Path) -> Path:
    """The path with its symbolic links followed; its parts that are not on disk stay as written."""
    return Path(os.path.realpath(path))


def _read_roots(prd: Prd, repo_root: Path, stack: str, found: dict[str, stacks.Stack]) -> list[Path]:
    """The own roots of a stack that citations are read from: all but those FR-597 reports (AC-597.2)."""
    roots = own_roots(prd, repo_root, stack, found)
    if stack == stacks.project_main(prd) or stack not in found:
        return roots
    reported = {_entry_path(repo_root, entry) for entry, _, _ in _met_folders(prd, repo_root, found[stack].test_roots or [])}
    return [root for root in roots if root not in reported]


def _under(repo_root: Path, file: str, roots: list[Path]) -> bool:
    """Is the file, named as `_scan` names it, under one of the roots: is its path a root's, or inside one?"""
    path = repo_root / file
    return any(path == root or root in path.parents for root in roots)


def _line_matches(text: str, rx: re.Pattern) -> Iterator[tuple[int, re.Match]]:
    """Every match of `rx` in `text` as (1-based line, match), each line read on its own: the one rule every citation scan shares."""
    for n, line in enumerate(text.split("\n"), 1):
        for m in rx.finditer(line):
            yield n, m


def _scan(prd: Prd, repo_root: Path, rx: re.Pattern) -> list[tuple[tuple[str, ...], str, int]]:
    """Every match of `rx` under the test roots as (groups, file relative to repo_root, line)."""
    out: list[tuple[tuple[str, ...], str, int]] = []
    seen: set[Path] = set()
    for root in _roots(prd, repo_root):
        files = [root] if root.is_file() else sorted(p for p in root.rglob("*") if p.is_file()) if root.is_dir() else []
        for p in files:
            if p in seen or "__pycache__" in p.parts or ".git" in p.parts:
                continue
            if any(part.startswith(DRY_RUN_PREFIX) for part in p.relative_to(root).parts):
                continue  # a dry run's throwaway tests, left behind: they prove nothing
            seen.add(p)
            try:
                text = p.read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError):
                continue
            rel = p.relative_to(repo_root).as_posix() if p.is_relative_to(repo_root) else p.as_posix()
            for n, m in _line_matches(text, rx):
                out.append((m.groups(), rel, n))
    return out


def cited_tids(text: str) -> list[str]:
    """The T-ids cited in `text`, read line by line as `_scan` reads a file: `@prd` and its T-id share a line."""
    return [m.group(1) for _, m in _line_matches(text, CITE)]


def citations(prd: Prd, repo_root: Path) -> dict[str, list[tuple[str, int]]]:
    """T-id -> [(file relative to repo_root, line)] for every `@prd T-nnn.n` under the test roots."""
    out: dict[str, list[tuple[str, int]]] = {}
    for (tid,), rel, n in _scan(prd, repo_root, CITE):
        out.setdefault(tid, []).append((rel, n))
    return out


def _within(repo_root: Path, cited: dict[str, list[tuple[str, int]]], roots: list[Path]) -> dict[str, list[tuple[str, int]]]:
    """The citations of `cited` whose file is under one of the roots, by T-id; no key for a T-id with none."""
    out: dict[str, list[tuple[str, int]]] = {}
    for tid, places in cited.items():
        kept = [(file, n) for file, n in places if _under(repo_root, file, roots)]
        if kept:
            out[tid] = kept
    return out


def citations_in(prd: Prd, repo_root: Path, stack: str) -> dict[str, list[tuple[str, int]]]:
    """T-id -> [(file relative to repo_root, line)] for every citation in a file under one of the stack's own roots,
    as `citations` gives them for every path the command reads; empty for a stack that has no own root (AC-083.7).
    No file is under a root FR-597 reports (AC-597.2)."""
    roots = _read_roots(prd, repo_root, stack, stacks.load(prd)[0])
    return _within(repo_root, citations(prd, repo_root), roots) if roots else {}


def tagged_citations(prd: Prd, repo_root: Path) -> dict[tuple[str, str], list[tuple[str, int]]]:
    """(T-id, E-id) -> [(file relative to repo_root, line)] for every `@prd T-nnn.n known-failing E-nnn`."""
    out: dict[tuple[str, str], list[tuple[str, int]]] = {}
    for (tid, eid), rel, n in _scan(prd, repo_root, TAG):
        out.setdefault((tid, eid), []).append((rel, n))
    return out


def area(file: str) -> str:
    return "nfr" if file == "nfr.md" else Path(file).stem


def _in_scope(prd: Prd) -> set[str] | None:
    """Areas trace covers; None means every area (no adoption map: a new project)."""
    if prd.adoption is None:
        return None
    return {r.area for r in prd.adoption if r.state == "adopted"}


def glob_re(glob: str) -> re.Pattern:
    out, i = "", 0
    while i < len(glob):
        if glob.startswith("**/", i):
            out, i = out + "(?:.*/)?", i + 3
        elif glob.startswith("**", i):
            out, i = out + ".*", i + 2
        elif glob[i] == "*":
            out, i = out + "[^/]*", i + 1
        elif glob[i] == "?":
            out, i = out + "[^/]", i + 1
        else:
            out, i = out + re.escape(glob[i]), i + 1
    return re.compile(out + r"\Z")


def _area_rows(text: str) -> list[tuple[int, str, list[str]]]:
    """The rows of the Areas table of a stack file's text, read as lint reads one (FR-573), each as (line, the Area
    cell, the globs of the Boundary cell): the table of the text's first `## Areas` section, under the header
    `| Area | Boundary |`. A Boundary cell that is not backticked globs, comma-separated, gives no glob, and a row
    counts whatever lint says of its area."""
    section = next((s for s in stacks._level2(stacks._lines(text)) if s.title == "Areas"), None)
    table = stacks._table(section) if section is not None else None
    if table is None or table.header != stacks.AREAS_HEADER:
        return []
    return [(n, name, stacks._CODE_SPAN.findall(cell) if stacks._GLOBS.fullmatch(cell) else [])
            for n, (name, cell) in table.rows]


def _stack_texts(prd: Prd) -> dict[str, str]:
    """The text of each stack file of the working tree, by stack name, in the order of the names."""
    out: dict[str, str] = {}
    for name in stacks.configured(prd):
        rel = f"{stacks.DIR}/{name}.md"
        out[name] = prd.docs[rel] if rel in prd.docs else (Path(prd.root) / rel).read_text(encoding="utf-8")
    return out


def _stack_globs(texts: Iterable[str], rows: list[AdoptionRow]) -> list[str]:
    """The globs the stack files with those texts add to the Boundary of an adoption map with those rows (AC-090.8):
    each glob of the Boundary cell of an Areas row whose Area cell names an area that has an `adopted` row."""
    adopted = {r.area for r in rows if r.state == "adopted"}
    return [g for text in texts for _, name, globs in _area_rows(text) if name in adopted for g in globs]


def in_boundary(prd: Prd, repo_root: Path) -> Callable[[str], bool]:
    """Predicate on a repo-relative path: is it under the commit rule?

    A project with no adoption map covers every path outside the PRD folder and `.prd-toolkit/`;
    otherwise a path is covered when an `adopted` row's Boundary glob matches it, or a Boundary glob of a row for
    an `adopted` area in the Areas table of a stack file of the working tree (AC-090.8, AC-093.7).
    """
    if prd.adoption is None:
        try:
            skip = prd.root.resolve().relative_to(repo_root.resolve()).as_posix()
        except ValueError:
            skip = None

        def inside_new(path: str) -> bool:
            if path == ".prd-toolkit" or path.startswith(".prd-toolkit/"):
                return False
            return not (skip and (path == skip or path.startswith(skip + "/")))

        return inside_new
    rxs = [glob_re(g) for r in prd.adoption if r.state == "adopted" for g in r.boundary]
    rxs += [glob_re(g) for g in _stack_globs(_stack_texts(prd).values(), prd.adoption)]
    return lambda path: any(rx.match(path) for rx in rxs)


def outside_prd(prd: Prd, repo_root: Path) -> Callable[[str], bool]:
    """Predicate on a repo-relative path: is it outside the PRD folder, so a commit touching it changes code?"""
    try:
        skip = prd.root.resolve().relative_to(repo_root.resolve()).as_posix()
    except ValueError:
        skip = None
    return lambda path: not (skip is not None and (skip == "." or path == skip or path.startswith(skip + "/")))


def refs_problems(prd: Prd, message: str, code_commit: bool = False) -> list[str]:
    """What is wrong with the `Refs:` trailer(s) of a commit message; [] when it passes.

    A commit that changes code (`code_commit`) may cite an entry only once it holds `Confirmed:`."""
    values = [m.group(1).strip() for m in _REFS.finditer(message)]
    values = [v for v in values if v]
    if not values:
        return ["no `Refs:` trailer (`Refs: FR-001`, or `Refs: none (no behaviour change)`)"]
    blocks = {b.id: b for b in prd.blocks}
    problems: list[str] = []
    for value in values:
        if value == REFS_NONE:
            continue
        for ref in (x.strip() for x in value.split(",")):
            if not ref:
                continue
            if ref == "none":
                problems.append(f"`none` alone is not accepted; write `Refs: {REFS_NONE}`")
            elif _REQ_ID.fullmatch(ref):
                b = blocks.get(ref)
                if b is None:
                    problems.append(f"{ref} is not defined in the PRD")
                elif b.status == "removed":
                    problems.append(f"{ref} is removed")
            elif _ERR_ID.fullmatch(ref):
                entry = prd.errors_ledger.get(ref)
                if entry is None:
                    problems.append(f"{ref} is not defined in the PRD")
                elif code_commit and entry.confirmed_raw is None:
                    problems.append(UNCONFIRMED.format(ref))
            else:
                problems.append(f"`{ref}` is not a PRD ID; give other keys their own trailer")
    return problems


def unconfirmed_refs(prd: Prd, message: str) -> list[str]:
    """The `Refs:` problems a code commit outside the Boundary still has: each cited entry not yet confirmed."""
    out = []
    for m in _REFS.finditer(message):
        for ref in (x.strip() for x in m.group(1).split(",")):
            entry = prd.errors_ledger.get(ref) if _ERR_ID.fullmatch(ref) else None
            if entry is not None and entry.confirmed_raw is None and UNCONFIRMED.format(ref) not in out:
                out.append(UNCONFIRMED.format(ref))
    return out


def changeset_problems(prd: Prd, message: str) -> list[str]:
    """What is wrong with the `Change-set:` trailer(s) of a commit message; [] when it passes.

    A value must be `<prd>/CS-nnn`; one naming this PRD must have a record under changes/ (another PRD's is not checked here)."""
    own = prd.frontmatter.get("prd")
    problems: list[str] = []
    for m in _CS_LINE.finditer(message):
        v = _CS_VALUE.fullmatch(m.group(0).rstrip("\r"))
        if v is None:
            problems.append(f"`Change-set: {m.group(1).strip()}` must be {own}/CS-nnn")
            continue
        slug, _, cs = v.group(1).partition("/")
        if slug == own and cs not in prd.change_sets:
            problems.append(f"Change-set: {v.group(1)} has no record in changes/")
    return problems


def _commits(repo_root: Path, rng: str) -> list[tuple[str, str, list[str]]]:
    proc = subprocess.run(
        ["git", "-c", "core.quotePath=false", "-c", "log.showSignature=false", "log", "--format=%H%x00%B%x00", "--name-only", "--end-of-options", rng],
        cwd=repo_root, capture_output=True, encoding="utf-8", errors="replace", timeout=60,
    )
    if proc.returncode != 0:
        raise BadRange(f"bad --range {rng}: {(proc.stderr.strip().splitlines() or ['git log failed'])[0]}")
    parts = proc.stdout.split("\x00")
    commits, sha, i = [], None, 0
    while i + 1 < len(parts):
        if sha is None:
            sha = parts[i].strip()
            i += 1
        body, tail = parts[i], parts[i + 1]
        lines = tail.split("\n")
        nxt = None
        if lines and _SHA.fullmatch(lines[-1].strip()) and i + 2 < len(parts):
            nxt, lines = lines[-1].strip(), lines[:-1]
        commits.append((sha, body, [x.strip() for x in lines if x.strip()]))
        sha, i = nxt, i + 2
        if sha is None:
            break
    return commits


def _git_out(repo_root: Path, *args: str) -> str | None:
    proc = subprocess.run(["git", "-c", "core.quotePath=false", *args], cwd=repo_root, capture_output=True,
                          encoding="utf-8", errors="replace", timeout=60)
    return proc.stdout if proc.returncode == 0 else None


def _boundary_at(prd: Prd, repo_root: Path) -> Callable[[str], Callable[[str], bool] | None]:
    """For a commit, the commit rule's predicate as the adoption map stood in that commit's own tree.

    A commit made before adoption.md was committed, or while its area was not yet `adopted`, was under no Boundary,
    so it is not judged by today's. When adoption.md has never been committed (it exists only in the working tree),
    every commit is judged by the current map, as before. The stack files of the tree that gives the map add their
    Areas rows for its `adopted` areas (AC-090.8); a map with no `adopted` row with a glob judges no commit,
    whatever the stack files hold."""
    current = in_boundary(prd, repo_root)
    if prd.adoption is None:
        return lambda sha: current
    working = current if any(r.boundary for r in prd.adoption if r.state == "adopted") else None
    try:
        folder = prd.root.resolve().relative_to(repo_root.resolve())
    except ValueError:
        return lambda sha: working
    rel, stack_dir = (folder / ADOPTION_FILE).as_posix(), (folder / stacks.DIR).as_posix() + "/"
    if not (_git_out(repo_root, "log", "-1", "--format=%H", "--", rel) or "").strip():
        return lambda sha: working
    cache: dict[str, Callable[[str], bool] | None] = {}

    def judge(listing: str) -> Callable[[str], bool] | None:
        """The predicate of a tree, from what `git ls-tree` lists of it: its adoption.md and the files of its
        `stacks/` folder."""
        blobs: dict[str, tuple[str, str]] = {}  # path -> (mode, object name)
        for entry in listing.split("\0"):
            meta, _, path = entry.partition("\t")
            parts = meta.split()
            if len(parts) == 3 and parts[1] == "blob":
                blobs[path] = (parts[0], parts[2])
        text = _git_out(repo_root, "show", blobs[rel][1]) if rel in blobs else None
        if text is None:
            return None
        rows = _adoption({ADOPTION_FILE: text}) or []
        rxs = [glob_re(g) for r in rows if r.state == "adopted" for g in r.boundary]
        if not rxs:
            return None
        texts = [_git_out(repo_root, "show", name) or "" for path, (mode, name) in sorted(blobs.items())
                 if path.startswith(stack_dir) and mode.startswith("100")  # a regular file `stacks/<stack>.md`
                 and stacks._FILE.fullmatch(path[len(stack_dir):])]
        rxs += [glob_re(g) for g in _stack_globs(texts, rows)]
        return lambda path: any(rx.match(path) for rx in rxs)

    def at(sha: str) -> Callable[[str], bool] | None:
        listing = _git_out(repo_root, "ls-tree", "-z", "--full-tree", sha, "--", rel, stack_dir)
        if listing is None:
            return None
        if listing not in cache:
            cache[listing] = judge(listing)
        return cache[listing]

    return at


def build_side(prd: Prd, level: str) -> bool:
    """A unit or build-gate level; a level with no Gate row counts as build, so trace fails closed."""
    return level == "unit" or gate_of(prd, level) != "deploy"


Cited = dict[str, list[tuple[str, int]]]  # T-id -> [(file relative to repo_root, line)]


def _leaves_out(prd: Prd, block: ReqBlock, tid: str, stack: str) -> bool:
    """Does the stack leave the block's T-id out: does its test case hold a `stacks` list without the stack's name?"""
    cases_file = block.tests_file or f"test-cases/{area(block.file)}.yaml"
    return bool(stacks._left_out(prd, cases_file, [tid], stack))


def _not_applying(prd: Prd, repo_root: Path, found: dict[str, stacks.Stack], cited: Cited, known: dict[str, ReqBlock]) -> list[Finding]:
    """AC-082.3: each citation in a file under an own root of a stack other than the project's main stack, and under
    no test root of testing.md, of a T-id of a block that is not `removed`, when that stack does not build the
    block's area or leaves the T-id out; once per citing line and stack."""
    findings: list[Finding] = []
    main = stacks.project_main(prd)
    shared = _shared_roots(prd, repo_root)
    for name in sorted(found):
        roots = _read_roots(prd, repo_root, name, found)
        if name == main or not roots:
            continue
        for tid, places in sorted(_within(repo_root, cited, roots).items()):
            block = known.get(tid)
            if block is None or block.status == "removed":
                continue  # AC-082.1 and AC-082.2 report those, whatever root the file is under
            alone = [place for place in dict.fromkeys(places) if not _under(repo_root, place[0], shared)]
            if not alone or (stacks._builds(prd, found, name, area(block.file))
                             and not _leaves_out(prd, block, tid, name)):
                continue
            for file, line in alone:
                findings.append(Finding(_rel(prd, repo_root / file), line, "test-cites-live",
                                        f"cites {tid}, which does not apply to stack {name}"))
    return findings


def _built_in_stacks(prd: Prd, found: dict[str, stacks.Stack], cited: Cited, scope: set[str] | None,
                     within: Callable[[str], Cited | None]) -> list[Finding]:
    """AC-084.8 and AC-085.5: for each stack file, each T-id of a block of a listed area that the stack has built
    (its status there is `built`, `verified` or `live`), does not leave out and no test cites. A `unit` T-id of a
    stack that has an own root is cited only under those roots; any other T-id anywhere the command reads.
    `within` gives a stack's citations under its own roots, None for a stack with no own root."""
    findings: list[Finding] = []
    for name in sorted(found):
        stack = found[name]
        for block in prd.blocks:
            listed = area(block.file)
            if listed not in stack.areas or (scope is not None and listed not in scope):
                continue
            status, _ = stacks.status_in(prd, stack, block)
            if status not in stacks.BUILT_STATUSES:
                continue  # `approved` there, a block that is behind included, or `removed`: no citation is asked for
            own = within(name)
            for tid, level, line in block.tests:
                there = level == "unit" and own is not None  # asked for under the stack's own roots alone
                if tid in (own if there else cited) or _leaves_out(prd, block, tid, name):
                    continue
                if status != "live" and not build_side(prd, level):
                    continue
                if there:
                    message = (f"{tid} ({block.id}) is cited by no test under the test roots of stack {name}; "
                               f"add `@prd {tid}` to the test that proves it there")
                else:
                    message = (f"{tid} ({block.id}), which stack {name} has built, is cited by no test; "
                               f"add `@prd {tid}` to the test that proves it")
                findings.append(Finding(block.file, line, "t-implemented", message))
                if status in ("verified", "live") or level == "unit":  # `built` there: a `unit` T-id alone
                    findings.append(Finding(block.file, line, "status-current",
                                            f"{block.id} is {status} in stack {name} but {tid} has no citing test"))
    return findings


def _stack_boundary(prd: Prd, repo_root: Path, found: dict[str, stacks.Stack]) -> list[Finding]:
    """FR-587: one finding for each row of a listed area in a stack file whose Boundary shares a tracked file with
    the Boundary of the area's adoption.md row, whatever that row's State. None without adoption.md, outside a git
    checkout, or for an area adoption.md has no row for."""
    if prd.adoption is None:
        return []
    theirs: dict[str, list[str]] = {}
    for row in prd.adoption:
        theirs.setdefault(row.area, row.boundary)
    texts = _stack_texts(prd)
    rows: list[tuple[str, int, str, list[str], list[str]]] = []  # stack file, row's line, area, its globs, the map's
    for name in sorted(found):
        lines: dict[str, int] = {}
        for n, cell, _ in _area_rows(texts[name]):
            lines.setdefault(cell, n)  # a listed area's row is the first that names it
        for listed, globs in found[name].areas.items():
            if listed in theirs and listed in lines and globs and theirs[listed]:
                rows.append((found[name].file, lines[listed], listed, globs, theirs[listed]))
    listing = _git_out(repo_root, "ls-files", "-z") if rows else None
    if listing is None:
        return []
    tracked = sorted(path for path in listing.split("\0") if path)
    findings: list[Finding] = []
    for file, line, listed, globs, own in rows:
        mine, its = [glob_re(g) for g in globs], [glob_re(g) for g in own]
        both = [path for path in tracked if any(rx.match(path) for rx in mine) and any(rx.match(path) for rx in its)]
        if both:
            more = f" (and {len(both) - 1} more)" if len(both) > 1 else ""
            findings.append(Finding(file, line, "stack-boundary", f"area {listed}: {both[0]} is inside this Boundary "
                                                                  f"and the Boundary of the area's adoption.md row{more}"))
    return findings


def _roots_line(text: str) -> int:
    """The line of a stack file's text that gives the stack its test roots: the first `- Test roots: <text>` line of
    the first `## Profile` section, as lint reads it (FR-571)."""
    section = next(s for s in stacks._level2(stacks._lines(text)) if s.title == "Profile")
    for ln in section.body:
        m = stacks._PROFILE_LINE.match(ln.text) if ln.shown.startswith("- ") else None
        if m and m.group(1) == "Test roots" and m.group(2).strip():
            return ln.n
    raise ValueError("no Test roots line")  # not reached: called only for a stack that has test roots


def _stack_test_roots(prd: Prd, repo_root: Path, found: dict[str, stacks.Stack]) -> list[Finding]:
    """AC-597.1: one finding for each entry of the Test roots line of a stack other than the project's main stack and
    each of the PRD folder and `.prd-toolkit/` that it is, holds or lies inside."""
    findings: list[Finding] = []
    main, texts = stacks.project_main(prd), _stack_texts(prd)
    for name in sorted(found):
        met = _met_folders(prd, repo_root, found[name].test_roots or []) if name != main else []
        if met:
            line = _roots_line(texts[name])
            findings += [Finding(found[name].file, line, "stack-test-root", f"Test roots: {entry} {relation} {folder}")
                         for entry, relation, folder in met]
    return findings


def run_trace(prd: Prd, repo_root: Path, rev_range: str | None) -> list[Finding]:
    scope = _in_scope(prd)
    cited = citations(prd, repo_root)
    findings: list[Finding] = []
    found, _ = stacks.load(prd)  # the stacks the PRD configures: none without a stacks folder
    folder = stacks.has_folder(prd)
    under: dict[str, Cited | None] = {}

    def within(stack: str) -> Cited | None:
        """The citations under the stack's own roots; None for a stack with no own root, whose `unit` T-ids are
        then cited under any path the command reads."""
        if stack not in under:
            # a stack whose every root FR-597 reports still has an own root: its citations there are none, not None
            under[stack] = (_within(repo_root, cited, _read_roots(prd, repo_root, stack, found))
                            if own_roots(prd, repo_root, stack, found) else None)
        return under[stack]

    known = {tid: b for b in prd.blocks for tid, _, _ in b.tests}
    for tid, places in sorted(cited.items()):
        b = known.get(tid)
        why = "does not exist in the PRD" if b is None else "belongs to removed requirement " + b.id if b.status == "removed" else None
        if why:
            for file, line in places:
                findings.append(Finding(_rel(prd, repo_root / file), line, "test-cites-live", f"cites {tid}, which {why}"))
    findings += _not_applying(prd, repo_root, found, cited, known)

    for b in prd.blocks:
        if b.status in ("removed", "approved"):
            continue  # approved: nothing is built yet, so nothing need cite it
        main = stacks.main_stack(prd, area(b.file)) if folder else None  # the area's main stack (AC-084.6, AC-084.7)
        own = within(main) if main is not None else None
        for tid, level, line in b.tests:
            if tid in (own if level == "unit" and own is not None else cited):
                continue  # a `unit` T-id is cited under its main stack's own roots, when that stack has one
            if main is not None and _leaves_out(prd, b, tid, main):
                continue
            if scope is not None and area(b.file) not in scope:
                continue
            if b.status != "live" and not build_side(prd, level):
                continue  # a deploy-gate test is cited by the time the block is live (0.5)
            findings.append(Finding(b.file, line, "t-implemented", f"{tid} ({b.id}) is cited by no test; add `@prd {tid}` to the test that proves it"))
            if b.status in ("verified", "live") or (b.status == "built" and level == "unit"):
                findings.append(Finding(b.file, line, "status-current", f"{b.id} is {b.status} but {tid} has no citing test"))
    findings += _built_in_stacks(prd, found, cited, scope, within)

    tagged = tagged_citations(prd, repo_root)
    cases = {tc.id: tc for tc in prd.test_cases}
    for tc in prd.test_cases:
        eid = tc.data.get("known-failing")
        if isinstance(eid, str) and (tc.id, eid) not in tagged:
            findings.append(Finding(tc.file, tc.line, "known-failing-tags",
                                    f"{tc.id} is known-failing on {eid} but no citation is tagged `known-failing {eid}`"))
    for (tid, eid), places in sorted(tagged.items()):
        tc = cases.get(tid)
        entry = prd.errors_ledger.get(eid)
        for file, line in places:
            where = _rel(prd, repo_root / file)
            if tc is not None and tc.data.get("known-failing") != eid:
                findings.append(Finding(where, line, "known-failing-tags", f"tags {tid} known-failing {eid}, but its test case is not known-failing on {eid}"))
            if entry is not None and not entry.open:
                findings.append(Finding(where, line, "known-failing-tags", f"tags {tid} known-failing {eid}, which is resolved"))
    findings += _stack_boundary(prd, repo_root, found)
    findings += _stack_test_roots(prd, repo_root, found)

    if rev_range:
        boundary_at = _boundary_at(prd, repo_root)
        for sha, body, files in _commits(repo_root, rev_range):
            for problem in changeset_problems(prd, body):
                findings.append(Finding("prd.md", 1, "commit-refs", f"commit {sha[:8]}: {problem}"))
            inside_boundary = boundary_at(sha)
            inside = [f for f in files if inside_boundary(f)] if inside_boundary else []
            if inside:
                for problem in refs_problems(prd, body):
                    findings.append(Finding("prd.md", 1, "commit-refs", f"commit {sha[:8]} touches {inside[0]} inside the Boundary: {problem}"))
    return sorted(findings)
