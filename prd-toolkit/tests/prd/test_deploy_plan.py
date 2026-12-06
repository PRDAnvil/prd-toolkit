"""Deploy plan, --until and the runbook grammar (test-cases/deploy.yaml)."""
from __future__ import annotations

from deploy_support import HOLD, append, given, scratch  # noqa: F401  (scratch is a fixture)

STEP1 = "1 agent staging: Deploy to staging — python3 tools/step.py ok deploy-staging"
PLAN = [
    STEP1,
    "2 agent staging: System tests on staging — tests system",
    "3 human production: Approve production",
    "4 human production: Confirm the backup",
    "5 agent production: Deploy to production — python3 tools/step.py ok deploy-production",
]


@given("DP0")
def test_plan_lists_every_step(scratch):
    """@prd T-396.1"""
    r = scratch.run("python DEPLOY plan ORD")
    assert r.exit == 0
    assert r.err == b""
    assert r.stdout_lines == PLAN


@given("DP0", "DT3")
def test_plan_stops_at_until(scratch):
    """@prd T-396.2"""
    st = scratch
    two = "2 agent staging: System tests on staging — tests system, smoke"
    r1 = st.run("python DEPLOY plan ORD --until staging")
    r2 = st.run("python DEPLOY plan ORD --until production")
    for r in (r1, r2):
        assert (r.exit, r.err) == (0, b"")
    assert r1.stdout_lines == [STEP1, two]
    assert r2.stdout_lines == [STEP1, two, *PLAN[2:]]


@given("DP0", "NL1", append("src/app.py", "y = 2"), HOLD("LOGS/.active"))
def test_plan_takes_no_lock_and_runs_nothing(scratch):
    """@prd T-396.3"""
    st = scratch
    r = st.run("python DEPLOY plan ORD")
    assert r.exit == 0
    assert r.err == b""
    assert r.stdout_lines and r.stdout_lines[0] == STEP1
    assert st.jsonl() == []
    assert not (st.tmp / "ran.log").exists()


@given("DP0")
def test_until_names_an_environment_with_no_step(scratch):
    """@prd T-397.1"""
    st = scratch
    for cmd in ("python DEPLOY plan ORD --until qa", "python DEPLOY run ORD --until qa"):
        r = st.run(cmd)
        assert (r.exit, r.out) == (2, b""), cmd
        assert r.err == b"prd_deploy: no step runs on qa; environments with steps: staging, production\n", cmd
    assert st.jsonl() == []


@given("DP0", "DM4")
def test_until_would_include_a_production_step(scratch):
    """@prd T-397.2"""
    st = scratch
    for cmd in ("python DEPLOY plan ORD --until staging", "python DEPLOY run ORD --until staging"):
        r = st.run(cmd)
        assert (r.exit, r.out) == (2, b""), cmd
        assert r.err == b"prd_deploy: --until staging would include production step 3\n", cmd
    assert not (st.tmp / "ran.log").exists()


@given("DP0", "DM3")
def test_a_prd_with_no_runbook_steps(scratch):
    """@prd T-397.3"""
    st = scratch
    for cmd in ("python DEPLOY plan ORD", "python DEPLOY run ORD"):
        r = st.run(cmd)
        assert (r.exit, r.out, r.err) == (2, b"", b"prd_deploy: the PRD has no runbook steps\n"), cmd


GRAMMAR = b"prd_deploy: step 1 does not match the runbook grammar; run prd_lint\n"


@given("DP0", "DM1")
def test_a_step_with_no_env(scratch):
    """@prd T-397.4"""
    st = scratch
    for cmd in ("python DEPLOY plan ORD", "python DEPLOY run ORD"):
        r = st.run(cmd)
        assert (r.exit, r.out, r.err) == (2, b"", GRAMMAR), cmd


@given("DP0", "DM2")
def test_a_run_with_no_backticks(scratch):
    """@prd T-397.5"""
    st = scratch
    for cmd in ("python DEPLOY plan ORD", "python DEPLOY run ORD --until staging"):
        r = st.run(cmd)
        assert (r.exit, r.out, r.err) == (2, b"", GRAMMAR), cmd


@given("DP0", "DM2", append("src/app.py", "y = 2"), HOLD("LOGS/.active"))
def test_the_grammar_refusal_comes_first(scratch):
    """@prd T-397.6"""
    st = scratch
    r = st.run("python DEPLOY run ORD")
    assert (r.exit, r.out, r.err) == (2, b"", GRAMMAR)
    assert st.jsonl() == []
