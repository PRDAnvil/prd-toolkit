"""Characterization tests of a brief's front matter and sections (features/briefs.md FR-354; test-cases/briefs.yaml)."""
from briefs_support import assert_lines, case_tmp, given, run  # noqa: F401

# T-354.5's line 19: a data list of 21 rows, ["S1", 1] to ["S21", 21], as the case writes it.
DATA_21 = "L 19:       data: [" + ", ".join(f'["S{i}", {i}]' for i in range(1, 22)) + "]"


@given("B0", "W briefs/broken.md: brief_reports", "L 1: brief: reports", "E briefs/broken.md 3: title: [unclosed")
def test_no_front_matter(case_tmp):
    """@prd T-354.1"""
    tmp = case_tmp
    assert_lines(run(tmp, "BRIEF check R"), 1,
                 ["R:1: brief-front-matter: no front matter: start the file with --- and a YAML mapping closed by ---"])
    res = run(tmp, "BRIEF check docs/prd/orders/briefs/broken.md")
    assert res.exit == 1, res.stderr
    assert res.err == b"", res.stderr
    lines = res.stdout.splitlines()
    assert len(lines) == 1, res.stdout
    assert lines[0].startswith("docs/prd/orders/briefs/broken.md:1: brief-front-matter: front matter: "), res.stdout


@given("B0", "D 7", "D 4")
def test_missing_keys(case_tmp):
    """@prd T-354.2"""
    assert_lines(run(case_tmp, "BRIEF check R"), 1,
                 ["R:1: brief-front-matter: missing key 'requester'", "R:1: brief-front-matter: missing key 'rev'"])


@given("B0", "W briefs/monthly.md: brief_reports", "L 4: requester: dana@example.com", "L 5: state: building",
       "L 6: made-from: {orders: one}", "L 7: rev: 0")
def test_bad_values(case_tmp):
    """@prd T-354.3"""
    tmp = case_tmp
    assert_lines(run(tmp, "BRIEF check R"), 1, [
        "R:4: brief-front-matter: requester must be a name, not an address",
        "R:5: brief-front-matter: state 'building' is not one of proposed, in-development, live",
        "R:6: brief-front-matter: made-from must map each member to its version X.Y.Z",
        "R:7: brief-front-matter: rev must be a whole number of at least 1",
    ])
    assert_lines(run(tmp, "BRIEF check docs/prd/orders/briefs/monthly.md"), 1, [
        "docs/prd/orders/briefs/monthly.md:2: brief-front-matter: brief 'reports' does not match the file name monthly",
    ])


@given("B0", "W briefs/billing.md: brief_reports", "W briefs/CS-009.md: brief_cs", "E briefs/billing.md 2: brief: billing",
       "E briefs/CS-009.md 2: brief: CS-009", "E briefs/CS-009.md 18: A file with no header is refused. <!-- ids: FR-001 -->")
def test_scope_without_area_or_record(case_tmp):
    """@prd T-354.4"""
    tmp = case_tmp
    assert_lines(run(tmp, "BRIEF check docs/prd/orders/briefs/billing.md"), 1, [
        "docs/prd/orders/briefs/billing.md:2: brief-front-matter: brief 'billing': no area features/billing.md",
    ])
    assert_lines(run(tmp, "BRIEF check docs/prd/orders/briefs/CS-009.md"), 1, [
        "docs/prd/orders/briefs/CS-009.md:2: brief-front-matter: brief 'CS-009': no change-set record changes/CS-009.md",
    ])


@given("B0", "L 9:   - id: X1", DATA_21)
def test_figure_bad_id_and_too_many_rows(case_tmp):
    """@prd T-354.5"""
    assert_lines(run(case_tmp, "BRIEF check R"), 1, [
        "R:9: brief-front-matter: figure 1: id must be F and a number",
        "R:15: brief-front-matter: figure F2: rows holds 21 rows; at most 20",
        "R:35: brief-figure: %LB%F1%RB% names no figure",
        "R:53: brief-question: question Q2: figures=F1 names no figure",
    ])


@given("B0", "L 11:     note: none", "L 15:   - id: F1")
def test_figure_no_value_and_repeated_id(case_tmp):
    """@prd T-354.6"""
    assert_lines(run(case_tmp, "BRIEF check R"), 1, [
        "R:9: brief-front-matter: figure F1: has neither value nor rows",
        "R:15: brief-front-matter: figure F1: id repeats figure 1",
        "R:37: brief-figure: %LB%F2%RB% names no figure",
    ])


@given("B0", 'I 11: ["    rows: {columns: [A], data: [[1]]}"]')
def test_figure_value_and_rows(case_tmp):
    """@prd T-354.7"""
    assert_lines(run(case_tmp, "BRIEF check R"), 1, ["R:9: brief-front-matter: figure F1: has both value and rows"])


@given("B0", "D 39")
def test_missing_section(case_tmp):
    """@prd T-354.8"""
    assert_lines(run(case_tmp, "BRIEF check R"), 1, ["R:1: brief-sections: missing section '## How the numbers are decided'"])


@given("B0", "L 57: ## How you'll know it's right", "L 61: ## What it won't do", 'I 67: ["", "## Notes"]')
def test_sections_out_of_order_and_unexpected(case_tmp):
    """@prd T-354.9"""
    assert_lines(run(case_tmp, "BRIEF check R"), 1, [
        "R:61: brief-sections: section '## What it won't do' is out of order",
        "R:69: brief-sections: unexpected section '## Notes'",
    ])


@given("B0", "D 68-71")
def test_no_answers_section_passes(case_tmp):
    """@prd T-354.10"""
    res = run(case_tmp, "BRIEF check R")
    assert res.exit == 0, res.stdout + res.stderr
    assert res.out == b"", res.stdout
    assert res.err == b"", res.stderr


@given("B0", "L 9:   - id: X1", "L 11:     note: none", "L 12:     query: SELECT 1")
def test_bad_id_gets_one_finding(case_tmp):
    """@prd T-354.11"""
    assert_lines(run(case_tmp, "BRIEF check R"), 1, [
        "R:9: brief-front-matter: figure 1: id must be F and a number",
        "R:35: brief-figure: %LB%F1%RB% names no figure",
        "R:53: brief-question: question Q2: figures=F1 names no figure",
    ])
