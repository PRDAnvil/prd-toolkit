"""The ID ledger cases of the change area: `prd change ids claim` and `ids next` on a format-2 PRD (FR-509 to
FR-512, test-cases/change.yaml). Steps and helpers come from change_support.py (testing.md, the change paragraph)."""
from __future__ import annotations

from change_support import (
    G0, GC, GF, LC, LH, LL, LO, LR, LU, LW, LX, TEXTS, Case, StepError, _read, _write_lines, append, assert_lines,
    case, command, diff, exit_is, git_at, given, ledger_commit_appending, ledger_lines, line_matches, named,
    run_case, snapshot, stderr_first_line_starts, stderr_is, stderr_single_line_starts, stdout_is, stdout_json,
    write,
)

__all__ = ["case"]  # the fixture, imported so pytest finds it

L7 = ["FR-007 2026-12-01 seed"]
DEFAULT_IDENTITY = "prd-toolkit <prd-toolkit@invalid>|prd-toolkit <prd-toolkit@invalid>"
WHO = "--format=%an <%ae>|%cn <%ce>"
MAIN_ONLY = "+refs/heads/main:refs/remotes/origin/main"


def git_lines(cwd, *args) -> list[str]:
    r = git_at(cwd, *args)
    assert r.exit == 0, f"git {' '.join(args)} in {cwd}\n{r}"
    return r.stdout.splitlines()


def rev(cwd, ref: str) -> str:
    r = git_at(cwd, "rev-parse", ref)
    assert r.exit == 0, f"git rev-parse {ref} in {cwd}\n{r}"
    return r.stdout


def show_ref_exit(cwd, ref: str) -> int:
    return git_at(cwd, "show-ref", "--verify", "--quiet", ref).exit


def ok_run(r, stdout: str) -> None:
    exit_is(r, 0)
    stderr_is(r, "")
    stdout_is(r, stdout)


# -- FR-509 --

@given(G0, GF, LL(L7))
def test_claim_kinds_in_order_and_json(case: Case):
    """@prd T-509.1"""
    r1 = run_case(case, "python CHANGE ids claim docs/prd/orders FR UJ E")
    r2 = run_case(case, "python CHANGE ids claim docs/prd/orders FR --json")
    for r in (r1, r2):
        exit_is(r, 0)
        stderr_is(r, "")
    stdout_is(r1, "FR-008\nUJ-01\nE-001\n")
    stdout_json(r2, {"interface": 1, "kind": "change.ids", "claimed": ["FR-009"]})
    assert_lines(case, ledger_lines(case.tmp, "prd-ids", "orders.ids"), [
        "FR-007 2026-12-01 seed", "FR-008 <today> claim", "UJ-01 <today> claim",
        "E-001 <today> claim", "FR-009 <today> claim"])


@given(G0, GF, LL(["FR-007 2026-12-01 seed", "NFR-010 2026-12-02 claim", "T-005.4 2026-12-02 claim"]))
def test_claim_numbers_above_the_ledger(case: Case):
    """@prd T-509.2"""
    r = run_case(case, "python CHANGE ids claim docs/prd/orders FR NFR texts.t_005 texts.ac_005 texts.t_005")
    ok_run(r, "FR-011\nNFR-012\nT-005.5\nAC-005.2\nT-005.6\n")


@given(G0, GF, LL(["FR-003 2026-12-01 seed", "T-005.1 2026-12-01 seed"]))
def test_claim_numbers_above_the_working_tree(case: Case):
    """@prd T-509.3"""
    r = run_case(case, "python CHANGE ids claim docs/prd/orders NFR texts.t_005")
    ok_run(r, "NFR-008\nT-005.3\n")


_E004 = write("errors.md", "# Error ledger", "", "### E-004 The importer stops", "Detected: 2026-12-01, a run",
              "Classification: unclassified", "Diagnosis: -", "Resolution: -", "Recurrence of: -",
              name="write errors.md (E-004)")
_A03 = append("features/import.md", TEXTS["assumption_a03"], name="append texts.assumption_a03")
_CS002 = write("changes/CS-002.md", "# CS-002 Two repositories", name="write changes/CS-002.md")


