"""FR-376: call the default grader (test-cases/judge.yaml)."""
from pathlib import Path

from judge_support import (  # noqa: F401  (jscratch is a fixture)
    ARGS, DOC, PLUGIN_TEMPLATE, RE, RUBRIC, RUBRIC_JSON, SUB, TMPROOT, check, given, jscratch,
)

CMD = "python JUDGE docs/prd/orders T-001.9 out/guide.md"


@given("J0", "JW")
def test_program_and_arguments(jscratch):
    """@prd T-376.1"""
    s = jscratch
    r1 = s.run(CMD + " --runs 2", replies=["BOTH"], label="run_1")
    check(r1, {"exit": 0}, s, "run_1")
    calls = s.calls()
    assert len(calls) == 2, f"after run_1 CALLS holds {len(calls)} entries"
    for c in calls:
        assert c["argv"] == ARGS, f"run_1: argv {c['argv']!r} is not ARGS"
        assert s.argv0(c) == s.rtmp / "bin" / "grader", f"run_1: argv0 {c['argv0']!r}"
    for k, value in [(2, "unset"), (3, "")]:
        label = f"run_{k}"
        r = s.run(CMD + " --runs 1", replies=["BOTH"], run_env={"PRD_JUDGE_CLAUDE": value, "PATH": "<tmp>/pathbin"},
                  label=label)
        check(r, {"exit": 0}, s, label)
        calls = s.calls()
        assert len(calls) == 1, f"after {label} CALLS holds {len(calls)} entries"
        assert calls[0]["argv"] == ARGS, f"{label}: argv {calls[0]['argv']!r} is not ARGS"
        assert s.argv0(calls[0]) == s.rtmp / "pathbin" / "claude", f"{label}: argv0 {calls[0]['argv0']!r}"


@given("J0")
def test_model_option(jscratch):
    """@prd T-376.2"""
    s = jscratch
    s.replies(["BOTH"])
    r = s.run(CMD + " --runs 1 --model sonnet")
    check(r, {"exit": 0}, s)
    calls = s.calls()
    assert calls and calls[0]["argv"] == ARGS + ["--model", "sonnet"], f"CALLS is {calls!r}"
    assert s.record()["model"] == "sonnet", f"the record's model is {s.record()['model']!r}"


@given("J0")
def test_each_call_in_its_own_empty_folder(jscratch):
    """@prd T-376.3"""
    s = jscratch
    s.replies(["BOTH"])
    r = s.run(CMD + " --runs 2")
    check(r, {"exit": 0}, s)
    calls = s.calls()
    assert len(calls) == 2, f"CALLS holds {len(calls)} entries"
    for c in calls:
        cwd = Path(c["cwd"])
        assert c["cwd_files"] == [], f"cwd_files is {c['cwd_files']!r}"
        assert cwd.resolve().is_relative_to(TMPROOT), f"cwd {cwd} is not under {TMPROOT}"
        assert cwd.name.startswith("prd-judge-"), f"cwd {cwd} does not start prd-judge-"
        assert not cwd.exists(), f"cwd {cwd} still exists after the run"
    assert calls[0]["cwd"] != calls[1]["cwd"], "the two entries' cwd values are the same"


@given("J0", "JO")
def test_prompt_in_one_pass(jscratch):
    """@prd T-376.4"""
    s = jscratch
    s.replies(["NONE"])
    r = s.run("python JUDGE docs/prd/orders T-001.9 out/braces.md --runs 1")
    check(r, {"exit": 1, "stdout": "fail T-001.9 median 0 threshold 1\nfailed: Each step names one action\n"
                                   "failed: The guide lists its requirements\n"}, s)
    template = PLUGIN_TEMPLATE.read_bytes().decode("utf-8")
    expected = SUB(template, RUBRIC, "a {{RUBRIC}} {{OUTPUT}} {x} b\n")
    calls = s.calls()
    assert calls, "CALLS is []"
    assert calls[0]["stdin"] == expected, f"CALLS[0].stdin is {calls[0]['stdin']!r}, expected {expected!r}"


