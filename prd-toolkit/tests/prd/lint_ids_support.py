"""Shared helper for the lint-ids black-box tests (testing.md, Harness: Layout).

Everything here follows docs/prd/prd-toolkit/testing.md (Harness, Fixtures) and the conventions at the
head of docs/prd/prd-toolkit/test-cases/lint-ids.yaml: step S0, the line edits, texts.<key>, and the
subprocess run of prd_lint.py with the test's own interpreter.
"""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[3]  # prd-toolkit/tests/prd/<file> -> the repository root
FIXTURES = REPO / "docs" / "prd" / "prd-toolkit" / "contracts" / "fixtures"
ORDERS_FIXTURE = FIXTURES / "lint-cli" / "orders.yaml"
PLUGINS_SUPERPOWERS = FIXTURES / "lint-cli" / "plugins_superpowers.json"
TEXTS_FIXTURE = FIXTURES / "lint-ids" / "texts.yaml"
LINT = REPO / "prd-toolkit" / "scripts" / "prd_lint.py"
PRD_REL = "docs/prd/orders"

# Harness, Subprocess environment: the runner's environment minus these.
DROPPED_ENV = (
    "PYTHONIOENCODING",
    "PYTHONPATH",
    "PYTHONHOME",
    "PRD_LINT_CI",
    "PRD_HELP_FILE",
    "PRD_HELP_DIR",
    "PRD_IDS_IDENTITY",
)


class SetupStepError(Exception):
    """A setup step did not find the file or the line it names: the case's state was never built."""


class KnownFailure(Exception):
    """The expected-failure exception: raised only when a known-failing case's `symptom:` is seen."""


def load_texts() -> dict:
    """Fixture lint-ids/texts, read with yaml.safe_load (Fixtures table)."""
    return yaml.safe_load(TEXTS_FIXTURE.read_text(encoding="utf-8"))


def S0(tmp: Path, monkeypatch) -> "Folder":
    """Step S0: write fixture lint-cli/orders under <tmp>/docs/prd/orders and set PRD_PLUGINS_FILE."""
    data = yaml.safe_load(ORDERS_FIXTURE.read_text(encoding="utf-8"))
    prd = tmp / PRD_REL
    for key, text in data.items():
        path = prd / key
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="") as fh:
            fh.write(text)
    monkeypatch.setenv("PRD_PLUGINS_FILE", str(PLUGINS_SUPERPOWERS.resolve()))
    return Folder(prd)


class Folder:
    """The PRD folder <P>; each method is one of the case file's setup-step forms, applied in order."""

    def __init__(self, root: Path):
        self.root = root

    def _read(self, rel: str) -> list[str]:
        path = self.root / rel
        if not path.is_file():
            raise SetupStepError(f"{rel} does not exist")
        return path.read_text(encoding="utf-8").splitlines(keepends=True)

    def _write(self, rel: str, lines: list[str]) -> None:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="") as fh:
            fh.write("".join(lines))

    def _check(self, rel: str, lines: list[str], n: int) -> None:
        if not 1 <= n <= len(lines):
            raise SetupStepError(f"{rel} has no line {n} ({len(lines)} lines)")

    def replace(self, rel: str, n: int, text: str) -> None:
        """replace line N of F with X"""
        lines = self._read(rel)
        self._check(rel, lines, n)
        lines[n - 1] = text + "\n"
        self._write(rel, lines)

    def insert_before(self, rel: str, n: int, text: str) -> None:
        """insert X before line N of F: X becomes line N"""
        lines = self._read(rel)
        self._check(rel, lines, n)
        lines.insert(n - 1, text + "\n")
        self._write(rel, lines)

    def insert_after(self, rel: str, n: int, text: str) -> None:
        """insert X after line N of F: X becomes line N+1"""
        lines = self._read(rel)
        self._check(rel, lines, n)
        if not lines[n - 1].endswith("\n"):
            lines[n - 1] += "\n"
        lines.insert(n, text + "\n")
        self._write(rel, lines)

    def delete(self, rel: str, n: int) -> None:
        """delete line N of F: the lines after it move up"""
        lines = self._read(rel)
        self._check(rel, lines, n)
        del lines[n - 1]
        self._write(rel, lines)

    def append(self, rel: str, new_lines: list[str]) -> None:
        """append X to F: each line, with a newline, after F's final newline"""
        lines = self._read(rel)
        if lines and not lines[-1].endswith("\n"):
            raise SetupStepError(f"{rel} has no final newline")
        lines.extend(line + "\n" for line in new_lines)
        self._write(rel, lines)

    def write(self, rel: str, line: str) -> None:
        """write F with the one line X: F holds X and a newline"""
        self._write(rel, [line + "\n"])


