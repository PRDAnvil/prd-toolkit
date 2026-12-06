"""errors area, FR-348: a ledger write never adds a lint finding to errors.md (test-cases/errors.yaml)."""
from __future__ import annotations

from errors_support import XL_LINES, delete, errors_md, expect, given, one_of, run, scratch, snapshot


@given("N0", "NE2")
def test_guard_refuses_a_propose_that_adds_a_finding(scratch):
    """@prd T-348.1"""
    before = snapshot(errors_md(scratch))
    r = run(scratch, "python ERROR propose docs/prd/orders E-001 --class 'code bug'"
                     " --diagnosis 'the importer prints <name> on stderr'")
    expect(r, 1, stdout="", stderr=(
        "refused: the entry would fail lint: errors.md:7: placeholder: placeholder '<name>' in prose;"
        " if this is literal text, put it in backticks\nhint: put quoted output in backticks\n"))
    assert snapshot(errors_md(scratch)) == before


@given("N0", delete("errors.md"))
def test_guard_deletes_a_ledger_it_created(scratch):
    """@prd T-348.2"""
    r = run(scratch, "python ERROR new docs/prd/orders --title 'The importer stops' --source 'the log of <name>'")
    expect(r, 1, stdout="", stderr=(
        "refused: the entry would fail lint: errors.md:4: placeholder: placeholder '<name>' in prose;"
        " if this is literal text, put it in backticks\nhint: put quoted output in backticks\n"))
    assert not errors_md(scratch).exists()


@given("N0", "XL")
def test_guard_writes_when_a_finding_only_moves(scratch):
    """@prd T-348.3"""
    r = run(scratch, "python ERROR confirm docs/prd/orders E-001 --reply 'Yes.'")
    expect(r, 0, stdout="E-001 confirmed code bug\n", stderr="")

    def build(day):
        lines = list(XL_LINES)
        assert lines[4] == "Classification: code bug"
        lines.insert(5, f'Confirmed: {day}, "Yes."')
        return "".join(line + "\n" for line in lines)
    one_of(errors_md(scratch).read_text(encoding="utf-8"), r.days, build)
