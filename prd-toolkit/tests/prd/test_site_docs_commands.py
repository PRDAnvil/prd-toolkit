"""site-docs FR-338, FR-339 and FR-340: the Commands index, the command pages and the Internals page."""

from __future__ import annotations

import pytest

from site_docs_support import (  # noqa: F401  (site_case is a fixture)
    CLI_KEY,
    CLIFIX,
    CONTRACT_LINE,
    FWROTE,
    NOTICE,
    WROTE,
    body,
    body_lines,
    case_setup,
    check,
    cli_yaml,
    first_lines,
    folder_files,
    help_catalogue,
    is_regular_file,
    page_text,
    page_title_of_entry,
    render_command_page,
    site_case,
    top_level,
)

_COMMANDS_NOTICE = NOTICE("prd-toolkit/references/help/commands.yaml")


def _head(title: str) -> list[str]:
    return ["---", f"title: {title}", "---", "", _COMMANDS_NOTICE, ""]


@pytest.mark.parametrize("site_case", case_setup("DC", "DH", "DR", replace={CLI_KEY: CLIFIX}), indirect=True)
def test_index_lists_commands_by_stage(site_case):
    """@prd T-338.1"""
    r = site_case.run("python <tmp>/repo/scripts/site_docs.py --site <tmp>/site")
    check(r, exit=0, stdout_exact_lines=FWROTE)
    assert body_lines(site_case.docs, "reference/commands/index.md") == [
        "prd-toolkit defines no error codes: every command reports a failure as an exit code and a line on stderr, which its page lists.",
        "",
        "## Change",
        "",
        '- <span id="tool_b"></span>[`prd beta`](beta/): Changes a folder.',
        "",
        "## Inspect",
        "",
        '- <span id="tool_a"></span>[`prd alpha`](alpha/): Checks a folder.',
        "",
        "## Internals",
        "",
        '- <span id="tool_c"></span>[`inner`](../internals/): A piece nobody types.',
    ]
    assert first_lines(site_case.docs, "reference/commands/index.md", 6) == _head("Commands")


_COMMANDS_338_2 = (
    "commands:\n"
    "  - {command: alpha, stage: inspect, what: Checks., when: Always., usage: prd alpha, covers: [tool_a]}\n"
    '  - {command: outer, internal: true, what: "Outside <x>.", covers: [tool_c.reads]}\n'
    "  - {command: inner, internal: true, what: Inside., covers: [tool_c]}\n"
    "settings: {}\n"
)


@pytest.mark.parametrize(
    "site_case",
    case_setup(
        "DC",
        "DH",
        "DR",
        replace={CLI_KEY: CLIFIX, "prd-toolkit/references/help/commands.yaml": _COMMANDS_338_2},
    ),
    indirect=True,
)
def test_index_internals_and_anchor_lines(site_case):
    """@prd T-338.2"""
    r = site_case.run("python <tmp>/repo/scripts/site_docs.py --site <tmp>/site")
    check(r, exit=0)
    assert body_lines(site_case.docs, "reference/commands/index.md") == [
        "prd-toolkit defines no error codes: every command reports a failure as an exit code and a line on stderr, which its page lists.",
        "",
        "## Inspect",
        "",
        '- <span id="tool_a"></span>[`prd alpha`](alpha/): Checks.',
        "",
        "## Internals",
        "",
        '- <span id="tool_c"></span>[`outer`](../internals/): Outside &lt;x>.',
        "- [`inner`](../internals/): Inside.",
    ]


def _one_line_starts(lines: list[str], prefix: str) -> None:
    hits = [line for line in lines if line.startswith(prefix)]
    assert len(hits) == 1, f"{len(hits)} lines of the body start with {prefix!r}: {hits!r}"


@pytest.mark.parametrize("site_case", case_setup("D0"), indirect=True)
def test_index_anchors_of_the_shipped_catalogue(site_case):
    """@prd T-338.3"""
    r = site_case.run("python <repo>/scripts/site_docs.py --site <tmp>/site")
    check(r, exit=0)
    text = body(site_case.docs, "reference/commands/index.md")
    lines = text.split("\n")
    catalogue = help_catalogue()
    cli = cli_yaml()

    _one_line_starts(lines, '- <span id="prd_lint"></span>[`prd lint`](lint/): ')
    _one_line_starts(lines, '- <span id="prd_error"></span>[`prd error`](error/): ')
    _one_line_starts(lines, '- <span id="prd_change"></span><span id="prd_change_pack_lift"></span>[`prd change`](change/): ')
    _one_line_starts(lines, '- <span id="prd_dispatch"></span><span id="prd_launcher"></span>[`prd`](prd/): ')
    _one_line_starts(lines, '- <span id="prd_context_profile"></span><span id="prd_context"></span>[`prd context`](context/): ')
    _one_line_starts(lines, '- <span id="prd_git_hook"></span>[`git-hook`](../internals/): ')
    _one_line_starts(lines, "- [`launcher`](../internals/): ")

    for key, value in cli.items():
        subs = [str(k) for k in value] if isinstance(value, dict) else []
        covered = any(
            str(item) == key or (str(item).startswith(f"{key}.") and str(item)[len(key) + 1 :] in subs)
            for entry in catalogue["commands"]
            for item in entry.get("covers") or []
        )
        if covered:
            span = f'<span id="{key}"></span>'
            assert text.count(span) == 1, f"the body holds {span!r} {text.count(span)} times, not once"


