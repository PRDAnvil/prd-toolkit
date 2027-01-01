"""stacks FR-601: a stack file's Components table (test-cases/stacks.yaml)."""
from stacks_support import (  # noqa: F401  (stacks_case: fixture)
    GP, SC, SL, TG, GB_co, T, append, check, given, stacks_case,
)

S = "docs/prd/orders/stacks"
GO = f"{S}/go.md"
PYTHON = f"{S}/python.md"
HEADER = "stacks: Components header must be '| Need | Answer | Where | Areas |'"


def check_clean(r) -> None:
    check(r, exit=0, stdout="", stderr="")


def check_findings(r, *lines: str) -> None:
    check(r, exit=1, exact_lines=list(lines), stderr="")


@given(SC, GB_co("co_fifth"))
def test_header_with_a_fifth_column(stacks_case):
    """@prd T-601.1"""
    check_findings(stacks_case.run(), f"{GO}:28: {HEADER}")


@given(SC, GB_co("co_no_table"))
def test_section_with_no_table(stacks_case):
    """@prd T-601.2"""
    check_findings(stacks_case.run(), f"{GO}:26: {HEADER}")


@given(SC, TG, GB_co("co_clean"))
def test_component_that_is_a_born_area(stacks_case):
    """@prd T-601.3"""
    check_clean(stacks_case.run())


@given(SC, GB_co("co_clean"))
def test_component_another_stack_builds_too(stacks_case):
    """@prd T-601.4"""
    check_clean(stacks_case.run())


@given(SL, GP("co_main"))
def test_components_of_the_main_stack(stacks_case):
    """@prd T-601.5"""
    check_clean(stacks_case.run())


@given(SC, GB_co("co_answer"))
def test_answer_not_one_of_the_three(stacks_case):
    """@prd T-601.6"""
    check_findings(
        stacks_case.run(),
        f"{GO}:30: stacks: need 'write HTML': Answer 'Library' is not one of standard, library, component",
    )


@given(SC, GB_co("co_where"))
def test_empty_where(stacks_case):
    """@prd T-601.7"""
    check_findings(
        stacks_case.run(),
        f"{GO}:30: stacks: need 'parse arguments': Where is empty",
        f"{GO}:31: stacks: need 'read YAML': Where is empty",
    )


@given(SC, GB_co("co_need"))
def test_empty_need_is_the_only_finding_of_its_row(stacks_case):
    """@prd T-601.8"""
    check_findings(stacks_case.run(), f"{GO}:30: stacks: Components: Need is empty")


@given(SC, GB_co("co_twice"))
def test_need_given_twice_for_one_area(stacks_case):
    """@prd T-601.9"""
    check_findings(
        stacks_case.run(),
        f"{GO}:33: stacks: need 'read YAML' appears twice for the area api",
        f"{GO}:33: stacks: need 'read YAML' appears twice for the area import",
        f"{GO}:34: stacks: need 'write HTML' appears twice for the area import",
    )


@given(SL, GB_co("co_component", heading=25))
def test_component_the_stack_does_not_build(stacks_case):
    """@prd T-601.10"""
    check_findings(
        stacks_case.run(),
        f"{GO}:29: stacks: need 'read YAML': component 'billing' is not an area this stack builds",
        f"{GO}:30: stacks: need 'send mail': component 'api' is not an area this stack builds",
    )


@given(SL, GB_co("co_areas", heading=25))
def test_areas_cell_empty_or_naming_an_area_not_built(stacks_case):
    """@prd T-601.11"""
    check_findings(
        stacks_case.run(),
        f"{GO}:29: stacks: need 'read YAML': Areas is empty",
        f"{GO}:30: stacks: need 'send mail': area 'billing' is not an area this stack builds",
        f"{GO}:30: stacks: need 'send mail': area 'api' is not an area this stack builds",
        f"{GO}:31: stacks: need 'write HTML': area '' is not an area this stack builds",
    )


@given(SL, GP("co_main_unknown"))
def test_main_stack_names_no_area_of_the_prd(stacks_case):
    """@prd T-601.12"""
    check_findings(
        stacks_case.run(),
        f"{PYTHON}:12: stacks: need 'read YAML': component 'billing' is not an area this stack builds",
        f"{PYTHON}:13: stacks: need 'send mail': area 'reports' is not an area this stack builds",
    )


@given(SC, GB_co("co_self"))
def test_component_that_relies_on_itself_directly(stacks_case):
    """@prd T-601.13"""
    check_findings(
        stacks_case.run(),
        f"{GO}:30: stacks: need 'read YAML': component import relies on itself: import -> import",
    )


@given(SC, GB_co("co_two"))
def test_circle_of_two_components(stacks_case):
    """@prd T-601.14"""
    check_findings(
        stacks_case.run(),
        f"{GO}:32: stacks: need 'parse arguments': component import relies on itself: import -> api -> import",
    )


@given(
    SC,
    append("stacks/go.md", T("l_nfr"), so=("| nfr | `go/internal/metrics/**` |", 25)),
    GB_co("co_three", heading=27),
)
def test_circle_of_three_components(stacks_case):
    """@prd T-601.15"""
    check_findings(
        stacks_case.run(),
        f"{GO}:33: stacks: need 'send mail': component import relies on itself: import -> api -> nfr -> import",
    )


@given(
    SC,
    append("stacks/go.md", T("l_import_twice"), so=("| import | `go/extra/**` |", 25)),
    GB_co("co_clean", heading=27),
    append(
        "stacks/python.md",
        "", "## Areas", "", "| Area | Boundary |", "|---|---|", "| import | `src/orders/**` |",
        so=("| import | `src/orders/**` |", 12),
    ),
    GP("co_main", heading=14),
)
def test_areas_table_findings_leave_the_components_rows_clean(stacks_case):
    """@prd T-601.17"""
    check_findings(
        stacks_case.run(),
        f"{GO}:25: stacks: area 'import' appears twice",
        f"{PYTHON}:12: stacks: area 'import' has python as its main stack; its Boundary is its adoption.md row",
    )
