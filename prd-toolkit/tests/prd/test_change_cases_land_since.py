"""The change case of FR-515's Since writes (test-cases/change.yaml, AC-515.10): `prd change land` writes the
landed version into each `Status: live (since <CH-nnn>)` line and §11 Since cell that names the branch's own change
number, and leaves one that names another change's number as it is."""
from __future__ import annotations

from change_support import (
    F2, FB, G0, GC, GF, case, exit_is, given, git_in_tmp, git_out, line_becomes, named, run_case, status_clean,
    stderr_is, stdout_is, whole_line,
)

_ = case  # the `case` fixture, used by name

_FR007_ROW_CH = "| FR-007 | Refuse an unknown month | live | features/reports.md | CH-001 |"
_FR006_ROW_CH = "| FR-006 | Total the monthly report | live | features/reports.md | CH-002 |"

_ON_FEAT_IDS = git_in_tmp("on feat/ids", ["switch", "-q", "feat/ids"])
_REPORTS_18 = line_becomes("features/reports.md", 18, "Status: live (since 1.0.0)", "Status: live (since CH-001)",
                           name="features/reports.md line 18 becomes `Status: live (since CH-001)`")
_REPORTS_11 = line_becomes("features/reports.md", 11, "Status: live (since 1.0.0)", "Status: live (since CH-002)",
                           name="features/reports.md line 11 becomes `Status: live (since CH-002)`")
_PRD_FR007 = whole_line("prd.md", "| FR-007 | Refuse an unknown month | live | features/reports.md | 1.0.0 |",
                        _FR007_ROW_CH)
_PRD_FR006 = whole_line("prd.md", "| FR-006 | Total the monthly report | live | features/reports.md | 1.0.0 |",
                        _FR006_ROW_CH)


@named("on feat/ids: reports.md lines 18 and 11 name CH-001 and CH-002, and so do the FR-007 and FR-006 rows; GC")
def _SINCE_CH(c) -> None:
    _ON_FEAT_IDS(c)
    _REPORTS_18(c)
    _REPORTS_11(c)
    _PRD_FR007(c)
    _PRD_FR006(c)
    GC(c)


@given(G0, GF, F2, FB, _SINCE_CH)
def test_land_writes_the_own_change_version_into_its_since_lines_and_cells(case):
    """@prd T-515.15"""
    c = case
    reports = c.path("features/reports.md")
    before = reports.read_bytes().decode("utf-8").splitlines()

    r = run_case(c, "python CHANGE land docs/prd/orders")

    exit_is(r, 0)
    stderr_is(r, "")
    stdout_is(r, "landed CH-001 as 1.1.0\n")

    after = reports.read_bytes().decode("utf-8").splitlines()
    assert len(after) >= 18, f"features/reports.md has {len(after)} lines, no line 18"
    assert after[17] == "Status: live (since 1.1.0)", f"features/reports.md line 18 is {after[17]!r}"
    assert after[10] == "Status: live (since CH-002)", f"features/reports.md line 11 is {after[10]!r}"
    others_before = [line for i, line in enumerate(before) if i not in (10, 17)]
    others_after = [line for i, line in enumerate(after) if i not in (10, 17)]
    assert len(after) == len(before) and others_after == others_before, \
        f"features/reports.md's other lines changed\nbefore {before!r}\nafter {after!r}"

    prd = c.path("prd.md").read_bytes().decode("utf-8").splitlines()
    for line in ("| FR-007 | Refuse an unknown month | live | features/reports.md | 1.1.0 |", _FR006_ROW_CH):
        assert line in prd, f"prd.md holds no line {line!r}"

    shown = git_out(c, "show", "--name-only", "--format=", "HEAD")
    assert shown.exit == 0, str(shown)
    paths = [line for line in shown.stdout.splitlines() if line]
    assert sorted(paths) == ["docs/prd/orders/features/reports.md", "docs/prd/orders/prd.md"], \
        f"HEAD's paths {paths!r}"
    status_clean(c)
