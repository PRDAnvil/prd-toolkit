"""Black-box tests of the trunk a PRD names (FR-565), written from the PRD alone.

Source: docs/prd/prd-toolkit/test-cases/lint-structure.yaml (T-565.1 to T-565.6, the file's
header and the comment above T-565.1), features/lint-structure.md (FR-565) and testing.md.

- S0 and the edits of prd.md by original line number are lint_structure_support's.
- "insert X after line 2 of prd.md, so it becomes line 3" is an insert before original line 3.
- A step that names a path starting with <tmp> writes that file, creating its parent folders,
  each line it lists ending in a newline; the file holds those lines and nothing else.
- A step that does not find the line it names (line 2 of prd.md is not `prd: orders`) ends
  the test as an error, not a failure: the `orders` fixture raises, so pytest reports an error.
- A case whose note says its folder is in no git checkout (T-565.3, T-565.4, T-565.5) runs lint
  with the Subprocess environment minus GIT_DIR, GIT_WORK_TREE, GIT_INDEX_FILE and
  GIT_COMMON_DIR, and first checks that `git rev-parse --show-toplevel`, run in <tmp> with that
  environment, exits other than 0: the `outside_git` fixture raises when it exits 0, so pytest
  reports an error.
"""
from __future__ import annotations

from pathlib import Path

import pytest

from lint_structure_support import GIT_ENV, Orders, check, in_git_checkout

P = "docs/prd/orders/prd.md"


class StepCannotBeDone(Exception):
    """The state a case needs was never built: raised in a fixture, so the test ends as an error."""


@pytest.fixture
def outside_git(tmp_path: Path) -> Path:
    """<tmp>, checked first to lie in no git checkout (the case file's header)."""
    if in_git_checkout(tmp_path):
        raise StepCannotBeDone(f"precondition: {tmp_path} lies in a git checkout")
    return tmp_path


@pytest.fixture
def orders(tmp_path: Path, monkeypatch) -> Orders:
    """Step S0, with line 2 of prd.md checked to be the line every trunk step names."""
    o = Orders(tmp_path, monkeypatch)
    line = o.lines("prd.md").line(2)
    if line != "prd: orders":
        raise StepCannotBeDone(f"setup: line 2 of prd.md is {line!r}, not 'prd: orders'")
    return o


def insert_after_line_2(o: Orders, *new: str) -> None:
    """Insert the lines after line 2 of prd.md, so the first of them becomes line 3."""
    o.lines("prd.md").insert_before(3, *new)


def write_lines(path: Path, *lines: str) -> None:
    """Write `path` with the lines, each ending in a newline, creating its parent folders."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(line + "\n" for line in lines), encoding="utf-8")


def test_trunk_that_is_no_branch_name(orders):
    """@prd T-565.1"""
    insert_after_line_2(orders, "trunk: a b")
    check(
        orders.run(),
        exit=1,
        exact_lines=[f"{P}:3: frontmatter: 'trunk: a b' must be a git branch name"],
        stderr="",
    )


def test_trunk_that_names_the_id_ledger(orders):
    """@prd T-565.2"""
    insert_after_line_2(orders, "trunk: prd-ids")
    check(
        orders.run(),
        exit=1,
        exact_lines=[
            f"{P}:3: frontmatter: 'trunk: prd-ids' names the ID ledger's branch, which no change merges into"
        ],
        stderr="",
    )


def test_trunk_differs_from_two_format_two_prds(outside_git, orders):
    """@prd T-565.3"""
    insert_after_line_2(orders, "format: 2", "trunk: dev")
    prds = outside_git / "docs" / "prd"
    write_lines(prds / "billing" / "prd.md", "---", "prd: billing", "format: 2", "---")
    write_lines(prds / "audit" / "prd.md", "---", "prd: audit", "format: 2", "trunk: release", "---")
    check(
        orders.run(drop=GIT_ENV),
        exit=1,
        exact_lines=[
            f"{P}:4: frontmatter: trunk 'dev' differs from audit's 'release'; "
            "the PRDs of one repository share one trunk",
            f"{P}:4: frontmatter: trunk 'dev' differs from billing's 'main'; "
            "the PRDs of one repository share one trunk",
        ],
        stderr="",
    )


def test_no_trunk_key_differs_from_a_named_trunk(outside_git, orders):
    """@prd T-565.4"""
    insert_after_line_2(orders, "format: 2")
    prds = outside_git / "docs" / "prd"
    write_lines(prds / "billing" / "prd.md", "---", "prd: billing", "format: 2", "trunk: dev", "---")
    check(
        orders.run(drop=GIT_ENV),
        exit=1,
        exact_lines=[
            f"{P}:1: frontmatter: trunk 'main' differs from billing's 'dev'; "
            "the PRDs of one repository share one trunk"
        ],
        stderr="",
    )


def test_same_trunk_format_one_and_no_prd_report_nothing(outside_git, orders):
    """@prd T-565.5"""
    insert_after_line_2(orders, "format: 2", "trunk: release/1.x")
    prds = outside_git / "docs" / "prd"
    write_lines(prds / "billing" / "prd.md", "---", "prd: billing", "format: 2", "trunk: release/1.x", "---")
    write_lines(prds / "audit" / "prd.md", "---", "prd: audit", "trunk: dev", "---")
    write_lines(prds / "notes" / "readme.txt", "trunk: other")
    check(orders.run(drop=GIT_ENV), exit=0, stdout_exact="", stderr="")


def test_format_one_prd_is_not_compared(orders):
    """@prd T-565.6"""
    write_lines(
        orders.tmp / "docs" / "prd" / "billing" / "prd.md",
        "---",
        "prd: billing",
        "format: 2",
        "trunk: dev",
        "---",
    )
    check(orders.run(), exit=0, stdout_exact="", stderr="")