@pytest.mark.parametrize("site_case", case_setup("DC", "DH", "DR", replace={CLI_KEY: CLIFIX}), indirect=True)
def test_command_page_with_groups_and_subcommand(site_case):
    """@prd T-339.1"""
    r = site_case.run("python <tmp>/repo/scripts/site_docs.py --site <tmp>/site")
    check(r, exit=0)
    assert body_lines(site_case.docs, "reference/commands/alpha.md") == [
        "Checks a folder.",
        "",
        "When: After every edit.",
        "",
        "```text",
        "prd alpha [--json] <folder> | prd alpha --list",
        "```",
        "",
        "## Arguments",
        "",
        "| Argument | What it does |",
        "|---|---|",
        "| `folder` | The folder to check. |",
        "| `--json` | Prints one JSON document — for a program. |",
        "",
        "## Exit codes",
        "",
        "| Code | What it means and what to do |",
        "|---|---|",
        "| `0` | Clean. |",
        "| `1` | At least one finding. Fix each one. |",
        "",
        "## Outputs",
        "",
        "| Output | What it is | Format |",
        "|---|---|---|",
        "| `finding` | One problem, as `<file>:<line>`, and what is wrong. | `stdout: <file>:<line>: <message> \\| warn: <message>` |",
        "",
        "## alpha run",
        "",
        "Runs the check once.",
        "",
        "When: Before a commit.",
        "",
        "```text",
        "prd alpha run <folder>",
        "```",
        "",
        "The exact formats are in [contracts/cli.yaml](https://github.com/PRDAnvil/prd-toolkit/blob/main/docs/prd/prd-toolkit/contracts/cli.yaml).",
    ]
    assert first_lines(site_case.docs, "reference/commands/alpha.md", 6) == _head("prd alpha")
    assert folder_files(site_case.docs / "reference/commands") == {"index.md", "alpha.md", "beta.md"}


@pytest.mark.parametrize("site_case", case_setup("DC", "DH", "DR", replace={CLI_KEY: CLIFIX}), indirect=True)
def test_command_page_with_details(site_case):
    """@prd T-339.2"""
    r = site_case.run("python <tmp>/repo/scripts/site_docs.py --site <tmp>/site")
    check(r, exit=0)
    assert body_lines(site_case.docs, "reference/commands/beta.md") == [
        "Changes a folder.",
        "",
        "When: To change it.",
        "",
        "```text",
        "prd beta <id>",
        "```",
        "",
        "## Details",
        "",
        "| Part | What it is |",
        "|---|---|",
        "| `mode` | How it runs, where &lt;x> is literal. |",
        "",
        "The exact formats are in [contracts/cli.yaml](https://github.com/PRDAnvil/prd-toolkit/blob/main/docs/prd/prd-toolkit/contracts/cli.yaml).",
    ]
    assert first_lines(site_case.docs, "reference/commands/beta.md", 6) == _head("prd beta")


@pytest.mark.parametrize("site_case", case_setup("D0"), indirect=True)
def test_command_pages_of_the_shipped_catalogue(site_case):
    """@prd T-339.3"""
    r = site_case.run("python <repo>/scripts/site_docs.py --site <tmp>/site")
    check(r, exit=0, stdout_exact_lines=WROTE)
    catalogue = help_catalogue()
    cli = cli_yaml()
    folder = site_case.docs / "reference/commands"
    expected_files = {"index.md"}
    for entry in top_level(catalogue):
        page = f"reference/commands/{entry['command']}.md"
        expected_files.add(f"{entry['command']}.md")
        assert is_regular_file(site_case.docs / page), f"{page} does not exist"
        second = page_text(site_case.docs, page).split("\n")[1:2]
        assert second == [f"title: {page_title_of_entry(entry)}"], f"{page}: second line {second!r}"
        assert body(site_case.docs, page) == render_command_page(catalogue, entry, cli), f"{page}: body differs"
    assert folder_files(folder) == expected_files
    assert "## error resolve" in body_lines(site_case.docs, "reference/commands/error.md")


@pytest.mark.parametrize("site_case", case_setup("DC", "DH", "DR", replace={CLI_KEY: CLIFIX}), indirect=True)
def test_internals_page(site_case):
    """@prd T-340.1"""
    r = site_case.run("python <tmp>/repo/scripts/site_docs.py --site <tmp>/site")
    check(r, exit=0)
    assert body_lines(site_case.docs, "reference/internals.md") == [
        "## inner",
        "",
        "A piece nobody types.",
        "",
        "### Details",
        "",
        "| Part | What it is |",
        "|---|---|",
        "| `reads` | What it reads. |",
        "",
        CONTRACT_LINE,
    ]
    assert first_lines(site_case.docs, "reference/internals.md", 6) == _head("Internals")
