"""Shared helper of the briefs characterization tests (testing.md: Harness, Setup steps, the briefs paragraph).

Everything here comes from docs/prd/prd-toolkit/testing.md and the header of test-cases/briefs.yaml: the steps BN to
BA and the edits `L`, `CL`, `I`, `CI`, `D`, `E` and `W`; the environment every run and every step's command takes;
how a command is split and run; the R and C paths; the %LB% %RB% %NC% %AS% tokens; and the page assertions
(`page_holds`, `page_lacks`, `page_holds_in_order`, an element's text, the last list of a page).

A setup step that cannot be applied (a command that exits other than 0, a line it names that is not there) raises
SetupError inside the `case_tmp` fixture, so the test ends as an error, not a failure.
"""
from __future__ import annotations

import html
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
from dataclasses import dataclass
from html.parser import HTMLParser
from pathlib import Path
from typing import Callable, Iterable, Union

import pytest
import yaml

from status_next_support import N0, NLV, NQ1, NQ2

REPO = Path(__file__).resolve().parents[3]  # tests/prd/<file> -> tests -> prd-toolkit -> the repository root
SCRIPTS_DIR = REPO / "prd-toolkit" / "scripts"
WORDS = {
    "BRIEF": SCRIPTS_DIR / "prd_brief.py",
    "LINT": SCRIPTS_DIR / "prd_lint.py",
    "CONTEXT": SCRIPTS_DIR / "prd_context.py",
}
FIXTURE = REPO / "docs" / "prd" / "prd-toolkit" / "contracts" / "fixtures" / "briefs" / "files.yaml"
ORDERS_REL = "docs/prd/orders"
R = "docs/prd/orders/briefs/reports.md"
C = "docs/prd/orders/briefs/CS-007.md"

# testing.md, Subprocess environment and the briefs paragraph: the variables a run never inherits.
_DROPPED_ENV = (
    "PYTHONIOENCODING", "PYTHONPATH", "PYTHONHOME", "PRD_LINT_CI", "PRD_HELP_DIR", "PRD_IDS_IDENTITY",
    "GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR", "BRIEF_STUB", "BRIEF_STUB_LOG",
)
RUN_TIMEOUT = 300  # seconds; a harness choice, so a hung script ends the test


class SetupError(Exception):
    """A Setup step could not be applied: the test ends as an error, not a failure."""


@dataclass
class Result:
    exit: int
    out: bytes
    err: bytes

    @property
    def stdout(self) -> str:
        return self.out.decode("utf-8")

    @property
    def stderr(self) -> str:
        return self.err.decode("utf-8")


# -- fixture briefs/files and the tokens --

_FILES: dict | None = None


def files(key: str) -> str:
    """`files.<key>`: the text at that key of fixture briefs/files."""
    global _FILES
    if _FILES is None:
        _FILES = yaml.safe_load(FIXTURE.read_text(encoding="utf-8"))
    return _FILES[key]


def tok(text: str) -> str:
    """Replace %LB%, %RB%, %NC% and %AS% by the fixture's lb, rb, nc and as."""
    for token, key in (("%LB%", "lb"), ("%RB%", "rb"), ("%NC%", "nc"), ("%AS%", "as")):
        text = text.replace(token, files(key))
    return text


def at_tmp(text: str, tmp: Path) -> str:
    """An expected value with <tmp> (and <repo>) written as the resolved paths."""
    return text.replace("<tmp>", str(tmp)).replace("<repo>", str(REPO))


def P(tmp: Path) -> Path:
    """<P>: the PRD folder of N0, <tmp>/docs/prd/orders."""
    return tmp / ORDERS_REL


# -- the environment and the runs --

def run_env(tmp: Path, extra: dict[str, str] | None = None) -> dict[str, str]:
    env = dict(os.environ)
    for name in _DROPPED_ENV:
        env.pop(name, None)
    env["GIT_CONFIG_GLOBAL"] = "/dev/null"
    env["GIT_CONFIG_NOSYSTEM"] = "1"
    env["PRD_PLUGINS_FILE"] = str(tmp / "plugins.json")
    for key, value in (extra or {}).items():
        env[key] = at_tmp(value, tmp)
    return env


