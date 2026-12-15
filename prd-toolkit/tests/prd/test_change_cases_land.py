"""Land a change: merge main and write its version (features/change.md FR-515; test-cases/change.yaml)."""
from __future__ import annotations

from change_support import (
    F2, FB, FH, FL, FM, FMO, FM_ROW, FN, FX, G0, GC, GF, LC, LO, LX, ROW_1_0_0_F2, append, case, changelog_body,
    exit_is, given, git_in_tmp, git_out, head_sha, no_file_changes, one_json_line, parents_of, prd_md_lines,
    run_case, snapshot, status_clean, stderr_is, stderr_single_line_starts, stdout_is,
)

__all__ = ["case"]

LAND = "python CHANGE land docs/prd/orders"
LAND_REFS = "Refs: none (no behaviour change)"


def fb_as(case, version: str) -> str:
    """<FB> with its first cell `version` in place of `(minor)`."""
    row = case.rows["FB"]
    assert row.startswith("| (minor) |"), row
    return f"| {version} |" + row[len("| (minor) |"):]


def no_conflict_markers(lines: list[str]) -> None:
    marked = [i + 1 for i, line in enumerate(lines) if line.startswith(("<<<<<<<", "=======", ">>>>>>>"))]
    assert marked == [], f"prd.md lines holding conflict markers: {marked}"


def subject(case) -> str:
    r = git_out(case, "log", "-1", "--format=%s")
    assert r.exit == 0, str(r)
    return r.stdout.rstrip("\n")


@given(G0, GF, F2, FB)
def test_t515_1_land_with_nothing_to_merge(case):
    """@prd T-515.1"""
    r = run_case(case, LAND)
    exit_is(r, 0)
    stderr_is(r, "")
    stdout_is(r, "landed CH-001 as 1.1.0\n")
    lines = prd_md_lines(case)
    assert lines[2] == "version: 1.1.0", lines[2]
    assert lines[94] == fb_as(case, "1.1.0"), lines[94]
    body = git_out(case, "log", "-1", "--format=%B")
    assert body.exit == 0, str(body)
    message = body.stdout.splitlines()
    while message and message[-1] == "":
        message.pop()
    assert message == ["docs(prd): land CH-001 as 1.1.0", "", LAND_REFS], message
    assert parents_of(case) == [case.shas["FB"]], "HEAD's only parent is not the commit FB made"
    status_clean(case)


@given(G0, GF, F2, FB, FM)
def test_t515_2_changelog_conflict_resolved(case):
    """@prd T-515.2"""
    r = run_case(case, LAND)
    exit_is(r, 0)
    stderr_is(r, "")
    stdout_is(r, "landed CH-001 as 1.2.0\n")
    lines = prd_md_lines(case)
    assert lines[2] == "version: 1.2.0", lines[2]
    assert changelog_body(lines) == [ROW_1_0_0_F2, FM_ROW, fb_as(case, "1.2.0")], changelog_body(lines)
    no_conflict_markers(lines)
    parents = parents_of(case)
    assert len(parents) == 2 and parents[1] == case.shas["FM"], f"HEAD's parents: {parents}"
    assert subject(case) == "docs(prd): land CH-001 as 1.2.0"
    status_clean(case)


_FETCH_OTHER = git_in_tmp(
    "in <tmp>: git config remote.origin.fetch +refs/heads/other:refs/remotes/origin/other",
    ["config", "remote.origin.fetch", "+refs/heads/other:refs/remotes/origin/other"])


@given(G0, GF, F2, LO, LC, FB, FMO, _FETCH_OTHER)
def test_t515_3_main_fetched_by_its_own_refspec(case):
    """@prd T-515.3"""
    r = run_case(case, LAND)
    exit_is(r, 0)
    stderr_is(r, "")
    stdout_is(r, "landed CH-001 as 1.2.0\n")
    remote_main = git_out(case, "rev-parse", "refs/remotes/origin/main")
    assert remote_main.exit == 0 and remote_main.stdout.strip() == case.shas["FM"], str(remote_main)
    parents = parents_of(case)
    assert len(parents) == 2 and parents[1] == case.shas["FM"], f"HEAD's parents: {parents}"
    local_main = git_out(case, "rev-parse", "refs/heads/main")
    assert local_main.exit == 0 and local_main.stdout.strip() == case.shas["F2"], str(local_main)
    assert prd_md_lines(case)[2] == "version: 1.2.0"
    fetch = git_out(case, "config", "--get-all", "remote.origin.fetch")
    assert fetch.exit == 0 and fetch.stdout.splitlines() == ["+refs/heads/other:refs/remotes/origin/other"], \
        str(fetch)


