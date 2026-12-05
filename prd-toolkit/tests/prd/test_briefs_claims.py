"""Characterization tests of claim markers and cited IDs (features/briefs.md FR-355; test-cases/briefs.yaml)."""
from briefs_support import assert_lines, case_tmp, given, run  # noqa: F401


@given("B0", "L 32: One line per order of the month you ask for.", "L 35: - Last month held %LB%F1%RB% orders.",
       "L 43: | Total | every order of the month |", "L 59: A month <!-- ids: FR-007 --> with no orders prints nothing.")
def test_unmarked_claims(case_tmp):
    """@prd T-355.1"""
    assert_lines(run(case_tmp, "BRIEF check R"), 1, [
        "R:32: brief-claim-unmarked: a paragraph in '## What you'll see' has no ids marker",
        "R:35: brief-claim-unmarked: a list item in '## What you'll see' has no ids marker",
        "R:43: brief-claim-unmarked: a table row in '## How the numbers are decided' has no ids marker",
        "R:59: brief-claim-unmarked: a paragraph in '## What it won't do' has no ids marker",
    ])


@given("B0", "L 28: - Dana wants a list.", "L 63: - Compare the total with last month's.", "L 67: | Step | When |")
def test_unchecked_sections(case_tmp):
    """@prd T-355.2"""
    res = run(case_tmp, "BRIEF check R")
    assert res.exit == 0, res.stdout + res.stderr
    assert res.out == b"", res.stdout
    assert res.err == b"", res.stderr


@given("B0", "L 34: - The report ends with the month's total. <!-- ids: FR-099 -->")
def test_unknown_id(case_tmp):
    """@prd T-355.3"""
    assert_lines(run(case_tmp, "BRIEF check R"), 1, ["R:34: brief-id-unknown: FR-099 is in no member PRD"])


@given("B0", "E features/reports.md 18: Status: removed (since 1.1.0)",
       "E features/reports.md 13: - AC-006.1 (removed in 1.1.0) When it prints a monthly report, the report command "
       "shall end it with the month's total.")
def test_removed_ids(case_tmp):
    """@prd T-355.4"""
    assert_lines(run(case_tmp, "BRIEF check R"), 1,
                 ["R:43: brief-id-unknown: AC-006.1 is removed", "R:59: brief-id-unknown: FR-007 is removed"])


@given("BCS", "BX")
def test_unknown_id_of_found_member(case_tmp):
    """@prd T-355.5"""
    tmp = case_tmp
    assert_lines(run(tmp, "BRIEF check C", cwd=tmp / "up"), 1,
                 ["C:18: brief-id-unknown: billing:FR-064 is in no member PRD"])


@given("B0", "BCS", "L 34: - The report ends with the month's total. <!-- ids: fr-006 -->",
       "L 35: - Last month held %LB%F1%RB% orders. <!-- ids: billing:FR-001 -->",
       "L 59: A month with no orders prints nothing. <!-- ids: orders:FR-007 -->",
       "CL 16: The report ends with the month's total. <!-- ids: FR-006, shipping:FR-002 -->")
def test_bad_tokens_and_prefixes(case_tmp):
    """@prd T-355.6"""
    tmp = case_tmp
    assert_lines(run(tmp, "BRIEF check R"), 1, [
        "R:34: brief-id-unknown: 'fr-006' is not an ID",
        "R:35: brief-id-unknown: 'billing:FR-001': an area brief cites its own PRD only",
    ])
    assert_lines(run(tmp, "BRIEF check C", cwd=tmp / "up"), 1, [
        "C:16: brief-id-unknown: 'shipping:FR-002': shipping is not a member of CS-007",
    ])


@given("BCS", "BX", "BD")
def test_lint_skips_member_not_found(case_tmp):
    """@prd T-355.7"""
    tmp = case_tmp
    res = run(tmp, "LINT docs/prd/orders", cwd=tmp / "up")
    assert res.err == b"", res.stderr
    assert "briefs/CS-007.md" not in res.stdout, res.stdout