@given(G0, GF, LL(L7), _E004, _A03, _CS002)
def test_claim_counts_the_uncommitted_working_tree(case: Case):
    """@prd T-509.4"""
    r = run_case(case, "python CHANGE ids claim docs/prd/orders E A CS texts.ac_001 texts.t_005")
    ok_run(r, "E-005\nA-04\nCS-003\nAC-001.2\nT-005.3\n")


@given(G0, GF, LL(L7, files={"orders.ids": L7, "billing.ids": ["FR-001 2026-12-01 seed"]},
                  label_text="LL+billing"))
def test_claim_commit_message_and_neutral_identity(case: Case):
    """@prd T-509.5"""
    r = run_case(case, "python CHANGE ids claim docs/prd/orders FR NFR")
    ok_run(r, "FR-008\nNFR-009\n")
    assert_lines(case, ledger_lines(case.tmp, "prd-ids", "orders.ids"), [
        "FR-007 2026-12-01 seed", "FR-008 <today> claim", "NFR-009 <today> claim"])
    assert ledger_lines(case.tmp, "prd-ids", "billing.ids") == ["FR-001 2026-12-01 seed"]
    names = git_lines(case.tmp, "ls-tree", "--name-only", "prd-ids")
    assert sorted(names) == sorted(["README.md", "billing.ids", "orders.ids"]), names
    parents = git_at(case.tmp, "log", "-1", "--format=%P", "prd-ids")
    assert parents.exit == 0 and parents.stdout == case.shas["LL"] + "\n", str(parents)
    body = git_lines(case.tmp, "log", "-1", "--format=%B", "prd-ids")
    assert body and body[0] == "ids: claim FR-008, NFR-009 [skip ci]", body
    who = git_lines(case.tmp, "log", "-1", WHO, "prd-ids")
    assert who == [DEFAULT_IDENTITY], who


@given(G0, GF, LL(L7), command("git switch -q --detach", name="git switch -q --detach"))
def test_claim_detached_head_and_no_title_option(case: Case):
    """@prd T-509.6"""
    r1 = run_case(case, "python CHANGE ids claim docs/prd/orders FR")
    r2 = run_case(case, "python CHANGE ids claim docs/prd/orders FR --title 'A note'")
    exit_is(r1, 0)
    stdout_is(r1, "FR-008\n")
    stderr_is(r1, "")
    exit_is(r2, 2)
    stdout_is(r2, "")
    stderr_first_line_starts(r2, "usage: prd_change.py")
    assert_lines(case, ledger_lines(case.tmp, "prd-ids", "orders.ids"),
                 ["FR-007 2026-12-01 seed", "FR-008 <today> claim"])


@named("write notes.txt and stage it")
def _staged_notes(c: Case) -> None:
    write("<tmp>/notes.txt", "n", name="write notes.txt")(c)
    command("git add notes.txt", name="git add notes.txt")(c)


@given(G0, GF, LL(L7), _staged_notes)
def test_claim_leaves_tree_index_and_head(case: Case):
    """@prd T-509.7"""
    def state():
        return [git_at(case.tmp, *args).out for args in
                (("status", "--porcelain"), ("rev-parse", "HEAD"), ("symbolic-ref", "HEAD"))]
    before_files = snapshot(case.tmp)
    before = state()
    r = run_case(case, "python CHANGE ids claim docs/prd/orders FR")
    ok_run(r, "FR-008\n")
    assert diff(before_files, snapshot(case.tmp)) == []
    after = state()
    assert after == before, (before, after)
    assert after[2] == b"refs/heads/feat/ids\n", after[2]


@given(G0, GF, LL(L7))
def test_claim_refuses_a_bad_kind_and_claims_none(case: Case):
    """@prd T-509.8"""
    before = snapshot(case.tmp)
    runs = [run_case(case, text) for text in (
        "python CHANGE ids claim docs/prd/orders FR Q",
        "python CHANGE ids claim docs/prd/orders FR texts.ac_099",
        "python CHANGE ids claim docs/prd/orders texts.t_099 FR")]
    for r in runs:
        exit_is(r, 1)
        stdout_is(r, "")
    stderr_is(runs[0], "refused: unknown kind Q; use FR, NFR, UJ, S, P, A, CS, E, AC-<nnn> or T-<nnn>\n")
    stderr_is(runs[1], "refused: no block FR-099 or NFR-099\n")
    stderr_is(runs[2], "refused: no block FR-099 or NFR-099\n")
    assert rev(case.tmp, "prd-ids") == case.shas["LL"] + "\n"
    assert diff(before, snapshot(case.tmp)) == []