def words(tmp: Path, command: str) -> list[str]:
    """A case's command split with shlex.split: BRIEF, LINT and CONTEXT become `python <script>`, R and C their paths,
    a first word `python` the test's own interpreter, and <tmp> the resolved tmp."""
    out: list[str] = []
    for i, word in enumerate(shlex.split(command)):
        if word in WORDS:
            out += [sys.executable, str(WORDS[word])]
        elif i == 0 and word == "python":
            out.append(sys.executable)
        elif word == "R":
            out.append(R)
        elif word == "C":
            out.append(C)
        else:
            out.append(at_tmp(word, tmp))
    return out


def run(tmp: Path, command: str, cwd: Path | None = None, env: dict[str, str] | None = None) -> Result:
    """Run one command of a case, no shell, stdout and stderr captured as bytes; cwd is <tmp> unless given."""
    proc = subprocess.run(
        words(tmp, command), cwd=tmp if cwd is None else cwd, env=run_env(tmp, env),
        capture_output=True, timeout=RUN_TIMEOUT, stdin=subprocess.DEVNULL,
    )
    return Result(proc.returncode, proc.stdout, proc.stderr)


def _step_run(tmp: Path, argv: list[str], cwd: Path) -> Result:
    proc = subprocess.run(argv, cwd=cwd, env=run_env(tmp), capture_output=True, timeout=RUN_TIMEOUT,
                          stdin=subprocess.DEVNULL)
    if proc.returncode != 0:
        raise SetupError(f"{argv} exited {proc.returncode}: {proc.stderr.decode('utf-8', 'replace')}")
    return Result(proc.returncode, proc.stdout, proc.stderr)


# -- file writes and line edits --

def write_text(path: Path, text: str) -> None:
    """Write the text byte for byte as UTF-8, creating parent folders; every line ends in a newline."""
    if text and not text.endswith("\n"):
        text += "\n"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("utf-8"))


def read_lines(path: Path) -> list[str]:
    if not path.is_file():
        raise SetupError(f"{path}: no such file")
    text = path.read_bytes().decode("utf-8")
    if text.endswith("\n"):
        text = text[:-1]
    return text.split("\n") if text else []


