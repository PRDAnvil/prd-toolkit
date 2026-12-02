"""site-docs FR-314: writing each page, keeping the front matter the site gave it."""

from __future__ import annotations

import pytest

from site_docs_support import (  # noqa: F401  (site_case is a fixture)
    DOCS_REL,
    NOTICE,
    PAGES,
    WROTE,
    case_setup,
    check,
    first_lines,
    is_real_dir,
    is_regular_file,
    page_text,
    site_case,
    snapshot,
)


@pytest.mark.parametrize("site_case", case_setup("D0"), indirect=True)
def test_every_page_written_on_first_run(site_case):
    """@prd T-314.1"""
    r = site_case.run("python <repo>/scripts/site_docs.py --site <tmp>/site")
    check(r, exit=0, stdout_exact_lines=WROTE, stderr="")
    assert is_real_dir(site_case.docs / "reference"), "DOCS/reference is not a folder"
    for page in PAGES:
        assert is_regular_file(site_case.docs / page), f"{page} is not a regular file under DOCS"


@pytest.mark.parametrize(
    "site_case",
    case_setup(
        "D0",
        "DW",
        write={
            "reference/settings.md": "---\ntitle: Settings and environment\nsidebar:\n  order: 2\n---\nold body\n",
            "reference/internals.md": "old text, no front matter\n",
            "reference/findings.md": "---\ntitle: Never closed\nold body\n",
        },
    ),
    indirect=True,
)
def test_front_matter_kept_or_defaulted(site_case):
    """@prd T-314.2"""
    r = site_case.run("python <repo>/scripts/site_docs.py --site <tmp>/site")
    check(r, exit=0, stdout_exact_lines=WROTE)
    docs = site_case.docs
    assert first_lines(docs, "reference/settings.md", 8) == [
        "---",
        "title: Settings and environment",
        "sidebar:",
        "  order: 2",
        "---",
        "",
        NOTICE("docs/prd/prd-toolkit/contracts/config.yaml"),
        "",
    ]
    assert first_lines(docs, "reference/internals.md", 6) == [
        "---",
        "title: Internals",
        "---",
        "",
        NOTICE("prd-toolkit/references/help/commands.yaml"),
        "",
    ]
    assert first_lines(docs, "reference/findings.md", 6) == [
        "---",
        "title: Findings",
        "---",
        "",
        NOTICE("prd-toolkit/references/help/findings.yaml"),
        "",
    ]
    for page in ("reference/settings.md", "reference/internals.md", "reference/findings.md"):
        text = page_text(docs, page)
        assert "old body" not in text, f"{page} holds old body"
        assert "old text" not in text, f"{page} holds old text"


_INDEX = "---\ntitle: prd-toolkit\n---\n\nThe site's own page.\n"
_ASTRO = "export default {};\n"


@pytest.mark.parametrize(
    "site_case",
    case_setup("D0", "DW", write={"index.mdx": _INDEX, "../../../astro.config.mjs": _ASTRO}),
    indirect=True,
)
def test_other_files_left_and_second_run_quiet(site_case):
    """@prd T-314.3"""
    site = site_case.site
    index = site_case.docs / "index.mdx"
    astro = site / "docs-site" / "astro.config.mjs"
    after_dw = set(snapshot(site))

    r1 = site_case.run("python <repo>/scripts/site_docs.py --site <tmp>/site")
    check(r1, exit=0, stdout_exact_lines=WROTE)
    assert index.read_bytes() == _INDEX.encode("utf-8")
    assert astro.read_bytes() == _ASTRO.encode("utf-8")
    expected_paths = (
        after_dw
        | {f"{DOCS_REL}/reference", f"{DOCS_REL}/reference/commands"}
        | {f"{DOCS_REL}/{p}" for p in PAGES}
    )
    assert set(snapshot(site)) == expected_paths
    after_run_1 = snapshot(site, mtimes=True)

    r2 = site_case.run("python <repo>/scripts/site_docs.py --site <tmp>/site")
    check(r2, exit=0, stdout="", stderr="")
    assert snapshot(site, mtimes=True) == after_run_1, "run 2 changed a file under SITE"
    assert index.read_bytes() == _INDEX.encode("utf-8")
    assert astro.read_bytes() == _ASTRO.encode("utf-8")


@pytest.mark.parametrize("site_case", case_setup("D0"), indirect=True)
def test_same_bytes_from_any_directory(site_case):
    """@prd T-314.4"""
    tmp = site_case.tmp
    r1 = site_case.run("python <repo>/scripts/site_docs.py --site <tmp>/site")
    r2 = site_case.run("python <repo>/scripts/site_docs.py --site <tmp>/site2", cwd="<repo>")
    check(r1, exit=0, stdout_exact_lines=WROTE)
    check(r2, exit=0)
    docs2 = tmp / "site2" / DOCS_REL
    for page in PAGES:
        assert (site_case.docs / page).read_bytes() == (docs2 / page).read_bytes(), f"{page} differs between runs"
    commands_notice = NOTICE("prd-toolkit/references/help/commands.yaml")
    assert first_lines(site_case.docs, "reference/commands/index.md", 6) == [
        "---",
        "title: Commands",
        "---",
        "",
        commands_notice,
        "",
    ]
    assert first_lines(site_case.docs, "reference/commands/lint.md", 6) == [
        "---",
        "title: prd lint",
        "---",
        "",
        commands_notice,
        "",
    ]
    for page in PAGES:
        text = page_text(site_case.docs, page)
        assert "\r" not in text, f"{page} holds \\r"
        assert text.endswith("\n"), f"{page} does not end with \\n"
        assert not text.endswith("\n\n"), f"{page} ends with \\n\\n"
        assert str(tmp) not in text, f"{page} holds <tmp>"
