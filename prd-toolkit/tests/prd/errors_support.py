"""Shared helper of the errors characterization tests (testing.md, Setup steps: the errors cases paragraph).

Everything here comes from docs/prd/prd-toolkit/testing.md and the header of
docs/prd/prd-toolkit/test-cases/errors.yaml: the scratch repository the steps build in the test's tmp_path
(resolved), the Subprocess environment minus the git variables and PRD_PLUGINS_FILE, plus
GIT_CONFIG_GLOBAL=/dev/null and GIT_CONFIG_NOSYSTEM=1 set in the test's own process, the way a run's text becomes
an argument list, the steps X0 to XR, an entry's lines, and the way a case's `symptom:` is read.

A step that cannot be applied (a command that exits other than 0, a line it changes that is not there) raises
SetupError inside the `scratch` fixture, so the test ends as an error, not a failure. A run that shows its case's
symptom raises KnownFailure, the one exception a known-failing test's strict xfail marker accepts.
"""
from __future__ import annotations

import datetime
import os
import shlex
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

import pytest
import yaml

import status_next_support as sn

REPO = Path(__file__).resolve().parents[3]  # tests/prd/<file> -> tests -> prd-toolkit -> the repository root
ERROR = REPO / "prd-toolkit" / "scripts" / "prd_error.py"
HELP = REPO / "prd-toolkit" / "scripts" / "prd_help.py"
FIXTURES = REPO / "docs" / "prd" / "prd-toolkit" / "contracts" / "fixtures" / "status-next"
ORDERS_REL = Path("docs") / "prd" / "orders"

# A citation of another PRD's T-id is built from parts (testing.md, Layout), never written whole.
AT_PRD = "@" + "prd"

# testing.md, Subprocess environment, and the errors cases paragraph: the variables a run never inherits.
_DROPPED_ENV = (
    "PYTHONIOENCODING", "PYTHONPATH", "PYTHONHOME", "PRD_LINT_CI", "PRD_HELP_DIR", "PRD_IDS_IDENTITY",
    "GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR", "PRD_PLUGINS_FILE",
)
RUN_TIMEOUT = 300  # seconds; a harness choice, so a hung script ends the test


class SetupError(Exception):
    """A step could not be applied: the test ends as an error, not a failure."""


class KnownFailure(Exception):
    """A run showed its case's `symptom:`: the known failure of the entry the case names."""


@dataclass
class Result:
    exit: int
    stdout: bytes
    stderr: bytes
    days: set = field(default_factory=set)  # <today>: the dates just before and just after the run

    @property
    def out(self) -> str:
        return self.stdout.decode("utf-8")

    @property
    def err(self) -> str:
        return self.stderr.decode("utf-8")


def subprocess_env(extra: dict | None = None) -> dict[str, str]:
    env = dict(os.environ)
    for name in _DROPPED_ENV:
        env.pop(name, None)
    if extra:
        env.update({k: str(v) for k, v in extra.items()})
    return env


def orders(tmp: Path) -> Path:
    """ORDERS, the PRD folder step N0 writes."""
    return tmp / ORDERS_REL


def at(tmp: Path, spec: str) -> Path:
    """A path of a step or an expected value: inside ORDERS unless it starts with <tmp>."""
    if spec.startswith("<tmp>/"):
        return tmp / spec[len("<tmp>/"):]
    return orders(tmp) / spec


def errors_md(tmp: Path) -> Path:
    return orders(tmp) / "errors.md"


def words(tmp: Path, text: str) -> list[str]:
    """A run's text as its argument list (errors.yaml header)."""
    text = text.replace("ERROR", str(ERROR)).replace("<tmp>", str(tmp))
    argv = shlex.split(text)
    if argv and argv[0] == "python":
        argv[0] = sys.executable
    return argv


