"""site-docs FR-318: the PRD fields and Lint rules pages render the help catalogue."""

from __future__ import annotations

import pytest

from site_docs_support import (  # noqa: F401  (site_case is a fixture)
    body,
    case_setup,
    check,
    help_catalogue,
    render_lint_rules,
    site_case,
)


@pytest.mark.parametrize("site_case", case_setup("DC", "DH"), indirect=True)
def test_prd_fields_page(site_case):
    """@prd T-318.1"""
    r = site_case.run("python <tmp>/repo/scripts/site_docs.py --site <tmp>/site")
    check(r, exit=0)
    assert body(site_case.docs, "reference/prd-fields.md").split("\n") == [
        "## Acceptance criterion",
        "",
        "`block.ac`",
        "",
        "One testable statement of what the system does.",
        "",
        "Each criterion gets a test case.",
        "",
        "- `- AC-nnn.n <text>`, where nnn is the requirement's number.",
        "- The text starts with an EARS opener.",
        "",
        "Checked by: `ac-ears`, `platform-word`.",
        "",
        "See: Requirement blocks",
        "",
        "## Requirement",
        "",
        "`kind.FR`",
        "",
        "One thing the system does.",
        "",
        "A build is verified against it.",
        "",
        "## Assumption marker",
        "",
        "`marker.assumption`",
        "",
        "A guess the author made — written where it applies.",
        "",
        "An open assumption blocks approval.",
        "",
        "Checked by: `ac-ears`.",
    ]


@pytest.mark.parametrize("site_case", case_setup("D0"), indirect=True)
def test_lint_rules_page(site_case):
    """@prd T-318.2"""
    r = site_case.run("python <repo>/scripts/site_docs.py --site <tmp>/site")
    check(r, exit=0)
    text = body(site_case.docs, "reference/lint-rules.md")
    catalogue = help_catalogue()
    lines = text.split("\n")
    assert [line for line in lines if line.startswith("## ")] == [f"## {rule}" for rule in sorted(catalogue["rules"])]
    assert text == render_lint_rules(catalogue)
    assert "Severity: error" in lines
