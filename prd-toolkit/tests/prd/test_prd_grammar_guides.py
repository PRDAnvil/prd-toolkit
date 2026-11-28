"""prd-grammar: references ears.md, clarify-categories.md, quality-checklist.md and test-levels.md
(test-cases/prd-grammar.yaml, FR-309 to FR-312)."""

from __future__ import annotations

import pytest

from prd_grammar_support import (
    REF,
    KnownFailure,
    check_known,
    flat,
    holds,
    holds_flat,
    lacks,
    lacks_flat,
    lines_in_order,
    lines_in_order_prefixes,
    prefix_block,
    tok,
)


def test_ears_patterns_and_examples():
    """@prd T-309.1"""
    text = REF("ears.md")
    prefix_block(text, [
        "| Pattern | Form |", "|---",
        "| Ubiquitous | The `<system>` shall `<response>`. |",
        "| Event | When `<trigger>`, the `<system>` shall `<response>`. |",
        "| State | While `<state>`, the `<system>` shall `<response>`. |",
        "| Unwanted | If `<condition>`, then the `<system>` shall `<response>`. |",
        "| Optional | Where `<feature is present>`, the `<system>` shall `<response>`. |",
    ])
    lines_in_order_prefixes(text, [
        "- Ubiquitous: AC-012.1", "- Event: AC-012.2", "- State: AC-012.3", "- Unwanted: AC-012.4",
        "- Optional: AC-012.5",
    ])


def test_ears_rule_statement():
    """@prd T-309.2"""
    holds_flat(REF("ears.md"), [
        "Every `- AC-nnn.n` item must:",
        "start with `When`, `While`, `If` or `Where`, or with `The <thing> shall`; and",
        "contain the word `shall`.",
    ])


def test_ears_combine_while_first():
    """@prd T-309.3"""
    holds_flat(REF("ears.md"), [
        "Combine patterns when a criterion needs both (`While` plus `When`), with the `While` clause first, but keep"
        " one response per criterion so one test case proves it.",
    ])


def test_clarify_categories():
    """@prd T-310.1"""
    prefix_block(REF("clarify-categories.md"), [
        "1. Stack:", "2. Data model:", "3. Flows:", "4. Error and empty states:", "5. Edge cases:",
        "6. Integrations:", "7. Permissions:", "8. Configuration:", "9. Data classification:", "10. NFR bounds:",
        "11. Terminology:", "12. Done signals:", "13. Packaging:",
    ])


def test_clarify_scoring():
    """@prd T-310.2"""
    text = REF("clarify-categories.md")
    prefix_block(text, ["| Score | Meaning |", "|---", "| Clear |", "| Partial |", "| Missing |"])
    holds_flat(text, tok(["Exit phase 3 when no `%NC%]` marker remains and every category is Clear."]))


def test_clarify_round():
    """@prd T-310.3"""
    prefix_block(REF("clarify-categories.md"), [
        "1. Ask at most five questions.", "2. Make each question multiple choice, two to four options",
        "3. ", "4. ", "5. ",
    ])


def test_quality_checklist_headings():
    """@prd T-311.1"""
    text = REF("quality-checklist.md")
    lines_in_order(text, [
        "## Requirements", "## Data and contracts", "## Flows and people", "## Scope and honesty",
        "## The PRD's own practices",
    ])
    holds_flat(text, ["Run this after `prd_lint.py` exits 0 (authoring phase 5)."])


def test_quality_checklist_items():
    """@prd T-311.2"""
    text = REF("quality-checklist.md")
    for heading in ("## Requirements", "## Flows and people", "## Scope and honesty"):
        prefix_block(text, [heading, "", "- [ ] ", "- [ ] ", "- [ ] ", "- [ ] ", ""])


def test_quality_checklist_practices():
    """@prd T-311.3"""
    holds_flat(REF("quality-checklist.md"), [
        "each practice there with Applies to `prd` is one more question of this checklist",
        "`prd practices docs/prd/<slug>`",
        "A `code` practice is not asked here: the builder answers it.",
    ])


