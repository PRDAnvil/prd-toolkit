"""Error-replay cases T-353.1 to T-353.4 (test-cases/error-replay.yaml): the Levels column One test argument.

Every value comes from the test cases, testing.md (Harness; Setup steps, the error-replay paragraph and steps
R0, RNM, RNU, RNP, RNB, RT, RF, RE) and fixture error-replay/files.
"""
from __future__ import annotations

from error_replay_support import REPLAY, assert_left_as_it_was, case, given  # noqa: F401 (case is a fixture)

RESOLUTION = "T-006.1 [integration], PRD 1.0.0, fixed in <fix>"
LINT_RUN = "python LINT docs/prd/orders"


@given("R0", "RNM", "RT", "RF", "RE", resolution="T-006.1 [integration], PRD 1.0.0, fixed in <fix>")
def test_replay_runs_one_test_by_name(case):
    """@prd T-353.1"""
    # cwd <tmp>/repo; run_1: python ERROR replay docs/prd/orders E-001
    run_1 = case.run("python ERROR replay docs/prd/orders E-001", cwd=case.repo)
    # each_run: exit 0, the whole stdout, an empty stderr
    case.expect(run_1, exit=0, stdout="E-001: T-006.1 fails on <fix>^ and passes on <fix>\n", stderr="")
    # effects: LEFT_AS_IT_WAS for run_1
    assert_left_as_it_was(run_1)


@given("R0", "RNU", "RT", "RF", "RE", resolution=RESOLUTION)
def test_replay_finds_header_and_form_in_any_case(case):
    """@prd T-353.2"""
    res = case.run(REPLAY)
    case.expect(res, exit=0, stdout="E-001: T-006.1 fails on <fix>^ and passes on <fix>\n", stderr="")
    assert_left_as_it_was(res)


@given("R0", "RNP", "RT", "RF", "RE", resolution=RESOLUTION)
def test_replay_empty_form_is_path(case):
    """@prd T-353.3"""
    res = case.run(REPLAY)
    case.expect(res, exit=1, stdout="E-001: T-006.1 passes on <fix>^; <fix> did not turn it green\n", stderr="")
    assert_left_as_it_was(res)


@given("R0", "RNB")
def test_lint_refuses_form_neither_path_nor_name(case):
    """@prd T-353.4"""
    res = case.run(LINT_RUN)
    case.expect(res, exit=1, stderr="")
    want = "docs/prd/orders/testing.md:8: runbook-tests: level 'integration': One test argument 'stem' is not path or name"
    lines = res.stdout.splitlines()
    assert want in lines, res.detail()
    others = [line for line in lines if ": runbook-tests: " in line and line != want]
    assert others == [], res.detail()
