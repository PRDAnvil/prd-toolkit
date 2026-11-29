"""site-docs FR-315: --check names each page that differs and writes nothing."""

from __future__ import annotations

import pytest

from site_docs_support import (  # noqa: F401  (site_case is a fixture)
    WROTE,
    case_setup,
    check,
    site_case,
    snapshot,
)


@pytest.mark.parametrize(
    "site_case",
    case_setup("D0", "DW", write={"reference/settings.md": "---\ntitle: Settings\n---\n\nold body\n"}),
    indirect=True,
)
def test_check_names_missing_and_differing_pages(site_case):
    """@prd T-315.1"""
    before = snapshot(site_case.tmp)
    r = site_case.run("python <repo>/scripts/site_docs.py --site <tmp>/site --check")
    after = snapshot(site_case.tmp)
    check(
        r,
        exit=1,
        stderr="",
        stdout_exact_lines=[
            "missing docs-site/src/content/docs/reference/cli.md",
            "differs docs-site/src/content/docs/reference/settings.md",
            "missing docs-site/src/content/docs/reference/error-codes.md",
            "missing docs-site/src/content/docs/reference/prd-fields.md",
            "missing docs-site/src/content/docs/reference/lint-rules.md",
            "missing docs-site/src/content/docs/reference/prd-format.md",
            "missing docs-site/src/content/docs/reference/contract-types.md",
            "missing docs-site/src/content/docs/whats-new.md",
        ],
    )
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
def test_check_after_write_is_clean(site_case):
    """@prd T-315.2"""
    r1 = site_case.run("python <repo>/scripts/site_docs.py --site <tmp>/site")
    check(r1, exit=0, stdout_exact_lines=WROTE)
    before = snapshot(site_case.site)
    r2 = site_case.run("python <repo>/scripts/site_docs.py --site <tmp>/site --check")
    after = snapshot(site_case.site)
    check(r2, exit=0, stdout="", stderr="")
    assert after == before, "run 2 changed a file under SITE"
