"""prd-grammar: prd-format.md names the PRD CH-nnn Resolution form on a format-2 PRD (test-cases/prd-grammar.yaml)."""

from __future__ import annotations

from prd_grammar_support import REF, holds_flat


def test_prd_format_names_change_number_resolution_form():
    """@prd T-305.6"""
    text = REF("prd-format.md")
    holds_flat(text, ["format-2", "`PRD CH-nnn`", "`PRD X.Y.Z`"])
