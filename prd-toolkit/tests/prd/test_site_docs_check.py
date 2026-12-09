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

# E-167's symptom (test-cases/site-docs.yaml, T-315.1 and T-315.2): the --check run's stdout holds this line.
E167_SYMPTOM_LINE = "coverage: publish: prd_publish.output: no text for 'wrote'"

# A strict expected failure that accepts only KnownFailure, which the symptom check raises.
known_failing_e167 = pytest.mark.xfail(strict=True, raises=KnownFailure, reason="known-failing E-167")


@known_failing_e167
@pytest.mark.parametrize(
    "site_case",
    case_setup("D0", "DW", write={"reference/settings.md": "---\ntitle: Settings\n---\n\nold body\n"}),
    indirect=True,
)
def test_check_names_missing_and_differing_pages(site_case):
    """@prd T-315.1 known-failing E-167"""
    before = snapshot(site_case.tmp)
    r = site_case.run("python <repo>/scripts/site_docs.py --site <tmp>/site --check")
    after = snapshot(site_case.tmp)
    # The symptom, on the --check run, right after it and before every assertion and the effects.
    raise_if_check_stdout_holds([r], E167_SYMPTOM_LINE, "E-167")
    expected = [
        f"differs {DOCS_REL}/{page}" if page == "reference/settings.md" else f"missing {DOCS_REL}/{page}"
        for page in PAGES
    ]
    # One line per page of PAGES, in order; the repository's own catalogue gives no coverage line (AC-341.4).
    check(r, exit=1, stderr="", stdout_exact_lines=expected)
    assert after == before, "a file under <tmp> changed"


@known_failing_e167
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
    """@prd T-315.2 known-failing E-167"""
    r1 = site_case.run("python <repo>/scripts/site_docs.py --site <tmp>/site")
    before = snapshot(site_case.site)
    r2 = site_case.run("python <repo>/scripts/site_docs.py --site <tmp>/site --check")
    after = snapshot(site_case.site)
    # The symptom, on the --check run, right after it and before the assertions of every run and the effects.
    raise_if_check_stdout_holds([r1, r2], E167_SYMPTOM_LINE, "E-167")
    check(r1, exit=0, stdout_exact_lines=WROTE)
    check(r2, exit=0, stdout="", stderr="")
    assert after == before, "run 2 changed a file under SITE"
