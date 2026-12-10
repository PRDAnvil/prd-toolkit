"""site-docs FR-341: --check reports what the catalogue leaves undescribed."""

from __future__ import annotations

import pytest

from site_docs_support import (  # noqa: F401  (site_case is a fixture)
    CLI_KEY,
    CLIFIX,
    FWROTE,
    NOWHY,
    WROTE,
    KnownFailure,
    body_lines,
    case_setup,
    check,
    raise_if_check_stdout_holds,
    site_case,
    snapshot,
)

_CONFIG_KEY = "docs/prd/prd-toolkit/contracts/config.yaml"
_COMMANDS_KEY = "prd-toolkit/references/help/commands.yaml"
_FINDINGS_KEY = "prd-toolkit/references/help/findings.yaml"

_COMMANDS_341_1 = (
    "commands:\n"
    "  - {command: alpha, stage: inspect, what: Checks., when: Always., usage: prd alpha, covers: [tool_a.invocation, tool_b]}\n"
    "  - {command: gamma run, stage: review, what: Runs., covers: [tool_a.invocation, tool_x.y, tool_c.reads]}\n"
    "  - {command: inner, internal: true, what: Inside., covers: [tool_c], details: {reads: R, writes: W}}\n"
    "  - {command: deep part, internal: true, what: Deeper., covers: []}\n"
    "settings: {ALPHA: A, OLD: gone}\n"
)


@pytest.mark.parametrize(
    "site_case",
    case_setup(
        "DC",
        "DH",
        "DR",
        replace={
            CLI_KEY: CLIFIX,
            _CONFIG_KEY: "settings:\n  ALPHA: {type: string}\n  GAMMA: {type: string}\n",
            _COMMANDS_KEY: _COMMANDS_341_1,
        },
    ),
    indirect=True,
)
def test_coverage_findings_of_entries_sub_keys_rules_and_settings(site_case):
    """@prd T-341.1"""
    r1 = site_case.run("python <tmp>/repo/scripts/site_docs.py --site <tmp>/site")
    check(r1, exit=0, stderr="")
    before = snapshot(site_case.site)
    r2 = site_case.run("python <tmp>/repo/scripts/site_docs.py --site <tmp>/site --check")
    after = snapshot(site_case.site)
    check(
        r2,
        exit=1,
        stderr="",
        stdout_exact_lines=[
            "coverage: alpha: covers the whole of 'tool_b'; only an internal entry may",
            "coverage: alpha: tool_b.mode: no text",
            "coverage: alpha: tool_b.extra: no text",
            "coverage: gamma run: no when",
            "coverage: gamma run: no usage",
            "coverage: gamma run: stage 'review' is not one of the stages",
            "coverage: gamma run: no entry for 'gamma'",
            "coverage: gamma run: covers 'tool_x.y', which is not a key of cli.yaml",
            "coverage: gamma run: tool_c.reads: no text",
            "coverage: tool_a.invocation: covered by alpha and gamma run",
            "coverage: tool_a.arguments: covered by no entry",
            "coverage: tool_a.output: covered by no entry",
            "coverage: tool_a.exit_codes: covered by no entry",
            "coverage: tool_c.reads: covered by gamma run and inner",
            "coverage: prd_lint.structure_findings: covered by no entry",
            "coverage: prd_lint.testcases_findings: covered by no entry",
            *NOWHY,
            "coverage: setting GAMMA: no text",
            "coverage: setting OLD: not in contracts/config.yaml",
        ],
    )
    assert after == before, "run 2 changed a file under SITE"


_COVERAGE_FIXTURE_LINES = [
    "coverage: alpha: tool_a.arguments: no text for '--list'",
    "coverage: alpha: tool_a.output: no text for 'summary'",
    "coverage: alpha: tool_a.exit_codes: no text for '2'",
    "coverage: inner: tool_c.writes: no text",
    "coverage: tool_b.extra: covered by no entry",
    "coverage: prd_lint.structure_findings: covered by no entry",
    "coverage: prd_lint.testcases_findings: covered by no entry",
]


