"""Shared helper of the tester-guard tests (testing.md, Setup steps, the tester-guard paragraph).

Each test names its case by T-id; this file reads that case's `input` and `expect` from
`docs/prd/prd-toolkit/test-cases/tester-guard.yaml`, builds the case's state with its `setup:` steps
(N0 and N0X borrowed from status_next_support, the G steps defined here), runs each of its runs and
asserts the `expect.output` keys testing.md's Assertions define.
"""

from __future__ import annotations

import json
import os
import shlex
import subprocess
import sys
import uuid
from dataclasses import dataclass, field
from pathlib import Path

import pytest
import yaml

from status_next_support import N0, N0X

REPO = Path(__file__).resolve().parents[3]  # tests/prd/<file> -> prd -> tests -> prd-toolkit -> the repository root
CASES_FILE = REPO / "docs" / "prd" / "prd-toolkit" / "test-cases" / "tester-guard.yaml"
GUARD_SCRIPT = REPO / "prd-toolkit" / "scripts" / "prd_tester_guard.py"

# testing.md, Subprocess environment (Harness) and the tester-guard Environment term.
_DROPPED_ENV = (
    "PYTHONIOENCODING", "PYTHONPATH", "PYTHONHOME", "PRD_LINT_CI", "PRD_HELP_DIR", "PRD_IDS_IDENTITY",
    "GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR",
)
RUN_TIMEOUT = 600  # seconds; a harness choice (uv may fetch CPython 3.8 on the first run)

# The exception a known-failing test raises when it sees its case's symptom (pytest's own xfail).
KNOWN_FAILURE = pytest.xfail.Exception

_ORDERS_TESTING = Path("docs") / "prd" / "orders" / "testing.md"


class SetupError(Exception):
    """A step that cannot be done: raised in the fixture, so the test ends as an error, not a failure."""


@dataclass
class Result:
    exit: int
    stdout: bytes
    stderr: bytes

    @property
    def stderr_text(self) -> str:
        return self.stderr.decode("utf-8", "replace")

    def __repr__(self) -> str:
        return f"Result(exit={self.exit}, stdout={self.stdout!r}, stderr={self.stderr!r})"


def subprocess_env() -> dict[str, str]:
    env = dict(os.environ)
    for name in _DROPPED_ENV:
        env.pop(name, None)
    return env


_CASES: dict | None = None


def load_case(tid: str) -> dict:
    global _CASES
    if _CASES is None:
        _CASES = yaml.safe_load(CASES_FILE.read_text(encoding="utf-8"))
    if tid not in _CASES:
        raise SetupError(f"{tid} has no case in {CASES_FILE}")
    return _CASES[tid]


# -- the G steps (testing.md, the tester-guard Setup steps table) --