@given(G0)
def test_claim_refuses_a_format_1_prd(case: Case):
    """@prd T-509.9"""
    before = snapshot(case.tmp)
    r = run_case(case, "python CHANGE ids claim docs/prd/orders FR")
    exit_is(r, 1)
    stdout_is(r, "")
    stderr_is(r, "refused: ids claim needs a format-2 PRD; orders is format 1\n")
    assert diff(before, snapshot(case.tmp)) == []
    assert show_ref_exit(case.tmp, "refs/heads/prd-ids") == 1


@given(G0, GF, LL(L7))
def test_ids_next_claims_on_a_format_2_prd(case: Case):
    """@prd T-509.10"""
    r1 = run_case(case, "python CHANGE ids next docs/prd/orders FR")
    r2 = run_case(case, "python CHANGE ids next docs/prd/orders UJ --json")
    for r in (r1, r2):
        exit_is(r, 0)
        stderr_is(r, "prd_change: on a format-2 PRD ids next claims the ID; use ids claim\n")
    stdout_is(r1, "FR-008\n")
    stdout_json(r2, {"interface": 1, "kind": "change.ids", "next": "UJ-01"})
    lines = ledger_lines(case.tmp, "prd-ids", "orders.ids")
    assert_lines(case, lines[-2:], ["FR-008 <today> claim", "UJ-01 <today> claim"])


@given(G0, GF, LL(L7))
def test_claim_takes_the_repository_identity_on_request(case: Case):
    """@prd T-509.11"""
    r1 = run_case(case, "python CHANGE ids claim docs/prd/orders FR", env={"PRD_IDS_IDENTITY": "repository"})
    ok_run(r1, "FR-008\n")
    who1 = git_lines(case.tmp, "log", "-1", WHO, "prd-ids")
    assert who1 == ["Sample <sample@example.com>|Sample <sample@example.com>"], who1
    r2 = run_case(case, "python CHANGE ids claim docs/prd/orders FR", env={"PRD_IDS_IDENTITY": "Repository"})
    ok_run(r2, "FR-009\n")
    who2 = git_lines(case.tmp, "log", "-1", WHO, "prd-ids")
    assert who2 == [DEFAULT_IDENTITY], who2
    lines = ledger_lines(case.tmp, "prd-ids", "orders.ids")
    assert_lines(case, lines[-2:], ["FR-008 <today> claim", "FR-009 <today> claim"])


@named("prd.md `version: 1.0.0` becomes `version: 1.0.0` and `format: 4`; GC")
def _format4(c: Case) -> None:
    path = c.path("prd.md")
    lines = _read(path)
    hits = [i for i, line in enumerate(lines) if line == "version: 1.0.0"]
    if len(hits) != 1:
        raise StepError(f"format 4: prd.md holds {len(hits)} lines `version: 1.0.0`, not 1")
    lines.insert(hits[0] + 1, "format: 4")
    _write_lines(path, lines)
    GC(c)


@given(G0, _format4)
def test_claim_and_next_refuse_a_newer_format(case: Case):
    """@prd T-509.12"""
    before = snapshot(case.tmp)
    r1 = run_case(case, "python CHANGE ids claim docs/prd/orders FR")
    r2 = run_case(case, "python CHANGE ids next docs/prd/orders FR")
    for r in (r1, r2):
        exit_is(r, 1)
        stdout_is(r, "")
    stderr_is(r1, "refused: ids claim needs a format-2 PRD; orders is format 4\n")
    stderr_is(r2, "refused: ids next reads formats 1, 2 and 3; orders is format 4\n")
    assert diff(before, snapshot(case.tmp)) == []
    assert show_ref_exit(case.tmp, "refs/heads/prd-ids") == 1


