"""The errors cases of FR-518: a resolution names its change number on a format-2 PRD.

Every value comes from docs/prd/prd-toolkit/test-cases/errors.yaml (T-518.1 to T-518.7) and the header of that file.
"""
from __future__ import annotations

from errors_support import (
    HELP, XM_LINES, errors_md, expect, given, replace_numbered, run, snapshot, steps, commit,
    scratch,  # noqa: F401  (the fixture `given` parametrizes)
)

USAGE = "prd_error: version must be X.Y.Z or CH-nnn; got '{}'\n"


def _xm_with_line_30(line: str) -> list[str]:
    lines = list(XM_LINES)
    lines[29] = line
    return lines


def _assert_errors_lines(tmp, expected: list[str]) -> None:
    actual = errors_md(tmp).read_text(encoding="utf-8").splitlines()
    assert actual == expected, f"errors.md:\n{actual}\nexpected:\n{expected}"


@given("N0", "XM", "XC")
def test_resolve_fix_with_tid_names_change_number(scratch):
    """@prd T-518.1"""
    r = run(scratch, "python ERROR resolve docs/prd/orders E-004 --t T-003.1 --version CH-001 --commit abcdef1")
    expect(r, 0, stdout="E-004 resolved environment\n", stderr="")
    _assert_errors_lines(scratch, _xm_with_line_30(
        "Resolution: T-003.1 [integration], PRD CH-001, fixed in abcdef1"))


@given("N0", "XM", "XC")
def test_resolve_run_with_no_tid_names_change_number(scratch):
    """@prd T-518.2"""
    r = run(scratch, "python ERROR resolve docs/prd/orders E-004 --run 20261111T090000Z-all --version CH-001")
    expect(r, 0, stdout="E-004 resolved environment\n", stderr="")
    _assert_errors_lines(scratch, _xm_with_line_30(
        "Resolution: -, PRD CH-001, run 20261111T090000Z-all"))


@given("N0", "XM", "XC")
def test_resolve_ci_run_names_change_number(scratch):
    """@prd T-518.3"""
    r = run(scratch,
            "python ERROR resolve docs/prd/orders E-004 --ci-run https://ci.example.com/runs/7 --version CH-001")
    expect(r, 0, stdout="E-004 resolved environment\n", stderr="")
    _assert_errors_lines(scratch, _xm_with_line_30(
        "Resolution: -, PRD CH-001, CI run https://ci.example.com/runs/7"))


@given("N0", "XM", "XC")
def test_resolve_bad_version_gets_format_2_usage_line(scratch):
    """@prd T-518.4"""
    runs = [
        ("python ERROR resolve docs/prd/orders E-004 --run 20261111T090000Z-all", ""),
        ("python ERROR resolve docs/prd/orders E-004 --run 20261111T090000Z-all --version 1.0", "1.0"),
        ("python ERROR resolve docs/prd/orders E-004 --t T-003.1 --version CH-01 --commit abcdef1", "CH-01"),
        ("python ERROR resolve docs/prd/orders E-004 --ci-run https://ci.example.com/runs/7 --version ch-001",
         "ch-001"),
    ]
    for n, (text, value) in enumerate(runs, start=1):
        before = snapshot(errors_md(scratch))
        r = run(scratch, text)
        expect(r, 2, stdout="", stderr=USAGE.format(value))
        assert snapshot(errors_md(scratch)) == before, f"run_{n} changed errors.md"


@given("X0", "NE1", "XC", "XK",
       steps(replace_numbered("errors.md", 8, "Resolution: -",
                              "Resolution: T-003.1 [integration], PRD CH-001, fixed in <start7>"),
             commit("resolve")))
def test_check_reads_change_number_in_changelog(scratch):
    """@prd T-518.5"""
    r = run(scratch, "python ERROR check docs/prd/orders start..HEAD")
    expect(r, 0, stdout="", stderr="")


@given("X0", "NE1", "XC", "XK",
       steps(replace_numbered("errors.md", 8, "Resolution: -",
                              "Resolution: T-003.1 [integration], PRD CH-002, fixed in <start7>"),
             commit("resolve")))
def test_check_finds_change_number_with_no_changelog_row(scratch):
    """@prd T-518.6"""
    r = run(scratch, "python ERROR check docs/prd/orders start..HEAD")
    expect(r, 1, stdout="errors.md: E-001: PRD CH-002 has no changelog row\n", stderr="")


@given()
def test_help_kind_e_names_change_number(scratch):
    """@prd T-518.7"""
    r = run(scratch, "python HELP --key kind.E".replace("HELP", str(HELP)))
    expect(r, 0, stderr="")
    out = r.out
    for text in ("format-2 PRD", "`CH-nnn`"):
        assert text in out, f"stdout holds no {text!r}:\n{out}"
