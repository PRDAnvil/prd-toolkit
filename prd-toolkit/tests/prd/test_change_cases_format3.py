"""A format-3 PRD is read as a format-2 PRD (features/change.md FR-568; test-cases/change.yaml T-568.1 to T-568.5).

Every input, expected value and step comes from docs/prd/prd-toolkit/test-cases/change.yaml and testing.md (the
change paragraph); the steps are those of change_support.py.
"""
from __future__ import annotations

import shlex

from change_support import (
    F2, FB, G0, GA, GC, GF, LL, REPO, assert_lines, case, exit_is, git_in_tmp, git_out, given, ledger_lines,
    line_matches, named, no_file_changes, prd_ids_absent, prd_md_lines, run_case, snapshot, stderr_is, stdout_is,
    stdout_is_today, whole_line,
)

__all__ = ["case"]  # the fixture, imported so pytest finds it

NEXT_CLAIMS = "prd_change: on a format-2 PRD ids next claims the ID; use ids claim\n"
ROW = "| (minor) | CH-001 | <today> | Refuse an empty file; pending | FR-008, AC-008.1, T-008.1 |"

_TO_FORMAT_3 = whole_line("prd.md", "format: 2", "format: 3")
_MAIN_AT_HEAD = git_in_tmp("in <tmp>: git branch -f main HEAD", ["branch", "-f", "main", "HEAD"])


@named("format-3: in prd.md, the line `format: 2` becomes `format: 3`; then GC")
def _format3(c) -> None:
    _TO_FORMAT_3(c)
    GC(c)


@named("format-3+main: in prd.md, `format: 2` becomes `format: 3`; then GC; then in <tmp>: git branch -f main HEAD")
def _format3_main(c) -> None:
    _format3(c)
    _MAIN_AT_HEAD(c)


@given(G0, GF, _format3, LL(["FR-007 2026-12-01 seed"]))
def test_format_3_claim_and_next_claim_on_the_local_ledger(case):
    """@prd T-568.1"""
    r1 = run_case(case, "python CHANGE ids claim docs/prd/orders FR")
    r2 = run_case(case, "python CHANGE ids next docs/prd/orders FR")
    for r in (r1, r2):
        exit_is(r, 0)
    stdout_is(r1, "FR-008\n")
    stderr_is(r1, "")
    stdout_is(r2, "FR-009\n")
    stderr_is(r2, NEXT_CLAIMS)
    assert_lines(case, ledger_lines(case.tmp, "prd-ids", "orders.ids"),
                 ["FR-007 2026-12-01 seed", "FR-008 <today> claim", "FR-009 <today> claim"])


@given(G0, GF, F2, _format3_main, GA)
def test_format_3_record_writes_the_format_2_row(case):
    """@prd T-568.2"""
    r = run_case(case, "python CHANGE record docs/prd/orders --base HEAD --bump minor --change 'Refuse an empty file'")
    exit_is(r, 0)
    stderr_is(r, "")
    stdout_is_today(case, r, f"CH-001\n{ROW}\n")
    lines = prd_md_lines(case)
    assert lines[2:4] == ["version: 1.0.0", "format: 3"], f"prd.md lines 3 and 4: {lines[2:4]!r}"
    assert line_matches(case, lines[-1], ROW), \
        f"prd.md's last line: {lines[-1]!r}, not {ROW!r} (<today> one of {sorted(case.dates)})"
    ledger = ledger_lines(case.tmp, "prd-ids", "orders.ids")
    assert ledger and line_matches(case, ledger[-1], "CH-001 <today> claim"), ledger


@given(G0, GF, F2, _format3_main, FB)
def test_format_3_land_lands_as_on_a_format_2_prd(case):
    """@prd T-568.3"""
    r = run_case(case, "python CHANGE land docs/prd/orders")
    exit_is(r, 0)
    stderr_is(r, "")
    stdout_is(r, "landed CH-001 as 1.1.0\n")
    lines = prd_md_lines(case)
    assert lines[2:4] == ["version: 1.1.0", "format: 3"], f"prd.md lines 3 and 4: {lines[2:4]!r}"
    fb = case.rows["FB"]
    assert fb.startswith("| (minor) |"), f"<FB> is {fb!r}"
    landed = "| 1.1.0 |" + fb[len("| (minor) |"):]
    assert lines[-1] == landed, f"prd.md's last line: {lines[-1]!r}, not {landed!r}"
    body = git_out(case, "log", "-1", "--format=%B")
    assert body.exit == 0, f"git log -1 --format=%B\n{body}"
    assert body.lines and body.lines[0] == "docs(prd): land CH-001 as 1.1.0", body.lines


@given(G0, GF, _format3, LL(["E-004 2026-12-01 seed"]))
def test_format_3_error_new_numbers_from_the_local_ledger(case):
    """@prd T-568.4"""
    # <repo> is put in as one word, as the change paragraph says of every name a run's text holds.
    script = shlex.quote(str(REPO)) + "/prd-toolkit/scripts/prd_error.py"
    r = run_case(case, f"python {script} new docs/prd/orders --title 'A report line is missing' "
                       "--source 'a reader'")
    exit_is(r, 0)
    stdout_is(r, "E-005\n")
    stderr_is(r, "")
    ledger = ledger_lines(case.tmp, "prd-ids", "orders.ids")
    assert ledger and line_matches(case, ledger[-1], "E-005 <today> claim"), ledger


@given(G0, GF, _format3)
def test_format_3_migrate_refuses_and_names_format_3(case):
    """@prd T-568.5"""
    before = snapshot(case.tmp)
    r = run_case(case, "python CHANGE migrate docs/prd/orders")
    exit_is(r, 1)
    stdout_is(r, "")
    stderr_is(r, "refused: migrate moves a format-1 PRD; orders is format 3\n")
    no_file_changes(before, case)
    prd_ids_absent(case)
