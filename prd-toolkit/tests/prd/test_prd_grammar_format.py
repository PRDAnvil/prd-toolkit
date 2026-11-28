"""prd-grammar: references/prd-format.md (test-cases/prd-grammar.yaml, FR-305 to FR-307)."""

from __future__ import annotations

import pytest

from prd_grammar_support import H2, REF, SECTION, KnownFailure, cells, flat


def test_prd_format_headings():
    """@prd T-305.1"""
    assert H2(REF("prd-format.md")) == [
        "Folder", "Tasks", "prd.md frontmatter", "prd.md sections", "Target profiles", "Language tables",
        "Lint output", "Requirement blocks", "Test cases", "Judged cases", "links.md", "practices.md",
        "testing.md", "operations.md", "errors.md", "Contract YAML shapes", "Not parsed",
    ]


def test_prd_format_frontmatter_keys():
    """@prd T-305.2"""
    text = REF("prd-format.md")
    keys = [cells(ln)[0].replace("`", "") for ln in SECTION(text, "prd.md frontmatter") if ln.startswith("| `")]
    assert keys == ["prd", "version", "status", "owner", "updated", "sql-dialect", "language", "format"]
    assert "this toolkit reads format 1" in flat(text)


def test_prd_format_sections_block():
    """@prd T-306.1"""
    section = SECTION(REF("prd-format.md"), "prd.md sections")
    opens = [i for i, ln in enumerate(section) if ln.startswith("```")]
    assert len(opens) >= 2, "no closed code fence in the section"
    fence = "\n".join(section[opens[0] + 1 : opens[1]])
    for h in ["## 1. Metadata & stack", "## 2. Summary & goals", "## 3. Glossary", "## 4. Architecture",
              "## 5. Standards registry", "## 6. Skills registry", "## 7. Contract types", "## 8. Adoption map",
              "## 9. Versioning", "## 10. Design & UI", "## 11. Requirement index", "## 12. Assumptions index",
              "## 13. Open questions", "## 14. Changelog"]:
        assert fence.count(h) == 1, (h, fence.count(h))


def test_prd_format_harness_slot_order():
    """@prd T-306.2"""
    assert ("Lifecycle, Environment switch, Database access, Tools on the runner, Clean state, Persistent "
            "environments, Layout, HTTP requests, Fixtures, Browser identity, Assertions, Waits, Effects, Leaks, "
            "Acceptance.") in flat(SECTION(REF("prd-format.md"), "testing.md"))


def test_prd_format_harness_facts():
    """@prd T-306.3"""
    text = flat(REF("prd-format.md"))
    for h in [
        "`Test roots:` and its whole list sit on the Layout bullet's first line: a wrapped continuation line is "
        "not read.",
        "lists no backticked directory",
        "| Environment | Purpose | Access | Base URL | Database | Logs |",
        "| Sink | Read from | Scanned for |",
        "## Leak checks",
        "roles: {<r>: {identity, secret}}",
        "the type's `.yaml` files under `contracts/`",
    ]:
        assert h in text, h


def test_lint_output_forms():
    """@prd T-307.1"""
    text = flat(SECTION(REF("prd-format.md"), "Lint output"))
    for h in [
        "One line per finding: `<file>:<line>: <rule>: <message>`.",
        "A rule of severity `warn` prints `<file>:<line>: warn: <rule>: <message>`",
        "The exit code counts errors only, so a warning never fails a gate.",
    ]:
        assert h in text, h


@pytest.mark.xfail(strict=True, raises=KnownFailure)
def test_lint_output_names_no_single_warn_rule():
    """@prd T-307.2 known-failing E-101"""
    ref = REF("prd-format.md")
    n = H2(ref).count("Lint output")
    assert n == 1, f"prd-format.md has {n} '## Lint output' sections, not one"
    text = flat(SECTION(ref, "Lint output"))
    symptom = "(`platform-word` is the one warn rule)"
    if symptom in text:
        raise KnownFailure(f"E-101: the section holds {symptom}")
    assert "`prd_lint.py --list-rules` prints each rule's severity" in text
    assert "the one warn rule" not in text
