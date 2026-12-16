"""Shared helpers for the publish cases (test-cases/publish.yaml, testing.md's publish paragraph).

Every name here follows the case file's header: PUBLISH, LAUNCH, P, <P>, RENDER, PAGE, HEAD, OV, BU, TE,
BODY, NOTE, SRC4, Y600, Y601, SVG and CHECK, and the steps S0, COPY, G0, G, ERR2, ERR3, LINKS, PARTS and
FENCES. Nothing is imported from another area's support file.
"""

from __future__ import annotations

import datetime
import os
import re
import shlex
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

import pytest
import yaml

REPO = Path(__file__).resolve().parents[3]
FIXTURES = REPO / "docs" / "prd" / "prd-toolkit" / "contracts" / "fixtures"
SCRIPTS = REPO / "prd-toolkit" / "scripts"
SCRIPT = SCRIPTS / "prd_publish.py"
LAUNCHER = SCRIPTS / "prd"

P_REL = "docs/prd/orders"

NOTE = ("prd_publish: diagram at prd.md:45 shown as source: the renderer cannot load: "
        "No module named 'mermaidx'\n")
SRC4 = ("flowchart LR\n  Importer --&gt; DB[(PostgreSQL)]\n  Importer --&gt; Geocoder\n"
        "  API --&gt; DB\n")
Y600 = "y" * 600
Y601 = "y" * 601

_DROP = ("PYTHONIOENCODING", "PYTHONPATH", "PYTHONHOME", "PRD_LINT_CI", "PRD_HELP_DIR", "PRD_IDS_IDENTITY")
# testing.md's publish paragraph: every run, every step's command and the test's own git commands also drop these
# and read no git configuration of the runner's.
_GIT_DROP = ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR")
_GIT_ADD = {"GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_NOSYSTEM": "1"}


class SetupError(Exception):
    """A step that could not be done: raised inside a fixture, so pytest reports an error."""


class KnownFailure(Exception):
    """The harness's expected-failure exception: raised only when a case's symptom is seen."""


# ---------------------------------------------------------------- environment and runs

def sub_env(extra: dict | None = None) -> dict:
    env = {k: v for k, v in os.environ.items() if k not in _DROP and k not in _GIT_DROP}
    env.update(_GIT_ADD)
    if extra:
        env.update(extra)
    return env


def in_process_env(monkeypatch, extra: dict | None = None) -> None:
    for k in _DROP:
        monkeypatch.delenv(k, raising=False)
    for k, v in (extra or {}).items():
        monkeypatch.setenv(k, v)


@dataclass
class Run:
    code: int
    out: bytes
    err: bytes

    @property
    def out_text(self) -> str:
        return self.out.decode("utf-8")

    @property
    def err_text(self) -> str:
        return self.err.decode("utf-8")


def argv_of(tmp: Path, cmd: str) -> list[str]:
    if cmd.startswith("RENDER"):
        cmd = "PUBLISH render P --out <tmp>/page.html" + cmd[len("RENDER"):]
    words = shlex.split(cmd)
    argv: list[str] = []
    for w in words:
        if w == "PUBLISH":
            argv += [sys.executable, str(SCRIPT)]
            continue
        if w == "LAUNCH":
            argv += [str(LAUNCHER), "publish"]
            continue
        if w == "P":
            w = P_REL
        elif w.startswith("P/"):
            w = P_REL + w[1:]
        w = w.replace("<P>", str(tmp / P_REL)).replace("<tmp>", str(tmp))
        argv.append(w)
    return argv


# testing.md's publish paragraph: a LAUNCH run's environment is also without these, as the launcher cases' runs are.
_LAUNCH_DROP = ("UV_PYTHON", "VIRTUAL_ENV", "CONDA_PREFIX")


def run_env(cmd: str, extra: dict | None = None) -> dict:
    env = sub_env()
    if "LAUNCH" in shlex.split(cmd):
        for k in _LAUNCH_DROP:
            env.pop(k, None)
    if extra:
        env.update(extra)
    return env