# -- FR-510 --

@given(G0, GF, LO, LR(L7))
def test_claim_on_origin(case: Case):
    """@prd T-510.1"""
    r = run_case(case, "python CHANGE ids claim docs/prd/orders FR")
    ok_run(r, "FR-008\n")
    origin = case.tmp2 / "origin.git"
    assert_lines(case, ledger_lines(origin, "prd-ids", "orders.ids"),
                 ["FR-007 2026-12-01 seed", "FR-008 <today> claim"])
    assert git_lines(origin, "log", "-1", "--format=%P", "prd-ids") == [case.shas["LR"]]
    assert rev(case.tmp, "refs/remotes/origin/prd-ids") == rev(origin, "prd-ids")
    assert show_ref_exit(case.tmp, "refs/heads/prd-ids") == 1


@given(G0, GF, LO, LU(L7))
def test_claim_on_branch_main_remote(case: Case):
    """@prd T-510.2"""
    r = run_case(case, "python CHANGE ids claim docs/prd/orders FR")
    ok_run(r, "FR-008\n")
    up = case.tmp2 / "up.git"
    lines = ledger_lines(up, "prd-ids", "orders.ids")
    assert lines and line_matches(case, lines[-1], "FR-008 <today> claim"), lines
    assert show_ref_exit(case.tmp2 / "origin.git", "refs/heads/prd-ids") == 1
    assert rev(case.tmp, "refs/remotes/upstream/prd-ids") == rev(up, "prd-ids")


@given(G0, GF, LO, LR(L7), LW(1))
def test_claim_retries_a_lost_push(case: Case):
    """@prd T-510.3"""
    r = run_case(case, "python CHANGE ids claim docs/prd/orders FR")
    ok_run(r, "FR-021\n")
    assert_lines(case, ledger_lines(case.tmp2 / "origin.git", "prd-ids", "orders.ids"),
                 ["FR-007 2026-12-01 seed", "FR-020 2026-12-01 claim", "FR-021 <today> claim"])


@named("git worktree add -q -b wt <tmp2>/wt")
def _worktree(c: Case) -> None:
    r = git_at(c.tmp, "worktree", "add", "-q", "-b", "wt", str(c.tmp2 / "wt"))
    c._note_date()
    if r.exit != 0:
        raise StepError(f"git worktree add exited {r.exit}: {r.stderr.strip()}")


@given(G0, GF, LL(L7), _worktree)
def test_claim_from_two_worktrees(case: Case):
    """@prd T-510.4"""
    r1 = run_case(case, "python CHANGE ids claim docs/prd/orders FR")
    r2 = run_case(case, "python CHANGE ids claim docs/prd/orders FR", cwd=case.tmp2 / "wt")
    for r in (r1, r2):
        exit_is(r, 0)
        stderr_is(r, "")
    stdout_is(r1, "FR-008\n")
    stdout_is(r2, "FR-009\n")
    assert_lines(case, ledger_lines(case.tmp, "prd-ids", "orders.ids"),
                 ["FR-007 2026-12-01 seed", "FR-008 <today> claim", "FR-009 <today> claim"])


@given(G0, GF, LL(L7), LW(1))
def test_claim_retries_a_lost_update_ref(case: Case):
    """@prd T-510.5"""
    r = run_case(case, "python CHANGE ids claim docs/prd/orders FR")
    ok_run(r, "FR-021\n")
    assert_lines(case, ledger_lines(case.tmp, "prd-ids", "orders.ids"),
                 ["FR-007 2026-12-01 seed", "FR-020 2026-12-01 claim", "FR-021 <today> claim"])


@given(G0, GF, LL(["FR-007 2026-12-01 seed", "FR-008 2026-12-02 claim"]), LO)
def test_claim_pushes_the_local_ledger_first(case: Case):
    """@prd T-510.6"""
    r = run_case(case, "python CHANGE ids claim docs/prd/orders FR")
    ok_run(r, "FR-009\n")
    origin = case.tmp2 / "origin.git"
    assert_lines(case, ledger_lines(origin, "prd-ids", "orders.ids"),
                 ["FR-007 2026-12-01 seed", "FR-008 2026-12-02 claim", "FR-009 <today> claim"])
    assert git_at(origin, "merge-base", "--is-ancestor", case.shas["LL"], "prd-ids").exit == 0
    assert rev(case.tmp, "prd-ids") == case.shas["LL"] + "\n"


