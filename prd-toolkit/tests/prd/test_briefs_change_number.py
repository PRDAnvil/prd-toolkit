"""The briefs cases of a format-2 member PRD's change numbers (test-cases/briefs.yaml: AC-354.8, AC-358.6, AC-359.5).

Every input and expected value comes from the test cases; the steps, the run and the assertions are briefs_support's.
"""
from briefs_support import (  # noqa: F401  (case_tmp is a pytest fixture)
    assert_json_at,
    assert_lines,
    case_tmp,
    given,
    one_json,
    run,
    tree_state,
)


@given("B0", "B2", "L 6: made-from: {orders: CH-001}", "W briefs/monthly.md: brief_reports",
       "E briefs/monthly.md 6: made-from: {orders: CH-01}")
def test_made_from_takes_a_change_number_of_three_digits(case_tmp):
    """@prd T-354.12"""
    tmp = case_tmp
    r1 = run(tmp, "BRIEF check R")
    r2 = run(tmp, "BRIEF check docs/prd/orders/briefs/monthly.md")
    # run_1: {exit: 0, stderr: "", stdout: ""}
    assert r1.exit == 0, f"run_1 exit {r1.exit}\nstdout:\n{r1.stdout}\nstderr:\n{r1.stderr}"
    assert r1.err == b"", f"run_1 stderr:\n{r1.stderr}"
    assert r1.out == b"", f"run_1 stdout:\n{r1.stdout}"
    # run_2
    assert_lines(r2, 1, [
        "docs/prd/orders/briefs/monthly.md:2: brief-front-matter: brief 'reports' does not match the file name monthly",
        "docs/prd/orders/briefs/monthly.md:6: brief-front-matter: made-from must map each member to its version X.Y.Z",
    ])


@given("B0", "BC2", "L 6: made-from: {orders: CH-001}")
def test_check_change_number_takes_the_rows_after_its_row_as_above(case_tmp):
    """@prd T-358.7"""
    res = run(case_tmp, "BRIEF check R")
    assert_lines(res, 0, ["stale: FR-006, AC-006.1"])


@given("B0", "BC2")
def test_check_version_takes_a_level_row_as_above(case_tmp):
    """@prd T-358.8"""
    res = run(case_tmp, "BRIEF check R")
    assert_lines(res, 0, ["stale: FR-006, AC-006.1"])


@given("B0", "B2", "L 6: made-from: {orders: CH-009}")
def test_check_change_number_no_row_holds_takes_every_row_as_above(case_tmp):
    """@prd T-358.9"""
    res = run(case_tmp, "BRIEF check R")
    assert_lines(res, 0, ["stale: FR-005, AC-005.1, FR-006, AC-006.1, FR-007"])


@given("BN", "BC2")
def test_scope_made_from_is_the_change_number_of_a_change_not_landed(case_tmp):
    """@prd T-359.8"""
    tmp = case_tmp
    before = tree_state(tmp)
    res = run(tmp, "BRIEF scope docs/prd/orders reports")
    assert res.exit == 0, f"exit {res.exit}\nstdout:\n{res.stdout}\nstderr:\n{res.stderr}"
    assert res.err == b"", f"stderr:\n{res.stderr}"
    doc = one_json(res)
    assert_json_at(doc, {
        "exists": False,
        "made-from": {"orders": "CH-002"},
        "members.0.prd": "orders",
        "members.0.version": "1.0.0",
    })
    assert tree_state(tmp) == before, "a file under <tmp> changed"


@given("BN", "B2")
def test_scope_made_from_is_the_version_when_every_change_landed(case_tmp):
    """@prd T-359.9"""
    tmp = case_tmp
    before = tree_state(tmp)
    res = run(tmp, "BRIEF scope docs/prd/orders reports")
    assert res.exit == 0, f"exit {res.exit}\nstdout:\n{res.stdout}\nstderr:\n{res.stderr}"
    assert res.err == b"", f"stderr:\n{res.stderr}"
    doc = one_json(res)
    assert_json_at(doc, {
        "exists": False,
        "made-from": {"orders": "1.0.0"},
        "members.0.version": "1.0.0",
    })
    assert tree_state(tmp) == before, "a file under <tmp> changed"
