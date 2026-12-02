"""site-docs FR-321: a source that cannot be read stops the run before any page is written."""

from __future__ import annotations

import pytest

from site_docs_support import (  # noqa: F401  (site_case is a fixture)
    case_setup,
    check,
    site_case,
    snapshot,
)


def _sites(case) -> dict:
    return {"site": snapshot(case.tmp / "site"), "prdanvil_com": snapshot(case.tmp / "prdanvil_com")}


@pytest.mark.parametrize(
    "site_case",
    case_setup("DC", "DD", delete=("docs/prd/prd-toolkit/contracts/cli.yaml", "prd-toolkit/CHANGELOG.md")),
    indirect=True,
)
def test_missing_source_reports_the_first(site_case):
    """@prd T-321.1"""
    before = _sites(site_case)
    r1 = site_case.run("python <tmp>/repo/scripts/site_docs.py --site <tmp>/site")
    r2 = site_case.run("python <tmp>/repo/scripts/site_docs.py --site <tmp>/site --check")
    after = _sites(site_case)
    for r in (r1, r2):
        check(r, exit=2, stdout="", stderr="site_docs: docs/prd/prd-toolkit/contracts/cli.yaml: not found\n")
    assert after == before, "a file under <tmp>/site or <tmp>/prdanvil_com changed"


@pytest.mark.parametrize(
    "site_case",
    case_setup(
        "DC",
        "DR",
        replace={
            "docs/prd/prd-toolkit/contracts/config.yaml": "settings: [unclosed\n",
            "docs/prd/prd-toolkit/contracts/errors.yaml": "[1, 2]\n",
        },
    ),
    indirect=True,
)
def test_config_not_yaml(site_case):
    """@prd T-321.2"""
    before = _sites(site_case)
    r = site_case.run("python <tmp>/repo/scripts/site_docs.py --site <tmp>/site")
    after = _sites(site_case)
    check(r, exit=2, stdout="", stderr="site_docs: docs/prd/prd-toolkit/contracts/config.yaml: not YAML\n")
    assert after == before, "a file under <tmp>/site or <tmp>/prdanvil_com changed"


@pytest.mark.parametrize(
    "site_case",
    case_setup(
        "DC",
        "DR",
        replace={
            "docs/prd/prd-toolkit/contracts/config.yaml": "[1, 2]\n",
            "docs/prd/prd-toolkit/contracts/errors.yaml": "[1, 2]\n",
        },
    ),
    indirect=True,
)
def test_config_not_a_mapping(site_case):
    """@prd T-321.3"""
    before = _sites(site_case)
    r = site_case.run("python <tmp>/repo/scripts/site_docs.py --site <tmp>/site --check")
    after = _sites(site_case)
    check(r, exit=2, stdout="", stderr="site_docs: docs/prd/prd-toolkit/contracts/config.yaml: not a mapping\n")
    assert after == before, "a file under <tmp>/site or <tmp>/prdanvil_com changed"


@pytest.mark.parametrize(
    "site_case",
    case_setup("DC", "DD", delete=("prd-toolkit/scripts/prd_help.py",)),
    indirect=True,
)
def test_help_run_failed(site_case):
    """@prd T-321.4"""
    before = _sites(site_case)
    r = site_case.run("python <tmp>/repo/scripts/site_docs.py --site <tmp>/site")
    after = _sites(site_case)
    check(r, exit=2, stdout="", stderr="site_docs: prd-toolkit/scripts/prd_help.py --json: exited 2\n")
    assert after == before, "a file under <tmp>/site or <tmp>/prdanvil_com changed"


@pytest.mark.parametrize(
    "site_case",
    case_setup(
        "DC",
        "DR",
        replace={"prd-toolkit/CHANGELOG.md": "# Changelog\n\nNo entries yet; - **0.1:** is not one.\n- **0.1:** nor this.\n"},
    ),
    indirect=True,
)
def test_changelog_with_no_version_entry(site_case):
    """@prd T-321.5"""
    before = _sites(site_case)
    r1 = site_case.run("python <tmp>/repo/scripts/site_docs.py --site <tmp>/site")
    r2 = site_case.run("python <tmp>/repo/scripts/site_docs.py --site <tmp>/site --check")
    after = _sites(site_case)
    for r in (r1, r2):
        check(r, exit=2, stdout="", stderr="site_docs: prd-toolkit/CHANGELOG.md: no version entry\n")
    assert after == before, "a file under <tmp>/site or <tmp>/prdanvil_com changed"
