"""Deploy close: the branch warning, record, and the check of the close commit (test-cases/deploy.yaml)."""
from __future__ import annotations

import re

from deploy_support import (DC, DCS, DCT, DE, DE2, DLV_for, KnownFailure, SetupError, append, commit, git,  # noqa: F401
                            given, is_iso_utc, killed_in_setup, must, only_keys, runbook_digest, scratch, texts)

OPS = "ORD/operations.md"


# -- FR-419: the branch warning --

@given("DP0", "DW1")
def test_the_close_branch_warning(scratch):
    """@prd T-419.1"""
    st = scratch
    r1 = st.run("python DEPLOY run ORD --until staging")
    r2 = st.run("python DEPLOY run ORD")
    st.run2 = r2.run_id
    r3 = st.run("python DEPLOY confirm ORD --run <RUN2> --step 3 --reply a --step 4 --reply b")
    r4 = st.run("python DEPLOY resume ORD --run <RUN2>")
    assert (r1.exit, r1.err) == (0, b"prd_deploy: the close is on work, not release; push the close commit to "
                                    b"release too\n")
    assert (r2.exit, r2.err) == (3, b"")
    assert (r3.exit, r3.err) == (0, b"")
    assert r4.exit == 0
    assert r4.stderr_lines == [
        "prd_deploy: the close is on work, not release; push the close commit to release too",
        "prd_deploy: the close is on work, not main; push the close commit to main too",
    ]


@given("DP0", "DW1", git("checkout", "-q", "--detach"), "DST")
def test_the_close_on_a_detached_head(scratch):
    """@prd T-419.2"""
    st = scratch
    r = st.run("python DEPLOY check ORD --run <RUN> --diff <H>..<H>")
    assert r.exit == 1
    assert r.stdout_lines == ["Deployed: staging finished in this run but has no row for it"]
    assert r.err == (b"prd_deploy: the close is on a detached HEAD, not release; push the close commit to "
                     b"release too\n")


# -- FR-420, FR-421: record --

@given("DP0")
def test_record_a_deploy_by_hand(scratch):
    """@prd T-420.1"""
    st = scratch
    digest = runbook_digest(st.ord)
    H = st.H
    r = st.run('python DEPLOY record ORD --env staging --commit HEAD --reply "staging deployed by hand"')
    assert r.exit == 0
    assert r.err == b""
    rid = r.record_id
    assert r.stdout_lines == [f"run={rid}"]
    assert re.fullmatch(r"\d{8}T\d{6}Z-staging(-\d+)?", rid), rid
    records = st.LOG(rid)
    assert len(records) == 2
    header, hand = records
    only_keys(header, ["kind", "by", "run", "head", "commit", "prd", "runbook", "version", "until", "started"])
    assert {k: header[k] for k in ("kind", "by", "run", "head", "commit", "prd", "version", "until")} == {
        "kind": "header", "by": "hand", "run": rid, "head": H, "commit": H, "prd": "docs/prd/orders",
        "version": "1.0.0", "until": "staging"}
    assert header["runbook"] == digest
    only_keys(hand, ["kind", "env", "commit", "reply", "at"])
    assert {k: hand[k] for k in ("kind", "env", "commit", "reply")} == {
        "kind": "hand", "env": "staging", "commit": H, "reply": "staging deployed by hand"}
    assert is_iso_utc(header["started"]) and header["started"] == hand["at"], (header["started"], hand["at"])
    assert not (st.tmp / "ran.log").exists()
    assert [line[3:] for line in st.porcelain()] == ["docs/prd/orders/operations.md"]