@given("J0", "VJ1")
def test_vendored_template(jscratch):
    """@prd T-376.5"""
    s = jscratch
    s.replies(["BOTH"])
    r = s.run("python <tmp>/.prd-toolkit/prd_judge.py docs/prd/orders T-001.9 out/guide.md --runs 1")
    check(r, {"exit": 0, "stdout": "pass T-001.9 median 1 threshold 1\n"}, s)
    expected = "MARK\n" + RUBRIC_JSON + "\n" + DOC + "\n"
    calls = s.calls()
    assert calls, "CALLS is []"
    assert calls[0]["stdin"] == expected, f"CALLS[0].stdin is {calls[0]['stdin']!r}, expected {expected!r}"


@given("J0", "VJ2")
def test_template_missing(jscratch):
    """@prd T-376.6"""
    s = jscratch
    s.replies(["BOTH"])
    r = s.run("python <tmp>/.prd-toolkit/prd_judge.py docs/prd/orders T-001.9 out/guide.md --runs 1")
    check(r, {"exit": 2, "stdout": "", "stderr_exact_lines": [
        "prd_judge: cannot judge T-001.9: cannot read the grader prompt RTMP/.prd-toolkit/judge/grader.md: "
        "No such file or directory",
        "prd_judge: hint: reinstall prd-toolkit"]}, s)
    assert s.calls() == [], f"CALLS is {s.calls()!r}"
    s.assert_no_record()


@given("J0", "JX0")
def test_program_not_on_path(jscratch):
    """@prd T-376.7"""
    s = jscratch
    s.replies(["BOTH"])
    hint = "prd_judge: hint: install Claude Code or set a pack grader"
    runs = [
        ({"PRD_JUDGE_CLAUDE": "unset", "PATH": "<tmp>/empty"}, "prd_judge: cannot judge T-001.9: claude: not on PATH"),
        ({"PRD_JUDGE_CLAUDE": "<tmp>/bin/nothing"}, "prd_judge: cannot judge T-001.9: <tmp>/bin/nothing: not on PATH"),
    ]
    for k, (env, line) in enumerate(runs, 1):
        label = f"run_{k}"
        r = s.run(CMD + " --runs 1", run_env=env, label=label)
        check(r, {"exit": 2, "stdout": "", "stderr_exact_lines": [line, hint]}, s, label)
        assert s.calls() == [], f"{label}: CALLS is {s.calls()!r}"
        s.assert_no_record(label)


@given("J0", "JP")
def test_model_never_reaches_a_pack_grader(jscratch):
    """@prd T-376.8"""
    s = jscratch
    s.replies(["BOTH"])
    r = s.run(CMD + " --runs 1 --model sonnet")
    check(r, {"exit": 0, "stdout": "pass T-001.9 median 1 threshold 1\n"}, s)
    calls = s.calls()
    assert len(calls) == 1, f"CALLS holds {len(calls)} entries"
    c = calls[0]
    assert s.argv0(c) == s.rtmp / ".prd-toolkit" / "packs" / "demo" / "grade.py", f"argv0 {c['argv0']!r}"
    argv = c["argv"]
    assert len(argv) == 4 and argv[0] == "--rubric" and argv[2:] == ["--output", f"{s.rtmp}/out/guide.md"], \
        f"argv {argv!r} is not ['--rubric', P, '--output', '{s.rtmp}/out/guide.md']"


@given("J0", "JE")
def test_utf8_stdin_and_unchanged_environment(jscratch):
    """@prd T-376.9"""
    s = jscratch
    s.replies(["BOTH_E"])
    r = s.run(CMD + " --runs 1", env={"LC_ALL": "C", "LANG": "C", "PYTHONIOENCODING": "ascii", "JUDGE_MARK": "m1"})
    check(r, {"exit": 0, "stdout": "pass T-001.9 median 1 threshold 1\n"}, s)
    calls = s.calls()
    assert len(calls) == 1, f"CALLS holds {len(calls)} entries"
    assert RE in calls[0]["stdin"], f"CALLS[0].stdin does not hold {RE!r}: {calls[0]['stdin']!r}"
    assert calls[0]["mark"] == "m1", f"CALLS[0].mark is {calls[0]['mark']!r}"
