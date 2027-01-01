"""Shared helper of the stacks black-box tests (docs/prd/prd-toolkit/test-cases/stacks.yaml).

Everything here follows docs/prd/prd-toolkit/testing.md (Harness, Fixtures, the stacks paragraph of
Setup steps) and the conventions at the top of test-cases/stacks.yaml. It defines every step the
stacks cases use, S0 included, and imports nothing from another area's support file.

- <tmp> is the test's tmp_path, a folder in no git checkout unless the case's setup holds GI; <P> is
  <tmp>/docs/prd/orders, and a file a step names is relative to <P>.
- S0 writes each entry of fixture lint-cli/orders to <P>/<key> and sets PRD_PLUGINS_FILE to the
  absolute path of fixture lint-cli/plugins_superpowers.
- "line N of F" is line N of F as S0 (or GO, for stacks/go.md) wrote it, before any other step of
  the case, so every edit of a file is addressed by its original line numbers.
- Every text a step writes is written as UTF-8 with no newline translation, and every line a step
  writes, inserts, replaces or appends ends in a newline.
- A setup step that cannot be done raises SetupError inside the `stacks_case` fixture, so the test
  ends as an error, not a failure.
- Every run is `python <repo>/prd-toolkit/scripts/prd_lint.py docs/prd/orders`, a status command
  `python STATUS …`, STATUS being <repo>/prd-toolkit/scripts/prd_status.py, a context command
  `python CTX …`, CTX being <repo>/prd-toolkit/scripts/prd_context.py, or a stacks command
  `python STACKS …`, STACKS being <repo>/prd-toolkit/scripts/prd_stacks.py, with the test's own
  interpreter (or `LAUNCHER …`, LAUNCHER being <repo>/prd-toolkit/scripts/prd, run as a program without
  LAUNCHER_DROPPED_ENV), <tmp> (or the folder under it the case's `cwd` names) as its working directory, an
  empty standard input and the Subprocess
  environment minus GIT_DIR, GIT_WORK_TREE, GIT_INDEX_FILE and GIT_COMMON_DIR, with PRD_PLUGINS_FILE
  as S0 set it; before the first step the fixture checks that `git rev-parse --show-toplevel`, run
  in <tmp> with that environment, exits other than 0, unless the case's setup holds GI.
"""
from __future__ import annotations

import json
import os
import shlex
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
STATUS = REPO / "prd-toolkit" / "scripts" / "prd_status.py"
CTX = REPO / "prd-toolkit" / "scripts" / "prd_context.py"
STACKS = REPO / "prd-toolkit" / "scripts" / "prd_stacks.py"
LAUNCHER = REPO / "prd-toolkit" / "scripts" / "prd"
ORDERS ="docs/prd/orders"

