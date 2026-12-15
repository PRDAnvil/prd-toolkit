"""Record a change on a format-2 PRD under a change number (features/change.md FR-514; test-cases/change.yaml)."""
from __future__ import annotations

from change_support import (
    F2, FB_ROW, G0, GA, GC, GF, GH, GR, GV, LL, LX, append, assert_lines, case, exit_is, given, git_out,
    head_sha, ledger_lines, line_matches, no_file_changes, prd_ids_absent, prd_md_lines, run_case, snapshot,
    stderr_is, stderr_single_line_starts, stdout_is, stdout_is_today, stdout_json_today, whole_line,
)

__all__ = ["case"]

RECORD = "python CHANGE record docs/prd/orders --base HEAD --bump minor --change 'Refuse an empty file'"
MAJOR_ROW = "| (major) | CH-001 | <today> | Refuse an empty file; pending | FR-008, AC-008.1, T-008.1 |"
CH007_ROW = "| 1.0.1 | CH-007 | 2026-11-30 | a wording fix; no dry run (wording only) | - |"
CH002_ROW = "| 1.0.1 | CH-002 | 2026-11-30 | a test added; no dry run (unit only) | FR-001, T-001.9 |"

_APPEND_CH007 = append("prd.md", CH007_ROW, name=f"append to prd.md the row `{CH007_ROW}`")
_APPEND_CH002 = append("prd.md", CH002_ROW, name=f"append to prd.md the row `{CH002_ROW}`")
_IN_REVIEW = whole_line("prd.md", "status: Approved", "status: In review")
_MORE = append("<tmp>/CLAUDE.md", "# more", name="append the line `# more` to <tmp>/CLAUDE.md")


@given(G0, GF, F2, GA)
def test_t514_1_record_claims_a_change_number(case):
    """@prd T-514.1"""
    r = run_case(case, RECORD)
    exit_is(r, 0)
    stderr_is(r, "")
    stdout_is_today(case, r, "CH-001\n" + FB_ROW + "\n")
    lines = prd_md_lines(case)
    assert lines[2] == "version: 1.0.0", lines[2]
    assert line_matches(case, lines[6], "updated: <today>"), lines[6]
    assert len(lines) == 95, f"prd.md has {len(lines)} lines, not 95"
    assert line_matches(case, lines[94], FB_ROW), lines[94]
    ledger = ledger_lines(case.tmp, "prd-ids", "orders.ids")
    assert ledger and line_matches(case, ledger[-1], "CH-001 <today> claim"), ledger
    staged = git_out(case, "diff", "--cached", "--quiet")
    assert staged.exit == 0, f"git diff --cached --quiet\n{staged}"
    assert head_sha(case) == case.shas["F2"], "HEAD is not the commit F2 made"


@given(G0, GF, F2, GA)
def test_t514_2_second_record_keeps_the_change_number(case):
    """@prd T-514.2"""
    r1 = run_case(case, RECORD)
    r2 = run_case(case, RECORD.replace("--bump minor", "--bump major"))
    exit_is(r1, 0)
    assert r1.lines and r1.lines[0] == "CH-001", str(r1)
    exit_is(r2, 0)
    stdout_is_today(case, r2, "CH-001\n" + MAJOR_ROW + "\n")
    lines = prd_md_lines(case)
    assert len(lines) == 95, f"prd.md has {len(lines)} lines, not 95"
    assert line_matches(case, lines[94], MAJOR_ROW), lines[94]
    others = [i + 1 for i, line in enumerate(lines) if line.startswith("| (") and i != 94]
    assert others == [], f"other lines starting `| (`: {others}"
    ledger = ledger_lines(case.tmp, "prd-ids", "orders.ids")
    assert sum(line.startswith("CH-001 ") for line in ledger) == 1, ledger
    assert not any(line.startswith("CH-002 ") for line in ledger), ledger