def run(tmp: Path, text: str, env: dict | None = None, symptom: Callable[[Result], bool] | None = None) -> Result:
    """Run one of a case's runs from <tmp>, with no shell; stdout and stderr captured as bytes.

    When `symptom` holds on the run, KnownFailure is raised before any of the case's own assertions.
    """
    before = datetime.date.today().isoformat()
    proc = subprocess.run(words(tmp, text), cwd=tmp, env=subprocess_env(env), capture_output=True,
                          stdin=subprocess.DEVNULL, timeout=RUN_TIMEOUT)
    after = datetime.date.today().isoformat()
    result = Result(proc.returncode, proc.stdout, proc.stderr, {before, after})
    if symptom is not None and symptom(result):
        raise KnownFailure(f"exit {result.exit}; stdout {result.stdout!r}; stderr {result.stderr!r}")
    return result


def expect(result: Result, exit: int, stdout: str | None = None, stderr: str | None = None) -> None:
    """`exit`, and `stdout` and `stderr` compared byte for byte with the text encoded as UTF-8."""
    detail = f"exit {result.exit}\nstdout {result.stdout!r}\nstderr {result.stderr!r}"
    assert result.exit == exit, detail
    if stdout is not None:
        assert result.stdout == stdout.encode("utf-8"), detail
    if stderr is not None:
        assert result.stderr == stderr.encode("utf-8"), detail


def snapshot(path: Path) -> bytes | None:
    """The file's bytes, or None when it does not exist ("errors.md is unchanged")."""
    return path.read_bytes() if path.exists() else None


# -- symptoms (testing.md, the errors cases paragraph) --

def symptom_line_on_stderr(line: str, exit: int) -> Callable[[Result], bool]:
    """`<line>` on stderr (one whole stderr line equals it) and exit <exit>."""
    return lambda r: r.exit == exit and line in r.stderr.decode("utf-8", "replace").splitlines()


def symptom_stderr_is(text: str) -> Callable[[Result], bool]:
    """stderr is exactly that one line and a newline."""
    return lambda r: r.stderr == (text + "\n").encode("utf-8")


def symptom_stderr_starts(text: str) -> Callable[[Result], bool]:
    return lambda r: r.stderr.startswith(text.encode("utf-8"))


def symptom_stdout_is(text: str, exit: int) -> Callable[[Result], bool]:
    return lambda r: r.exit == exit and r.stdout == (text + "\n").encode("utf-8")


def symptom_lines_on_stdout(lines: list[str], exit: int) -> Callable[[Result], bool]:
    """Each `<line>` on stdout (one whole stdout line equals it) and exit <exit>."""
    def holds(r: Result) -> bool:
        out = r.stdout.decode("utf-8", "replace").splitlines()
        return r.exit == exit and all(line in out for line in lines)
    return holds


# -- an entry's lines, NEW_ENTRY and <today> --

def entry_lines(text: str, eid: str) -> list[str]:
    """From the `### <E-id> ` heading line up to, not including, the next line that starts with `### `."""
    lines = text.splitlines()
    starts = [i for i, line in enumerate(lines) if line.startswith(f"### {eid} ")]
    assert starts, f"errors.md holds no entry {eid}:\n{text}"
    i = starts[0]
    j = i + 1
    while j < len(lines) and not lines[j].startswith("### "):
        j += 1
    return lines[i:j]


def line_after(lines: list[str], line: str) -> str:
    assert line in lines, f"no line {line!r} in {lines}"
    i = lines.index(line)
    assert i + 1 < len(lines), f"no line after {line!r} in {lines}"
    return lines[i + 1]


def lines_after(lines: list[str], line: str, n: int) -> list[str]:
    assert line in lines, f"no line {line!r} in {lines}"
    i = lines.index(line)
    return lines[i + 1:i + 1 + n]


def new_entry(n: int, title: str, today: str) -> list[str]:
    """NEW_ENTRY(<n>, <title>) of the errors.yaml header."""
    return [f"### E-00{n} {title}", f"Detected: {today}, a reader", "Classification: unclassified",
            "Diagnosis: -", "Resolution: -", "Recurrence of: -"]


def one_of(actual, days: set, build: Callable[[str], object]) -> None:
    """`actual` equals what `build` gives for one of the run's <today> dates."""
    options = [build(day) for day in sorted(days)]
    assert actual in options, f"got:\n{actual!r}\nexpected one of:\n" + "\n".join(repr(o) for o in options)


