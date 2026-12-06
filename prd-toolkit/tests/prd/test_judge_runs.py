"""FR-375: grade the number of runs asked for (test-cases/judge.yaml)."""
from judge_support import check, given, jscratch  # noqa: F401  (jscratch is a fixture)

CMD = "python JUDGE docs/prd/orders T-001.9 out/guide.md"


@given("J0", "JR 3")
def test_runs_option_wins(jscratch):
    """@prd T-375.1"""
    s = jscratch
    r1 = s.run(CMD + " --runs 1", replies=["BOTH"], label="run_1")
    check(r1, {"exit": 0}, s, "run_1")
    assert len(s.calls()) == 1, f"after run_1 CALLS holds {len(s.calls())} entries"
    assert len(s.record()["runs"]) == 1, "after run_1 the record's runs does not hold 1"
    r2 = s.run(CMD + " --runs 4", replies=["BOTH"], label="run_2")
    check(r2, {"exit": 0}, s, "run_2")
    assert len(s.calls()) == 4, f"after run_2 CALLS holds {len(s.calls())} entries"
    assert len(s.record()["runs"]) == 4, "after run_2 the record's runs does not hold 4"


@given("J0")
def test_three_runs_by_default(jscratch):
    """@prd T-375.2"""
    s = jscratch
    s.replies(["BOTH"])
    r = s.run(CMD)
    check(r, {"exit": 0}, s)
    assert len(s.calls()) == 3, f"CALLS holds {len(s.calls())} entries"
    assert len(s.record()["runs"]) == 3, "the record's runs does not hold 3"


@given("J0", "JR 2")
def test_case_runs_and_a_retry(jscratch):
    """@prd T-375.3"""
    s = jscratch
    s.replies(["B1", "BOTH"])
    r = s.run(CMD)
    check(r, {"exit": 0}, s)
    assert len(s.calls()) == 3, f"CALLS holds {len(s.calls())} entries"
    assert len(s.record()["runs"]) == 2, "the record's runs does not hold 2"


@given("J0")
def test_malformed_runs_refused_whatever_the_option(jscratch):
    """@prd T-375.4"""
    s = jscratch
    s.replies(["BOTH"])
    lines = ["prd_judge: cannot judge T-001.9: T-001.9: runs must be an integer of at least 1",
             "prd_judge: hint: run prd_lint.py on RTMP/docs/prd/orders"]
    for k, (step, n) in enumerate([("JR 0", 1), ("JR true", 2)], 1):
        label = f"run_{k}"
        r = s.run(CMD + f" --runs {n}", setup=[step], label=label)
        check(r, {"exit": 2, "stdout": "", "stderr_exact_lines": lines}, s, label)
        assert s.calls() == [], f"{label}: CALLS is {s.calls()!r}"
        s.assert_no_record(label)
