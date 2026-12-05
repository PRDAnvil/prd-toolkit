"""errors area, FR-351: `prd_error.py check` on a resolution added in the range (test-cases/errors.yaml)."""
from __future__ import annotations

import pytest

from errors_support import (
    AT_PRD, KnownFailure, commit, delete, expect, given, insert_after, replace_line, replace_numbered, run, scratch,
    steps, symptom_stdout_is,
)

CHECK = "python ERROR check docs/prd/orders start..HEAD"


def resolve_line_8(new: str):
    """in errors.md line 8, `Resolution: -`, becomes `<new>`; commit `resolve`."""
    return steps(replace_numbered("errors.md", 8, "Resolution: -", new), commit("resolve"))


@given("X0", "XM",
       replace_line("errors.md", "Resolution: not a defect: the file was empty", "Resolution: closed by hand"),
       "XK", "XN")
def test_check_reads_no_resolution_that_is_the_same_at_both_ends(scratch):
    """@prd T-351.1"""
    r = run(scratch, CHECK)
    expect(r, 0, stdout="", stderr="")


@given("X0", "XM", "XK",
       steps(replace_numbered("errors.md", 7, "Resolution: -", "Resolution: not a defect: the limit is documented"),
             commit("resolve")))
def test_check_finds_a_resolution_without_confirmed(scratch):
    """@prd T-351.2"""
    r = run(scratch, CHECK)
    expect(r, 1, stdout="errors.md: E-001: resolved without Confirmed:\n", stderr="")


@given("X0", "NE1", "XK", resolve_line_8("Resolution: T-003.1 [integration], PRD 1.1.0, fixed in 0000000"))
def test_check_finds_a_version_above_and_a_commit_not_an_ancestor(scratch):
    """@prd T-351.3"""
    r = run(scratch, CHECK)
    expect(r, 1, stderr="", stdout=(
        "errors.md: E-001: PRD 1.1.0 is above the PRD version 1.0.0\n"
        "errors.md: E-001: commit 0000000 is not an ancestor of HEAD\n"))


@given("X0", "NE1",
       replace_line("<tmp>/tests/test_orders.py", "# " + AT_PRD + " T-003.1",
                    "# " + AT_PRD + " T-003.1 known-failing E-001"),
       "XK", resolve_line_8("Resolution: T-003.1 [integration], PRD 0.9.0, fixed in <start7>"))
def test_check_finds_a_tag_still_known_failing_and_no_changelog_row(scratch):
    """@prd T-351.4"""
    r = run(scratch, CHECK)
    expect(r, 1, stderr="", stdout=(
        "errors.md: E-001: T-003.1 is still known-failing on E-001\n"
        "errors.md: E-001: PRD 0.9.0 has no changelog row\n"))


@given("X0", "NE1", "NT2", insert_after("test-cases/import.yaml", "  ac: AC-003.1", "  known-failing: E-001"),
       "XK", resolve_line_8("Resolution: T-003.1 [integration], PRD 1.0.0, fixed in <start7>"))
def test_check_finds_an_uncited_t_id_still_known_failing_in_its_case(scratch):
    """@prd T-351.5"""
    r = run(scratch, CHECK)
    expect(r, 1, stderr="", stdout=(
        "errors.md: E-001: T-003.1 is cited by no test\n"
        "errors.md: E-001: T-003.1 is still known-failing on E-001\n"))


@given("X0", "XVA", "NR3", "XK", resolve_line_8("Resolution: -, PRD 1.0.0, run 20261111T090000Z-all"))
def test_check_finds_a_run_that_did_not_finish_its_plan(scratch):
    """@prd T-351.6"""
    r = run(scratch, CHECK)
    expect(r, 1, stdout="errors.md: E-001: run 20261111T090000Z-all did not finish production\n", stderr="")


@given("X0", "XVB", "NR1", "NR3", "XK", resolve_line_8("Resolution: -, PRD 1.0.0, run 20261111T090000Z-all"))
def test_check_passes_a_run_that_finished_the_failed_runs_environment(scratch):
    """@prd T-351.7"""
    r = run(scratch, CHECK)
    expect(r, 0, stdout="", stderr="")


@given("X0", "XVC", "NR3", "XK", resolve_line_8("Resolution: -, PRD 1.0.0, run 20261111T090000Z-all"))
def test_check_finds_a_failed_run_with_no_log(scratch):
    """@prd T-351.8"""
    r = run(scratch, CHECK)
    expect(r, 1, stderr="", stdout=(
        f"errors.md: E-001: the failed run 20261109T090000Z-all named in Detected: has no log in"
        f" {scratch}/.git/prd-toolkit/deploys\n"))


@pytest.mark.xfail(strict=True, raises=KnownFailure)
@given("X0", "NE1", "XK", resolve_line_8("Resolution: T-003.1 [integration], PRD 1.0.0, fixed in <start7>"),
       delete("<tmp>/tests/test_orders.py"))
def test_check_reads_citations_from_the_head_tree(scratch):
    """@prd T-351.9 known-failing E-121"""
    r = run(scratch, CHECK, symptom=symptom_stdout_is("errors.md: E-001: T-003.1 is cited by no test", exit=1))
    expect(r, 0, stdout="", stderr="")