@given(G0, GF, F2, _APPEND_CH007, GC, LL(["FR-007 2026-12-01 seed", "CH-004 2026-12-01 seed"]), GA)
def test_t514_3_change_number_above_ledger_and_changelog(case):
    """@prd T-514.3"""
    r = run_case(case, RECORD)
    exit_is(r, 0)
    stderr_is(r, "")
    assert r.lines and r.lines[0] == "CH-008", str(r)
    lines = prd_md_lines(case)
    assert lines[94] == CH007_ROW, lines[94]
    assert len(lines) == 96, f"prd.md has {len(lines)} lines, not 96"
    assert line_matches(
        case, lines[95], "| (minor) | CH-008 | <today> | Refuse an empty file; pending | FR-008, AC-008.1, T-008.1 |"
    ), lines[95]
    assert_lines(case, ledger_lines(case.tmp, "prd-ids", "orders.ids"),
                 ["FR-007 2026-12-01 seed", "CH-004 2026-12-01 seed", "CH-008 <today> claim"])
    parents = git_out(case, "rev-list", "--parents", "-n", "1", "refs/heads/prd-ids")
    assert parents.exit == 0, str(parents)
    assert parents.stdout.split()[1:] == [case.shas["LL"]], f"the parents of prd-ids: {parents.stdout!r}"


@given(G0, GF, F2, _APPEND_CH002, GC)
def test_t514_4_ids_cell_read_by_header(case):
    """@prd T-514.4"""
    r = run_case(case, "python CHANGE ids next docs/prd/orders texts.t_001")
    exit_is(r, 0)
    stdout_is(r, "T-001.10\n")
    stderr_is(r, "prd_change: on a format-2 PRD ids next claims the ID; use ids claim\n")
    ledger = ledger_lines(case.tmp, "prd-ids", "orders.ids")
    assert ledger and line_matches(case, ledger[-1], "T-001.10 <today> claim"), ledger


@given(G0, GF, F2, GH, _IN_REVIEW, GA, GR, GV, _MORE)
def test_t514_5_approve_reads_the_change_cell_by_header(case):
    """@prd T-514.5"""
    before = snapshot(case.tmp)
    r = run_case(case, "python CHANGE approve docs/prd/orders --reply 'Approve' --dry-run DRY")
    exit_is(r, 1)
    stdout_is(r, "")
    stderr_is(r, "refused: CLAUDE.md has uncommitted changes; commit or set them aside first\n")
    no_file_changes(before, case)
    assert head_sha(case) == case.shas["GH"], "HEAD is not the commit GH made"


@given(G0, GF, GA)
def test_t514_6_no_change_no_column(case):
    """@prd T-514.6"""
    before = snapshot(case.tmp)
    r = run_case(case, RECORD)
    exit_is(r, 1)
    stdout_is(r, "")
    stderr_is(r, "refused: §14 of a format-2 PRD has no Change no. column\n")
    no_file_changes(before, case)
    prd_ids_absent(case)


@given(G0, GF, F2, GA, LX)
def test_t514_7_unreachable_remote_refuses_the_claim(case):
    """@prd T-514.7"""
    before = snapshot(case.tmp)
    r = run_case(case, RECORD)
    exit_is(r, 1)
    stdout_is(r, "")
    stderr_single_line_starts(r, "refused: cannot reach the remote origin: ")
    assert r.err_lines[0].endswith("; retry when it is reachable"), str(r)
    no_file_changes(before, case)
    prd_ids_absent(case)


@given(G0, GF, F2, GA)
def test_t514_8_record_json(case):
    """@prd T-514.8"""
    r = run_case(case, RECORD + " --json")
    exit_is(r, 0)
    stderr_is(r, "")
    stdout_json_today(case, r, {"interface": 1, "kind": "change.record", "version": "(minor)", "change": "CH-001",
                                "row": FB_ROW})
    assert prd_md_lines(case)[2] == "version: 1.0.0"
