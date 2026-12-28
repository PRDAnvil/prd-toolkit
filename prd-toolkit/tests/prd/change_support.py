"""Shared helper of the change characterization tests (testing.md: Harness, Setup steps, the change paragraph).

Everything here comes from docs/prd/prd-toolkit/testing.md and the header of test-cases/change.yaml: the
scratch repository the steps build in a test's tmp_path, the Subprocess environment of a change case, the way a
command text becomes an argument list, the header's setup steps (G0 to GZ, R) and DRY, and the assertion keys the
change cases use.

A step that fails while the case's `setup:` is built (inside the `case` fixture) ends the test as an error; a step
that fails in a run's `setup_before`, inside the test body, raises StepError, whose message names the step and the
line or text it did not find.
"""
from __future__ import annotations

import datetime
import json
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

from status_next_support import N0, N0X, SetupError

REPO = Path(__file__).resolve().parents[3]  # tests/prd/<file> -> tests -> prd-toolkit -> the repository root
SCRIPTS_DIR = REPO / "prd-toolkit" / "scripts"
SCRIPTS = {
    "CHANGE": SCRIPTS_DIR / "prd_change.py",
    "BLOCK": SCRIPTS_DIR / "prd_block.py",
    "HOOKS": SCRIPTS_DIR / "prd_hooks.py",
}
FIXTURES = REPO / "docs" / "prd" / "prd-toolkit" / "contracts" / "fixtures"
PLUGINS_NONE = FIXTURES / "lint-cli" / "plugins_none.json"
TEXTS = yaml.safe_load((FIXTURES / "change" / "texts.yaml").read_text(encoding="utf-8"))
DRY = "dry run T-008.1, 0 open questions, 0 dismissed by quote"
ORDERS_REL = "docs/prd/orders"

# testing.md, Subprocess environment and the change paragraph: the variables a run never inherits.
_DROPPED_ENV = (
    "PYTHONIOENCODING", "PYTHONPATH", "PYTHONHOME", "PRD_LINT_CI", "PRD_HELP_DIR",
    "PRD_IDS_IDENTITY", "GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR",
)
RUN_TIMEOUT = 300  # seconds; a harness choice, so a hung script ends the test


class StepError(Exception):
    """A step could not be applied: the case's state was never built."""


class KnownFailure(Exception):
    """The known failure a case's `symptom:` describes was seen."""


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

    @property
    def lines(self) -> list[str]:
        return self.stdout.splitlines()

    @property
    def err_lines(self) -> list[str]:
        return self.stderr.splitlines()

    def __str__(self) -> str:
        return f"exit {self.exit}\nstdout: {self.stdout!r}\nstderr: {self.stderr!r}"


def subprocess_env() -> dict[str, str]:
    env = dict(os.environ)
    for name in _DROPPED_ENV:
        env.pop(name, None)
    return env


_NAME = re.compile(r"\bCHANGE\b|\bBLOCK\b|\bHOOKS\b|\bDRY\b|<tmp>|texts\.(\w+)")


def _value(match: re.Match, tmp: Path) -> str:
    word = match.group(0)
    if word in SCRIPTS:
        return str(SCRIPTS[word])
    if word == "DRY":
        return DRY
    if word == "<tmp>":
        return str(tmp)
    return TEXTS[match.group(1)]


def substitute(text: str, tmp: Path, quote: bool) -> str:
    """Replace CHANGE, BLOCK, HOOKS, DRY, <tmp> and texts.<key>, each value one word (shlex.quote) when `quote`."""
    return _NAME.sub(lambda m: shlex.quote(_value(m, tmp)) if quote else _value(m, tmp), text)


class Case:
    """<tmp>, the scratch repository, and the runs and steps of one change case."""

    def __init__(self, tmp: Path):
        self.tmp = tmp
        self.orders = tmp / ORDERS_REL
        self.dates: set[str] = set()
        # The bytes a step committed, by path from <tmp> (GY, GZ): "byte-identical to the file GY committed".
        self.committed: dict[str, dict[str, bytes]] = {}
        # The ID ledger steps (LL to LW): the SHAs they name (<LL>, <LR>, <LU>, <L2>), <tmp2>, and the folder
        # LW puts first on PATH for the case's runs.
        self.shas: dict[str, str] = {}
        self._tmp2: Path | None = None
        self._tmp2_factory = None
        self.run_path: Path | None = None
        # The rows a landing step names (<FB>), by step name.
        self.rows: dict[str, str] = {}
        # The trunk steps: once FT has run, each prd.md line number a later step states is one more than it says.
        self.line_shift = 0
        self._note_date()

    @property
    def tmp2(self) -> Path:
        """<tmp2>: a second empty folder, outside <tmp>, from pytest's tmp_path_factory."""
        if self._tmp2 is None:
            if self._tmp2_factory is None:
                raise StepError("<tmp2> needs the case fixture's tmp_path_factory")
            self._tmp2 = self._tmp2_factory.mktemp("tmp2")
        return self._tmp2

    def _note_date(self) -> None:
        self.dates.add(datetime.date.today().isoformat())

    def path(self, rel: str) -> Path:
        """A step's path: inside <tmp>/docs/prd/orders unless it starts with <tmp>."""
        if rel.startswith("<tmp>/"):
            return self.tmp / rel[len("<tmp>/"):]
        return self.orders / rel

    def _exec(self, words: list[str], cwd: Path | None) -> Result:
        if words and words[0] == "python":
            words = [sys.executable, *words[1:]]
        self._note_date()
        proc = subprocess.run(words, cwd=cwd or self.tmp, env=subprocess_env(), capture_output=True,
                              timeout=RUN_TIMEOUT)
        self._note_date()
        return Result(proc.returncode, proc.stdout, proc.stderr)

    def run(self, command: str, cwd: Path | None = None) -> Result:
        """A case's `command:` or a `runs:` entry: names replaced, split with shlex.split, run with no shell."""
        return self._exec(shlex.split(substitute(command, self.tmp, quote=True)), cwd)

    def argv(self, items: list[str], cwd: Path | None = None) -> Result:
        """An `argv:` list: each item with the names replaced and not split again."""
        return self._exec([substitute(item, self.tmp, quote=False) for item in items], cwd)

    def git(self, *args: str) -> Result:
        return self._exec(["git", *args], None)

    def steps(self, *steps) -> None:
        """A run's `setup_before`: each step in order, inside the test body."""
        for step in steps:
            try:
                step(self)
            except SetupError as exc:
                raise StepError(f"{label(step)}: {exc}") from exc

    def today(self, text: str) -> list[str]:
        """`text` with <today> as each date taken just before or just after a run of the case."""
        return [text.replace("<today>", day) for day in sorted(self.dates)]


# -- snapshots ("unchanged", "no file changes") --

def snapshot(root: Path, skip_git: bool = True) -> dict[str, bytes]:
    """Every file under `root`, by relative path, leaving out `root/.git/`."""
    files: dict[str, bytes] = {}
    for dirpath, dirnames, filenames in os.walk(root):
        here = Path(dirpath)
        if skip_git and here == root and ".git" in dirnames:
            dirnames.remove(".git")
        for name in filenames:
            path = here / name
            files[path.relative_to(root).as_posix()] = path.read_bytes()
    return files


def diff(before: dict[str, bytes], after: dict[str, bytes]) -> list[str]:
    return sorted(k for k in before.keys() | after.keys() if before.get(k) != after.get(k))


# -- assertion keys (testing.md, Harness, Assertions) --

def stdout_is(r: Result, text: str) -> None:
    assert r.out == text.encode("utf-8"), str(r)


def stderr_is(r: Result, text: str) -> None:
    assert r.err == text.encode("utf-8"), str(r)


def exit_is(r: Result, code: int) -> None:
    assert r.exit == code, str(r)


def stderr_first_line_starts(r: Result, text: str) -> None:
    assert r.err_lines and r.err_lines[0].startswith(text), str(r)


