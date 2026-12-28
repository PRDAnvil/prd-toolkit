"""lint-structure FR-020 and FR-021: the prd.md frontmatter and the language table."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lint_structure_support import GIT_ENV, Orders, check, in_git_checkout  # noqa: E402

P = "docs/prd/orders/prd.md"


@pytest.fixture
def no_git_checkout(tmp_path):
    """The folder is in no git checkout: a setup check whose failure ends the test as an error."""
    if in_git_checkout(tmp_path):
        raise RuntimeError(
            f"precondition: `git rev-parse --show-toplevel` exits 0 in {tmp_path}, "
            "so the test's tmp_path lies inside a git checkout"
        )
    return tmp_path


def test_missing_owner(tmp_path, monkeypatch):
    """@prd T-020.1"""
    o = Orders(tmp_path, monkeypatch)
    o.lines("prd.md").delete(5)
    check(o.run(), exit=1, contains_line=f"{P}:1: frontmatter: missing key 'owner'", stderr="")


def test_no_frontmatter(tmp_path, monkeypatch):
    """@prd T-020.2"""
    o = Orders(tmp_path, monkeypatch)
    o.lines("prd.md").delete(1, 8)
    check(
        o.run(),
        exit=1,
        in_order=[
            f"{P}:1: frontmatter: missing key 'prd'",
            f"{P}:1: frontmatter: missing key 'version'",
            f"{P}:1: frontmatter: missing key 'status'",
            f"{P}:1: frontmatter: missing key 'owner'",
            f"{P}:1: frontmatter: missing key 'updated'",
        ],
        stderr="",
    )


def test_prd_not_lowercase(tmp_path, monkeypatch):
    """@prd T-020.3"""
    o = Orders(tmp_path, monkeypatch)
    o.lines("prd.md").replace(2, "prd: Orders")
    check(o.run(), exit=1, contains_line=f"{P}:2: frontmatter: 'prd: Orders' must be a lowercase slug equal to the folder name 'orders'", stderr="")


def test_prd_not_folder_name(tmp_path, monkeypatch):
    """@prd T-020.4"""
    o = Orders(tmp_path, monkeypatch)
    o.lines("prd.md").replace(2, "prd: sales")
    check(o.run(), exit=1, contains_line=f"{P}:2: frontmatter: 'prd: sales' must be a lowercase slug equal to the folder name 'orders'", stderr="")


def test_bad_version(tmp_path, monkeypatch):
    """@prd T-020.5"""
    o = Orders(tmp_path, monkeypatch)
    o.lines("prd.md").replace(3, "version: 1.0")
    check(o.run(), exit=1, contains_line=f"{P}:3: frontmatter: 'version: 1.0' must be X.Y.Z, digits only", stderr="")


def test_bad_status(tmp_path, monkeypatch):
    """@prd T-020.6"""
    o = Orders(tmp_path, monkeypatch)
    o.lines("prd.md").replace(4, "status: Done")
    check(o.run(), exit=1, contains_line=f"{P}:4: frontmatter: 'status: Done' must be Draft, In review or Approved", stderr="")


def test_empty_owner(tmp_path, monkeypatch):
    """@prd T-020.7"""
    o = Orders(tmp_path, monkeypatch)
    o.lines("prd.md").replace(5, "owner:")
    check(o.run(), exit=1, contains_line=f"{P}:5: frontmatter: 'owner: ' must not be empty", stderr="")


def test_bad_updated(tmp_path, monkeypatch):
    """@prd T-020.8"""
    o = Orders(tmp_path, monkeypatch)
    o.lines("prd.md").replace(6, "updated: 2026/10/29")
    check(o.run(), exit=1, contains_line=f"{P}:6: frontmatter: 'updated: 2026/10/29' must be YYYY-MM-DD", stderr="")


def test_bad_language(tmp_path, monkeypatch):
    """@prd T-020.9"""
    o = Orders(tmp_path, monkeypatch)
    o.lines("prd.md").insert_before(8, "language: EN")
    check(
        o.run(),
        exit=1,
        contains_line=f"{P}:8: frontmatter: 'language: EN' must match ^[a-z]{{2,3}}$",
        not_contains="language-table",
        stderr="",
    )


def test_sql_dialect_absent(tmp_path, monkeypatch):
    """@prd T-020.10"""
    o = Orders(tmp_path, monkeypatch)
    o.lines("prd.md").delete(7)
    check(o.run(), exit=1, contains_line=f"{P}:1: frontmatter: missing key 'sql-dialect' (required because contracts/schema.sql exists)", stderr="")


def test_sql_dialect_unknown(tmp_path, monkeypatch):
    """@prd T-020.11"""
    o = Orders(tmp_path, monkeypatch)
    o.lines("prd.md").replace(7, "sql-dialect: nosuch")
    check(o.run(), exit=1, contains=f"{P}:7: frontmatter: 'sql-dialect: nosuch' is not a sqlglot dialect (", stderr="")


def test_sql_dialect_empty(tmp_path, monkeypatch):
    """@prd T-020.12"""
    o = Orders(tmp_path, monkeypatch)
    o.lines("prd.md").replace(7, "sql-dialect:")
    check(o.run(), exit=1, contains_line=f"{P}:7: frontmatter: missing key 'sql-dialect' (required because contracts/schema.sql exists)", stderr="")


def test_no_schema_no_dialect_check(tmp_path, monkeypatch):
    """@prd T-020.13"""
    o = Orders(tmp_path, monkeypatch)
    o.delete("contracts/schema.sql")
    o.lines("prd.md").delete(7)
    check(o.run(), exit=1, not_contains="sql-dialect", stderr="")


def test_missing_owner_despite_later_line(tmp_path, monkeypatch):
    """@prd T-020.14"""
    o = Orders(tmp_path, monkeypatch)
    o.lines("prd.md").delete(5).replace(53, "owner: ops")
    check(o.run(), exit=1, contains_line=f"{P}:1: frontmatter: missing key 'owner'", stderr="")


def _insert_format_after_line_2(o, line):
    """Insert `line` after line 2 of prd.md (prd: orders), so it becomes line 3.

    Called from a fixture only: a step that cannot be done (line 2 is missing or is not
    `prd: orders`, or the inserted line does not become line 3) raises there, so the test ends
    as an error, not a failure (the case file's header).
    """
    edit = o.lines("prd.md")
    if len(edit.original) < 3:
        raise RuntimeError(f"setup: prd.md holds {len(edit.original)} lines, so no line follows line 2")
    if edit.line(2) != "prd: orders":
        raise RuntimeError(f"setup: line 2 of prd.md is {edit.line(2)!r}, not 'prd: orders'")
    edit.insert_before(3, line)
    after = edit.text().split("\n")
    if after[1] != "prd: orders" or after[2] != line:
        raise RuntimeError(f"setup: lines 2 and 3 of prd.md are {after[1:3]!r} after the step")
    return o


@pytest.fixture
def format_01(tmp_path, monkeypatch):
    """S0, then `format: 01` as line 3 of prd.md (T-020.15's setup)."""
    return _insert_format_after_line_2(Orders(tmp_path, monkeypatch), "format: 01")


@pytest.fixture
def format_1(tmp_path, monkeypatch):
    """S0, then `format: 1` as line 3 of prd.md (T-020.17's setup)."""
    return _insert_format_after_line_2(Orders(tmp_path, monkeypatch), "format: 1")


@pytest.fixture
def format_2_outside_git(no_git_checkout, monkeypatch):
    """S0, then `format: 2` as line 3 of prd.md, in no git checkout (T-020.18's setup)."""
    return _insert_format_after_line_2(Orders(no_git_checkout, monkeypatch), "format: 2")


def test_format_malformed(format_01):
    """@prd T-020.15"""
    check(
        format_01.run(),
        exit=1,
        contains_line=f"{P}:3: frontmatter: 'format: 01' must be a whole number from 1",
        stderr="",
    )


def test_format_newer_is_the_only_finding(tmp_path, monkeypatch):
    """@prd T-020.16"""
    o = Orders(tmp_path, monkeypatch)
    o.lines("prd.md").replace(2, "prd: Orders").insert_before(3, "format: 4")
    check(
        o.run(),
        exit=1,
        exact_lines=[
            f"{P}:3: frontmatter: 'format: 4' is newer than this toolkit, which reads formats 1, 2 and 3; "
            "update prd-toolkit, then run prd hooks install to refresh .prd-toolkit/"
        ],
        stderr="",
    )


def test_format_one_lints_clean(format_1):
    """@prd T-020.17"""
    check(format_1.run(), exit=0, stdout_exact="", stderr="")


def test_format_two_lints_clean_outside_git(format_2_outside_git):
    """@prd T-020.18"""
    check(format_2_outside_git.run(drop=GIT_ENV), exit=0, stdout_exact="", stderr="")


@pytest.fixture
def format_three_outside_git(no_git_checkout, monkeypatch):
    """S0 and `format: 3` as line 3 of prd.md, in no git checkout.

    A setup step that cannot be done (line 2 is not `prd: orders`) raises here, in a fixture, so
    the test ends as an error, not a failure.
    """
    o = Orders(no_git_checkout, monkeypatch)
    edit = o.lines("prd.md")
    if edit.line(2) != "prd: orders":
        raise RuntimeError(f"setup: line 2 of prd.md is {edit.line(2)!r}, not 'prd: orders'")
    edit.insert_before(3, "format: 3")
    after = edit.text().split("\n")
    if after[1] != "prd: orders" or after[2] != "format: 3":
        raise RuntimeError(f"setup: lines 2 and 3 of prd.md are {after[1:3]!r} after the step")
    return o


def test_format_three_outside_git_gets_no_format_finding(format_three_outside_git):
    """@prd T-020.19"""
    # No format finding, as for format 2 (T-020.18): the one line is the stacks rule's, for a
    # format-3 folder with no stacks/ folder (AC-569.2).
    check(
        format_three_outside_git.run(drop=GIT_ENV),
        exit=1,
        exact_lines=[
            f"{P}:3: stacks: format: 3 needs a stacks/ folder that holds a file stacks/<stack>.md for each stack"
        ],
        stderr="",
    )


def test_language_without_table(tmp_path, monkeypatch):
    """@prd T-021.1"""
    o = Orders(tmp_path, monkeypatch)
    o.lines("prd.md").insert_before(8, "language: fr")
    check(o.run(), exit=1, contains_line=f"{P}:8: language-table: language 'fr' has no table", stderr="")


def test_language_with_table(tmp_path, monkeypatch):
    """@prd T-021.2"""
    o = Orders(tmp_path, monkeypatch)
    o.lines("prd.md").insert_before(8, "language: es")
    check(o.run(), not_contains="language-table", stderr="")
