"""Choosing the PRD's language table, and a table that cannot be used (FR-506, FR-507).

Each test reads its case from docs/prd/prd-toolkit/test-cases/packs.yaml (packs_support).
"""
import pytest

from packs_support import KnownFailure, case, check  # noqa: F401  (case is the fixture that builds the state)


@pytest.mark.parametrize("case", ["T-506.1"], indirect=True)
def test_packs_pack_table_applied(case):
    """@prd T-506.1"""
    check(case)


@pytest.mark.parametrize("case", ["T-506.2"], indirect=True)
def test_packs_toolkit_table_wins(case):
    """@prd T-506.2"""
    check(case)


@pytest.mark.parametrize("case", ["T-506.3"], indirect=True)
def test_packs_first_pack_in_path_order(case):
    """@prd T-506.3"""
    check(case)


@pytest.mark.parametrize("case", ["T-506.4"], indirect=True)
def test_packs_section_1_pack_first(case):
    """@prd T-506.4"""
    check(case)


@pytest.mark.parametrize("case", ["T-506.5"], indirect=True)
def test_packs_no_table_falls_back_to_en(case):
    """@prd T-506.5"""
    check(case)


@pytest.mark.parametrize("case", ["T-506.6"], indirect=True)
def test_packs_unusable_table_no_findings(case):
    """@prd T-506.6"""
    check(case)


@pytest.mark.parametrize("case", ["T-506.7"], indirect=True)
def test_packs_no_modal_no_must_contain(case):
    """@prd T-506.7"""
    check(case)


@pytest.mark.parametrize("case", ["T-506.8"], indirect=True)
def test_packs_modal_word_named(case):
    """@prd T-506.8"""
    check(case)


@pytest.mark.xfail(strict=True, raises=KnownFailure, reason="known-failing E-169")
@pytest.mark.parametrize("case", ["T-506.9"], indirect=True)
def test_packs_no_vague_words(case):
    """@prd T-506.9 known-failing E-169"""
    check(case)


@pytest.mark.xfail(strict=True, raises=KnownFailure, reason="known-failing E-170")
@pytest.mark.parametrize("case", ["T-506.10"], indirect=True)
def test_packs_no_openers_ubiquitous_only(case):
    """@prd T-506.10 known-failing E-170"""
    check(case)


@pytest.mark.parametrize("case", ["T-507.1"], indirect=True)
def test_packs_table_missing_ubiquitous(case):
    """@prd T-507.1"""
    check(case)


@pytest.mark.parametrize("case", ["T-507.2"], indirect=True)
def test_packs_table_not_a_mapping(case):
    """@prd T-507.2"""
    check(case)


@pytest.mark.parametrize("case", ["T-507.3"], indirect=True)
def test_packs_table_does_not_parse(case):
    """@prd T-507.3"""
    check(case)


@pytest.mark.parametrize("case", ["T-507.4"], indirect=True)
def test_packs_table_pattern_does_not_compile(case):
    """@prd T-507.4"""
    check(case)


@pytest.mark.parametrize("case", ["T-507.5"], indirect=True)
def test_packs_no_en_table_line_1(case):
    """@prd T-507.5"""
    check(case)


@pytest.mark.parametrize("case", ["T-507.6"], indirect=True)
def test_packs_no_en_table_for_fallback(case):
    """@prd T-507.6"""
    check(case)


@pytest.mark.xfail(strict=True, raises=KnownFailure, reason="known-failing E-177")
@pytest.mark.parametrize("case", ["T-507.7"], indirect=True)
def test_packs_table_language_mismatch(case):
    """@prd T-507.7 known-failing E-177"""
    check(case)