def run(tmp: Path, cmd: str, env: dict | None = None) -> Run:
    p = subprocess.run(argv_of(tmp, cmd), cwd=tmp, env=run_env(cmd, env), input=b"", capture_output=True)
    return Run(p.returncode, p.stdout, p.stderr)


def sub(tmp: Path, text: str) -> str:
    """Put <tmp> and <P> in an expected value."""
    return text.replace("<P>", str(tmp / P_REL)).replace("<tmp>", str(tmp))


# ---------------------------------------------------------------- assertions on a run

def assert_exit(r: Run, code: int) -> None:
    assert r.code == code, f"exit {r.code}, expected {code}; stderr: {r.err!r}"


def assert_stdout(r: Run, text: str) -> None:
    assert r.out == text.encode("utf-8"), f"stdout {r.out!r}, expected {text!r}"


def assert_stderr(r: Run, text: str) -> None:
    assert r.err == text.encode("utf-8"), f"stderr {r.err!r}, expected {text!r}"


def assert_stderr_contains(r: Run, items) -> None:
    if isinstance(items, str):
        items = [items]
    for it in items:
        assert it in r.err_text, f"stderr lacks {it!r}: {r.err!r}"


def assert_stderr_first_line_starts(r: Run, text: str) -> None:
    lines = r.err_text.splitlines()
    assert lines, f"stderr is empty; expected a first line starting {text!r}"
    assert lines[0].startswith(text), f"first stderr line {lines[0]!r} does not start {text!r}"


def assert_stderr_single_line_starts(r: Run, text: str) -> None:
    lines = r.err_text.splitlines()
    assert len(lines) == 1, f"stderr holds {len(lines)} lines, expected 1: {r.err!r}"
    assert lines[0].startswith(text), f"stderr line {lines[0]!r} does not start {text!r}"


def assert_stderr_last_line(r: Run, text: str) -> None:
    lines = r.err_text.splitlines()
    assert lines, "stderr is empty"
    assert lines[-1] == text, f"last stderr line {lines[-1]!r}, expected {text!r}"


def assert_stdout_first_line(r: Run, text: str) -> None:
    lines = r.out_text.splitlines()
    assert lines, "stdout is empty"
    assert lines[0] == text, f"first stdout line {lines[0]!r}, expected {text!r}"


def assert_stdout_contains(r: Run, items) -> None:
    if isinstance(items, str):
        items = [items]
    for it in items:
        assert it in r.out_text, f"stdout lacks {it!r}: {r.out!r}"


# ---------------------------------------------------------------- page parts

def page(path: Path) -> str:
    return path.read_bytes().decode("utf-8")


def between(text: str, start: str, end: str, what: str) -> str:
    i = text.find(start)
    assert i >= 0, f"{what}: no {start!r} in the page"
    j = text.find(end, i + len(start))
    assert j >= 0, f"{what}: no {end!r} after {start!r}"
    return text[i + len(start):j]


def HEAD(text: str) -> str:
    return between(text, "<header>\n", "\n</header>", "HEAD")


def OV(text: str) -> str:
    return between(text, '<section class="panel" id="overview">\n', "\n</section>", "OV")


def BU(text: str) -> str:
    return between(text, '<section class="panel" id="business">\n', "\n</section>", "BU")


def TE(text: str) -> str:
    return between(text, '<section class="panel" id="technical">\n', "\n</section>", "TE")


def BODY(text: str) -> str:
    i = text.find("</style>")
    assert i >= 0, "BODY: no </style> in the page"
    return text[i + len("</style>"):]


def before_style_end(text: str) -> str:
    i = text.find("</style>")
    assert i >= 0, "no </style> in the page"
    return text[:i]


def holds(text: str, item: str, what: str = "text") -> None:
    assert item in text, f"{what} lacks {item!r}"


def holds_not(text: str, item: str, what: str = "text") -> None:
    assert item not in text, f"{what} holds {item!r}"


