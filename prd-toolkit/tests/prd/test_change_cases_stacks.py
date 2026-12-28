"""The change cases of a test case that applies to one stack (test-cases/change.yaml: AC-259.11, AC-259.12,
AC-260.11, AC-516.9). Steps, environment and assertion keys: change_support.py."""
from __future__ import annotations

from change_support import (
    F2, FI, G0, GC, GF, IMPORT_CASES, IMPORT_FEATURES, KG, KP, KS, UNDO_KG, StepError, case, exit_is, given,
    insert_after, line_becomes, named, no_file_changes, one_json_line, prd_md_lines, run_case, snapshot,
    stderr_is, stdout_is, stdout_is_today,
)

BUMP = "python CHANGE bump docs/prd/orders --base HEAD"
OTHER_STACK_REASON = "a test case that applies to its area's main stack neither before nor after the change"
OTHER_STACK_BUMP = f"patch T-003.2 test-cases/import.yaml:57 {OTHER_STACK_REASON}\nlevel patch\n"
REVISED_FR_003 = ("revised-status FR-003 features/import.md:18 revised and still verified; "
                  "set its Status: to approved\n")
NEW_CASE_BUMP = ("needs judgment T-003.2 test-cases/import.yaml:57 any other new test case under an unchanged AC\n"
                 + REVISED_FR_003 + "level needs judgment\n")

NEW_EXPECTATION = line_becomes(IMPORT_CASES, 67, "    output: {stored: 1, skipped: 0}",
                               "    output: {stored: 2, skipped: 0}", name="T-003.2 output")
T_003_1_GOES_TO_GO = insert_after(IMPORT_CASES, 30, "  stacks: [go]", expect="  ac: AC-003.1", name="T-003.1 stacks")


@named("claim T-003.2")
def claim_t_003_2(c) -> None:
    r = run_case(c, "python CHANGE ids claim docs/prd/orders texts.t_003")
    if r.exit != 0 or r.out != b"T-003.2\n":
        raise StepError(f"claim T-003.2: ids claim did not print T-003.2 and exit 0\n{r}")


def check_unchanged_run(c, command: str, stdout: str) -> None:
    """One run that exits 0 with an empty stderr, exactly this stdout and no file change."""
    before = snapshot(c.tmp)
    r = run_case(c, command)
    exit_is(r, 0)
    stderr_is(r, "")
    stdout_is(r, stdout)
    no_file_changes(before, c)


@given(G0, GF, F2, KS, KG)
def test_new_case_of_another_stack_is_patch(case):
    """@prd T-259.16"""
    before = snapshot(case.tmp)

    run_1 = run_case(case, BUMP)
    exit_is(run_1, 0)
    stderr_is(run_1, "")
    stdout_is(run_1, OTHER_STACK_BUMP)

    run_2 = run_case(case, f"{BUMP} --json")
    exit_is(run_2, 0)
    stderr_is(run_2, "")
    doc = one_json_line(run_2)
    assert doc["items"] == [{"id": "T-003.2", "file": "test-cases/import.yaml", "line": 57, "change": "added",
                             "level": "patch", "reason": OTHER_STACK_REASON}], str(run_2)
    assert doc["revised"] == [], str(run_2)
    assert doc["level"] == "patch", str(run_2)

    no_file_changes(before, case)


@given(G0, GF, F2, KS, KG, GC, NEW_EXPECTATION)
def test_changed_case_of_another_stack_is_patch(case):
    """@prd T-259.17"""
    check_unchanged_run(case, BUMP, OTHER_STACK_BUMP)


@given(G0, GF, F2, KS, KG, GC, UNDO_KG)
def test_removed_case_of_another_stack_is_patch(case):
    """@prd T-259.18"""
    check_unchanged_run(case, BUMP, OTHER_STACK_BUMP)


@given(G0, GF, F2, KS, T_003_1_GOES_TO_GO)
def test_case_that_leaves_the_main_stack_revises_its_block(case):
    """@prd T-259.19"""
    check_unchanged_run(
        case, BUMP,
        "needs judgment T-003.1 test-cases/import.yaml:29 a changed test case or contract item under an unchanged AC\n"
        + REVISED_FR_003 + "level needs judgment\n")


@given(G0, GF, F2, KS, KP)
def test_new_case_of_the_main_stack_revises_its_block(case):
    """@prd T-259.20"""
    check_unchanged_run(case, BUMP, NEW_CASE_BUMP)


@given(G0, KG)
def test_new_case_without_a_main_stack_revises_its_block(case):
    """@prd T-259.21"""
    check_unchanged_run(case, BUMP, NEW_CASE_BUMP)


@given(G0, GF, F2, KS, KG)
def test_record_accepts_a_case_of_another_stack(case):
    """@prd T-260.14"""
    row = "| (patch) | CH-001 | <today> | a Go-only case; pending | FR-003, T-003.2 |"

    r = run_case(case, "python CHANGE record docs/prd/orders --base HEAD --bump patch --change 'a Go-only case'")
    exit_is(r, 0)
    stderr_is(r, "")
    stdout_is_today(case, r, f"CH-001\n{row}\n")

    features = case.path(IMPORT_FEATURES).read_bytes().decode("utf-8").splitlines()
    assert features[17] == "Status: verified"
    last = prd_md_lines(case)[-1]
    assert last in case.today(row), f"prd.md's last line is {last!r}"


@given(G0, GF, F2, FI, KS, claim_t_003_2, KG, GC)
def test_check_accepts_a_case_of_another_stack(case):
    """@prd T-516.15"""
    check_unchanged_run(case, "python CHANGE check docs/prd/orders main..feat/ids", "")