def stderr_single_line_starts(r: Result, text: str) -> None:
    assert len(r.err_lines) == 1 and r.err_lines[0].startswith(text), str(r)


def stdout_contains_line(r: Result, line: str) -> None:
    assert line in r.lines, f"no stdout line {line!r}\n{r}"


def stdout_contains(r: Result, texts) -> None:
    for text in [texts] if isinstance(texts, str) else texts:
        assert text in r.stdout, f"stdout lacks {text!r}\n{r}"


def stdout_not_contains(r: Result, texts) -> None:
    for text in [texts] if isinstance(texts, str) else texts:
        assert text not in r.stdout, f"stdout holds {text!r}\n{r}"


def in_relative_order(lines: list[str], wanted: list[str]) -> bool:
    """Each wanted line, whole, after the one before it, other lines allowed between."""
    at = 0
    for line in wanted:
        try:
            at = lines.index(line, at) + 1
        except ValueError:
            return False
    return True


def stdout_lines_in_this_relative_order(r: Result, wanted: list[str]) -> None:
    assert in_relative_order(r.lines, wanted), f"lines {wanted!r} not in this order\n{r}"


def one_json_line(r: Result) -> dict:
    """The whole stdout is one line ending in a newline, parsed as one JSON object."""
    assert r.stdout.endswith("\n") and len(r.lines) == 1, f"stdout is not one line\n{r}"
    doc = json.loads(r.stdout)
    assert isinstance(doc, dict), f"stdout is not a JSON object\n{r}"
    return doc


def stdout_json(r: Result, mapping: dict) -> None:
    assert one_json_line(r) == mapping, str(r)


# -- steps --

def label(step) -> str:
    return getattr(step, "label", getattr(step, "__name__", repr(step)))


def named(name: str):
    def wrap(fn):
        fn.label = name
        return fn
    return wrap


def _read(path: Path) -> list[str]:
    if not path.is_file():
        raise StepError(f"{path} does not exist")
    return path.read_bytes().decode("utf-8").split("\n")


def _write_lines(path: Path, lines: list[str]) -> None:
    path.write_bytes("\n".join(lines).encode("utf-8"))


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("utf-8"))


def _section(lines: list[str], heading: str, name: str) -> tuple[int, int]:
    """The 0-based line range under a `## ` heading, up to the next `## ` heading."""
    found = [i for i, line in enumerate(lines) if line == heading]
    if len(found) != 1:
        raise StepError(f"{name}: expected one line {heading!r}, found {len(found)}")
    start = found[0] + 1
    for j in range(start, len(lines)):
        if lines[j].startswith("## "):
            return start, j
    return start, len(lines)


def line_becomes(rel: str, n: int, old: str, new: str, name: str | None = None):
    """Line `n` of `rel`, which must be `old`, becomes `new`."""
    step_name = name or f"{rel} line {n} becomes {new!r}"

    @named(step_name)
    def step(c: Case) -> None:
        path = c.path(rel)
        lines = _read(path)
        if len(lines) < n or lines[n - 1] != old:
            got = lines[n - 1] if len(lines) >= n else None
            raise StepError(f"{step_name}: line {n} of {rel} is {got!r}, not {old!r}")
        lines[n - 1] = new
        _write_lines(path, lines)
    return step


def text_in_line(rel: str, n: int, old: str, new: str, name: str | None = None):
    """In line `n` of `rel`, the text `old` (found once) becomes `new`."""
    step_name = name or f"{rel} line {n}: {old!r} becomes {new!r}"

    @named(step_name)
    def step(c: Case) -> None:
        path = c.path(rel)
        lines = _read(path)
        if len(lines) < n or lines[n - 1].count(old) != 1:
            got = lines[n - 1] if len(lines) >= n else None
            raise StepError(f"{step_name}: line {n} of {rel} ({got!r}) does not hold {old!r} once")
        lines[n - 1] = lines[n - 1].replace(old, new)
        _write_lines(path, lines)
    return step


def text_in_section(rel: str, heading: str, old: str, new: str, name: str):
    """Under `heading`, the one line holding `old` has it replaced by `new`."""
    @named(name)
    def step(c: Case) -> None:
        path = c.path(rel)
        lines = _read(path)
        start, end = _section(lines, heading, name)
        hits = [i for i in range(start, end) if old in lines[i]]
        if len(hits) != 1:
            raise StepError(f"{name}: {len(hits)} lines under {heading!r} hold {old!r}")
        lines[hits[0]] = lines[hits[0]].replace(old, new)
        _write_lines(path, lines)
    return step


def line_in_section(rel: str, heading: str, old: str, new: str, name: str):
    """Under `heading`, the one line that is `old` becomes `new`."""
    @named(name)
    def step(c: Case) -> None:
        path = c.path(rel)
        lines = _read(path)
        start, end = _section(lines, heading, name)
        hits = [i for i in range(start, end) if lines[i] == old]
        if len(hits) != 1:
            raise StepError(f"{name}: {len(hits)} lines under {heading!r} are {old!r}")
        lines[hits[0]] = new
        _write_lines(path, lines)
    return step


def text_in_yaml_entry(rel: str, key: str, old: str, new: str, name: str):
    """In the top-level entry `key:` of a YAML file, the one line holding `old` has it replaced by `new`."""
    @named(name)
    def step(c: Case) -> None:
        path = c.path(rel)
        lines = _read(path)
        if lines.count(f"{key}:") != 1:
            raise StepError(f"{name}: {rel} has no one line {key + ':'!r}")
        start = lines.index(f"{key}:") + 1
        end = next((j for j in range(start, len(lines)) if lines[j] and not lines[j][0].isspace()), len(lines))
        hits = [i for i in range(start, end) if old in lines[i]]
        if len(hits) != 1:
            raise StepError(f"{name}: {len(hits)} lines of {key} hold {old!r}")
        lines[hits[0]] = lines[hits[0]].replace(old, new)
        _write_lines(path, lines)
    return step


def insert_after(rel: str, n: int, new: str, expect: str | None = None, name: str | None = None):
    """Insert the line `new` after line `n` of `rel` (which must be `expect` when given)."""
    step_name = name or f"{rel}: insert after line {n} the line {new!r}"

    @named(step_name)
    def step(c: Case) -> None:
        path = c.path(rel)
        lines = _read(path)
        if len(lines) < n or (expect is not None and lines[n - 1] != expect):
            got = lines[n - 1] if len(lines) >= n else None
            raise StepError(f"{step_name}: line {n} of {rel} is {got!r}, not {expect!r}")
        lines.insert(n, new)
        _write_lines(path, lines)
    return step


def append(rel: str, *new: str, name: str | None = None):
    """Append each line to `rel`, each ending in a newline (a last line with no newline is ended first)."""
    step_name = name or f"append to {rel} the lines {list(new)!r}"

    @named(step_name)
    def step(c: Case) -> None:
        path = c.path(rel)
        if not path.is_file():
            raise StepError(f"{step_name}: {path} does not exist")
        text = path.read_bytes().decode("utf-8")
        if text and not text.endswith("\n"):
            text += "\n"
        path.write_bytes((text + "".join(line + "\n" for line in new)).encode("utf-8"))
    return step


def write(rel: str, *new: str, name: str | None = None):
    """Write `rel` with these lines, each ending in a newline, creating its folder."""
    step_name = name or f"write {rel} with the lines {list(new)!r}"

    @named(step_name)
    def step(c: Case) -> None:
        write_text(c.path(rel), "".join(line + "\n" for line in new))
    return step


def delete(rel: str, name: str | None = None):
    step_name = name or f"delete {rel}"

    @named(step_name)
    def step(c: Case) -> None:
        path = c.path(rel)
        if not path.is_file():
            raise StepError(f"{step_name}: {path} does not exist")
        path.unlink()
    return step


