"""tester-guard, FR-333 (every segment of a Bash command) and FR-334 (ls, mkdir and py_compile)."""

import pytest

from tester_guard_support import KNOWN_FAILURE, case, guard  # noqa: F401  (guard is the fixture)


def _allowed(r) -> bool:
    """The symptom `exits 0 with no stderr line: the guard allows the call`."""
    return r.exit == 0 and r.stderr_text.splitlines() == []


@case("T-333.1")
def test_t333_1_substitutions_and_empty(guard):
    """@prd T-333.1"""
    guard.check()


@case("T-333.2")
def test_t333_2_segments_all_pass(guard):
    """@prd T-333.2"""
    guard.check()


@case("T-333.3")
def test_t333_3_one_segment_refused(guard):
    """@prd T-333.3"""
    guard.check()


@case("T-333.4")
def test_t333_4_forbidden_segments(guard):
    """@prd T-333.4"""
    guard.check()


@case("T-333.5")
def test_t333_5_shell_harness_row(guard):
    """@prd T-333.5"""
    guard.check()


@case("T-333.6")
def test_t333_6_redirections(guard):
    """@prd T-333.6"""
    guard.check()


@case("T-333.7")
def test_t333_7_other_commands(guard):
    """@prd T-333.7"""
    guard.check()


@case("T-333.8")
@pytest.mark.xfail(strict=True, raises=KNOWN_FAILURE)
def test_t333_8_spaced_digits_before_redirection(guard):
    """@prd T-333.8 known-failing E-115"""
    results = guard.run_all()
    # symptom: every run exits 0 with no stderr line: the guard allows the call.
    if all(_allowed(r) for r in results):
        pytest.xfail("E-115: a word of digits before a redirection escapes the guard's Bash checks")
    guard.assert_results(results)


@case("T-333.9")
@pytest.mark.xfail(strict=True, raises=KNOWN_FAILURE)
def test_t333_9_expansions_in_redirection_target(guard):
    """@prd T-333.9 known-failing E-116"""
    results = guard.run_all()
    # symptom: every run exits 0 with no stderr line: the guard allows the call.
    if all(_allowed(r) for r in results):
        pytest.xfail("E-116: a redirection's target is never checked for $, { or a leading ~")
    guard.assert_results(results)


@case("T-333.10")
@pytest.mark.xfail(strict=True, raises=KNOWN_FAILURE)
def test_t333_10_tilde_inside_a_word(guard):
    """@prd T-333.10 known-failing E-117"""
    results = guard.run_all()
    # symptom: the run exits 0 with no stderr line: the guard allows the call.
    if all(_allowed(r) for r in results):
        pytest.xfail("E-117: a ~ inside a word passes")
    guard.assert_results(results)


@case("T-334.1")
def test_t334_1_ls_mkdir_py_compile_allowed(guard):
    """@prd T-334.1"""
    guard.check()


@case("T-334.2")
def test_t334_2_ls_mkdir_py_compile_refused(guard):
    """@prd T-334.2"""
    guard.check()