def _write(path: Path, *lines: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes("".join(line + "\n" for line in lines).encode("utf-8"))


def _replace(path: Path, old: str, new: str) -> None:
    text = path.read_text(encoding="utf-8")
    count = text.count(old)
    if count != 1:
        raise SetupError(f"{path}: expected one occurrence of {old!r}, found {count}")
    path.write_bytes(text.replace(old, new).encode("utf-8"))


def _symlink(link: Path, target: Path) -> None:
    link.parent.mkdir(parents=True, exist_ok=True)
    os.symlink(target, link)


def _edit_lines(path: Path, edits: list[tuple[str, str, str | None]]) -> None:
    """Edit whole lines: each (old, new, next_new) finds the one line equal to `old`, writes `new` in its place and,
    when `next_new` is not None, writes `next_new` in place of the line after it. A line found other than once is a
    step that cannot be done."""
    lines = path.read_text(encoding="utf-8").split("\n")
    for old, new, next_new in edits:
        at = [i for i, line in enumerate(lines) if line == old]
        if len(at) != 1:
            raise SetupError(f"{path}: expected one line {old!r}, found {len(at)}")
        i = at[0]
        lines[i] = new
        if next_new is not None:
            if i + 1 >= len(lines):
                raise SetupError(f"{path}: no line after {old!r}")
            lines[i + 1] = next_new
    path.write_bytes("\n".join(lines).encode("utf-8"))


@dataclass
class Guard:
    tid: str
    case: dict
    tmp_path: Path
    sid: str = field(default_factory=lambda: uuid.uuid4().hex)
    sid2: str = field(default_factory=lambda: uuid.uuid4().hex)

    # -- paths (testing.md, Paths; every one resolved) --
    @property
    def tmp(self) -> Path:
        return self.tmp_path / "repo"

    @property
    def scratch(self) -> Path:
        return self.tmp_path / "session" / "scratchpad"

    @property
    def tasks(self) -> Path:
        return self.tmp_path / "session" / "tasks"

    @property
    def sessions(self) -> Path:
        return self.tmp_path / "sessions"

    @property
    def outside(self) -> Path:
        return self.tmp_path / "outside"

    @property
    def testing_md(self) -> Path:
        return self.tmp / _ORDERS_TESTING

    def names(self) -> dict[str, str]:
        return {
            "<tmp_path>": str(self.tmp_path),
            "<tmp>": str(self.tmp),
            "<scratch>": str(self.scratch),
            "<tasks>": str(self.tasks),
            "<sessions>": str(self.sessions),
            "<outside>": str(self.outside),
            "<sid2>": self.sid2,
            "<sid>": self.sid,
            "<repo>": str(REPO),
        }

    def sub(self, text: str) -> str:
        for name, value in self.names().items():
            text = text.replace(name, value)
        return text

    def expand_expected(self, text: str) -> str:
        """<READ>, <WRITE>, <RUN> and <NOPRD> (testing.md, Expected values), then the path names."""
        text = (text
                .replace("<READ>", "prd-tester may only read under: <tmp>/docs/prd/orders, <scratch>, <tmp>/tests")
                .replace("<WRITE>", "prd-tester may only write under: <scratch>, <tmp>/tests")
                .replace("<RUN>", "prd-tester may only run under: <scratch>, <tmp>/tests")
                .replace("<NOPRD>", " (testing.md is missing or has no Test roots: no docs/prd/*/ folder)"))
        return self.sub(text)

    # -- setup --
    def build(self) -> None:
        setup = self.case.get("input", {}).get("setup")
        if setup is None:
            return  # T-337.1 builds no scratch repository
        for folder in (self.tmp, self.scratch, self.outside):
            folder.mkdir(parents=True, exist_ok=True)
        proc = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=self.outside, env=subprocess_env(),
                              capture_output=True, timeout=RUN_TIMEOUT)
        if proc.returncode == 0:
            raise SetupError(f"{self.outside} lies inside a git checkout")
        for step in setup:
            self.step(step)

    def step(self, step: str) -> None:
        t, tp = self.tmp, self.tmp_path
        if step == "N0":
            N0(t)
        elif step == "N0X in <outside>":
            N0X(self.outside)
        elif step == "N0X":
            N0X(t)
        elif step == "GS":
            _write(t / "src" / "app.py", "print(1)")
            _write(t / "tests-old" / "secret.py", "s")
            _write(t / "docs" / "prd" / "orders-old" / "secret.md", "s")
        elif step == "GL":
            _symlink(t / "tests" / "link", t / "src")
            _symlink(t / "tests" / "filelink.py", t / "src" / "app.py")
        elif step == "GM":
            self.testing_md.unlink()
        elif step == "GR1":
            _replace(self.testing_md, "Test roots: `tests/`", "Test roots: see below")
        elif step == "GR2":
            _replace(self.testing_md, "Test roots: `tests/`", "Test roots: `.`, `../outside`")
        elif step == "GR3":
            _replace(self.testing_md, "Test roots: `tests/`",
                     "Test roots: `docs/`, `docs/prd/orders/tests/`, `tests/`")
        elif step == "GU":
            _replace(self.testing_md, "`pytest tests/unit`", "`uv run --directory sub pytest tests`")
            _replace(self.testing_md, "Test roots: `tests/`", "Test roots: `tests/`, `sub/tests/`")
        elif step == "GB":
            _replace(self.testing_md, "`pytest tests/integration`", "`bash run.sh`")
        elif step == "G2":
            _write(t / "docs" / "prd" / "billing" / "prd.md", "# billing")
        elif step == "GH":
            self.step("G2")
            _write(t / "docs" / "prd" / "billing" / "testing.md",
                   "## Levels", "", "| Level | Harness command |", "|---|---|", "| unit | `python3 tools/run.py` |")
        elif step == "GC":
            orders = t / "docs" / "prd" / "orders"
            os.rename(orders / "prd.md", orders / "PRD.md")
        elif step == "GY":
            _write(t / "elsewhere" / "prd.md", "# elsewhere")
            _symlink(t / "docs" / "prd" / "sneaky", t / "elsewhere")
        elif step == "GP":
            _write(t / ".prd-toolkit" / "packs" / "service" / "pack.yaml", "pack: service")
            _write(t / ".prd-toolkit" / "prd_lint.py", "x = 1")
        elif step == "GPL":
            _write(t / "vendor" / "packs" / "service" / "pack.yaml", "pack: service")
            _symlink(t / ".prd-toolkit", t / "vendor")
        elif step == "GT":
            _write(self.tasks / "b1x9.output", "1 passed")
            _write(self.tasks / "notes.txt", "n")
            _write(self.tasks / "sub" / "b1x9.output", "x")
            _write(tp / "session" / "outside.txt", "o")
            _symlink(self.tasks / "l.output", tp / "session" / "outside.txt")
        elif step == "GTX":
            _write(tp / "real" / "tasks" / "b1x9.output", "1 passed")
            _symlink(self.tasks, tp / "real" / "tasks")
        elif step == "GTS":
            _write(self.sessions / self.sid / "tasks" / "b1x9.output", "1 passed")
            _write(self.sessions / self.sid2 / "tasks" / "b1x9.output", "1 passed")
            _write(self.sessions / self.sid / "tasks" / "notes.txt", "n")
        elif step == "GV":
            _replace(self.testing_md, "Test roots: `tests/`", "Test roots: `tests/`, `.prd-toolkit/`")
        elif step == "GX":
            with open(self.testing_md, "ab") as fh:
                fh.write(b"\xff\n")
        elif step == "GTL":
            (tp / "linked" / self.sid).mkdir(parents=True, exist_ok=True)
            _symlink(tp / "linked" / self.sid / "tasks", self.sessions / self.sid / "tasks")
        elif step == "GN":
            _edit_lines(self.testing_md, [
                ("| Level | Harness command | Environment | Gate |",
                 "| Level | Harness command | Environment | Gate | One test argument |",
                 "|---|---|---|---|---|"),
                ("| unit | `pytest tests/unit` | local | build |",
                 "| unit | `pytest tests/unit` | local | build | path |", None),
                ("| integration | `pytest tests/integration` | local | build |",
                 "| integration | `pytest tests/integration` | local | build | name |", None),
                ("| judged | `pytest tests/judged` | local | build |",
                 "| judged | `pytest tests/judged` | local | build | path |", None),
            ])
        elif step == "GK":
            _write(t / "docs" / "prd" / "orders" / "stacks" / "go.md",
                   "# Stack: go", "", "## Levels", "", "| Level | Harness command |", "|---|---|",
                   "| unit | `go test -C go ./...` |", "| integration | `pytest tests/integration --stack go` |")
        elif step == "GKB":  # after GK, which its case names before it
            stacks = t / "docs" / "prd" / "orders" / "stacks"
            if not (stacks / "go.md").is_file():
                raise SetupError("GKB runs after GK: no stacks/go.md")
            (stacks / "bad.md").write_bytes(b"\xff\n")
            (stacks / "dir.md").mkdir()
        elif step == "GK2":
            self.step("GH")
            _write(t / "docs" / "prd" / "billing" / "stacks" / "rust.md",
                   "## Levels", "", "| Level | Harness command |", "|---|---|", "| unit | `cargo test` |")
        elif step == "GJ":
            _replace(self.testing_md, "`pytest tests/judged`", "`pytest tests/integration --stack go`")
        else:
            raise SetupError(f"unknown setup step {step!r}")

    # -- runs --
    def runs(self) -> list[dict]:
        inp = self.case["input"]
        if "runs" in inp:
            return list(inp["runs"])
        return [{"stdin": inp["stdin"]} if "stdin" in inp else {}]

    def _complete(self, value):
        if isinstance(value, dict):
            return {k: self._complete(v) for k, v in value.items() if v is not None}
        if isinstance(value, list):
            return [self._complete(v) for v in value]
        if isinstance(value, str):
            return self.sub(value)
        return value

    def stdin_bytes(self, run: dict) -> bytes:
        if "stdin" not in run:
            return b""
        stdin = run["stdin"]
        if isinstance(stdin, dict):
            mapping = dict(stdin)
            for key, default in (("agent_type", "prd-tester"), ("hook_event_name", "PreToolUse"),
                                 ("cwd", "<tmp>"), ("scratchpad_dir", "<scratch>")):
                if key not in mapping:
                    mapping[key] = default
            return json.dumps(self._complete(mapping)).encode("utf-8")
        if isinstance(stdin, str):
            return b"\xff".join(self.sub(part).encode("utf-8") for part in stdin.split("%FF%"))
        raise SetupError(f"{self.tid}: a stdin that is neither a mapping nor a string: {stdin!r}")

    def argv(self, run: dict) -> list[str]:
        command = run.get("command", self.case["input"]["command"])
        if command == "GUARD" or command.startswith("GUARD "):
            command = "python <repo>/prd-toolkit/scripts/prd_tester_guard.py" + command[len("GUARD"):]
        words = shlex.split(self.sub(command))
        if words and words[0] == "python":
            words[0] = sys.executable
        return words

    def cwd(self, run: dict) -> Path:
        return Path(self.sub(str(run.get("cwd", self.case["input"]["cwd"]))))

    def run_one(self, run: dict) -> Result:
        proc = subprocess.run(self.argv(run), cwd=self.cwd(run), input=self.stdin_bytes(run),
                              env=subprocess_env(), capture_output=True, timeout=RUN_TIMEOUT)
        return Result(proc.returncode, proc.stdout, proc.stderr)

    def run_all(self) -> list[Result]:
        return [self.run_one(run) for run in self.runs()]

    # -- assertions (testing.md, Harness, Assertions) --
    def expected_per_run(self) -> list[dict]:
        output = self.case["expect"]["output"]
        n = len(self.runs())
        if "runs" not in self.case["input"]:
            return [dict(output)]
        known = {"each_run"} | {f"run_{i}" for i in range(1, n + 1)}
        stray = set(output) - known
        assert not stray, f"{self.tid}: expect.output keys that name no run: {sorted(stray)}"
        return [{**output.get("each_run", {}), **output.get(f"run_{i}", {})} for i in range(1, n + 1)]

    def assert_results(self, results: list[Result]) -> None:
        failures = []
        for i, (result, expected) in enumerate(zip(results, self.expected_per_run()), start=1):
            for problem in self._check(result, expected):
                failures.append(f"run_{i}: {problem}")
        assert not failures, f"{self.tid}:\n" + "\n".join(failures)

    def _check(self, r: Result, expected: dict) -> list[str]:
        problems = []
        for key, want in expected.items():
            if key == "exit":
                if r.exit != want:
                    problems.append(f"exit {r.exit}, expected {want} ({r!r})")
            elif key in ("stdout", "stderr"):
                got = getattr(r, key)
                want_b = self.expand_expected(want).encode("utf-8")
                if got != want_b:
                    problems.append(f"{key} {got!r}, expected {want_b!r}")
            elif key == "stderr_single_line_starts":
                lines = r.stderr_text.splitlines()
                want_s = self.expand_expected(want)
                if len(lines) != 1 or not lines[0].startswith(want_s):
                    problems.append(f"stderr {r.stderr!r} is not one line starting {want_s!r}")
            elif key == "stderr_contains":
                want_s = self.expand_expected(want)
                if want_s not in r.stderr_text:
                    problems.append(f"stderr {r.stderr!r} does not contain {want_s!r}")
            elif key == "stdout_json_at":
                problems.extend(self._json_at(r, want))
            else:
                problems.append(f"expect.output key {key!r} that this support file does not read")
        return problems

    @staticmethod
    def _json_at(r: Result, want: dict) -> list[str]:
        text = r.stdout.decode("utf-8", "replace")
        if not text.endswith("\n") or len(text.splitlines()) != 1:
            return [f"stdout {r.stdout!r} is not one line ending in a newline"]
        try:
            doc = json.loads(text)
        except ValueError as exc:
            return [f"stdout is not JSON: {exc}"]
        problems = []
        for path, value in want.items():
            node = doc
            try:
                for part in path.split("."):
                    node = node[int(part)] if isinstance(node, list) else node[part]
            except (KeyError, IndexError, ValueError, TypeError):
                problems.append(f"stdout JSON has no value at {path!r}")
                continue
            if node != value:
                problems.append(f"stdout JSON at {path!r} is {node!r}, expected {value!r}")
        return problems

    def check(self) -> None:
        self.assert_results(self.run_all())


def one_line(r: Result) -> str | None:
    lines = r.stderr_text.splitlines()
    return lines[0] if len(lines) == 1 else None


@pytest.fixture
def guard(request, tmp_path) -> Guard:
    """The case named by `case(<T-id>)`, its state built by its setup steps (a step that fails is a test error)."""
    tid = request.param
    g = Guard(tid, load_case(tid), tmp_path.resolve())
    g.build()
    if tid == "T-332.3":
        # testing.md: before T-332.3's second run, its input text must hold no `prd-tester`.
        if b"prd-tester" in g.stdin_bytes(g.runs()[1]):
            raise SetupError("T-332.3's second run's input holds prd-tester")
    return g


def case(tid: str):
    """Mark a test with the T-id of its case; the `guard` fixture loads and builds it."""
    return pytest.mark.parametrize("guard", [tid], indirect=True, ids=[tid])
