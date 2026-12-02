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
