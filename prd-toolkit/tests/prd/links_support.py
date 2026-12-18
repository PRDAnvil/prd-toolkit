"""Shared helper of the links characterization tests (testing.md: Harness, Setup steps; test-cases/links.yaml).

Everything here comes from docs/prd/prd-toolkit/testing.md (the links paragraph of Setup steps, the tester-paths
and build-check paragraphs it builds on, Borrowed steps and helpers) and from the header of test-cases/links.yaml:
two scratch repositories under the test's tmp_path, UP (<tmp>/up, holding UORD = UP/docs/prd/orders) and DOWN
(<tmp>/down, holding DASH = DOWN/docs/prd/dash), each built with the borrowed step TP0, and the header's steps
LU, LD, LS, LL, LY, LX, LT, LC, LA, LW, LG and LP.

A run is `python <repo>/prd-toolkit/scripts/prd_links.py ...` (LINKS) or `... prd_lint.py ...` (LINT) with the
test's own interpreter, its text split with shlex.split and run without a shell, in the case's cwd, with the links
environment: the Subprocess environment (Harness) minus GIT_DIR, GIT_WORK_TREE, GIT_INDEX_FILE, GIT_COMMON_DIR and
PRD_PLUGINS_FILE, plus GIT_CONFIG_GLOBAL=/dev/null and GIT_CONFIG_NOSYSTEM=1 (tester-paths), minus
PRD_LINKS_TIMEOUT, GIT_SSH_COMMAND and every variable whose lowercased name ends in _proxy, plus
XDG_CACHE_HOME=<tmp>/cache and PRD_LINKS_TODAY=2026-12-06.

A step that fails, or does not find the line it is to change, raises SetupError inside the `ws` fixture, so the
test ends as an error, not a failure.
"""
from __future__ import annotations

import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path

import pytest

from tester_paths_support import TP0  # testing.md, Borrowed steps and helpers

REPO = Path(__file__).resolve().parents[3]  # tests/prd/<file> -> tests -> prd-toolkit -> the repository root
LINKS_PY = REPO / "prd-toolkit" / "scripts" / "prd_links.py"
LINT_PY = REPO / "prd-toolkit" / "scripts" / "prd_lint.py"

TODAY = "2026-12-06"
RUN_TIMEOUT = 300  # seconds; a harness choice, so a hung run ends the test

_DROPPED_ENV = (
    # testing.md, Harness: Subprocess environment
    "PYTHONIOENCODING", "PYTHONPATH", "PYTHONHOME", "PRD_LINT_CI", "PRD_HELP_DIR", "PRD_IDS_IDENTITY",
    # testing.md, Setup steps: the tester-paths paragraph
    "GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR", "PRD_PLUGINS_FILE",
    # test-cases/links.yaml, header
    "PRD_LINKS_TIMEOUT", "GIT_SSH_COMMAND",
)
_GIT_CONFIG_ENV = {"GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_NOSYSTEM": "1"}

# -- the header's texts (test-cases/links.yaml) --

UP_HEADER = "| Upstream | Location | Version | Commit | Needs |"
UP_SEP = "|---|---|---|---|---|"
CONS_HEADER = "| Consumer | Location |"
CONS_SEP = "|---|---|"
LL_ROW = "| orders | `../up` |  |  | verified |"
LL_DASH = ["# Links", "", "## Upstreams", "", UP_HEADER, UP_SEP, LL_ROW, "", "## Consumers", "", CONS_HEADER, CONS_SEP]
SK = LL_DASH[:6] + LL_DASH[7:]  # the skeleton: LL's DASH/links.md less line 7
LL_UORD = SK + ["| dash | `../down` |"]  # line 12 is the Consumers row