def command(text: str, name: str | None = None):
    """A step that runs a command (git or python) in <tmp>; it must exit 0."""
    step_name = name or f"run `{text}`"

    @named(step_name)
    def step(c: Case) -> None:
        r = c.run(text)
        if r.exit != 0:
            raise StepError(f"{step_name} exited {r.exit}: {r.stderr.strip()}")
    return step


def _git_settings(c: Case, hooks_off: bool) -> None:
    settings = [("user.name", "Sample"), ("user.email", "sample@example.com"), ("commit.gpgsign", "false")]
    if hooks_off:
        settings.append(("core.hooksPath", "/dev/null"))
    for key, value in settings:
        _git_ok(c, "G0", "config", key, value)
    _git_ok(c, "G0", "add", "-A")
    _git_ok(c, "G0", "commit", "-q", "-m", "base")


def _git_ok(c: Case, name: str, *args: str) -> None:
    r = c.git(*args)
    if r.exit != 0:
        raise StepError(f"{name}: git {' '.join(args)} exited {r.exit}: {r.stderr.strip()}")


# -- the header's steps (test-cases/change.yaml) --

def _note_head(c: Case, name: str) -> None:
    """Keep the SHA of HEAD as the commit step `name` made (`HEAD is the commit G0 made`)."""
    r = c.git("rev-parse", "--verify", "HEAD")
    if r.exit != 0:
        raise StepError(f"{name}: git rev-parse HEAD exited {r.exit}: {r.stderr.strip()}")
    c.shas[name] = r.stdout.strip()


@named("G0")
def G0(c: Case) -> None:
    N0(c.tmp)
    _git_settings(c, hooks_off=True)
    _note_head(c, "G0")


@named("G0N")
def G0N(c: Case) -> None:
    N0(c.tmp)
    _git_settings(c, hooks_off=False)
    _note_head(c, "G0N")


@named("GC")
def GC(c: Case) -> None:
    _git_ok(c, "GC", "add", "-A")
    _git_ok(c, "GC", "commit", "-q", "-m", "edit")
    _note_head(c, "GC")


GQ = line_becomes("prd.md", 4, "status: Approved", "status: In review", name="GQ")

_GA_FEATURES = append(
    "features/import.md", "", "### FR-008 Refuse an empty file", "Status: approved", "Acceptance (EARS):",
    "- AC-008.1 If the import file is empty, the importer shall exit 2.", "Errors: -",
    "Tests: T-008.1 [integration]  (test-cases/import.yaml)", name="GA (features/import.md)")
_GA_CASES = append(
    "test-cases/import.yaml", "",
    "T-008.1:",
    "  ac: AC-008.1",
    "  level: integration",
    "  target: code:importer.import_file",
    "  environment: local",
    "  identity: none",
    "  preconditions: []",
    '  input: {content: ""}',
    "  expect:",
    "    output: {exit: 2}",
    "    effects: []",
    "    errors: []",
    "    leaks: none",
    name="GA (test-cases/import.yaml)")


@named("GA")
def GA(c: Case) -> None:
    _GA_FEATURES(c)
    _GA_CASES(c)


@named("GR")
def GR(c: Case) -> None:
    r = c.run("python CHANGE record docs/prd/orders --base HEAD --bump minor --change 'Refuse an empty file'")
    if r.exit != 0:
        raise StepError(f"GR: record exited {r.exit}: {r.stderr.strip()}")


@named("GV")
def GV(c: Case) -> None:
    r = c.run("python CHANGE digest docs/prd/orders")
    if r.exit != 0 or len(r.lines) != 1:
        raise StepError(f"GV: digest did not print one line\n{r}")
    write_text(c.path(".prd-review.json"), '{"digest": "%s", "ready": true, "blockers": []}\n' % r.lines[0])


GS = line_becomes("features/import.md", 11, "Status: built", "Status: verified", name="GS")
GW = text_in_line("features/import.md", 6, "has no header line, the importer", "has no header line the importer",
                  name="GW")
GX = text_in_line("features/import.md", 6, "exit 2 with", "exit 3 with", name="GX")
UNDO_GX = text_in_line("features/import.md", 6, "exit 3 with", "exit 2 with", name="undo GX")
GD = line_becomes("features/reports.md", 18, "Status: live (since 1.0.0)", "Status: removed", name="GD")
GG = text_in_section("prd.md", "## 3. Glossary", "stored once per order key", "stored once for each order key",
                     name="GG")
_GI_SOURCE = insert_after("features/import.md", 4, "Source: src/importer.py:10 @abc1234", name="GI")


@named("GI")
def GI(c: Case) -> None:
    _GI_SOURCE(c)
    GQ(c)


GE = write("errors.md", "# Error ledger", "", "### E-001 The importer accepts an empty file",
           "Detected: 2026-11-20, a user report", "Classification: code bug", "Touches: FR-001",
           "Diagnosis: the header check skips an empty file", "Resolution: open", "Recurrence of: -", name="GE")
GT = append(
    "test-cases/import.yaml", "",
    "T-001.2:",
    "  ac: AC-001.1",
    "  level: integration",
    "  target: code:importer.import_file",
    "  environment: local",
    "  identity: none",
    "  preconditions: []",
    '  input: {content: ""}',
    "  expect:",
    "    output: {exit: 2}",
    "    effects: []",
    "    errors: [IMPORT_NO_HEADER]",
    "    leaks: none",
    name="GT")
GK = line_becomes("contracts/errors.yaml", 5, "  message: The import file has no header line.",
                  "  message: The import file has no header line (FR-001).", name="GK")
UNDO_GK = line_becomes("contracts/errors.yaml", 5, "  message: The import file has no header line (FR-001).",
                       "  message: The import file has no header line.", name="undo GK")
GL = append("prd.md", "| 1.1.0 | 2026-11-12 | a removal; no dry run (removal only) | FR-012, T-001.4, UJ-03 |",
            name="GL")
GM = insert_after("features/import.md", 6,
                  "- AC-001.2 (removed in 1.1.0) If the file is empty, the importer shall exit 2.", name="GM")
GP = insert_after("prd.md", 13, "- Pack: service 0.9.0 (prd-toolkit)", expect="- Language: Python 3.12", name="GP")

_G09_VERSION = line_becomes("prd.md", 3, "version: 1.0.0", "version: 0.9.0", name="G09 (version)")


@named("G09")
def G09(c: Case) -> None:
    _G09_VERSION(c)
    path = c.path("prd.md")
    lines = _read(path)
    start, end = _section(lines, "## 14. Changelog", "G09")
    rows = [i for i in range(start, end) if lines[i].startswith("| 1.0.0 |")]
    if len(rows) != 1:
        raise StepError(f"G09: §14 holds {len(rows)} rows whose first cell is 1.0.0")
    lines[rows[0]] = "| 0.9.0 |" + lines[rows[0]][len("| 1.0.0 |"):]
    _write_lines(path, lines)
    GC(c)


@named("GH")
def GH(c: Case) -> None:
    write_text(c.path("<tmp>/CLAUDE.md"), "# Notes\n")
    GC(c)
    c.shas["GH"] = c.shas["GC"]


@named("GN")
def GN(c: Case) -> None:
    path = c.path("prd.md")
    lines = _read(path)
    start, end = _section(lines, "## 14. Changelog", "GN")
    table = [i for i in range(start, end) if lines[i].startswith("|")]
    if len(table) != 3:
        raise StepError(f"GN: §14 holds {len(table)} table lines, not 3")
    for i in reversed(table):
        del lines[i]
    _write_lines(path, lines)


GITHUB_CI = ".github/workflows/prd-toolkit.yml"  # a path from <tmp>, as the change cases name it


def _keep_committed(c: Case, name: str, rel: str) -> None:
    """Record the bytes of `rel` (a path from <tmp>) at HEAD, the commit step `name` just made."""
    r = c.git("show", f"HEAD:{rel}")
    if r.exit != 0:
        raise StepError(f"{name}: git show HEAD:{rel} exited {r.exit}: {r.stderr.strip()}")
    c.committed.setdefault(name, {})[rel] = r.out


