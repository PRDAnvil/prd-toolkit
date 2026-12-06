"""The drift command: its usage, its Drift rows, version and config checks and its tool errors (test-cases/deploy.yaml)."""
from __future__ import annotations

import pytest

from deploy_support import KnownFailure, given, scratch, texts, write  # noqa: F401

V40 = "operations.md:40: drift-version: production runs 0.9.0; Deployed says 1.0.0"
BAD_STAGING = [
    "operations.md:33: drift staging size: not supported (checks are version and config)",
    "operations.md:34: drift staging version: has no command",
    "operations.md:35: drift staging version: the command exited 4",
    "operations.md:36: drift staging version: the command printed nothing",
]


def _ran(st, words: str) -> str:
    return f"{words} | cwd={st.R} | PRD_ENV=staging | TEST_ENV=<unset> | stdin=''"


@given()
def test_drift_usage(scratch):
    """@prd T-427.1"""
    st = scratch
    errors = [st.run("python DRIFT"), st.run("python DRIFT ORD --bogus"), st.run("python DRIFT ORD --env")]
    helps = [st.run("python DRIFT --help"), st.run("python DRIFT -h")]
    for r in errors:
        assert (r.exit, r.out) == (2, b"")
        assert r.stderr_lines and r.stderr_lines[0].startswith("usage: prd_drift.py"), r.stderr
        last = r.stderr_lines[-1]
        assert last.startswith("prd_drift.py") and "error:" in last, r.stderr
    for r in helps:
        assert (r.exit, r.err) == (0, b"")
        assert r.stdout_lines and r.stdout_lines[0].startswith("usage: prd_drift.py"), r.stdout


@given("DP0", "DM5")
def test_drift_refuses_a_bad_prd_folder(scratch):
    """@prd T-427.2"""
    st = scratch
    r1 = st.run("python DRIFT docs/prd")
    r2 = st.run("python DRIFT ORD")
    for r in (r1, r2):
        assert (r.exit, r.out) == (2, b"")
    assert r1.err == f"prd_drift: {st.R}/docs/prd: no prd.md\n".encode("utf-8")
    assert r2.err == (f"prd_drift: {st.R}/docs/prd/orders/prd.md: section 8: the adoption map moved to adoption.md "
                      f"in prd-toolkit 0.3; move the table there and leave \"See adoption.md.\"\n").encode("utf-8")


@given("DP0", "DY1")
def test_drift_refuses_an_environment_with_no_rows(scratch):
    """@prd T-427.3"""
    st = scratch
    r = st.run("python DRIFT ORD --env qa")
    assert (r.exit, r.out) == (2, b"")
    assert r.err == b"prd_drift: no Drift rows for 'qa'; environments with rows: production, staging\n"
    assert not (st.tmp / "ran.log").exists()


@given("DP0", "DY1")
def test_drift_runs_an_introspection_command(scratch):
    """@prd T-428.1"""
    st = scratch
    r = st.run("python DRIFT ORD --env staging", env={"TEST_ENV": "leaked"})
    assert (r.exit, r.out, r.err) == (0, b"", b"")
    assert st.RAN() == [_ran(st, "say 1.0.0")]


CONFIG = [
    V40,
    "operations.md:41: drift-config: production MODE is \"blue\"; config.yaml says \"red\"",
    "operations.md:41: drift-config: production is missing RETRIES; config.yaml says 1",
    "operations.md:41: drift-config: production has EXTRA, which config.yaml does not define",
]


@given("DP0", "DY1")
def test_drift_reports_version_and_config_drift(scratch):
    """@prd T-428.2"""
    st = scratch
    r = st.run("python DRIFT ORD")
    assert r.exit == 1
    assert r.err == b""
    assert r.stdout_lines == CONFIG
    ran = st.RAN()
    assert len(ran) == 2 and ran[0].startswith("say 1.0.0 | ") and ran[1].startswith("say 0.9.0 | "), ran


@given("DP0", "DY2")
def test_drift_tool_errors(scratch):
    """@prd T-428.3"""
    st = scratch
    r = st.run("python DRIFT ORD")
    assert (r.exit, r.out) == (2, b"")
    assert r.stderr_lines == ["operations.md:32: drift-version: production has no Deployed row", *BAD_STAGING,
                              "operations.md:37: drift staging config: contracts/config.yaml does not exist"]