# -- fixtures --

def fixture_text(name: str, key: str) -> str:
    """The text at `key` of fixture status-next/<name>."""
    return yaml.safe_load((FIXTURES / f"{name}.yaml").read_text(encoding="utf-8"))[key]


def files(key: str) -> str:
    """`files.<key>`: the text at that key of fixture status-next/files."""
    return fixture_text("files", key)


# -- steps (errors.yaml header) --

def _write_lines(path: Path, lines: list[str]) -> None:
    """Every line a step writes ends in a newline."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes("".join(line + "\n" for line in lines).encode("utf-8"))


def _cmd(tmp: Path, argv: list[str]) -> str:
    proc = subprocess.run(argv, cwd=tmp, env=subprocess_env(), capture_output=True, stdin=subprocess.DEVNULL,
                          timeout=RUN_TIMEOUT)
    if proc.returncode != 0:
        raise SetupError(f"{argv} exited {proc.returncode}: {proc.stderr.decode('utf-8', 'replace')}")
    return proc.stdout.decode("utf-8")


def git(tmp: Path, *args: str) -> str:
    """A git command of a step, or the test's own, with <tmp> as the working directory; must exit 0."""
    return _cmd(tmp, ["git", *args])


def rev(tmp: Path, name: str) -> str:
    return git(tmp, "rev-parse", name).strip()


def expand(tmp: Path, text: str) -> str:
    """Replace <start7> by the first 7 hex digits of `git rev-parse start`."""
    if "<start7>" in text:
        text = text.replace("<start7>", rev(tmp, "start")[:7])
    return text


XM_LINES = [
    "# Error ledger",
    "",
    "### E-001 The importer stops at row 1000",
    "Detected: 2026-11-03, a run on the October file",
    "Classification: code bug",
    "Touches: FR-003",
    "Resolution: -",
    "Recurrence of: -",
    "",
    "### E-002 A monthly report printed no total",
    "Detected: 2026-11-05, a reader of the October report",
    "Classification: unclassified",
    "Touches: FR-006",
    "Resolution: -",
    "Recurrence of: -",
    "",
    "### E-003 An import printed no count",
    "Detected: 2026-11-06, a run on the November file",
    "Classification: code bug",
    'Confirmed: 2026-11-07, "Yes."',
    "Touches: FR-004",
    "Resolution: not a defect: the file was empty",
    "Recurrence of: -",
    "",
    "### E-004 The staging deploy timed out",
    "Detected: 2026-11-08, a deploy to staging",
    "Classification: environment",
    'Confirmed: 2026-11-09, "Yes, the runner."',
    "Touches: -",
    "Resolution: -",
    "Recurrence of: -",
]
assert len(XM_LINES) == 31

XL_LINES = [
    "# Error ledger", "", "### E-001 The importer stops at row 1000",
    "Detected: 2026-11-03, a run on the October file", "Classification: code bug", "Touches: FR-003",
    "Diagnosis: the importer prints <name> on stderr", "Resolution: -", "Recurrence of: -",
]

XVA_LINES = [
    "# Error ledger", "", "### E-001 The production deploy stopped",
    "Detected: 2026-11-11, a deploy to production", "Classification: environment",
    'Confirmed: 2026-11-12, "Yes, the runner."', "Touches: -", "Resolution: -", "Recurrence of: -",
]


def xm_text() -> str:
    """The text step XM writes."""
    return "".join(line + "\n" for line in XM_LINES)


def X0(tmp: Path) -> None:
    sn.N0(tmp)
    git(tmp, "config", "user.name", "Sample")
    git(tmp, "config", "user.email", "sample@example.com")
    git(tmp, "config", "commit.gpgsign", "false")
    git(tmp, "config", "core.hooksPath", "/dev/null")


def XM(tmp: Path) -> None:
    _write_lines(errors_md(tmp), XM_LINES)


