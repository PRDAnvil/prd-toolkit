"""The pack-resolves lint rule (FR-500).

Each test reads its case from docs/prd/prd-toolkit/test-cases/packs.yaml (packs_support).
"""
import pytest

from packs_support import KnownFailure, case, check  # noqa: F401  (case is the fixture that builds the state)


@pytest.mark.parametrize("case", ["T-500.1"], indirect=True)
def test_packs_malformed_profile_lines(case):
    """@prd T-500.1"""
    check(case)


@pytest.mark.parametrize("case", ["T-500.2"], indirect=True)
def test_packs_repeated_pack_line(case):
    """@prd T-500.2"""
    check(case)


@pytest.mark.parametrize("case", ["T-500.3"], indirect=True)
def test_packs_misplaced_and_repeated_target(case):
    """@prd T-500.3"""
    check(case)


@pytest.mark.parametrize("case", ["T-500.4"], indirect=True)
def test_packs_pack_named_twice_reported_once(case):
    """@prd T-500.4"""
    check(case)


@pytest.mark.parametrize("case", ["T-500.5"], indirect=True)
def test_packs_three_versions(case):
    """@prd T-500.5"""
    check(case)


@pytest.mark.parametrize("case", ["T-500.6"], indirect=True)
def test_packs_two_versions(case):
    """@prd T-500.6"""
    check(case)


@pytest.mark.parametrize("case", ["T-500.7"], indirect=True)
def test_packs_refusals_reported_at_naming_line(case):
    """@prd T-500.7"""
    check(case)


@pytest.mark.parametrize("case", ["T-500.8"], indirect=True)
def test_packs_manifest_not_utf8(case):
    """@prd T-500.8"""
    check(case)


@pytest.mark.xfail(strict=True, raises=KnownFailure, reason="known-failing E-174")
@pytest.mark.parametrize("case", ["T-500.9"], indirect=True)
def test_packs_two_sources(case):
    """@prd T-500.9 known-failing E-174"""
    check(case)


@pytest.mark.parametrize("case", ["T-500.10"], indirect=True)
def test_packs_service_default_never_reported(case):
    """@prd T-500.10"""
    check(case)
