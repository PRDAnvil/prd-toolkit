"""Deploy on a format-2 PRD whose change has not landed: pre-flight, the header's version, resume, record, the close's
check and drift name the change number (test-cases/deploy.yaml, step DK2)."""
from __future__ import annotations

from deploy_support import DC, DK2_ROW, commit, given, must, replace, scratch, texts  # noqa: F401

OPS = "ORD/operations.md"
STAGING_ROW = "| staging | 1.0.0 | 1234567 | 2026-12-01 | 20261201T090000Z-staging |"
STAGING_ROW_CH = "| staging | CH-004 | 1234567 | 2026-12-01 | 20261201T090000Z-staging |"
SAYS_100 = "| staging | version | `python3 tools/step.py say 1.0.0` |"


def _frontmatter(st) -> list[str]:
    lines = (st.ord / "prd.md").read_bytes().decode("utf-8").split("\n")
    assert lines and lines[0] == "---" and "---" in lines[1:], "ORD/prd.md has no frontmatter"
    return lines[1:lines.index("---", 1)]


# -- FR-400 --

@given("DP0", "DK2")
def test_a_production_run_needs_a_landed_version(scratch):
    """@prd T-400.3"""
    st = scratch
    r1 = st.run("python DEPLOY run ORD")
    r2 = st.run("python DEPLOY run ORD --until staging")
    assert r1.exit == 1, r1.stdout
    assert r1.err == b""
    assert r1.stdout_lines == [
        "refused: §14 row 2 (CH-004) has not landed; a production run needs a landed version: run prd change land",
        "prd-deploy: refused step=0 run=none",
    ]
    assert r2.exit == 0, r2.stdout
    rid = r2.run_id
    assert rid, r2.stdout
    assert st.jsonl() == [f"{rid}.jsonl"]


# -- FR-401 --

@given("DP0", "DK2")
def test_the_header_names_the_change_number(scratch):
    """@prd T-401.5"""
    st = scratch
    r = st.run("python DEPLOY run ORD --until staging")
    assert r.exit == 0, r.stdout
    header = st.LOG(r.run_id)[0]
    assert header.get("kind") == "header"
    assert header.get("version") == "CH-004"
    assert "version: 1.0.0" in _frontmatter(st)


@given("DP0", "DK2", "DST", DC("| staging | CH-004 | <H7> | <D> | <RUN> |"))
def test_the_close_row_names_the_change_number(scratch):
    """@prd T-401.6"""
    r = scratch.run("python DEPLOY check ORD --run <RUN> --diff <H>..HEAD")
    assert (r.exit, r.out, r.err) == (0, b"", b"")


@given("DP0", "DK2", "DST", DC("ROW(staging)"))
def test_a_close_row_of_the_frontmatter_version_is_refused(scratch):
    """@prd T-401.7"""
    r = scratch.run("python DEPLOY check ORD --run <RUN> --diff <H>..HEAD")
    assert r.exit == 1
    assert r.stdout_lines == ["Deployed staging: version 1.0.0, the run deployed CH-004"]


# -- FR-411 --

def _staging_approval(st):
    st.set_line(OPS, 18, "3. Approve staging (actor: human) (env: staging)")
    st.commit("staging approval")


_staging_approval.__name__ = "staging_approval"


@given("DP0", "DK2", _staging_approval, must("python DEPLOY run ORD --until staging", 3),
       must('python DEPLOY confirm ORD --run <RUN> --step 3 --reply "deploy production"', 0))
def test_resume_compares_the_change_number(scratch):
    """@prd T-411.3"""
    st = scratch
    r = st.run("python DEPLOY resume ORD --run <RUN>")
    assert r.exit == 0, r.stdout
    assert r.err == b""
    assert r.stdout_lines == [f"resume: {st.RUN}", f"prd-deploy: done step=3 run={st.RUN}"]
    assert st.LOG(st.RUN)[0].get("version") == "CH-004"


# -- FR-420 --

@given("DP0", "DK2")
def test_a_by_hand_record_names_the_change_number(scratch):
    """@prd T-420.3"""
    st = scratch
    H = st.H
    r = st.run("python DEPLOY record ORD --env staging --commit <H> --reply a")
    assert r.exit == 0, r.stdout
    id1 = r.record_id
    assert id1, r.stdout
    d1 = st.D_of(id1)
    header = st.LOG(id1)[0]
    assert (header.get("kind"), header.get("by"), header.get("version")) == ("header", "hand", "CH-004")
    ops = texts()["operations"]
    assert (st.ord / "operations.md").read_bytes().decode("utf-8") == (
        ops[:-1] + "\n\n## Deployed\n\n| Environment | PRD version | Commit | Date | Run |\n|---|---|---|---|---|\n"
        + f"| staging | CH-004 | {H[:7]} | {d1} | {id1} |\n")


# -- FR-429 --

@given("DP0", "DY1", replace(OPS, STAGING_ROW, STAGING_ROW_CH),
       replace(OPS, SAYS_100, "| staging | version | `python3 tools/step.py say CH-004` |"), commit("change number"))
def test_drift_compares_a_change_number(scratch):
    """@prd T-429.3"""
    r = scratch.run("python DRIFT ORD --env staging")
    assert (r.exit, r.out) == (0, b"")


@given("DP0", "DK2", "DY1", replace("ORD/prd.md", DK2_ROW, "| 1.1.0" + DK2_ROW[len("| (minor)"):]),
       replace(OPS, STAGING_ROW, STAGING_ROW_CH),
       replace(OPS, SAYS_100, "| staging | version | `python3 tools/step.py say 1.1.0` |"), commit("landed elsewhere"))
def test_drift_never_takes_the_version_section_14_gives(scratch):
    """@prd T-429.4"""
    r = scratch.run("python DRIFT ORD --env staging")
    assert r.exit == 1
    assert r.out == b"operations.md:39: drift-version: staging runs 1.1.0; Deployed says CH-004\n"
