"""stacks FR-572: a stack file's Deliverables table (test-cases/stacks.yaml)."""
from stacks_support import ST, T, check, given, insert_after, replace, stacks_case  # noqa: F401  (stacks_case: fixture)

GO = "docs/prd/orders/stacks/go.md"
HEADER = "stacks: Deliverables header must be '| Deliverable | Step | Output | Runs on |'"


@given(ST, replace("stacks/go.md", 11, "| Deliverable | Step | Output |"))
def test_deliverables_header_wrong(stacks_case):
    """@prd T-572.1"""
    check(stacks_case.run(), exit=1, exact_lines=[f"{GO}:11: {HEADER}"], stderr="")


@given(ST, replace("stacks/go.md", 11, ""), replace("stacks/go.md", 12, ""), replace("stacks/go.md", 13, ""))
def test_deliverables_section_with_no_table(stacks_case):
    """@prd T-572.2"""
    check(stacks_case.run(), exit=1, exact_lines=[f"{GO}:9: {HEADER}"], stderr="")


@given(ST, replace("stacks/go.md", 13, T("l_bad_name")))
def test_deliverable_cell_is_no_name(stacks_case):
    """@prd T-572.3"""
    check(
        stacks_case.run(),
        exit=1,
        exact_lines=[
            f"{GO}:13: stacks: deliverable 'Binary Linux' is not a name: a lowercase letter, then lowercase "
            "letters, digits or hyphens"
        ],
        stderr="",
    )


@given(ST, insert_after("stacks/go.md", 13, T("l_twice"), becomes=14))
def test_deliverable_appears_twice(stacks_case):
    """@prd T-572.4"""
    check(
        stacks_case.run(),
        exit=1,
        exact_lines=[f"{GO}:14: stacks: deliverable 'binary-linux-amd64' appears twice"],
        stderr="",
    )


@given(ST, replace("stacks/go.md", 13, T("l_step_bare")))
def test_step_is_no_code_span(stacks_case):
    """@prd T-572.5"""
    check(
        stacks_case.run(),
        exit=1,
        exact_lines=[
            f"{GO}:13: stacks: deliverable binary-linux-amd64: Step must be one backticked command or none; "
            "got 'go build ./cmd/orders'"
        ],
        stderr="",
    )


@given(
    ST,
    replace("stacks/go.md", 13, T("l_step_pipe")),
    insert_after("stacks/go.md", 13, T("l_notes"), becomes=14),
)
def test_step_with_an_escaped_pipe_and_a_step_of_none(stacks_case):
    """@prd T-572.6"""
    check(stacks_case.run(), exit=0, stdout="", stderr="")


@given(ST, replace("stacks/go.md", 13, "| binary-linux-amd64 | none | go/dist/orders | Linux on Intel |"))
def test_output_is_no_code_span(stacks_case):
    """@prd T-572.7"""
    check(
        stacks_case.run(),
        exit=1,
        exact_lines=[
            f"{GO}:13: stacks: deliverable binary-linux-amd64: Output must be one backticked path or glob; "
            "got 'go/dist/orders'"
        ],
        stderr="",
    )