@given("DP0", "DY1")
def test_drift_env_picks_the_rows(scratch):
    """@prd T-429.1"""
    st = scratch
    r1 = st.run("python DRIFT ORD --env staging")
    r2 = st.run("python DRIFT ORD --env production")
    assert (r1.exit, r1.out) == (0, b"")
    assert r2.exit == 1
    assert r2.stdout_lines and r2.stdout_lines[0] == V40


@given("DP0", "DY2")
def test_drift_version_with_no_deployed_row(scratch):
    """@prd T-429.2"""
    r = scratch.run("python DRIFT ORD --env production")
    assert r.exit == 1
    assert r.err == b""
    assert r.stdout_lines == ["operations.md:32: drift-version: production has no Deployed row"]


@given("DP0", "DY1")
def test_drift_config_lines(scratch):
    """@prd T-430.1"""
    r = scratch.run("python DRIFT ORD --env production")
    assert r.exit == 1
    assert r.err == b""
    assert r.stdout_lines == CONFIG


@given("DP0", "DY1", write("tools/prod.json", texts()["prod_json_bool"]))
def test_drift_config_compares_json_values(scratch):
    """@prd T-430.2"""
    r = scratch.run("python DRIFT ORD --env production")
    assert r.exit == 1
    assert r.err == b""
    assert r.stdout_lines == [V40, "operations.md:41: drift-config: production RETRIES is true; config.yaml says 1"]


@given("DP0", "DY2")
def test_drift_tool_errors_for_one_environment(scratch):
    """@prd T-431.1"""
    st = scratch
    r = st.run("python DRIFT ORD --env staging")
    assert (r.exit, r.out) == (2, b"")
    assert r.stderr_lines == [*BAD_STAGING, "operations.md:37: drift staging config: contracts/config.yaml does not exist"]
    assert st.RAN() == [_ran(st, "fail 4"), _ran(st, "say")]


@given("DP0", "DY2", write("ORD/contracts/config.yaml", texts()["config_yaml"]))
def test_drift_config_output_that_is_not_an_object(scratch):
    """@prd T-431.2"""
    r = scratch.run("python DRIFT ORD --env staging")
    assert (r.exit, r.out) == (2, b"")
    assert r.stderr_lines and r.stderr_lines[-1] == ("operations.md:37: drift staging config: the output is not a "
                                                     "JSON object")


@given("DP0", "DY3")
def test_drift_introspection_timeout(scratch):
    """@prd T-431.3"""
    r = scratch.run("python DRIFT ORD", timeout=200)
    assert (r.exit, r.out) == (2, b"")
    assert r.err == b"operations.md:32: drift staging version: timed out after 120 s\n"
    assert 120 <= r.ended - r.started <= 140, r.ended - r.started


@pytest.mark.xfail(strict=True, raises=KnownFailure)
@given("DP0", "DY4")
def test_drift_schema_row_is_not_supported(scratch):
    """@prd T-431.4 known-failing E-133"""
    st = scratch
    r = st.run("python DRIFT ORD --env staging")
    # symptom: the stderr line ends `not supported (schema drift arrives in prd-toolkit 0.6)`
    if any(line.endswith("not supported (schema drift arrives in prd-toolkit 0.6)") for line in r.stderr_lines):
        raise KnownFailure("E-133: the stderr line ends `not supported (schema drift arrives in prd-toolkit 0.6)`")
    assert (r.exit, r.out) == (2, b"")
    assert r.stderr_lines == ["operations.md:32: drift staging schema: not supported (checks are version and config)"]
    assert st.RAN() == []


@pytest.mark.xfail(strict=True, raises=KnownFailure)
@given("DP0", "DY5")
def test_drift_config_file_that_is_not_a_mapping(scratch):
    """@prd T-431.5 known-failing E-136"""
    r = scratch.run("python DRIFT ORD --env staging")
    # symptom: the line for row 37 ends `contracts/config.yaml does not exist`
    if any(line.startswith("operations.md:37:") and line.endswith("contracts/config.yaml does not exist")
           for line in r.stderr_lines):
        raise KnownFailure("E-136: the line for row 37 ends `contracts/config.yaml does not exist`")
    assert (r.exit, r.out) == (2, b"")
    assert r.stderr_lines == [*BAD_STAGING, "operations.md:37: drift staging config: contracts/config.yaml is not a "
                                            "mapping"]
