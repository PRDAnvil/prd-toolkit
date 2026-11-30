"""tester-guard, FR-328 (the file tools), FR-329 (the scratchpad) and FR-330 (the vendored packs)."""

from tester_guard_support import case, guard  # noqa: F401  (guard is the fixture)


@case("T-328.1")
def test_t328_1_reads_in_read_roots(guard):
    """@prd T-328.1"""
    guard.check()


@case("T-328.2")
def test_t328_2_reads_outside(guard):
    """@prd T-328.2"""
    guard.check()


@case("T-328.3")
def test_t328_3_glob_patterns_that_climb(guard):
    """@prd T-328.3"""
    guard.check()


@case("T-328.4")
def test_t328_4_writes_in_write_roots(guard):
    """@prd T-328.4"""
    guard.check()


@case("T-328.5")
def test_t328_5_writes_outside(guard):
    """@prd T-328.5"""
    guard.check()


@case("T-329.1")
def test_t329_1_relative_scratchpad(guard):
    """@prd T-329.1"""
    guard.check()


@case("T-329.2")
def test_t329_2_no_scratchpad(guard):
    """@prd T-329.2"""
    guard.check()


@case("T-330.1")
def test_t330_1_packs_readable(guard):
    """@prd T-330.1"""
    guard.check()


@case("T-330.2")
def test_t330_2_rest_of_prd_toolkit_closed(guard):
    """@prd T-330.2"""
    guard.check()


@case("T-330.3")
def test_t330_3_symlinked_prd_toolkit(guard):
    """@prd T-330.3"""
    guard.check()
