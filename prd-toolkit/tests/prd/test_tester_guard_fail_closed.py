"""tester-guard, FR-332 (fail closed) and FR-337 (the plugin's hook entry)."""

import pytest

from tester_guard_support import KNOWN_FAILURE, case, guard  # noqa: F401  (guard is the fixture)


@case("T-332.1")
def test_t332_1_unknown_tool(guard):
    """@prd T-332.1"""
    guard.check()


@case("T-332.2")
def test_t332_2_unhandled_error(guard):
    """@prd T-332.2"""
    guard.check()


@case("T-332.3")
def test_t332_3_python38(guard):
    """@prd T-332.3"""
    guard.check()


@case("T-332.4")
@pytest.mark.xfail(strict=True, raises=KNOWN_FAILURE)
def test_t332_4_python38_other_session(guard):
    """@prd T-332.4 known-failing E-119"""
    results = guard.run_all()
    # symptom: the run exits 2 with the one stderr line
    # `prd-tester guard error: python3 is older than 3.9 (blocked)`.
    if all(r.exit == 2 and r.stderr_text.splitlines() == ["prd-tester guard error: python3 is older than 3.9 (blocked)"]
           for r in results):
        pytest.xfail("E-119: the raw-text test for prd-tester blocks a session that is not the tester")
    guard.assert_results(results)


@case("T-337.1")
def test_t337_1_hooks_json_pretooluse(guard):
    """@prd T-337.1"""
    guard.check()
