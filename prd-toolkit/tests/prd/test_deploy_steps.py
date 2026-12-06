"""Deploy agent steps: Run, Check, tests steps, timeouts and where a run stops (test-cases/deploy.yaml)."""
from __future__ import annotations

import time

import pytest

from deploy_support import KnownFailure, given, must, scratch  # noqa: F401


def _ran_line(st, words: str, prd_env: str, test_env: str = "<unset>") -> str:
    return f"{words} | cwd={st.R} | PRD_ENV={prd_env} | TEST_ENV={test_env} | stdin=''"


@given("DP0", "DX1")
def test_a_run_goes_through_the_shell_with_prd_env(scratch):
    """@prd T-402.1"""
    st = scratch
    r = st.run("python DEPLOY run ORD --until staging", env={"TEST_ENV": "leaked"})
    assert r.exit == 0
    assert st.RAN() == [
        _ran_line(st, "say staging", "staging"),
        _ran_line(st, "ok deploy-staging", "staging"),
        _ran_line(st, "ok check-staging", "staging"),
        _ran_line(st, "ok system-tests", "staging", "staging"),
    ]
    assert st.step_record(r.run_id, 1)["stdout"] == "staging\nok\n"


@given("DP0", "DF1")
def test_a_failed_run_skips_its_check(scratch):
    """@prd T-402.2"""
    st = scratch
    r = st.run("python DEPLOY run ORD --until staging")
    assert r.exit == 4
    rid = r.run_id
    assert r.stdout_lines == [f"run: {rid}", "step 1 agent staging: fail",
                              "rollback: `python3 tools/step.py ok rollback-staging`",
                              f"prd-deploy: failed step=1 run={rid}"]
    ran = st.RAN()
    assert len(ran) == 1 and ran[0].startswith("fail 3 | "), ran
    steps = [x for x in st.LOG(rid) if x.get("kind") == "step"]
    assert len(steps) == 1 and steps[0]["step"] == 1
    one = steps[0]
    assert (one["exit"], one["stdout"], one["stderr"], one["result"]) == (3, "boom\n", "bad\n", "fail")
    assert "check" not in one
    assert not any("check" in x for x in st.LOG(rid) if x.get("kind") == "start")


@given("DP0", "DF4")
def test_a_failed_check_fails_the_step(scratch):
    """@prd T-402.3"""
    st = scratch
    r = st.run("python DEPLOY run ORD --until staging")
    assert r.exit == 4
    lines = r.stdout_lines
    a = lines.index("step 1 agent staging: fail")
    assert f"prd-deploy: failed step=1 run={r.run_id}" in lines[a + 1:]
    one = st.step_record(r.run_id, 1)
    assert (one["exit"], one["result"]) == (0, "fail")
    check = one["check"]
    assert {k: check.get(k) for k in ("command", "exit", "stdout", "stderr")} == {
        "command": "python3 tools/step.py fail 2", "exit": 2, "stdout": "boom\n", "stderr": "bad\n"}


@given("DP0", "DF2")
def test_a_prints_check_with_no_such_line(scratch):
    """@prd T-402.4"""
    st = scratch
    r = st.run("python DEPLOY run ORD --until staging")
    assert r.exit == 4
    assert "step 1 agent staging: fail" in r.stdout_lines
    one = st.step_record(r.run_id, 1)
    assert one["result"] == "fail"
    assert (one["check"]["exit"], one["check"]["stdout"]) == (0, "ok\n")
    assert one["check"]["stderr"] == "no stdout line equals 'done'"


@given("DP0", "DF3", "DHU", must("python DEPLOY confirm ORD --run <RUN> --step 3 --reply a --step 4 --reply b", 0))
def test_a_matches_check_with_no_such_line(scratch):
    """@prd T-402.5"""
    st = scratch
    r = st.run("python DEPLOY resume ORD --run <RUN>")
    assert r.exit == 4
    assert r.stdout_lines == [f"resume: {st.RUN}", "step 4 human production: confirmed ahead",
                              "step 5 agent production: fail", f"prd-deploy: failed step=5 run={st.RUN}"]
    five = st.step_record(st.RUN, 5)
    assert five["result"] == "fail"
    assert five["check"]["exit"] == 0
    assert five["check"]["stderr"] == "no stdout line matches 'x+'"


@pytest.mark.xfail(strict=True, raises=KnownFailure)
@given("DP0", "DF5")
def test_a_prints_text_with_a_quote_is_written_as_it_is(scratch):
    """@prd T-402.6 known-failing E-134"""
    st = scratch
    r = st.run("python DEPLOY run ORD --until staging")
    # symptom: check.stderr ends with the line `no stdout line equals "it's done"`, the text in double quotes
    if r.run_id and (st.logs / f"{r.run_id}.jsonl").is_file():
        ones = st.steps_of(r.run_id, 1)
        cs = ones[0].get("check", {}).get("stderr") if len(ones) == 1 and isinstance(ones[0].get("check"), dict) \
            else None
        if isinstance(cs, str) and cs.splitlines() and cs.splitlines()[-1] == 'no stdout line equals "it\'s done"':
            raise KnownFailure("E-134: check.stderr ends with the text in double quotes")
    assert r.exit == 4
    assert "step 1 agent staging: fail" in r.stdout_lines
    one = st.step_record(r.run_id, 1)
    assert one["result"] == "fail"
    assert (one["check"]["exit"], one["check"]["stdout"]) == (0, "ok\n")
    assert one["check"]["stderr"] == "no stdout line equals 'it's done'"