@named("GY")
def GY(c: Case) -> None:
    r = c.run("python HOOKS ci --github docs/prd/orders")
    if r.exit != 0:
        raise StepError(f"GY: ci --github exited {r.exit}: {r.stderr.strip()}")
    GC(c)
    _keep_committed(c, "GY", GITHUB_CI)


_GZ_APPEND = append(f"<tmp>/{GITHUB_CI}", "# old", name="GZ")


@named("GZ")
def GZ(c: Case) -> None:
    _GZ_APPEND(c)
    GC(c)
    _keep_committed(c, "GZ", GITHUB_CI)


@named("R")
def R(c: Case) -> None:
    for step in (G0, GQ, GA, GR, GV):
        step(c)


@named("N0X")
def N0X_here(c: Case) -> None:
    N0X(c.tmp)


# -- GF and the ID ledger steps (the header of test-cases/change.yaml, FR-509 to FR-512) --

@named("GF")
def GF(c: Case) -> None:
    """prd.md's line `version: 1.0.0` becomes `version: 1.0.0` and `format: 2`; GC; git switch -q -c feat/ids."""
    path = c.path("prd.md")
    lines = _read(path)
    hits = [i for i, line in enumerate(lines) if line == "version: 1.0.0"]
    if len(hits) != 1:
        raise StepError(f"GF: prd.md holds {len(hits)} lines `version: 1.0.0`, not 1")
    lines.insert(hits[0] + 1, "format: 2")
    _write_lines(path, lines)
    GC(c)
    _git_ok(c, "GF", "switch", "-q", "-c", "feat/ids")


# A ledger commit's author and committer (the header: Sample <sample@example.com>).
LEDGER_IDENTITY = {
    "GIT_AUTHOR_NAME": "Sample", "GIT_AUTHOR_EMAIL": "sample@example.com",
    "GIT_COMMITTER_NAME": "Sample", "GIT_COMMITTER_EMAIL": "sample@example.com",
}


def git_at(cwd: Path, *args: str, input: bytes | None = None, env_extra: dict[str, str] | None = None) -> Result:
    """A git command in `cwd` with the change environment: a test's own git command (it notes no date)."""
    env = subprocess_env()
    env.update(env_extra or {})
    proc = subprocess.run(["git", *args], cwd=cwd, env=env, capture_output=True, timeout=RUN_TIMEOUT,
                          input=input if input is not None else b"")
    return Result(proc.returncode, proc.stdout, proc.stderr)


def _step_git(c: Case, name: str, cwd: Path, *args: str, input: bytes | None = None,
              env_extra: dict[str, str] | None = None) -> str:
    """A step's git command in `cwd`; it must exit 0. Its stdout, decoded."""
    c._note_date()
    r = git_at(cwd, *args, input=input, env_extra=env_extra)
    c._note_date()
    if r.exit != 0:
        raise StepError(f"{name}: git {' '.join(args)} in {cwd} exited {r.exit}: {r.stderr.strip()}")
    return r.stdout


def _lines_text(lines) -> bytes:
    return "".join(line + "\n" for line in lines).encode("utf-8")


def ledger_commit(c: Case, name: str, files: dict[str, list[str]], message: str, parent: str | None = None,
                  cwd: Path | None = None) -> str:
    """A ledger commit made with hash-object -w, mktree and commit-tree: its tree only `files`, each holding its
    lines; no parent unless `parent`; author and committer Sample. It writes no file of the work tree and changes
    neither the index nor HEAD. Returns its SHA."""
    where = cwd or c.tmp
    entries = []
    for fname in sorted(files):
        blob = _step_git(c, name, where, "hash-object", "-w", "--stdin", input=_lines_text(files[fname])).strip()
        entries.append(f"100644 blob {blob}\t{fname}\n")
    tree = _step_git(c, name, where, "mktree", input="".join(entries).encode("utf-8")).strip()
    args = ["commit-tree", tree, "-m", message] + (["-p", parent] if parent else [])
    return _step_git(c, name, where, *args, env_extra=LEDGER_IDENTITY).strip()


def ledger_commit_appending(c: Case, name: str, base: str, fname: str, line: str, message: str,
                            cwd: Path | None = None) -> str:
    """A commit on `base`, made as a ledger commit is, whose tree is `base`'s with `line` appended to `fname`."""
    where = cwd or c.tmp
    old = _step_git(c, name, where, "show", f"{base}:{fname}")
    if old and not old.endswith("\n"):
        old += "\n"
    blob = _step_git(c, name, where, "hash-object", "-w", "--stdin",
                     input=(old + line + "\n").encode("utf-8")).strip()
    entries = []
    for entry in _step_git(c, name, where, "ls-tree", base).splitlines():
        meta, path = entry.split("\t", 1)
        entries.append(f"100644 blob {blob}\t{fname}" if path == fname else entry)
    tree = _step_git(c, name, where, "mktree", input="".join(e + "\n" for e in entries).encode("utf-8")).strip()
    return _step_git(c, name, where, "commit-tree", tree, "-p", base, "-m", message,
                     env_extra=LEDGER_IDENTITY).strip()


def LL(ledger: list[str], files: dict[str, list[str]] | None = None, label_text: str = "LL"):
    """LL: the local branch prd-ids points at a ledger commit (message `seed`) of `orders.ids` holding <L>, or of
    `files` when given; its SHA is <LL>."""
    @named(label_text)
    def step(c: Case) -> None:
        sha = ledger_commit(c, label_text, files if files is not None else {"orders.ids": ledger}, "seed")
        _step_git(c, label_text, c.tmp, "update-ref", "refs/heads/prd-ids", sha)
        c.shas["LL"] = sha
    return step


def _bare(c: Case, name: str, repo: str) -> Path:
    path = c.tmp2 / repo
    _step_git(c, name, c.tmp2, "init", "-q", "--bare", str(path))
    return path


@named("LO")
def LO(c: Case) -> None:
    origin = _bare(c, "LO", "origin.git")
    _step_git(c, "LO", c.tmp, "remote", "add", "origin", str(origin))


def LR(ledger: list[str]):
    """LR (after LO): a ledger commit of `orders.ids` holding <L>, message `remote seed`, pushed to origin.git's
    prd-ids by its path, so that no ref of <tmp> moves; its SHA is <LR>."""
    @named("LR")
    def step(c: Case) -> None:
        sha = ledger_commit(c, "LR", {"orders.ids": ledger}, "remote seed")
        _step_git(c, "LR", c.tmp, "push", "-q", str(c.tmp2 / "origin.git"), f"{sha}:refs/heads/prd-ids")
        c.shas["LR"] = sha
    return step


def LU(ledger: list[str]):
    """LU: up.git, the remote upstream, branch.main.remote upstream, and a ledger commit (`upstream seed`) pushed to
    up.git's prd-ids by its path; its SHA is <LU>."""
    @named("LU")
    def step(c: Case) -> None:
        up = _bare(c, "LU", "up.git")
        _step_git(c, "LU", c.tmp, "remote", "add", "upstream", str(up))
        _step_git(c, "LU", c.tmp, "config", "branch.main.remote", "upstream")
        sha = ledger_commit(c, "LU", {"orders.ids": ledger}, "upstream seed")
        _step_git(c, "LU", c.tmp, "push", "-q", str(up), f"{sha}:refs/heads/prd-ids")
        c.shas["LU"] = sha
    return step


@named("LX")
def LX(c: Case) -> None:
    _step_git(c, "LX", c.tmp, "remote", "add", "origin", str(c.tmp2 / "missing.git"))


@named("LH")
def LH(c: Case) -> None:
    hook = c.tmp2 / "origin.git" / "hooks" / "pre-receive"
    write_text(hook, "#!/bin/sh\necho protected branch >&2\nexit 1\n")
    hook.chmod(0o755)


