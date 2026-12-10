"""An area's target profile, as the status command names it (FR-501).

Each test reads its case from docs/prd/prd-toolkit/test-cases/packs.yaml (packs_support).
"""
import pytest

from packs_support import case, check  # noqa: F401  (case is the fixture that builds the state)


@pytest.mark.parametrize("case", ["T-501.1"], indirect=True)
def test_packs_area_pack_from_section_1(case):
    """@prd T-501.1"""
    check(case)


@pytest.mark.parametrize("case", ["T-501.2"], indirect=True)
def test_packs_parts_inherited_on_their_own(case):
    """@prd T-501.2"""
    check(case)


@pytest.mark.parametrize("case", ["T-501.3"], indirect=True)
def test_packs_language_from_frontmatter(case):
    """@prd T-501.3"""
    check(case)
