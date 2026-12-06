"""FR-382: use the area's pack grader (test-cases/judge.yaml)."""
from pathlib import Path

from judge_support import ARGS, NAME5, NAME9, R2, TMPROOT, check, given, jscratch  # noqa: F401  (jscratch is a fixture)

CMD = "python JUDGE docs/prd/orders T-001.9 out/guide.md"
PASS = "pass T-001.9 median 1 threshold 1\n"
GRADE_PY = (".prd-toolkit", "packs", "demo", "grade.py")


@given("J0", "JPT")
def test_area_pack_from_target_line(jscratch):
    """@prd T-382.1"""
    s = jscratch
    r1 = s.run(CMD + " --runs 1", replies=["BOTH"], label="run_1")
    check(r1, {"exit": 0, "stdout": PASS}, s, "run_1")
    calls = s.calls()
    assert len(calls) == 1, f"after run_1 CALLS holds {len(calls)} entries"
    assert calls[0]["argv"][:1] == ["--rubric"], f"run_1: argv {calls[0]['argv']!r} does not start with --rubric"
    assert s.argv0(calls[0]) == s.rtmp.joinpath(*GRADE_PY), f"run_1: argv0 {calls[0]['argv0']!r}"
    assert s.record(f"tests/.prd-judge/{NAME9}")["grader"] == "${PACK}/grade.py", "the record NAME9's grader"
    r2 = s.run("python JUDGE docs/prd/orders T-005.9 out/guide.md --runs 1", replies=["BOTH"], label="run_2")
    check(r2, {"exit": 0, "stdout": "pass T-005.9 median 1 threshold 1\n"}, s, "run_2")
    calls = s.calls()
    assert len(calls) == 1, f"after run_2 CALLS holds {len(calls)} entries"
    assert calls[0]["argv"] == ARGS, f"run_2: argv {calls[0]['argv']!r} is not ARGS"
    rec5 = s.record(f"tests/.prd-judge/{NAME5}")
    assert rec5["grader"] == "default", f"the record NAME5's grader is {rec5['grader']!r}"


@given("J0", "JP")
def test_pack_grader_call(jscratch):
    """@prd T-382.2"""
    s = jscratch
    s.replies(["BOTH"])
    r = s.run(CMD + " --runs 2", env={"PRD_JUDGE_CLAUDE": "<tmp>/bin/nothing"})
    check(r, {"exit": 0, "stdout": PASS}, s)
    calls = s.calls()
    assert len(calls) == 2, f"CALLS holds {len(calls)} entries"
    paths = []
    for c in calls:
        assert s.argv0(c) == s.rtmp.joinpath(*GRADE_PY), f"argv0 {c['argv0']!r}"
        argv = c["argv"]
        assert len(argv) == 4 and argv[0] == "--rubric" and argv[2:] == ["--output", f"{s.rtmp}/out/guide.md"], \
            f"argv {argv!r}"
        assert c["stdin"] == "", f"stdin {c['stdin']!r}"
        assert Path(c["cwd"]).resolve() == s.rtmp, f"cwd {c['cwd']!r}"
        assert c["rubric_file"] == '["Each step names one action", "The guide lists its requirements"]', \
            f"rubric_file {c['rubric_file']!r}"
        paths.append(argv[1])
    assert paths[0] == paths[1], f"P differs: {paths!r}"
    p = Path(paths[0])
    assert p.name == "rubric.json", f"P is {p}"
    assert p.parent.name.startswith("prd-judge-"), f"P's parent {p.parent} does not start prd-judge-"
    assert p.resolve().is_relative_to(TMPROOT), f"P {p} is not under {TMPROOT}"
    assert not p.parent.exists(), f"P's parent {p.parent} exists after the run"


@given("J0", "JP")
def test_pack_grader_answers_scored(jscratch):
    """@prd T-382.3"""
    s = jscratch
    s.replies(["FAKE"])
    r = s.run(CMD + " --runs 1")
    check(r, {"exit": 1, "stdout": "fail T-001.9 median 0.5 threshold 1\nfailed: The guide lists its requirements\n"}, s)
    rec = s.record()
    assert rec["grader"] == "${PACK}/grade.py", f"grader {rec['grader']!r}"
    assert rec["model"] is None, f"model {rec['model']!r}"
    assert rec["runs"][0]["score"] == 0.5, f"runs[0].score {rec['runs'][0]['score']!r}"
    assert rec["runs"][0]["items"][1] == {"item": R2, "pass": True, "quote": "This guide uses the graphical installer.",
                                          "quote_found": False}, f"runs[0].items[1] {rec['runs'][0]['items'][1]!r}"


@given("J0", "JPX")
def test_named_pack_does_not_resolve(jscratch):
    """@prd T-382.4"""
    s = jscratch
    s.replies(["BOTH"])
    r = s.run(CMD + " --runs 1")
    check(r, {"exit": 2, "stdout": "",
              "stderr_first_line_starts": "prd_judge: cannot judge T-001.9: pack demo 1.0.0 (prd-toolkit) not found; "
                                          "looked in: ",
              "stderr_last_line": "prd_judge: hint: run prd_lint.py, then prd_hooks.py install"}, s)
    assert len(r.err.splitlines()) == 2, f"stderr holds {len(r.err.splitlines())} lines, not two"
    assert s.calls() == [], f"CALLS is {s.calls()!r}"
    s.assert_no_record()


@given("J0", "JS0")
def test_service_pack_does_not_resolve(jscratch):
    """@prd T-382.5"""
    s = jscratch
    s.replies(["BOTH"])
    r = s.run(CMD + " --runs 1")
    check(r, {"exit": 0, "stdout": PASS}, s)
    calls = s.calls()
    assert len(calls) == 1 and calls[0]["argv"] == ARGS, f"CALLS is {calls!r}"
    assert s.record()["grader"] == "default", f"the record's grader is {s.record()['grader']!r}"