@named("LC")
def LC(c: Case) -> None:
    _step_git(c, "LC", c.tmp, "push", "-q", "origin", "HEAD:refs/heads/main")
    other = c.tmp2 / "other"
    _step_git(c, "LC", c.tmp2, "clone", "-q", str(c.tmp2 / "origin.git"), str(other))
    for key, value in (("user.name", "Other"), ("user.email", "other@example.com"),
                       ("commit.gpgsign", "false"), ("core.hooksPath", "/dev/null")):
        _step_git(c, "LC", other, "config", key, value)


_SHIM = '''#!{python}
# The race shim of step LW (test-cases/change.yaml): runs the real git, but before each of its first {n} calls that
# push prd-ids or update-ref refs/heads/prd-ids, adds one commit on the tip of the ledger that call would move.
import os
import subprocess
import sys

REAL = {real!r}
ORIGIN = {origin!r}
COUNT = {count!r}
N = {n}
IDENTITY = {identity!r}
args = sys.argv[1:]


def kind():
    if "push" in args and any("prd-ids" in a for a in args):
        return "push"
    if "update-ref" in args and "refs/heads/prd-ids" in args:
        return "update-ref"
    return None


def here():
    """The folder this git call runs in: the cwd, moved by each leading -C option."""
    where = os.getcwd()
    i = 0
    while i < len(args) and args[i].startswith("-"):
        if args[i] == "-C" and i + 1 < len(args):
            where = os.path.join(where, args[i + 1])
            i += 2
        elif args[i] in ("-c",) and i + 1 < len(args):
            i += 2
        else:
            i += 1
    return where


def git(repo, *words, data=None):
    env = dict(os.environ)
    env.update(IDENTITY)
    proc = subprocess.run([REAL, "-C", repo, *words], input=data if data is not None else b"",
                          capture_output=True, env=env)
    if proc.returncode != 0:
        sys.stderr.write("race shim: git %s failed: %s" % (" ".join(words), proc.stderr.decode()))
        sys.exit(97)
    return proc.stdout.decode()


def race(repo, i):
    tip = git(repo, "rev-parse", "--verify", "refs/heads/prd-ids").strip()
    line = "FR-0%d 2026-12-01 claim\\n" % (19 + i)
    names = git(repo, "ls-tree", "--name-only", tip).splitlines()
    old = git(repo, "show", tip + ":orders.ids") if "orders.ids" in names else ""
    if old and not old.endswith("\\n"):
        old += "\\n"
    blob = git(repo, "hash-object", "-w", "--stdin", data=(old + line).encode()).strip()
    entries = []
    for entry in git(repo, "ls-tree", tip).splitlines():
        if entry.split("\\t", 1)[1] != "orders.ids":
            entries.append(entry)
    entries.append("100644 blob %s\\torders.ids" % blob)
    tree = git(repo, "mktree", data="".join(e + "\\n" for e in entries).encode()).strip()
    new = git(repo, "commit-tree", tree, "-p", tip, "-m", "race").strip()
    git(repo, "update-ref", "refs/heads/prd-ids", new, tip)


which = kind()
if which is not None:
    try:
        with open(COUNT) as f:
            done = int(f.read().strip() or 0)
    except FileNotFoundError:
        done = 0
    if done < N:
        with open(COUNT, "w") as f:
            f.write(str(done + 1))
        race(ORIGIN if which == "push" else here(), done + 1)
os.execv(REAL, [REAL, *args])
'''


def LW(n: int):
    """LW: the race shim <tmp2>/bin/git, put first on PATH for the case's runs only; <n> is the case's `races:`."""
    @named("LW")
    def step(c: Case) -> None:
        real = shutil.which("git")
        if real is None:
            raise StepError("LW: no git on PATH")
        bin_dir = c.tmp2 / "bin"
        shim = bin_dir / "git"
        write_text(shim, _SHIM.format(python=sys.executable, real=real, origin=str(c.tmp2 / "origin.git"),
                                      count=str(bin_dir / "races.count"), n=int(n),
                                      identity=dict(LEDGER_IDENTITY)))
        shim.chmod(0o755)
        c.run_path = bin_dir
    return step


def run_case(c: Case, command: str, cwd: Path | None = None, env: dict[str, str] | None = None) -> Result:
    """A run of a case: as Case.run, with an empty stdin, and with LW's folder first on PATH when LW ran. `env` is a
    run mapping's own `env` (testing.md, Subprocess environment), added for that run only."""
    words = shlex.split(substitute(command, c.tmp, quote=True))
    if words and words[0] == "python":
        words = [sys.executable, *words[1:]]
    run_env = subprocess_env()
    run_env.update(env or {})
    env = run_env
    if c.run_path is not None:
        env["PATH"] = str(c.run_path) + os.pathsep + env.get("PATH", "")
    c._note_date()
    proc = subprocess.run(words, cwd=cwd or c.tmp, env=env, capture_output=True, timeout=RUN_TIMEOUT, input=b"")
    c._note_date()
    return Result(proc.returncode, proc.stdout, proc.stderr)


def ledger_lines(cwd: Path, ref: str, fname: str) -> list[str]:
    """"The lines of <ref>:<file> in <repo dir>": `git show <ref>:<file>` there, split with str.splitlines()."""
    r = git_at(cwd, "show", "--no-color", f"{ref}:{fname}")
    assert r.exit == 0, f"git show {ref}:{fname} in {cwd}\n{r}"
    return r.stdout.splitlines()


def line_matches(c: Case, actual: str, expected: str) -> bool:
    """`expected` with each <today> one of the dates taken just before or after a run or a step of the case."""
    if "<today>" not in expected:
        return actual == expected
    return any(actual == variant for variant in c.today(expected))


def assert_lines(c: Case, actual: list[str], expected: list[str]) -> None:
    ok = len(actual) == len(expected) and all(line_matches(c, a, e) for a, e in zip(actual, expected))
    assert ok, f"lines {actual!r}\nexpected {expected!r} (<today> one of {sorted(c.dates)})"


# -- the landing steps (the header of test-cases/change.yaml, FR-514 to FR-517) --
#
# Each step edits prd.md by its text, never by a line number; an edit of a line ("`X` becomes `Y`") changes the
# one whole line equal to `X`. "Switch to <b>" is `git switch -q <b>` in <tmp>.

def _whole_line_at(path: Path, old: str, new: str, name: str) -> None:
    lines = _read(path)
    hits = [i for i, line in enumerate(lines) if line == old]
    if len(hits) != 1:
        raise StepError(f"{name}: {path} holds {len(hits)} lines {old!r}, not 1")
    lines[hits[0]] = new
    _write_lines(path, lines)


def whole_line(rel: str, old: str, new: str, name: str | None = None):
    """The one whole line of `rel` equal to `old` becomes `new`."""
    step_name = name or f"in {rel}, `{old}` becomes `{new}`"

    @named(step_name)
    def step(c: Case) -> None:
        _whole_line_at(c.path(rel), old, new, step_name)
    return step


def text_once(rel: str, old: str, new: str, name: str | None = None):
    """The one occurrence of the text `old` in `rel` becomes `new`."""
    step_name = name or f"in {rel}, the text `{old}` becomes `{new}`"

    @named(step_name)
    def step(c: Case) -> None:
        path = c.path(rel)
        if not path.is_file():
            raise StepError(f"{step_name}: {path} does not exist")
        text = path.read_bytes().decode("utf-8")
        if text.count(old) != 1:
            raise StepError(f"{step_name}: {rel} holds {old!r} {text.count(old)} times, not once")
        path.write_bytes(text.replace(old, new).encode("utf-8"))
    return step


def git_in_tmp(name: str, *commands: list[str]):
    """`in <tmp>: git …; git …`: each git command in <tmp>, `<tmp2>` in an argument replaced; each must exit 0."""
    @named(name)
    def step(c: Case) -> None:
        for words in commands:
            args = [w.replace("<tmp2>", str(c.tmp2)) if "<tmp2>" in w else w for w in words]
            _step_git(c, name, c.tmp, *args)
    return step


def _switch(c: Case, name: str, branch: str, cwd: Path | None = None) -> None:
    _step_git(c, name, cwd or c.tmp, "switch", "-q", branch)


