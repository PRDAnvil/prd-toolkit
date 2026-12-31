"""FR-586: a stack's levels and the test cases that apply to it (docs/prd/prd-toolkit/test-cases/stacks.yaml)."""
from stacks_support import (  # noqa: F401  (stacks_case is a fixture)
    GL_LINES, SL, ST, check, delete, given, stacks_case, stacks_key,
)

IMPORT_CASES = "docs/prd/orders/test-cases/import.yaml"
NO_INTEGRATION_ROW = delete("stacks/go.md", 17, was=GL_LINES[17])


@given(SL, NO_INTEGRATION_ROW)
def test_level_with_no_row(stacks_case):
    """@prd T-586.1"""
    check(
        stacks_case.run(),
        exit=1,
        any_order_exact=[
            f"{IMPORT_CASES}:3: stacks: T-001.1: level integration has no row in the Levels of stack go",
            f"{IMPORT_CASES}:21: stacks: T-001.2: level integration has no row in the Levels of stack go",
        ],
        stderr="",
    )


@given(SL, NO_INTEGRATION_ROW, stacks_key("import", 2, "  stacks: [python]", becomes=3))
def test_case_that_leaves_the_stack_out(stacks_case):
    """@prd T-586.2"""
    check(
        stacks_case.run(),
        exit=1,
        exact_lines=[
            f"{IMPORT_CASES}:22: stacks: T-001.2: level integration has no row in the Levels of stack go",
        ],
        stderr="",
    )


@given(SL, stacks_key("import", 37, "  stacks: [python]", becomes=38))
def test_criterion_no_case_applies_to(stacks_case):
    """@prd T-586.3"""
    check(
        stacks_case.run(),
        exit=1,
        exact_lines=[
            "docs/prd/orders/features/import.md:12: stacks: AC-001.3: no test case applies to stack go",
        ],
        stderr="",
    )


@given(ST, stacks_key("import", 37, "  stacks: [python]", becomes=38))
def test_stack_with_no_levels(stacks_case):
    """@prd T-586.4"""
    check(stacks_case.run(), exit=0, stdout="", stderr="")
