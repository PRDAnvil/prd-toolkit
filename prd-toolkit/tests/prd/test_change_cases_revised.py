"""The revised-block cases of test-cases/change.yaml (AC-259.11, AC-260.11, AC-262.12, AC-516.9).

The four tests that were strict expected failures on E-193 are un-marked (the --fixes build's write round); the
symptom check each still runs right after its run makes a recurrence of E-193 fail the test, with the symptom
named in the message.
"""
from __future__ import annotations

from change_support import (
    GA, GC, GF, GQ, GR, GV, F2, FI, G0, VA, VB, VC, VD, VE, VF, VG, VS, VT, VW, KnownFailure, ORDERS_REL, Case,
    Result, V18, VP, changelog_body, diff, exit_is, given, git_out, head_sha, no_file_changes, one_json_line,
    run_case, snapshot, stderr_is, stdout_contains_line, stdout_is,
)
from change_support import case  # noqa: F401  (the fixture that builds each case's `setup:`)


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

@given(G0, VA)
def test_bump_reports_revised_block_still_verified(case):
    """@prd T-259.12"""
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


@given(G0, VA, VB)
def test_record_refuses_revised_blocks_still_verified_and_live(case):
    """@prd T-260.12"""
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


@given(G0, GQ, GA, GR, VA, GV)
def test_approve_refuses_revised_block_with_head_as_base(case):
    """@prd T-262.14"""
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


@given(G0, GF, F2, FI, VA, GC)
def test_check_reports_revised_block_in_range(case):
    """@prd T-516.11"""
    before = snapshot(case.tmp)

    r = run_case(case, "python CHANGE check docs/prd/orders main..feat/ids")
    _known(r.exit == 0 and r.err == b"" and _no_line_contains(r, "FR-003"), f"E-193 symptom\n{r}")

    exit_is(r, 1)
    stderr_is(r, "")
    stdout_is(r, "features/import.md:18: revised-status: FR-003 is revised and still verified; set its Status: to "
                 "approved\n")

    changed = diff(before, snapshot(case.tmp))
    assert changed == [], f"files changed: {changed}"


# -- the revised-block cases with no known failure --

REVISED_FR002 = "revised-status FR-002 features/import.md:11 revised and still built; set its Status: to approved"
REVISED_FR003 = "revised-status FR-003 features/import.md:18 revised and still verified; set its Status: to approved"
REVISED_FR004 = "revised-status FR-004 features/import.md:25 revised and still live; set its Status: to approved"
REVISED_FR006 = "revised-status FR-006 features/reports.md:11 revised and still live; set its Status: to approved"
REFUSED_FR003 = "refused: revised and still built, verified or live: FR-003 (verified); set each Status: to approved\n"
APPROVE = "python CHANGE approve docs/prd/orders --reply approved --dry-run DRY"


def _revised_lines(r: Result) -> list[str]:
    """The stdout lines that start `revised-status `, in order."""
    return [line for line in r.lines if line.startswith("revised-status ")]


@given(G0, VC, VD)
def test_bump_reports_built_and_live_blocks_revised(case):
    """@prd T-259.13"""
    before = snapshot(case.tmp)

    r = run_case(case, "python CHANGE bump docs/prd/orders --base HEAD")

    exit_is(r, 0)
    stderr_is(r, "")
    stdout_contains_line(r, REVISED_FR002)
    assert _revised_lines(r) == [REVISED_FR002, REVISED_FR004], str(r)
    # Both come after every item line and before the last line, which starts `level `.
    lines = r.lines
    assert lines and lines[-1].startswith("level "), str(r)
    at = [i for i, line in enumerate(lines) if line.startswith("revised-status ")]
    items = [i for i in range(len(lines) - 1) if i not in at]
    assert all(i < min(at) for i in items) and max(at) < len(lines) - 1, str(r)

    no_file_changes(before, case)


