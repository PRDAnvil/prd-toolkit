"""prd-grammar: prd-format.md states a stack file's Components table (AC-305.24).

Written from docs/prd/prd-toolkit/test-cases/prd-grammar.yaml alone. The case reads the whole text of
REF(prd-format.md) and applies `holds_flat` on flat(text), as the case file's header defines it. Every
expected value below is the test case's.
"""

from __future__ import annotations

from prd_grammar_support import REF, holds_flat, tok


def test_prd_format_states_the_components_table():
    """@prd T-305.24"""
    holds_flat(
        REF("prd-format.md"),
        tok(
            [
                "## Components",
                "| Need | Answer | Where | Areas |",
                "Answer is `standard` (the language's own library), `library` (a named one, with its version) or "
                "`component` (an area of this PRD that supplies the need)",
                "Where is prose for the first two, and for a component the name of an area this stack builds",
                "A component may not rely on itself, directly or through others",
            ]
        ),
    )