def holds_in_order(text: str, items, what: str = "text") -> None:
    pos = 0
    for it in items:
        i = text.find(it, pos)
        assert i >= 0, f"{what}: {it!r} not found after position {pos}"
        pos = i + len(it)


def t470_effects(text: str) -> None:
    """The three effects of T-470.1, on a page's text."""
    for bad in ("<script", "<link", "<img", "<iframe", "<object", "<embed", " src="):
        holds_not(text, bad, "PAGE")
    holds_not(before_style_end(text), "url(", "PAGE before its first </style>")
    for value in re.findall(r'href="([^"]*)"', text):
        assert value.startswith(("#", "http://", "https://", "mailto:")), f"href value {value!r}"


# ---------------------------------------------------------------- files

def snapshot(root: Path) -> dict:
    """Every path under root: a folder maps to None, a file to its bytes."""
    out = {}
    for p in sorted(root.rglob("*")):
        rel = p.relative_to(root).as_posix()
        out[rel] = None if p.is_dir() else p.read_bytes()
    return out


def today_window(before: datetime.date, after: datetime.date) -> set[str]:
    return {before.isoformat(), after.isoformat()}


# ---------------------------------------------------------------- steps

def _P(tmp: Path) -> Path:
    return tmp / P_REL


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("utf-8"))


def append(path: Path, text: str) -> None:
    if not path.is_file():
        raise SetupError(f"append: {path} is not a file")
    path.write_bytes(path.read_bytes() + text.encode("utf-8"))


def replace_once(path: Path, old: str, new: str) -> None:
    if not path.is_file():
        raise SetupError(f"replace: {path} is not a file")
    text = path.read_bytes().decode("utf-8")
    n = text.count(old)
    if n != 1:
        raise SetupError(f"replace: {old!r} found {n} times in {path}, expected once")
    path.write_bytes(text.replace(old, new).encode("utf-8"))


def git(cwd: Path, *args: str) -> str:
    p = subprocess.run(["git", *args], cwd=cwd, env=sub_env(), input=b"", capture_output=True)
    if p.returncode != 0:
        raise SetupError(f"git {' '.join(args)} in {cwd} exited {p.returncode}: {p.stderr!r}")
    return p.stdout.decode("utf-8")


def S0(tmp: Path) -> None:
    data = yaml.safe_load((FIXTURES / "lint-cli" / "orders.yaml").read_bytes().decode("utf-8"))
    for key, text in data.items():
        write(_P(tmp) / key, text)


def COPY(name: str):
    def step(tmp: Path) -> None:
        shutil.copytree(_P(tmp), tmp / name / P_REL)
    return step


def G0(rel: str = ""):
    def step(tmp: Path) -> None:
        d = tmp / rel if rel else tmp
        d.mkdir(parents=True, exist_ok=True)
        git(d, "init", "-q")
    return step


def G(tmp: Path) -> None:
    G0()(tmp)
    git(tmp, "add", "-A")
    git(tmp, "-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-q", "-m", "x")


ERR2_TEXT = "\n### E-002 Lookup is slow\nDetected: 2026-11-01, manual\nClassification: unclassified\nResolution: open\n"
ERR3_TEXT = "\n### E-003 Import is slow\nDetected: 2026-11-01, manual\nClassification: unclassified\nResolution: open\n"


def ERR2(rel: str):
    """rel is the PRD folder from <tmp> (<P> is P_REL)."""
    def step(tmp: Path) -> None:
        append(tmp / rel / "errors.md", ERR2_TEXT)
    return step


def ERR3(rel: str):
    def step(tmp: Path) -> None:
        append(tmp / rel / "errors.md", ERR3_TEXT)
    return step


LINKS_LINES = [
    "# Links", "", "## Upstreams", "", "| Upstream | Location | Version | Commit | Needs |",
    "|---|---|---|---|---|", "| greet | `../greet` |  |  | verified |", "", "## Consumers", "",
    "| Consumer | Location |", "|---|---|", "| dashboards | `git@example.com:org/bi.git#docs/prd/dashboards` |",
]


