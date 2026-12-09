"""The installed-plugins file, the listing's repeats and unreadable manifests, and ${PACK}
(FR-502 to FR-504).

Each test reads its case from docs/prd/prd-toolkit/test-cases/packs.yaml (packs_support).
"""
import pytest

from packs_support import case, check  # noqa: F401  (case is the fixture that builds the state)


@pytest.mark.parametrize("case", ["T-502.1"], indirect=True)
def test_packs_plugins_without_plugins_key(case):
    """@prd T-502.1"""
    check(case)


@pytest.mark.parametrize("case", ["T-502.2"], indirect=True)
def test_packs_only_string_install_paths(case):
    """@prd T-502.2"""
    check(case)


@pytest.mark.parametrize("case", ["T-502.3"], indirect=True)
def test_packs_unreadable_plugins_file(case):
    """@prd T-502.3"""
    check(case)


@pytest.mark.parametrize("case", ["T-503.1"], indirect=True)
def test_packs_listed_once_per_source(case):
    """@prd T-503.1"""
    check(case)


@pytest.mark.parametrize("case", ["T-503.2"], indirect=True)
def test_packs_listing_skips_undecodable(case):
    """@prd T-503.2"""
    check(case)


@pytest.mark.parametrize("case", ["T-504.1"], indirect=True)
def test_packs_pack_expanded_per_word(case):
    """@prd T-504.1"""
    check(case)
