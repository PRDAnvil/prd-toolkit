"""Deploy rollback and recover (test-cases/deploy.yaml)."""
from __future__ import annotations

from deploy_support import append, commit, given, kill_when_started, scratch  # noqa: F401


@given("DP0", "DF1", "DFR")
def test_rollback_runs_the_failed_steps_rollback(scratch):
    """@prd T-414.1"""
    st = scratch
    r = st.run("python DEPLOY rollback ORD --run <RUN> --step 1", env={"TEST_ENV": "leaked"})
    assert r.exit == 0
    assert r.stdout_lines == ["rollback step 1 staging: pass", f"prd-deploy: rolled-back step=1 run={st.RUN}"]
    assert st.RAN()[-1] == (f"ok rollback-staging | cwd={st.R} | PRD_ENV=staging | TEST_ENV=<unset> | stdin=''")
    start, done = st.LOG(st.RUN)[-2:]
    command = "python3 tools/step.py ok rollback-staging"
    assert {k: start.get(k) for k in ("kind", "step", "env", "rollback", "command")} == {
        "kind": "start", "step": 1, "env": "staging", "rollback": True, "command": command}
    assert "at" in start
    assert {k: done.get(k) for k in ("kind", "step", "command", "exit", "stdout", "stderr")} == {
        "kind": "rollback", "step": 1, "command": command, "exit": 0, "stdout": "ok\n", "stderr": ""}
    assert all(k in done for k in ("kind", "step", "command", "exit", "stdout", "stderr", "started", "ended"))


@given("DP0", "DF1", "DR2", "DFR")
def test_a_rollback_that_times_out(scratch):
    """@prd T-414.2"""
    st = scratch
    r = st.run("python DEPLOY rollback ORD --run <RUN> --step 1 --timeout 1")
    assert r.exit == 4
    assert r.stdout_lines == ["rollback step 1 staging: fail", f"prd-deploy: rollback-failed step=1 run={st.RUN}"]
    last = st.LOG(st.RUN)[-1]
    assert (last.get("kind"), last.get("stderr")) == ("rollback", "timed out after 1 s (--timeout)")


@given("DP0", "DF1", "DFR")
def test_rollback_refuses_a_step_that_did_not_fail(scratch):
    """@prd T-415.1"""
    st = scratch
    log = st.logs / f"{st.RUN}.jsonl"
    before = log.read_bytes()
    r = st.run("python DEPLOY rollback ORD --run <RUN> --step 2")
    assert (r.exit, r.out, r.err) == (2, b"", b"prd_deploy: step 2 is not the failed step of this run\n")
    assert log.read_bytes() == before


@given("DP0", "DF1", "DFR", append("src/app.py", "y = 2"), commit("later"))
def test_rollback_refuses_a_moved_head(scratch):
    """@prd T-415.2"""
    st = scratch
    log = st.logs / f"{st.RUN}.jsonl"
    before = log.read_bytes()
    r = st.run("python DEPLOY rollback ORD --run <RUN> --step 1")
    assert r.exit == 1
    assert r.stdout_lines == ["refused: HEAD moved since the run started", f"prd-deploy: refused step=1 run={st.RUN}"]
    assert not any(line.startswith("ok rollback-staging") for line in st.RAN())
    assert log.read_bytes() == before


@given("DP0", "DF1", "DN1", "DFR")
def test_rollback_of_a_step_with_no_rollback(scratch):
    """@prd T-415.3"""
    st = scratch
    log = st.logs / f"{st.RUN}.jsonl"
    before = log.read_bytes()
    r = st.run("python DEPLOY rollback ORD --run <RUN> --step 1")
    assert (r.exit, r.out, r.err) == (2, b"", b"prd_deploy: step 1 has no Rollback\n")
    assert log.read_bytes() == before


@given("DP0", "DF1", "DFR")
def test_a_rollback_runs_once(scratch):
    """@prd T-415.4"""
    st = scratch
    r1 = st.run("python DEPLOY rollback ORD --run <RUN> --step 1")
    r2 = st.run("python DEPLOY rollback ORD --run <RUN> --step 1")
    assert r1.exit == 0
    assert (r2.exit, r2.out, r2.err) == (2, b"", b"prd_deploy: step 1's rollback was already started\n")
    assert len([line for line in st.RAN() if line.startswith("ok rollback-staging")]) == 1


RID = "20261110T100000Z-all"


@given("DP0", "NR2")
def test_recover_closes_an_unfinished_step(scratch):
    """@prd T-416.1"""
    st = scratch
    before = st.LOG(RID)
    r = st.run(f'python DEPLOY recover ORD --run {RID} --step 1 --reply "I checked staging"')
    assert r.exit == 4
    assert r.err == b""
    assert r.stdout_lines == [f"recovered: step 1 run={RID}", f"prd-deploy: failed step=1 run={RID}"]
    after = st.LOG(RID)
    assert after[:len(before)] == before
    assert len(after) == len(before) + 2
    rec, step = after[-2:]
    assert {k: rec.get(k) for k in ("kind", "step", "reply")} == {"kind": "recover", "step": 1,
                                                                    "reply": "I checked staging"}
    assert "at" in rec
    assert {k: step.get(k) for k in ("kind", "step", "env", "result", "reason")} == {
        "kind": "step", "step": 1, "env": "staging", "result": "fail", "reason": "recovered: no result after start"}
    assert "started" in step and step["started"] is None
    assert "ended" in step
    assert "level" not in step


@given("DP0", "NR2")
def test_recover_refusals(scratch):
    """@prd T-416.2"""
    st = scratch
    r1 = st.run(f"python DEPLOY recover ORD --run {RID} --step 1 --reply checked")
    r2 = st.run(f"python DEPLOY recover ORD --run {RID} --step 1 --reply checked")
    r3 = st.run(f"python DEPLOY recover ORD --run {RID} --step 2 --reply checked")
    r4 = st.run(f'python DEPLOY recover ORD --run {RID} --step 1 --reply " "')
    assert r1.exit == 4
    assert r2.exit == 1
    assert r2.stdout_lines == [f"refused: step 1 already has a result in run {RID}",
                               f"prd-deploy: refused step=1 run={RID}"]
    assert r3.exit == 1
    assert r3.stdout_lines == [f"refused: step 2 has no unfinished start in run {RID}",
                               f"prd-deploy: refused step=2 run={RID}"]
    assert (r4.exit, r4.out, r4.err) == (2, b"", b"prd_deploy: the reply is empty\n")
    assert len([x for x in st.LOG(RID) if x.get("kind") == "recover"]) == 1


@given("DP0", "DT4")
def test_recover_names_the_unfinished_level(scratch):
    """@prd T-416.3"""
    st = scratch
    kill_when_started(st, "python DEPLOY run ORD", 2, "smoke")
    r = st.run('python DEPLOY recover ORD --run <RUN> --step 2 --reply "smoke checked"')
    assert r.exit == 4
    assert r.stdout_lines == [f"recovered: step 2 run={st.RUN}", f"prd-deploy: failed step=2 run={st.RUN}"]
    records = st.LOG(st.RUN)
    smoke = [x for x in records if x.get("kind") == "start" and x.get("step") == 2 and x.get("level") == "smoke"]
    assert len(smoke) == 1
    last = records[-1]
    assert {k: last.get(k) for k in ("kind", "step", "env", "level", "result")} == {
        "kind": "step", "step": 2, "env": "staging", "level": "smoke", "result": "fail"}
    assert last.get("started") == smoke[0].get("at")