@given("DP0")
def test_record_writes_the_deployed_row(scratch):
    """@prd T-420.2"""
    st = scratch
    H = st.H
    import_md = (st.ord / "features/import.md").read_bytes()
    prd_md = (st.ord / "prd.md").read_bytes()
    ops = texts()["operations"]
    r1 = st.run("python DEPLOY record ORD --env staging --commit <H> --reply a")
    after1 = (st.ord / "operations.md").read_bytes().decode("utf-8")
    r2 = st.run("python DEPLOY record ORD --env production --commit <H> --reply b")
    r3 = st.run("python DEPLOY record ORD --env staging --commit <H> --reply c")
    for r in (r1, r2, r3):
        assert r.exit == 0
    id1, id2, id3 = r1.record_id, r2.record_id, r3.record_id
    d1, d2, d3 = st.D_of(id1), st.D_of(id2), st.D_of(id3)
    assert after1 == (ops[:-1] + "\n\n## Deployed\n\n| Environment | PRD version | Commit | Date | Run |\n"
                      "|---|---|---|---|---|\n" + f"| staging | 1.0.0 | {H[:7]} | {d1} | {id1} |\n")
    text = (st.ord / "operations.md").read_bytes().decode("utf-8")
    assert text.endswith("\n")
    lines = text.split("\n")[:-1]
    assert len(lines) == 33
    assert lines[26:33] == ["", "## Deployed", "", "| Environment | PRD version | Commit | Date | Run |",
                            "|---|---|---|---|---|", f"| staging | 1.0.0 | {H[:7]} | {d3} | {id3} |",
                            f"| production | 1.0.0 | {H[:7]} | {d2} | {id2} |"]
    assert lines[:26] == ops.split("\n")[:-1]
    assert (st.ord / "features/import.md").read_bytes() == import_md
    assert (st.ord / "prd.md").read_bytes() == prd_md
    assert st.head() == H


@given("DP0", "DE0")
def test_record_refusals(scratch):
    """@prd T-421.1"""
    st = scratch
    ops = (st.ord / "operations.md").read_bytes()
    want = [
        ('python DEPLOY record ORD --env qa --commit nosuch --reply ""',
         "prd_deploy: environment qa is not in both Environments tables\n"),
        ("python DEPLOY record ORD --env local --commit <H> --reply x",
         "prd_deploy: environment local is not in both Environments tables\n"),
        ('python DEPLOY record ORD --env staging --commit nosuch --reply ""',
         "prd_deploy: commit nosuch is not in the repository\n"),
        ('python DEPLOY record ORD --env staging --commit <H> --reply "  "', "prd_deploy: the reply is empty\n"),
        ("python DEPLOY record ORD --env staging --commit <E> --reply x",
         f"prd_deploy: commit {st.E} has no docs/prd/orders/prd.md version\n"),
    ]
    for cmd, err in want:
        r = st.run(cmd)
        assert (r.exit, r.out, r.err) == (1, b"", err.encode("utf-8")), cmd
    assert st.jsonl() == []
    assert (st.ord / "operations.md").read_bytes() == ops


# -- FR-422: the check's range --

@given("DP0", "DST")
def test_check_refuses_a_bad_range(scratch):
    """@prd T-422.1"""
    st = scratch
    H = st.H
    want = [
        ("python DEPLOY check ORD --run <RUN> --diff HEAD", "prd_deploy: bad range HEAD: expected <base>..<head>\n"),
        ("python DEPLOY check ORD --run <RUN> --diff <H>...HEAD",
         f"prd_deploy: bad range {H}...HEAD: expected <base>..<head>\n"),
        ("python DEPLOY check ORD --run <RUN> --diff <H>..nosuch",
         f"prd_deploy: bad range {H}..nosuch: nosuch is not a commit\n"),
        ("python DEPLOY check ORD --run 20990101T000000Z-all --diff HEAD",
         "prd_deploy: bad range HEAD: expected <base>..<head>\n"),
    ]
    for cmd, err in want:
        r = st.run(cmd)
        assert (r.exit, r.out, r.err) == (2, b"", err.encode("utf-8")), cmd


