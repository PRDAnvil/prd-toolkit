"""prd-grammar: prd-format.md names the format-2 change-number forms (test-cases/prd-grammar.yaml, AC-305.6 to AC-305.10)."""

from __future__ import annotations

from prd_grammar_support import REF, holds_flat


def test_prd_format_names_change_number_resolution_form():
    """@prd T-305.6"""
    text = REF("prd-format.md")
    holds_flat(text, ["format-2", "`PRD CH-nnn`", "`PRD X.Y.Z`"])


def test_prd_format_names_change_number_removal_markers():
    """@prd T-305.7"""
    text = REF("prd-format.md")
    holds_flat(text, ["format-2", "`(removed in CH-nnn)`", "`Status: removed (since CH-nnn)`"])


def test_prd_format_names_change_number_in_briefs_and_change_sets():
    """@prd T-305.8"""
    text = REF("prd-format.md")
    holds_flat(text, [
        "format-2",
        "made-from",
        "`CH-nnn`",
        "`prd links changeset new`",
        "ID ledger",
        "`<base> → CH-nnn`",
    ])


def test_prd_format_names_change_number_deployed_row_version():
    """@prd T-305.9"""
    text = REF("prd-format.md")
    holds_flat(text, [
        "format-2",
        "Deployed",
        "`CH-nnn`",
        "`prd change land`",
        "a production run waits until the change lands",
    ])


def test_prd_format_names_live_since_change_number():
    """@prd T-305.10"""
    text = REF("prd-format.md")
    holds_flat(text, [
        "format-2",
        "`Status: live (since CH-nnn)`",
        "Since cell",
        "`prd change land`",
        "landed version",
    ])