def XT(tmp: Path) -> None:
    _write_lines(errors_md(tmp), [
        "# Error ledger", "", "### E-001 The importer stops at row 1000",
        "Detected: 2026-11-03, a run on the October file", "Classification: unclassified", "Diagnosis: -",
        "Resolution: -", "Recurrence of: -", "", "### E-003 An import printed no count",
        "Detected: 2026-11-06, a run on the November file", "Classification: unclassified", "Diagnosis: -",
        "Resolution: -", "Recurrence of: -",
    ])


def placeholder_line() -> str:
    """Line 3 of the text at key `docs/prd/orders/errors.md` of fixture status-next/base."""
    lines = fixture_text("base", "docs/prd/orders/errors.md").splitlines()
    if len(lines) < 3:
        raise SetupError("the base errors.md has no line 3")
    return lines[2]


def XQ(tmp: Path) -> None:
    _write_lines(errors_md(tmp), ["# Error ledger", "", placeholder_line(), "", "Notes kept below the ledger."])


def XL(tmp: Path) -> None:
    _write_lines(errors_md(tmp), XL_LINES)


def XU(tmp: Path) -> None:
    _write_lines(errors_md(tmp), [
        "# Error ledger", "", "### E-001 Le total du café manque", "Detected: 2026-11-05, un lecteur",
        "Classification: unclassified", "Resolution: -", "Recurrence of: -",
    ])


def XVA(tmp: Path) -> None:
    _write_lines(errors_md(tmp), XVA_LINES)


def XVB(tmp: Path) -> None:
    lines = list(XVA_LINES)
    lines[3] = "Detected: 2026-11-10, deploy run 20261110T090000Z-all failed"
    _write_lines(errors_md(tmp), lines)


def XVC(tmp: Path) -> None:
    lines = list(XVA_LINES)
    lines[3] = "Detected: 2026-11-09, deploy run 20261109T090000Z-all failed"
    _write_lines(errors_md(tmp), lines)


def commit_in(tmp: Path, *messages: str) -> None:
    """"commit `<m>`": `git add -A`, then `git commit -q` with one -m per message."""
    git(tmp, "add", "-A")
    args = ["commit", "-q"]
    for message in messages:
        args += ["-m", message]
    git(tmp, *args)


def XK(tmp: Path) -> None:
    commit_in(tmp, "base")
    git(tmp, "tag", "start")


def _step_run(tmp: Path, text: str) -> None:
    _cmd(tmp, words(tmp, text))


def XW(tmp: Path) -> None:
    _step_run(tmp, "python ERROR confirm docs/prd/orders E-001 --reply 'Yes.'")
    commit_in(tmp, "docs(prd): confirm E-001", "Refs: E-001")


def XN(tmp: Path) -> None:
    _step_run(tmp, "python ERROR new docs/prd/orders --title 'A report line is missing' --source 'a reader'")
    commit_in(tmp, "docs(prd): record the new entry")


def git_result(tmp: Path, *args: str, stdin: bytes = b"") -> tuple[int, str]:
    """A test's own git command, or one of a step that feeds it stdin: (exit code, stdout as text)."""
    proc = subprocess.run(["git", *args], cwd=tmp, env=subprocess_env(), capture_output=True, input=stdin,
                          timeout=RUN_TIMEOUT)
    return proc.returncode, proc.stdout.decode("utf-8")


def _git_in(tmp: Path, stdin: bytes, *args: str) -> str:
    code, out = git_result(tmp, *args, stdin=stdin)
    if code != 0:
        raise SetupError(f"git {' '.join(args)} exited {code}")
    return out.strip()


def XF(tmp: Path) -> None:
    """prd.md: the line `version: 1.0.0` becomes `version: 1.0.0` and `format: 2`; commit `base`; a new branch."""
    insert_after("prd.md", "version: 1.0.0", "format: 2")(tmp)
    commit_in(tmp, "base")
    git(tmp, "switch", "-q", "-c", "fix/one")


# <XI>: what `git rev-parse prd-ids` prints after step XI, by the scratch repository's root.
XI_COMMITS: dict[Path, str] = {}