def _rev(c: Case, name: str, rev: str, cwd: Path | None = None) -> str:
    return _step_git(c, name, cwd or c.tmp, "rev-parse", "--verify", rev).strip()


F2_HEADER = "| Version | Change no. | Date | Change | IDs |"
ROW_1_0_0_F2 = ("| 1.0.0 | - | 2026-11-01 | Initial release; no dry run (fixture) | FR-001, FR-002, FR-003, FR-004, "
                "FR-005, FR-006, FR-007 |")


@named("F2")
def F2(c: Case) -> None:
    """After GF: §14 takes the Change no. column; GC; git branch -f main HEAD. Its header is prd.md line 91 and its
    one body row line 93, and feat/ids and main point at one commit."""
    path = c.path("prd.md")
    _whole_line_at(path, "| Version | Date | Change | IDs |", F2_HEADER, "F2")
    _whole_line_at(path, "|---|---|---|---|", "|---|---|---|---|---|", "F2")
    lines = _read(path)
    hits = [i for i, line in enumerate(lines) if line.startswith("| 1.0.0 | 2026-11-01 |")]
    if len(hits) != 1:
        raise StepError(f"F2: prd.md holds {len(hits)} rows starting `| 1.0.0 | 2026-11-01 |`, not 1")
    lines[hits[0]] = "| 1.0.0 | - |" + lines[hits[0]][len("| 1.0.0 |"):]
    _write_lines(path, lines)
    GC(c)
    _git_ok(c, "F2", "branch", "-f", "main", "HEAD")
    now = path.read_bytes().decode("utf-8").splitlines()
    s = c.line_shift  # once FT has run, each line number F2 states is one more
    if len(now) < 93 + s or now[90 + s] != F2_HEADER or not now[92 + s].startswith("| 1.0.0 | - | 2026-11-01 |"):
        raise StepError(f"F2: prd.md line {91 + s} is {now[90 + s] if len(now) > 90 + s else None!r} and line "
                        f"{93 + s} {now[92 + s] if len(now) > 92 + s else None!r}")
    if any(line.startswith("|") for line in now[93 + s:]):
        raise StepError(f"F2: §14 holds a body row after line {93 + s}")
    main, feat = _rev(c, "F2", "refs/heads/main"), _rev(c, "F2", "refs/heads/feat/ids")
    if main != feat:
        raise StepError(f"F2: main is {main} and feat/ids {feat}")
    c.shas["F2"] = feat


@named("FN")
def FN(c: Case) -> None:
    """git branch -M main: the branch G0 committed on is main."""
    _git_ok(c, "FN", "branch", "-M", "main")


@named("FI")
def FI(c: Case) -> None:
    r = c.run("python CHANGE ids claim docs/prd/orders FR")
    if r.exit != 0:
        raise StepError(f"FI: ids claim exited {r.exit}: {r.stderr.strip()}")


FB_ROW = "| (minor) | CH-001 | <today> | Refuse an empty file; pending | FR-008, AC-008.1, T-008.1 |"


def _local_ledger_has_ch(c: Case) -> bool:
    if git_at(c.tmp, "show-ref", "--verify", "--quiet", "refs/heads/prd-ids").exit != 0:
        return False
    r = git_at(c.tmp, "show", "--no-color", "refs/heads/prd-ids:orders.ids")
    return r.exit == 0 and any(line.startswith("CH-") for line in r.stdout.splitlines())


@named("FB")
def FB(c: Case) -> None:
    """On feat/ids: GA; record --bump minor; GC. Its row, prd.md line 95, is FB_ROW when the ID ledger held no CH
    line before; <FB> is that row. The §11 row record writes for FR-008 moves §14 down one line, so after FB the
    §14 header is prd.md line 92 and the 1.0.0 row line 94."""
    _switch(c, "FB", "feat/ids")
    held_ch = _local_ledger_has_ch(c)
    GA(c)
    r = c.run("python CHANGE record docs/prd/orders --base HEAD --bump minor --change 'Refuse an empty file'")
    if r.exit != 0:
        raise StepError(f"FB: record exited {r.exit}: {r.stderr.strip()}")
    GC(c)
    lines = c.path("prd.md").read_bytes().decode("utf-8").splitlines()
    s = c.line_shift  # once FT has run: FB's row is line 96, the §14 header line 93 and the 1.0.0 row line 95
    if len(lines) < 95 + s:
        raise StepError(f"FB: prd.md has {len(lines)} lines, no line {95 + s}")
    if lines[91 + s] != F2_HEADER or not lines[93 + s].startswith("| 1.0.0 | - | 2026-11-01 |"):
        raise StepError(f"FB: prd.md line {92 + s} is {lines[91 + s]!r} and line {94 + s} {lines[93 + s]!r}, not "
                        "the §14 header and the 1.0.0 row")
    if not held_ch and not line_matches(c, lines[94 + s], FB_ROW):
        raise StepError(f"FB: prd.md line {95 + s} is {lines[94 + s]!r}, not {FB_ROW!r}")
    c.rows["FB"] = lines[94 + s]
    c.shas["FB"] = c.shas["GC"]


@named("FL")
def FL(c: Case) -> None:
    r = c.run("python CHANGE land docs/prd/orders")
    if r.exit != 0:
        raise StepError(f"FL: land exited {r.exit}: {r.stderr.strip()}")
    c.shas["FL"] = _rev(c, "FL", "HEAD")


FM_ROW = "| 1.1.0 | CH-009 | 2026-11-20 | Report the daily total; no dry run (wording only) | FR-005 |"


def _fm_edits(path: Path, name: str) -> None:
    _whole_line_at(path, "version: 1.0.0", "version: 1.1.0", name)
    text = path.read_bytes().decode("utf-8")
    if text and not text.endswith("\n"):
        text += "\n"
    path.write_bytes((text + FM_ROW + "\n").encode("utf-8"))


@named("FM")
def FM(c: Case) -> None:
    """main moves: on main, version 1.1.0 and the CH-009 row; GC; back to feat/ids. <FM> is main's commit."""
    _switch(c, "FM", "main")
    _fm_edits(c.path("prd.md"), "FM")
    GC(c)
    c.shas["FM"] = c.shas["GC"]
    _switch(c, "FM", "feat/ids")


@named("FMO")
def FMO(c: Case) -> None:
    """FM's edits made in <tmp2>/other and pushed to origin's main; <FM> is that commit."""
    other = c.tmp2 / "other"
    _step_git(c, "FMO", other, "switch", "-q", "-C", "main", "origin/main")
    _fm_edits(other / ORDERS_REL / "prd.md", "FMO")
    _step_git(c, "FMO", other, "commit", "-q", "-am", "main-move")
    c.shas["FM"] = _rev(c, "FMO", "HEAD", cwd=other)
    _step_git(c, "FMO", other, "push", "-q", "origin", "main")


def _line_1(c: Case, rel: str, new: str, name: str) -> None:
    path = c.path(rel)
    lines = _read(path)
    if not lines or (len(lines) == 1 and lines[0] == ""):
        raise StepError(f"{name}: {rel} has no line 1")
    lines[0] = new
    _write_lines(path, lines)


@named("FX")
def FX(c: Case) -> None:
    """A conflict outside the PRD's books: line 1 of features/reports.md changed on main and on feat/ids."""
    _switch(c, "FX", "main")
    _line_1(c, "features/reports.md", "# Reports of main", "FX")
    GC(c)
    c.shas["FX main"] = c.shas["GC"]
    _switch(c, "FX", "feat/ids")
    _line_1(c, "features/reports.md", "# Reports of the branch", "FX")
    GC(c)
    c.shas["FX"] = c.shas["GC"]


MANAGED_BLOCK_FILES = ("CLAUDE.md", "docs/prd/README.md", "docs/prd/orders/README.md")  # paths from <tmp> (FH)


