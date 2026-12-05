"""errors area, FR-346: `prd_error.py confirm` (test-cases/errors.yaml)."""
from __future__ import annotations

from errors_support import errors_md, expect, files, given, one_of, run, scratch, snapshot

CLASSES = "code bug, spec gap, invalid requirement, environment, standard, not a defect"


def _text(tmp) -> str:
    return errors_md(tmp).read_text(encoding="utf-8")


def _unchanged_after_each(tmp, cases):
    for text, exit, stderr in cases:
        before = snapshot(errors_md(tmp))
        r = run(tmp, text)
        expect(r, exit, stdout="", stderr=stderr)
        assert snapshot(errors_md(tmp)) == before, f"errors.md changed after {text}"


@given("N0", "NE2")
def test_confirm_writes_the_confirmed_line(scratch):
    """@prd T-346.1"""
    r = run(scratch, "python ERROR confirm docs/prd/orders E-001 --reply '  Yes,   it is a code bug. '")
    expect(r, 0, stdout="E-001 confirmed code bug\n", stderr="")

    def build(day):
        lines = files("errors_proposed").split("\n")
        assert lines[4] == "Classification: code bug"
        lines.insert(5, f'Confirmed: {day}, "Yes, it is a code bug."')
        return "\n".join(lines)
    one_of(_text(scratch), r.days, build)


@given("N0", "NE2")
def test_confirm_with_a_corrected_class(scratch):
    """@prd T-346.2"""
    r = run(scratch, "python ERROR confirm docs/prd/orders E-001 --reply 'No, it is a spec gap.' --class 'spec gap'")
    expect(r, 0, stdout="E-001 confirmed spec gap\n", stderr="")

    def build(day):
        lines = files("errors_proposed").split("\n")
        lines[4] = "Classification: spec gap"
        lines.insert(5, f'Confirmed: {day}, "No, it is a spec gap."')
        return "\n".join(lines)
    one_of(_text(scratch), r.days, build)


@given("N0", "NE2")
def test_confirm_refuses_a_class_that_is_not_one_of_the_six(scratch):
    """@prd T-346.3"""
    _unchanged_after_each(scratch, [
        ("python ERROR confirm docs/prd/orders E-001 --reply 'Yes.' --class unclassified", 2,
         f"prd_error: class must be one of {CLASSES}; got 'unclassified'\n"),
        ("python ERROR confirm docs/prd/orders E-001 --reply 'Yes.' --class code-bug", 2,
         f"prd_error: class must be one of {CLASSES}; got 'code-bug'\n"),
    ])


@given("N0", "NE2")
def test_confirm_needs_a_reply(scratch):
    """@prd T-346.4"""
    _unchanged_after_each(scratch, [
        ("python ERROR confirm docs/prd/orders E-001 --reply '  '", 2, "prd_error: the reply is empty\n"),
        ("python ERROR confirm docs/prd/orders E-001 --reply '``` yes'", 1,
         "refused: --reply would open a code fence; drop it or put text before it\n"),
    ])


@given("N0", "XM")
def test_confirm_refuses_by_the_entry_state(scratch):
    """@prd T-346.5"""
    _unchanged_after_each(scratch, [
        ("python ERROR confirm docs/prd/orders E-002 --reply 'Yes.'", 1,
         "refused: E-002 is unclassified; propose a class first\n"),
        ("python ERROR confirm docs/prd/orders E-003 --reply 'Yes.'", 1, "refused: E-003 is resolved\n"),
        ("python ERROR confirm docs/prd/orders E-004 --reply 'Yes.'", 1, "refused: E-004 is already confirmed\n"),
        ("python ERROR confirm docs/prd/orders E-009 --reply 'Yes.'", 1, "refused: E-009 is not an entry\n"),
    ])


@given("N0", "XM")
def test_confirm_stops_at_the_first_failing_check(scratch):
    """@prd T-346.6"""
    _unchanged_after_each(scratch, [
        ("python ERROR confirm docs/prd/orders E-009 --reply '  '", 2, "prd_error: the reply is empty\n"),
        ("python ERROR confirm docs/prd/orders E-009 --reply 'Yes.' --class code-bug", 2,
         f"prd_error: class must be one of {CLASSES}; got 'code-bug'\n"),
        ("python ERROR confirm docs/prd/orders E-004 --reply '``` yes'", 1,
         "refused: --reply would open a code fence; drop it or put text before it\n"),
    ])
