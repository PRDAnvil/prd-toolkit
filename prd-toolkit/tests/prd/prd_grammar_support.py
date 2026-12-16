"""Shared helpers for the prd-grammar black-box tests (test-cases/prd-grammar.yaml).

Every reading here follows the conventions in the header of test-cases/prd-grammar.yaml: %NC%, %LB%, %RB%,
<repo>, <tmp>, TPL, REF, LINES, flat, FILL, LINT, S0, EX, SLOT and the expect.output keys. No helper reads a
section, a table, a cell or a code fence (except EX, which the header defines): every check works on a file's
whole text or on its whole lines.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

# <repo>: prd-toolkit/tests/prd/<file> -> parents[0] prd, [1] tests, [2] prd-toolkit, [3] the repository root.
REPO = Path(__file__).resolve().parents[3]
TEMPLATES = REPO / "prd-toolkit" / "templates" / "prd"
REFERENCES = REPO / "prd-toolkit" / "references"
FIXTURES = REPO / "docs" / "prd" / "prd-toolkit" / "contracts" / "fixtures"
LINT_SCRIPT = REPO / "prd-toolkit" / "scripts" / "prd_lint.py"

PLUGINS_NONE = FIXTURES / "lint-cli" / "plugins_none.json"
PLUGINS_SUPERPOWERS = FIXTURES / "lint-cli" / "plugins_superpowers.json"
ORDERS = FIXTURES / "lint-cli" / "orders.yaml"

# SLOT = the Python regex \{\{[^{}\n]*\}\} (header of test-cases/prd-grammar.yaml).
SLOT = r"\{\{[^{}\n]*\}\}"

# Harness, Subprocess environment: the runner's environment minus these.
_DROPPED = ("PYTHONIOENCODING", "PYTHONPATH", "PYTHONHOME", "PRD_LINT_CI", "PRD_HELP_DIR", "PRD_IDS_IDENTITY")
_GIT_DROPPED = ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR")


class KnownFailure(Exception):
    """Raised by a known-failing test when its expect fails while every clause of its case's symptom holds."""


# ---------------------------------------------------------------- files and fixtures


def read_text(p: Path) -> str:
    """A file's bytes decoded as UTF-8, with no newline translation. A missing file, one that is not a regular
    file or one that is not UTF-8 is a test failure that names it (testing.md, the prd-grammar paragraph)."""
    if p.is_symlink():
        pytest.fail(f"not a regular file (a symbolic link): {p}")
    if not p.exists():
        pytest.fail(f"missing file: {p}")
    if not p.is_file():
        pytest.fail(f"not a regular file: {p}")
    try:
        return p.read_bytes().decode("utf-8")
    except UnicodeDecodeError as e:
        pytest.fail(f"not UTF-8: {p}: {e}")


def fixture(name: str) -> Path:
    """The one file under contracts/fixtures/<dir>/ named <stem>.yaml or <stem>.json; none, or more than one,
    is a test failure."""
    d, stem = name.split("/", 1)
    found = [p for p in (FIXTURES / d / f"{stem}.yaml", FIXTURES / d / f"{stem}.json") if p.is_file()]
    if len(found) != 1:
        pytest.fail(f"fixture {name}: {len(found)} files named {stem}.yaml or {stem}.json, not one")
    return found[0]


def texts() -> dict:
    """Fixture prd-grammar/texts, read with yaml.safe_load (testing.md Fixtures)."""
    return yaml.safe_load(read_text(fixture("prd-grammar/texts")))


def tok(value):
    """Replace %NC%, %LB% and %RB% by the fixture's texts in a string, or in every string of a structure."""
    t = texts()

    def one(v):
        if isinstance(v, str):
            return v.replace("%NC%", t["nc"]).replace("%LB%", t["lb"]).replace("%RB%", t["rb"])
        if isinstance(v, list):
            return [one(x) for x in v]
        if isinstance(v, tuple):
            return tuple(one(x) for x in v)
        if isinstance(v, dict):
            return {one(k): one(x) for k, x in v.items()}
        return v

    return one(value)


