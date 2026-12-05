"""errors area, FR-344: `prd_error.py list` (test-cases/errors.yaml)."""
from __future__ import annotations

from errors_support import delete, errors_md, expect, given, run, scratch, snapshot


@given("N0", "XM")
def test_list_prints_every_entry(scratch):
    """@prd T-344.1"""
    before = snapshot(errors_md(scratch))
    r = run(scratch, "python ERROR list docs/prd/orders")
    expect(r, 0, stderr="", stdout=(
        "E-001 proposed code bug FR-003 The importer stops at row 1000\n"
        "E-002 unclassified FR-006 A monthly report printed no total\n"
        "E-003 resolved code bug FR-004 An import printed no count\n"
        "E-004 confirmed environment - The staging deploy timed out\n"))
    assert snapshot(errors_md(scratch)) == before


@given("N0", "XM")
def test_list_open_prints_the_open_entries(scratch):
    """@prd T-344.2"""
    r = run(scratch, "python ERROR list docs/prd/orders --open")
    expect(r, 0, stderr="", stdout=(
        "E-001 proposed code bug FR-003 The importer stops at row 1000\n"
        "E-002 unclassified FR-006 A monthly report printed no total\n"
        "E-004 confirmed environment - The staging deploy timed out\n"))


@given("N0")
def test_list_of_a_ledger_with_no_entry(scratch):
    """@prd T-344.3"""
    r = run(scratch, "python ERROR list docs/prd/orders")
    expect(r, 0, stdout="", stderr="")


@given("N0", delete("errors.md"))
def test_list_with_no_ledger(scratch):
    """@prd T-344.4"""
    r = run(scratch, "python ERROR list docs/prd/orders")
    expect(r, 0, stdout="", stderr="")
    assert not errors_md(scratch).exists()