def run_lint(tmp: Path) -> subprocess.CompletedProcess:
    """`python <repo>/prd-toolkit/scripts/prd_lint.py docs/prd/orders` with <tmp> as the working directory.

    stdout and stderr are captured as bytes (testing.md, Assertions) and decoded as strict UTF-8 with no
    newline translation, so every \\r stays and output that is not UTF-8 raises, never passes.
    """
    env = {k: v for k, v in os.environ.items() if k not in DROPPED_ENV}
    r = subprocess.run([sys.executable, str(LINT), PRD_REL], cwd=tmp, env=env, capture_output=True)
    return subprocess.CompletedProcess(r.args, r.returncode, r.stdout.decode("utf-8"), r.stderr.decode("utf-8"))


def _show(r: subprocess.CompletedProcess) -> str:
    return f"exit {r.returncode}\n--- stdout ---\n{r.stdout}--- stderr ---\n{r.stderr}"


def assert_exit(r, code: int) -> None:
    assert r.returncode == code, f"expected exit {code}\n{_show(r)}"


def assert_stderr_empty(r) -> None:
    assert r.stderr == "", f"expected empty stderr\n{_show(r)}"


def assert_contains_line(r, line: str) -> None:
    """stdout_contains_line: one whole line of str.splitlines()."""
    assert line in r.stdout.splitlines(), f"missing stdout line {line!r}\n{_show(r)}"


def assert_contains(r, texts) -> None:
    """stdout_contains: a substring, or each string of a list."""
    for text in [texts] if isinstance(texts, str) else texts:
        assert text in r.stdout, f"stdout does not hold {text!r}\n{_show(r)}"


def assert_not_contains(r, texts) -> None:
    """stdout_not_contains: a substring, or each string of a list, that stdout must not hold anywhere."""
    for text in [texts] if isinstance(texts, str) else texts:
        assert text not in r.stdout, f"stdout holds {text!r}\n{_show(r)}"


def assert_count_of_line(r, line: str, count: int) -> None:
    """stdout_count_of_line: the number of stdout lines equal to `line`."""
    got = r.stdout.splitlines().count(line)
    assert got == count, f"line {line!r} appears {got} times, expected {count}\n{_show(r)}"


def known_failure_if(seen: bool, entry: str, symptom: str, r) -> None:
    """Raise KnownFailure only when the case's symptom is seen."""
    if seen:
        raise KnownFailure(f"{entry}: {symptom}\n{_show(r)}")


# --- The ID ledger cases (FR-513), as the head of test-cases/lint-ids.yaml defines them. ---

GIT_DROPPED_ENV = ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR")

# Harness, Subprocess environment, exactly as testing.md lists it: the runner's environment minus these.
LEDGER_SUBPROCESS_DROPPED_ENV = (
    "PYTHONIOENCODING",
    "PYTHONPATH",
    "PYTHONHOME",
    "PRD_LINT_CI",
    "PRD_HELP_DIR",
    "PRD_IDS_IDENTITY",
)

# FULL: a seed line at the highest ID of every sequence the fixture holds.
FULL = [
    "UJ-01 2026-12-01 seed",
    "NFR-004 2026-12-01 seed",
    "AC-001.3 2026-12-01 seed",
    "AC-002.2 2026-12-01 seed",
    "AC-003.2 2026-12-01 seed",
    "AC-004.1 2026-12-01 seed",
    "T-001.4 2026-12-01 seed",
    "T-002.2 2026-12-01 seed",
    "T-003.2 2026-12-01 seed",
    "T-004.2 2026-12-01 seed",
    "E-001 2026-12-01 seed",
    "A-01 2026-12-01 seed",
]

# NOEA: FULL without its lines for E-001 and A-01.
NOEA = [line for line in FULL if line not in ("E-001 2026-12-01 seed", "A-01 2026-12-01 seed")]

# LOW: FULL with three lines replaced in place, followed by the line `NFR-004 2026-12-02 claim`.
_LOW_SWAPS = {
    "NFR-004 2026-12-01 seed": "FR-002 2026-12-01 seed",
    "AC-003.2 2026-12-01 seed": "AC-003.1 2026-12-01 seed",
    "T-003.2 2026-12-01 seed": "T-003.1 2026-12-01 seed",
}
LOW = [_LOW_SWAPS.get(line, line) for line in FULL] + ["NFR-004 2026-12-02 claim"]


def warn(id_: str, where: str) -> str:
    """WARN(<ID>, <file>:<line>)."""
    return (
        f"docs/prd/orders/{where}: warn: id-claimed: {id_} was never claimed on the ID ledger; "
        "take new IDs from prd change ids claim"
    )


