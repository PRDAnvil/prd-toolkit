"""The pack resolver: where a source says to look, and the vendored packs first (FR-498, FR-499).

Each test reads its case from docs/prd/prd-toolkit/test-cases/packs.yaml (packs_support).
"""
import pytest

from packs_support import KnownFailure, case, check  # noqa: F401  (case is the fixture that builds the state)


@pytest.mark.parametrize("case", ["T-498.1"], indirect=True)
def test_packs_toolkit_pack_resolves(case):
    """@prd T-498.1"""
    check(case)


@pytest.mark.parametrize("case", ["T-498.2"], indirect=True)
def test_packs_plugin_pack_resolves(case):
    """@prd T-498.2"""
    check(case)


@pytest.mark.parametrize("case", ["T-498.3"], indirect=True)
def test_packs_source_never_crosses(case):
    """@prd T-498.3"""
    check(case)


@pytest.mark.parametrize("case", ["T-498.4"], indirect=True)
def test_packs_first_place_at_named_version(case):
    """@prd T-498.4"""
    check(case)


@pytest.mark.parametrize("case", ["T-498.5"], indirect=True)
def test_packs_not_found_places(case):
    """@prd T-498.5"""
    check(case)


@pytest.mark.parametrize("case", ["T-498.6"], indirect=True)
def test_packs_plugin_not_installed_or_no_install_path(case):
    """@prd T-498.6"""
    check(case)


@pytest.mark.parametrize("case", ["T-498.7"], indirect=True)
def test_packs_vendored_copy_looks_in_its_packs(case):
    """@prd T-498.7"""
    check(case)


@pytest.mark.xfail(strict=True, raises=KnownFailure, reason="known-failing E-168")
@pytest.mark.parametrize("case", ["T-498.8"], indirect=True)
def test_packs_place_with_no_version(case):
    """@prd T-498.8 known-failing E-168"""
    check(case)


@pytest.mark.parametrize("case", ["T-499.1"], indirect=True)
def test_packs_vendored_copy_taken_and_refused(case):
    """@prd T-499.1"""
    check(case)


@pytest.mark.parametrize("case", ["T-499.2"], indirect=True)
def test_packs_vendored_version_differs(case):
    """@prd T-499.2"""
    check(case)


@pytest.mark.parametrize("case", ["T-499.3"], indirect=True)
def test_packs_vendored_folder_without_manifest(case):
    """@prd T-499.3"""
    check(case)


@pytest.mark.parametrize("case", ["T-499.4"], indirect=True)
def test_packs_vendored_place_listed_first(case):
    """@prd T-499.4"""
    check(case)


@pytest.mark.parametrize("case", ["T-499.5"], indirect=True)
def test_packs_no_vendored_place_without_copy(case):
    """@prd T-499.5"""
    check(case)
