"""Characterization tests of `prd brief check`'s report lines (features/briefs.md FR-358; test-cases/briefs.yaml)."""
from briefs_support import append_line_to, assert_lines, case_tmp, given, run, snapshot  # noqa: F401

ROW_110 = "| 1.1.0 | 2026-12-06 | the total counts refunds; no dry run (fixture) | FR-006 |"


@given("B0", "L 15:   - id: F1", "L 32: One line per order of the month you ask for.",
       append_line_to("docs/prd/orders/prd.md", ROW_110))
def test_findings_sorted_before_stale(case_tmp):
    """@prd T-358.1"""
    tmp = case_tmp
    before = snapshot(tmp)
    assert_lines(run(tmp, "BRIEF check R"), 1, [
        "R:15: brief-front-matter: figure F1: id repeats figure 1",
        "R:32: brief-claim-unmarked: a paragraph in '## What you'll see' has no ids marker",
        "R:37: brief-figure: %LB%F2%RB% names no figure",
        "stale: FR-006, AC-006.1",
    ])
    assert snapshot(tmp) == before


@given("B0", append_line_to("docs/prd/orders/prd.md", ROW_110))
def test_stale_ids(case_tmp):
    """@prd T-358.2"""
    assert_lines(run(case_tmp, "BRIEF check R"), 0, ["stale: FR-006, AC-006.1"])


@given("B0", "L 6: made-from: {}")
def test_member_missing_from_made_from(case_tmp):
    """@prd T-358.3"""
    assert_lines(run(case_tmp, "BRIEF check R"), 0, ["stale: FR-005, AC-005.1, FR-006, AC-006.1, FR-007"])


@given("BCS", "BX", "BD")
def test_unchecked_member(case_tmp):
    """@prd T-358.4"""
    tmp = case_tmp
    assert_lines(run(tmp, "BRIEF check C", cwd=tmp / "up"), 0, [
        "unchecked: billing:FR-001 (member checkout not found)",
        "unchecked: billing:FR-064 (member checkout not found)",
    ])


@given("B0", "BP:drawn", "L 28: Dana wants each month's orders on one tile.",
       "L 59: A month with no orders <!-- tile --> prints nothing. <!-- ids: FR-007 -->",
       "L 67: We build the Tile once you answer the questions.",
       r'I 71: ["- Q2, Dana, 2026-12-08 (email): \"a tile\" → follow-up"]')
def test_jargon(case_tmp):
    """@prd T-358.5"""
    assert_lines(run(case_tmp, "BRIEF check R"), 0, ["jargon: tile at 28", "jargon: tile at 67"])


@given("B0")
def test_clean_brief(case_tmp):
    """@prd T-358.6"""
    tmp = case_tmp
    before = snapshot(tmp)
    res = run(tmp, "BRIEF check R")
    assert res.exit == 0, res.stdout + res.stderr
    assert res.out == b"", res.stdout
    assert res.err == b"", res.stderr
    assert snapshot(tmp) == before