# testing.md, Harness, Subprocess environment: the runner's environment minus these, and minus the
# four git variables as well (the stacks paragraph).
DROPPED_ENV = (
    "PYTHONIOENCODING", "PYTHONPATH", "PYTHONHOME", "PRD_LINT_CI", "PRD_HELP_DIR", "PRD_IDS_IDENTITY",
    "GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR",
)
# The header of test-cases/stacks.yaml, LAUNCHER: a run of the launcher goes without these as well.
LAUNCHER_DROPPED_ENV = (
    "UV_PYTHON", "CONDA_PREFIX", "VIRTUAL_ENV", "PRD_CALLER_PATH", "PRD_CALLER_VIRTUAL_ENV",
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
        return self._run([sys.executable, str(LINT), ORDERS])

    def status(self, command: str) -> Result:
        """A case's `python STATUS …` command, in <tmp>, on the same terms as a lint run."""
        words = shlex.split(command)
        if words[:2] != ["python", "STATUS"]:
            raise ValueError(f"not a status command: {command!r}")
        return self._run([sys.executable, str(STATUS), *words[2:]])

    def context(self, command: str) -> Result:
        """A case's `python CTX …` command, split at its spaces, in <tmp>, on the same terms."""
        words = command.split(" ")
        if words[:2] != ["python", "CTX"]:
            raise ValueError(f"not a context command: {command!r}")
        return self._run([sys.executable, str(CTX), *words[2:]])

    def stacks(
        self,
        command: str,
        *,
        env: dict[str, str] | None = None,
        timeout: float | None = None,
        cwd: Path | None = None,
    ) -> Result:
        """A case's `python STACKS …` command, split at its spaces, in <tmp>, on the same terms. `env` is
        the case's own `env:` (with the run's own added), for this run alone; `timeout` is how many
        seconds the test waits for the run to end, RUN_TIMEOUT when the PRD names none; `cwd` is the
        case's `cwd:` when it names a folder under <tmp>."""
        words = command.split(" ")
        if words[:2] != ["python", "STACKS"]:
            raise ValueError(f"not a stacks command: {command!r}")
        return self._run([sys.executable, str(STACKS), *words[2:]], env=env, timeout=timeout, cwd=cwd)

    def launcher(self, command: str, *, env: dict[str, str] | None = None) -> Result:
        """A case's `LAUNCHER …` command, split at its spaces, in <tmp>, the launcher run as a program
        with the real uv, on the same terms less LAUNCHER_DROPPED_ENV; `env` is the case's own `env:`
        with the run's own added."""
        words = command.split(" ")
        if words[0] != "LAUNCHER":
            raise ValueError(f"not a launcher command: {command!r}")
        return self._run([str(LAUNCHER), *words[1:]], env=env, drop=LAUNCHER_DROPPED_ENV)

    @property
    def tools(self) -> Path:
        """TOOLS: the absolute path of <tmp>/tools, the folder step SH writes its programs in."""
        return self.tmp / "tools"

    def path(self, *entries: str) -> str:
        """A PATH a case's `env:` writes as the names TKBIN, TOOLS and PATH0 joined by `:`."""
        values = {
            "TKBIN": str(Path(sys.prefix) / "bin"),
            "TOOLS": str(self.tools),
            "PATH0": subprocess_env()["PATH"],
        }
        return ":".join(values[name] for name in entries)

    @property
    def rtmp(self) -> Path:
        """RTMP: <tmp> resolved with its symbolic links followed."""
        return self.tmp.resolve()

    def snapshot(self) -> dict[str, bytes]:
        """The bytes of every file under <tmp>, by its path relative to <tmp>."""
        return {
            path.relative_to(self.tmp).as_posix(): path.read_bytes()
            for path in self.tmp.rglob("*")
            if path.is_file()
        }

    def _run(
        self,
        argv: list[str],
        *,
        env: dict[str, str] | None = None,
        timeout: float | None = None,
        cwd: Path | None = None,
        drop: tuple[str, ...] = (),
    ) -> Result:
        base = {name: value for name, value in subprocess_env().items() if name not in drop}
        proc = subprocess.run(
            argv,
            cwd=self.tmp if cwd is None else cwd,
            env={**base, **(env or {})},
            stdin=subprocess.DEVNULL,
            capture_output=True,
            timeout=RUN_TIMEOUT if timeout is None else timeout,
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


def insert_after(rel: str, n: int, *lines, becomes: int | None = None, was: str | None = None):
    """"insert X after line N of F": X directly after that line, every other line kept. `becomes` is
    the line the step says the first inserted line becomes; `was` is the text line N holds, when the
    step says what it holds."""

    def step(case: Case) -> None:
        f = case.file(rel)
        if was is not None:
            _require_was(f, n, was)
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


def _require_was(f: _File, n: int, was: str) -> None:
    """The line the step edits holds what the step or the file's header says it holds."""
    got = f.now()[f.index(n)]
    if got != was:
        raise SetupError(f"{f.rel}: line {n} is {got!r}, not {was!r}")


def replace_with(rel: str, n: int, *lines, was: str):
    """"replace line N of F with X" or "with the … lines X, Y, …": `was` is the text line N holds
    before the step."""

    def step(case: Case) -> None:
        f = case.file(rel)
        _require_was(f, n, was)
        i = f.index(n)
        new = [_text(line) for line in lines]
        f.rows[i:i + 1] = [[n if k == 0 else None, line] for k, line in enumerate(new)]
        f.save()

    return step


def delete(rel: str, n: int, *, was: str):
    """"delete line N of F": the line, which holds `was`, and its newline."""

    def step(case: Case) -> None:
        f = case.file(rel)
        _require_was(f, n, was)
        del f.rows[f.index(n)]
        f.save()

    return step


def delete_lines(rel: str, first: int, *was, then: str):
    """"delete lines N to M of F": the lines from line `first` on, which hold `was` (texts, in order),
    and their newlines, so that `then` is line `first` once the step is done."""

    def step(case: Case) -> None:
        f = case.file(rel)
        for k, text in enumerate(was):
            _require_was(f, first + k, text)
        for k in range(len(was)):
            del f.rows[f.index(first + k)]
        f.save()
        now = f.now()
        if len(now) < first or now[first - 1] != then:
            got = now[first - 1] if len(now) >= first else None
            raise SetupError(f"{rel}: line {first} is {got!r}, not {then!r}")

    return step


def now_holds(rel: str, first: int, *lines: str):
    """The state a step says it leaves: F's lines from line `first` on are now `lines`. It edits nothing."""

    def step(case: Case) -> None:
        got = case.file(rel).now()[first - 1:first - 1 + len(lines)]
        if got != list(lines):
            raise SetupError(f"{rel}: the lines from line {first} are {got!r}, not {list(lines)!r}")

    return step


def delete_from(rel: str, heading: str, upto: str):
    """"delete the lines of F from `heading` up to, not including, `upto`": each names a line by its
    whole text, which F holds exactly once."""

    def step(case: Case) -> None:
        f = case.file(rel)
        now = f.now()
        for text in (heading, upto):
            if now.count(text) != 1:
                raise SetupError(f"{rel} holds the line {text!r} {now.count(text)} times, not once")
        start, end = now.index(heading), now.index(upto)
        if start >= end:
            raise SetupError(f"{rel}: {heading!r} does not stand above {upto!r}")
        del f.rows[start:end]
        f.save()

    return step


def crlf_with_trailing_space(rel: str, n: int, space: str):
    """"write F again as bytes: its text as S0 wrote it, with \\r\\n in place of each \\n", and with
    `space` put directly before the \\r\\n of line `n`. No other step of the case edits F."""

    def step(case: Case) -> None:
        path = case.root / rel
        if not path.is_file():
            raise SetupError(f"{rel} is missing")
        lines = path.read_bytes().decode("utf-8").split("\n")
        if len(lines) <= n or any("\r" in line for line in lines):
            raise SetupError(f"{rel}: no line {n} that ends in a newline, or a \\r already in the file")
        lines[n - 1] += space
        case.write(rel, "\r\n".join(lines).encode("utf-8"))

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

# BN, BL, BM: line 25 of stacks/go.md, the Built row of FR-001 as GO wrote it, replaced.
GO_BUILT_ROW = "| FR-001 | verified | 9c1e04a77b2f | 4b57c73b |"
BN = replace_with("stacks/go.md", 25, T("l_built_now"), was=GO_BUILT_ROW)
BL = replace_with("stacks/go.md", 25, T("l_built_live"), was=GO_BUILT_ROW)
BM = replace_with("stacks/go.md", 25, T("l_built_missing"), was=GO_BUILT_ROW)
AD = write_text("stacks/ada.md", "ada")
# BB: the same step as BN, with the row whose Status is `built`.
BB = replace_with("stacks/go.md", 25, T("l_built_built"), was=GO_BUILT_ROW)
# BG: the same step, with the row whose Digest is FR-001's digest in go once T5 and CG are done.
BG = replace_with("stacks/go.md", 25, T("l_built_go5"), was=GO_BUILT_ROW)

# T5: line 16 of features/import.md, the Tests: line of FR-001, names T-001.5 as well.
IMPORT_TESTS_LINE = (
    "Tests: T-001.1 [integration], T-001.2 [integration], T-001.3 [unit], T-001.4 [acceptance]"
    "  (test-cases/import.yaml)"
)
T5 = replace_with("features/import.md", 16, T("l_tests_5"), was=IMPORT_TESTS_LINE)

# T6: the same line names T-001.5 and T-001.6.
T6 = replace_with("features/import.md", 16, T("l_tests_6"), was=IMPORT_TESTS_LINE)


def T6W(case: Case) -> None:
    """Replace line 16 of features/import.md with the two lines of texts.l_tests_6_two, so they are its
    lines 16 and 17 and its `Traces:` line is line 18."""
    rel = "features/import.md"
    lines = _text(T("l_tests_6_two")).split("\n")
    if lines.pop() != "" or len(lines) != 2:
        raise SetupError("texts.l_tests_6_two is not two lines, each ending in a newline")
    replace_with(rel, 16, *lines, was=IMPORT_TESTS_LINE)(case)
    now = case.file(rel).now()
    if not now[15].endswith("T-001.5 [integration],"):
        raise SetupError(f"{rel}: line 16 is {now[15]!r} after T6W")
    if now[16] != "  T-001.6 [integration]  (test-cases/import.yaml)":
        raise SetupError(f"{rel}: line 17 is {now[16]!r} after T6W")
    if len(now) < 18 or not now[17].startswith("Traces:"):
        raise SetupError(f"{rel}: line 18 is not the `Traces:` line after T6W")


# CP, CG and CR: the test case T-001.5 appended to test-cases/import.yaml, which S0 wrote with 71
# lines: an empty line and 17 lines, lines 72 to 89 of the file.
IMPORT_CASES_LINES = 71
CASE_5_LINES = 18
CASE_5_OUTPUT = "    output: {status: ok, inserted: 1, skipped: 0}"


def _case_5(key: str, stack: str):
    """Append texts.<key>. Each line it adds keeps its line number, since a later step names line 85
    of test-cases/import.yaml as this step wrote it."""

    def step(case: Case) -> None:
        rel = "test-cases/import.yaml"
        f = case.file(rel)
        if len(f.now()) != IMPORT_CASES_LINES:
            raise SetupError(f"{rel} holds {len(f.now())} lines before {key}, not {IMPORT_CASES_LINES}")
        text = _text(T(key))
        lines = text.split("\n")
        if lines.pop() != "" or len(lines) != CASE_5_LINES:
            raise SetupError(f"texts.{key} is not {CASE_5_LINES} lines, each ending in a newline")
        f.rows.extend([IMPORT_CASES_LINES + 1 + i, line] for i, line in enumerate(lines))
        f.save()
        for n, was in ((72, ""), (73, "T-001.5:"), (75, f"  stacks: [{stack}]"), (85, CASE_5_OUTPUT)):
            _require_was(f, n, was)

    return step


CP = _case_5("case_python", "python")
CG = _case_5("case_go", "go")
CR = _case_5("case_rust", "rust")


def CG6(case: Case) -> None:
    """Append texts.case_go6, the test case T-001.6, to test-cases/import.yaml after CP: an empty line and
    17 lines, lines 90 to 107 of the file."""
    rel = "test-cases/import.yaml"
    f = case.file(rel)
    before = IMPORT_CASES_LINES + CASE_5_LINES
    if len(f.now()) != before:
        raise SetupError(f"{rel} holds {len(f.now())} lines before CG6, not {before}")
    lines = _text(T("case_go6")).split("\n")
    if lines.pop() != "":
        raise SetupError("texts.case_go6 does not end in a newline")
    f.rows.extend([before + 1 + i, line] for i, line in enumerate(lines))
    f.save()
    if len(f.now()) != 107:
        raise SetupError(f"{rel} holds {len(f.now())} lines after CG6, not 107")
    for n, was in ((90, ""), (91, "T-001.6:"), (93, "  stacks: [go]")):
        _require_was(f, n, was)


def AM(key: str):
    """AM:k: replace the line `Not applicable: new project.` of prd.md, line 84 as S0 wrote it, with
    `See adoption.md.`, and write adoption.md with the one row texts.<key>."""

    def step(case: Case) -> None:
        replace_with("prd.md", 84, "See adoption.md.", was="Not applicable: new project.")(case)
        write_lines(
            "adoption.md",
            "# Adoption map", "", "| Area | State | Boundary |", "|---|---|---|", T(key),
        )(case)

    return step


# TG: the `Target:` line that makes go the main stack of the area api, line 3 of features/api.md, and an
# empty line after it.
TG = insert_after("features/api.md", 2, "Target: stack go", "", becomes=3, was="")

# PS, GL and SL = S0, F3, MS, PS, GL, in that order. In a case whose setup holds SL or GL, "line N of
# stacks/go.md" is line N of texts.go_levels, as GL wrote it; GL_LINES holds the lines the header (or
# a case) says stand there, and a step that names one passes it as `was`.
PS = write_text("stacks/python.md", "python_subject")
GL_LINES = {
    3: "## Profile",
    6: "- Tools: `go` 1.27 or later, `gofmt`",
    7: "- Subject: the command `go/bin/orders`",
    8: "- Build: `go build -C go -o bin/orders ./cmd/orders`",
    9: "- Test roots: `go/`",
    10: "- Runner setup: `go version`",
    12: "## Levels",
    14: "| Level | Harness command |",
    15: "|---|---|",
    16: "| unit | `go test -C go ./...` |",
    17: "| integration | `pytest tests/integration --stack go` |",
    19: "## Areas",
}


def GL(case: Case) -> None:
    """Write stacks/go.md with texts.go_levels, whose lines GL_LINES names stand where the header says."""
    write_text("stacks/go.md", "go_levels")(case)
    f = case.file("stacks/go.md")
    for n, text in GL_LINES.items():
        _require_was(f, n, text)


SL = (S0, F3, MS(16), PS, GL)


def go_line(n: int, text):
    """"replace line N of stacks/go.md with X", in a case whose setup holds SL or GL."""
    return replace_with("stacks/go.md", n, text, was=GL_LINES[n])


# The `ac:` lines the header names: line 2, 20 and 37 of test-cases/import.yaml (T-001.1, T-001.2 and
# T-001.3) and line 2 of test-cases/api.yaml (T-002.1).
AC_LINES = {
    ("import", 2): "  ac: AC-001.1",
    ("import", 20): "  ac: AC-001.2",
    ("import", 37): "  ac: AC-001.3",
    ("api", 2): "  ac: AC-002.1",
}


def stacks_key(area: str, n: int, line: str, *, becomes: int):
    """"insert the line X after line N of test-cases/<area>.yaml (the `ac:` line of …), so it becomes
    line M"."""
    return insert_after(f"test-cases/{area}.yaml", n, line, becomes=becomes, was=AC_LINES[area, n])


# VA: the seven lines it appends to operations.md, which S0 wrote with 47 lines, so they are its lines
# 48 to 54.
VA_LINES = (
    "",
    "## Variants",
    "",
    "| Variant | Stack | Deliverables | Needs |",
    "|---|---|---|---|",
    "| python | python | code | uv and Python 3.12 |",
    "| go | go | binary-linux-amd64 | Linux on Intel; the areas not yet in Go need Python |",
)
OPERATIONS_LINES = 47


def VA(case: Case) -> None:
    """Append VA_LINES to operations.md. Each keeps its line number (48 to 54), since a later step
    names line 48 or a later line of operations.md as VA wrote it."""
    f = case.file("operations.md")
    if len(f.now()) != OPERATIONS_LINES:
        raise SetupError(f"operations.md holds {len(f.now())} lines before VA, not {OPERATIONS_LINES}")
    f.rows.extend([OPERATIONS_LINES + 1 + i, line] for i, line in enumerate(VA_LINES))
    f.save()


# GA: the Areas row of api, put after line 23 of stacks/go.md (the Areas row of import), the file's
# last line as GL wrote it. SC = SL, GA, in that order.
GO_IMPORT_ROW = "| import | `go/cmd/orders/**`, `go/internal/**` |"
SC_LINES = 24


def GA(case: Case) -> None:
    """Insert texts.l_api after line 23 of stacks/go.md, so it becomes line 24 and the last line."""
    insert_after("stacks/go.md", 23, T("l_api"), becomes=SC_LINES, was=GO_IMPORT_ROW)(case)
    now = case.file("stacks/go.md").now()
    if len(now) != SC_LINES or "## Built" in now:
        raise SetupError(f"stacks/go.md holds {len(now)} lines after GA, not {SC_LINES} with no `## Built`")


SC = (*SL, GA)

# GB:built_mix: the lines the header says stand in stacks/go.md after SC and this step, 32 lines in all.
BUILT_MIX_LINES = {
    25: "",
    26: "## Built",
    27: "",
    28: "| ID | Status | Digest | Commit |",
    29: "|---|---|---|---|",
    30: "| FR-001 | verified | 2f0f47ea780c | 4b57c73b |",
    31: "| FR-002 | verified | 9c1e04a77b2f | 4b57c73b |",
    32: "| FR-003 | built | 088a758b78c4 | 4b57c73b |",
}


def GB_built_mix(case: Case) -> None:
    """Append texts.built_mix to stacks/go.md, after SC. Each line it adds keeps its line number (25 to
    32), since a later step names line 28 or line 32 of the file as this step wrote it."""
    rel = "stacks/go.md"
    f = case.file(rel)
    if len(f.now()) != SC_LINES:
        raise SetupError(f"{rel} holds {len(f.now())} lines before GB:built_mix, not {SC_LINES}")
    lines = _text(T("built_mix")).split("\n")
    if lines.pop() != "":
        raise SetupError("texts.built_mix does not end in a newline")
    f.rows.extend([SC_LINES + 1 + i, line] for i, line in enumerate(lines))
    f.save()
    now_holds(rel, 25, *BUILT_MIX_LINES.values())(case)
    if len(f.now()) != 32:
        raise SetupError(f"{rel} holds {len(f.now())} lines after GB:built_mix, not 32")


# The Status: lines the header names: line 4 of features/import.md (FR-001), and lines 4, 10 and 22 of
# features/api.md (UJ-01, FR-002 and FR-003). Every block of the fixture is live.
LIVE = "Status: live (since 1.0.0)"


def status_line(area: str, n: int, text: str):
    """"replace line N of features/<area>.md with `Status: …`"."""
    return replace_with(f"features/{area}.md", n, text, was=LIVE)


def GB(key: str, *, heading: int = SC_LINES + 2):
    """GB:k: append texts.<key> to stacks/go.md. After SC its first line, an empty one, is line 25 and its
    `## Built` heading line 26; a case that adds lines before it says where the heading stands. Each line
    it adds keeps its line number, since a later step names one as this step wrote it."""

    def step(case: Case) -> None:
        rel = "stacks/go.md"
        f = case.file(rel)
        if len(f.now()) != heading - 2:
            raise SetupError(f"{rel} holds {len(f.now())} lines before GB:{key}, not {heading - 2}")
        lines = _text(T(key)).split("\n")
        if lines.pop() != "":
            raise SetupError(f"texts.{key} does not end in a newline")
        f.rows.extend([heading - 1 + i, line] for i, line in enumerate(lines))
        f.save()
        now_holds(rel, heading - 1, "", "## Built")(case)

    return step


def _components(rel: str, key: str, heading: int):
    """Append texts.<key>, a text co_*, to F: an empty line, then `## Components`, which the step says is
    line `heading` of F once it is done."""

    def step(case: Case) -> None:
        f = case.file(rel)
        if len(f.now()) != heading - 2:
            raise SetupError(f"{rel} holds {len(f.now())} lines before texts.{key}, not {heading - 2}")
        lines = _text(T(key)).split("\n")
        if lines.pop() != "":
            raise SetupError(f"texts.{key} does not end in a newline")
        f.rows.extend([None, line] for line in lines)
        f.save()
        now_holds(rel, heading - 1, "", "## Components", "")(case)

    return step


def GB_co(key: str, *, heading: int = 26):
    """GB:k for a text co_*: append texts.<key> to stacks/go.md. Its `## Components` heading is line 26
    after SC and line 25 after SL; a case that adds lines before it says where the heading stands."""
    return _components("stacks/go.md", key, heading)


def GP(key: str, *, heading: int = 8):
    """GP:k: append texts.<key>, a text co_*, to stacks/python.md, which PS wrote with 6 lines, so its
    `## Components` heading is line 8 unless the case adds lines before it."""
    return _components("stacks/python.md", key, heading)


def replace_now(rel: str, n: int, text: str, *, was: str | None = None, starts: str | None = None):
    """"replace line N of F as <an earlier step> left it with X": the line that is line N of F now, which
    holds `was`, or starts with `starts`, before the step."""

    def step(case: Case) -> None:
        f = case.file(rel)
        now = f.now()
        got = now[n - 1] if len(now) >= n else None
        if got is None or (was is not None and got != was) or (starts is not None and not got.startswith(starts)):
            raise SetupError(f"{rel}: line {n} is {got!r}, not {was if was is not None else starts!r}")
        f.rows[n - 1][1] = text
        f.save()

    return step


# The Status: lines of UJ-01, FR-002 and FR-003 in features/api.md once TG is done.
API_STATUS_LINES_AFTER_TG = (6, 12, 24)


def A3(word: str):
    """A3:<word>: after TG, replace the Status: lines of UJ-01, FR-002 and FR-003 in features/api.md with
    `Status: <word>` each."""

    def step(case: Case) -> None:
        for n in API_STATUS_LINES_AFTER_TG:
            replace_now("features/api.md", n, f"Status: {word}", starts="Status: ")(case)

    return step


# RD: SC, then the Areas rows of reader and lines, lines 25 and 26 of stacks/go.md, and the features files
# of the two areas. A Components section that follows has its heading at line 28.
RD = (
    *SC,
    append("stacks/go.md", T("l_reader"), T("l_lines")),
    now_holds("stacks/go.md", 25, "| reader | `go/internal/reader/**` |", "| lines | `go/internal/lines/**` |"),
    write_text("features/reader.md", "reader"),
    write_text("features/lines.md", "lines"),
    now_holds("features/reader.md", 5, "### FR-010 Read a mapping", "Status: approved"),
    now_holds("features/reader.md", 24, "### FR-011 Read a list", "Status: verified"),
)


def PW(key: str):
    """PW:k: write practices.md with texts.practices followed directly by texts.<key>, in place of any
    practices.md there is."""

    def step(case: Case) -> None:
        case.write("practices.md", _text(T("practices")) + _text(T(key)))

    return step


def PL(key: str):
    """PL:k: insert texts.<key>, a `- Practices:` line, after line 10 of stacks/go.md as GL wrote it, so
    it becomes line 11. It is the last step of its setup."""
    return insert_after("stacks/go.md", 10, T(key), becomes=11, was=GL_LINES[10])


def practices_line(key: str):
    """"replace line 11 of stacks/go.md, the line PL wrote, with texts.<key>"."""

    def step(case: Case) -> None:
        f = case.file("stacks/go.md")
        now = f.now()
        if len(now) < 11 or not now[10].startswith("- Practices:"):
            got = now[10] if len(now) >= 11 else None
            raise SetupError(f"stacks/go.md: line 11 is {got!r}, not the line PL wrote")
        f.rows[10][1] = _text(T(key))
        f.save()

    return step


# SR: after TG, the `Source:` line of FR-002, directly after its Status: line, which is line 10 of
# features/api.md as S0 wrote it and line 12 after TG, so the new line is line 13.
SR = insert_after(
    "features/api.md", 10, "Source: src/orders/api.py:1 @4b57c73b", becomes=13, was=LIVE
)


# SI: the `Source:` line of FR-001, directly after its Status: line, line 4 of features/import.md, so it
# becomes line 5: python, the main stack of the area import, has then built something.
SI = insert_after(
    "features/import.md", 4, "Source: src/import.py:1 @4b57c73b", becomes=5, was=LIVE
)


def delete_file(rel: str):
    """"delete the file F"."""

    def step(case: Case) -> None:
        path = case.root / rel
        if not path.is_file():
            raise SetupError(f"{rel} is missing")
        path.unlink()

    return step


def program(name: str, text):
    """Write <tmp>/tools/<name> with `text` and give it the mode 0o755."""

    def step(case: Case) -> None:
        path = case.tools / name
        _write(path, _text(text))
        path.chmod(0o755)

    return step


def SH(name: str, key: str):
    """SH:<name>:k: write <tmp>/tools/<name> with texts.k and give it the mode 0o755."""
    return program(name, T(key))


def empty_tools_folder(case: Case) -> None:
    """"create the folder <tmp>/tools, with nothing in it"."""
    case.tools.mkdir()


def needs_tkbin(case: Case) -> None:
    """A case that names TKBIN needs sys.prefix to differ from sys.base_prefix."""
    if sys.prefix == sys.base_prefix:
        raise SetupError(f"precondition: the tests run in no virtual environment (sys.prefix is {sys.prefix})")


def GI(case: Case) -> None:
    """Run `git init -q` in <tmp>, with the environment of a run; it is the last step of its case."""
    proc = subprocess.run(
        ["git", "init", "-q"],
        cwd=case.tmp,
        env=subprocess_env(),
        stdin=subprocess.DEVNULL,
        capture_output=True,
        timeout=RUN_TIMEOUT,
    )
    if proc.returncode != 0:
        raise SetupError(f"`git init -q` exits {proc.returncode} in {case.tmp}: {proc.stderr!r}")


# -- the fixture that builds a case's state --------------------------------------------------------


def _require_no_git_checkout(tmp: Path) -> None:
    """The precondition of every stacks case whose setup holds no GI: <tmp> lies in no git checkout."""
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
    if GI not in request.param:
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


def check_files_unchanged(case: Case, before: dict[str, bytes], *, but: str | None = None) -> None:
    """The effect "every file under <tmp> holds the bytes the setup wrote, and <tmp> holds no other
    file": `before` is the snapshot taken once the setup was done. The bytes of the file `but`, when
    it is given, are not compared."""
    after = case.snapshot()
    assert sorted(after) == sorted(before), f"files under <tmp>: {sorted(after)}, not {sorted(before)}"
    changed = [rel for rel in before if rel != but and after[rel] != before[rel]]
    assert not changed, f"files whose bytes changed: {changed}"


def check_only_go_file_changed(case: Case, before: dict[str, bytes], expected: bytes) -> None:
    """stacks/go.md holds the bytes `expected`, and no other file under <tmp> changed since the snapshot
    `before` was taken."""
    rel = f"{ORDERS}/stacks/go.md"
    check_files_unchanged(case, before, but=rel)
    got = (case.tmp / rel).read_bytes()
    assert got == expected, (
        f"stacks/go.md is not as expected\nexpected:\n{expected.decode('utf-8')}\n"
        f"got:\n{got.decode('utf-8', errors='replace')}"
    )


def part_titles(r: Result) -> list[str]:
    """`pack_part_titles`: the stdout lines that start with `## `, in order."""
    return [line for line in r.lines if line.startswith("## ")]


def part_lines(r: Result, title: str) -> list[str]:
    """`pack_part_lines`: the stdout lines from `## <title>`, which stdout holds exactly once, up to,
    not including, the next line that starts with `## `, or to the end of stdout."""
    head = f"## {title}"
    lines = r.lines
    assert lines.count(head) == 1, f"stdout holds {head!r} {lines.count(head)} times" + _show(r)
    start = lines.index(head)
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")), len(lines))
    return lines[start:end]


def json_doc(r: Result) -> dict:
    """The one-line requirement of the `stdout_json*` keys: the whole stdout is one line ending in a
    newline, parsed as one JSON object."""
    out = r.stdout_bytes.decode("utf-8")
    assert out.endswith("\n") and "\n" not in out[:-1], "stdout is not one line ending in a newline" + _show(r)
    doc = json.loads(out)
    assert isinstance(doc, dict), "stdout is not a JSON object" + _show(r)
    return doc


def value_at(doc, path: str):
    """The value at a path of object keys and list indexes joined by `.`; "" is the document."""
    node = doc
    for part in path.split(".") if path else []:
        if isinstance(node, list):
            node = node[int(part)]
        else:
            assert isinstance(node, dict) and part in node, f"{path!r}: no key {part!r} in {node!r}"
            node = node[part]
    return node


def keys_at(doc, path: str) -> list[str]:
    """`stdout_json_keys_at`: the keys of the object at `path`, in order."""
    node = value_at(doc, path)
    assert isinstance(node, dict), f"{path!r} is not an object: {node!r}"
    return list(node)


def json_equal(a, b) -> bool:
    """Equality of two JSON values that keeps true and false apart from 1 and 0; the order of an
    object's keys is not compared."""
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(json_equal(a[k], b[k]) for k in a)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(json_equal(x, y) for x, y in zip(a, b))
    return isinstance(a, bool) == isinstance(b, bool) and a == b
