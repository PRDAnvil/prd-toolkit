"""What prd-format.md says of a main-stack area's row in a stack file (test-cases/prd-grammar.yaml, AC-305.19)."""
from prd_grammar_support import REF, holds_flat


def test_a_main_stack_area_has_a_row_only_when_born():
    """@prd T-305.19"""
    holds_flat(REF("prd-format.md"), [
        "An area whose main stack is this stack has a row only when the PRD has no `adoption.md` and the stack is "
        "not the project's main stack; that row gives the area's Boundary and nothing else",
    ])
