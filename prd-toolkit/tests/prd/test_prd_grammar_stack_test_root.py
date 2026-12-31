"""FR-305: prd-format.md says what trace makes of a stack's test root inside the PRD folder or .prd-toolkit/."""

from prd_grammar_support import REF, holds_flat


def test_format_states_the_refused_stack_test_root():
    """@prd T-305.18"""
    holds_flat(
        REF("prd-format.md"),
        [
            "A stack's test root that is, holds or lies inside the PRD folder or `.prd-toolkit/` is a trace finding, "
            "and trace takes no citation from it",
        ],
    )
