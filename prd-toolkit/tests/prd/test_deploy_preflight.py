"""Deploy pre-flight: the reasons a run refuses to start (test-cases/deploy.yaml)."""
from __future__ import annotations

import pytest

from deploy_support import KnownFailure, append, commit, given, scratch, write  # noqa: F401


@given("DP0", "DU1", "NL1", "NT1", commit("pre-flight fixture"), append("src/app.py", "y = 2"))
def test_preflight_lists_every_reason(scratch):
    """@prd T-398.1"""
    st = scratch
    r = st.run("python DEPLOY run ORD")
    assert r.exit == 1
    assert r.err == b""
    assert r.stdout_lines == [
        "refused: the tracked tree has changes",
        "refused: prd_lint has findings",
        "refused: prd_trace has findings",
        "refused: FR-002 is built; its tests have not passed (run /prd-toolkit:prd-build)",
        "prd-deploy: refused step=0 run=none",
    ]
    assert st.jsonl() == []
    assert not (st.tmp / "ran.log").exists()


@given("DP0", "DU1", write("notes.txt", "untracked\n"))
def test_an_untracked_file_is_no_reason(scratch):
    """@prd T-398.2"""
    st = scratch
    r = st.run("python DEPLOY run ORD --until staging")
    assert r.exit == 1
    assert r.err == b""
    assert r.stdout_lines == [
        "refused: FR-002 is built; its tests have not passed (run /prd-toolkit:prd-build)",
        "prd-deploy: refused step=0 run=none",
    ]
    assert st.jsonl() == []
    assert not (st.tmp / "ran.log").exists()


@given("DP0", "DL1", "DL2")
def test_links_drift_refuses(scratch):
    """@prd T-399.1"""
    st = scratch
    r = st.run("python DEPLOY run ORD")
    assert r.exit == 1
    assert r.stdout_lines == ["refused: prd_links check found drift: consumer dash",
                              "prd-deploy: refused step=0 run=none"]
    assert st.jsonl() == []


@given("DP0", "DL1", "DL2", "DL3")
def test_a_change_set_allows_the_drift(scratch):
    """@prd T-399.2"""
    st = scratch
    r = st.run("python DEPLOY run ORD")
    assert r.exit == 3
    rid = r.run_id
    assert rid, r.stdout
    assert r.stdout_lines == [
        "drift allowed by orders/CS-001: consumer dash: missing row",
        f"run: {rid}",
        "step 1 agent staging: pass",
        "step 2 agent staging: pass",
        "step 3 human production: human",
        f"prd-deploy: human step=3 run={rid}",
    ]


@given("DP0", "DL4", "DL2")
def test_an_unreachable_consumer_does_not_refuse(scratch):
    """@prd T-399.3"""
    st = scratch
    r = st.run("python DEPLOY run ORD")
    assert r.exit == 3, r.stdout
    assert "refused:" not in r.stdout
    # <RUN>: the text after `run: ` on the first stdout line starting `run: `
    rid = r.run_id
    assert rid, r.stdout
    assert f"prd-deploy: human step=3 run={rid}" in r.stdout_lines, r.stdout


@pytest.mark.xfail(strict=True, raises=KnownFailure)
@given("DP0", "DL4", "DL2")
def test_an_unreachable_consumer_is_printed_first(scratch):
    """@prd T-399.4 known-failing E-135"""
    st = scratch
    r = st.run("python DEPLOY run ORD")
    lines = r.stdout_lines
    # symptom, checked on the last run before any assertion:
    # the first stdout line starts `run: `, and no stdout line contains `consumer dash`
    if lines and lines[0].startswith("run: ") and not any("consumer dash" in line for line in lines):
        raise KnownFailure("E-135: the first stdout line starts `run: ` and no stdout line contains `consumer dash`")
    assert r.exit == 3, r.stdout
    assert lines and lines[0].startswith("consumer dash: unreachable ("), r.stdout


@given("DP0", "DG1")
def test_a_deploy_gate_tid_with_no_citing_test_refuses(scratch):
    """@prd T-400.1"""
    st = scratch
    r = st.run("python DEPLOY run ORD")
    assert r.exit == 1
    assert r.err == b""
    assert r.stdout_lines == ["refused: FR-003: T-003.2 (deploy gate) has no citing test; it cannot go live",
                              "prd-deploy: refused step=0 run=none"]
    assert st.jsonl() == []


@given("DP0", "DG1")
def test_a_staging_run_skips_the_deploy_gate_check(scratch):
    """@prd T-400.2"""
    st = scratch
    r = st.run("python DEPLOY run ORD --until staging")
    assert r.exit == 0
    rid = r.run_id
    assert rid, r.stdout
    assert r.stdout_lines == [f"run: {rid}", "step 1 agent staging: pass", "step 2 agent staging: pass",
                              f"prd-deploy: done step=2 run={rid}"]