@pytest.mark.xfail(strict=True, raises=KnownFailure)
def test_quality_checklist_every_item_a_question():
    """@prd T-311.4 known-failing E-103"""
    text = REF("quality-checklist.md")
    # symptom: the file holds the line `- [ ] The Leaks slot says how a failure's traceback is kept free of test
    # values.` (checked as a substring of the file, as testing.md's prd-grammar paragraph says)
    symptom = ["- [ ] The Leaks slot says how a failure's traceback is kept free of test values." in text]
    check_known(lambda: lacks(text, [r"re:^- \[ \] .*[^?\n]$", r"re:^- \[ \] .*\n\n- \[ \] "]), symptom, "E-103")


def test_test_levels_table():
    """@prd T-312.1"""
    text = REF("test-levels.md")
    lines_in_order_prefixes(text, [
        "| unit |", "| integration |", "| component |", "| system |", "| e2e |", "| acceptance |",
    ])
    holds(text, [
        "| builder | yes |", "| tester | no |", "| tester | no |", "| tester | no |", "| tester | no |",
        "| tester writes scripts from `steps:`; people sign | no |",
    ])


def test_test_levels_emphasis_rows():
    """@prd T-312.2"""
    lines_in_order_prefixes(REF("test-levels.md"), [
        "## Fields each level emphasises", "| unit |", "| integration |", "| component |", "| system |", "| e2e |",
        "| acceptance |",
    ])


def test_test_levels_rules():
    """@prd T-312.3"""
    holds_flat(REF("test-levels.md"), [
        "Lint rule `sufficiency` fails without them.", "Its `expect.effects` is `[]`;",
        "Tests never call production third parties. Use `mock:<service>`.", "Keep it on every case.",
    ])


@pytest.mark.xfail(strict=True, raises=KnownFailure)
def test_test_levels_no_level_count():
    """@prd T-312.4 known-failing E-102"""
    text = REF("test-levels.md")
    # symptom: flat(REF(test-levels.md)) holds `The six levels a test case can carry`
    symptom = ["The six levels a test case can carry" in flat(text)]

    def expect():
        lacks_flat(text, [r"re:\b(?:six|seven|eight|nine) levels\b"])
        holds_flat(text, ["row of the Levels table"])
        lines_in_order_prefixes(text, ["| smoke |"])

    check_known(expect, symptom, "E-102")


@pytest.mark.xfail(strict=True, raises=KnownFailure)
def test_references_count_eight_sufficiency_elements():
    """@prd T-312.5 known-failing E-104"""
    texts = {n: REF(n) for n in ("prd-format.md", "contract-types.md", "test-levels.md")}
    # symptom: flat(REF(prd-format.md)) holds `has all seven sufficiency elements` and flat(REF(contract-types.md))
    # holds `the seven sufficiency elements`; both clauses must hold.
    symptom = [
        "has all seven sufficiency elements" in flat(texts["prd-format.md"]),
        "the seven sufficiency elements" in flat(texts["contract-types.md"]),
    ]

    def expect():
        failed = []
        for n, t in texts.items():
            try:
                lacks_flat(t, ["seven sufficiency elements"])
            except AssertionError as e:
                failed.append(f"{n}: {e}")
        assert failed == [], failed

    check_known(expect, symptom, "E-104")


@pytest.mark.xfail(strict=True, raises=KnownFailure)
def test_test_levels_no_code_target_limit():
    """@prd T-312.6 known-failing E-105"""
    text = REF("test-levels.md")
    # symptom: flat(REF(test-levels.md)) holds `` `target: code:<function>` (unit level only) `` (one space just
    # inside the double backticks dropped)
    symptom = ["`target: code:<function>` (unit level only)" in flat(text)]
    check_known(lambda: lacks_flat(text, ["unit level only"]), symptom, "E-105")