REC_HEADER = "| Order | PRD | Location | Branch | Version | IDs | Waits for | Target | State |"
REC_SEP = "|---|---|---|---|---|---|---|---|---|"
CS0 = [
    "# CS-001 Wider amount",
    "",
    f"Started: {TODAY} in dash",
    "Status: proposed",
    "",
    REC_HEADER,
    REC_SEP,
    "| 1 | orders | `../up` | cs-001-wider-amount | 1.0.0 | — | — | verified | proposed |",
    "| 2 | dash | `.` | cs-001-wider-amount | 1.0.0 | — | orders verified | verified | proposed |",
    "",
    "## Log",
]
CS1 = [
    CS0[0], CS0[1], CS0[2],
    "Status: approved",
    f'Approval: {TODAY}, "yes"',
    "",
    REC_HEADER,
    REC_SEP,
    "| 1 | orders | `../up` | cs-001-wider-amount | 1.0.0 | — | — | verified | approved |",
    "| 2 | dash | `.` | cs-001-wider-amount | 1.0.0 | — | orders verified | verified | approved |",
    "",
    "## Log",
]

SCHEMA_LINES = [
    "-- one row per order",
    "CREATE TABLE orders (id INT, amount INT);",
    "COMMENT ON TABLE orders IS 'orders';",
    "CREATE TABLE refunds (id INT);",
]
EVENTS_LINES = [
    "# Events", "", "### order_placed", "Trigger: an order is stored", "Payload: the order id", "",
    "### order_cancelled", "Trigger: an order is cancelled",
]
OPENAPI_LINES = [
    "openapi: 3.1.0",
    "info: {title: Orders, version: 1.0.0}",
    "paths:",
    "  /orders:",
    "    get:",
    "      operationId: listOrders",
    "      responses:",
    "        '200':",
    "          description: ok",
    "          content:",
    "            application/json:",
    "              schema: {$ref: '#/components/schemas/Order'}",
    "    post:",
    "      operationId: createOrder",
    "      responses:",
    "        '201': {description: created}",
    "components:",
    "  schemas:",
    "    Order: {type: object}",
    "    Refund: {type: object}",
]
CLI_LINES = ["greet: {args: none}", "other: {args: one}"]
LT_LINES = [
    "T-099.1:", "  ac: AC-001.1", "  target: op:orders/listOrders",
    "T-099.2:", "  ac: AC-001.1", "  target: event:orders/order_placed",
    "T-099.3:", "  ac: AC-001.1", "  target: cli:orders/greet",
]


class SetupError(Exception):
    """A setup step could not be applied: the test ends as an error, not a failure."""


class KnownFailure(Exception):
    """The symptom a known-failing case names was seen (the strict xfail accepts only this exception)."""


@dataclass
class Result:
    exit: int
    out: bytes
    err: bytes
    seconds: float

    @property
    def stdout(self) -> str:
        return self.out.decode("utf-8", "replace")

    @property
    def stderr(self) -> str:
        return self.err.decode("utf-8", "replace")


def runner_path() -> str:
    """<the runner's PATH>: the PATH the test itself runs with."""
    return os.environ.get("PATH", "")


def git_binary() -> str:
    """<GIT>: the absolute path of the git the runner's PATH finds."""
    found = shutil.which("git", path=runner_path())
    if not found:
        raise SetupError("no git on the runner's PATH")
    return str(Path(found).resolve())


def links_env(tmp: Path, extra: dict[str, str] | None = None) -> dict[str, str]:
    env = dict(os.environ)
    for name in _DROPPED_ENV:
        env.pop(name, None)
    for name in [n for n in env if n.lower().endswith("_proxy")]:
        env.pop(name)
    env.update(_GIT_CONFIG_ENV)
    env["XDG_CACHE_HOME"] = str(tmp / "cache")
    env["PRD_LINKS_TODAY"] = TODAY
    env.update(extra or {})
    return env


def _lines_text(lines: list[str]) -> bytes:
    return "".join(line + "\n" for line in lines).encode("utf-8")


_NAME_RE = re.compile(r"(?<![A-Za-z0-9_])(LINKS|LINT|UORD|DASH|DOWN|REC|UP)(?![A-Za-z0-9_])")