@pytest.mark.parametrize(
    "site_case",
    case_setup(
        "DC",
        "DH",
        "DR",
        replace={CLI_KEY: CLIFIX, _CONFIG_KEY: "settings:\n  ALPHA: {type: string}\n"},
    ),
    indirect=True,
)
def test_coverage_findings_of_the_fixture_catalogue(site_case):
    """@prd T-341.2"""
    r1 = site_case.run("python <tmp>/repo/scripts/site_docs.py --site <tmp>/site")
    check(r1, exit=0, stdout_exact_lines=FWROTE, stderr="")
    before = snapshot(site_case.site)
    r2 = site_case.run("python <tmp>/repo/scripts/site_docs.py --site <tmp>/site --check")
    after = snapshot(site_case.site)
    check(r2, exit=1, stderr="", stdout_exact_lines=[*_COVERAGE_FIXTURE_LINES, *NOWHY])
    assert after == before, "run 2 changed a file under SITE"


_FINDINGS_341_3 = (
    "ac-ears:\n"
    "  why: A criterion that does not open as EARS cannot be read as one testable statement.\n"
    "test-refs:\n"
    "  why: A test case is the tester's whole brief.\n"
    "  notes:\n"
    "    - message: \"<T-id>: fixture '<name>' is not in the Fixtures table of testing.md.\"\n"
    "      fix: Add a row for it to the Fixtures table.\n"
)


@pytest.mark.parametrize(
    "site_case",
    case_setup(
        "DC",
        "DH",
        "DR",
        replace={
            CLI_KEY: CLIFIX,
            _CONFIG_KEY: "settings:\n  ALPHA: {type: string}\n",
            _FINDINGS_KEY: _FINDINGS_341_3,
        },
    ),
    indirect=True,
)
def test_coverage_note_matching_no_message(site_case):
    """@prd T-341.3"""
    r1 = site_case.run("python <tmp>/repo/scripts/site_docs.py --site <tmp>/site")
    check(r1, exit=0, stderr="")
    fix_lines = [line for line in body_lines(site_case.docs, "reference/findings.md") if line.startswith("  Fix: ")]
    assert fix_lines == [], f"lines of the Findings body that start with '  Fix: ': {fix_lines!r}"
    before = snapshot(site_case.site)
    r2 = site_case.run("python <tmp>/repo/scripts/site_docs.py --site <tmp>/site --check")
    after = snapshot(site_case.site)
    check(
        r2,
        exit=1,
        stderr="",
        stdout_exact_lines=[
            *_COVERAGE_FIXTURE_LINES,
            *NOWHY,
            "coverage: rule test-refs: note '<T-id>: fixture '<name>' is not in the Fixtures table of testing.md.' "
            "matches none of its messages",
        ],
    )
    assert after == before, "run 2 changed a file under SITE"


# E-179's symptom (test-cases/site-docs.yaml, T-341.4): the --check run's stdout holds this line.
_E179_SYMPTOM_LINE = "coverage: lint: prd_lint.output: no text for 'skipped_pack'"


@pytest.mark.xfail(strict=True, raises=KnownFailure, reason="known-failing E-179")
@pytest.mark.parametrize("site_case", case_setup("D0"), indirect=True)
def test_repository_sources_give_no_coverage_finding(site_case):
    """@prd T-341.4 known-failing E-179"""
    r1 = site_case.run("python <repo>/scripts/site_docs.py --site <tmp>/site")
    before = snapshot(site_case.site)
    r2 = site_case.run("python <repo>/scripts/site_docs.py --site <tmp>/site --check")
    after = snapshot(site_case.site)
    # The symptom, on the --check run, right after it and before the assertions of every run and the effects.
    raise_if_check_stdout_holds([r1, r2], _E179_SYMPTOM_LINE, "E-179")
    check(r1, exit=0, stdout_exact_lines=WROTE, stderr="")
    check(r2, exit=0, stdout="", stderr="")
    assert after == before, "run 2 changed a file under SITE"
