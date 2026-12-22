"""The change cases of a PRD that names its trunk (test-cases/change.yaml: FR-510, FR-511, FR-515 to FR-517).

Every input, expected value and step comes from docs/prd/prd-toolkit/test-cases/change.yaml and testing.md (the
change paragraph); the steps are those of change_support.py, the trunk steps FT, FD and LT included.
"""
from __future__ import annotations

import json
from pathlib import Path

from change_support import (
    FB,
    FD,
    FN,
    FT,
    F2,
    G0,
    GC,
    GF,
    LC,
    LL,
    LO,
    LR,
    LT,
    REPO,
    ROW_1_0_0_F2,
    append,
    assert_lines,
    case,  # noqa: F401  (the fixture `given` parametrizes)
    changelog_body,
    exit_is,
    git_in_tmp,
    git_out,
    given,
    head_sha,
    ledger_lines,
    line_gains,
    line_matches,
    no_file_changes,
    parents_of,
    prd_ids_absent,
    prd_md_lines,
    run_case,
    snapshot,
    status_clean,
    stderr_is,
    stdout_is,
    stdout_is_today,
)

SEED = ["FR-007 2026-12-01 seed"]  # the `ledger:` of T-510.10 and T-511.7
CLAIM = "python CHANGE ids claim docs/prd/orders FR"
LAND = "python CHANGE land docs/prd/orders"
CONFLICT_MARKERS = ("<<<<<<<", "=======", ">>>>>>>")

REMOTE_BACKUP = git_in_tmp("in <tmp>: git remote add backup <tmp2>/backup.git",
                           ["remote", "add", "backup", "<tmp2>/backup.git"])
MAIN_REMOTE_BACKUP = git_in_tmp("in <tmp>: git config branch.main.remote backup",
                                ["config", "branch.main.remote", "backup"])
HAND_ROW = append("prd.md", "| 1.0.1 | - | 2026-11-30 | a row written by hand; no dry run (wording only) | - |",
                  name="append to prd.md the row written by hand")


def _release() -> str:
    """<release>: the `version` of <repo>/prd-toolkit/.claude-plugin/plugin.json."""
    manifest = REPO / "prd-toolkit" / ".claude-plugin" / "plugin.json"
    return json.loads(manifest.read_text(encoding="utf-8"))["version"]


def _prints(c, *args: str, cwd: Path | None = None) -> list[str]:
    """The stdout lines of a test's own git command, which must exit 0."""
    r = git_out(c, *args, cwd=cwd)
    assert r.exit == 0, f"git {' '.join(args)}\n{r}"
    return r.lines


def _exits(c, code: int, *args: str, cwd: Path | None = None) -> None:
    r = git_out(c, *args, cwd=cwd)
    assert r.exit == code, f"git {' '.join(args)} exited {r.exit}, not {code}\n{r}"


@given(G0, GF, FT("dev"), LO, LR(SEED), LT(SEED))
def test_claim_goes_to_the_remote_of_the_trunk_the_prd_names(case):
    """@prd T-510.10"""
    c = case
    r = run_case(c, CLAIM)
    exit_is(r, 0)
    stderr_is(r, "")
    stdout_is(r, "FR-008\n")

    up, origin = c.tmp2 / "up.git", c.tmp2 / "origin.git"
    assert_lines(c, ledger_lines(up, "prd-ids", "orders.ids"), ["FR-007 2026-12-01 seed", "FR-008 <today> claim"])
    parents = _prints(c, "rev-list", "--parents", "-n", "1", "prd-ids", cwd=up)[0].split()[1:]
    assert parents == [c.shas["LT"]], f"the parents of up.git's prd-ids are {parents}, not <LT> {c.shas['LT']}"
    assert _prints(c, "rev-parse", "prd-ids", cwd=origin) == [c.shas["LR"]]
    assert _prints(c, "rev-parse", "refs/remotes/upstream/prd-ids") == _prints(c, "rev-parse", "prd-ids", cwd=up)


@given(G0, GF, FT("dev"), LL(SEED), REMOTE_BACKUP, MAIN_REMOTE_BACKUP)
def test_claim_refusal_names_the_remote_setting_of_the_trunk(case):
    """@prd T-511.7"""
    c = case
    r = run_case(c, CLAIM)
    exit_is(r, 1)
    stdout_is(r, "")
    stderr_is(r, "refused: no remote to claim on: set branch.dev.remote or add the remote origin\n")

    assert _prints(c, "rev-parse", "prd-ids") == [c.shas["LL"]]


@given(G0, GF, F2, FT("dev"), FD("dev"), FB, LO,
       git_in_tmp("in <tmp>: git push -q <tmp2>/origin.git main dev",
                  ["push", "-q", "<tmp2>/origin.git", "main", "dev"]),
       git_in_tmp("in <tmp>: git update-ref -d refs/remotes/origin/main",
                  ["update-ref", "-d", "refs/remotes/origin/main"]))
