"""Deploy CLI refusals: missing packages, usage errors, the PRD folder and run ids (test-cases/deploy.yaml)."""
from __future__ import annotations

import subprocess

from deploy_support import SetupError, deploy_env, given, scratch, write  # noqa: F401  (scratch is a fixture)

MISSING = ("{0}: missing Python package 'pyyaml'. Run with: uv run --script {0}.py …, "
           "or: pip install pyyaml sqlglot openapi-spec-validator\n")


def _venv(st):
    """Create a virtual environment with `python3 -m venv <tmp>/venv` (no packages installed)."""
    proc = subprocess.run(["python3", "-m", "venv", str(st.tmp / "venv")], cwd=st.tmp, env=deploy_env(),
                          capture_output=True)
    if proc.returncode != 0:
        raise SetupError(f"python3 -m venv exited {proc.returncode}: {proc.stderr.decode('utf-8', 'replace')}")


_venv.__name__ = "venv"


@given(_venv)
def test_deploy_names_missing_pyyaml(scratch):
    """@prd T-393.1"""
    st = scratch
    for cmd in ("<tmp>/venv/bin/python DEPLOY --help", "<tmp>/venv/bin/python DEPLOY plan ORD"):
        r = st.run(cmd, env={"LC_ALL": "C.UTF-8"})
        assert r.exit == 2, cmd
        assert r.out == b"", cmd
        assert r.err == MISSING.format("prd_deploy").encode("utf-8"), cmd


@given(_venv)
def test_drift_names_missing_pyyaml(scratch):
    """@prd T-393.2"""
    st = scratch
    for cmd in ("<tmp>/venv/bin/python DRIFT --help", "<tmp>/venv/bin/python DRIFT ORD"):
        r = st.run(cmd, env={"LC_ALL": "C.UTF-8"})
        assert r.exit == 2, cmd
        assert r.out == b"", cmd
        assert r.err == MISSING.format("prd_drift").encode("utf-8"), cmd


@given("DP0")
def test_deploy_usage_errors(scratch):
    """@prd T-394.1"""
    st = scratch
    runs = [
        "python DEPLOY",
        "python DEPLOY frobnicate ORD",
        "python DEPLOY plan",
        "python DEPLOY resume ORD",
        "python DEPLOY confirm ORD --run x --step 3",
        "python DEPLOY rollback ORD --run x",
        "python DEPLOY recover ORD --run x --step 1",
        "python DEPLOY record ORD --env staging --commit HEAD",
        "python DEPLOY check ORD --run x",
        "python DEPLOY confirm ORD --run x --step three --reply a",
        "python DEPLOY run ORD --timeout soon",
        "python DEPLOY plan ORD --timeout 5",
    ]
    for cmd in runs:
        r = st.run(cmd)
        assert r.exit == 2, cmd
        assert r.out == b"", cmd
        assert r.stderr_lines and r.stderr_lines[0].startswith("usage: prd_deploy.py"), (cmd, r.stderr)
        last = r.stderr_lines[-1]
        assert last.startswith("prd_deploy.py") and "error:" in last, (cmd, r.stderr)
    assert not st.logs.exists()


@given()
def test_deploy_help(scratch):
    """@prd T-394.2"""
    st = scratch
    for cmd in ("python DEPLOY --help", "python DEPLOY -h", "python DEPLOY plan --help", "python DEPLOY run -h",
                "python DEPLOY check --help"):
        r = st.run(cmd)
        assert r.exit == 0, cmd
        assert r.err == b"", cmd
        assert r.stdout_lines and r.stdout_lines[0].startswith("usage: prd_deploy.py"), (cmd, r.stdout)


@given()
def test_deploy_refuses_a_timeout_below_one(scratch):
    """@prd T-394.3"""
    st = scratch
    for cmd in ("python DEPLOY run nowhere --timeout 0", "python DEPLOY resume nowhere --run x --timeout 0",
                "python DEPLOY rollback nowhere --run x --step 1 --timeout -3"):
        r = st.run(cmd)
        assert r.exit == 2, cmd
        assert r.out == b"", cmd
        assert r.err == b"prd_deploy: --timeout must be at least 1\n", cmd


@given("DP0")
def test_deploy_refuses_a_folder_with_no_prd_md(scratch):
    """@prd T-395.1"""
    st = scratch
    want = f"prd_deploy: {st.R}/docs/prd: no prd.md\n".encode("utf-8")
    for cmd in ("python DEPLOY plan docs/prd", "python DEPLOY run docs/prd",
                "python DEPLOY check docs/prd --run x --diff a..b"):
        r = st.run(cmd)
        assert (r.exit, r.out, r.err) == (2, b"", want), cmd


@given("DP0", "DM5")
def test_deploy_refuses_an_old_adoption_map(scratch):
    """@prd T-395.2"""
    st = scratch
    want = (f"prd_deploy: {st.R}/docs/prd/orders/prd.md: section 8: the adoption map moved to adoption.md in "
            f"prd-toolkit 0.3; move the table there and leave \"See adoption.md.\"\n").encode("utf-8")
    for cmd in ("python DEPLOY plan ORD", "python DEPLOY run ORD",
                "python DEPLOY record ORD --env staging --commit HEAD --reply x", "python DEPLOY resume ORD --run x"):
        r = st.run(cmd)
        assert (r.exit, r.out, r.err) == (2, b"", want), cmd
    assert st.jsonl() == []


