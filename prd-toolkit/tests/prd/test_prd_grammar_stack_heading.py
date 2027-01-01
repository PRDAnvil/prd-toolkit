"""prd-grammar: prd-format.md states the check on the Stack column's heading (AC-305.25).

Written from docs/prd/prd-toolkit/test-cases/prd-grammar.yaml alone. The case reads the whole text of
REF(prd-format.md) and applies `holds_flat` and `lacks_flat` on flat(text), as the case file's header
defines them. Every expected value below is the test case's.
"""

from __future__ import annotations

from prd_grammar_support import REF, holds_flat, lacks_flat, tok


def test_prd_format_states_the_check_on_the_stack_heading():
    """@prd T-305.25"""
    text = REF("prd-format.md")
    holds_flat(
        text,
        tok(
            [
                "In a PRD with a stacks folder, a sixth heading that reads `stack` in another case, or in backticks, "
                "is a finding. No other heading is checked",
            ]
        ),
    )
    lacks_flat(text, tok(["The header row is not checked"]))
