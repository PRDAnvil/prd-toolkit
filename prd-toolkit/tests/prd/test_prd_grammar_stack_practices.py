"""prd-grammar: prd-format.md states a stack's practices-before-code rule (AC-305.22).

Written from docs/prd/prd-toolkit/test-cases/prd-grammar.yaml alone. The case reads the whole text of
REF(prd-format.md) and applies `holds_flat` on flat(text), as the case file's header defines it. Every
expected value below is the test case's.
"""

from __future__ import annotations

from prd_grammar_support import REF, holds_flat, tok


def test_prd_format_states_practices_before_a_stacks_code():
    """@prd T-305.22"""
    holds_flat(
        REF("prd-format.md"),
        tok(
            [
                "`Practices`: only `none (<reason>)`, the owner's decision that this stack's code needs no practices",
                "A stack that has built nothing may start a build only when a `code` practice from an approved source "
                "names it, or its Profile holds the line `- Practices: none (<reason>)`: "
                "`prd stacks ready <prd_dir> <stack> --area <area>` prints a `refused:` line and exits 1 when "
                "neither holds",
            ]
        ),
    )
