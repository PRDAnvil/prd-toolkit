"""error-replay, FR-076: a fix that changes tests only, and the shared test files it leaves on `<sha>^` (E-219).

Every expected value comes from docs/prd/prd-toolkit/test-cases/error-replay.yaml.
"""
from __future__ import annotations

from error_replay_support import REPLAY, assert_left_as_it_was, case, given  # noqa: F401  (case is a fixture)

FIXED_IN_FIX = "T-006.1 [integration], PRD 1.0.0, fixed in <fix>"
FIXED_IN_CORR = "T-006.1 [integration], PRD 1.0.0, fixed in <corr>"


@given("R0", "RHB", "RHF", "RHT", "RE", resolution=FIXED_IN_FIX)
def test_fix_in_a_shared_setup_file_is_proven(case):  # noqa: F811
    """@prd T-076.26"""
    res = case.run(REPLAY)
    case.expect(res, exit=0, stdout="E-001: T-006.1 fails on <fix>^ and passes on <fix>\n", stderr="")
    assert_left_as_it_was(res)

    res = case.run(REPLAY + " --json")
    case.expect(res, exit=0, stderr="")
    case.expect_json_at(res, {
        "outcome": "holds",
        "runs.0.commit": "FULL(fix^)",
        "runs.0.when": "before",
        "runs.0.argument": "tests/test_total.py",
        "runs.0.exit": 1,
        "runs.1.commit": "FULL(fix)",
        "runs.1.when": "after",
        "runs.1.argument": "tests/test_total.py",
        "runs.1.exit": 0,
    })
    assert_left_as_it_was(res)


@given("R0", "RHN", "RHP", "RE", resolution=FIXED_IN_FIX)
def test_fix_that_adds_a_shared_setup_file_is_proven(case):  # noqa: F811
    """@prd T-076.27"""
    res = case.run(REPLAY)
    case.expect(res, exit=0, stdout="E-001: T-006.1 fails on <fix>^ and passes on <fix>\n", stderr="")
    assert_left_as_it_was(res)


@given("R0", "RHO", "RHD", "RHG", "RE", resolution=FIXED_IN_FIX)
def test_fix_that_deletes_a_shared_setup_file_is_proven(case):  # noqa: F811
    """@prd T-076.28"""
    res = case.run(REPLAY)
    case.expect(res, exit=0, stdout="E-001: T-006.1 fails on <fix>^ and passes on <fix>\n", stderr="")
    assert_left_as_it_was(res)


@given("R0", "RHB", "RHC", "RHT", "RE", resolution=FIXED_IN_FIX)
def test_fix_that_also_changes_code_has_no_shared_test_files(case):  # noqa: F811
    """@prd T-076.29"""
    res = case.run(REPLAY)
    case.expect(res, exit=1, stdout="E-001: T-006.1 passes on <fix>^; <fix> did not turn it green\n", stderr="")
    assert_left_as_it_was(res)


@given("R0", "RF", "RUW", "RTC", "RE", resolution=FIXED_IN_CORR)
def test_fix_in_the_citing_file_alone_is_not_proven(case):  # noqa: F811
    """@prd T-076.30"""
    res = case.run(REPLAY)
    case.expect(res, exit=1, stdout="E-001: T-006.1 passes on <corr>^; <corr> did not turn it green\n", stderr="")
    assert_left_as_it_was(res)