@named("push <LL> to origin; local prd-ids to <L2>")
def _local_ahead(c: Case) -> None:
    ll = c.shas["LL"]
    r = git_at(c.tmp, "push", "-q", str(c.tmp2 / "origin.git"), f"{ll}:refs/heads/prd-ids")
    c._note_date()
    if r.exit != 0:
        raise StepError(f"git push <LL> exited {r.exit}: {r.stderr.strip()}")
    l2 = ledger_commit_appending(c, "L2", ll, "orders.ids", "FR-008 2026-12-02 claim", "local")
    r = git_at(c.tmp, "update-ref", "refs/heads/prd-ids", l2)
    if r.exit != 0:
        raise StepError(f"git update-ref <L2> exited {r.exit}: {r.stderr.strip()}")
    c.shas["L2"] = l2


@given(G0, GF, LL(L7), LO, _local_ahead)
def test_claim_joins_a_local_ledger_ahead_then_behind(case: Case):
    """@prd T-510.7"""
    r1 = run_case(case, "python CHANGE ids claim docs/prd/orders FR")
    r2 = run_case(case, "python CHANGE ids claim docs/prd/orders FR")
    for r in (r1, r2):
        exit_is(r, 0)
        stderr_is(r, "")
    stdout_is(r1, "FR-009\n")
    stdout_is(r2, "FR-010\n")
    assert_lines(case, ledger_lines(case.tmp2 / "origin.git", "prd-ids", "orders.ids"), [
        "FR-007 2026-12-01 seed", "FR-008 2026-12-02 claim", "FR-009 <today> claim", "FR-010 <today> claim"])
    assert rev(case.tmp, "prd-ids") == case.shas["L2"] + "\n"


@given(G0, GF, LL(L7), LO, LR(L7))
def test_claim_refuses_unrelated_ledgers(case: Case):
    """@prd T-510.8"""
    before = snapshot(case.tmp)
    r = run_case(case, "python CHANGE ids claim docs/prd/orders FR")
    exit_is(r, 1)
    stdout_is(r, "")
    ll, lr = case.shas["LL"], case.shas["LR"]
    stderr_is(r, f"refused: the local prd-ids {ll[:7]} and origin/prd-ids {lr[:7]} are unrelated ledgers; "
                 f"join them by hand\n")
    assert rev(case.tmp, "prd-ids") == ll + "\n"
    assert rev(case.tmp2 / "origin.git", "prd-ids") == lr + "\n"
    assert diff(before, snapshot(case.tmp)) == []


_MAIN_ONLY_FETCH = command(f"git config remote.origin.fetch {MAIN_ONLY}",
                           name=f"git config remote.origin.fetch {MAIN_ONLY}")


@given(G0, GF, LO, LR(["FR-007 2026-12-01 seed", "FR-020 2026-12-02 claim"]), _MAIN_ONLY_FETCH)
def test_claim_fetches_the_ledger_past_a_single_branch_refspec(case: Case):
    """@prd T-510.9"""
    r = run_case(case, "python CHANGE ids claim docs/prd/orders FR")
    ok_run(r, "FR-021\n")
    lines = ledger_lines(case.tmp2 / "origin.git", "prd-ids", "orders.ids")
    assert lines and line_matches(case, lines[-1], "FR-021 <today> claim"), lines
    assert git_lines(case.tmp, "config", "--get-all", "remote.origin.fetch") == [MAIN_ONLY]


# -- FR-511 --

@named("git remote add backup <tmp2>/backup.git")
def _backup(c: Case) -> None:
    r = git_at(c.tmp, "remote", "add", "backup", str(c.tmp2 / "backup.git"))
    c._note_date()
    if r.exit != 0:
        raise StepError(f"git remote add backup exited {r.exit}: {r.stderr.strip()}")