@given("DP0")
def test_deploy_refuses_a_run_id_that_is_a_path(scratch):
    """@prd T-417.1"""
    st = scratch
    for cmd in ("python DEPLOY resume ORD --run ../x", "python DEPLOY confirm ORD --run ../x --step 3 --reply a",
                "python DEPLOY rollback ORD --run ../x --step 1",
                "python DEPLOY recover ORD --run ../x --step 1 --reply a",
                "python DEPLOY check ORD --run ../x --diff HEAD..HEAD"):
        r = st.run(cmd)
        assert (r.exit, r.out, r.err) == (2, b"", b"prd_deploy: not a run id: '../x'\n"), cmd


@given("DP0")
def test_deploy_refuses_a_run_with_no_log(scratch):
    """@prd T-417.2"""
    st = scratch
    rid = "20990101T000000Z-all"
    for cmd in (f"python DEPLOY resume ORD --run {rid}", f"python DEPLOY confirm ORD --run {rid} --step 3 --reply a",
                f"python DEPLOY rollback ORD --run {rid} --step 1",
                f"python DEPLOY recover ORD --run {rid} --step 1 --reply a",
                f"python DEPLOY check ORD --run {rid} --diff HEAD..HEAD"):
        r = st.run(cmd)
        assert (r.exit, r.out, r.err) == (2, b"", f"prd_deploy: no log for run {rid}\n".encode()), cmd
    assert not (st.logs / f"{rid}.jsonl").exists()


@given("DP0", "NR4", write(".git/prd-toolkit/deploys/20261113T090000Z-all.jsonl", '{"kind": "step", "step": 1}\n'))
def test_deploy_names_a_corrupt_log(scratch):
    """@prd T-417.3"""
    st = scratch
    bad = "prd_deploy: internal error: CorruptLog: cannot read the log of run 20261112T090000Z-all: "
    for cmd in ("python DEPLOY resume ORD --run 20261112T090000Z-all",
                "python DEPLOY confirm ORD --run 20261112T090000Z-all --step 1 --reply a",
                "python DEPLOY check ORD --run 20261112T090000Z-all --diff HEAD..HEAD"):
        r = st.run(cmd)
        assert r.exit == 2 and r.out == b"", cmd
        assert len(r.stderr_lines) == 1 and r.stderr_lines[0].startswith(bad), (cmd, r.stderr)
    r = st.run("python DEPLOY resume ORD --run 20261113T090000Z-all")
    assert (r.exit, r.out) == (2, b"")
    assert r.err == b"prd_deploy: internal error: CorruptLog: the log of run 20261113T090000Z-all has no header\n"


_OTHER = ('{"kind": "header", "run": "20261120T090000Z-all", "prd": "docs/prd/other", "version": "1.0.0"}\n'
          '{"kind": "step", "step": 2, "env": "production", "actor": "human", "result": "human"}\n')


@given("DP0", write(".git/prd-toolkit/deploys/20261120T090000Z-all.jsonl", _OTHER))
def test_deploy_refuses_a_run_of_another_prd(scratch):
    """@prd T-417.4"""
    st = scratch
    rid = "20261120T090000Z-all"
    log = st.logs / f"{rid}.jsonl"
    before = log.read_bytes()
    refused = f"refused: run {rid} is for docs/prd/other, not docs/prd/orders"
    r1 = st.run(f"python DEPLOY resume ORD --run {rid}")
    r2 = st.run(f"python DEPLOY confirm ORD --run {rid} --step 2 --reply a")
    r3 = st.run(f"python DEPLOY rollback ORD --run {rid} --step 2")
    r4 = st.run(f"python DEPLOY recover ORD --run {rid} --step 2 --reply a")
    r5 = st.run(f"python DEPLOY check ORD --run {rid} --diff <H>..<H>")
    for r in (r1, r3, r4):
        assert r.exit == 1
        assert r.stdout_lines == [refused, f"prd-deploy: refused step=2 run={rid}"]
    assert (r2.exit, r2.out) == (2, b"")
    assert r2.err == f"prd_deploy: run {rid} is for docs/prd/other, not docs/prd/orders\n".encode()
    assert r5.exit == 1
    assert r5.stdout_lines == [refused]
    assert log.read_bytes() == before


_NOPRD = ('{"kind": "header", "run": "20261121T090000Z-all", "version": "1.0.0"}\n'
          '{"kind": "step", "step": 2, "env": "production", "actor": "human", "result": "human"}\n')


@given("DP0", write(".git/prd-toolkit/deploys/20261121T090000Z-all.jsonl", _NOPRD))
def test_deploy_refuses_a_log_that_names_no_prd(scratch):
    """@prd T-417.5"""
    st = scratch
    rid = "20261121T090000Z-all"
    r = st.run(f"python DEPLOY resume ORD --run {rid}")
    assert r.exit == 1
    assert r.stdout_lines == [f"refused: run {rid}'s log names no PRD folder; start a new run",
                              f"prd-deploy: refused step=2 run={rid}"]
