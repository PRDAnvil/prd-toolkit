"""FR-378: stop when a grader call fails (test-cases/judge.yaml)."""
import pytest

from judge_support import KnownFailure, check, given, jscratch  # noqa: F401  (jscratch is a fixture)

CMD = "python JUDGE docs/prd/orders T-001.9 out/guide.md"
SIGN_IN = "prd_judge: hint: sign in to Claude Code (claude /login) or fix the grader, then rerun"
PACK_HINT = "prd_judge: hint: check the pack's grader: command"
GRADE_PY = (".prd-toolkit", "packs", "demo", "grade.py")


@given("J0")
def test_grader_exits_non_zero(jscratch):
    """@prd T-378.1"""
    s = jscratch
    r1 = s.run(CMD + " --runs 3", replies=[{"exit": 1, "stderr": "\n  Not logged in · Please run /login  \nsecond line\n"}],
               label="run_1")
    check(r1, {"exit": 2, "stdout": "", "stderr_exact_lines": [
        "prd_judge: cannot judge T-001.9: the grader exited 1: Not logged in · Please run /login", SIGN_IN]}, s, "run_1")
    assert len(s.calls()) == 1, f"after run_1 CALLS holds {len(s.calls())} entries"
    s.assert_no_record("run_1")
    r2 = s.run(CMD + " --runs 3", replies=["B1", {"exit": 5, "stderr": "boom\n"}], label="run_2")
    check(r2, {"exit": 2, "stdout": "", "stderr_exact_lines": [
        "prd_judge: cannot judge T-001.9: the grader exited 5: boom", SIGN_IN]}, s, "run_2")
    assert len(s.calls()) == 2, f"after run_2 CALLS holds {len(s.calls())} entries"
    s.assert_no_record("run_2")


@given("J0")
def test_line_from_stdout_when_stderr_is_blank(jscratch):
    """@prd T-378.2"""
    s = jscratch
    runs = [
        ({"exit": 1, "stdout": '{"type": "result", "is_error": true, "result": "\\nNot logged in · Please run /login\\nmore"}'},
         "prd_judge: cannot judge T-001.9: the grader exited 1: Not logged in · Please run /login"),
        ({"exit": 3, "stdout": "\nplain words\nmore\n"}, "prd_judge: cannot judge T-001.9: the grader exited 3: plain words"),
        ({"exit": 4}, "prd_judge: cannot judge T-001.9: the grader exited 4"),
        ({"exit": 6, "stdout": '{"type":"result"}'}, 'prd_judge: cannot judge T-001.9: the grader exited 6: {"type":"result"}'),
    ]
    for k, (reply, first) in enumerate(runs, 1):
        label = f"run_{k}"
        r = s.run(CMD + " --runs 1", replies=[reply], label=label)
        check(r, {"exit": 2, "stdout": "", "stderr_last_line": SIGN_IN, "stderr_first_line": first}, s, label)
        assert len(s.calls()) == 1, f"after {label} CALLS holds {len(s.calls())} entries"


@given("J0", "JPN")
def test_pack_grader_not_found(jscratch):
    """@prd T-378.3"""
    s = jscratch
    s.replies(["BOTH"])
    r = s.run(CMD + " --runs 1")
    check(r, {"exit": 2, "stdout": "", "stderr_exact_lines": [
        "prd_judge: cannot judge T-001.9: RTMP/.prd-toolkit/packs/demo/missing.py: not found", PACK_HINT]}, s)
    assert s.calls() == [], f"CALLS is {s.calls()!r}"
    s.assert_no_record()


@given("J0", "JPE")
def test_pack_grader_not_executable(jscratch):
    """@prd T-378.4"""
    s = jscratch
    s.replies(["BOTH"])
    r = s.run(CMD + " --runs 1")
    check(r, {"exit": 2, "stdout": "", "stderr_exact_lines": [
        "prd_judge: cannot judge T-001.9: RTMP/.prd-toolkit/packs/demo/grade.py: not executable", PACK_HINT]}, s)
    assert s.calls() == [], f"CALLS is {s.calls()!r}"
    s.assert_no_record()


@pytest.mark.xfail(strict=True, raises=KnownFailure)
@given("J0")
def test_grader_timeout(jscratch):
    """@prd T-378.5 known-failing E-130"""
    s = jscratch
    s.replies([{"sleep": 5}])
    r = s.run(CMD + " --runs 1", env={"PRD_JUDGE_TIMEOUT": "2"})
    calls = s.calls()
    lines = r.err.splitlines()
    if (r.seconds > 5 and len(calls) == 2 and lines
            and lines[0].startswith("prd_judge: cannot judge T-001.9: the grader gave two bad answers")):
        raise KnownFailure(f"E-130: ran {r.seconds:.1f} s, CALLS holds 2 entries; {r}")
    check(r, {"exit": 2, "stdout": "", "stderr_exact_lines": [
        "prd_judge: cannot judge T-001.9: the grader did not answer in 2 s",
        "prd_judge: hint: run it again, or check the grader by hand"]}, s)
    assert len(calls) == 1, f"CALLS holds {len(calls)} entries"
    assert 2 <= r.seconds < 5, f"the command took {r.seconds:.2f} s"
    s.assert_no_record()


@pytest.mark.xfail(strict=True, raises=KnownFailure)
@given("J0", "JP")
def test_pack_grader_exits_non_zero(jscratch):
    """@prd T-378.6 known-failing E-128"""
    s = jscratch
    s.replies([{"exit": 1, "stderr": "\n  pack grader broke  \nsecond line\n"}])
    r = s.run(CMD + " --runs 3")
    lines = r.err.splitlines()
    if lines and lines[-1] == SIGN_IN:
        raise KnownFailure(f"E-128: stderr's last line is the sign-in hint; {r}")
    check(r, {"exit": 2, "stdout": "", "stderr_exact_lines": [
        "prd_judge: cannot judge T-001.9: the grader exited 1: pack grader broke", PACK_HINT]}, s)
    calls = s.calls()
    assert len(calls) == 1, f"CALLS holds {len(calls)} entries"
    assert s.argv0(calls[0]) == s.rtmp.joinpath(*GRADE_PY), f"argv0 {calls[0]['argv0']!r}"
    s.assert_no_record()


@given("J0")
def test_timeout_setting_falls_back_to_600(jscratch):
    """@prd T-378.7"""
    s = jscratch
    for k, value in enumerate(["soon", "0", "", "2.5"], 1):
        label = f"run_{k}"
        r = s.run(CMD + " --runs 1", replies=[{"sleep": 3, "stdout": "BOTH"}], run_env={"PRD_JUDGE_TIMEOUT": value},
                  label=label)
        check(r, {"exit": 0, "stdout": "pass T-001.9 median 1 threshold 1\n", "stderr": ""}, s, label)
        assert len(s.calls()) == 1, f"after {label} CALLS holds {len(s.calls())} entries"
