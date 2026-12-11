"""errors area, FR-347: `prd_error.py resolve`, the flags and the refusals (test-cases/errors.yaml)."""
from __future__ import annotations

from errors_support import XM_LINES, delete_line_after, errors_md, expect, given, run, scratch, snapshot


def _unchanged_after_each(tmp, cases, symptom=None):
    for text, exit, stderr in cases:
        before = snapshot(errors_md(tmp))
        r = run(tmp, text, symptom=symptom)
        expect(r, exit, stdout="", stderr=stderr)
        assert snapshot(errors_md(tmp)) == before, f"errors.md changed after {text}"


@given("N0", "XM")
def test_resolve_with_a_run(scratch):
    """@prd T-347.1"""
    r = run(scratch, "python ERROR resolve docs/prd/orders E-004 --run 20261111T090000Z-all --version 1.0.0")
    expect(r, 0, stdout="E-004 resolved environment\n", stderr="")
    lines = list(XM_LINES)
    assert lines[29] == "Resolution: -"
    lines[29] = "Resolution: -, PRD 1.0.0, run 20261111T090000Z-all"
    assert errors_md(scratch).read_text(encoding="utf-8") == "".join(line + "\n" for line in lines)


@given("N0", "XM")
def test_resolve_not_a_defect_stands_alone(scratch):
    """@prd T-347.2"""
    base = "python ERROR resolve docs/prd/orders E-004 --not-a-defect "
    _unchanged_after_each(scratch, [
        (base + "'the runner was down' --version 1.0.0", 2, "prd_error: --not-a-defect stands alone\n"),
        (base + "'the runner was down' --run 20261111T090000Z-all", 2, "prd_error: --not-a-defect stands alone\n"),
        (base + "'the runner was down' --t T-003.1", 2, "prd_error: --not-a-defect stands alone\n"),
        (base + "'   '", 2, "prd_error: say why it is not a defect\n"),
        (base + "'``` down'", 1, "refused: --not-a-defect would open a code fence; drop it or put text before it\n"),
    ])


@given("N0", "XM")
def test_resolve_usage_errors_in_order(scratch):
    """@prd T-347.3"""
    base = "python ERROR resolve docs/prd/orders "
    _unchanged_after_each(scratch, [
        (base + "E-004", 2, "prd_error: version must be X.Y.Z; got ''\n"),
        (base + "E-009 --run 20261111T090000Z-all --version 1.0", 2, "prd_error: version must be X.Y.Z; got '1.0'\n"),
        (base + "E-004 --run 20261111T090000Z-all --t T003.1 --version 1.0.0", 2,
         "prd_error: not a T-id: 'T003.1'\n"),
        (base + "E-004 --run 20261111T090000Z-all --version 1.0.0 --commit abcdef1", 2,
         "prd_error: --run takes a run id and no commit\n"),
        (base + "E-009 --version 1.0.0 --commit abcdef1", 2, "prd_error: a fix needs a T-id, its level and a commit\n"),
        (base + "E-004 --t T-003.1 --version 1.0.0", 2, "prd_error: a fix needs a T-id, its level and a commit\n"),
        (base + "E-004 --t T-003.1 --version 1.0.0 --commit ABCDEF1", 2,
         "prd_error: commit must be 7 to 40 lowercase hex digits; got 'ABCDEF1'\n"),
    ])


@given("N0", "XM", delete_line_after("test-cases/import.yaml", "  ac: AC-003.1", "  level: integration"))
def test_resolve_refuses_a_t_id_with_no_case_or_no_level(scratch):
    """@prd T-347.4"""
    _unchanged_after_each(scratch, [
        ("python ERROR resolve docs/prd/orders E-004 --t T-009.1 --version 1.0.0 --commit abcdef1", 1,
         "refused: T-009.1 has no test case\n"),
        ("python ERROR resolve docs/prd/orders E-004 --t T-003.1 --version 1.0.0 --commit abcdef1", 1,
         "refused: T-003.1 has no level in its test case\n"),
    ])


@given("N0", "XM")
def test_resolve_refuses_by_the_entry_state(scratch):
    """@prd T-347.5"""
    _unchanged_after_each(scratch, [
        ("python ERROR resolve docs/prd/orders E-009 --not-a-defect 'the file was empty'", 1,
         "refused: E-009 is not an entry\n"),
        ("python ERROR resolve docs/prd/orders E-003 --not-a-defect 'the file was empty'", 1,
         "refused: E-003 is already resolved\n"),
        ("python ERROR resolve docs/prd/orders E-001 --t T-003.1 --version 1.0.0 --commit abcdef1", 1,
         "refused: E-001 is not confirmed\n"),
        ("python ERROR resolve docs/prd/orders E-002 --run 20261111T090000Z-all --version 1.0.0", 1,
         "refused: E-002 is not confirmed\n"),
    ])


@given("N0", "XM")
def test_resolve_names_a_malformed_run_id(scratch):
    """@prd T-347.6"""
    # run_1: exit 2, no stdout, the one stderr line; after the run errors.md is unchanged.
    before = snapshot(errors_md(scratch))
    r1 = run(scratch, "python ERROR resolve docs/prd/orders E-004 --run 'a,b' --version 1.0.0")
    expect(r1, 2, stdout="",
           stderr="prd_error: --run takes one run id with no white space and no comma; got 'a,b'\n")
    assert snapshot(errors_md(scratch)) == before, "errors.md changed after run_1"


@given("N0", "XM")
def test_resolve_usage_errors_come_before_the_test_case_lookup(scratch):
    """@prd T-347.7"""
    runs = [
        # run_1: foo is no T-id (and has no test case)
        ("python ERROR resolve docs/prd/orders E-004 --t foo --version 1.0.0 --commit abcdef1", 2,
         "prd_error: not a T-id: 'foo'\n"),
        # run_2: T-009.1 has no test case and no --version is given
        ("python ERROR resolve docs/prd/orders E-004 --t T-009.1 --commit abcdef1", 2,
         "prd_error: version must be X.Y.Z; got ''\n"),
    ]
    for n, (text, exit, stderr) in enumerate(runs, start=1):
        before = snapshot(errors_md(scratch))
        r = run(scratch, text)
        expect(r, exit, stdout="", stderr=stderr)
        assert snapshot(errors_md(scratch)) == before, f"errors.md changed after run_{n}"
