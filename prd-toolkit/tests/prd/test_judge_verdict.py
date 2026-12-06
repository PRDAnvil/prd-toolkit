"""FR-373: print a judged case's verdict (test-cases/judge.yaml)."""
from judge_support import check, given, jscratch  # noqa: F401  (jscratch is a fixture)

CMD = "python JUDGE docs/prd/orders T-001.9 out/guide.md"


@given("J0")
def test_pass_line(jscratch):
    """@prd T-373.1"""
    s = jscratch
    s.replies(["BOTH"])
    r = s.run(CMD)
    check(r, {"exit": 0, "stdout": "pass T-001.9 median 1 threshold 1\n", "stderr": ""}, s)
    assert len(s.calls()) == 3, f"CALLS holds {len(s.calls())} entries, expected 3"


@given("J0")
def test_fail_lines(jscratch):
    """@prd T-373.2"""
    s = jscratch
    r1 = s.run(CMD + " --runs 1", replies=["HALF"], label="run_1")
    check(r1, {"exit": 1, "stdout": "fail T-001.9 median 0.5 threshold 1\nfailed: The guide lists its requirements\n",
               "stderr": ""}, s, "run_1")
    r2 = s.run(CMD + " --runs 1", replies=["NONE_REV"], label="run_2")
    check(r2, {"exit": 1, "stdout": "fail T-001.9 median 0 threshold 1\nfailed: Each step names one action\n"
                                    "failed: The guide lists its requirements\n", "stderr": ""}, s, "run_2")


@given("J0")
def test_median_run(jscratch):
    """@prd T-373.3"""
    s = jscratch
    r1 = s.run(CMD + " --runs 2", replies=["BOTH", "HALF"], label="run_1")
    check(r1, {"exit": 1, "stdout": "fail T-001.9 median 0.75 threshold 1\nfailed: The guide lists its requirements\n"},
          s, "run_1")
    r2 = s.run(CMD + " --runs 2", replies=["HALF", "NONE"], label="run_2")
    check(r2, {"exit": 1, "stdout": "fail T-001.9 median 0.25 threshold 1\nfailed: Each step names one action\n"
                                    "failed: The guide lists its requirements\n"}, s, "run_2")
    r3 = s.run(CMD + " --runs 3", replies=["NONE", "BOTH", "HALF"], label="run_3")
    check(r3, {"exit": 1, "stdout": "fail T-001.9 median 0.5 threshold 1\nfailed: The guide lists its requirements\n"},
          s, "run_3")


@given("J0", "JT 0.66667")
def test_number_format(jscratch):
    """@prd T-373.4"""
    s = jscratch
    s.replies(["BOTH"])
    r = s.run(CMD + " --runs 1")
    check(r, {"exit": 0, "stdout": "pass T-001.9 median 1 threshold 0.6667\n"}, s)


@given("J0", "JE")
def test_utf8_output(jscratch):
    """@prd T-373.5"""
    s = jscratch
    s.replies(["HALF_E"])
    r = s.run(CMD + " --runs 1", env={"PYTHONIOENCODING": "ascii"})
    expected = "fail T-001.9 median 0.5 threshold 1\nfailed: Le guide liste ses prérequis\n"
    check(r, {"exit": 1, "stdout": expected, "stderr": ""}, s)
    assert r.stdout == expected.encode("utf-8"), f"stdout bytes {r.stdout!r} are not the expected text in UTF-8"


@given("J0")
def test_help(jscratch):
    """@prd T-373.6"""
    s = jscratch
    s.replies(["BOTH"])
    r = s.run("python JUDGE --help")
    check(r, {"exit": 0, "stdout_contains": "usage: prd_judge.py", "stderr": ""}, s)
    assert s.calls() == [], f"CALLS is {s.calls()!r}, expected []"


@given("J0")
def test_bad_arguments(jscratch):
    """@prd T-373.7"""
    s = jscratch
    s.replies(["BOTH"])
    runs = [
        ("python JUDGE docs/prd/orders",
         "prd_judge.py: error: the following arguments are required: T-id, output"),
        (CMD + " --runs 0", "prd_judge.py: error: argument --runs: must be at least 1"),
        (CMD + " --runs two", "prd_judge.py: error: argument --runs:"),
    ]
    for k, (command, line) in enumerate(runs, 1):
        label = f"run_{k}"
        r = s.run(command, label=label)
        check(r, {"exit": 2, "stdout": "", "stderr_contains": line}, s, label)
        assert s.calls() == [], f"{label}: CALLS is {s.calls()!r}, expected []"
        s.assert_no_record(label)