def test_land_merges_and_numbers_from_the_trunk_dev(case):
    """@prd T-515.16"""
    c = case
    # The setup's last step deleted the tracking ref a push to origin's path may have written, so the third
    # effect below shows that no landing fetched main.
    r1 = run_case(c, LAND)
    exit_is(r1, 0)
    stderr_is(r1, "")
    stdout_is(r1, "landed CH-001 as 1.1.0\n")
    run_1_commit = head_sha(c)
    assert run_1_commit != c.shas["FB"], "run_1 made no commit: HEAD is still the commit FB made"

    c.steps(
        git_in_tmp("in <tmp>: git push -q <tmp2>/origin.git HEAD:refs/heads/dev",
                   ["push", "-q", "<tmp2>/origin.git", "HEAD:refs/heads/dev"]),
        git_in_tmp("in <tmp>: git switch -q -c feat/two dev", ["switch", "-q", "-c", "feat/two", "dev"]),
        append("prd.md", "| (minor) | CH-002 | 2026-11-21 | Report the weekly total; pending | - |"),
        GC,
    )
    r2 = run_case(c, LAND)
    exit_is(r2, 0)
    stderr_is(r2, "")
    stdout_is(r2, "landed CH-002 as 1.2.0\n")

    lines = prd_md_lines(c)
    assert "version: 1.2.0" in lines, "prd.md holds no line `version: 1.2.0`"
    fb = c.rows["FB"]
    assert fb.startswith("| (minor) |"), f"<FB> is {fb!r}"
    assert changelog_body(lines) == [
        ROW_1_0_0_F2,
        "| 1.1.0 |" + fb[len("| (minor) |"):],
        "| 1.2.0 | CH-002 | 2026-11-21 | Report the weekly total; pending | - |",
    ], f"§14 body rows: {changelog_body(lines)!r}"
    marked = [line for line in lines if line.startswith(CONFLICT_MARKERS)]
    assert marked == [], f"prd.md holds conflict lines {marked!r}"

    parents = parents_of(c)
    assert len(parents) == 2 and parents[1] == run_1_commit, \
        f"HEAD's parents are {parents}; the second is not the commit run_1 made, {run_1_commit}"
    assert _prints(c, "rev-parse", "refs/remotes/origin/dev") == [run_1_commit]
    assert _prints(c, "log", "-1", "--format=%s") == ["docs(prd): land CH-002 as 1.2.0"]

    _exits(c, 1, "show-ref", "--verify", "--quiet", "refs/remotes/origin/main")
    assert _prints(c, "rev-parse", "main", cwd=c.tmp2 / "origin.git") == [c.shas["F2"]]

    status_clean(c)


@given(G0, GF, F2, FT("dev"), FB)
def test_land_refuses_a_named_trunk_that_is_missing(case):
    """@prd T-515.17"""
    c = case
    before = snapshot(c.tmp)
    r1 = run_case(c, LAND)
    exit_is(r1, 1)
    stdout_is(r1, "")
    stderr_is(r1, "refused: the trunk dev is not a local branch; create it or name another trunk\n")
    no_file_changes(before, c)
    assert head_sha(c) == c.shas["FB"]

    c.steps(LO, git_in_tmp("in <tmp>: git push -q <tmp2>/origin.git main",
                           ["push", "-q", "<tmp2>/origin.git", "main"]))
    before = snapshot(c.tmp)
    r2 = run_case(c, LAND)
    exit_is(r2, 1)
    stdout_is(r2, "")
    stderr_is(r2, "refused: the trunk dev is not a branch of origin; push it or name another trunk\n")
    no_file_changes(before, c)
    assert head_sha(c) == c.shas["FB"]

    _exits(c, 1, "rev-parse", "-q", "--verify", "MERGE_HEAD")


@given(G0, GF, F2, FT("dev"), FD("dev"), HAND_ROW, GC)
def test_land_refusal_of_a_row_with_no_change_number_names_the_trunk(case):
    """@prd T-515.18"""
    c = case
    before = snapshot(c.tmp)
    r = run_case(c, LAND)
    exit_is(r, 1)
    stdout_is(r, "")
    stderr_is(r, "refused: §14 row 2 is not dev's and names no change number\n")

    no_file_changes(before, c)
    assert head_sha(c) == c.shas["GC"]


@given(G0, GF, F2, FT("dev"), FB, REMOTE_BACKUP, MAIN_REMOTE_BACKUP)
def test_check_refusal_names_the_remote_setting_of_the_trunk_at_head(case):
    """@prd T-516.10"""
    c = case
    before = snapshot(c.tmp)
    r = run_case(c, "python CHANGE check docs/prd/orders main..feat/ids")
    exit_is(r, 1)
    stdout_is(r, "")
    stderr_is(r, "refused: no remote to check against: set branch.dev.remote or add the remote origin\n")

    no_file_changes(before, c)


