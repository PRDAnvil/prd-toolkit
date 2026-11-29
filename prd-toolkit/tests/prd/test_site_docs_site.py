"""site-docs FR-313: finding the site checkout, the options and the script's uv header."""

from __future__ import annotations

import tomllib

import pytest

from site_docs_support import (  # noqa: F401  (site_case is a fixture)
    PAGES,
    REPO,
    WROTE,
    case_setup,
    check,
    is_regular_file,
    no_site_line,
    read_utf8,
    site_case,
    snapshot,
)


@pytest.mark.parametrize("site_case", case_setup("DC"), indirect=True)
def test_site_found_beside_the_repo_or_from_site_option(site_case):
    """@prd T-313.1"""
    tmp = site_case.tmp
    r1 = site_case.run("python <tmp>/repo/scripts/site_docs.py", cwd="<tmp>/repo/prd-toolkit")
    check(r1, exit=0, stdout_exact_lines=WROTE, stderr="")
    sibling = tmp / "prdanvil_com" / "docs-site/src/content/docs"
    for page in PAGES:
        assert is_regular_file(sibling / page), f"after run 1, {sibling / page} is not a regular file"

    r2 = site_case.run("python <tmp>/repo/scripts/site_docs.py --site site", cwd="<tmp>")
    check(r2, exit=0, stdout_exact_lines=WROTE, stderr="")
    for page in PAGES:
        assert is_regular_file(site_case.docs / page), f"after run 2, {site_case.docs / page} is not a regular file"


@pytest.mark.parametrize("site_case", case_setup("DS"), indirect=True)
def test_no_docs_folder_is_refused(site_case):
    """@prd T-313.2"""
    tmp = site_case.tmp
    before = snapshot(tmp)
    r1 = site_case.run("python <repo>/scripts/site_docs.py --site <tmp>/site")
    r2 = site_case.run("python <repo>/scripts/site_docs.py --site <tmp>/site --check")
    r3 = site_case.run("python <repo>/scripts/site_docs.py --site <tmp>/nowhere")
    after = snapshot(tmp)
    site_docs = tmp / "site" / "docs-site/src/content/docs"
    check(r1, exit=2, stdout="", stderr=no_site_line(site_docs))
    check(r2, exit=2, stdout="", stderr=no_site_line(site_docs))
    check(r3, exit=2, stdout="", stderr=no_site_line(tmp / "nowhere" / "docs-site/src/content/docs"))
    assert after == before, "a file under <tmp> changed"


@pytest.mark.parametrize("site_case", case_setup("D0"), indirect=True)
def test_help_and_usage_errors(site_case):
    """@prd T-313.3"""
    tmp = site_case.tmp
    before = snapshot(tmp)
    r1 = site_case.run("python <repo>/scripts/site_docs.py -h")
    r2 = site_case.run("python <repo>/scripts/site_docs.py --site <tmp>/site --bogus")
    r3 = site_case.run("python <repo>/scripts/site_docs.py --site <tmp>/site extra")
    after = snapshot(tmp)
    check(r1, exit=0, stdout_contains="usage: site_docs.py")
    for r in (r2, r3):
        check(
            r,
            exit=2,
            stdout="",
            stderr_first_line_starts="usage: site_docs.py",
            stderr_contains="site_docs.py: error: ",
        )
    assert after == before, "a file under <tmp> changed"


def test_uv_script_header_dependencies():
    """@prd T-313.4"""
    path = REPO / "scripts" / "site_docs.py"
    lines = read_utf8(path).splitlines()
    try:
        start = lines.index("# /// script")
    except ValueError:
        pytest.fail(f"{path}: no line that is `# /// script`")
    try:
        end = lines.index("# ///", start + 1)
    except ValueError:
        pytest.fail(f"{path}: no line `# ///` after `# /// script`")
    toml_lines = []
    for line in lines[start + 1 : end]:
        if line == "#":
            toml_lines.append("")
        elif line.startswith("# "):
            toml_lines.append(line[2:])
        else:
            pytest.fail(f"{path}: a header line that is neither `#` nor starts with `# `: {line!r}")
    try:
        header = tomllib.loads("\n".join(toml_lines))
    except tomllib.TOMLDecodeError as exc:
        pytest.fail(f"{path}: the header is not TOML: {exc}")
    assert header.get("dependencies") == ["pyyaml>=6.0", "sqlglot>=25", "openapi-spec-validator>=0.7"], header
