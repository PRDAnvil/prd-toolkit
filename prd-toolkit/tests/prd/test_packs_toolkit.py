"""A pack's toolkit range, this toolkit's version, and the built-in validator (FR-497).

Each test reads its case from docs/prd/prd-toolkit/test-cases/packs.yaml (packs_support).
"""
import pytest

from packs_support import KnownFailure, case, check  # noqa: F401  (case is the fixture that builds the state)


@pytest.mark.parametrize("case", ["T-497.1"], indirect=True)
def test_packs_malformed_toolkit_range(case):
    """@prd T-497.1"""
    check(case)


@pytest.mark.parametrize("case", ["T-497.2"], indirect=True)
def test_packs_toolkit_range_with_white_space(case):
    """@prd T-497.2"""
    check(case)


@pytest.mark.parametrize("case", ["T-497.3"], indirect=True)
def test_packs_toolkit_range_not_met(case):
    """@prd T-497.3"""
    check(case)


@pytest.mark.parametrize("case", ["T-497.4"], indirect=True)
def test_packs_vendored_version_file(case):
    """@prd T-497.4"""
    check(case)


@pytest.mark.parametrize("case", ["T-497.5"], indirect=True)
def test_packs_vendored_version_missing(case):
    """@prd T-497.5"""
    check(case)


@pytest.mark.parametrize("case", ["T-497.6"], indirect=True)
def test_packs_built_in_validator_refused(case):
    """@prd T-497.6"""
    check(case)


@pytest.mark.parametrize("case", ["T-497.7"], indirect=True)
def test_packs_plugin_service_folder_not_built_in(case):
    """@prd T-497.7"""
    check(case)


@pytest.mark.parametrize("case", ["T-497.8"], indirect=True)
def test_packs_toolkit_version_not_x_y_z(case):
    """@prd T-497.8"""
    check(case)


@pytest.mark.parametrize("case", ["T-497.9"], indirect=True)
def test_packs_vendored_built_in_without_source_record(case):
    """@prd T-497.9"""
    check(case)