@given(G0,
       git_in_tmp("in <tmp>: git branch -M shared", ["branch", "-M", "shared"]),
       git_in_tmp("in <tmp>: git switch -q -c topic", ["switch", "-q", "-c", "topic"]),
       append("features/import.md", "x", name="append the line `x` to features/import.md"),
       GC,
       git_in_tmp("in <tmp>: git switch -q shared", ["switch", "-q", "shared"]),
       git_in_tmp("in <tmp>: git switch -q -c feat/move", ["switch", "-q", "-c", "feat/move"]))
def test_migrate_with_trunk_writes_the_trunk_line_and_lands_against_it(case):
    """@prd T-517.6"""
    c = case
    release = _release()
    row = f"| (patch) | CH-001 | <today> | format: 2 (prd-toolkit {release}); pending | - |"

    r1 = run_case(c, "python CHANGE migrate docs/prd/orders --trunk shared")
    exit_is(r1, 0)
    stderr_is(r1, "migrate: topic changes docs/prd/orders; land it before the first format-2 change\n")
    stdout_is_today(c, r1, f"CH-001\n{row}\n")

    c.steps(GC)
    committed = c.shas["GC"]
    r2 = run_case(c, LAND)
    exit_is(r2, 0)
    stderr_is(r2, "")
    stdout_is(r2, "landed CH-001 as 1.0.1\n")

    lines = prd_md_lines(c)
    assert lines[2:5] == ["version: 1.0.1", "format: 2", "trunk: shared"], f"prd.md lines 3 to 5: {lines[2:5]!r}"
    assert lines[-2] == ROW_1_0_0_F2, f"prd.md's last line but one: {lines[-2]!r}"
    landed = f"| 1.0.1 | CH-001 | <today> | format: 2 (prd-toolkit {release}); pending | - |"
    assert line_matches(c, lines[-1], landed), \
        f"prd.md's last line: {lines[-1]!r}, not {landed!r} (<today> one of {sorted(c.dates)})"

    assert _prints(c, "log", "-1", "--format=%s") == ["docs(prd): land CH-001 as 1.0.1"]
    assert parents_of(c) == [committed], f"HEAD's parents are {parents_of(c)}, not the GC before run_2 alone"

    _exits(c, 1, "show-ref", "--verify", "--quiet", "refs/heads/main")
    assert _prints(c, "rev-parse", "refs/heads/shared") == [c.shas["G0"]]


@given(G0, GF)
def test_migrate_refuses_a_trunk_value_no_prd_can_name(case):
    """@prd T-517.7"""
    c = case
    before = snapshot(c.tmp)
    r1 = run_case(c, "python CHANGE migrate docs/prd/orders --trunk 'a b'")
    exit_is(r1, 2)
    stdout_is(r1, "")
    stderr_is(r1, "migrate: --trunk a b is not a branch a PRD can name as its trunk\n")
    no_file_changes(before, c)

    before = snapshot(c.tmp)
    r2 = run_case(c, "python CHANGE migrate docs/prd/orders --trunk prd-ids")
    exit_is(r2, 2)
    stdout_is(r2, "")
    stderr_is(r2, "migrate: --trunk prd-ids is not a branch a PRD can name as its trunk\n")
    no_file_changes(before, c)

    prd_ids_absent(c)


@given(G0, FN)
def test_migrate_refuses_a_trunk_that_is_missing(case):
    """@prd T-517.8"""
    c = case
    before = snapshot(c.tmp)
    r1 = run_case(c, "python CHANGE migrate docs/prd/orders --trunk nope")
    exit_is(r1, 1)
    stdout_is(r1, "")
    stderr_is(r1, "refused: the trunk nope is not a local branch; create it or name another trunk\n")
    no_file_changes(before, c)

    c.steps(LO, LC)
    before = snapshot(c.tmp)
    r2 = run_case(c, "python CHANGE migrate docs/prd/orders --trunk nope")
    exit_is(r2, 1)
    stdout_is(r2, "")
    stderr_is(r2, "refused: the trunk nope is not a branch of origin; push it or name another trunk\n")
    no_file_changes(before, c)

    c.steps(line_gains("prd.md", "version: 1.0.0", "trunk: gone"), GC)
    before = snapshot(c.tmp)
    r3 = run_case(c, "python CHANGE migrate docs/prd/orders")
    exit_is(r3, 1)
    stdout_is(r3, "")
    stderr_is(r3, "refused: the trunk gone is not a branch of origin; push it or name another trunk\n")
    no_file_changes(before, c)

    prd_ids_absent(c)
