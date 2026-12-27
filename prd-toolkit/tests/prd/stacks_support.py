"""Shared helper of the stacks black-box tests (docs/prd/prd-toolkit/test-cases/stacks.yaml).

Everything here follows docs/prd/prd-toolkit/testing.md (Harness, Fixtures, the stacks paragraph of
Setup steps) and the conventions at the top of test-cases/stacks.yaml. It defines every step the
stacks cases use, S0 included, and imports nothing from another area's support file.

- <tmp> is the test's tmp_path, a folder in no git checkout; <P> is <tmp>/docs/prd/orders, and a file
  a step names is relative to <P>.
- S0 writes each entry of fixture lint-cli/orders to <P>/<key> and sets PRD_PLUGINS_FILE to the
  absolute path of fixture lint-cli/plugins_superpowers.
- "line N of F" is line N of F as S0 (or GO, for stacks/go.md) wrote it, before any other step of
  the case, so every edit of a file is addressed by its original line numbers.
- Every text a step writes is written as UTF-8 with no newline translation, and every line a step
  writes, inserts, replaces or appends ends in a newline.
- A setup step that cannot be done raises SetupError inside the `stacks_case` fixture, so the test
  ends as an error, not a failure.
- Every run is `python <repo>/prd-toolkit/scripts/prd_lint.py docs/prd/orders` with the test's own
  interpreter, <tmp> as its working directory, an empty standard input and the Subprocess
  environment minus GIT_DIR, GIT_WORK_TREE, GIT_INDEX_FILE and GIT_COMMON_DIR, with PRD_PLUGINS_FILE
  as S0 set it; before the first step the fixture checks that `git rev-parse --show-toplevel`, run
  in <tmp> with that environment, exits other than 0.
"""
from __future__ import annotations

import os
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

import pytest
import yaml

# <repo>: prd-toolkit/tests/prd/<file> -> parents[0] prd, [1] tests, [2] prd-toolkit, [3] the root.
REPO = Path(__file__).resolve().parents[3]
FIXTURES = REPO / "docs" / "prd" / "prd-toolkit" / "contracts" / "fixtures"
LINT = REPO / "prd-toolkit" / "scripts" / "prd_lint.py"
ORDERS = "docs/prd/orders"

# testing.md, Harness, Subprocess environment: the runner's environment minus these, and minus the
# four git variables as well (the stacks paragraph).
DROPPED_ENV = (
    "PYTHONIOENCODING", "PYTHONPATH", "PYTHONHOME", "PRD_LINT_CI", "PRD_HELP_DIR", "PRD_IDS_IDENTITY",
    "GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR",
)
RUN_TIMEOUT = 300  # seconds; a harness choice, so a hung command ends the test


class SetupError(Exception):
    """A setup step could not be done: raised in the fixture, the test ends as an error."""


def subprocess_env() -> dict:
    """The test process's environment when the command starts, minus DROPPED_ENV."""
    env = dict(os.environ)
    for name in DROPPED_ENV:
        env.pop(name, None)
    return env


def _write(path: Path, data: str | bytes) -> None:
    """Write `data`, a text as UTF-8 with no newline translation or bytes as given, creating parents."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data if isinstance(data, bytes) else data.encode("utf-8"))


def _load_yaml(path: Path):
    return yaml.safe_load(path.read_bytes().decode("utf-8"))


def texts() -> dict:
    """Fixture stacks/texts, read with yaml.safe_load."""
    return _load_yaml(FIXTURES / "stacks" / "texts.yaml")


class T:
    """`texts.<key>` in a step: the string under <key> in fixture stacks/texts, read when the step runs."""

    def __init__(self, key: str):
        self.key = key


def _text(value) -> str:
    if isinstance(value, T):
        data = texts()
        if value.key not in data:
            raise SetupError(f"fixture stacks/texts holds no key {value.key!r}")
        return data[value.key]
    return value


class _File:
    """A text file of <P>, edited by the line numbers it had when a step first read it."""

    def __init__(self, path: Path, rel: str):
        if not path.is_file():
            raise SetupError(f"{rel} is missing")
        lines = path.read_bytes().decode("utf-8").split("\n")
        if lines and lines[-1] == "":
            lines.pop()
        self.path = path
        self.rel = rel
        self.original = list(lines)
        # [original line number, or None for a line a step added; the line's text now]
        self.rows: list[list] = [[i + 1, line] for i, line in enumerate(lines)]

    def index(self, n: int) -> int:
        for i, row in enumerate(self.rows):
            if row[0] == n:
                return i
        raise SetupError(f"{self.rel} has no line {n} (it held {len(self.original)} lines)")

    def now(self) -> list[str]:
        return [row[1] for row in self.rows]

    def save(self) -> None:
        _write(self.path, "".join(line + "\n" for line in self.now()))


@dataclass
class Result:
    """A run's exit code and its stdout and stderr, captured as bytes."""

    exit: int
    stdout_bytes: bytes
    stderr_bytes: bytes

    @property
    def stdout(self) -> str:
        return self.stdout_bytes.decode("utf-8", errors="replace")

    @property
    def stderr(self) -> str:
        return self.stderr_bytes.decode("utf-8", errors="replace")

    @property
    def lines(self) -> list[str]:
        return self.stdout.splitlines()


