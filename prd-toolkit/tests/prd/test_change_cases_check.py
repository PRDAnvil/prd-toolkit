"""Check a range of a format-2 PRD before it merges (features/change.md FR-516; test-cases/change.yaml)."""
from __future__ import annotations

from change_support import (
    F2, FB, FI, FL, FN, G0, GA, GC, GF, LO, LX, append, case, exit_is, given, git_in_tmp, line_becomes,
    no_file_changes, one_json_line, prd_ids_absent, run_case, snapshot, stderr_is, stderr_single_line_starts,
    stdout_is, text_once,
)

__all__ = ["case"]

CHECK = "python CHANGE check docs/prd/orders main..feat/ids"

_APPEND_X = append("features/import.md", "x", name="append the line `x` to features/import.md")
_FIRST_RELEASE = text_once("prd.md", "Initial release; no dry run (fixture)", "First release; no dry run (fixture)")
_ROW_1_2_0 = "| 1.2.0 | CH-001 | 2026-12-01 | a wording fix; no dry run (wording only) | - |"
_APPEND_1_2_0 = append("prd.md", _ROW_1_2_0, name=f"append to prd.md the row `{_ROW_1_2_0}`")
_SINCE_1_1_0 = line_becomes("features/import.md", 25, "Status: live (since 1.0.0)", "Status: live (since 1.1.0)")
_REMOVE_ORIGIN = git_in_tmp("in <tmp>: git remote remove origin", ["remote", "remove", "origin"])
_BACKUP_ONLY = git_in_tmp("in <tmp>: git remote remove origin; git remote add backup <tmp2>/backup.git",
                          ["remote", "remove", "origin"], ["remote", "add", "backup", "<tmp2>/backup.git"])


def checked_run(case, command: str):
    """One run that must change no file under <tmp>."""
    before = snapshot(case.tmp)
    r = run_case(case, command)
    no_file_changes(before, case)
    return r


@given(G0, GF, F2, FB, FL, _APPEND_X)
def test_t516_1_landed_range_has_no_finding(case):
    """@prd T-516.1"""
    r = checked_run(case, CHECK)
    exit_is(r, 0)
    stdout_is(r, "")
    stderr_is(r, "")


@given(G0, GF, F2, FI, _FIRST_RELEASE, GC)
def test_t516_2_history(case):
    """@prd T-516.2"""
    r = checked_run(case, CHECK)
    exit_is(r, 1)
    stderr_is(r, "")
    stdout_is(r, "prd.md:93: history: §14 row 1 differs from main's; landed rows are never edited or reordered\n")


@given(G0, GF, F2, FI, _APPEND_1_2_0, GC)
def test_t516_3_version_order(case):
    """@prd T-516.3"""
    r = checked_run(case, CHECK)
    exit_is(r, 1)
    stderr_is(r, "")
    stdout_is(r, "prd.md:94: version-order: §14 row 2: 1.2.0 does not follow 1.0.0; each change rises one level\n")


@given(G0, GF, F2, FB)
def test_t516_4_unlanded(case):
    """@prd T-516.4"""
    r1 = checked_run(case, CHECK)
    r2 = checked_run(case, CHECK + " --json")
    exit_is(r1, 1)
    stderr_is(r1, "")
    stdout_is(r1, "prd.md:94: unlanded: §14 row 2 (CH-001) has not landed; run prd change land\n")
    exit_is(r2, 1)
    stderr_is(r2, "")
    assert one_json_line(r2) == {"interface": 1, "kind": "change.check", "findings": [
        {"file": "prd.md", "line": 94, "rule": "unlanded",
         "message": "§14 row 2 (CH-001) has not landed; run prd change land"}]}, str(r2)


@given(G0, GF, F2, FB, FL, _SINCE_1_1_0, GC)
def test_t516_5_version_ahead(case):
    """@prd T-516.5"""
    r = checked_run(case, CHECK)
    exit_is(r, 1)
    stderr_is(r, "")
    stdout_is(r, "features/import.md:25: version-ahead: names PRD version 1.1.0, above main's 1.0.0; name the change "
                 "number until it lands\n")


@given(G0, GF, F2, FI, GA, GC)
def test_t516_6_id_unclaimed(case):
    """@prd T-516.6"""
    r = checked_run(case, CHECK)
    exit_is(r, 1)
    stderr_is(r, "")
    assert r.lines == [
        "features/import.md:34: id-unclaimed: AC-008.1 was never claimed on the ID ledger; take new IDs from prd "
        "change ids claim",
        "test-cases/import.yaml:57: id-unclaimed: T-008.1 was never claimed on the ID ledger; take new IDs from prd "
        "change ids claim",
    ], str(r)


@given(G0, GF, F2, FB)
def test_t516_7_check_fails_closed_on_the_remote(case):
    """@prd T-516.7"""
    case.steps(LX)
    r1 = checked_run(case, CHECK)
    case.steps(_REMOVE_ORIGIN, LO)
    r2 = checked_run(case, CHECK)
    case.steps(_BACKUP_ONLY)
    r3 = checked_run(case, CHECK)
    for r in (r1, r2):
        exit_is(r, 1)
        stdout_is(r, "")
        stderr_single_line_starts(r, "refused: cannot fetch the ID ledger from origin: ")
        assert r.err_lines[0].endswith("; check fails closed"), str(r)
    exit_is(r3, 1)
    stdout_is(r3, "")
    stderr_is(r3, "refused: no remote to check against: set branch.main.remote or add the remote origin\n")


@given(G0, GF, F2)
def test_t516_8_no_ledger_fails_closed(case):
    """@prd T-516.8"""
    r = checked_run(case, CHECK)
    exit_is(r, 1)
    stdout_is(r, "")
    stderr_is(r, "refused: the ID ledger holds no orders.ids; check fails closed\n")
    prd_ids_absent(case)


@given(G0, FN)
def test_t516_9_format_1_and_bad_range(case):
    """@prd T-516.9"""
    r1 = checked_run(case, "python CHANGE check docs/prd/orders main..HEAD")
    r2 = checked_run(case, "python CHANGE check docs/prd/orders main..nope")
    exit_is(r1, 1)
    stdout_is(r1, "")
    stderr_is(r1, "refused: check needs a format-2 PRD; orders is format 1 at HEAD\n")
    exit_is(r2, 2)
    stdout_is(r2, "")
    stderr_is(r2, "check: main..nope does not name two commits that hold docs/prd/orders/prd.md\n")
