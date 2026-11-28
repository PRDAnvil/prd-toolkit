"""Shared helpers for the prd-grammar black-box tests (test-cases/prd-grammar.yaml).

Every reading here follows the conventions in the header of test-cases/prd-grammar.yaml:
%NC%, %LB%, %RB%, <repo>, <tmp>, TPL, REF, LINES, H2, SECTION, flat, FILL, LINT, S0 and EX.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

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
TEXTS = FIXTURES / "prd-grammar" / "texts.yaml"

# Harness, Subprocess environment: the runner's environment minus these.
_DROPPED = ("PYTHONIOENCODING", "PYTHONPATH", "PYTHONHOME", "PRD_LINT_CI", "PRD_HELP_FILE")
_GIT_DROPPED = ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR")


class KnownFailure(Exception):
    """Raised by a known-failing test when it sees exactly its case's symptom."""


# ---------------------------------------------------------------- tokens


def texts() -> dict:
    """Fixture prd-grammar/texts, read with yaml.safe_load (testing.md Fixtures)."""
    return yaml.safe_load(TEXTS.read_text(encoding="utf-8"))


def tok(value):
    """Replace %NC%, %LB% and %RB% by the fixture's texts in a string, or in every string of a structure."""
    t = texts()
    if isinstance(value, str):
        return value.replace("%NC%", t["nc"]).replace("%LB%", t["lb"]).replace("%RB%", t["rb"])
    if isinstance(value, list):
        return [tok(v) for v in value]
    if isinstance(value, tuple):
        return tuple(tok(v) for v in value)
    if isinstance(value, dict):
        return {tok(k): tok(v) for k, v in value.items()}
    return value


# ---------------------------------------------------------------- readings


def TPL(p: str) -> str:
    return (TEMPLATES / p).read_text(encoding="utf-8")


def REF(n: str) -> str:
    return (REFERENCES / n).read_text(encoding="utf-8")


def LINES(x: str) -> list[str]:
    """x split into lines; index 0 is line 1."""
    return x.splitlines()


def line(x: str, n: int) -> str:
    """Line n (numbered from 1) of x."""
    lines = LINES(x)
    assert len(lines) >= n, f"the text has {len(lines)} lines, no line {n}"
    return lines[n - 1]


def _is_fence(ln: str) -> bool:
    return ln.startswith("```")


def outside_fences(lines: list[str]) -> list[tuple[int, str]]:
    """(index, line) of the lines outside code fences; the fence lines themselves are left out."""
    out = []
    inside = False
    for i, ln in enumerate(lines):
        if _is_fence(ln):
            inside = not inside
            continue
        if not inside:
            out.append((i, ln))
    return out


def _h2_positions(lines: list[str]) -> list[tuple[int, str]]:
    return [(i, ln[3:]) for i, ln in outside_fences(lines) if ln.startswith("## ")]


def H2(x: str) -> list[str]:
    return [h for _, h in _h2_positions(LINES(x))]


def SECTION(x: str, h: str) -> list[str]:
    """The lines after the first H2 line h, up to the next H2 line or the end."""
    lines = LINES(x)
    pos = _h2_positions(lines)
    starts = [i for i, head in pos if head == h]
    assert starts, f"no H2 line '## {h}' outside code fences"
    start = starts[0]
    later = [i for i, _ in pos if i > start]
    end = later[0] if later else len(lines)
    return lines[start + 1 : end]


def flat(x) -> str:
    if isinstance(x, list):
        x = "\n".join(x)
    return re.sub(r"\s+", " ", x).strip()


def cells(row: str) -> list[str]:
    """A table line split into cells on `|`, each stripped; the empty text before the first `|` and after
    the last `|` is not a cell."""
    s = row.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|"):
        s = s[:-1]
    return [c.strip() for c in s.split("|")]


def tables(lines: list[str]) -> list[list[str]]:
    """Each run of consecutive lines that start with `|`, outside code fences, in document order."""
    out: list[list[str]] = []
    current: list[str] = []
    prev = -2
    for i, ln in outside_fences(lines):
        if ln.startswith("|"):
            if current and prev != i - 1:
                out.append(current)
                current = []
            current.append(ln)
            prev = i
        elif current:
            out.append(current)
            current = []
    if current:
        out.append(current)
    return out


def data_rows(table: list[str]) -> list[list[str]]:
    """The cells of a table's rows after its header (line 1) and separator (line 2)."""
    assert len(table) >= 2, f"a table of {len(table)} line(s) has no header and separator: {table!r}"
    return [cells(r) for r in table[2:]]


def stdout_lines(r: subprocess.CompletedProcess) -> list[str]:
    return r.stdout.decode("utf-8").splitlines()


def matches_any_line(pattern: str, lines: list[str]) -> bool:
    assert pattern.startswith("re:"), pattern
    rx = re.compile(pattern[3:])
    return any(rx.search(ln) for ln in lines)


def lacks(text: str, item: str) -> bool:
    """True when `item` (a string, or a "re:" regex) does not occur in `text`."""
    if item.startswith("re:"):
        return re.search(item[3:], text) is None
    return item not in text


# ---------------------------------------------------------------- runs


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


def template_files() -> list[Path]:
    return sorted(p for p in TEMPLATES.rglob("*") if p.is_file())