class Case:
    """The state of one case: <tmp>, <P> and the files its steps edit."""

    def __init__(self, tmp: Path, monkeypatch):
        self.tmp = tmp
        self.root = tmp / "docs" / "prd" / "orders"
        self.monkeypatch = monkeypatch
        self._files: dict[str, _File] = {}

    def file(self, rel: str) -> _File:
        if rel not in self._files:
            self._files[rel] = _File(self.root / rel, rel)
        return self._files[rel]

    def write(self, rel: str, data: str | bytes) -> None:
        """Write the file `rel` whole; a later step reads its line numbers from this text."""
        self._files.pop(rel, None)
        _write(self.root / rel, data)

    def run(self) -> Result:
        """`python <repo>/prd-toolkit/scripts/prd_lint.py docs/prd/orders`, in <tmp>."""
        proc = subprocess.run(
            [sys.executable, str(LINT), ORDERS],
            cwd=self.tmp,
            env=subprocess_env(),
            stdin=subprocess.DEVNULL,
            capture_output=True,
            timeout=RUN_TIMEOUT,
        )
        return Result(proc.returncode, proc.stdout, proc.stderr)


# -- the steps the header of test-cases/stacks.yaml names ------------------------------------------


def S0(case: Case) -> None:
    """Write each entry of fixture lint-cli/orders to <P>/<key>, and set PRD_PLUGINS_FILE to the
    absolute path of fixture lint-cli/plugins_superpowers."""
    for key, text in _load_yaml(FIXTURES / "lint-cli" / "orders.yaml").items():
        _write(case.root / key, text)
    plugins = FIXTURES / "lint-cli" / "plugins_superpowers.json"
    if not plugins.is_file():
        raise SetupError(f"fixture lint-cli/plugins_superpowers is missing: {plugins}")
    case.monkeypatch.setenv("PRD_PLUGINS_FILE", str(plugins))


def insert_after(rel: str, n: int, *lines, becomes: int | None = None):
    """"insert X after line N of F": X directly after that line, every other line kept. `becomes` is
    the line the step says the first inserted line becomes."""

    def step(case: Case) -> None:
        f = case.file(rel)
        i = f.index(n)
        new = [_text(line) for line in lines]
        f.rows[i + 1:i + 1] = [[None, line] for line in new]
        f.save()
        if becomes is not None and i + 2 != becomes:
            raise SetupError(f"{rel}: {new[0]!r} became line {i + 2}, not line {becomes}")

    return step


def replace(rel: str, n: int, text):
    """"replace line N of F with X": every other line kept."""

    def step(case: Case) -> None:
        f = case.file(rel)
        f.rows[f.index(n)][1] = _text(text)
        f.save()

    return step


def append(rel: str, *lines, so: tuple[str, int] | None = None):
    """"append X to F": each line and a newline after F's final newline. `so` is (text, N): the line
    the step says holds that text once it is done."""

    def step(case: Case) -> None:
        f = case.file(rel)
        f.rows.extend([None, _text(line)] for line in lines)
        f.save()
        if so is not None:
            text, n = so
            now = f.now()
            if len(now) < n or now[n - 1] != text:
                got = now[n - 1] if len(now) >= n else None
                raise SetupError(f"{rel}: line {n} is {got!r}, not {text!r}")

    return step


def write_lines(rel: str, *lines):
    """Write F "with the one line X" or "as the lines …": each line and a newline."""

    def step(case: Case) -> None:
        case.write(rel, "".join(_text(line) + "\n" for line in lines))

    return step


def write_text(rel: str, key: str):
    """Write F "with texts.<key>": that string, which ends in a newline already."""

    def step(case: Case) -> None:
        case.write(rel, _text(T(key)))

    return step


def write_bytes(rel: str, data: bytes):
    """Write F with exactly those bytes."""

    def step(case: Case) -> None:
        case.write(rel, data)

    return step


