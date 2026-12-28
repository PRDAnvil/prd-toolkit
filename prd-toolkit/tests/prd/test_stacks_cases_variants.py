"""FR-578, the Variants table of operations.md: black-box tests of test-cases/stacks.yaml."""
from stacks_support import (  # noqa: F401  (stacks_case is a fixture)
    S0,
    ST,
    VA,
    VA_LINES,
    append,
    check,
    given,
    insert_after,
    replace_with,
    stacks_case,
)

OPS = "operations.md"
FILE = "docs/prd/orders/operations.md"
# Lines 51, 53 and 54 of operations.md as VA wrote them.
HEADER_ROW, PYTHON_ROW, GO_ROW = VA_LINES[3], VA_LINES[5], VA_LINES[6]


@given(ST, VA, replace_with(OPS, 51, "| Variant | Stack | Deliverables |", was=HEADER_ROW))
def test_a_wrong_header_is_reported_and_no_row_is_read(stacks_case):
    """@prd T-578.1"""
    check(
        stacks_case.run(),
        exit=1,
        exact_lines=[
            f"{FILE}:51: stacks: Variants header must be '| Variant | Stack | Deliverables | Needs |'"
        ],
        stderr="",
    )


@given(
    ST,
    append(OPS, "", "## Variants", "", "Two variants: python and go.", so=("## Variants", 49)),
)
def test_a_section_with_no_table_is_reported_at_its_heading(stacks_case):
    """@prd T-578.2"""
    check(
        stacks_case.run(),
        exit=1,
        exact_lines=[
            f"{FILE}:49: stacks: Variants header must be '| Variant | Stack | Deliverables | Needs |'"
        ],
        stderr="",
    )


@given(ST, VA, replace_with(OPS, 54, "| Go Binary | rust | nothing | |", was=GO_ROW))
def test_a_variant_that_is_no_name_gets_that_finding_alone(stacks_case):
    """@prd T-578.3"""
    check(
        stacks_case.run(),
        exit=1,
        exact_lines=[
            f"{FILE}:54: stacks: variant 'Go Binary' is not a name: a lowercase letter, then "
            "lowercase letters, digits or hyphens"
        ],
        stderr="",
    )


@given(ST, VA, insert_after(OPS, 54, "| go | rust | nothing | a second go |", becomes=55))
def test_a_repeated_variant_is_reported_at_the_later_row(stacks_case):
    """@prd T-578.4"""
    check(
        stacks_case.run(),
        exit=1,
        exact_lines=[f"{FILE}:55: stacks: variant 'go' appears twice"],
        stderr="",
    )


@given(
    ST, VA, replace_with(OPS, 54, "| go | rust | binary-linux-amd64 | Linux on Intel |", was=GO_ROW)
)
def test_a_stack_the_prd_does_not_configure_is_reported(stacks_case):
    """@prd T-578.5"""
    check(
        stacks_case.run(),
        exit=1,
        exact_lines=[f"{FILE}:54: stacks: variant go: stack 'rust' has no file stacks/rust.md"],
        stderr="",
    )


@given(
    ST,
    VA,
    replace_with(
        OPS,
        54,
        "| go | go | binary-linux-amd64, binary-macos-arm64, code | Linux on Intel |",
        was=GO_ROW,
    ),
)
def test_each_name_that_is_no_deliverable_of_the_stack_is_reported(stacks_case):
    """@prd T-578.6"""
    check(
        stacks_case.run(),
        exit=1,
        any_order_exact=[
            f"{FILE}:54: stacks: variant go: 'binary-macos-arm64' is not a deliverable of stack go",
            f"{FILE}:54: stacks: variant go: 'code' is not a deliverable of stack go",
        ],
        stderr="",
    )


@given(ST, VA, replace_with(OPS, 53, "| python | python | | uv |", was=PYTHON_ROW))
def test_an_empty_deliverables_cell_holds_one_empty_name(stacks_case):
    """@prd T-578.7"""
    check(
        stacks_case.run(),
        exit=1,
        exact_lines=[f"{FILE}:53: stacks: variant python: '' is not a deliverable of stack python"],
        stderr="",
    )


@given(ST, VA)
def test_two_good_rows_lint_clean(stacks_case):
    """@prd T-578.8"""
    check(stacks_case.run(), exit=0, stdout="", stderr="")


@given(S0, VA)
def test_with_no_stacks_folder_each_row_is_reported(stacks_case):
    """@prd T-578.9"""
    check(
        stacks_case.run(),
        exit=1,
        any_order_exact=[
            f"{FILE}:53: stacks: variant python: stack 'python' has no file stacks/python.md",
            f"{FILE}:54: stacks: variant go: stack 'go' has no file stacks/go.md",
        ],
        stderr="",
    )
