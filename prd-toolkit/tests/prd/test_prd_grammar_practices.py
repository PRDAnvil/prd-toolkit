"""prd-format.md on the Practices table's Stack column (test-cases/prd-grammar.yaml; AC-305.20)."""
from prd_grammar_support import REF, holds_flat


def test_format_states_the_stack_column():
    """@prd T-305.20"""
    holds_flat(REF("prd-format.md"), [
        "The Practices table may have a sixth column, headed `Stack`, which counts only in a PRD with a stacks "
        "folder: the one stack the practice is for. Empty, `-` or no column means every stack.",
        "A `code` practice that names a stack enters every implement pack for that stack, whether or not a file "
        "matches its glob, with its glob after its source; it enters no pack for another stack.",
    ])
