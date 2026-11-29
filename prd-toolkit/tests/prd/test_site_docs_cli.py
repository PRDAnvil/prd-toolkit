"""site-docs FR-316: the CLI reference page renders contracts/cli.yaml, one section per script."""

from __future__ import annotations

import pytest
import yaml

from site_docs_support import (  # noqa: F401  (site_case is a fixture)
    REPO,
    body,
    case_setup,
    check,
    cli_heading_lines,
    read_utf8,
    render_cli,
    site_case,
)

_CLI = REPO / "docs/prd/prd-toolkit/contracts/cli.yaml"


@pytest.mark.parametrize("site_case", case_setup("D0"), indirect=True)
def test_cli_page_headings_name_every_script(site_case):
    """@prd T-316.1"""
    r = site_case.run("python <repo>/scripts/site_docs.py --site <tmp>/site")
    check(r, exit=0)
    text = body(site_case.docs, "reference/cli.md")
    lines = text.split("\n")
    headings = [line for line in lines if line.startswith("## ") or line.startswith("### ")]
    contract = yaml.safe_load(read_utf8(_CLI))
    assert headings == cli_heading_lines(contract)
    assert "## site_docs" in lines


_TOOLS = (
    "tool_a:\n"
    '  invocation: "tool_a <file> [--x]"\n'
    "  arguments:\n"
    '    "<file>": "the input | a path, see `a<b>`"\n'
    '    0: "zero"\n'
    '  notes: ["one <item>", "two"]\n'
    '  summary: "prints <n> lines"\n'
    'tool_b: "a script with no parts <here>"\n'
)


@pytest.mark.parametrize(
    "site_case",
    case_setup("DC", "DR", replace={"docs/prd/prd-toolkit/contracts/cli.yaml": _TOOLS}),
    indirect=True,
)
def test_cli_page_renders_each_kind_of_value(site_case):
    """@prd T-316.2"""
    r = site_case.run("python <tmp>/repo/scripts/site_docs.py --site <tmp>/site")
    check(r, exit=0)
    assert body(site_case.docs, "reference/cli.md").split("\n") == [
        "## tool_a",
        "",
        "### invocation",
        "",
        "```text",
        "tool_a <file> [--x]",
        "```",
        "",
        "### arguments",
        "",
        "| Key | Value |",
        "|---|---|",
        "| `<file>` | the input \\| a path, see `a<b>` |",
        "| `0` | zero |",
        "",
        "### notes",
        "",
        "- one &lt;item>",
        "- two",
        "",
        "### summary",
        "",
        "prints &lt;n> lines",
        "",
        "## tool_b",
        "",
        "a script with no parts &lt;here>",
    ]


@pytest.mark.parametrize("site_case", case_setup("D0"), indirect=True)
def test_cli_page_is_the_rendering_of_the_contract(site_case):
    """@prd T-316.3"""
    r = site_case.run("python <repo>/scripts/site_docs.py --site <tmp>/site")
    check(r, exit=0)
    contract = yaml.safe_load(read_utf8(_CLI))
    assert body(site_case.docs, "reference/cli.md") == render_cli(contract)