@given(G0, GF, LL(L7), _backup)
def test_claim_refuses_with_no_remote_to_claim_on(case: Case):
    """@prd T-511.1"""
    r = run_case(case, "python CHANGE ids claim docs/prd/orders FR")
    exit_is(r, 1)
    stdout_is(r, "")
    stderr_is(r, "refused: no remote to claim on: set branch.main.remote or add the remote origin\n")
    assert rev(case.tmp, "prd-ids") == case.shas["LL"] + "\n"


@given(G0, GF, LX)
def test_claim_refuses_an_unreachable_remote(case: Case):
    """@prd T-511.2"""
    before = snapshot(case.tmp)
    r = run_case(case, "python CHANGE ids claim docs/prd/orders FR")
    exit_is(r, 1)
    stdout_is(r, "")
    stderr_single_line_starts(r, "refused: cannot reach the remote origin: ")
    assert r.err_lines[0].endswith("; retry when it is reachable"), str(r)
    assert diff(before, snapshot(case.tmp)) == []
    assert show_ref_exit(case.tmp, "refs/heads/prd-ids") == 1


@given(G0, GF, LO, LR(L7), LH)
def test_claim_refuses_a_rejected_push(case: Case):
    """@prd T-511.3"""
    r = run_case(case, "python CHANGE ids claim docs/prd/orders FR")
    exit_is(r, 1)
    stdout_is(r, "")
    stderr_is(r, "refused: the remote origin refused the claim: pre-receive hook declined; if the host requires a "
                 "known committer, set PRD_IDS_IDENTITY=repository\n")
    assert rev(case.tmp2 / "origin.git", "prd-ids") == case.shas["LR"] + "\n"


@given(G0, GF, LO, LR(L7), LW(5))
def test_claim_refuses_after_five_lost_races(case: Case):
    """@prd T-511.4"""
    r = run_case(case, "python CHANGE ids claim docs/prd/orders FR")
    exit_is(r, 1)
    stdout_is(r, "")
    stderr_is(r, "refused: 5 claims in a row lost the race to another claim; retry\n")
    lines = ledger_lines(case.tmp2 / "origin.git", "prd-ids", "orders.ids")
    assert lines == ["FR-007 2026-12-01 seed"] + [f"FR-0{n} 2026-12-01 claim" for n in range(20, 25)], lines
    assert not any(line.startswith("FR-025 ") for line in lines), lines


@given(G0, GF, LL(L7), LX)
def test_claim_never_falls_back_to_the_local_ledger(case: Case):
    """@prd T-511.5"""
    before = snapshot(case.tmp)
    r = run_case(case, "python CHANGE ids claim docs/prd/orders FR")
    exit_is(r, 1)
    stdout_is(r, "")
    stderr_single_line_starts(r, "refused: cannot reach the remote origin: ")
    assert diff(before, snapshot(case.tmp)) == []
    assert rev(case.tmp, "prd-ids") == case.shas["LL"] + "\n"
    assert show_ref_exit(case.tmp, "refs/remotes/origin/prd-ids") == 1


@given(G0, GF, LO, LR(L7), LH)
def test_claim_rejected_with_the_repository_identity_names_no_setting(case: Case):
    """@prd T-511.6"""
    r = run_case(case, "python CHANGE ids claim docs/prd/orders FR", env={"PRD_IDS_IDENTITY": "repository"})
    exit_is(r, 1)
    stdout_is(r, "")
    stderr_is(r, "refused: the remote origin refused the claim: pre-receive hook declined\n")
    assert rev(case.tmp2 / "origin.git", "prd-ids") == case.shas["LR"] + "\n"


# -- FR-512 --

@given(G0, GF)
def test_first_claim_seeds_the_ledger(case: Case):
    """@prd T-512.1"""
    r = run_case(case, "python CHANGE ids claim docs/prd/orders FR")
    ok_run(r, "FR-008\n")
    assert git_lines(case.tmp, "rev-list", "--count", "prd-ids") == ["1"]
    names = git_lines(case.tmp, "ls-tree", "--name-only", "prd-ids")
    assert sorted(names) == sorted(["README.md", "orders.ids"]), names
    lines = ledger_lines(case.tmp, "prd-ids", "orders.ids")
    assert lines and line_matches(case, lines[0], "FR-007 <today> seed"), lines
    assert line_matches(case, lines[-1], "FR-008 <today> claim"), lines


