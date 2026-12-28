"""stacks FR-574: a stack file's Built table (test-cases/stacks.yaml)."""
from stacks_support import ST, check, given, insert_after, replace, stacks_case  # noqa: F401  (stacks_case: fixture)

GO = "docs/prd/orders/stacks/go.md"


@given(ST, replace("stacks/go.md", 23, "| ID | Status | Digest |"))
def test_built_header_wrong(stacks_case):
    """@prd T-574.1"""
    check(
        stacks_case.run(),
        exit=1,
        exact_lines=[f"{GO}:23: stacks: Built header must be '| ID | Status | Digest | Commit |'"],
        stderr="",
    )


@given(ST, replace("stacks/go.md", 25, "| FR-099 | verified | 9c1e04a77b2f | 4b57c73b |"))
def test_built_row_for_an_id_the_prd_does_not_define(stacks_case):
    """@prd T-574.2"""
    check(
        stacks_case.run(),
        exit=1,
        exact_lines=[f"{GO}:25: stacks: 'FR-099' is not a requirement of an area this stack lists"],
        stderr="",
    )


@given(ST, replace("stacks/go.md", 25, "| FR-002 | verified | 9c1e04a77b2f | 4b57c73b |"))
def test_built_row_for_a_requirement_of_an_area_not_listed(stacks_case):
    """@prd T-574.3"""
    check(
        stacks_case.run(),
        exit=1,
        exact_lines=[f"{GO}:25: stacks: 'FR-002' is not a requirement of an area this stack lists"],
        stderr="",
    )


@given(ST, insert_after("stacks/go.md", 25, "| FR-001 | built | 9c1e04a77b2f | 4b57c73b |", becomes=26))
def test_built_id_appears_twice(stacks_case):
    """@prd T-574.4"""
    check(stacks_case.run(), exit=1, exact_lines=[f"{GO}:26: stacks: FR-001 appears twice"], stderr="")


@given(ST, replace("stacks/go.md", 25, "| FR-001 | approved | 9c1e04a77b2f | 4b57c73b |"))
def test_built_status_not_one_of_the_three(stacks_case):
    """@prd T-574.5"""
    check(
        stacks_case.run(),
        exit=1,
        exact_lines=[f"{GO}:25: stacks: FR-001: Status 'approved' is not one of built, verified, live"],
        stderr="",
    )


@given(ST, replace("stacks/go.md", 25, "| FR-001 | verified | 9c1e04a77b2 | 4b57c73b |"))
def test_built_digest_of_11_characters(stacks_case):
    """@prd T-574.6"""
    check(
        stacks_case.run(),
        exit=1,
        exact_lines=[f"{GO}:25: stacks: FR-001: Digest '9c1e04a77b2' must be 12 hexadecimal digits"],
        stderr="",
    )


@given(ST, replace("stacks/go.md", 25, "| FR-001 | live | 9c1e04a77b2f | not-a-sha |"))
def test_built_commit_cell_is_not_checked(stacks_case):
    """@prd T-574.7"""
    check(stacks_case.run(), exit=0, stdout="", stderr="")


@given(ST, replace("features/import.md", 4, "Status: removed (since 1.0.0)"))
def test_built_row_of_a_removed_block_gets_no_stacks_finding(stacks_case):
    """@prd T-574.8"""
    check(stacks_case.run(), not_contains=": stacks: ", stderr="")
