"""tester-guard, FR-325: each PRD folder's test roots, read from its testing.md."""

import pytest

from tester_guard_support import KNOWN_FAILURE, case, guard, one_line  # noqa: F401  (guard is the fixture)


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
@pytest.mark.xfail(strict=True, raises=KNOWN_FAILURE)
def test_t325_9_testing_md_not_utf8(guard):
    """@prd T-325.9 known-failing E-118"""
    results = guard.run_all()
    # symptom: every run exits 2 with one stderr line that starts
    # `prd-tester guard error: UnicodeDecodeError:` and ends `(blocked)`.
    if all(r.exit == 2 and one_line(r) is not None
           and one_line(r).startswith("prd-tester guard error: UnicodeDecodeError:")
           and one_line(r).endswith("(blocked)") for r in results):
        pytest.xfail("E-118: a testing.md that is not UTF-8 blocks every call of the tester")
    guard.assert_results(results)
