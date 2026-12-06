"""Deploy locks: the repository lock and the run's own lock (test-cases/deploy.yaml)."""
from __future__ import annotations

from deploy_support import HOLD, given, scratch, status_files  # noqa: F401

BUSY = "refused: another prd_deploy command is running in this repository"
LOGS3 = ["20261110T090000Z-all.jsonl", "20261110T100000Z-all.jsonl", "20261111T090000Z-all.jsonl"]


@given("DP0", "NR1", "NR2", "NR3", HOLD("LOGS/.active"))
def test_the_repository_lock_refuses_every_writing_command(scratch):
    """@prd T-418.1"""
    st = scratch
    logs = {name: (st.logs / name).read_bytes() for name in LOGS3}
    ops = (st.ord / "operations.md").read_bytes()
    r1 = st.run("python DEPLOY run ORD")
    r2 = st.run("python DEPLOY resume ORD --run 20261111T090000Z-all")
    r3 = st.run("python DEPLOY rollback ORD --run 20261110T090000Z-all --step 1")
    r4 = st.run("python DEPLOY recover ORD --run 20261110T100000Z-all --step 1 --reply a")
    r5 = st.run("python DEPLOY record ORD --env staging --commit <H> --reply a")
    for r in (r1, r2, r3, r4, r5):
        assert r.exit == 1
    assert r1.stdout_lines == [BUSY, "prd-deploy: refused step=0 run=none"]
    assert r2.stdout_lines == [BUSY, "prd-deploy: refused step=0 run=20261111T090000Z-all"]
    assert r3.stdout_lines == [BUSY, "prd-deploy: refused step=1 run=20261110T090000Z-all"]
    assert r4.stdout_lines == [BUSY, "prd-deploy: refused step=1 run=20261110T100000Z-all"]
    assert (r5.out, r5.err) == (b"", b"prd_deploy: another prd_deploy command is running in this repository\n")
    assert st.jsonl() == LOGS3
    for name, data in logs.items():
        assert (st.logs / name).read_bytes() == data, name
    assert (st.ord / "operations.md").read_bytes() == ops
    assert not (st.tmp / "ran.log").exists()


@given("DP0", "NR3", HOLD("LOGS/20261111T090000Z-all.jsonl"))
def test_the_run_lock_refuses_a_second_command_on_the_run(scratch):
    """@prd T-418.2"""
    st = scratch
    rid = "20261111T090000Z-all"
    r1 = st.run(f"python DEPLOY confirm ORD --run {rid} --step 2 --reply a")
    r2 = st.run(f"python DEPLOY resume ORD --run {rid}")
    assert (r1.exit, r1.out, r1.err) == (2, b"", b"prd_deploy: another prd_deploy command is working on this run\n")
    assert r2.exit == 1
    assert r2.stdout_lines == ["refused: another prd_deploy command is working on this run",
                               f"prd-deploy: refused step=0 run={rid}"]
    assert (st.logs / f"{rid}.jsonl").read_bytes() == status_files()["log_human"].encode("utf-8")


@given("DP0")
def test_the_locks_are_released(scratch):
    """@prd T-418.3"""
    st = scratch
    r1 = st.run("python DEPLOY run ORD")
    assert r1.exit == 3
    rid = r1.run_id
    r2 = st.run("python DEPLOY run ORD --until staging")
    assert r2.exit == 0
    assert r2.stdout_lines and r2.stdout_lines[0].startswith("run: ")
    r3 = st.run(f'python DEPLOY confirm ORD --run {rid} --step 3 --reply "deploy production"')
    assert r3.exit == 0