def TPL(p: str) -> str:
    return read_text(TEMPLATES / p)


def REF(n: str) -> str:
    return read_text(REFERENCES / n)


def LINES(x: str) -> list[str]:
    return x.splitlines()


def flat(x: str) -> str:
    """x with every run of white space replaced by one space, stripped."""
    return re.sub(r"\s+", " ", x).strip()


def template_files() -> list[Path]:
    """Every regular file under <repo>/prd-toolkit/templates/prd in the working tree, sorted."""
    return sorted(p for p in TEMPLATES.rglob("*") if p.is_file() and not p.is_symlink())


# ---------------------------------------------------------------- expect.output keys


def _show(lines: list[str]) -> str:
    return "\n".join(f"{i + 1}: {ln!r}" for i, ln in enumerate(lines))


def first_lines(text: str, items: list[str]) -> None:
    got = LINES(text)[: len(items)]
    assert got == items, f"first lines differ:\n{_show(got)}"


def last_lines(text: str, items: list[str]) -> None:
    lines = LINES(text)
    got = lines[-len(items):] if len(lines) >= len(items) else lines
    assert got == items, f"last lines differ:\n{_show(got)}"


def _in_order(lines: list[str], items: list[str], match) -> None:
    pos = 0
    for item in items:
        while pos < len(lines) and not match(lines[pos], item):
            pos += 1
        assert pos < len(lines), f"no line for {item!r} after the lines matched before it"
        pos += 1


def lines_in_order(text: str, items: list[str]) -> None:
    _in_order(LINES(text), items, lambda ln, it: ln == it)


def lines_in_order_prefixes(text: str, items: list[str]) -> None:
    _in_order(LINES(text), items, lambda ln, it: ln.startswith(it))


def _starts(ln: str, item: str) -> bool:
    return ln == "" if item == "" else ln.startswith(item)


def prefix_block(text: str, items: list[str]) -> None:
    lines = LINES(text)
    n = len(items)
    for i in range(len(lines) - n + 1):
        if all(_starts(lines[i + k], items[k]) for k in range(n)):
            return
    raise AssertionError(f"no {n} consecutive lines start with {items!r}")


def holds(text: str, items: list[str]) -> None:
    missing = [s for s in items if s not in text]
    assert missing == [], f"not held: {missing!r}"


def _lacks_one(text: str, item: str, flags: int) -> bool:
    if item.startswith("re:"):
        return re.search(item[3:], text, flags) is None
    return item not in text


def lacks(text: str, items: list[str]) -> None:
    found = [s for s in items if not _lacks_one(text, s, re.MULTILINE)]
    assert found == [], f"found what must be absent: {found!r}"


def holds_in_order(text: str, items: list[str]) -> None:
    pos = 0
    for s in items:
        j = text.find(s, pos)
        assert j >= 0, f"{s!r} not found after offset {pos}"
        pos = j + len(s)


def holds_flat(text: str, items: list[str]) -> None:
    holds(flat(text), items)


def lacks_flat(text: str, items: list[str]) -> None:
    f = flat(text)
    found = [s for s in items if not _lacks_one(f, s, 0)]
    assert found == [], f"found in flat(text) what must be absent: {found!r}"


def holds_flat_in_order(text: str, items: list[str]) -> None:
    holds_in_order(flat(text), items)


def findall(text: str, pattern: str, matches: list[str]) -> None:
    rx = SLOT if pattern == "SLOT" else pattern
    got = re.findall(rx, text, re.MULTILINE)
    assert got == matches, f"findall {pattern!r} gave {got!r}"


def parsed(text: str, value) -> None:
    assert yaml.safe_load(text) == value


def line_count(text: str, n: int) -> None:
    assert len(LINES(text)) == n, f"{len(LINES(text))} lines, not {n}"


def check_known(expect, symptom_clauses: list[bool], label: str) -> None:
    """Run `expect`; on its failure raise KnownFailure when every symptom clause holds, else re-raise."""
    try:
        expect()
    except AssertionError as e:
        if all(symptom_clauses):
            raise KnownFailure(f"{label}: {e}") from e
        raise AssertionError(f"not the known failure ({label}'s symptom does not hold): {e}") from e