@given("DP0", "DST", append("src/app.py", "y = 2"), commit("later"), "DE0")
def test_check_refuses_a_range_off_the_runs_head(scratch):
    """@prd T-422.2"""
    st = scratch
    r1 = st.run("python DEPLOY check ORD --run <RUN> --diff HEAD..HEAD")
    r2 = st.run("python DEPLOY check ORD --run <RUN> --diff <H>..<E>")
    for r in (r1, r2):
        assert (r.exit, r.err) == (1, b"")
    assert r1.stdout_lines == [f"the range must start at the run's HEAD {st.H7}"]
    assert r2.stdout_lines == ["the range's head does not descend from the run's HEAD"]


@given("DP0", "DST", DC("ROW(staging)"))
def test_check_passes_a_staging_close(scratch):
    """@prd T-422.3"""
    st = scratch
    log = st.logs / f"{st.RUN}.jsonl"
    before = log.read_bytes()
    r = st.run("python DEPLOY check ORD --run <RUN> --diff <H>..HEAD")
    assert (r.exit, r.out, r.err) == (0, b"", b"")
    assert st.porcelain() == []
    assert log.read_bytes() == before


def _drop_prd_md(st):
    st.git("rm", "-q", "--cached", "docs/prd/orders/prd.md")
    st.git("commit", "-q", "-m", "drop prd.md")


_drop_prd_md.__name__ = "drop_prd_md"


@given("DP0", "DST", _drop_prd_md)
def test_check_cannot_load_the_prd(scratch):
    """@prd T-422.4"""
    st = scratch
    head7 = st.head()[:7]
    r = st.run("python DEPLOY check ORD --run <RUN> --diff <H>..HEAD")
    assert (r.exit, r.out) == (2, b"")
    assert len(r.stderr_lines) == 1
    assert r.stderr_lines[0].startswith(f"prd_deploy: cannot load the PRD at {st.H7} and {head7}: "), r.stderr


# -- FR-423: the Deployed rows --

@given("DP0", "DST", DC("ROW(staging)", "ROW(production)"))
def test_a_row_for_an_environment_the_run_did_not_finish(scratch):
    """@prd T-423.1"""
    r = scratch.run("python DEPLOY check ORD --run <RUN> --diff <H>..HEAD")
    assert r.exit == 1
    assert r.stdout_lines == ["Deployed production: the run did not finish production"]


@given("DP0", "DPR", "DLV", DC("ROW(staging)", "| production | 1.0.1 | 0000000 | 2026/12/05 | other-run |"))
def test_a_row_whose_cells_are_wrong(scratch):
    """@prd T-423.2"""
    st = scratch
    r = st.run("python DEPLOY check ORD --run <RUN> --diff <H>..HEAD")
    assert r.exit == 1
    assert r.stdout_lines == [
        "Deployed production: version 1.0.1, the run deployed 1.0.0",
        "Deployed production: commit 0000000 is not the run's HEAD",
        f"Deployed production: run other-run is not {st.RUN}",
        "Deployed production: date 2026/12/05 is not YYYY-MM-DD",
    ]


@given("DP0", "DPR", "DLV", DC("ROW(staging)", "| production | 1.0.0 | <H7> | 2026-01-01 | <RUN> |"))
def test_a_row_of_another_date(scratch):
    """@prd T-423.3"""
    st = scratch
    r = st.run("python DEPLOY check ORD --run <RUN> --diff <H>..HEAD")
    assert r.exit == 1
    assert r.stdout_lines == [f"Deployed production: date 2026-01-01 is not the run's date {st.D}"]


@given("DP0", "DPR", "DLV", DC("ROW(staging)", "ROW(staging)"))
def test_a_missing_row_and_a_repeated_row(scratch):
    """@prd T-423.4"""
    r = scratch.run("python DEPLOY check ORD --run <RUN> --diff <H>..HEAD")
    assert r.exit == 1
    assert r.stdout_lines == ["Deployed: production finished in this run but has no row for it",
                              "Deployed staging: more than one row"]


def _dst_again(st):
    """DST again: its run is <RUN2> and its header's head <H2>."""
    r = must("python DEPLOY run ORD --until staging", 0)(st)
    st.run2 = r.run_id
    st.h2 = st.LOG(st.run2)[0]["head"]