def ledger_env() -> dict:
    """The Subprocess environment (Harness) minus the GIT_* location variables, plus
    GIT_CONFIG_GLOBAL=/dev/null and GIT_CONFIG_NOSYSTEM=1; read from os.environ at call time."""
    env = {
        k: v
        for k, v in os.environ.items()
        if k not in LEDGER_SUBPROCESS_DROPPED_ENV and k not in GIT_DROPPED_ENV
    }
    env["GIT_CONFIG_GLOBAL"] = "/dev/null"
    env["GIT_CONFIG_NOSYSTEM"] = "1"
    return env


def git(tmp: Path, step: str, *args: str, stdin: str | None = None) -> str:
    """One git command of a step, in <tmp>; one that exits other than 0 raises SetupStepError,
    naming the step and the git command."""
    r = subprocess.run(
        ["git", *args],
        cwd=tmp,
        env=ledger_env(),
        input=b"" if stdin is None else stdin.encode("utf-8"),
        capture_output=True,
    )
    if r.returncode != 0:
        raise SetupStepError(
            f"step {step}: `git {' '.join(args)}` exited {r.returncode}: "
            f"{r.stderr.decode('utf-8', 'replace').strip()}"
        )
    return r.stdout.decode("utf-8")


def I1(tmp: Path, monkeypatch) -> Folder:
    """Step I1: S0, then a git repository with no remote and one commit `base` (a format-1 PRD)."""
    folder = S0(tmp, monkeypatch)
    _init_and_commit(tmp, "I1")
    return folder


def I0(tmp: Path, monkeypatch) -> Folder:
    """Step I0: I1, with `format: 2` inserted after line 3 of prd.md before its git commands."""
    folder = S0(tmp, monkeypatch)
    folder.insert_after("prd.md", 3, "format: 2")
    _init_and_commit(tmp, "I0")
    return folder


def _init_and_commit(tmp: Path, step: str) -> None:
    git(tmp, step, "init", "-q")
    git(tmp, step, "config", "user.name", "Sample")
    git(tmp, step, "config", "user.email", "sample@example.com")
    git(tmp, step, "config", "commit.gpgsign", "false")
    git(tmp, step, "config", "core.hooksPath", "/dev/null")
    git(tmp, step, "add", "-A")
    git(tmp, step, "commit", "-q", "-m", "base")


def ledger_commit(tmp: Path, step: str, files: dict[str, list[str]]) -> str:
    """A ledger commit of <files>: hash-object -w, mktree and commit-tree, no parent, message `seed`,
    its tree holding only <files>, each line ending in a newline. Returns the commit's id."""
    entries = []
    for name, lines in files.items():
        blob = git(tmp, step, "hash-object", "-w", "--stdin", stdin="".join(line + "\n" for line in lines)).strip()
        entries.append(f"100644 blob {blob}\t{name}\n")
    tree = git(tmp, step, "mktree", stdin="".join(entries)).strip()
    return git(tmp, step, "commit-tree", tree, "-m", "seed").strip()


def IL(tmp: Path, lines: list[str], step: str = "IL") -> str:
    """Step IL(<list>): refs/heads/prd-ids at a ledger commit of `orders.ids` holding <list>.
    Returns the commit's id."""
    sha = ledger_commit(tmp, step, {"orders.ids": lines})
    git(tmp, step, "update-ref", "refs/heads/prd-ids", sha)
    return sha


def run_ledger_lint(tmp: Path) -> subprocess.CompletedProcess:
    """LINT, with <tmp> as its working directory and the ID ledger cases' environment; stdout and
    stderr captured as bytes and decoded as strict UTF-8 with no newline translation; the case gives no
    `stdin:`, so the command reads an empty standard input (Harness, Subprocess environment)."""
    r = subprocess.run(
        [sys.executable, str(LINT), PRD_REL], cwd=tmp, env=ledger_env(), input=b"", capture_output=True
    )
    return subprocess.CompletedProcess(r.args, r.returncode, r.stdout.decode("utf-8"), r.stderr.decode("utf-8"))


def assert_stdout(r, text: str) -> None:
    """stdout: the whole stdout, byte for byte."""
    assert r.stdout == text, f"expected stdout {text!r}\n{_show(r)}"


def assert_lines_any_order_exact(r, lines: list[str]) -> None:
    """stdout_lines_any_order_exact: the stdout lines (str.splitlines()) are the listed lines, in any order."""
    assert sorted(r.stdout.splitlines()) == sorted(lines), f"expected exactly the lines {lines!r}\n{_show(r)}"
