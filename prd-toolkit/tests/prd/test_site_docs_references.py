"""site-docs FR-319: the PRD format and Contract types pages copy the two references, links rewritten."""

from __future__ import annotations

import pytest

from site_docs_support import (  # noqa: F401  (site_case is a fixture)
    REPO,
    body,
    case_setup,
    check,
    read_utf8,
    render_copy,
    site_case,
)


@pytest.mark.parametrize(
    "site_case",
    case_setup(
        "DC",
        "DR",
        replace={
            "prd-toolkit/references/prd-format.md": (
                "# PRD format reference\n\n\nFirst line, a <slot> kept as written.\n\n## Part\nText `<x>` stays.\n"
            ),
            "prd-toolkit/references/contract-types.md": "No heading here.\n# Not the first line\n",
        },
    ),
    indirect=True,
)
def test_references_copied_less_title_and_edge_empty_lines(site_case):
    """@prd T-319.1"""
    r = site_case.run("python <tmp>/repo/scripts/site_docs.py --site <tmp>/site")
    check(r, exit=0)
    assert body(site_case.docs, "reference/prd-format.md").split("\n") == [
        "First line, a <slot> kept as written.",
        "",
        "## Part",
        "Text `<x>` stays.",
    ]
    assert body(site_case.docs, "reference/contract-types.md").split("\n") == [
        "No heading here.",
        "# Not the first line",
    ]


_LINKS = (
    "# Contract types\n\nLinks:\n"
    "[a](prd-format.md#links-md) [b](../README.md) [c](https://x.example/y) [d](#local) [e](mailto:a@b.example)\n"
    "[f](sub/x.md#frag) [g](contract-types.md) [h](../../docs/prd/prd-toolkit/prd.md)\n"
)


@pytest.mark.parametrize(
    "site_case",
    case_setup("DC", "DR", replace={"prd-toolkit/references/contract-types.md": _LINKS}),
    indirect=True,
)
def test_reference_links_rewritten(site_case):
    """@prd T-319.2"""
    r = site_case.run("python <tmp>/repo/scripts/site_docs.py --site <tmp>/site")
    check(r, exit=0)
    assert body(site_case.docs, "reference/contract-types.md").split("\n") == [
        "Links:",
        "[a](../prd-format/#links-md) [b](https://github.com/PRDAnvil/prd-toolkit/blob/main/prd-toolkit/README.md) "
        "[c](https://x.example/y) [d](#local) [e](mailto:a@b.example)",
        "[f](https://github.com/PRDAnvil/prd-toolkit/blob/main/prd-toolkit/references/sub/x.md#frag) "
        "[g](../contract-types/) [h](https://github.com/PRDAnvil/prd-toolkit/blob/main/docs/prd/prd-toolkit/prd.md)",
    ]


@pytest.mark.parametrize("site_case", case_setup("D0"), indirect=True)
def test_references_are_the_rendering_of_the_real_sources(site_case):
    """@prd T-319.3"""
    r = site_case.run("python <repo>/scripts/site_docs.py --site <tmp>/site")
    check(r, exit=0)
    for page, source in (
        ("reference/prd-format.md", "prd-toolkit/references/prd-format.md"),
        ("reference/contract-types.md", "prd-toolkit/references/contract-types.md"),
    ):
        expected = render_copy(read_utf8(REPO / source), "prd-toolkit/references", from_whats_new=False)
        assert body(site_case.docs, page) == expected, page