class WS:
    """The two scratch repositories of a links case, the names of the case file's header, and the setup steps."""

    def __init__(self, tmp: Path):
        self.tmp = tmp
        self.up = tmp / "up"
        self.down = tmp / "down"
        self.uord = self.up / "docs" / "prd" / "orders"
        self.dash = self.down / "docs" / "prd" / "dash"
        self.rec = self.dash / "changes" / "CS-001.md"
        self.cache = tmp / "cache" / "prd-toolkit" / "links"
        self.vars: dict[str, str] = {}  # <HU>, <S>, <E>, ...

    # -- names --

    def _name(self, name: str) -> str:
        return {
            "LINKS": f"python {LINKS_PY}",
            "LINT": f"python {LINT_PY}",
            "UP": str(self.up), "DOWN": str(self.down), "UORD": str(self.uord),
            "DASH": str(self.dash), "REC": str(self.rec),
        }[name]

    def sub(self, text: str) -> str:
        """Replace <tmp>, the <X> values and the header's names by their values (commands, outputs, effects)."""
        text = _NAME_RE.sub(lambda m: self._name(m.group(1)), text)
        for key, value in self.vars.items():
            text = text.replace(key, value)
        return text.replace("<tmp>", str(self.tmp))

    def argv(self, command: str) -> list[str]:
        words = shlex.split(self.sub(command))
        if words and words[0] == "python":
            words[0] = sys.executable
        return words

    # -- runs --

    def run(self, command: str, cwd: Path, env: dict[str, str] | None = None,
            timeout: float = RUN_TIMEOUT) -> Result:
        extra = {k: self.sub(v).replace("<the runner's PATH>", runner_path()) for k, v in (env or {}).items()}
        start = time.monotonic()
        proc = subprocess.Popen(self.argv(command), cwd=cwd, env=links_env(self.tmp, extra),
                                stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                start_new_session=True)
        try:
            out, err = proc.communicate(timeout=timeout)
        except subprocess.TimeoutExpired:
            # A wait that runs out fails the test (testing.md, Harness: Waits), at once: the run's process group is
            # killed, its exit waited for at most 10 s, and the pipes closed without waiting for their end of file,
            # which a process outside that group (a git call in a group of its own) may hold open.
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            try:
                proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                pass
            for pipe in (proc.stdout, proc.stderr):
                pipe.close()
            pytest.fail(f"{command!r} did not end within {timeout} s")
        return Result(proc.returncode, out, err, time.monotonic() - start)

    # -- step primitives (each raises SetupError when it cannot be done) --

    def git(self, repo: Path, *args: str, stdin: bytes = b"") -> str:
        proc = subprocess.run(["git", "-C", str(repo), *args], env=links_env(self.tmp), input=stdin,
                              capture_output=True, timeout=RUN_TIMEOUT)
        if proc.returncode != 0:
            raise SetupError(f"git -C {repo} {' '.join(args)} exited {proc.returncode}: "
                             f"{proc.stderr.decode('utf-8', 'replace')}")
        return proc.stdout.decode("utf-8").strip()

    def git_proc(self, repo: Path, *args: str) -> subprocess.CompletedProcess:
        """`git -C <repo> <args>` in the links environment, for an effect: its exit is the caller's to assert."""
        return subprocess.run(["git", "-C", str(repo), *args], env=links_env(self.tmp), stdin=subprocess.DEVNULL,
                              capture_output=True, timeout=RUN_TIMEOUT)

    def commit(self, repo: Path, message: str) -> None:
        """`commit <m> in X`: git -C X add -A, then git -C X commit -q -m <m>."""
        self.git(repo, "add", "-A")
        self.git(repo, "commit", "-q", "-m", message)

    def step_links(self, command: str, cwd: Path | None = None) -> Result:
        r = self.run(command, cwd or self.down)
        if r.exit != 0:
            raise SetupError(f"step {command!r} exited {r.exit}: {r.stderr}")
        return r

    def write(self, path: Path, lines: list[str]) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(_lines_text(lines))

    def lines(self, path: Path) -> list[str]:
        if not path.is_file():
            raise SetupError(f"{path}: no such file")
        return path.read_text(encoding="utf-8").splitlines()

    def append(self, path: Path, lines: list[str]) -> None:
        if not path.is_file():
            raise SetupError(f"{path}: no such file to append to")
        text = path.read_bytes()
        if text and not text.endswith(b"\n"):
            text += b"\n"
        path.write_bytes(text + _lines_text(lines))

    def set_line(self, path: Path, n: int, new: str) -> None:
        """`line N of F becomes L`."""
        lines = self.lines(path)
        if not 1 <= n <= len(lines):
            raise SetupError(f"{path} has no line {n}")
        lines[n - 1] = new
        self.write(path, lines)

    def replace_line(self, path: Path, old: str, new: list[str] | str, under: str | None = None) -> None:
        """`in F the line X becomes Y` (optionally the first such line after the heading `under`)."""
        lines = self.lines(path)
        start = 0
        if under is not None:
            if under not in lines:
                raise SetupError(f"{path}: no heading {under!r}")
            start = lines.index(under) + 1
        try:
            i = lines.index(old, start)
        except ValueError:
            raise SetupError(f"{path}: no line {old!r}") from None
        lines[i:i + 1] = [new] if isinstance(new, str) else list(new)
        self.write(path, lines)

    def insert_after(self, path: Path, old: str, new: list[str]) -> None:
        """`in F add after the line X the line Y`."""
        lines = self.lines(path)
        if old not in lines:
            raise SetupError(f"{path}: no line {old!r}")
        i = lines.index(old) + 1
        lines[i:i] = new
        self.write(path, lines)

    def insert_after_n(self, path: Path, n: int, new: list[str]) -> None:
        """`in F add after line N the line(s) ...`."""
        lines = self.lines(path)
        if not 1 <= n <= len(lines):
            raise SetupError(f"{path} has no line {n}")
        lines[n:n] = new
        self.write(path, lines)

    def delete_line_n(self, path: Path, n: int, expect: str | None = None) -> None:
        lines = self.lines(path)
        if not 1 <= n <= len(lines) or (expect is not None and lines[n - 1] != expect):
            raise SetupError(f"{path}: line {n} is not {expect!r}")
        del lines[n - 1]
        self.write(path, lines)

    def delete_line(self, path: Path, old: str) -> None:
        lines = self.lines(path)
        if old not in lines:
            raise SetupError(f"{path}: no line {old!r}")
        lines.remove(old)
        self.write(path, lines)

    def line_ends(self, path: Path, n: int, new: str, old: str) -> None:
        """`line N of F ends NEW in place of OLD`."""
        lines = self.lines(path)
        if not 1 <= n <= len(lines) or not lines[n - 1].endswith(old):
            raise SetupError(f"{path}: line {n} does not end {old!r}")
        lines[n - 1] = lines[n - 1][: -len(old)] + new
        self.write(path, lines)

    def line_starts(self, path: Path, n: int, new: str, old: str) -> None:
        """`line N of F starts NEW in place of OLD`."""
        lines = self.lines(path)
        if not 1 <= n <= len(lines) or not lines[n - 1].startswith(old):
            raise SetupError(f"{path}: line {n} does not start {old!r}")
        lines[n - 1] = new + lines[n - 1][len(old):]
        self.write(path, lines)

    # -- the header's steps (test-cases/links.yaml) --

    def LU(self) -> None:
        self.up.mkdir(parents=True, exist_ok=True)
        TP0(self.up)
        self.git(self.up, "branch", "-m", "main")

    def LD(self) -> None:
        self.down.mkdir(parents=True, exist_ok=True)
        TP0(self.down)
        src = self.down / "docs" / "prd" / "orders"
        if not src.is_dir():
            raise SetupError(f"{src}: no such folder")
        src.rename(self.dash)
        self.replace_line(self.dash / "prd.md", "prd: orders", "prd: dash")
        self.commit(self.down, "dash")
        self.git(self.down, "branch", "-m", "main")

    def LS(self) -> None:
        self.write(self.uord / "contracts" / "schema.sql", SCHEMA_LINES)
        self.commit(self.up, "schema")

    def LL(self) -> None:
        self.write(self.dash / "links.md", LL_DASH)
        self.write(self.uord / "links.md", LL_UORD)
        self.write(self.dash / "notes.md", ["Reads `orders/orders.amount`."])
        self.commit(self.down, "links")
        self.commit(self.up, "links")

    def LY(self) -> None:
        self.step_links("LINKS sync DASH orders", self.down)
        self.commit(self.down, "sync")

    def LX(self) -> None:
        self.write(self.uord / "contracts" / "events.md", EVENTS_LINES)
        self.write(self.uord / "contracts" / "openapi.yaml", OPENAPI_LINES)
        self.write(self.uord / "contracts" / "cli.yaml", CLI_LINES)
        self.insert_after(self.uord / "prd.md", "| errors | `contracts/errors.yaml` | built-in |",
                          ["| cli | `contracts/cli.yaml` | true |"])
        self.commit(self.up, "more contracts")

    def LT(self) -> None:
        self.append(self.dash / "test-cases" / "import.yaml", LT_LINES)

    def LC(self) -> None:
        self.step_links('LINKS changeset new DASH --title "Wider amount" --member ../up', self.down)
        self.commit(self.down, "cs")

    def LA(self) -> None:
        self.step_links("LINKS changeset approve REC --reply yes")

    def LW(self) -> None:
        self.LA()
        self.step_links("LINKS changeset set REC orders state=built state=verified")
        self.step_links("LINKS changeset set REC dash state=built state=verified")

    def LG(self) -> None:
        path = self.tmp / "slow" / "git"
        self.write(path, ["#!/bin/sh", 'if [ "$1" = clone ]; then sleep 300; fi', f'exec {git_binary()} "$@"'])
        path.chmod(0o755)

    def LP(self) -> None:
        self.set_line(self.dash / "links.md", 7, "| orders | `../up` |  |  | live in production |")

    # -- steps in words shared by several cases (test-cases/links.yaml) --

    def format2(self, prd: Path, repo: Path) -> None:
        """Make the PRD at `prd` a format-2 PRD whose one section 14 row is CH-001, landed as 1.0.0, then
        `commit format 2 in <repo>`: in prd.md the line `version: 1.0.0` becomes the two lines `version: 1.0.0`
        and `format: 2`, the line `| Version | Date | Change | IDs |` becomes
        `| Version | Change no. | Date | Change | IDs |`, the line after it becomes `|---|---|---|---|---|`, and in
        the line that starts `| 1.0.0 | 2026-11-01 |` the cell `CH-001` is inserted after the first cell."""
        path = prd / "prd.md"
        self.replace_line(path, "version: 1.0.0", ["version: 1.0.0", "format: 2"])
        lines = self.lines(path)
        header = "| Version | Date | Change | IDs |"
        if lines.count(header) != 1:
            raise SetupError(f"{path}: {lines.count(header)} lines {header!r}, expected one")
        i = lines.index(header)
        if i + 1 >= len(lines):
            raise SetupError(f"{path}: no line after {header!r}")
        lines[i] = "| Version | Change no. | Date | Change | IDs |"
        lines[i + 1] = "|---|---|---|---|---|"
        start = "| 1.0.0 | 2026-11-01 |"
        rows = [n for n, line in enumerate(lines) if line.startswith(start)]
        if len(rows) != 1:
            raise SetupError(f"{path}: {len(rows)} lines start {start!r}, expected one")
        row = lines[rows[0]]
        lines[rows[0]] = "| 1.0.0 | CH-001 |" + row[len("| 1.0.0 |"):]
        self.write(path, lines)
        self.commit(repo, "format 2")


