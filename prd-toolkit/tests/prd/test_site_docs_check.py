"""site-docs FR-315: --check names each page that differs and writes nothing."""

from __future__ import annotations

import pytest

from site_docs_support import (  # noqa: F401  (site_case is a fixture)
    DOCS_REL,
    PAGES,
    WROTE,
    case_setup,
    check,
    known_failing,
    raise_if_symptom,
    site_case,
    snapshot,
)

# The symptom of E-126 (test-cases/site-docs.yaml, T-315.1 and T-315.2).
_E126_SYMPTOM = "coverage: error: prd_error.arguments: no text for '--title T'"


@known_failing("E-126")
@pytest.mark.parametrize(
    "site_case",
    case_setup("D0", "DW", write={"reference/settings.md": "---\ntitle: Settings\n---\n\nold body\n"}),
    indirect=True,
)
def test_check_names_missing_and_differing_pages(site_case):
    """@prd T-315.1 known-failing E-126"""
    before = snapshot(site_case.tmp)
    r = site_case.run("python <repo>/scripts/site_docs.py --site <tmp>/site --check")
    raise_if_symptom(r, _E126_SYMPTOM, "E-126")
    after = snapshot(site_case.tmp)
    expected = [
        f"differs {DOCS_REL}/{page}" if page == "reference/settings.md" else f"missing {DOCS_REL}/{page}"
        for page in PAGES
    ]
    # One line per page of PAGES, in order; the repository's own catalogue gives no coverage line (AC-341.4).
    check(r, exit=1, stderr="", stdout_exact_lines=expected)
    assert after == before, "a file under <tmp> changed"


@known_failing("E-126")
@pytest.mark.parametrize(
    "site_case",
    case_setup(
        "D0",
        "DW",
        write={"reference/settings.md": "---\ntitle: Settings and environment\nsidebar:\n  order: 2\n---\nold body\n"},
    ),
    indirect=True,
)
def test_check_after_write_is_clean(site_case):
    """@prd T-315.2 known-failing E-126"""
    r1 = site_case.run("python <repo>/scripts/site_docs.py --site <tmp>/site")
    check(r1, exit=0, stdout_exact_lines=WROTE)
    before = snapshot(site_case.site)
    r2 = site_case.run("python <repo>/scripts/site_docs.py --site <tmp>/site --check")
    raise_if_symptom(r2, _E126_SYMPTOM, "E-126")
    after = snapshot(site_case.site)
    check(r2, exit=0, stdout="", stderr="")
    assert after == before, "run 2 changed a file under SITE"
