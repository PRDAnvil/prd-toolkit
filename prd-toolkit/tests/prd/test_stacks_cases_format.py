"""stacks FR-569: the stacks folder, format 3 and the Main stack line (test-cases/stacks.yaml)."""
from stacks_support import (  # noqa: F401  (stacks_case: fixture)
    F3, MS, PY, S0, ST, check, given, insert_after, stacks_case,
)

P = "docs/prd/orders/prd.md"


@given(S0, insert_after("prd.md", 2, "format: 2", becomes=3), MS(16), PY)
def test_stacks_folder_in_a_format_2_prd(stacks_case):
    """@prd T-569.1"""
    check(
        stacks_case.run(),
        exit=1,
        exact_lines=[f"{P}:3: stacks: stacks/ needs format: 3 in the frontmatter"],
        stderr="",
    )


@given(S0, MS(15), PY)
def test_stacks_folder_with_no_format_key(stacks_case):
    """@prd T-569.2"""
    check(
        stacks_case.run(),
        exit=1,
        exact_lines=[f"{P}:1: stacks: stacks/ needs format: 3 in the frontmatter"],
        stderr="",
    )


@given(S0, F3)
def test_format_3_with_no_stacks_folder(stacks_case):
    """@prd T-569.3"""
    check(
        stacks_case.run(),
        exit=1,
        exact_lines=[
            f"{P}:3: stacks: format: 3 needs a stacks/ folder that holds a file stacks/<stack>.md for each stack"
        ],
        stderr="",
    )


@given(S0, F3, PY)
def test_stacks_folder_with_no_main_stack_line(stacks_case):
    """@prd T-569.4"""
    check(
        stacks_case.run(),
        exit=1,
        exact_lines=[f"{P}:13: stacks: stacks/ needs a '- Main stack: <stack>' line in section 1"],
        stderr="",
    )


@given(S0, MS(15))
def test_main_stack_line_with_no_stacks_folder(stacks_case):
    """@prd T-569.5"""
    check(
        stacks_case.run(),
        exit=1,
        exact_lines=[f"{P}:15: stacks: Main stack: needs a stacks/ folder"],
        stderr="",
    )


@given(S0, F3, PY, insert_after("prd.md", 14, "- Main stack: Python", becomes=16))
def test_main_stack_line_is_no_stack_name(stacks_case):
    """@prd T-569.6"""
    check(
        stacks_case.run(),
        exit=1,
        exact_lines=[
            f"{P}:16: stacks: Main stack: must be a stack name: a lowercase letter, then lowercase letters, "
            "digits or hyphens"
        ],
        stderr="",
    )


@given(ST, insert_after("prd.md", 15, "- Main stack: go", becomes=18))
def test_main_stack_line_repeated(stacks_case):
    """@prd T-569.7"""
    check(
        stacks_case.run(),
        exit=1,
        exact_lines=[f"{P}:18: stacks: Main stack: repeated (first at line 16); one Main stack: line per PRD"],
        stderr="",
    )


@given(S0, insert_after("prd.md", 2, "format: 2", becomes=3))
def test_format_2_prd_with_no_stacks_gets_no_finding(stacks_case):
    """@prd T-569.8"""
    check(stacks_case.run(), exit=0, stdout="", stderr="")


@given(ST)
def test_format_3_prd_with_stacks_lints_clean(stacks_case):
    """@prd T-569.9"""
    check(stacks_case.run(), exit=0, stdout="", stderr="")