@given(G0, GF)
def test_seed_lines_in_sequence_order(case: Case):
    """@prd T-512.2"""
    r = run_case(case, "python CHANGE ids claim docs/prd/orders FR")
    ok_run(r, "FR-008\n")
    expected = (["FR-007 <today> seed"]
                + [f"AC-00{n}.1 <today> seed" for n in range(1, 8)]
                + [f"T-00{n}.1 <today> seed" for n in range(1, 5)]
                + ["T-005.2 <today> seed", "T-006.1 <today> seed", "T-007.1 <today> seed",
                   "FR-008 <today> claim"])
    assert_lines(case, ledger_lines(case.tmp, "prd-ids", "orders.ids"), expected)


@named("in <tmp2>/other: branch other with FR-008, pushed to origin")
def _other_branch(c: Case) -> None:
    other = c.tmp2 / "other"

    def git(*args: str) -> None:
        r = git_at(other, *args)
        c._note_date()
        if r.exit != 0:
            raise StepError(f"git {' '.join(args)} in {other} exited {r.exit}: {r.stderr.strip()}")

    git("switch", "-q", "-c", "other", "origin/main")
    path = other / "docs" / "prd" / "orders" / "features" / "import.md"
    if not path.is_file():
        raise StepError(f"{path} does not exist")
    text = path.read_bytes().decode("utf-8")
    if text and not text.endswith("\n"):
        text += "\n"
    new = ["", "### FR-008 Refuse an empty file", "Status: approved", "Acceptance (EARS):",
           "- AC-008.1 If the import file is empty, the importer shall exit 2."]
    path.write_bytes((text + "".join(line + "\n" for line in new)).encode("utf-8"))
    git("commit", "-q", "-am", "other")
    git("push", "-q", "origin", "other")


@given(G0, GF, LO, LC, _other_branch)
def test_seed_reads_every_remote_branch(case: Case):
    """@prd T-512.3"""
    r = run_case(case, "python CHANGE ids claim docs/prd/orders FR")
    ok_run(r, "FR-009\n")
    lines = ledger_lines(case.tmp2 / "origin.git", "prd-ids", "orders.ids")
    assert lines and line_matches(case, lines[0], "FR-008 <today> seed"), lines
    assert any(line_matches(case, line, "AC-008.1 <today> seed") for line in lines), lines
    assert line_matches(case, lines[-1], "FR-009 <today> claim"), lines


@given(G0, GF, LL(["FR-001 2026-12-01 seed"], files={"billing.ids": ["FR-001 2026-12-01 seed"]},
                  label_text="LL(billing.ids only)"))
def test_seed_a_folder_the_ledger_has_no_file_for(case: Case):
    """@prd T-512.4"""
    r = run_case(case, "python CHANGE ids claim docs/prd/orders FR")
    ok_run(r, "FR-008\n")
    assert git_lines(case.tmp, "log", "-1", "--format=%P", "prd-ids") == [case.shas["LL"]]
    assert ledger_lines(case.tmp, "prd-ids", "billing.ids") == ["FR-001 2026-12-01 seed"]
    lines = ledger_lines(case.tmp, "prd-ids", "orders.ids")
    assert lines and line_matches(case, lines[0], "FR-007 <today> seed"), lines
    assert line_matches(case, lines[-1], "FR-008 <today> claim"), lines


@given(G0, GF, LO, LC, _other_branch, _MAIN_ONLY_FETCH)
def test_seed_reads_every_remote_branch_past_a_single_branch_refspec(case: Case):
    """@prd T-512.5"""
    r = run_case(case, "python CHANGE ids claim docs/prd/orders FR")
    ok_run(r, "FR-009\n")
    lines = ledger_lines(case.tmp2 / "origin.git", "prd-ids", "orders.ids")
    assert lines and line_matches(case, lines[0], "FR-008 <today> seed"), lines
    assert line_matches(case, lines[-1], "FR-009 <today> claim"), lines
    assert git_lines(case.tmp, "config", "--get-all", "remote.origin.fetch") == [MAIN_ONLY]
