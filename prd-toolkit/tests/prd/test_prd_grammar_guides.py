"""prd-grammar: references ears.md, clarify-categories.md, quality-checklist.md and test-levels.md
(test-cases/prd-grammar.yaml, FR-309 to FR-312)."""

from __future__ import annotations

import re

import pytest

from prd_grammar_support import (
    H2,
    LINES,
    REF,
    SECTION,
    KnownFailure,
    cells,
    data_rows,
    flat,
    lacks,
    line,
    outside_fences,
    tables,
    tok,
)


def test_ears_patterns_and_examples():
    """@prd T-309.1"""
    text = REF("ears.md")
    lines = LINES(text)
    found = tables(lines)
    assert found, "ears.md holds no table"
    rows = [r[:2] for t in found for r in data_rows(t)]
    assert rows == [
        ["Ubiquitous", "The `<system>` shall `<response>`."],
        ["Event", "When `<trigger>`, the `<system>` shall `<response>`."],
        ["State", "While `<state>`, the `<system>` shall `<response>`."],
        ["Unwanted", "If `<condition>`, then the `<system>` shall `<response>`."],
        ["Optional", "Where `<feature is present>`, the `<system>` shall `<response>`."],
    ]
    before = []
    for _, ln in outside_fences(lines):
        if ln.startswith("## "):
            break
        if ln.startswith("- "):
            before.append(ln)
    prefixes = ["- Ubiquitous: AC-012.1 The ", "- Event: AC-012.2 When ", "- State: AC-012.3 While ",
                "- Unwanted: AC-012.4 If ", "- Optional: AC-012.5 Where "]
    assert len(before) == len(prefixes), before
    for ln, p in zip(before, prefixes):
        assert ln.startswith(p), (ln, p)


def test_ears_rule_statement():
    """@prd T-309.2"""
    text = flat(SECTION(REF("ears.md"), "What the `ac-ears` rule checks"))
    for h in ["Every `- AC-nnn.n` item must:",
              "start with `When`, `While`, `If` or `Where`, or with `The <thing> shall`; and",
              "contain the word `shall`."]:
        assert h in text, h


def test_clarify_categories():
    """@prd T-310.1"""
    rx = re.compile(r"^(\d+)\. ([^:]+):")
    got = []
    for ln in SECTION(REF("clarify-categories.md"), "The thirteen categories"):
        m = rx.match(ln)
        if m:
            got.append([int(m.group(1)), m.group(2)])
    assert got == [
        [1, "Stack"], [2, "Data model"], [3, "Flows"], [4, "Error and empty states"], [5, "Edge cases"],
        [6, "Integrations"], [7, "Permissions"], [8, "Configuration"], [9, "Data classification"],
        [10, "NFR bounds"], [11, "Terminology"], [12, "Done signals"], [13, "Packaging"],
    ]


def test_clarify_scoring():
    """@prd T-310.2"""
    section = SECTION(REF("clarify-categories.md"), "Scoring")
    found = tables(section)
    assert found, "the Scoring section holds no table"
    assert [r[0] for t in found for r in data_rows(t)] == ["Clear", "Partial", "Missing"]
    assert tok("Exit phase 3 when no `%NC%]` marker remains and every category is Clear.") in flat(section)


def test_clarify_round():
    """@prd T-310.3"""
    got = [ln for ln in SECTION(REF("clarify-categories.md"), "A round") if re.match(r"^\d+\. ", ln)]
    assert len(got) == 5, got
    assert got[0].startswith("1. Ask at most five questions.")
    assert got[1].startswith("2. Make each question multiple choice, two to four options")


def test_quality_checklist_headings():
    """@prd T-311.1"""
    text = REF("quality-checklist.md")
    assert H2(text) == ["Requirements", "Data and contracts", "Flows and people", "Scope and honesty",
                        "The PRD's own practices"]
    assert "Run this after `prd_lint.py` exits 0 (authoring phase 5)." in flat(text)


def test_quality_checklist_items():
    """@prd T-311.2"""
    text = REF("quality-checklist.md")
    counts = {}
    for s in ("Requirements", "Flows and people", "Scope and honesty"):
        items = [ln for ln in SECTION(text, s) if ln.startswith("- [ ] ")]
        counts[s] = len(items)
        for ln in items:
            assert ln.endswith("?"), (s, ln)
    assert counts == {"Requirements": 4, "Flows and people": 4, "Scope and honesty": 4}


def test_quality_checklist_practices():
    """@prd T-311.3"""
    text = flat(SECTION(REF("quality-checklist.md"), "The PRD's own practices"))
    for h in ["each practice there with Applies to `prd` is one more question of this checklist",
              "`prd practices docs/prd/<slug>`", "A `code` practice is not asked here: the builder answers it."]:
        assert h in text, h