@given(G0, VW, VT, VS)
def test_bump_reports_no_revised_block_for_wording_title_or_approved(case):
    """@prd T-259.14"""
    before = snapshot(case.tmp)

    r1 = run_case(case, "python CHANGE bump docs/prd/orders --base HEAD")
    r2 = run_case(case, "python CHANGE bump docs/prd/orders --base HEAD --json")

    exit_is(r1, 0)
    stderr_is(r1, "")
    exit_is(r2, 0)
    stderr_is(r2, "")
    assert not any(line.startswith("revised-status") for line in r1.lines), str(r1)
    doc = one_json_line(r2)
    assert "revised" in doc and doc["revised"] == [], str(r2)

    no_file_changes(before, case)


@given(G0, VE, VF, VG)
def test_bump_reports_removed_ac_removed_case_and_changed_contract_item(case):
    """@prd T-259.15"""
    before = snapshot(case.tmp)

    r = run_case(case, "python CHANGE bump docs/prd/orders --base HEAD")

    exit_is(r, 0)
    stderr_is(r, "")
    stdout_contains_line(r, REVISED_FR003)
    assert _revised_lines(r) == [REVISED_FR002, REVISED_FR003, REVISED_FR006], str(r)

    no_file_changes(before, case)


@given(G0, GF, F2, FI, VA)
def test_record_refuses_before_claiming_a_change_number(case):
    """@prd T-260.13"""
    prd_before = (case.orders / "prd.md").read_bytes()
    ids_before = git_out(case, "rev-parse", "--verify", "refs/heads/prd-ids")
    assert ids_before.exit == 0, f"refs/heads/prd-ids after FI\n{ids_before}"

    r = run_case(case, "python CHANGE record docs/prd/orders --base HEAD --bump minor --change 'Print the key'")

    exit_is(r, 1)
    stdout_is(r, "")
    stderr_is(r, REFUSED_FR003)

    assert (case.orders / "prd.md").read_bytes() == prd_before, "prd.md changed"
    ids_after = git_out(case, "rev-parse", "--verify", "refs/heads/prd-ids")
    assert ids_after.exit == 0 and ids_after.stdout == ids_before.stdout, \
        f"refs/heads/prd-ids moved\nbefore: {ids_before.stdout!r}\nafter:\n{ids_after}"
    ledger = git_out(case, "show", "--no-color", "prd-ids:orders.ids")
    assert ledger.exit == 0, f"git show prd-ids:orders.ids\n{ledger}"
    claimed = [line for line in ledger.stdout.splitlines() if "CH-001" in line.split()]
    assert claimed == [], f"the ID ledger holds CH-001: {claimed}"


@given(G0, GQ, GA, GR, VA, GC, VP("<G0>"))
def test_approve_refuses_revised_block_against_the_verdict_base(case):
    """@prd T-262.15"""
    g0, gc = case.shas["G0"], case.shas["GC"]
    before = snapshot(case.tmp)

    r = run_case(case, APPROVE)

    exit_is(r, 1)
    stdout_is(r, "")
    stderr_is(r, REFUSED_FR003)

    no_file_changes(before, case)
    log = git_out(case, "log", "--format=%H")
    assert log.exit == 0 and log.stdout.splitlines() == [gc, g0], f"git log\n{log}\nexpected {gc} then {g0}"


@given(G0, GQ, GA, GR, VP("nope"))
def test_approve_refuses_a_base_that_names_no_commit(case):
    """@prd T-262.16"""
    before = snapshot(case.tmp)

    r = run_case(case, APPROVE)

    exit_is(r, 1)
    stdout_is(r, "")
    stderr_is(r, "refused: the review's base nope names no commit; review it again\n")

    no_file_changes(before, case)


@given(G0, GF, F2, FI, VA, V18("verified", "approved"), GC, V18("approved", "verified"), GC)
def test_check_passes_a_block_that_read_approved_in_the_range(case):
    """@prd T-516.12"""
    before = snapshot(case.tmp)

    r = run_case(case, "python CHANGE check docs/prd/orders main..feat/ids")

    exit_is(r, 0)
    stdout_is(r, "")
    stderr_is(r, "")

    no_file_changes(before, case)