@given(G0, GF, F2, FM)
def test_t515_4_nothing_to_land(case):
    """@prd T-515.4"""
    before = snapshot(case.tmp)
    r = run_case(case, LAND)
    exit_is(r, 0)
    stderr_is(r, "")
    stdout_is(r, "land: nothing to land\n")
    no_file_changes(before, case)
    assert head_sha(case) == case.shas["F2"], "HEAD is not the commit F2 made"
    merge_head = git_out(case, "rev-parse", "-q", "--verify", "MERGE_HEAD")
    assert merge_head.exit == 1, f"git rev-parse -q --verify MERGE_HEAD\n{merge_head}"
    ancestor = git_out(case, "merge-base", "--is-ancestor", "main", "HEAD")
    assert ancestor.exit == 1, f"git merge-base --is-ancestor main HEAD\n{ancestor}"


@given(G0, GF, F2, FB, FL, FM)
def test_t515_5_landed_row_takes_back_its_level(case):
    """@prd T-515.5"""
    r = run_case(case, LAND)
    exit_is(r, 0)
    stderr_is(r, "")
    stdout_is(r, "landed CH-001 as 1.2.0\n")
    lines = prd_md_lines(case)
    assert lines[2] == "version: 1.2.0", lines[2]
    assert changelog_body(lines) == [ROW_1_0_0_F2, FM_ROW, fb_as(case, "1.2.0")], changelog_body(lines)
    assert subject(case) == "docs(prd): land CH-001 as 1.2.0"
    parents = parents_of(case)
    assert len(parents) == 2 and parents[1] == case.shas["FM"], f"HEAD's parents: {parents}"


@given(G0, GF, F2, FB, FX)
def test_t515_6_other_conflict_left_in_progress(case):
    """@prd T-515.6"""
    r1 = run_case(case, LAND)
    r2 = run_case(case, LAND)
    exit_is(r1, 1)
    stdout_is(r1, "")
    stderr_is(r1, "refused: the merge of main conflicts in docs/prd/orders/features/reports.md; finish the merge, "
                  "commit it and run land again\n")
    exit_is(r2, 1)
    stdout_is(r2, "")
    stderr_is(r2, "refused: a merge is in progress; finish it and commit it first\n")
    main_tip = git_out(case, "rev-parse", "refs/heads/main")
    merge_head = git_out(case, "rev-parse", "MERGE_HEAD")
    assert merge_head.exit == 0 and merge_head.stdout.strip() == main_tip.stdout.strip(), str(merge_head)
    unmerged = git_out(case, "diff", "--name-only", "--diff-filter=U")
    assert unmerged.exit == 0 and unmerged.stdout.splitlines() == ["docs/prd/orders/features/reports.md"], \
        str(unmerged)
    lines = prd_md_lines(case)
    assert lines[94] == case.rows["FB"] and lines[94].startswith("| (minor) |"), lines[94]
    assert head_sha(case) == case.shas["FX"], "HEAD is not the commit FX made on feat/ids"


@given(G0, FN)
def test_t515_7_format_1_refused(case):
    """@prd T-515.7"""
    before = snapshot(case.tmp)
    r = run_case(case, LAND)
    exit_is(r, 1)
    stdout_is(r, "")
    stderr_is(r, "refused: land needs a format-2 PRD; orders is format 1\n")
    no_file_changes(before, case)
    assert head_sha(case) == case.shas["G0"], "HEAD is not the commit G0 made"


_APPEND_X = append("features/import.md", "x", name="append the line `x` to features/import.md")
_CHECKOUT_IMPORT = git_in_tmp("in <tmp>: git checkout -- docs/prd/orders/features/import.md",
                              ["checkout", "--", "docs/prd/orders/features/import.md"])
_BACKUP_ONLY = git_in_tmp("in <tmp>: git remote remove origin; git remote add backup <tmp2>/backup.git",
                          ["remote", "remove", "origin"], ["remote", "add", "backup", "<tmp2>/backup.git"])


