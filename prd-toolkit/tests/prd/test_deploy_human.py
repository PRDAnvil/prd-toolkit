"""Deploy human steps: confirm, resume and the refusals of resume (test-cases/deploy.yaml)."""
from __future__ import annotations

import pytest

from deploy_support import (DE, DE2, KnownFailure, append, commit, git, given, is_iso_utc,  # noqa: F401
                            kill_when_started, must, only_keys, scratch)


@given("DP0", "DHU")
def test_confirm_records_the_reply(scratch):
    """@prd T-407.1"""
    st = scratch
    r = st.run('python DEPLOY confirm ORD --run <RUN> --step 3 --reply "deploy production"')
    assert r.exit == 0
    assert r.err == b""
    assert r.stdout_lines == [f"confirmed: step 3 run={st.RUN}"]
    last = st.LOG(st.RUN)[-1]
    only_keys(last, ["kind", "step", "reply", "at"])
    assert (last["kind"], last["step"], last["reply"]) == ("confirm", 3, "deploy production")
    assert is_iso_utc(last["at"]), last["at"]
    assert len(st.RAN()) == 3


@given("DP0", "DHU")
def test_confirm_covers_consecutive_steps(scratch):
    """@prd T-408.1"""
    st = scratch
    r = st.run('python DEPLOY confirm ORD --run <RUN> --step 3 --reply "deploy production" --step 4 '
               '--reply "backup ok"')
    assert r.exit == 0
    assert r.stdout_lines == [f"confirmed: step 3, 4 run={st.RUN}"]
    a, b = st.LOG(st.RUN)[-2:]
    only_keys(a, ["kind", "step", "reply", "at"])
    only_keys(b, ["kind", "step", "reply", "at", "ahead"])
    assert (a["kind"], a["step"], a["reply"]) == ("confirm", 3, "deploy production")
    assert (b["kind"], b["step"], b["reply"], b["ahead"]) == ("confirm", 4, "backup ok", True)


@given("DP0", "DHU",
       must('python DEPLOY confirm ORD --run <RUN> --step 3 --reply "deploy production" --step 4 --reply "backup ok"',
            0))
def test_resume_passes_a_step_confirmed_ahead(scratch):
    """@prd T-408.2"""
    st = scratch
    r = st.run("python DEPLOY resume ORD --run <RUN>")
    assert r.exit == 0
    assert r.stdout_lines == [f"resume: {st.RUN}", "step 4 human production: confirmed ahead",
                              "step 5 agent production: pass", f"prd-deploy: done step=5 run={st.RUN}"]
    four = st.step_record(st.RUN, 4)
    assert four.get("result") == "human"
    assert four.get("confirmed_ahead") is True
    assert st.RAN()[-1].startswith("ok check-production")


@given("DP0", "DHU")
def test_confirm_refusals(scratch):
    """@prd T-409.1"""
    st = scratch
    r1 = st.run("python DEPLOY confirm ORD --run <RUN> --step 2 --reply x")
    r2 = st.run('python DEPLOY confirm ORD --run <RUN> --step 3 --reply "  "')
    r3 = st.run('python DEPLOY confirm ORD --run <RUN> --step 3 --reply "deploy production"')
    r4 = st.run("python DEPLOY confirm ORD --run <RUN> --step 3 --reply again")
    assert (r1.exit, r1.out, r1.err) == (2, b"", b"prd_deploy: step 2 is not the human step this run stopped at\n")
    assert (r2.exit, r2.out, r2.err) == (2, b"", b"prd_deploy: the reply is empty\n")
    assert r3.exit == 0
    assert (r4.exit, r4.out, r4.err) == (2, b"", b"prd_deploy: step 3 already has a confirm record\n")
    confirms = [x for x in st.LOG(st.RUN) if x.get("kind") == "confirm"]
    assert len(confirms) == 1
    assert (confirms[0].get("step"), confirms[0].get("reply")) == (3, "deploy production")


@given("DP0", "DHU")
def test_confirm_refuses_steps_that_are_not_consecutive_human_steps(scratch):
    """@prd T-409.2"""
    st = scratch
    r1 = st.run("python DEPLOY confirm ORD --run <RUN> --step 3 --reply a --step 5 --reply b")
    r2 = st.run("python DEPLOY confirm ORD --run <RUN> --step 3 --reply a --step 4 --reply b --step 5 --reply c")
    r3 = st.run('python DEPLOY confirm ORD --run <RUN> --step 3 --reply a --step 4 --reply " "')
    for r in (r1, r2, r3):
        assert (r.exit, r.out) == (2, b"")
    assert r1.err == b"prd_deploy: step 5 does not follow step 3; a confirm covers consecutive steps\n"
    assert r2.err == b"prd_deploy: step 5 is not a human step\n"
    assert r3.err == b"prd_deploy: the reply for step 4 is empty\n"
    assert not any(x.get("kind") == "confirm" for x in st.LOG(st.RUN))