def XI(tmp: Path) -> None:
    """The local branch prd-ids points at a parentless commit `seed` whose tree holds only `orders.ids`.

    Made with git hash-object -w, git mktree and git commit-tree, and pointed at by git update-ref: no file of
    <tmp> is written, and neither the index nor HEAD changes.
    """
    blob = _git_in(tmp, b"E-004 2026-12-01 seed\n", "hash-object", "-w", "--stdin")
    tree = _git_in(tmp, f"100644 blob {blob}\torders.ids\n".encode("utf-8"), "mktree")
    commit_sha = _git_in(tmp, b"", "commit-tree", tree, "-m", "seed")
    git(tmp, "update-ref", "refs/heads/prd-ids", commit_sha)
    XI_COMMITS[tmp] = rev(tmp, "prd-ids")


def XR(tmp: Path) -> None:
    """`git remote add origin <tmp>/missing.git`, a folder that does not exist."""
    if (tmp / "missing.git").exists():
        raise SetupError(f"{tmp / 'missing.git'} exists")
    git(tmp, "remote", "add", "origin", str(tmp / "missing.git"))


XC_HEADER = "| Version | Date | Change | IDs |"
XC_ROW_START = "| 1.0.0 | 2026-11-01 |"
XC_CH001_ROW = "| (minor) | CH-001 | 2026-11-02 | Cancel an order | FR-003 |"


def XC(tmp: Path) -> None:
    """prd.md becomes format 2, its section 14 table gains a Change no. column and the row of CH-001.

    `version: 1.0.0` gains the line `format: 2` after it; the header line gains `Change no.` second and the line
    after it becomes `|---|---|---|---|---|`; the row that starts `| 1.0.0 | 2026-11-01 |` gains the cell `-`
    second; and the CH-001 row is inserted after that row. No commit.
    """
    insert_after("prd.md", "version: 1.0.0", "format: 2")(tmp)
    path = orders(tmp) / "prd.md"
    lines = _lines_of(path)
    heads = [i for i, line in enumerate(lines) if line == XC_HEADER]
    if len(heads) != 1 or heads[0] + 1 >= len(lines):
        raise SetupError(f"{path}: expected one line {XC_HEADER!r} with a line after it, found {len(heads)}")
    lines[heads[0]] = "| Version | Change no. | Date | Change | IDs |"
    lines[heads[0] + 1] = "|---|---|---|---|---|"
    rows = [i for i, line in enumerate(lines) if line.startswith(XC_ROW_START)]
    if len(rows) != 1:
        raise SetupError(f"{path}: expected one line starting {XC_ROW_START!r}, found {len(rows)}")
    row = rows[0]
    lines[row] = "| 1.0.0 | - | 2026-11-01 |" + lines[row][len(XC_ROW_START):]
    lines.insert(row + 1, XC_CH001_ROW)
    _save(path, lines)


STEPS = {
    "N0": sn.N0, "NE1": sn.NE1, "NE2": sn.NE2, "NT2": sn.NT2, "NR1": sn.NR1, "NR3": sn.NR3,
    "X0": X0, "XM": XM, "XT": XT, "XQ": XQ, "XL": XL, "XU": XU, "XVA": XVA, "XVB": XVB, "XVC": XVC,
    "XK": XK, "XW": XW, "XN": XN, "XF": XF, "XI": XI, "XR": XR, "XC": XC,
}


# -- steps written out in full: factories that return a step --

def write_lines(spec: str, lines: list[str]) -> Callable[[Path], None]:
    """Write the file at `spec` with these lines, each ending in a newline."""
    return lambda tmp: _write_lines(at(tmp, spec), lines)


def write_text(spec: str, text: str) -> Callable[[Path], None]:
    def step(tmp: Path) -> None:
        path = at(tmp, spec)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text.encode("utf-8"))
    return step


def delete(spec: str) -> Callable[[Path], None]:
    def step(tmp: Path) -> None:
        path = at(tmp, spec)
        if not path.is_file():
            raise SetupError(f"{path} does not exist")
        path.unlink()
    return step


