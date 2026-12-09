"""The manifest loader: keys, identity, YAML, value shapes and file references (FR-494 to FR-496).

Each test reads its case from docs/prd/prd-toolkit/test-cases/packs.yaml (packs_support).
"""
import pytest

from packs_support import KnownFailure, case, check  # noqa: F401  (case is the fixture that builds the state)


@pytest.mark.parametrize("case", ["T-494.1"], indirect=True)
def test_packs_every_key_accepted(case):
    """@prd T-494.1"""
    check(case)


@pytest.mark.parametrize("case", ["T-494.2"], indirect=True)
def test_packs_one_message_per_refusal(case):
    """@prd T-494.2"""
    check(case)


@pytest.mark.parametrize("case", ["T-494.3"], indirect=True)
def test_packs_yaml_faults(case):
    """@prd T-494.3"""
    check(case)


@pytest.mark.parametrize("case", ["T-494.4"], indirect=True)
def test_packs_first_unknown_key(case):
    """@prd T-494.4"""
    check(case)


@pytest.mark.parametrize("case", ["T-494.5"], indirect=True)
def test_packs_required_keys(case):
    """@prd T-494.5"""
    check(case)


@pytest.mark.parametrize("case", ["T-494.6"], indirect=True)
def test_packs_name_and_version(case):
    """@prd T-494.6"""
    check(case)


@pytest.mark.parametrize("case", ["T-494.7"], indirect=True)
def test_packs_missing_manifest_through_pack_check(case):
    """@prd T-494.7"""
    check(case)


@pytest.mark.parametrize("case", ["T-495.1"], indirect=True)
def test_packs_string_values(case):
    """@prd T-495.1"""
    check(case)


@pytest.mark.parametrize("case", ["T-495.2"], indirect=True)
def test_packs_list_and_mapping_values(case):
    """@prd T-495.2"""
    check(case)


@pytest.mark.parametrize("case", ["T-495.3"], indirect=True)
def test_packs_contract_type_items(case):
    """@prd T-495.3"""
    check(case)


@pytest.mark.parametrize("case", ["T-495.4"], indirect=True)
def test_packs_levels_standards_skills_items(case):
    """@prd T-495.4"""
    check(case)


@pytest.mark.parametrize("case", ["T-495.5"], indirect=True)
def test_packs_level_timeout(case):
    """@prd T-495.5"""
    check(case)


@pytest.mark.parametrize("case", ["T-495.6"], indirect=True)
def test_packs_vocabulary_words(case):
    """@prd T-495.6"""
    check(case)


@pytest.mark.parametrize("case", ["T-495.7"], indirect=True)
def test_packs_target_kind_maps_to_contract_type(case):
    """@prd T-495.7"""
    check(case)


@pytest.mark.parametrize("case", ["T-495.8"], indirect=True)
def test_packs_harness_slots(case):
    """@prd T-495.8"""
    check(case)


@pytest.mark.parametrize("case", ["T-495.9"], indirect=True)
def test_packs_builder_tests(case):
    """@prd T-495.9"""
    check(case)


@pytest.mark.xfail(strict=True, raises=KnownFailure, reason="known-failing E-171")
@pytest.mark.parametrize("case", ["T-495.10"], indirect=True)
def test_packs_target_kind_not_a_string(case):
    """@prd T-495.10 known-failing E-171"""
    check(case)


@pytest.mark.parametrize("case", ["T-496.1"], indirect=True)
def test_packs_brief_mapping_and_keys(case):
    """@prd T-496.1"""
    check(case)


@pytest.mark.parametrize("case", ["T-496.2"], indirect=True)
def test_packs_brief_guide(case):
    """@prd T-496.2"""
    check(case)


@pytest.mark.parametrize("case", ["T-496.3"], indirect=True)
def test_packs_brief_render(case):
    """@prd T-496.3"""
    check(case)


@pytest.mark.parametrize("case", ["T-496.4"], indirect=True)
def test_packs_rubrics_clarify_languages(case):
    """@prd T-496.4"""
    check(case)
