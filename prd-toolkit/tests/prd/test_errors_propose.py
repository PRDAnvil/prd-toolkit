"""errors area, FR-345: `prd_error.py propose` (test-cases/errors.yaml)."""
from __future__ import annotations

from errors_support import XM_LINES, errors_md, expect, files, given, one_of, run, scratch, snapshot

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
def test_propose_sets_the_class_and_the_diagnosis(scratch):
    """@prd T-345.1"""
    r = run(scratch, "python ERROR propose docs/prd/orders E-001 --class 'spec gap'"
                     " --diagnosis '  the importer reads   at most 1000 rows '")
    expect(r, 0, stdout="E-001 proposed spec gap\n", stderr="")
    lines = files("errors_proposed").split("\n")
    assert lines[5] == "Touches: FR-003"
    lines[4] = "Classification: spec gap"
    lines.insert(6, "Diagnosis: the importer reads at most 1000 rows")
    assert _text(scratch) == "\n".join(lines)


@given("N0")
def test_propose_inserts_and_replaces_touches(scratch):
    """@prd T-345.2"""
    r1 = run(scratch, "python ERROR new docs/prd/orders --title 'A report line is missing' --source 'a reader'")
    expect(r1, 0, stdout="E-001\n", stderr="")
    r2 = run(scratch, "python ERROR propose docs/prd/orders E-001 --class 'code bug'"
                      " --diagnosis 'the report skips the last line' --touches FR-005,FR-006")
    expect(r2, 0, stdout="E-001 proposed code bug\n", stderr="")
    one_of(_text(scratch).splitlines(), r1.days, lambda day: [
        "# Error ledger", "", "### E-001 A report line is missing", f"Detected: {day}, a reader",
        "Classification: code bug", "Touches: FR-005, FR-006", "Diagnosis: the report skips the last line",
        "Resolution: -", "Recurrence of: -"])
    r3 = run(scratch, "python ERROR propose docs/prd/orders E-001 --class 'code bug'"
                      " --diagnosis 'the report skips the last line' --touches FR-006")
    expect(r3, 0, stdout="E-001 proposed code bug\n", stderr="")
    r4 = run(scratch, "python ERROR propose docs/prd/orders E-001 --class 'spec gap'"
                      " --diagnosis 'the report skips its last line'")
    expect(r4, 0, stdout="E-001 proposed spec gap\n", stderr="")
    one_of(_text(scratch).splitlines(), r1.days, lambda day: [
        "# Error ledger", "", "### E-001 A report line is missing", f"Detected: {day}, a reader",
        "Classification: spec gap", "Touches: FR-006", "Diagnosis: the report skips its last line",
        "Resolution: -", "Recurrence of: -"])


@given("N0", "XM")
def test_propose_sets_the_recurrence(scratch):
    """@prd T-345.3"""
    r = run(scratch, "python ERROR propose docs/prd/orders E-002 --class 'code bug'"
                     " --diagnosis 'the total line is never written' --recurrence E-001")
    expect(r, 0, stdout="E-002 proposed code bug\n", stderr="")
    lines = list(XM_LINES)
    assert lines[12] == "Touches: FR-006"
    lines[11] = "Classification: code bug"
    lines[14] = "Recurrence of: E-001"
    lines.insert(13, "Diagnosis: the total line is never written")
    assert _text(scratch) == "".join(line + "\n" for line in lines)


@given("N0", "NE2")
def test_propose_refuses_an_unknown_class(scratch):
    """@prd T-345.4"""
    _unchanged_after_each(scratch, [
        ("python ERROR propose docs/prd/orders E-001 --class code-bug"
         " --diagnosis 'the importer reads at most 1000 rows'", 2,
         f"prd_error: class must be one of {CLASSES}; got 'code-bug'\n"),
    ])


@given("N0", "NE2")
def test_propose_needs_a_diagnosis(scratch):
    """@prd T-345.5"""
    _unchanged_after_each(scratch, [
        ("python ERROR propose docs/prd/orders E-001 --class 'code bug' --diagnosis '   '", 2,
         "prd_error: a diagnosis is required\n"),
        ("python ERROR propose docs/prd/orders E-001 --class 'code bug' --diagnosis '~~~ the fence'", 1,
         "refused: --diagnosis would open a code fence; drop it or put text before it\n"),
    ])


@given("N0", "XM")
def test_propose_refuses_a_settled_or_missing_entry(scratch):
    """@prd T-345.6"""
    _unchanged_after_each(scratch, [
        ("python ERROR propose docs/prd/orders E-004 --class 'code bug' --diagnosis 'the runner stops'", 1,
         "refused: E-004 is confirmed; its class is settled\n"),
        ("python ERROR propose docs/prd/orders E-003 --class 'code bug' --diagnosis 'the count is never printed'",
         1, "refused: E-003 is resolved\n"),
        ("python ERROR propose docs/prd/orders E-009 --class 'code bug' --diagnosis 'the count is never printed'",
         1, "refused: E-009 is not an entry\n"),
    ])


@given("N0", "NE2")
def test_propose_refuses_a_bad_recurrence_or_touches(scratch):
    """@prd T-345.7"""
    base = ("python ERROR propose docs/prd/orders E-001 --class 'code bug'"
            " --diagnosis 'the importer reads at most 1000 rows' ")
    _unchanged_after_each(scratch, [
        (base + "--recurrence E-009", 1, "refused: Recurrence of: E-009 is not an entry\n"),
        (base + "--touches FR-099", 1, "refused: Touches: FR-099 is not defined in the PRD\n"),
        (base + "--touches -,FR-003", 1, "refused: Touches: - cannot be combined with IDs\n"),
    ])


@given("N0", "XM")
def test_propose_stops_at_the_first_failing_check(scratch):
    """@prd T-345.8"""
    _unchanged_after_each(scratch, [
        ("python ERROR propose docs/prd/orders E-009 --class code-bug --diagnosis 'the count is never printed'", 2,
         f"prd_error: class must be one of {CLASSES}; got 'code-bug'\n"),
        ("python ERROR propose docs/prd/orders E-009 --class 'code bug' --diagnosis '  '", 2,
         "prd_error: a diagnosis is required\n"),
        ("python ERROR propose docs/prd/orders E-004 --class 'code bug' --diagnosis 'the runner stops'"
         " --recurrence E-009 --touches FR-099", 1, "refused: E-004 is confirmed; its class is settled\n"),
        ("python ERROR propose docs/prd/orders E-001 --class 'code bug'"
         " --diagnosis 'the importer reads at most 1000 rows' --recurrence E-009 --touches FR-099", 1,
         "refused: Recurrence of: E-009 is not an entry\n"),
    ])
