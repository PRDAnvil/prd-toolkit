"""site-docs FR-320: the What's new page copies the plugin changelog."""

from __future__ import annotations

import re

import pytest

from site_docs_support import (  # noqa: F401  (site_case is a fixture)
    NOTICE,
    REPO,
    body,
    case_setup,
    check,
    first_lines,
    read_utf8,
    render_copy,
    rewrite_links,
    site_case,
    split_lines,
)

_CHANGELOG = (
    "# Changelog\n\n\n"
    "- **0.9.0:** see [the plan](../docs/superpowers/plans/p.md) and [PRD format](references/prd-format.md#links-md).\n"
    "- **0.1.0:** first.\n\n"
)


@pytest.mark.parametrize(
    "site_case",
    case_setup("DC", "DR", replace={"prd-toolkit/CHANGELOG.md": _CHANGELOG}),
    indirect=True,
)
def test_whats_new_copies_the_changelog(site_case):
    """@prd T-320.1"""
    r = site_case.run("python <tmp>/repo/scripts/site_docs.py --site <tmp>/site")
    check(r, exit=0)
    assert body(site_case.docs, "whats-new.md").split("\n") == [
        "- **0.9.0:** see [the plan](https://github.com/PRDAnvil/prd-toolkit/blob/main/docs/superpowers/plans/p.md) "
        "and [PRD format](../reference/prd-format/#links-md).",
        "- **0.1.0:** first.",
    ]
    assert first_lines(site_case.docs, "whats-new.md", 6) == [
        "---",
        "title: What's new",
        "---",
        "",
        NOTICE("prd-toolkit/CHANGELOG.md"),
        "",
    ]


_VERSION_ENTRY = re.compile(r"^- \*\*[0-9]+\.[0-9]+\.[0-9]+:\*\*")


@pytest.mark.parametrize("site_case", case_setup("D0"), indirect=True)
def test_whats_new_is_the_rendering_of_the_real_changelog(site_case):
    """@prd T-320.2"""
    r = site_case.run("python <repo>/scripts/site_docs.py --site <tmp>/site")
    check(r, exit=0)
    source = read_utf8(REPO / "prd-toolkit" / "CHANGELOG.md")
    text = body(site_case.docs, "whats-new.md")
    assert text == render_copy(source, "prd-toolkit", from_whats_new=True)
    first = next((line for line in split_lines(source) if _VERSION_ENTRY.match(line)), None)
    if first is None:
        pytest.fail("prd-toolkit/CHANGELOG.md: no line matches the version entry pattern")
    assert rewrite_links(first, "prd-toolkit", from_whats_new=True) in text.split("\n")
