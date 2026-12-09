"""The publish requirements file lists the script's dependencies (FR-486).

A case that reads files (`input.read`) runs no command, has no setup and makes neither of the header's checks.
"""

import tomllib

from publish_support import SCRIPTS

EXPECTED = ["markdown-it-py>=3.0", "mermaidx==0.11.3", "openapi-spec-validator>=0.7", "pyyaml>=6.0", "sqlglot>=25"]


def _header_dependencies() -> list:
    """The `dependencies` list of the TOML between the first line `# /// script` of prd_publish.py and the first
    line `# ///` after it, each line's leading `# ` removed and a line `#` alone read as an empty line."""
    lines = (SCRIPTS / "prd_publish.py").read_bytes().decode("utf-8").splitlines()
    assert "# /// script" in lines, "prd_publish.py holds no line `# /// script`"
    start = lines.index("# /// script")
    assert "# ///" in lines[start + 1:], "prd_publish.py holds no line `# ///` after its first `# /// script`"
    end = lines.index("# ///", start + 1)
    body = []
    for n, line in enumerate(lines[start + 1:end], start=start + 2):
        if line == "#":
            body.append("")
        elif line.startswith("# "):
            body.append(line[2:])
        else:
            raise AssertionError(f"prd_publish.py line {n}, {line!r}, starts with neither `# ` nor is `#` alone")
    return tomllib.loads("\n".join(body))["dependencies"]


def test_publish_requirements_file():
    """@prd T-486.1"""
    lines = (SCRIPTS / "requirements-publish.txt").read_bytes().decode("utf-8").splitlines()
    sorted_dependencies = sorted(_header_dependencies())
    assert lines == EXPECTED, f"lines: {lines!r}"
    assert sorted_dependencies == EXPECTED, f"sorted_dependencies: {sorted_dependencies!r}"