_dst_again.__name__ = "DST_again"


def _drop_row(st):
    if st.line(OPS, 32) != st.ROW("staging"):
        raise SetupError("line 32 of ORD/operations.md is not the staging row")
    st.delete_lines(OPS, 32, 32)
    st.commit("drop the row")


_drop_row.__name__ = "drop_the_row"


@given("DP0", "DST", DC("ROW(staging)"), _dst_again, _drop_row)
def test_a_row_may_not_be_removed(scratch):
    """@prd T-423.5"""
    r = scratch.run("python DEPLOY check ORD --run <RUN2> --diff <H2>..HEAD")
    assert r.exit == 1
    assert r.stdout_lines == ["Deployed: staging finished in this run but has no row for it",
                              "Deployed staging: a row may be replaced, not removed"]


# -- FR-424: Status lines --

@given("DP0", "DPR", "DLV", DC("ROW(staging)", "ROW(production)"))
def test_check_passes_a_production_close(scratch):
    """@prd T-424.1"""
    r = scratch.run("python DEPLOY check ORD --run <RUN> --diff <H>..HEAD")
    assert (r.exit, r.out, r.err) == (0, b"", b"")


@given("DP0", "DPR", DC("ROW(staging)", "ROW(production)"))
def test_verified_blocks_must_go_live(scratch):
    """@prd T-424.2"""
    r = scratch.run("python DEPLOY check ORD --run <RUN> --diff <H>..HEAD")
    assert r.exit == 1
    assert r.stdout_lines == ["FR-002: still verified after a production finish",
                              "FR-003: still verified after a production finish"]


@given("DP0", "DST", DLV_for("FR-003"), DC("ROW(staging)"))
def test_live_after_a_staging_run(scratch):
    """@prd T-424.3"""
    r = scratch.run("python DEPLOY check ORD --run <RUN> --diff <H>..HEAD")
    assert r.exit == 1
    assert r.stdout_lines == ["FR-003: live after a run that did not finish production"]


def _fr001_live(st):
    st.block_status("FR-001", "Status: approved", "Status: live (since 1.0.0)")
    st.index_cell("FR-001", "Status", "live")


_fr001_live.__name__ = "FR-001_live"


@given("DP0", "DPR", "DLV", _fr001_live, DC("ROW(staging)", "ROW(production)"))
def test_only_verified_may_go_live(scratch):
    """@prd T-424.4"""
    r = scratch.run("python DEPLOY check ORD --run <RUN> --diff <H>..HEAD")
    assert r.exit == 1
    assert r.stdout_lines == ["FR-001: approved to live; only verified to live may change"]


def _since_090(st):
    st.block_status("FR-003", "Status: live (since 1.0.0)", "Status: live (since 0.9.0)")
    st.index_cell("FR-003", "Since", "0.9.0")


_since_090.__name__ = "FR-003_since_0.9.0"


@given("DP0", "DPR", "DLV", _since_090, DC("ROW(staging)", "ROW(production)"))
def test_since_must_be_the_runs_version(scratch):
    """@prd T-424.5"""
    r = scratch.run("python DEPLOY check ORD --run <RUN> --diff <H>..HEAD")
    assert r.exit == 1
    assert r.stdout_lines == ["FR-003: since 0.9.0, the run deployed 1.0.0"]


def _index_back(st):
    st.index_cell("FR-003", "Status", "verified")


_index_back.__name__ = "FR-003_index_verified"


@given("DP0", "DPR", "DLV", _index_back, DC("ROW(staging)", "ROW(production)"))
def test_the_index_must_agree_with_the_block(scratch):
    """@prd T-424.6"""
    r = scratch.run("python DEPLOY check ORD --run <RUN> --diff <H>..HEAD")
    assert r.exit == 1
    assert r.stdout_lines == ["FR-003: the §11 index says verified since 1.0.0, the block says live since 1.0.0"]