def F3(case: Case) -> None:
    """Insert the line `format: 3` after line 2 of prd.md, so it becomes line 3 and the heading of
    section 1 is line 13."""
    insert_after("prd.md", 2, "format: 3", becomes=3)(case)
    now = case.file("prd.md").now()
    if len(now) < 13 or not now[12].startswith("## 1."):
        got = now[12] if len(now) >= 13 else None
        raise SetupError(f"prd.md: line 13 is {got!r} after F3, not the heading of section 1")


def MS(becomes: int):
    """Insert the line `- Main stack: python` after line 14 of prd.md (`- Language: Python 3.12`).
    `becomes` is the line the header gives it: 16 when an earlier step of the case inserted a line
    into the frontmatter, 15 when none did."""

    def step(case: Case) -> None:
        f = case.file("prd.md")
        if len(f.original) < 14 or f.original[13] != "- Language: Python 3.12":
            got = f.original[13] if len(f.original) >= 14 else None
            raise SetupError(f"prd.md: line 14 is {got!r}, not '- Language: Python 3.12'")
        insert_after("prd.md", 14, "- Main stack: python", becomes=becomes)(case)

    return step


PY = write_text("stacks/python.md", "python")
GO = write_text("stacks/go.md", "go")
GM = write_text("stacks/go.md", "go_main")

# ST = S0, F3, MS, PY, GO, in that order; after F3 the Main stack line is line 16.
ST = (S0, F3, MS(16), PY, GO)


# -- the fixture that builds a case's state --------------------------------------------------------


def _require_no_git_checkout(tmp: Path) -> None:
    """The precondition of every stacks case: <tmp> lies in no git checkout."""
    proc = subprocess.run(
        ["git", "rev-parse", "--show-toplevel"],
        cwd=tmp,
        env=subprocess_env(),
        stdin=subprocess.DEVNULL,
        capture_output=True,
        timeout=RUN_TIMEOUT,
    )
    if proc.returncode == 0:
        raise SetupError(
            f"precondition: `git rev-parse --show-toplevel` exits 0 in {tmp}, "
            "so the test's tmp_path lies inside a git checkout"
        )


@pytest.fixture
def stacks_case(request, tmp_path, monkeypatch) -> Case:
    """The case's state under <tmp>, built by its setup steps in the order it lists them."""
    case = Case(tmp_path, monkeypatch)
    _require_no_git_checkout(tmp_path)
    for step in request.param:
        step(case)
    return case


def given(*steps):
    """Mark a test with its case's `setup:` list; the `stacks_case` fixture runs the steps. A tuple
    of steps (ST) stands for its steps, in place."""
    flat = []
    for step in steps:
        flat.extend(step if isinstance(step, tuple) else [step])
    return pytest.mark.parametrize("stacks_case", [tuple(flat)], indirect=True, ids=["case"])


# -- the expect.output keys (testing.md, Harness, Assertions) --------------------------------------


def _show(r: Result) -> str:
    return f"\nexit: {r.exit}\nstdout:\n{r.stdout}\nstderr:\n{r.stderr}"


def check(
    r: Result,
    *,
    exit: int | None = None,
    exact_lines: list[str] | None = None,
    any_order_exact: list[str] | None = None,
    stdout: str | None = None,
    not_contains: str | list[str] | None = None,
    stderr: str | None = None,
) -> None:
    """Assert a case's expect.output: `exit`; `stdout_exact_lines` (exact_lines);
    `stdout_lines_any_order_exact` (any_order_exact); `stdout` and `stderr`, byte for byte;
    `stdout_not_contains` (not_contains)."""
    if exit is not None:
        assert r.exit == exit, f"exit {r.exit}, expected {exit}" + _show(r)
    if exact_lines is not None:
        assert r.lines == exact_lines, f"stdout lines are not exactly {exact_lines!r}" + _show(r)
    if any_order_exact is not None:
        assert sorted(r.lines) == sorted(any_order_exact), (
            f"stdout lines are not, in any order, exactly {any_order_exact!r}" + _show(r)
        )
    if stdout is not None:
        assert r.stdout_bytes == stdout.encode("utf-8"), f"stdout is not {stdout!r}" + _show(r)
    if not_contains is not None:
        for s in [not_contains] if isinstance(not_contains, str) else not_contains:
            assert s not in r.stdout, f"stdout holds {s!r}" + _show(r)
    if stderr is not None:
        assert r.stderr_bytes == stderr.encode("utf-8"), f"stderr is not {stderr!r}" + _show(r)
