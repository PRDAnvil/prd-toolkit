"""Deploy run ids, the log header and the log's records (test-cases/deploy.yaml)."""
from __future__ import annotations

import datetime as dt
import re

from deploy_support import ORD, given, is_iso_utc, only_keys, runbook_digest, scratch  # noqa: F401


def _utc(run_id: str) -> dt.datetime:
    return dt.datetime.strptime(run_id[:16], "%Y%m%dT%H%M%SZ").replace(tzinfo=dt.timezone.utc)


@given("DP0")
def test_run_ids_and_their_logs(scratch):
    """@prd T-401.1"""
    st = scratch
    r1 = st.run("python DEPLOY run ORD --until staging")
    r2 = st.run("python DEPLOY run ORD --until production")
    for r in (r1, r2):
        assert r.stdout_lines and r.stdout_lines[0].startswith("run: "), r.stdout
    assert r1.exit == 0
    assert r2.exit == 3
    id1, id2 = r1.run_id, r2.run_id
    assert re.fullmatch(r"\d{8}T\d{6}Z-staging", id1), id1
    start = dt.datetime.fromtimestamp(int(r1.started), dt.timezone.utc)
    end = dt.datetime.fromtimestamp(r1.ended, dt.timezone.utc)
    assert start <= _utc(id1) <= end, (start, id1, end)
    assert re.fullmatch(r"\d{8}T\d{6}Z-production(-\d+)?", id2), id2
    for rid in (id1, id2):
        assert (st.logs / f"{rid}.jsonl").is_file()
        records = st.LOG(rid)
        assert records[0].get("kind") == "header"


def _crowd(st):
    """Create LOGS and an empty LOGS/<T>-staging.jsonl for each second T from 2 s before to 30 s after now."""
    now = dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
    st.logs.mkdir(parents=True, exist_ok=True)
    st.window = []
    for k in range(-2, 31):
        t = (now + dt.timedelta(seconds=k)).strftime("%Y%m%dT%H%M%SZ")
        st.window.append(t)
        (st.logs / f"{t}-staging.jsonl").write_bytes(b"")


_crowd.__name__ = "crowd"


@given("DP0", _crowd)
def test_a_taken_id_gets_dash_two(scratch):
    """@prd T-401.2"""
    st = scratch
    assert len(st.window) == 33
    r = st.run("python DEPLOY run ORD --until staging")
    assert r.exit == 0
    rid = r.run_id
    hits = [t for t in st.window if rid == f"{t}-staging-2"]
    assert len(hits) == 1, rid
    assert st.LOG(rid)[0]["run"] == rid
    assert (st.logs / f"{hits[0]}-staging.jsonl").read_bytes() == b""


@given("DP0")
def test_the_log_header(scratch):
    """@prd T-401.3"""
    st = scratch
    digest = runbook_digest(st.ord)
    head = st.git("rev-parse", "HEAD").rstrip("\n")
    r1 = st.run("python DEPLOY run ORD --until staging")
    r2 = st.run("python DEPLOY run ORD")
    assert r1.exit == 0
    assert r2.exit == 3
    for r, until in ((r1, "staging"), (r2, None)):
        header = st.LOG(r.run_id)[0]
        only_keys(header, ["kind", "run", "head", "prd", "runbook", "version", "until", "started"])
        assert header["kind"] == "header"
        assert header["run"] == r.run_id
        assert header["head"] == head
        assert header["prd"] == "docs/prd/orders"
        assert header["version"] == "1.0.0"
        assert is_iso_utc(header["started"]), header["started"]
        assert header["until"] == until
        assert header["runbook"] == digest


@given("DP0", "DHU")
def test_the_log_is_utf8_json_lines(scratch):
    """@prd T-401.4"""
    st = scratch
    r = st.run('python DEPLOY confirm ORD --run <RUN> --step 3 --reply "déployer production"')
    assert r.exit == 0
    data = (st.logs / f"{st.RUN}.jsonl").read_bytes()
    text = data.decode("utf-8")
    assert text.endswith("\n")
    import json
    for line in text.split("\n")[:-1]:
        assert isinstance(json.loads(line), dict), line
    last = data.split(b"\n")[-2]
    assert "déployer production".encode("utf-8") in last
    assert b"\\u00e9" not in last


@given("DP0")
def test_start_records(scratch):
    """@prd T-406.1"""
    st = scratch
    r = st.run("python DEPLOY run ORD --until staging")
    assert r.exit == 0
    records = st.LOG(r.run_id)
    assert [x.get("kind") for x in records] == ["header", "start", "start", "step", "start", "step"]
    starts = [x for x in records if x.get("kind") == "start"]
    want = [
        {"kind": "start", "step": 1, "env": "staging", "command": "python3 tools/step.py ok deploy-staging"},
        {"kind": "start", "step": 1, "env": "staging", "command": "python3 tools/step.py ok check-staging",
         "check": True},
        {"kind": "start", "step": 2, "env": "staging", "level": "system",
         "command": "python3 tools/step.py ok system-tests"},
    ]
    for got, exp in zip(starts, want):
        only_keys(got, [*exp, "at"])
        assert {k: got[k] for k in exp} == exp
        assert is_iso_utc(got["at"]), got["at"]


@given("DP0")
def test_step_records(scratch):
    """@prd T-406.2"""
    st = scratch
    r = st.run("python DEPLOY run ORD --until staging")
    assert r.exit == 0
    one = st.step_record(r.run_id, 1)
    only_keys(one, ["kind", "step", "env", "actor", "command", "started", "exit", "stdout", "stderr", "check",
                    "result", "ended"])
    assert (one["kind"], one["step"], one["env"], one["actor"]) == ("step", 1, "staging", "agent")
    assert one["command"] == "python3 tools/step.py ok deploy-staging"
    assert (one["exit"], one["stdout"], one["stderr"]) == (0, "ok\n", "")
    check = one["check"]
    assert {k: check.get(k) for k in ("command", "exit", "stdout", "stderr")} == {
        "command": "python3 tools/step.py ok check-staging", "exit": 0, "stdout": "ok\n", "stderr": ""}
    assert all(k in check for k in ("command", "exit", "stdout", "stderr"))
    assert one["result"] == "pass"
    two = st.step_record(r.run_id, 2)
    only_keys(two, ["kind", "step", "env", "actor", "level", "command", "started", "exit", "stdout", "stderr",
                    "result", "ended"])
    assert (two["level"], two["exit"], two["stdout"], two["result"]) == ("system", 0, "ok\n", "pass")


@given("DP0", "DB1")
def test_output_is_cut_to_4096_characters(scratch):
    """@prd T-406.3"""
    st = scratch
    r = st.run("python DEPLOY run ORD --until staging")
    assert r.exit == 0
    one = st.step_record(r.run_id, 1)
    assert one["stdout"] == "x" * 4096
    assert one["stderr"] == "y" * 4096


@given("DP0")
def test_the_human_step_record(scratch):
    """@prd T-406.4"""
    st = scratch
    r = st.run("python DEPLOY run ORD")
    assert r.exit == 3
    last = st.LOG(r.run_id)[-1]
    only_keys(last, ["kind", "step", "env", "actor", "command", "exit", "stdout", "stderr", "started", "ended",
                     "result"])
    assert (last["kind"], last["step"], last["env"], last["actor"]) == ("step", 3, "production", "human")
    assert last["command"] is None and last["exit"] is None
    assert (last["stdout"], last["stderr"]) == ("", "")
    assert is_iso_utc(last["started"]) and is_iso_utc(last["ended"]), last
    assert last["result"] == "human"