def _record_by_hand(st):
    r = must('python DEPLOY record ORD --env staging --commit <H> --reply "by hand"', 0)(st)
    st.rec_id = r.record_id
    if not st.rec_id:
        raise SetupError(f"record printed no run= line: {r.stdout!r}")


_record_by_hand.__name__ = "record_by_hand"


def _commit_record(st):
    st.commit(f"docs(prd): record {st.need('rec_id')}")


_commit_record.__name__ = "commit_record"


@given("DP0", _record_by_hand, DLV_for("FR-003"), _commit_record)
def test_a_by_hand_record_moves_no_status(scratch):
    """@prd T-424.7"""
    r = scratch.run("python DEPLOY check ORD --run <ID> --diff <H>..HEAD")
    assert r.exit == 1
    assert r.stdout_lines == ["FR-003: a by-hand record moves no status"]


@given("DP0", "DCG", DCT("co_reader"), "DPR", "DLV", DC("ROW(staging)", "ROW(production)"))
def test_an_undeployed_component_stays_verified(scratch):
    """@prd T-424.8"""
    r = scratch.run("python DEPLOY check ORD --run <RUN> --diff <H>..HEAD")
    assert (r.exit, r.out, r.err) == (0, b"", b"")


NOT_DEPLOYED = "FR-008: a component of stack go is not deployed; its status may not change"


@given("DP0", "DCG", DCT("co_reader"), "DPR", "DLV", DCS("live (since 1.0.0)"), DC("ROW(staging)", "ROW(production)"))
def test_an_undeployed_component_may_not_go_live(scratch):
    """@prd T-424.9"""
    r = scratch.run("python DEPLOY check ORD --run <RUN> --diff <H>..HEAD")
    assert r.exit == 1
    assert r.stdout_lines == [NOT_DEPLOYED]


@given("DP0", "DCG", DCT("co_reader"), DCS("built"), commit("reader built again"), "DPR", "DLV",
       DCS("verified (since 1.0.0)"), DC("ROW(staging)", "ROW(production)"))
def test_an_undeployed_component_may_not_become_verified(scratch):
    """@prd T-424.10"""
    r = scratch.run("python DEPLOY check ORD --run <RUN> --diff <H>..HEAD")
    assert r.exit == 1
    assert r.stdout_lines == [NOT_DEPLOYED]


@given("DP0", "DCG", DCT("co_reader"), "DST", DCS("live (since 1.0.0)"), DC("ROW(staging)"))
def test_an_undeployed_component_live_after_a_staging_run(scratch):
    """@prd T-424.11"""
    r = scratch.run("python DEPLOY check ORD --run <RUN> --diff <H>..HEAD")
    assert r.exit == 1
    assert r.stdout_lines == ["FR-008: live after a run that did not finish production"]


@given("DP0", "DCG", DCT("co_both"), "DPR", DC("ROW(staging)", "ROW(production)"))
def test_a_component_of_the_main_stack_must_go_live(scratch):
    """@prd T-424.12"""
    r = scratch.run("python DEPLOY check ORD --run <RUN> --diff <H>..HEAD")
    assert r.exit == 1
    assert r.stdout_lines == ["FR-002: still verified after a production finish",
                              "FR-003: still verified after a production finish"]


# -- FR-425: the failure's errors.md entry --

NO_ENTRY = "errors.md: the run failed at step 1 but no open unclassified entry was added"


@given("DP0", "DF1", "DFR", DC())
def test_a_failed_run_needs_an_entry(scratch):
    """@prd T-425.1"""
    r = scratch.run("python DEPLOY check ORD --run <RUN> --diff <H>..HEAD")
    assert r.exit == 1
    assert r.stdout_lines == [NO_ENTRY]


@given("DP0", "DS1", killed_in_setup("python DEPLOY run ORD --until staging", 1), DC())
def test_an_unfinished_run_needs_an_entry(scratch):
    """@prd T-425.2"""
    r = scratch.run("python DEPLOY check ORD --run <RUN> --diff <H>..HEAD")
    assert r.exit == 1
    assert r.stdout_lines == [NO_ENTRY]


