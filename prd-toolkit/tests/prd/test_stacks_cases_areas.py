"""stacks FR-573: a stack file's Areas table (test-cases/stacks.yaml)."""
from stacks_support import (  # noqa: F401  (stacks_case: fixture)
    ST, T, check, given, insert_after, replace, stacks_case, write_lines,
)

GO = "docs/prd/orders/stacks/go.md"
# The Built row of FR-001, reported too when import is no listed area of the file (AC-574.2).
BUILT_ROW = f"{GO}:25: stacks: 'FR-001' is not a requirement of an area this stack lists"


def adoption_map(row_key: str):
    """Write adoption.md as the lines `# Adoption map`, an empty line, `| Area | State | Boundary |`,
    `|---|---|---|` and texts.<row_key>."""
    return write_lines("adoption.md", "# Adoption map", "", "| Area | State | Boundary |", "|---|---|---|", T(row_key))


@given(ST, replace("stacks/go.md", 17, "| Area | Globs |"))
def test_areas_header_wrong(stacks_case):
    """@prd T-573.1"""
    check(
        stacks_case.run(),
        exit=1,
        any_order_exact=[f"{GO}:17: stacks: Areas header must be '| Area | Boundary |'", BUILT_ROW],
        stderr="",
    )


@given(ST, replace("stacks/go.md", 19, T("l_billing")))
def test_area_is_no_area_of_the_prd(stacks_case):
    """@prd T-573.2"""
    check(
        stacks_case.run(),
        exit=1,
        any_order_exact=[f"{GO}:19: stacks: area 'billing' is not an area of this PRD", BUILT_ROW],
        stderr="",
    )


@given(ST, insert_after("features/import.md", 2, "Target: stack go", "", becomes=3))
def test_area_has_the_files_stack_as_its_main_stack(stacks_case):
    """@prd T-573.3"""
    check(
        stacks_case.run(),
        exit=1,
        any_order_exact=[
            f"{GO}:19: stacks: area 'import' has go as its main stack; its Boundary is its adoption.md row",
            BUILT_ROW,
        ],
        stderr="",
    )


@given(ST, insert_after("stacks/go.md", 19, T("l_import_twice"), becomes=20))
def test_area_appears_twice(stacks_case):
    """@prd T-573.4"""
    check(stacks_case.run(), exit=1, exact_lines=[f"{GO}:20: stacks: area 'import' appears twice"], stderr="")


@given(ST, replace("stacks/go.md", 19, "| import | go/cmd/orders/** |"))
def test_boundary_is_no_code_span(stacks_case):
    """@prd T-573.5"""
    check(
        stacks_case.run(),
        exit=1,
        exact_lines=[
            f"{GO}:19: stacks: area import: Boundary must be one or more backticked globs, comma-separated; "
            "got 'go/cmd/orders/**'"
        ],
        stderr="",
    )


@given(ST, replace("prd.md", 84, "See adoption.md."), adoption_map("a_overlap"))
def test_boundary_overlaps_the_adoption_map(stacks_case):
    """@prd T-573.6"""
    check(
        stacks_case.run(),
        exit=1,
        any_order_exact=[
            f"{GO}:19: stacks: area import: Boundary 'go/cmd/orders/**' overlaps its adoption.md Boundary 'go/**'",
            f"{GO}:19: stacks: area import: Boundary 'go/internal/**' overlaps its adoption.md Boundary 'go/**'",
        ],
        stderr="",
    )


@given(ST, replace("prd.md", 84, "See adoption.md."), adoption_map("a_apart"))
def test_boundary_apart_from_the_adoption_map(stacks_case):
    """@prd T-573.7"""
    check(stacks_case.run(), exit=0, stdout="", stderr="")


@given(
    ST,
    replace("stacks/go.md", 19, T("l_nfr")),
    replace("stacks/go.md", 25, "| NFR-004 | built | a1b2c3d4e5f6 | 4b57c73b |"),
)
def test_nfr_is_an_area(stacks_case):
    """@prd T-573.8"""
    check(stacks_case.run(), exit=0, stdout="", stderr="")