def write_lines(path: Path, lines: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes("".join(line + "\n" for line in lines).encode("utf-8"))


def append_line(path: Path, line: str) -> None:
    lines = read_lines(path)
    write_lines(path, lines + [line])


def _set_line(path: Path, n: int, text: str) -> None:
    lines = read_lines(path)
    if not 1 <= n <= len(lines):
        raise SetupError(f"{path}: no line {n} (it has {len(lines)})")
    lines[n - 1] = text
    write_lines(path, lines)


def _insert(path: Path, n: int, new: list[str]) -> None:
    lines = read_lines(path)
    if not 0 <= n <= len(lines):
        raise SetupError(f"{path}: cannot insert after line {n} (it has {len(lines)})")
    lines[n:n] = new
    write_lines(path, lines)


def _delete(path: Path, first: int, last: int) -> None:
    lines = read_lines(path)
    if not 1 <= first <= last <= len(lines):
        raise SetupError(f"{path}: cannot delete lines {first}-{last} (it has {len(lines)})")
    del lines[first - 1:last]
    write_lines(path, lines)


def _replace_whole_line(path: Path, old: str, new: str) -> None:
    lines = read_lines(path)
    hits = [i for i, line in enumerate(lines) if line == old]
    if len(hits) != 1:
        raise SetupError(f"{path}: expected one line {old!r}, found {len(hits)}")
    lines[hits[0]] = new
    write_lines(path, lines)


_L = re.compile(r"(C?L) (\d+): (.*)\Z", re.S)
_I = re.compile(r"(C?I) (\d+): (.*)\Z", re.S)
_D = re.compile(r"D (\d+)(?:-(\d+))?\Z")
_E = re.compile(r"E (\S+) (\d+): (.*)\Z", re.S)
_W = re.compile(r"W (\S+): (\S+)\Z")


def _brief_path(tmp: Path, letter: str) -> Path:
    """R for L and I; C (in <tmp>/up, where BCS writes it) for CL and CI."""
    return tmp / "up" / C if letter.startswith("C") else tmp / R


def brief_edit(tmp: Path, step: str) -> None:
    """One edit step of the briefs header: `L`, `CL`, `I`, `CI`, `D`, `E` or `W`, its text tokens replaced."""
    m = _L.match(step)
    if m:
        _set_line(_brief_path(tmp, m.group(1)), int(m.group(2)), tok(m.group(3)))
        return
    m = _I.match(step)
    if m:
        new = json.loads(m.group(3))
        if not isinstance(new, list) or not all(isinstance(x, str) for x in new):
            raise SetupError(f"{step!r}: the lines are not a list of strings")
        _insert(_brief_path(tmp, m.group(1)), int(m.group(2)), [tok(x) for x in new])
        return
    m = _D.match(step)
    if m:
        first = int(m.group(1))
        _delete(tmp / R, first, int(m.group(2)) if m.group(2) else first)
        return
    m = _E.match(step)
    if m:
        _set_line(P(tmp) / m.group(1), int(m.group(2)), tok(m.group(3)))
        return
    m = _W.match(step)
    if m:
        write_text(P(tmp) / m.group(1), files(m.group(2)))
        return
    raise SetupError(f"not a briefs step: {step!r}")


# -- the named steps (test-cases/briefs.yaml header) --

def BN(tmp: Path) -> None:
    N0(tmp)


def B0(tmp: Path) -> None:
    BN(tmp)
    write_text(tmp / R, files("brief_reports"))


def BCS(tmp: Path) -> None:
    up, down = tmp / "up", tmp / "down"
    N0(up)
    N0(down)
    src, dst = down / "docs/prd/orders", down / "docs/prd/billing"
    if not src.is_dir() or dst.exists():
        raise SetupError(f"BCS: cannot move {src} to {dst}")
    src.rename(dst)
    _replace_whole_line(dst / "prd.md", "prd: orders", "prd: billing")
    write_text(up / "docs/prd/orders/changes/CS-007.md", files("record_cs007"))
    write_text(up / C, files("brief_cs"))


def BX(tmp: Path) -> None:
    brief_edit(tmp, "CL 18: A file with no header is refused. <!-- ids: billing:FR-001, billing:FR-064 -->")


def BD(tmp: Path) -> None:
    down = tmp / "down"
    if not down.is_dir():
        raise SetupError("BD: <tmp>/down does not exist")
    shutil.rmtree(down)


def BP(tmp: Path, d: str, plug: str = "plug") -> None:
    """Step BP:<d>; `plug` is the folder under <tmp> in place of `plug` (T-361.7 names `my plug`)."""
    if d not in ("drawn", "plain", "bare"):
        raise SetupError(f"BP: no pack {d!r}")
    folder = tmp / plug / "prd-packs" / d
    write_text(folder / "pack.yaml", files(f"pack_{d}"))
    if d in ("drawn", "plain"):
        write_text(folder / "brief.md", files("guide"))
    if d == "drawn":
        write_text(folder / "render.py", files("render_drawn"))
    write_text(tmp / "plugins.json",
               '{"plugins": {"' + d + '-kit@example": [{"installPath": "' + str(tmp / plug) + '"}]}}')
    reports = P(tmp) / "features/reports.md"
    lines = read_lines(reports)
    if len(lines) < 2 or lines[0] != "# Reports" or lines[1] != "":
        raise SetupError(f"BP: line 2 of {reports} is not an empty line after `# Reports`")
    _insert(reports, 2, [f"Target: pack {d} 1.0.0 ({d}-kit@example)", ""])


def BK(tmp: Path) -> None:
    brief_edit(tmp, 'I 37: ["", "<!-- pack: drawn area=reports -->", "<!-- /pack -->"]')


def BG(tmp: Path) -> None:
    _step_run(tmp, ["git", "symbolic-ref", "HEAD", "refs/heads/brief"], tmp)
    append_line(P(tmp) / "prd.md", "| 1.1.0 | 2026-12-06 | a report change; pending | FR-005 |")
    res = _step_run(tmp, [sys.executable, str(SCRIPTS_DIR / "prd_change.py"), "digest", ORDERS_REL], tmp)
    lines = res.stdout.splitlines()
    if len(lines) != 1:
        raise SetupError(f"BG: digest printed {len(lines)} lines: {res.stdout!r}")
    write_text(P(tmp) / ".prd-review.json",
               '{"digest": "' + lines[0] + '", "touches": ["FR-005"], '
               '"dry_run": {"record": "dry run T-005.1"}, "ready": true}')
    gates = _step_run(tmp, [sys.executable, str(SCRIPTS_DIR / "prd_gates.py"), "list", ORDERS_REL], tmp)
    if "approval:brief" not in gates.stdout:
        raise SetupError(f"BG: prd_gates.py list holds no approval:brief: {gates.stdout!r}")


def BA(tmp: Path) -> None:
    write_text(tmp / "answers.json", files("answers"))
    write_text(tmp / "wl.json", files("worklist"))


def _one_index(lines: list[str], test: Callable[[str], bool], what: str, path: Path) -> int:
    hits = [i for i, line in enumerate(lines) if test(line)]
    if len(hits) != 1:
        raise SetupError(f"{path}: expected one {what}, found {len(hits)}")
    return hits[0]


def B2(tmp: Path) -> None:
    """Step B2: the orders PRD becomes a format-2 PRD whose one section 14 row is CH-001, landed as 1.0.0."""
    prd = P(tmp) / "prd.md"
    lines = read_lines(prd)
    i = _one_index(lines, lambda s: s == "version: 1.0.0", "line `version: 1.0.0`", prd)
    lines[i:i + 1] = ["version: 1.0.0", "format: 2"]
    i = _one_index(lines, lambda s: s == "| Version | Date | Change | IDs |", "changelog header line", prd)
    if i + 1 >= len(lines):
        raise SetupError(f"{prd}: no line after the changelog header")
    lines[i] = "| Version | Change no. | Date | Change | IDs |"
    lines[i + 1] = "|---|---|---|---|---|"
    prefix = "| 1.0.0 | 2026-11-01 |"
    i = _one_index(lines, lambda s: s.startswith(prefix), f"line starting `{prefix}`", prd)
    lines[i] = "| 1.0.0 | CH-001 |" + lines[i][len("| 1.0.0 |"):]
    write_lines(prd, lines)


def BC2(tmp: Path) -> None:
    """Step BC2: B2, then a change CH-002, not landed, that names FR-006."""
    B2(tmp)
    append_line(P(tmp) / "prd.md", "| (minor) | CH-002 | 2026-12-06 | the total counts refunds; pending | FR-006 |")


_NAMED: dict[str, Callable[[Path], None]] = {
    "BN": BN, "B0": B0, "BCS": BCS, "BX": BX, "BD": BD, "BK": BK, "BG": BG, "BA": BA, "B2": B2, "BC2": BC2,
    "NQ1": NQ1, "NQ2": NQ2, "NLV": NLV,
}

Step = Union[str, Callable[[Path], None]]


def do_step(tmp: Path, step: Step) -> None:
    if callable(step):
        step(tmp)
    elif step in _NAMED:
        _NAMED[step](tmp)
    elif step.startswith("BP:"):
        BP(tmp, step[3:])
    else:
        brief_edit(tmp, step)


# -- a case's own setup steps written in words --

def write_key_to(key: str, rel: str) -> Callable[[Path], None]:
    """`write files.<key> to <tmp>/<rel>`."""
    def step(tmp: Path) -> None:
        write_text(tmp / rel, files(key))
    step.__name__ = f"write_{key}"
    return step


def write_line_to(rel: str, line: str) -> Callable[[Path], None]:
    """`write <tmp>/<rel> as the one line <line>`."""
    def step(tmp: Path) -> None:
        write_text(tmp / rel, line)
    step.__name__ = f"write_{rel}"
    return step


def append_line_to(rel: str, line: str) -> Callable[[Path], None]:
    """`append the line <line> to <tmp>/<rel>`."""
    def step(tmp: Path) -> None:
        append_line(tmp / rel, line)
    step.__name__ = f"append_{rel}"
    return step


@pytest.fixture
def case_tmp(request, tmp_path, monkeypatch) -> Path:
    """<tmp>: the test's tmp_path resolved, with plugins.json written and the case's setup steps run in order."""
    tmp = tmp_path.resolve()
    write_text(tmp / "plugins.json", '{"plugins": {}}')
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", "/dev/null")
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("PRD_PLUGINS_FILE", str(tmp / "plugins.json"))
    for step in getattr(request, "param", ()):
        do_step(tmp, step)
    return tmp


def given(*steps: Step):
    """Mark a test with its case's `setup:` list; the `case_tmp` fixture runs the steps."""
    return pytest.mark.parametrize("case_tmp", [steps], indirect=True, ids=["setup"])


# -- assertions (testing.md, Assertions, and the briefs paragraph) --

def expected_lines(lines: Iterable[str]) -> list[str]:
    """Expected stdout lines, tokens replaced, a leading `R:` or `C:` written as the brief's path."""
    out = []
    for line in lines:
        line = tok(line)
        if line.startswith("R:"):
            line = R + line[1:]
        elif line.startswith("C:"):
            line = C + line[1:]
        out.append(line)
    return out


def expected_stdout(text: str) -> bytes:
    """An expected `stdout`, the whole words R and C written as the brief paths."""
    text = re.sub(r"\bR\b", R, tok(text))
    text = re.sub(r"\bC\b", C, text)
    return text.encode("utf-8")


def assert_lines(res: Result, exit_code: int, lines: list[str]) -> None:
    """exit, stderr "" and stdout_exact_lines."""
    assert res.exit == exit_code, f"exit {res.exit}, expected {exit_code}\nstdout:\n{res.stdout}\nstderr:\n{res.stderr}"
    assert res.err == b"", f"stderr is not empty:\n{res.stderr}"
    assert res.stdout.splitlines() == expected_lines(lines), f"stdout:\n{res.stdout}"


def assert_refused(res: Result, exit_code: int, stderr: str) -> None:
    """exit, stdout "" and the whole stderr."""
    assert res.exit == exit_code, f"exit {res.exit}, expected {exit_code}\nstdout:\n{res.stdout}\nstderr:\n{res.stderr}"
    assert res.out == b"", f"stdout is not empty:\n{res.stdout}"
    assert res.err == stderr.encode("utf-8"), f"stderr:\n{res.stderr}"


def one_json(res: Result) -> dict:
    """The whole stdout must be one line ending in a newline; that line parsed as one JSON object."""
    out = res.stdout
    assert out.endswith("\n") and len(out.splitlines()) == 1, f"stdout is not one line:\n{out}\nstderr:\n{res.stderr}"
    doc = json.loads(out)
    assert isinstance(doc, dict), f"stdout is not a JSON object:\n{out}"
    return doc


def json_at(doc, path: str):
    """The value at a `.`-joined path of object keys and list indexes (`""` is the document itself)."""
    value = doc
    if path == "":
        return value
    for part in path.split("."):
        value = value[int(part)] if isinstance(value, list) else value[part]
    return value


def assert_json_at(doc, expected: dict) -> None:
    for path, value in expected.items():
        assert json_at(doc, path) == value, f"{path}: {json_at(doc, path)!r} != {value!r}"


def assert_keys_at(doc, expected: dict) -> None:
    for path, keys in expected.items():
        assert list(json_at(doc, path).keys()) == keys, f"{path}: keys {list(json_at(doc, path).keys())}"


def snapshot(root: Path) -> dict[str, bytes]:
    """Every file under root (its .git folder included), by its path from root, with its bytes."""
    found: dict[str, bytes] = {}
    for folder, dirs, names in os.walk(root):
        for name in dirs + names:
            path = Path(folder) / name
            rel = str(path.relative_to(root))
            if path.is_symlink():
                found[rel] = b"symlink:" + os.readlink(path).encode("utf-8")
            elif path.is_file():
                found[rel] = path.read_bytes()
    return found


def tree_state(root: Path) -> dict[str, object]:
    """"No file under <tmp> changes": every path under root, .git/ included, a folder by its presence, a file by its
    bytes and a symbolic link by its target."""
    found: dict[str, object] = {}
    for folder, dirs, names in os.walk(root):
        for name in dirs + names:
            path = Path(folder) / name
            rel = str(path.relative_to(root))
            if path.is_symlink():
                found[rel] = ("link", os.readlink(path))
            elif path.is_dir():
                found[rel] = ("folder",)
            elif path.is_file():
                found[rel] = ("file", path.read_bytes())
            else:
                found[rel] = ("other",)
    return found


def file_lines(path: Path) -> list[str]:
    """A file's lines, str.splitlines() of its UTF-8 text."""
    return path.read_bytes().decode("utf-8").splitlines()


# -- the page --

def page_raw(path: Path) -> str:
    return path.read_bytes().decode("utf-8")


def page_text(path: Path) -> str:
    """The page read as UTF-8, after html.unescape."""
    return html.unescape(page_raw(path))


def _found(text: str, item: str, start: int = 0):
    """(start, end) of a substring, or of a `re:` pattern's match, at or after `start`; None when absent."""
    if item.startswith("re:"):
        m = re.compile(item[3:]).search(text, start)
        return (m.start(), m.end()) if m else None
    i = text.find(item, start)
    return (i, i + len(item)) if i >= 0 else None


def assert_holds(text: str, items: list[str]) -> None:
    for item in items:
        assert _found(text, tok(item)) is not None, f"the page lacks {item!r}"


def assert_lacks(text: str, items: list[str]) -> None:
    for item in items:
        assert _found(text, tok(item)) is None, f"the page holds {item!r}"


def assert_holds_in_order(text: str, items: list[str]) -> None:
    pos = 0
    for item in items:
        hit = _found(text, tok(item), pos)
        assert hit is not None, f"the page lacks {item!r} after position {pos}"
        pos = hit[1]


_VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}


