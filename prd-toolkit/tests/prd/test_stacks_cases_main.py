"""stacks FR-570: an area's main stack, and a stack that has no file (test-cases/stacks.yaml)."""
from stacks_support import (  # noqa: F401  (stacks_case: fixture)
    F3, GM, MS, PY, S0, ST, check, given, insert_after, stacks_case,
)

API = "docs/prd/orders/features/api.md"
P = "docs/prd/orders/prd.md"


def target_line(stack: str):
    """Insert the line `Target: stack <stack>` and then an empty line after line 2 of features/api.md,
    so the `Target:` line is line 3."""
    return insert_after("features/api.md", 2, f"Target: stack {stack}", "", becomes=3)


@given(S0, F3, MS(16), PY, GM, target_line("go"))
def test_area_takes_the_stack_of_its_target_line(stacks_case):
    """@prd T-570.2"""
    check(stacks_case.run(), exit=0, stdout="", stderr="")


@given(ST, target_line("rust"))
def test_target_line_names_a_stack_with_no_file(stacks_case):
    """@prd T-570.3"""
    check(
        stacks_case.run(),
        exit=1,
        exact_lines=[f"{API}:3: stacks: stack rust has no file stacks/rust.md"],
        stderr="",
    )


@given(S0, F3, PY, insert_after("prd.md", 14, "- Main stack: rust", becomes=16))
def test_main_stack_line_names_a_stack_with_no_file(stacks_case):
    """@prd T-570.4"""
    check(
        stacks_case.run(),
        exit=1,
        exact_lines=[f"{P}:16: stacks: stack rust has no file stacks/rust.md"],
        stderr="",
    )


@given(S0, target_line("go"))
def test_target_line_names_a_stack_in_a_prd_with_no_stacks_folder(stacks_case):
    """@prd T-570.5"""
    check(
        stacks_case.run(),
        exit=1,
        exact_lines=[f"{API}:3: stacks: stack go has no file stacks/go.md"],
        stderr="",
    )
