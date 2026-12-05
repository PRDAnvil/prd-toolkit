"""Characterization tests of a brief's state (features/briefs.md FR-360; test-cases/briefs.yaml)."""
from briefs_support import assert_json_at, case_tmp, given, one_json, run  # noqa: F401


def _scope(tmp):
    res = run(tmp, "BRIEF scope docs/prd/orders reports")
    assert res.exit == 0, res.stderr
    assert res.err == b"", res.stderr
    return one_json(res)


@given("B0", "NQ2")
def test_in_review_is_proposed(case_tmp):
    """@prd T-360.1"""
    assert_json_at(_scope(case_tmp), {"state": "proposed", "exists": True})


@given("B0", "BG")
def test_pending_approval_is_proposed(case_tmp):
    """@prd T-360.2"""
    assert_json_at(_scope(case_tmp), {"state": "proposed"})


@given("B0")
def test_approved_block_is_in_development(case_tmp):
    """@prd T-360.3"""
    assert_json_at(_scope(case_tmp), {"state": "in-development"})


@given("B0", "NLV")
def test_all_live_is_live(case_tmp):
    """@prd T-360.4"""
    assert_json_at(_scope(case_tmp), {"state": "live"})


@given("B0", "L 32: One line per order. <!-- ids: FR-006 -->", "L 48: <!-- q: open AC-007.1 -->")
def test_cited_blocks_only(case_tmp):
    """@prd T-360.5"""
    assert_json_at(_scope(case_tmp), {"state": "live"})
