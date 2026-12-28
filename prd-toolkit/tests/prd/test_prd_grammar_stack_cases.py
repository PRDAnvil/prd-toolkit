"""Black-box test of prd-format.md's text on a test case's `stacks:` key (FR-305, test-cases/prd-grammar.yaml)."""

from prd_grammar_support import REF, holds_flat


def test_a_case_for_one_stack_leaves_the_others_where_they_are():
    """@prd T-305.16"""
    holds_flat(
        REF("prd-format.md"),
        [
            "A test case whose `stacks:` key does not name a stack is left out of the digest in that stack",
            "so a case added for one stack leaves the others where they are",
        ],
    )
