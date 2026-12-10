"""tester-guard, FR-331: the tester's own background run's output."""

from tester_guard_support import case, guard  # noqa: F401  (guard is the fixture)


@case("T-331.1")
def test_t331_1_output_beside_scratchpad(guard):
    """@prd T-331.1"""
    guard.check()


@case("T-331.2")
def test_t331_2_other_reaches_of_tasks(guard):
    """@prd T-331.2"""
    guard.check()


@case("T-331.3")
def test_t331_3_symlinked_tasks(guard):
    """@prd T-331.3"""
    guard.check()


@case("T-331.4")
def test_t331_4_no_tasks_folder(guard):
    """@prd T-331.4"""
    guard.check()


@case("T-331.5")
def test_t331_5_session_id_tasks(guard):
    """@prd T-331.5"""
    guard.check()


@case("T-331.6")
def test_t331_6_session_id_refusals(guard):
    """@prd T-331.6"""
    guard.check()


@case("T-331.7")
def test_t331_7_session_id_tasks_apart_from_scratchpad(guard):
    """@prd T-331.7"""
    guard.check()
