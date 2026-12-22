"""Characterization tests of figures and question markers (features/briefs.md FR-356; test-cases/briefs.yaml)."""
from briefs_support import assert_lines, case_tmp, given, run  # noqa: F401


@given("B0", "L 13:     asof: 2026-12-05T15:20:00Z", "L 22:     query: SELECT 1")
def test_missing_as_of_and_sql(case_tmp):
    """@prd T-356.1"""
    assert_lines(run(case_tmp, "BRIEF check R"), 1,
                 ["R:9: brief-figure: figure F1: missing as-of", "R:15: brief-figure: figure F2: missing sql"])


@given("B0", "L 23:     as-of: yesterday")
def test_as_of_not_iso(case_tmp):
    """@prd T-356.2"""
    assert_lines(run(case_tmp, "BRIEF check R"), 1,
                 ["R:15: brief-figure: figure F2: as-of 'yesterday' is not an ISO 8601 date and time"])


@given("B0", "L 35: - Last month held %LB%F9%RB% orders. <!-- ids: FR-006 -->",
       r'I 71: ["- Q2, Dana, 2026-12-08 (email): \"%LB%F8%RB%\" → follow-up"]')
def test_reference_names_no_figure(case_tmp):
    """@prd T-356.3"""
    assert_lines(run(case_tmp, "BRIEF check R"), 1, ["R:35: brief-figure: %LB%F9%RB% names no figure"])


@given("B0", "L 47: ### Which month comes first?")
def test_bad_question_heading(case_tmp):
    """@prd T-356.4"""
    assert_lines(run(case_tmp, "BRIEF check R"), 1, ["R:47: brief-question: question heading must be ### Q<n> <title>"])


@given("B0", "L 48: <!-- note -->", "L 52: ### Q1 Some stores report late")
def test_question_no_marker_and_repeat(case_tmp):
    """@prd T-356.5"""
    assert_lines(run(case_tmp, "BRIEF check R"), 1, [
        "R:47: brief-question: question Q1 has no q marker",
        "R:52: brief-question: question Q1 repeats an earlier Q1",
    ])


@given("B0", "L 48: <!-- q: open -->", "L 53: <!-- q: noticed -->")
def test_empty_markers(case_tmp):
    """@prd T-356.6"""
    assert_lines(run(case_tmp, "BRIEF check R"), 1, [
        "R:48: brief-question: question Q1: an open marker cites no ID",
        "R:53: brief-question: question Q2: a noticed marker needs evidence or figures",
    ])


@given("B0", "L 48: <!-- q: noticed figures=F7 -->", 'L 53: <!-- q: noticed evidence="src/report.py" -->')
def test_bad_figures_and_evidence(case_tmp):
    """@prd T-356.7"""
    assert_lines(run(case_tmp, "BRIEF check R"), 1, [
        "R:48: brief-question: question Q1: figures=F7 names no figure",
        "R:53: brief-question: question Q2: evidence 'src/report.py' must be <path>:<line> or <path>:<first>-<last>",
    ])


@given("B0", "D 10")
def test_missing_label_stops_render(case_tmp):
    """@prd T-356.8"""
    tmp = case_tmp
    for command in ("BRIEF check R", "BRIEF render R --out out.html"):
        assert_lines(run(tmp, command), 1, ["R:9: brief-figure: figure F1: missing label"])
    assert not (tmp / "out.html").exists()


@given("B0",
       'L 34: - The report ends with <svg xmlns="http://www.w3.org/2000/svg"><text>%LB%F9%RB%</text></svg> the total.'
       ' <!-- ids: FR-006 -->',
       'L 35: - Last month held <svg xmlns="http://www.w3.org/2000/svg"><text>%LB%F1%RB%</text></svg> orders.'
       ' <!-- ids: FR-006 -->')
def test_reference_inside_svg_stops_render(case_tmp):
    """@prd T-356.9"""
    tmp = case_tmp
    for command in ("BRIEF check R", "BRIEF render R --out out.html"):
        assert_lines(run(tmp, command), 1, [
            "R:34: brief-figure: %LB%F9%RB% is inside an SVG; put it outside the SVG",
            "R:35: brief-figure: %LB%F1%RB% is inside an SVG; put it outside the SVG",
        ])
    assert not (tmp / "out.html").exists()
