"""site-docs FR-318: the PRD fields and Findings pages render the help catalogue."""

from __future__ import annotations

import pytest

from site_docs_support import (  # noqa: F401  (site_case is a fixture)
    CLI_KEY,
    CLIFIX,
    RULES,
    body,
    body_lines,
    case_setup,
    check,
    cli_yaml,
    escaped_text_lines,
    help_catalogue,
    render_findings,
    site_case,
)


@pytest.mark.parametrize("site_case", case_setup("DC", "DH"), indirect=True)
def test_prd_fields_page(site_case):
    """@prd T-318.1"""
    r = site_case.run("python <tmp>/repo/scripts/site_docs.py --site <tmp>/site")
    check(r, exit=0)
    assert body(site_case.docs, "reference/prd-fields.md").split("\n") == [
        "## Acceptance criterion",
        "",
        "`block.ac`",
        "",
        "One testable statement of what the system does.",
        "",
        "Each criterion gets a test case.",
        "",
        "- `- AC-nnn.n <text>`, where nnn is the requirement's number.",
        "- The text starts with an EARS opener.",
        "",
        "Checked by: `ac-ears`, `platform-word`.",
        "",
        "See: Requirement blocks",
        "",
        "## Requirement",
        "",
        "`kind.FR`",
        "",
        "One thing the system does.",
        "",
        "A build is verified against it.",
        "",
        "## Assumption marker",
        "",
        "`marker.assumption`",
        "",
        "A guess the author made — written where it applies.",
        "",
        "An open assumption blocks approval.",
        "",
        "Checked by: `ac-ears`.",
    ]


# The three message lines AC-318.3 gives for test-refs under CLIFIX and the fixture's note (T-318.3 states them).
_TEST_REFS_MESSAGE_LINES = [
    "- `<T-id>: fixture '<name>' is not in the Fixtures table of testing.md` (test-cases/*.yaml)",
    "  Fix: Add a row for it to the Fixtures table.",
    "- ``<T-id>: target `op:<name>` is unknown``",
]


def _entry(lines: list[str], heading: str) -> list[str]:
    """A rule's entry: from its heading to the line before the next ## or ### line, less the separating empty
    line before that heading."""
    if lines.count(heading) != 1:
        pytest.fail(f"the body holds {lines.count(heading)} lines {heading!r}, not one")
    i = lines.index(heading)
    j = next((k for k in range(i + 1, len(lines)) if lines[k].startswith(("## ", "### "))), len(lines))
    entry = lines[i:j]
    if j < len(lines):
        if not entry or entry[-1] != "":
            pytest.fail(f"no empty line before {lines[j]!r}: {entry!r}")
        entry = entry[:-1]
    return entry


@pytest.mark.parametrize("site_case", case_setup("DC", "DH", "DR", replace={CLI_KEY: CLIFIX}), indirect=True)
def test_findings_page_groups_and_entries(site_case):
    """@prd T-318.2"""
    r = site_case.run("python <tmp>/repo/scripts/site_docs.py --site <tmp>/site")
    check(r, exit=0)
    lines = body_lines(site_case.docs, "reference/findings.md")
    catalogue = help_catalogue(site_case.tmp / "repo")
    rules = catalogue["rules"]

    others = [f"### {rule}" for rule in RULES if rule not in ("sections", "placeholder", "test-refs")]
    expected_headings = [
        "## Structure",
        "### sections",
        "### placeholder",
        "## Test cases",
        "### test-refs",
        "## Other",
        *others,
    ]
    assert [line for line in lines if line.startswith("## ") or line.startswith("### ")] == expected_headings

    for want in (
        "Why: A criterion that does not open as EARS cannot be read as one testable statement.",
        "Checks these fields: `block.ac`, `marker.assumption`.",
        "Checks these fields: `block.ac`.",
    ):
        assert want in lines, f"no line {want!r} in the body"

    start = lines.index("### test-refs")
    end = lines.index("## Other")
    assert lines[start:end] == [
        "### test-refs",
        "",
        "Severity: error",
        "",
        *escaped_text_lines(rules["test-refs"]["description"]),
        "",
        "Why: A test case is the tester's whole brief.",
        "",
        *_TEST_REFS_MESSAGE_LINES,
        "",
    ]

    assert _entry(lines, "### vague-word") == [
        "### vague-word",
        "",
        "Severity: error",
        "",
        *escaped_text_lines(rules["vague-word"]["description"]),
    ]


@pytest.mark.parametrize("site_case", case_setup("DC", "DH", "DR", replace={CLI_KEY: CLIFIX}), indirect=True)
def test_findings_page_message_lines(site_case):
    """@prd T-318.3"""
    r = site_case.run("python <tmp>/repo/scripts/site_docs.py --site <tmp>/site")
    check(r, exit=0)
    lines = body_lines(site_case.docs, "reference/findings.md")
    for want in (
        "- `missing section '<name>'` (prd.md)",
        "- `section '<name>' is out of order` (at the heading)",
        "- `placeholder '<text>' in prose; if this is literal text, put it in backticks` (warn)",
        "- `<T-id>: fixture '<name>' is not in the Fixtures table of testing.md` (test-cases/*.yaml)",
        "  Fix: Add a row for it to the Fixtures table.",
        "- ``<T-id>: target `op:<name>` is unknown``",
    ):
        assert want in lines, f"no line {want!r} in the body"
    fix = "  Fix: Add a row for it to the Fixtures table."
    message = "- `<T-id>: fixture '<name>' is not in the Fixtures table of testing.md` (test-cases/*.yaml)"
    fix_lines = [i for i, line in enumerate(lines) if line.startswith("  Fix: ")]
    assert len(fix_lines) == 1, f"lines that start with '  Fix: ': {[lines[i] for i in fix_lines]!r}"
    i = fix_lines[0]
    assert lines[i] == fix
    assert i > 0 and lines[i - 1] == message, f"the line before the Fix line is {lines[i - 1]!r}"


@pytest.mark.parametrize("site_case", case_setup("D0"), indirect=True)
def test_findings_page_is_the_rendering_of_the_catalogue(site_case):
    """@prd T-318.4"""
    r = site_case.run("python <repo>/scripts/site_docs.py --site <tmp>/site")
    check(r, exit=0)
    text = body(site_case.docs, "reference/findings.md")
    assert text == render_findings(help_catalogue(), cli_yaml())
    assert "### test-refs" in text.split("\n")