@given("DP0", "DT3")
def test_a_tests_step_runs_each_level(scratch):
    """@prd T-403.1"""
    st = scratch
    r = st.run("python DEPLOY run ORD --until staging", env={"TEST_ENV": "leaked"})
    assert r.exit == 0
    rid = r.run_id
    assert r.stdout_lines == [f"run: {rid}", "step 1 agent staging: pass", "step 2 agent staging: pass",
                              f"prd-deploy: done step=2 run={rid}"]
    ran = st.RAN()
    assert ran[2:4] == [_ran_line(st, "ok system-tests", "staging", "staging"),
                        _ran_line(st, "ok smoke-tests", "staging", "staging")]
    twos = st.steps_of(rid, 2)
    assert [x.get("level") for x in twos] == ["system", "smoke"]
    assert [x.get("command") for x in twos] == ["python3 tools/step.py ok system-tests",
                                                "python3 tools/step.py ok smoke-tests"]
    assert [x.get("result") for x in twos] == ["pass", "pass"]


@given("DP0", "DT2")
def test_a_failed_level_stops_the_tests_step(scratch):
    """@prd T-403.2"""
    st = scratch
    r = st.run("python DEPLOY run ORD --until staging")
    assert r.exit == 4
    rid = r.run_id
    assert r.stdout_lines == [f"run: {rid}", "step 1 agent staging: pass", "step 2 agent staging: fail",
                              f"prd-deploy: failed step=2 run={rid}"]
    assert not any(line.startswith("ok smoke-tests") for line in st.RAN())
    twos = st.steps_of(rid, 2)
    assert len(twos) == 1
    assert (twos[0].get("level"), twos[0].get("exit"), twos[0].get("result")) == ("system", 6, "fail")
    assert not any(x.get("kind") == "start" and x.get("level") == "smoke" for x in st.LOG(rid))


@given("DP0", "DT1")
def test_a_level_timeout_and_the_timeout_option(scratch):
    """@prd T-404.1"""
    st = scratch
    r1 = st.run("python DEPLOY run ORD --until staging")
    r2 = st.run("python DEPLOY run ORD --until staging --timeout 2")
    for r in (r1, r2):
        assert r.exit == 4
        assert "step 2 agent staging: fail" in r.stdout_lines
    assert st.step_record(r1.run_id, 2, "system")["stderr"] == "timed out after 1 s (the system level's Timeout)"
    assert st.step_record(r1.run_id, 1)["result"] == "pass"
    assert st.step_record(r2.run_id, 2)["stderr"] == "timed out after 2 s (--timeout)"


@given("DP0", "DS1")
def test_a_timeout_kills_the_process_group(scratch):
    """@prd T-404.2"""
    st = scratch
    r = st.run("python DEPLOY run ORD --until staging --timeout 1")
    time.sleep(5)
    assert r.exit == 4
    rid = r.run_id
    assert r.stdout_lines == [f"run: {rid}", "step 1 agent staging: fail",
                              "rollback: `python3 tools/step.py ok rollback-staging`",
                              f"prd-deploy: failed step=1 run={rid}"]
    assert r.ended - r.started <= 10
    one = st.step_record(rid, 1)
    assert (one["stderr"], one["result"]) == ("timed out after 1 s (--timeout)", "fail")
    assert not any("check" in x for x in st.LOG(rid) if x.get("kind") == "start")
    assert not (st.tmp / "late.txt").exists()


@given("DP0", "DS2")
def test_the_default_timeout_is_600_s(scratch):
    """@prd T-404.3"""
    st = scratch
    r = st.run("python DEPLOY run ORD --until staging", timeout=700)
    assert r.exit == 4
    assert "step 1 agent staging: fail" in r.stdout_lines
    assert 600 <= r.ended - r.started <= 640, r.ended - r.started
    assert st.step_record(r.run_id, 1)["stderr"] == "timed out after 600 s (the default)"


@given("DP0")
def test_a_run_stops_at_a_human_step(scratch):
    """@prd T-405.1"""
    st = scratch
    r = st.run("python DEPLOY run ORD")
    assert r.exit == 3
    assert r.err == b""
    rid = r.run_id
    assert r.stdout_lines == [f"run: {rid}", "step 1 agent staging: pass", "step 2 agent staging: pass",
                              "step 3 human production: human", f"prd-deploy: human step=3 run={rid}"]
    ran = st.RAN()
    assert len(ran) == 3 and not any(line.startswith("ok deploy-production") for line in ran)
    last = st.LOG(rid)[-1]
    assert (last.get("kind"), last.get("step"), last.get("result")) == ("step", 3, "human")


@given("DP0", "DF1")
def test_a_failed_step_ends_the_run(scratch):
    """@prd T-405.2"""
    st = scratch
    r = st.run("python DEPLOY run ORD")
    assert r.exit == 4
    assert r.err == b""
    rid = r.run_id
    assert r.stdout_lines == [f"run: {rid}", "step 1 agent staging: fail",
                              "rollback: `python3 tools/step.py ok rollback-staging`",
                              f"prd-deploy: failed step=1 run={rid}"]
    ran = st.RAN()
    assert len(ran) == 1 and ran[0].startswith("fail 3 | "), ran


@given("DP0")
def test_a_run_ends_at_until(scratch):
    """@prd T-405.3"""
    st = scratch
    r = st.run("python DEPLOY run ORD --until staging")
    assert r.exit == 0
    assert r.err == b""
    rid = r.run_id
    assert r.stdout_lines == [f"run: {rid}", "step 1 agent staging: pass", "step 2 agent staging: pass",
                              f"prd-deploy: done step=2 run={rid}"]