@given(G0, GF, F2, FB)
def test_t515_8_refusals_before_the_fetch(case):
    """@prd T-515.8"""
    case.steps(_APPEND_X)
    r1 = run_case(case, LAND)
    case.steps(_CHECKOUT_IMPORT, LX)
    r2 = run_case(case, LAND)
    case.steps(_BACKUP_ONLY)
    r3 = run_case(case, LAND)
    exit_is(r1, 1)
    stdout_is(r1, "")
    stderr_is(r1, "refused: the working tree has uncommitted changes; commit or set them aside first\n")
    exit_is(r2, 1)
    stdout_is(r2, "")
    stderr_single_line_starts(r2, "refused: cannot reach the remote origin: ")
    assert r2.err_lines[0].endswith("; retry when it is reachable"), str(r2)
    exit_is(r3, 1)
    stdout_is(r3, "")
    stderr_is(r3, "refused: no remote to land from: set branch.main.remote or add the remote origin\n")
    assert head_sha(case) == case.shas["FB"], "HEAD is not the commit FB made"
    assert prd_md_lines(case)[94] == case.rows["FB"], "prd.md line 95 is not <FB>"


_HAND_ROW = "| 1.0.1 | - | 2026-11-30 | a row written by hand; no dry run (wording only) | - |"
_APPEND_HAND_ROW = append("prd.md", _HAND_ROW, name=f"append to prd.md the row `{_HAND_ROW}`")


@given(G0, GF, F2, _APPEND_HAND_ROW, GC)
def test_t515_9_row_without_change_number(case):
    """@prd T-515.9"""
    before = snapshot(case.tmp)
    r = run_case(case, LAND)
    exit_is(r, 1)
    stdout_is(r, "")
    stderr_is(r, "refused: §14 row 2 is not main's and names no change number\n")
    no_file_changes(before, case)
    assert head_sha(case) == case.shas["GC"], "HEAD is not the commit the last GC made"


@given(G0, GF, FH, F2, FB, FM)
def test_t515_10_claude_md_block_rewritten(case):
    """@prd T-515.10"""
    r = run_case(case, LAND)
    exit_is(r, 0)
    stderr_is(r, "")
    stdout_is(r, "landed CH-001 as 1.2.0\n")
    shown = git_out(case, "show", "--name-only", "--format=", "HEAD")
    assert shown.exit == 0, str(shown)
    paths = [line for line in shown.stdout.splitlines() if line]
    assert sorted(paths) == ["CLAUDE.md", "docs/prd/orders/prd.md"], paths
    status_clean(case)
    claude = case.tmp / "CLAUDE.md"
    before = claude.read_bytes()
    block = case.run("python BLOCK docs/prd/orders")
    exit_is(block, 0)
    assert claude.read_bytes() == before, "prd_block.py changed CLAUDE.md after the run"
    assert "1.2.0" in before.decode("utf-8"), "CLAUDE.md does not hold the text 1.2.0"


@given(G0, GF, F2, FB)
def test_t515_11_land_json(case):
    """@prd T-515.11"""
    r = run_case(case, LAND + " --json")
    exit_is(r, 0)
    stderr_is(r, "")
    doc = one_json_line(r)
    assert list(doc) == ["interface", "kind", "landed", "commit"], list(doc)
    assert doc["interface"] == 1 and doc["kind"] == "change.land", doc
    assert isinstance(doc["landed"], list) and len(doc["landed"]) == 1, doc
    assert doc["landed"][0]["change"] == "CH-001" and doc["landed"][0]["version"] == "1.1.0", doc
    assert doc["commit"] == head_sha(case), doc
    assert prd_md_lines(case)[2] == "version: 1.1.0"


@given(G0, GF, F2, FB, FL)
def test_t515_12_second_land_commits_nothing(case):
    """@prd T-515.12"""
    before = snapshot(case.tmp)
    r = run_case(case, LAND + " --json")
    exit_is(r, 0)
    stderr_is(r, "")
    assert one_json_line(r) == {"interface": 1, "kind": "change.land",
                                "landed": [{"change": "CH-001", "version": "1.1.0"}], "commit": None}, str(r)
    no_file_changes(before, case)
    assert head_sha(case) == case.shas["FL"], "HEAD is not the commit FL made"