def mkdir(spec: str) -> Callable[[Path], None]:
    return lambda tmp: at(tmp, spec).mkdir(parents=True)


def _lines_of(path: Path) -> list[str]:
    if not path.is_file():
        raise SetupError(f"{path} does not exist")
    return path.read_text(encoding="utf-8").split("\n")


def _save(path: Path, lines: list[str]) -> None:
    path.write_bytes("\n".join(lines).encode("utf-8"))


def replace_line(spec: str, old: str, new: str) -> Callable[[Path], None]:
    """The one line equal to `old` becomes `new` (<start7> expanded)."""
    def step(tmp: Path) -> None:
        path = at(tmp, spec)
        lines = _lines_of(path)
        hits = [i for i, line in enumerate(lines) if line == old]
        if len(hits) != 1:
            raise SetupError(f"{path}: expected one line {old!r}, found {len(hits)}")
        lines[hits[0]] = expand(tmp, new)
        _save(path, lines)
    return step


def replace_numbered(spec: str, n: int, old: str, new: str) -> Callable[[Path], None]:
    """Line <n> (counted from 1), which must be `old`, becomes `new` (<start7> expanded)."""
    def step(tmp: Path) -> None:
        path = at(tmp, spec)
        lines = _lines_of(path)
        if len(lines) < n or lines[n - 1] != old:
            raise SetupError(f"{path}: line {n} is not {old!r}")
        lines[n - 1] = expand(tmp, new)
        _save(path, lines)
    return step


def insert_after(spec: str, anchor: str, new: str) -> Callable[[Path], None]:
    """Insert `new` directly after the one line equal to `anchor`."""
    def step(tmp: Path) -> None:
        path = at(tmp, spec)
        lines = _lines_of(path)
        hits = [i for i, line in enumerate(lines) if line == anchor]
        if len(hits) != 1:
            raise SetupError(f"{path}: expected one line {anchor!r}, found {len(hits)}")
        lines.insert(hits[0] + 1, new)
        _save(path, lines)
    return step


def delete_line_after(spec: str, anchor: str, line: str) -> Callable[[Path], None]:
    """Delete the line equal to `line` that directly follows the one line equal to `anchor`."""
    def step(tmp: Path) -> None:
        path = at(tmp, spec)
        lines = _lines_of(path)
        hits = [i for i, text in enumerate(lines) if text == anchor]
        if len(hits) != 1 or hits[0] + 1 >= len(lines) or lines[hits[0] + 1] != line:
            raise SetupError(f"{path}: no line {line!r} directly after one line {anchor!r}")
        del lines[hits[0] + 1]
        _save(path, lines)
    return step


def commit(*messages: str) -> Callable[[Path], None]:
    return lambda tmp: commit_in(tmp, *messages)


def git_step(*args: str) -> Callable[[Path], None]:
    return lambda tmp: git(tmp, *args) and None


def run_step(text: str) -> Callable[[Path], None]:
    """"run `<command>`": the command becomes its argument list as a run's text does, and must exit 0."""
    return lambda tmp: _step_run(tmp, text)


def steps(*items) -> Callable[[Path], None]:
    """Several steps as one item, in order."""
    def step(tmp: Path) -> None:
        for item in items:
            (STEPS[item] if isinstance(item, str) else item)(tmp)
    return step


# -- the scratch repository --

@pytest.fixture
def scratch(request, tmp_path, monkeypatch) -> Path:
    """<tmp>: the test's tmp_path, resolved, built by the case's setup steps in the order it lists them.

    GIT_CONFIG_GLOBAL and GIT_CONFIG_NOSYSTEM are set in the test's own process before the first step.
    """
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", "/dev/null")
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    tmp = tmp_path.resolve()
    for item in request.param:
        (STEPS[item] if isinstance(item, str) else item)(tmp)
    return tmp


def given(*items):
    """Mark a test with its case's `setup:` list (step names or step callables); `scratch` runs them."""
    return pytest.mark.parametrize("scratch", [items], indirect=True, ids=["setup"])
