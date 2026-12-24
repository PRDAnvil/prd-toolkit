"""The revised-block cases of test-cases/change.yaml that carry `known-failing: E-193` (AC-259.11, AC-260.11,
AC-262.12, AC-516.9).

Each case's `symptom:` is checked on each run, in run order, right after that run and before its own assertions
and the case's `effects` (testing.md, the change paragraph); when it holds, the test raises KnownFailure, the one
exception its strict xfail marker accepts. Any other failure is not the known one.
"""
from __future__ import annotations

import pytest

from change_support import (
    GA, GC, GF, GQ, GR, GV, F2, FI, G0, VA, VB, KnownFailure, ORDERS_REL, Case, Result, changelog_body, diff,
    exit_is, given, git_out, head_sha, one_json_line, run_case, snapshot, stderr_is, stdout_is,
)
from change_support import case  # noqa: F401  (the fixture that builds each case's `setup:`)

E193 = pytest.mark.xfail(strict=True, raises=KnownFailure, reason="E-193")


# -- symptom clauses (testing.md, the change paragraph) --

def _line_starts(r: Result, text: str) -> bool:
    return any(line.startswith(text) for line in r.lines)


def _last_line_is(r: Result, text: str) -> bool:
    return bool(r.lines) and r.lines[-1] == text


def _no_line_contains(r: Result, text: str) -> bool:
    return not any(text in line for line in r.lines)


def _file_line(c: Case, rel: str, n: int) -> str | None:
    """Line `n` (from 1) of a file of the PRD folder, as it is in the working tree."""
    path = c.orders / rel
    if not path.is_file():
        return None
    lines = path.read_bytes().decode("utf-8").splitlines()
    return lines[n - 1] if len(lines) >= n else None


def _head_file_line(c: Case, rel: str, n: int) -> str | None:
    """Line `n` (from 1) of a file of the PRD folder as `git show HEAD:<path>` prints it."""
    r = git_out(c, "show", "--no-color", f"HEAD:{ORDERS_REL}/{rel}")
    if r.exit != 0:
        return None
    lines = r.stdout.splitlines()
    return lines[n - 1] if len(lines) >= n else None


def _cells(row: str) -> list[str]:
    return [cell.strip() for cell in row.strip().strip("|").split("|")]


def _last_change_cell(c: Case) -> str | None:
    """The Change cell of prd.md's last §14 body row, by the column the §14 header names `Change`."""
    lines = (c.orders / "prd.md").read_bytes().decode("utf-8").splitlines()
    try:
        body = changelog_body(lines)
    except AssertionError:
        return None
    if not body:
        return None
    head = next((lines[i - 2] for i, line in enumerate(lines) if line == body[0] and i >= 2), None)
    if head is None or "Change" not in _cells(head):
        return None
    cells = _cells(body[-1])
    at = _cells(head).index("Change")
    return cells[at] if len(cells) > at else None


def _known(holds: bool, what: str) -> None:
    if holds:
        raise KnownFailure(what)


# -- the cases --

@E193
@given(G0, VA)
def test_bump_reports_revised_block_still_verified(case):
    """@prd T-259.12 known-failing E-193"""
    before = snapshot(case.tmp)

    r1 = run_case(case, "python CHANGE bump docs/prd/orders --base HEAD")
    _known(r1.exit == 0 and r1.err == b"" and _line_starts(r1, "needs judgment AC-003.1 ")
           and _last_line_is(r1, "level needs judgment") and _no_line_contains(r1, "FR-003"),
           f"E-193 symptom on run_1\n{r1}")

    r2 = run_case(case, "python CHANGE bump docs/prd/orders --base HEAD --json")
    _known(r2.exit == 0 and r2.err == b"" and _line_starts(r2, "needs judgment AC-003.1 ")
           and _last_line_is(r2, "level needs judgment") and _no_line_contains(r2, "FR-003"),
           f"E-193 symptom on run_2\n{r2}")

    exit_is(r1, 0)
    stderr_is(r1, "")
    stdout_is(r1, "needs judgment AC-003.1 features/import.md:20 an AC whose text changed (not equal after "
                  "lowercasing, removing punctuation and collapsing whitespace)\n"
                  "revised-status FR-003 features/import.md:18 revised and still verified; set its Status: to "
                  "approved\n"
                  "level needs judgment\n")
    exit_is(r2, 0)
    stderr_is(r2, "")
    doc = one_json_line(r2)
    assert doc.get("revised") == [{"id": "FR-003", "file": "features/import.md", "line": 18,
                                   "status": "verified"}], str(r2)
    assert doc.get("level") == "needs judgment", str(r2)

    changed = diff(before, snapshot(case.tmp))
    assert changed == [], f"files changed: {changed}"


@E193
@given(G0, VA, VB)
def test_record_refuses_revised_blocks_still_verified_and_live(case):
    """@prd T-260.12 known-failing E-193"""
    orders_before = snapshot(case.orders, skip_git=False)

    r = run_case(case, "python CHANGE record docs/prd/orders --base HEAD --bump minor "
                       "--change 'Print the key and the skipped rows'")
    cell = _last_change_cell(case)
    _known(r.exit == 0 and cell is not None and cell.endswith("; pending")
           and _file_line(case, "features/import.md", 18) == "Status: verified"
           and _file_line(case, "features/import.md", 25) == "Status: live (since 1.0.0)",
           f"E-193 symptom\n{r}")

    exit_is(r, 1)
    stdout_is(r, "")
    stderr_is(r, "refused: revised and still built, verified or live: FR-003 (verified), FR-004 (live); set each "
                 "Status: to approved\n")

    orders_after = snapshot(case.orders, skip_git=False)
    assert orders_after.get("prd.md") == orders_before.get("prd.md"), "prd.md changed"
    changed = diff(orders_before, orders_after)
    assert changed == [], f"files under docs/prd/orders changed: {changed}"


@E193
@given(G0, GQ, GA, GR, VA, GV)
def test_approve_refuses_revised_block_with_head_as_base(case):
    """@prd T-262.14 known-failing E-193"""
    g0 = case.shas["G0"]
    before = snapshot(case.tmp)

    r = run_case(case, "python CHANGE approve docs/prd/orders --reply approved --dry-run DRY")
    _known(r.exit == 0 and head_sha(case) != g0
           and _head_file_line(case, "features/import.md", 18) == "Status: verified",
           f"E-193 symptom\n{r}")

    exit_is(r, 1)
    stdout_is(r, "")
    stderr_is(r, "refused: revised and still built, verified or live: FR-003 (verified); set each Status: to "
                 "approved\n")

    changed = diff(before, snapshot(case.tmp))
    assert changed == [], f"files under <tmp> changed: {changed}"
    log = git_out(case, "log", "--format=%H")
    assert log.exit == 0 and log.stdout.splitlines() == [g0], f"git log\n{log}\nexpected only {g0}"


@E193
@given(G0, GF, F2, FI, VA, GC)
def test_check_reports_revised_block_in_range(case):
    """@prd T-516.11 known-failing E-193"""
    before = snapshot(case.tmp)

    r = run_case(case, "python CHANGE check docs/prd/orders main..feat/ids")
    _known(r.exit == 0 and r.err == b"" and _no_line_contains(r, "FR-003"), f"E-193 symptom\n{r}")

    exit_is(r, 1)
    stderr_is(r, "")
    stdout_is(r, "features/import.md:18: revised-status: FR-003 is revised and still verified; set its Status: to "
                 "approved\n")

    changed = diff(before, snapshot(case.tmp))
    assert changed == [], f"files changed: {changed}"
