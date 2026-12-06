"""FR-377: read each grader answer (test-cases/judge.yaml)."""
from judge_support import Q1, Q2, R1, R2, check, given, jscratch  # noqa: F401  (jscratch is a fixture)

CMD = "python JUDGE docs/prd/orders T-001.9 out/guide.md"
PASS = "pass T-001.9 median 1 threshold 1\n"


@given("J0")
def test_where_the_answer_is_taken_from(jscratch):
    """@prd T-377.1"""
    s = jscratch
    for k, answer in enumerate(["BARE_BOTH", "BOTH", "RESULT_BOTH", "PREF"], 1):
        label = f"run_{k}"
        r = s.run(CMD + " --runs 1", replies=[answer], label=label)
        check(r, {"exit": 0, "stdout": PASS}, s, label)
        assert len(s.calls()) == 1, f"after {label} CALLS holds {len(s.calls())} entries"


@given("J0")
def test_items_matched_and_kept_in_rubric_order(jscratch):
    """@prd T-377.2"""
    s = jscratch
    s.replies(["SPACED_REV"])
    r = s.run(CMD + " --runs 1")
    check(r, {"exit": 0, "stdout": PASS}, s)
    assert len(s.calls()) == 1, f"CALLS holds {len(s.calls())} entries"
    items = s.record()["runs"][0]["items"]
    assert items == [{"item": R1, "pass": True, "quote": Q1, "quote_found": True},
                     {"item": R2, "pass": True, "quote": Q2, "quote_found": True}], f"runs[0].items is {items!r}"


@given("J0")
def test_a_bad_answer_gets_one_more_call(jscratch):
    """@prd T-377.3"""
    s = jscratch
    replies = []
    for bad in ["B1", "B2", "B3", "B4", "B5", "B6", "B7", "B8", "B9", "B10"]:
        replies += [bad, "BOTH"]
    s.replies(replies)
    r = s.run(CMD + " --runs 10")
    check(r, {"exit": 0, "stdout": PASS}, s)
    assert len(s.calls()) == 20, f"CALLS holds {len(s.calls())} entries"
    runs = s.record()["runs"]
    assert len(runs) == 10, f"the record's runs holds {len(runs)}"
    assert all(run["score"] == 1.0 for run in runs), f"scores {[run['score'] for run in runs]!r}"


@given("J0")
def test_two_bad_answers(jscratch):
    """@prd T-377.4"""
    s = jscratch
    head = "prd_judge: cannot judge T-001.9: the grader gave two bad answers; the last: "
    runs = [
        (["B1", "B1", "BOTH"], "not JSON: 'I think the guide is fine.'"),
        (["B2", "B2", "BOTH"], "not a JSON object"),
        (["B3", "B3", "BOTH"], "the grader reported an error: Not logged in"),
        (["B4", "B4", "BOTH"], "result is not JSON: 'not json'"),
        (["B5", "B5", "BOTH"], "no structured_output or result in the envelope"),
        (["B6", "B6", "BOTH"], "items is not a list"),
        (["B7", "B7", "BOTH"], "an item is not {item: string, pass: boolean, quote: string}"),
        (["B8", "B8", "BOTH"], "item not in the rubric: 'Something else'"),
        (["B9", "B9", "BOTH"], "item graded twice: 'Each step names one action'"),
        (["B10", "B10", "BOTH"], "rubric item not graded: 'The guide lists its requirements'"),
        (["B1", "B6", "BOTH"], "items is not a list"),
    ]
    for k, (replies, reason) in enumerate(runs, 1):
        label = f"run_{k}"
        r = s.run(CMD + " --runs 3", replies=replies, label=label)
        check(r, {"exit": 2, "stdout": "",
                  "stderr_last_line": "prd_judge: hint: rerun; if it repeats, check the grader",
                  "stderr_first_line": head + reason}, s, label)
        assert len(r.err.splitlines()) == 2, f"{label}: stderr holds {len(r.err.splitlines())} lines, not two"
        assert len(s.calls()) == 2, f"after {label} CALLS holds {len(s.calls())} entries"
        s.assert_no_record(label)
