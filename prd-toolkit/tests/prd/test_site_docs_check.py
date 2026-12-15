"""site-docs FR-315: --check names each page that differs and writes nothing."""

from __future__ import annotations

import pytest

from site_docs_support import (  # noqa: F401  (site_case is a fixture)
    DOCS_REL,
    PAGES,
    WROTE,
    KnownFailure,
    case_setup,
    check,
    raise_if_check_stdout_holds,
    site_case,
    snapshot,
)

# The symptom of E-196 (test-cases/site-docs.yaml), checked on the --check run before any assertion.
_E196_LINE = "coverage: change: prd_change.arguments: no text for 'range'"


@pytest.mark.xfail(strict=True, raises=KnownFailure, reason="known-failing E-196")
@pytest.mark.parametrize(
    "site_case",
    case_setup("D0", "DW", write={"reference/settings.md": "---\ntitle: Settings\n---\n\nold body\n"}),
    indirect=True,
)
def test_check_names_missing_and_differing_pages(site_case):
    """@prd T-315.1 known-failing E-196"""
    before = snapshot(site_case.tmp)
    r = site_case.run("python <repo>/scripts/site_docs.py --site <tmp>/site --check")
    raise_if_check_stdout_holds([r], _E196_LINE, "E-196")
    after = snapshot(site_case.tmp)
    expected = [
        f"differs {DOCS_REL}/{page}" if page == "reference/settings.md" else f"missing {DOCS_REL}/{page}"
        for page in PAGES
    ]
    # One line per page of PAGES, in order; the repository's own catalogue gives no coverage line (AC-341.4).
    check(r, exit=1, stderr="", stdout_exact_lines=expected)
    assert after == before, "a file under <tmp> changed"


@pytest.mark.parametrize(
    "site_case",
    case_setup(
        "D0",
        "DW",
        write={"reference/settings.md": "---\ntitle: Settings and environment\nsidebar:\n  order: 2\n---\nold body\n"},
    ),
    indirect=True,
)
@pytest.mark.xfail(strict=True, raises=KnownFailure, reason="known-failing E-196")
def test_check_after_write_is_clean(site_case):
    """@prd T-315.2 known-failing E-196"""
    r1 = site_case.run("python <repo>/scripts/site_docs.py --site <tmp>/site")
    before = snapshot(site_case.site)
    r2 = site_case.run("python <repo>/scripts/site_docs.py --site <tmp>/site --check")
    raise_if_check_stdout_holds([r1, r2], _E196_LINE, "E-196")
    after = snapshot(site_case.site)
    check(r1, exit=0, stdout_exact_lines=WROTE)
    check(r2, exit=0, stdout="", stderr="")
    assert after == before, "run 2 changed a file under SITE"