@named("FH")
def FH(c: Case) -> None:
    """GH; python BLOCK docs/prd/orders; GC: <tmp>/CLAUDE.md, <tmp>/docs/prd/README.md and
    <tmp>/docs/prd/orders/README.md hold the managed block. A file of the three that does not exist after the step
    ends the test as an error: the state the step states was never built."""
    GH(c)
    r = c.run("python BLOCK docs/prd/orders")
    if r.exit != 0:
        raise StepError(f"FH: prd_block.py exited {r.exit}: {r.stderr.strip()}")
    GC(c)
    missing = [rel for rel in MANAGED_BLOCK_FILES if not (c.tmp / rel).is_file()]
    if missing:
        raise StepError(f"FH: after prd_block.py, no file {', '.join(missing)} under <tmp>")
    c.shas["FH"] = c.shas["GC"]


# -- the trunk steps (the header of test-cases/change.yaml, FR-510, FR-511, FR-515 to FR-517) --
#
# A case that uses FT names no line of prd.md by its number: FT's line moves every later line down one, so
# Case.line_shift is 1 once FT has run, and F2 and FB check the lines they state one further down.

def line_gains(rel: str, old: str, new: str, name: str | None = None):
    """The one whole line of `rel` equal to `old` becomes the two lines `old` and `new`."""
    step_name = name or f"in {rel}, the line `{old}` becomes the two lines `{old}` and `{new}`"

    @named(step_name)
    def step(c: Case) -> None:
        path = c.path(rel)
        lines = _read(path)
        hits = [i for i, line in enumerate(lines) if line == old]
        if len(hits) != 1:
            raise StepError(f"{step_name}: {rel} holds {len(hits)} lines {old!r}, not 1")
        lines.insert(hits[0] + 1, new)
        _write_lines(path, lines)
    return step


def FT(branch: str):
    """FT(<b>), after GF: prd.md's line `format: 2` becomes the two lines `format: 2` and `trunk: <b>`; then GC.
    The SHA of its commit is kept as `FT(<b>)`."""
    name = f"FT({branch})"
    edit = line_gains("prd.md", "format: 2", f"trunk: {branch}", name=name)

    @named(name)
    def step(c: Case) -> None:
        edit(c)
        GC(c)
        c.shas[name] = c.shas["GC"]
        c.line_shift = 1
    return step


def FD(branch: str):
    """FD(<b>): in <tmp>, git branch -f <b> HEAD, so the local branch <b> points at HEAD's commit."""
    name = f"FD({branch})"

    @named(name)
    def step(c: Case) -> None:
        _git_ok(c, name, "branch", "-f", branch, "HEAD")
    return step


def LT(ledger: list[str]):
    """LT: up.git, the remote upstream, branch.dev.remote upstream, and a ledger commit (`upstream seed`) pushed to
    up.git's prd-ids by its path, so that no ref of <tmp> moves; its SHA is <LT>."""
    @named("LT")
    def step(c: Case) -> None:
        up = _bare(c, "LT", "up.git")
        _step_git(c, "LT", c.tmp, "remote", "add", "upstream", str(up))
        _step_git(c, "LT", c.tmp, "config", "branch.dev.remote", "upstream")
        sha = ledger_commit(c, "LT", {"orders.ids": ledger}, "upstream seed")
        _step_git(c, "LT", c.tmp, "push", "-q", str(up), f"{sha}:refs/heads/prd-ids")
        c.shas["LT"] = sha
    return step


# -- the revised-block steps (the header of test-cases/change.yaml, AC-259.11, AC-260.11, AC-262.12, AC-516.9) --

VA = line_becomes(
    "features/import.md", 20,
    "- AC-003.1 When an imported row has a new order key, the importer shall store the row.",
    "- AC-003.1 When an imported row has a new order key, the importer shall store the row and print its key.",
    name="VA")
VB = line_becomes(
    "features/import.md", 27,
    "- AC-004.1 When an import ends, the importer shall print the number of rows it stored.",
    "- AC-004.1 When an import ends, the importer shall print the number of rows it stored and skipped.",
    name="VB")
# VC: T-002.2, laid out line for line as the fixture's T-002.1, with input {rows: ["K-5"]}.
VC = append(
    "test-cases/import.yaml", "",
    "T-002.2:",
    "  ac: AC-002.1",
    "  level: integration",
    "  target: code:importer.import_file",
    "  environment: local",
    "  identity: none",
    "  preconditions: []",
    '  input: {rows: ["K-5"]}',
    "  expect:",
    "    output: {stored: 1, skipped: 1}",
    "    effects: []",
    "    errors: []",
    "    leaks: none",
    name="VC")
VD = insert_after(
    "features/import.md", 27,
    "- AC-004.2 When an import ends, the importer shall print the number of rows it skipped.",
    name="VD")
VE = line_becomes(
    "features/import.md", 13,
    "- AC-002.1 When an imported row's order key already exists, the importer shall skip the row.",
    "- AC-002.1 (removed in 1.1.0) When an imported row's order key already exists, the importer shall skip the row.",
    name="VE")


@named("VF")
def VF(c: Case) -> None:
    """Delete from test-cases/reports.yaml the case T-006.1: its `T-006.1:` line, every line after it up to the
    next empty line, and that empty line."""
    path = c.path("test-cases/reports.yaml")
    lines = _read(path)
    hits = [i for i, line in enumerate(lines) if line == "T-006.1:"]
    if len(hits) != 1:
        raise StepError(f"VF: test-cases/reports.yaml holds {len(hits)} lines `T-006.1:`, not 1")
    start = hits[0]
    end = next((j for j in range(start + 1, len(lines)) if lines[j] == ""), None)
    if end is None:
        raise StepError("VF: no empty line follows `T-006.1:` in test-cases/reports.yaml")
    del lines[start:end + 1]
    _write_lines(path, lines)


VG = line_becomes("contracts/errors.yaml", 5, "  message: The import file has no header line.",
                  "  message: The import file has no header line (FR-003).", name="VG")
VW = text_in_line("features/import.md", 20, "has a new order key, the importer", "has a new order key the importer",
                  name="VW")
VT = line_becomes("features/import.md", 24, "### FR-004 Count the imported rows", "### FR-004 Count each imported row",
                  name="VT")
_VS_AC = line_becomes(
    "features/reports.md", 13,
    "- AC-006.1 When it prints a monthly report, the report command shall end it with the month's total.",
    "- AC-006.1 When it prints a monthly report, the report command shall end it with the month's total and its "
    "order count.",
    name="VS (line 13)")
_VS_STATUS = line_becomes("features/reports.md", 11, "Status: live (since 1.0.0)", "Status: approved",
                          name="VS (line 11)")


@named("VS")
def VS(c: Case) -> None:
    _VS_AC(c)
    _VS_STATUS(c)


def VP(base: str):
    """VP(<base>): as GV, with the key "base": "<base>" after "blockers". A base written `<NAME>` is the full SHA
    the step NAME noted (`<G0>`); any other base is written as given."""
    name = f"VP({base})"

    @named(name)
    def step(c: Case) -> None:
        value = base
        if base.startswith("<") and base.endswith(">"):
            key = base[1:-1]
            if key not in c.shas:
                raise StepError(f"{name}: no SHA noted for {key}")
            value = c.shas[key]
        r = c.run("python CHANGE digest docs/prd/orders")
        if r.exit != 0 or len(r.lines) != 1:
            raise StepError(f"{name}: digest did not print one line\n{r}")
        write_text(c.path(".prd-review.json"),
                   '{"digest": %s, "ready": true, "blockers": [], "base": %s}\n'
                   % (json.dumps(r.lines[0]), json.dumps(value)))
    return step


def V18(a: str, b: str):
    """V18(<a>, <b>): features/import.md line 18 `Status: <a>` becomes `Status: <b>`."""
    return line_becomes("features/import.md", 18, f"Status: {a}", f"Status: {b}", name=f"V18({a}, {b})")