@pytest.fixture
def ws(request, tmp_path, monkeypatch) -> WS:
    """The case's scratch repositories, built by its setup steps in the order it lists them.

    GIT_CONFIG_GLOBAL and GIT_CONFIG_NOSYSTEM are set in the test's own process before the first step, so the
    borrowed step TP0 (and its N0's `git init`) inherits them (testing.md, the tester-paths and links paragraphs).
    """
    for name, value in _GIT_CONFIG_ENV.items():
        monkeypatch.setenv(name, value)
    w = WS(tmp_path.resolve())
    for step in request.param:
        if isinstance(step, str):
            getattr(w, step)()
        else:
            step(w)
    if (w.up / ".git").exists():
        w.vars["<HU>"] = w.git(w.up, "rev-parse", "HEAD")
    return w


def given(*steps):
    """Mark a test with its case's `setup:` list: header step names, or callables taking the WS."""
    ident = "+".join(s if isinstance(s, str) else getattr(s, "__name__", "step") for s in steps)
    return pytest.mark.parametrize("ws", [list(steps)], indirect=True, ids=[ident])


# -- assertions (testing.md, Harness: Assertions) --

def expect(ws: WS, r: Result, *, exit=None, stdout=None, stderr=None, stdout_exact_lines=None,
           stdout_contains_line=None, stdout_contains=None, stdout_not_contains=None,
           stdout_first_line_starts=None, stdout_count_of_line=None, stderr_last_line=None,
           stderr_single_line_starts=None) -> None:
    shown = f"exit {r.exit}\n--- stdout ---\n{r.stdout}--- stderr ---\n{r.stderr}"
    if exit is not None:
        assert r.exit == exit, f"exit {r.exit}, expected {exit}\n{shown}"
    if stdout is not None:
        assert r.out == ws.sub(stdout).encode("utf-8"), f"stdout differs from {ws.sub(stdout)!r}\n{shown}"
    if stderr is not None:
        assert r.err == ws.sub(stderr).encode("utf-8"), f"stderr differs from {ws.sub(stderr)!r}\n{shown}"
    lines = r.stdout.splitlines()
    if stdout_exact_lines is not None:
        want = [ws.sub(x) for x in stdout_exact_lines]
        assert lines == want, f"stdout lines {lines!r} != {want!r}\n{shown}"
    if stdout_contains_line is not None:
        want = ws.sub(stdout_contains_line)
        assert want in lines, f"no stdout line {want!r}\n{shown}"
    if stdout_contains is not None:
        for s in [stdout_contains] if isinstance(stdout_contains, str) else stdout_contains:
            assert ws.sub(s) in r.stdout, f"stdout does not contain {ws.sub(s)!r}\n{shown}"
    if stdout_not_contains is not None:
        for s in [stdout_not_contains] if isinstance(stdout_not_contains, str) else stdout_not_contains:
            assert ws.sub(s) not in r.stdout, f"stdout contains {ws.sub(s)!r}\n{shown}"
    if stdout_first_line_starts is not None:
        want = ws.sub(stdout_first_line_starts)
        assert lines and lines[0].startswith(want), f"first stdout line does not start {want!r}\n{shown}"
    if stdout_count_of_line is not None:
        line, count = stdout_count_of_line
        assert lines.count(line) == count, f"{lines.count(line)} stdout lines {line!r}, expected {count}\n{shown}"
    err_lines = r.stderr.splitlines()
    if stderr_last_line is not None:
        want = ws.sub(stderr_last_line)
        assert err_lines and err_lines[-1] == want, f"last stderr line is not {want!r}\n{shown}"
    if stderr_single_line_starts is not None:
        want = ws.sub(stderr_single_line_starts)
        assert len(err_lines) == 1 and err_lines[0].startswith(want), \
            f"stderr is not one line starting {want!r}\n{shown}"


def file_lines(path: Path) -> list[str]:
    """A file's lines (str.splitlines() of its UTF-8 text), for an effect that names a file's lines."""
    assert path.is_file(), f"{path} does not exist"
    return path.read_text(encoding="utf-8").splitlines()


def cells(row: str) -> list[str]:
    """The cells of a Markdown table row, stripped."""
    return [c.strip() for c in row.strip().strip("|").split("|")]


def log_lines(path: Path) -> list[str]:
    """The non-empty lines of a record's `## Log` section, up to the next `## ` heading."""
    lines = file_lines(path)
    assert "## Log" in lines, f"{path} has no ## Log line"
    out = []
    for line in lines[lines.index("## Log") + 1:]:
        if line.startswith("## "):
            break
        if line.strip():
            out.append(line)
    return out


def no_head_under(folder: Path) -> bool:
    """No folder under `folder` holds a file named HEAD."""
    if not folder.exists():
        return True
    return not any(p.is_file() for p in folder.rglob("HEAD"))
