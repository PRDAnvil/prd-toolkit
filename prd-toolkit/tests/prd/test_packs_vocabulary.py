"""The platform-word lint rule (FR-505).

Each test reads its case from docs/prd/prd-toolkit/test-cases/packs.yaml (packs_support).
"""
import pytest

from packs_support import KnownFailure, case, check  # noqa: F401  (case is the fixture that builds the state)


@pytest.mark.parametrize("case", ["T-505.1"], indirect=True)
def test_packs_platform_words_reported(case):
    """@prd T-505.1"""
    check(case)


@pytest.mark.parametrize("case", ["T-505.2"], indirect=True)
def test_packs_block_takes_its_area_pack(case):
    """@prd T-505.2"""
    check(case)


@pytest.mark.parametrize("case", ["T-505.3"], indirect=True)
def test_packs_removed_blocks_and_acs_skipped(case):
    """@prd T-505.3"""
    check(case)


@pytest.mark.parametrize("case", ["T-505.4"], indirect=True)
def test_packs_unresolved_pack_no_words(case):
    """@prd T-505.4"""
    check(case)


@pytest.mark.parametrize("case", ["T-505.5"], indirect=True)
def test_packs_whole_word_any_case(case):
    """@prd T-505.5"""
    check(case)


@pytest.mark.xfail(strict=True, raises=KnownFailure, reason="known-failing E-175")
@pytest.mark.parametrize("case", ["T-505.6"], indirect=True)
def test_packs_journey_title_not_checked(case):
    """@prd T-505.6 known-failing E-175"""
    check(case)


@pytest.mark.xfail(strict=True, raises=KnownFailure, reason="known-failing E-176")
@pytest.mark.parametrize("case", ["T-505.7"], indirect=True)
def test_packs_code_span_not_checked(case):
    """@prd T-505.7 known-failing E-176"""
    check(case)