@given("DP0", "DH1", "DHU")
def test_confirm_refuses_a_step_past_the_run(scratch):
    """@prd T-409.3"""
    st = scratch
    r = st.run("python DEPLOY confirm ORD --run <RUN> --step 3 --reply a --step 4 --reply b --step 5 --reply c")
    assert (r.exit, r.out) == (2, b"")
    assert r.err == b"prd_deploy: step 5 is not a step of this run (past --until or the runbook's end)\n"
    assert not any(x.get("kind") == "confirm" for x in st.LOG(st.RUN))


@given("DP0", "DHU")
def test_confirm_needs_a_reply_per_step(scratch):
    """@prd T-409.4"""
    st = scratch
    want = b"prd_deploy: 2 --step but 1 --reply; give each step its own reply\n"
    for cmd in ("python DEPLOY confirm ORD --run <RUN> --step 3 --reply a --step 4",
                "python DEPLOY confirm ORD --run ../x --step 3 --reply a --step 4"):
        r = st.run(cmd)
        assert (r.exit, r.out, r.err) == (2, b"", want), cmd
    assert not any(x.get("kind") == "confirm" for x in st.LOG(st.RUN))


@given("DP0", "DHS")
def test_resume_goes_on_after_a_confirm(scratch):
    """@prd T-410.1"""
    st = scratch
    rid = st.RUN
    r1 = st.run("python DEPLOY resume ORD --run <RUN>")
    r2 = st.run('python DEPLOY confirm ORD --run <RUN> --step 4 --reply "backup ok"')
    r3 = st.run("python DEPLOY resume ORD --run <RUN>")
    assert r1.exit == 3
    assert r1.stdout_lines == [f"resume: {rid}", "step 4 human production: human", f"prd-deploy: human step=4 run={rid}"]
    assert r2.exit == 0
    assert r3.exit == 0
    assert r3.stdout_lines == [f"resume: {rid}", "step 5 agent production: pass", f"prd-deploy: done step=5 run={rid}"]
    records = st.LOG(rid)
    for step in (3, 4):
        hits = [i for i, x in enumerate(records) if x.get("kind") == "resume" and x.get("step") == step]
        assert len(hits) == 1, (step, records)
        assert "at" in records[hits[0]]
        before = records[hits[0] - 1]
        assert (before.get("kind"), before.get("step")) == ("confirm", step), before


@given("DP0", "DH1", "DHS", must("python DEPLOY resume ORD --run <RUN>", 3),
       must('python DEPLOY confirm ORD --run <RUN> --step 4 --reply "backup ok"', 0))
def test_resume_ends_a_run_whose_last_step_was_human(scratch):
    """@prd T-410.2"""
    st = scratch
    r = st.run("python DEPLOY resume ORD --run <RUN>")
    assert r.exit == 0
    assert r.stdout_lines == [f"resume: {st.RUN}", f"prd-deploy: done step=4 run={st.RUN}"]
    assert len(st.RAN()) == 3


def _bump(st):
    st.frontmatter("ORD/prd.md", "version: 1.0.0", "version: 1.0.1")
    st.commit("bump")


_bump.__name__ = "bump"


@given("DP0", "DHS", _bump, append("ORD/operations.md", "<!-- a note -->"))
def test_resume_refuses_a_moved_repository(scratch):
    """@prd T-411.1"""
    st = scratch
    r = st.run("python DEPLOY resume ORD --run <RUN>")
    assert r.exit == 1
    assert r.err == b""
    assert r.stdout_lines == [
        "refused: HEAD moved since the run started",
        "refused: the PRD version changed since the run started",
        "refused: the tracked tree has changes",
        "refused: the runbook changed since the run started",
        f"prd-deploy: refused step=3 run={st.RUN}",
    ]
    assert not any(x.get("kind") == "resume" for x in st.LOG(st.RUN))
    assert len(st.RAN()) == 3


@given("DP0", "DHS", git("update-index", "--assume-unchanged", "docs/prd/orders/operations.md"),
       append("ORD/operations.md", "<!-- a note -->"))
def test_resume_reads_the_runbook_digest_from_disk(scratch):
    """@prd T-411.2"""
    st = scratch
    r = st.run("python DEPLOY resume ORD --run <RUN>")
    assert r.exit == 1
    assert r.stdout_lines == ["refused: the runbook changed since the run started",
                              f"prd-deploy: refused step=3 run={st.RUN}"]
    assert not any(x.get("kind") == "resume" for x in st.LOG(st.RUN))
    assert len(st.RAN()) == 3