# -- the stack steps (the header of test-cases/change.yaml, AC-259.11, AC-259.12) --
#
# "The stack text <key>" is the string under <key> in fixture stacks/texts, never a key of change/texts.

IMPORT_CASES = "test-cases/import.yaml"
IMPORT_FEATURES = "features/import.md"
TESTS_FR_003 = "Tests: T-003.1 [integration]  (test-cases/import.yaml)"
TESTS_FR_003_KG = "Tests: T-003.1 [integration], T-003.2 [integration]  (test-cases/import.yaml)"


def stack_text(key: str) -> str:
    return yaml.safe_load((FIXTURES / "stacks" / "texts.yaml").read_text(encoding="utf-8"))[key]


@named("KS")
def KS(c: Case) -> None:
    """After F2: prd.md's line `format: 2` becomes `format: 3` and `- Language: Python 3.12` gains the line
    `- Main stack: python` after it; stacks/python.md and stacks/go.md; GC; git branch -f main HEAD."""
    _whole_line_at(c.path("prd.md"), "format: 2", "format: 3", "KS")
    line_gains("prd.md", "- Language: Python 3.12", "- Main stack: python", name="KS")(c)
    for key in ("python", "go"):
        write_text(c.path(f"stacks/{key}.md"), stack_text(key))
    GC(c)
    _git_ok(c, "KS", "branch", "-f", "main", "HEAD")
    c.shas["KS"] = c.shas["GC"]


def _t_003_2(stack: str) -> list[str]:
    """The 15 lines KG appends to test-cases/import.yaml, its `stacks:` list naming `stack` alone."""
    return [
        "",
        "T-003.2:",
        "  ac: AC-003.1",
        f"  stacks: [{stack}]",
        "  level: integration",
        "  target: code:importer.import_file",
        "  environment: local",
        "  identity: none",
        "  preconditions: []",
        '  input: {rows: ["K-6"]}',
        "  expect:",
        "    output: {stored: 1, skipped: 0}",
        "    effects: []",
        "    errors: []",
        "    leaks: none",
    ]


def _stack_case(name: str, stack: str):
    add_case = append(IMPORT_CASES, *_t_003_2(stack), name=name)
    name_case = line_becomes(IMPORT_FEATURES, 22, TESTS_FR_003, TESTS_FR_003_KG, name=name)

    @named(name)
    def step(c: Case) -> None:
        path = c.path(IMPORT_CASES)
        had = path.read_bytes().decode("utf-8").splitlines() if path.is_file() else []
        if len(had) != 55:
            raise StepError(f"{name}: {IMPORT_CASES} has {len(had)} lines, not the 55 N0 wrote")
        add_case(c)
        now = path.read_bytes().decode("utf-8").splitlines()
        if len(now) != 70 or now[56] != "T-003.2:" or not now[66].startswith("    output:"):
            raise StepError(f"{name}: {IMPORT_CASES} has {len(now)} lines, line 57 {now[56]!r} and line 67 {now[66]!r}")
        name_case(c)
    return step


KG = _stack_case("KG", "go")
KP = _stack_case("KP", "python")


@named("undo KG")
def UNDO_KG(c: Case) -> None:
    """Delete lines 56 to 70 of test-cases/import.yaml, the 15 lines KG appended, and features/import.md line 22
    names T-003.1 alone again."""
    path = c.path(IMPORT_CASES)
    lines = path.read_bytes().decode("utf-8").splitlines()
    if len(lines) != 70 or lines[55:] != _t_003_2("go"):
        raise StepError(f"undo KG: lines 56 to 70 of {IMPORT_CASES} are {lines[55:]!r}, not the 15 lines of KG")
    path.write_bytes(_lines_text(lines[:55]))
    line_becomes(IMPORT_FEATURES, 22, TESTS_FR_003_KG, TESTS_FR_003, name="undo KG")(c)


# -- the landing cases' assertions --

_SEPARATOR_ROW = re.compile(r"^\|(?:-+\|)+$")


def prd_md_lines(c: Case, root: Path | None = None) -> list[str]:
    """prd.md of the PRD folder under `root` (<tmp> by default), split with str.splitlines()."""
    return ((root or c.tmp) / ORDERS_REL / "prd.md").read_bytes().decode("utf-8").splitlines()


def changelog_body(lines: list[str]) -> list[str]:
    """§14's body rows: the lines of its table after its separator line, up to the first line that does not
    start with `|`."""
    heads = [i for i, line in enumerate(lines) if line == "## 14. Changelog"]
    assert len(heads) == 1, f"prd.md holds {len(heads)} lines `## 14. Changelog`"
    end = next((j for j in range(heads[0] + 1, len(lines)) if lines[j].startswith("## ")), len(lines))
    seps = [i for i in range(heads[0] + 1, end) if _SEPARATOR_ROW.match(lines[i])]
    assert seps, "§14 holds no separator line"
    body = []
    for line in lines[seps[0] + 1:]:
        if not line.startswith("|"):
            break
        body.append(line)
    return body


def stdout_is_today(c: Case, r: Result, text: str) -> None:
    """The whole stdout is `text`, its <today> one of the dates taken around the case's runs and steps."""
    assert any(r.out == variant.encode("utf-8") for variant in c.today(text)), \
        f"{r}\nexpected {text!r} (<today> one of {sorted(c.dates)})"


def _with_today(value, day: str):
    if isinstance(value, str):
        return value.replace("<today>", day)
    if isinstance(value, list):
        return [_with_today(v, day) for v in value]
    if isinstance(value, dict):
        return {k: _with_today(v, day) for k, v in value.items()}
    return value


def stdout_json_today(c: Case, r: Result, mapping: dict) -> None:
    doc = one_json_line(r)
    assert any(doc == _with_today(mapping, day) for day in sorted(c.dates)), \
        f"{r}\nexpected {mapping!r} (<today> one of {sorted(c.dates)})"


def git_out(c: Case, *args: str, cwd: Path | None = None) -> Result:
    """A test's own git command (in <tmp> unless `cwd`), with the change environment."""
    return git_at(cwd or c.tmp, *args)


def head_sha(c: Case) -> str:
    r = git_out(c, "rev-parse", "--verify", "HEAD")
    assert r.exit == 0, str(r)
    return r.stdout.strip()


def parents_of(c: Case, rev: str = "HEAD") -> list[str]:
    r = git_out(c, "rev-list", "--parents", "-n", "1", rev)
    assert r.exit == 0, str(r)
    return r.stdout.split()[1:]


def prd_ids_absent(c: Case) -> None:
    """`git show-ref --verify --quiet refs/heads/prd-ids` in <tmp> exits 1."""
    r = git_out(c, "show-ref", "--verify", "--quiet", "refs/heads/prd-ids")
    assert r.exit == 1, f"git show-ref --verify --quiet refs/heads/prd-ids\n{r}"


def status_clean(c: Case) -> None:
    """`git status --porcelain` in <tmp> prints nothing."""
    r = git_out(c, "status", "--porcelain")
    assert r.exit == 0 and r.out == b"", f"git status --porcelain\n{r}"


def no_file_changes(before: dict[str, bytes], c: Case) -> None:
    changed = diff(before, snapshot(c.tmp))
    assert changed == [], f"files changed: {changed}"


# -- the `case` fixture --

@pytest.fixture
def case(request, tmp_path, tmp_path_factory, monkeypatch) -> Case:
    """<tmp> with the change environment set in the test's own process, then the case's `setup:` steps in order."""
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", "/dev/null")
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("PRD_PLUGINS_FILE", str(PLUGINS_NONE))
    c = Case(tmp_path)
    c._tmp2_factory = tmp_path_factory
    for step in getattr(request, "param", ()):
        step(c)  # a failure here ends the test as an error, not a failure
    return c


def given(*steps):
    """Mark a test with its case's `setup:` list; the `case` fixture runs the steps."""
    return pytest.mark.parametrize("case", [steps], indirect=True,
                                   ids=["+".join(label(s).split(" ")[0] for s in steps)])