class Node:
    def __init__(self, tag: str, parent: "Node | None"):
        self.tag = tag
        self.parent = parent
        self.children: list = []  # Node or str


class _Tree(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.root = Node("#document", None)
        self.cur = self.root
        self.events: list[tuple[str, object]] = []  # ("start" | "end", Node) or ("data", str), in document order

    def _open(self, tag: str) -> Node:
        node = Node(tag, self.cur)
        self.cur.children.append(node)
        self.events.append(("start", node))
        return node

    def handle_starttag(self, tag, attrs):
        node = self._open(tag)
        if tag in _VOID:
            self.events.append(("end", node))
        else:
            self.cur = node

    def handle_startendtag(self, tag, attrs):
        node = self._open(tag)
        self.events.append(("end", node))

    def handle_endtag(self, tag):
        n = self.cur
        while n is not self.root and n.tag != tag:
            n = n.parent
        if n is self.root:
            return
        m = self.cur
        while True:
            self.events.append(("end", m))
            if m is n:
                break
            m = m.parent
        self.cur = n.parent

    def handle_data(self, data):
        self.cur.children.append(data)
        self.events.append(("data", data))


class Page:
    """A page parsed into elements, for the statements that name an element's text."""

    def __init__(self, raw: str):
        tree = _Tree()
        tree.feed(raw)
        tree.close()
        self.root, self.events = tree.root, tree.events

    def nodes(self, tag: str | None = None) -> list[Node]:
        return [e[1] for e in self.events if e[0] == "start" and (tag is None or e[1].tag == tag)]

    def index(self, kind: str, node: Node) -> int:
        for i, (k, v) in enumerate(self.events):
            if k == kind and v is node:
                return i
        raise AssertionError(f"the page has no {kind} tag for <{node.tag}>")


def text_of(node: Node) -> str:
    """An element's text: its character data and that of every element inside it, in document order, entities
    decoded, every run of white space collapsed to one space and the ends stripped."""
    parts: list[str] = []

    def walk(n: Node) -> None:
        for child in n.children:
            if isinstance(child, str):
                parts.append(child)
            else:
                walk(child)

    walk(node)
    return " ".join("".join(parts).split())


def page_words(page: Page) -> str:
    """The whole page's text, as text_of gives it for the document."""
    return text_of(page.root)


def last_list_items(page: Page) -> list[str]:
    """The texts of the own `li` children of the page's last list: the `ol` or `ul` whose start tag comes last."""
    lists = [n for n in page.nodes() if n.tag in ("ol", "ul")]
    assert lists, "the page holds no list"
    return [text_of(c) for c in lists[-1].children if isinstance(c, Node) and c.tag == "li"]