@pytest.mark.xfail(strict=True, raises=KnownFailure)
def test_quality_checklist_every_item_a_question():
    """@prd T-311.4 known-failing E-103"""
    text = REF("quality-checklist.md")
    lines = LINES(text)
    # The case's symptom: line 27 is exactly this statement, ends with `.`, and a blank line
    # lies between it and the `- [ ] ` item before it.
    symptom_line = "- [ ] The Leaks slot says how a failure's traceback is kept free of test values."
    if len(lines) >= 27 and lines[26] == symptom_line and lines[26].endswith("."):
        before = [i for i in range(26) if lines[i].startswith("- [ ] ")]
        if before and any(lines[i].strip() == "" for i in range(before[-1] + 1, 26)):
            raise KnownFailure("E-103: line 27 is a statement ending with '.', set apart by a blank line")
    for ln in lines:
        if ln.startswith("- [ ] "):
            assert ln.endswith("?"), ln
    for h in H2(text):
        sec = SECTION(text, h)
        idx = [i for i, ln in enumerate(sec) if ln.startswith("- [ ] ")]
        if idx:
            for ln in sec[idx[0] : idx[-1] + 1]:
                assert ln.startswith("- [ ] "), (h, ln)


def _first_table(text: str) -> list[str]:
    found = tables(LINES(text))
    assert found, "the file holds no table"
    return found[0]


def test_test_levels_table():
    """@prd T-312.1"""
    rows = [[r[0], r[2], r[3]] for r in data_rows(_first_table(REF("test-levels.md")))]
    want = [["unit", "builder", "yes"], ["integration", "tester", "no"], ["component", "tester", "no"],
            ["system", "tester", "no"], ["e2e", "tester", "no"],
            ["acceptance", "tester writes scripts from `steps:`; people sign", "no"]]
    pos = 0
    for w in want:
        while pos < len(rows) and rows[pos] != w:
            pos += 1
        assert pos < len(rows), (w, rows)
        pos += 1


def test_test_levels_emphasis_rows():
    """@prd T-312.2"""
    text = REF("test-levels.md")
    emphasis = tables(SECTION(text, "Fields each level emphasises"))
    assert emphasis, "the section holds no table"
    assert [r[0] for r in data_rows(emphasis[0])] == [r[0] for r in data_rows(_first_table(text))]


def test_test_levels_rules():
    """@prd T-312.3"""
    text = flat(SECTION(REF("test-levels.md"), "Fields each level emphasises"))
    for h in ["Lint rule `sufficiency` fails without them.", "Its `expect.effects` is `[]`;",
              "Tests never call production third parties. Use `mock:<service>`.", "Keep it on every case."]:
        assert h in text, h


@pytest.mark.xfail(strict=True, raises=KnownFailure)
def test_test_levels_no_level_count():
    """@prd T-312.4 known-failing E-102"""
    text = REF("test-levels.md")
    levels = [r[0] for r in data_rows(_first_table(text))]
    if "The six levels a test case can carry" in line(text, 3) and "smoke" not in levels:
        raise KnownFailure("E-102: line 3 counts six levels and the first table has no smoke row")
    assert lacks(flat(text), r"re:\b(?:six|seven|eight|nine) levels\b")
    assert "row of the Levels table" in flat(text)
    assert "smoke" in levels, levels


@pytest.mark.xfail(strict=True, raises=KnownFailure)
def test_references_count_eight_sufficiency_elements():
    """@prd T-312.5 known-failing E-104"""
    fmt = flat(REF("prd-format.md"))
    ct = flat(REF("contract-types.md"))
    lv = flat(REF("test-levels.md"))
    if "has all seven sufficiency elements" in fmt and "the seven sufficiency elements" in ct:
        raise KnownFailure("E-104: prd-format.md and contract-types.md count seven sufficiency elements")
    for name, text in (("prd-format.md", fmt), ("contract-types.md", ct), ("test-levels.md", lv)):
        assert lacks(text, r"re:\bseven sufficiency elements\b"), name


@pytest.mark.xfail(strict=True, raises=KnownFailure)
def test_test_levels_no_code_target_limit():
    """@prd T-312.6 known-failing E-105"""
    text = REF("test-levels.md")
    section = "Fields each level emphasises"
    n = H2(text).count(section)
    assert n == 1, f"test-levels.md has {n} '## {section}' sections, not one"
    emphasis = tables(SECTION(text, section))
    assert emphasis, f"the section '{section}' holds no table"
    first = emphasis[0]
    assert len(first) >= 2, f"the first table of '{section}' has no header and separator: {first!r}"
    unit_rows = [ln for ln in first[2:] if cells(ln)[0] == "unit"]
    assert len(unit_rows) == 1, f"the first table of '{section}' has {len(unit_rows)} data rows whose first cell is unit"
    # symptom: that row, as written, holds "`target: code:<function>` (unit level only)" (the text between the
    # double backticks, one space inside them dropped).
    symptom = "`target: code:<function>` (unit level only)"
    if symptom in unit_rows[0]:
        raise KnownFailure(f"E-105: the unit row holds {symptom}")
    assert "unit level only" not in flat(text)