@given("DP0", "DF1", "DFR", DE(1, "unclassified"), DC())
def test_the_runs_entry_passes(scratch):
    """@prd T-425.3"""
    r = scratch.run("python DEPLOY check ORD --run <RUN> --diff <H>..HEAD")
    assert (r.exit, r.out, r.err) == (0, b"", b"")


@given("DP0", "DF1", "DFR", DE(1, "code bug"), DC())
def test_a_classified_entry_is_refused(scratch):
    """@prd T-425.4"""
    st = scratch
    r = st.run("python DEPLOY check ORD --run <RUN> --diff <H>..HEAD")
    assert r.exit == 1
    assert r.stdout_lines == [f"docs/prd/orders/errors.md:3: the entry must be open, unclassified, and name run "
                              f"{st.RUN} and failed step 1 in Detected:"]


@given("DP0", "DF1", "DFR", DE(2, "unclassified"), DC())
def test_an_entry_of_another_step(scratch):
    """@prd T-425.5"""
    st = scratch
    r = st.run("python DEPLOY check ORD --run <RUN> --diff <H>..HEAD")
    assert r.exit == 1
    assert r.stdout_lines == [f"errors.md: the run failed at step 1 but no open unclassified entry names run "
                              f"{st.RUN} and that step in Detected:"]


@given("DP0", "DHU", DE(3, "unclassified"), DC("ROW(staging)"))
def test_a_human_stop_may_carry_an_entry(scratch):
    """@prd T-425.6"""
    r = scratch.run("python DEPLOY check ORD --run <RUN> --diff <H>..HEAD")
    assert (r.exit, r.out, r.err) == (0, b"", b"")


@given("DP0", "DF1", "DFR", DE2(1, "unclassified"), DC())
def test_an_entry_of_a_longer_run_id_is_refused(scratch):
    """@prd T-425.7"""
    st = scratch
    r = st.run("python DEPLOY check ORD --run <RUN> --diff <H>..HEAD")
    assert r.exit == 1, r.stdout
    assert r.stdout_lines == [f"docs/prd/orders/errors.md:3: the entry must be open, unclassified, and name run "
                              f"{st.RUN} and failed step 1 in Detected:"]


# -- FR-426: what the close commit may change --

def _ac_changed(st):
    st.set_line("ORD/features/import.md", 20, st.line("ORD/features/import.md", 20) + " changed")


_ac_changed.__name__ = "AC-003.1_changed"


@given("DP0", "DPR", "DLV", _ac_changed, append("src/app.py", "y = 2"), DC("ROW(staging)", "ROW(production)"))
def test_the_close_may_change_only_rows_and_status_lines(scratch):
    """@prd T-426.1"""
    r = scratch.run("python DEPLOY check ORD --run <RUN> --diff <H>..HEAD")
    assert r.exit == 1
    assert r.stdout_lines == ["docs/prd/orders/features/import.md:20: only Deployed rows and Status: lines may change",
                              "src/app.py:2: only Deployed rows and Status: lines may change"]


def _deployed_with_prose(st):
    st.append_lines(OPS, ["", "## Deployed", "", "Deployed by the agent.", "",
                          "| Environment | PRD version | Commit | Date | Run |", "|---|---|---|---|---|",
                          st.ROW("staging"), st.ROW("production")])


_deployed_with_prose.__name__ = "Deployed_with_prose"


def _commit_deploy(st):
    st.commit(f"docs(prd): deploy {st.need('RUN')}")


_commit_deploy.__name__ = "commit_deploy"


@given("DP0", "DPR", "DLV", _deployed_with_prose, _commit_deploy)
def test_prose_in_the_deployed_section_is_refused(scratch):
    """@prd T-426.2"""
    r = scratch.run("python DEPLOY check ORD --run <RUN> --diff <H>..HEAD")
    assert r.exit == 1
    assert r.stdout_lines == ["docs/prd/orders/operations.md:28: only Deployed rows and Status: lines may change"]
