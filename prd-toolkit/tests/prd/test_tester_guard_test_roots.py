"""tester-guard, FR-325: each PRD folder's test roots, read from its testing.md."""

from tester_guard_support import case, guard  # noqa: F401  (guard is the fixture)


@case("T-325.1")
def test_t325_1_writes_in_test_roots(guard):
    """@prd T-325.1"""
    guard.check()


@case("T-325.2")
def test_t325_2_second_test_root(guard):
    """@prd T-325.2"""
    guard.check()


@case("T-325.3")
def test_t325_3_overlapping_items(guard):
    """@prd T-325.3"""
    guard.check()


@case("T-325.4")
def test_t325_4_items_not_inside_the_repo(guard):
    """@prd T-325.4"""
    guard.check()


@case("T-325.5")
def test_t325_5_missing_testing_md(guard):
    """@prd T-325.5"""
    guard.check()


@case("T-325.6")
def test_t325_6_no_test_roots_entries(guard):
    """@prd T-325.6"""
    guard.check()


@case("T-325.7")
def test_t325_7_one_folder_broken(guard):
    """@prd T-325.7"""
    guard.check()


@case("T-325.8")
def test_t325_8_vendored_copy_as_test_root(guard):
    """@prd T-325.8"""
    guard.check()


@case("T-325.9")
def test_t325_9_testing_md_not_utf8(guard):
    """@prd T-325.9

    AC-325.6: with a testing.md that is not UTF-8, the PRD folder stays readable, and a write under tests/ is
    refused with the problem `orders/testing.md is not UTF-8` and no folder to write under."""
    guard.check()
