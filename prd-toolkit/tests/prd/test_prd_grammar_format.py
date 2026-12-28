"""prd-grammar: references/prd-format.md (test-cases/prd-grammar.yaml, FR-305 to FR-307)."""

from __future__ import annotations

import pytest

from prd_grammar_support import (
    REF,
    KnownFailure,
    check_known,
    flat,
    holds,
    holds_flat,
    holds_flat_in_order,
    lacks_flat,
    lines_in_order,
    prefix_block,
    tok,
)


def test_prd_format_headings():
    """@prd T-305.1"""
    lines_in_order(REF("prd-format.md"), [
        "## Folder", "## Tasks", "## prd.md frontmatter", "## prd.md sections", "## Target profiles", "## Stacks",
        "## Language tables", "## Lint output", "## Requirement blocks", "## Test cases", "## Judged cases",
        "## links.md", "## practices.md", "## briefs/", "## testing.md", "## operations.md", "## errors.md",
        "## Contract YAML shapes", "## Not parsed",
    ])


def test_prd_format_frontmatter_keys():
    """@prd T-305.2"""
    text = REF("prd-format.md")
    prefix_block(text, [
        "| `prd` |", "| `version` |", "| `status` |", "| `owner` |", "| `updated` |", "| `sql-dialect` |",
        "| `language` |", "| `format` |",
    ])
    holds_flat(text, ["this toolkit reads formats 1, 2 and 3"])


def test_prd_format_briefs_section():
    """@prd T-305.3"""
    text = REF("prd-format.md")
    lines_in_order(text, ["## briefs/", "## testing.md"])
    holds_flat(text, [
        "briefs/<scope>.md", "`brief`", "`title`", "`requester`", "`state`", "`made-from`", "`rev`", "`output`",
        "`figures`", "<!-- ids:", "<!-- q: open", "<!-- q: noticed evidence=", "<!-- pack: <pack> area=<area> -->",
        "<!-- /pack -->", "<prd>:<ID>", "`proposed`", "`in-development`", "`live`", "brief-front-matter",
        "brief-sections", "brief-claim-unmarked", "brief-id-unknown", "brief-figure", "brief-question",
        "brief-pack-block",
    ])
    holds_flat_in_order(text, [
        "## Why", "## What you'll see", "## How the numbers are decided", "## Questions for you",
        "## What it won't do", "## How you'll know it's right", "## What happens next", "## Answers",
    ])


def test_prd_format_id_ledger():
    """@prd T-305.4"""
    holds_flat(REF("prd-format.md"), [
        "prd change ids claim", "`prd-ids`", "`<PRD folder name>.ids`", "`<ID> <YYYY-MM-DD> claim`",
        "`<ID> <YYYY-MM-DD> seed`",
    ])


def test_prd_format_changelog_row():
    """@prd T-305.5"""
    holds_flat(REF("prd-format.md"), [
        "`| Version | Change no. | Date | Change | IDs |`", "prd change record", "`(patch)`", "`(minor)`",
        "`(major)`", "`CH-nnn`", "prd change land", "prd change check", "prd change migrate",
    ])


def test_prd_format_sections_block():
    """@prd T-306.1"""
    holds(REF("prd-format.md"), [
        "## 1. Metadata & stack", "## 2. Summary & goals", "## 3. Glossary", "## 4. Architecture",
        "## 5. Standards registry", "## 6. Skills registry", "## 7. Contract types", "## 8. Adoption map",
        "## 9. Versioning", "## 10. Design & UI", "## 11. Requirement index", "## 12. Assumptions index",
        "## 13. Open questions", "## 14. Changelog",
    ])


def test_prd_format_harness_slot_order():
    """@prd T-306.2"""
    holds_flat_in_order(REF("prd-format.md"), [
        "Lifecycle", "Environment switch", "Database access", "Tools on the runner", "Clean state",
        "Persistent environments", "Layout", "HTTP requests", "Fixtures", "Browser identity", "Assertions",
        "Waits", "Effects", "Leaks", "Acceptance",
    ])


def test_prd_format_harness_facts():
    """@prd T-306.3"""
    holds_flat(REF("prd-format.md"), tok([
        "`Test roots:` and its whole list sit on the Layout bullet's first line: a wrapped continuation line is "
        "not read.",
        "lists no backticked directory",
        "| Environment | Purpose | Access | Base URL | Database | Logs |",
        "| Sink | Read from | Scanned for |",
        "## Leak checks",
        "roles: {<r>: {identity, secret%RB%",
        "the type's `.yaml` files under `contracts/`",
    ]))


def test_lint_output_forms():
    """@prd T-307.1"""
    holds_flat(REF("prd-format.md"), [
        "One line per finding: `<file>:<line>: <rule>: <message>`.",
        "A rule of severity `warn` prints `<file>:<line>: warn: <rule>: <message>`",
        "The exit code counts errors only, so a warning never fails a gate.",
    ])


def test_lint_output_names_no_single_warn_rule():
    """@prd T-307.2"""
    text = REF("prd-format.md")
    # symptom: flat(REF(prd-format.md)) holds ``(`platform-word` is the one warn rule)``
    symptom = ["(`platform-word` is the one warn rule)" in flat(text)]

    def expect():
        holds_flat(text, ["`prd_lint.py --list-rules` prints each rule's severity"])
        lacks_flat(text, ["the one warn rule"])

    check_known(expect, symptom, "E-101")
