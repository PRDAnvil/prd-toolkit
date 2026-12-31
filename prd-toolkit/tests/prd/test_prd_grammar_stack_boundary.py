"""Black-box test of prd-format.md's text on what trace and the commit rule read of a stack file (FR-305,
test-cases/prd-grammar.yaml)."""

from prd_grammar_support import REF, holds_flat, lacks_flat


def test_what_trace_and_the_commit_rule_read_of_a_stack_file():
    """@prd T-305.17"""
    text = REF("prd-format.md")
    holds_flat(
        text,
        [
            "Trace reads citations under the test roots of `testing.md` and of every stack file",
            "a unit case is cited under that stack's own test roots, and a case of any other level under any root",
            "The commit rule covers a stack file's Boundary for an adopted area",
            "A tracked file inside both a stack's Boundary for an area and the area's own is a trace finding",
        ],
    )
    lacks_flat(text, ["overlaps its adoption.md Boundary"])