@given("DP0", "DHS", DE(3, "unclassified"))
def test_resume_lets_the_runs_own_entry_through(scratch):
    """@prd T-412.1"""
    st = scratch
    r = st.run("python DEPLOY resume ORD --run <RUN>")
    assert r.exit == 3
    assert r.stdout_lines == [f"resume: {st.RUN}", "step 4 human production: human",
                              f"prd-deploy: human step=4 run={st.RUN}"]


@given("DP0", "DHS", DE(3, "code bug"))
def test_resume_refuses_a_classified_entry(scratch):
    """@prd T-412.2"""
    st = scratch
    r = st.run("python DEPLOY resume ORD --run <RUN>")
    assert r.exit == 1
    assert r.stdout_lines == ["refused: the tracked tree has changes", f"prd-deploy: refused step=3 run={st.RUN}"]


@pytest.mark.xfail(strict=True, raises=KnownFailure)
@given("DP0", "DHS", DE2(3, "unclassified"))
def test_resume_refuses_an_entry_of_a_longer_run_id(scratch):
    """@prd T-412.3 known-failing E-137"""
    st = scratch
    r = st.run("python DEPLOY resume ORD --run <RUN>")
    # symptom: resume exits 3 and prints `resume: <RUN>`, letting the entry through
    if r.exit == 3 and f"resume: {st.RUN}" in r.stdout_lines:
        raise KnownFailure("E-137: resume exits 3 and prints `resume: <RUN>`, letting the entry through")
    assert r.exit == 1
    assert r.stdout_lines == ["refused: the tracked tree has changes", f"prd-deploy: refused step=3 run={st.RUN}"]


@given("DP0", "DH1", "DHS", must("python DEPLOY resume ORD --run <RUN>", 3),
       must('python DEPLOY confirm ORD --run <RUN> --step 4 --reply "backup ok"', 0),
       must("python DEPLOY resume ORD --run <RUN>", 0))
def test_resume_refuses_a_used_confirm(scratch):
    """@prd T-413.1"""
    st = scratch
    r = st.run("python DEPLOY resume ORD --run <RUN>")
    assert r.exit == 1
    assert r.stdout_lines == ["refused: step 4's confirm was already used", f"prd-deploy: refused step=4 run={st.RUN}"]


@given("DP0", "DT4")
def test_resume_refuses_an_unfinished_level(scratch):
    """@prd T-413.2"""
    st = scratch
    kill_when_started(st, "python DEPLOY run ORD", 2, "smoke")
    r = st.run("python DEPLOY resume ORD --run <RUN>")
    assert r.exit == 1
    assert r.stdout_lines == [
        "refused: step 2 started and did not finish; check the environment, then start a new run",
        "refused: the run did not stop at a human step (last step 1)",
        f"prd-deploy: refused step=1 run={st.RUN}",
    ]


@given("DP0", "DS1")
def test_resume_refuses_an_unfinished_first_step(scratch):
    """@prd T-413.3"""
    st = scratch
    kill_when_started(st, "python DEPLOY run ORD --until staging", 1)
    r = st.run("python DEPLOY resume ORD --run <RUN>")
    assert r.exit == 1
    assert r.stdout_lines == [
        "refused: step 1 started and did not finish; check the environment, then start a new run",
        "refused: the run has no step records",
        f"prd-deploy: refused step=0 run={st.RUN}",
    ]


@given("DP0", "DF1", "DFR")
def test_resume_refuses_a_failed_run(scratch):
    """@prd T-413.4"""
    st = scratch
    r = st.run("python DEPLOY resume ORD --run <RUN>")
    assert r.exit == 1
    assert r.stdout_lines == ["refused: step 1 failed; a failed run ends (start a new run)",
                              f"prd-deploy: refused step=1 run={st.RUN}"]


@given("DP0", "DHU")
def test_resume_refuses_an_unconfirmed_human_step(scratch):
    """@prd T-413.5"""
    st = scratch
    r = st.run("python DEPLOY resume ORD --run <RUN>")
    assert r.exit == 1
    assert r.stdout_lines == ["refused: step 3 has no confirm record", f"prd-deploy: refused step=3 run={st.RUN}"]
    assert not any(x.get("kind") == "resume" for x in st.LOG(st.RUN))


@given("DP0", "DST")
def test_resume_refuses_a_done_run(scratch):
    """@prd T-413.6"""
    st = scratch
    r = st.run("python DEPLOY resume ORD --run <RUN>")
    assert r.exit == 1
    assert r.stdout_lines == ["refused: the run is done", f"prd-deploy: refused step=2 run={st.RUN}"]