# ---------------------------------------------------------------- runs


def stdout_lines(r: subprocess.CompletedProcess) -> list[str]:
    return r.stdout.decode("utf-8").splitlines()


def matches_any_line(pattern: str, lines: list[str]) -> bool:
    assert pattern.startswith("re:"), pattern
    rx = re.compile(pattern[3:])
    return any(rx.search(ln) for ln in lines)


def run_env(**extra: str) -> dict:
    env = {k: v for k, v in os.environ.items() if k not in _DROPPED}
    env.update(extra)
    return env


def git_env() -> dict:
    env = run_env()
    for k in _GIT_DROPPED:
        env.pop(k, None)
    return env


def git_ls_files(path: str) -> list[str]:
    """`git -C <repo> ls-files <path>` as T-295.1 writes it (no `-z`), with the Subprocess environment minus the
    git variables and an empty standard input; its stdout lines, read as bytes and decoded as UTF-8, unsorted."""
    r = subprocess.run(
        ["git", "-C", str(REPO), "ls-files", path],
        capture_output=True,
        stdin=subprocess.DEVNULL,
        env=git_env(),
    )
    assert r.returncode == 0, r.stderr.decode("utf-8", "replace")
    return r.stdout.decode("utf-8").splitlines()


def LINT(tmp: Path, folder: str, plugins: Path) -> subprocess.CompletedProcess:
    """python <repo>/prd-toolkit/scripts/prd_lint.py <folder>, cwd <tmp>, PRD_PLUGINS_FILE set; bytes captured."""
    return subprocess.run(
        [sys.executable, str(LINT_SCRIPT), folder],
        cwd=tmp,
        capture_output=True,
        stdin=subprocess.DEVNULL,
        env=run_env(PRD_PLUGINS_FILE=str(plugins.resolve())),
    )


def copy_templates(dest: Path) -> None:
    shutil.copytree(TEMPLATES, dest)


def FILL(tmp: Path) -> Path:
    t = texts()
    lb, rb = t["lb"], t["rb"]
    sample = tmp / "docs" / "prd" / "sample"
    copy_templates(sample)
    swaps = {
        f"{lb}project{rb}": "sample",
        f"{lb}owner{rb}": "Sample Owner",
        f"{lb}date{rb}": "2026-10-29",
        f"{lb}sql_dialect{rb}": "postgres",
    }
    for p in sorted(sample.rglob("*")):
        if not p.is_file() or p.name == ".gitkeep":
            continue
        text = p.read_text(encoding="utf-8")
        for old, new in swaps.items():
            text = text.replace(old, new)
        p.write_text(text, encoding="utf-8")
    return sample


def S0(tmp: Path) -> Path:
    """Write each entry of fixture lint-cli/orders to <tmp>/docs/prd/orders/<key>."""
    orders = tmp / "docs" / "prd" / "orders"
    data = yaml.safe_load(ORDERS.read_text(encoding="utf-8"))
    for key, text in data.items():
        p = orders / key
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(text.encode("utf-8"))
    return orders


# ---------------------------------------------------------------- EX

_EX_FIRST = re.compile(r"^(?:#|--|<!--) file: (contracts/\S+?)(?: -->)?$")


def _is_fence(ln: str) -> bool:
    return ln.startswith("```")


def EX() -> list[tuple[str, str]]:
    """(path, text) of each fenced block of REF(contract-types.md) whose first line names a contract file."""
    lines = LINES(REF("contract-types.md"))
    blocks = []
    i = 0
    while i < len(lines):
        if _is_fence(lines[i]):
            j = i + 1
            while j < len(lines) and not _is_fence(lines[j]):
                j += 1
            body = lines[i + 1 : j]
            if body:
                m = _EX_FIRST.match(body[0])
                if m:
                    blocks.append((m.group(1), "\n".join(body) + "\n"))
            i = j + 1
        else:
            i += 1
    return blocks
