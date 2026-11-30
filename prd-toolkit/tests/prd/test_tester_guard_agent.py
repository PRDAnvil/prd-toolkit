"""tester-guard, FR-323: only the prd-tester's calls are checked."""

from tester_guard_support import case, guard  # noqa: F401  (guard is the fixture)


@case("T-323.1")
def test_t323_1_other_agents_pass(guard):
    """@prd T-323.1"""
    guard.check()


@case("T-323.2")
def test_t323_2_tester_calls_checked(guard):
    """@prd T-323.2"""
    guard.check()


@case("T-323.3")
def test_t323_3_unreadable_input(guard):
    """@prd T-323.3"""
    guard.check()


@case("T-323.4")
def test_t323_4_json_not_an_object(guard):
    """@prd T-323.4"""
    guard.check()


@case("T-323.5")
def test_t323_5_non_utf8_stdin(guard):
    """@prd T-323.5"""
    guard.check()
