"""Black-box test for the prd-grammar area: prd-format.md states the frontmatter key `trunk` (AC-305.11).

Written from docs/prd/prd-toolkit/test-cases/prd-grammar.yaml alone. The case reads the whole text of
REF(prd-format.md) and applies its `expect.output` keys as the case file's header defines them: `prefix_block` on
the text's whole lines, `holds_flat` on flat(text). Every expected value below is the test case's.
"""

from __future__ import annotations

from prd_grammar_support import REF, holds_flat, prefix_block, tok


def test_prd_format_states_the_trunk_key():
    """@prd T-305.11"""
    text = REF("prd-format.md")
    prefix_block(text, tok(["| `format` |", "| `trunk` |"]))
    holds_flat(
        text,
        tok(
            [
                "the branch a PRD's changes merge into",
                "A PRD with no `trunk` key has the trunk `main`",
                "`prd change land` merges the trunk",
                "`prd change migrate --trunk <branch>` writes the key",
                "The format-2 PRDs of one repository name one trunk",
            ]
        ),
    )