def LINKS(rel: str):
    def step(tmp: Path) -> None:
        write(tmp / rel / "links.md", "\n".join(LINKS_LINES) + "\n")
    return step


def PARTS(rel: str):
    def step(tmp: Path) -> None:
        replace_once(tmp / rel / "prd.md", "Personas: a sales rep",
                     "Principles:\n\n- **Plain.** Say it once.\n\nGetting started:\n\n1. Install the service.\n\n"
                     "Personas: a sales rep")
    return step


def FENCES(tmp: Path) -> None:
    replace_once(_P(tmp) / "prd.md", "Personas: a sales rep",
                 "```mermaid\nflowchart LR\n  A --> (((\n```\n\n```mermaid\nflowchart TB\n"
                 "  X[\"href='#\"] --> A\n  A --> B[\"it's\"]\n  click A \"https://evil.example/\"\n```\n\n"
                 "Personas: a sales rep")


def REPLACE(rel_file: str, old: str, new: str):
    """In <tmp>/<rel_file>, replace old with new, which must be found exactly once."""
    def step(tmp: Path) -> None:
        replace_once(tmp / rel_file, old, new)
    return step


def WRITE(rel_file: str, text: str):
    def step(tmp: Path) -> None:
        write(tmp / rel_file, text)
    return step


# ---------------------------------------------------------------- SVG and CHECK

def SVG(x: str) -> str:
    """The case file's SVG(x)."""
    return ('<svg id="diagram-1" xmlns="http://www.w3.org/2000/svg"><style>#diagram-1 .edge{stroke:#333;'
            'filter:url(#diagram-1-shadow)}</style><defs><filter id="diagram-1-shadow"></filter>'
            '<marker id="diagram-1-arrow"></marker></defs><path marker-end="url(#diagram-1-arrow)"></path>'
            '<use href="#diagram-1-arrow"></use><text>A &amp; B</text>' + x + "</svg>")


def load_check_svg(monkeypatch):
    """CHECK's function: prdlint.diagrams.check_svg, imported with <repo>/prd-toolkit/scripts on sys.path, in the
    In-process calls' environment. A prdlint module already imported from elsewhere is set aside first (and put back
    by monkeypatch), so the import reads the plugin's scripts."""
    in_process_env(monkeypatch)
    for name in [n for n in sys.modules if n == "prdlint" or n.startswith("prdlint.")]:
        monkeypatch.delitem(sys.modules, name)
    monkeypatch.syspath_prepend(str(SCRIPTS))
    import importlib
    diagrams = importlib.import_module("prdlint.diagrams")
    where = Path(diagrams.__file__).resolve()
    if SCRIPTS.resolve() not in where.parents:
        raise SetupError(f"prdlint.diagrams was imported from {where}, not from {SCRIPTS}")
    return diagrams.check_svg


# ---------------------------------------------------------------- the fixtures

@dataclass
class Setup:
    steps: tuple
    publish: bool = True  # the case runs PUBLISH, so the renderer must be absent from this interpreter


def steps(*steps, publish: bool = True):
    return pytest.mark.parametrize("built", [Setup(tuple(steps), publish)], indirect=True, ids=["case"])


@pytest.fixture
def tmp(tmp_path):
    t = tmp_path.resolve()
    p = subprocess.run(["git", "-C", str(t), "rev-parse", "--git-dir"], env=sub_env(), input=b"",
                       capture_output=True)
    if p.returncode == 0:
        raise SetupError(f"{t} lies in a git checkout")
    return t


@pytest.fixture
def built(request, tmp):
    spec = getattr(request, "param", Setup(()))
    if spec.publish:
        p = subprocess.run([sys.executable, "-c", "import mermaidx"], env=sub_env(), input=b"",
                           capture_output=True)
        if p.returncode == 0:
            raise SetupError("the test's interpreter can import mermaidx")
    for step in spec.steps:
        cleanup = step(tmp)
        if callable(cleanup):
            request.addfinalizer(cleanup)
    return tmp
