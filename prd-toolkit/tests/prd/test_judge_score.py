"""FR-374: score each run with the quote check (test-cases/judge.yaml)."""
from judge_support import Q1, Q2, R1, R2, check, given, jscratch  # noqa: F401  (jscratch is a fixture)

CMD = "python JUDGE docs/prd/orders T-001.9 out/guide.md"


@given("J0")
def test_scores_and_quote_across_lines(jscratch):
    """@prd T-374.1"""
    s = jscratch
    s.replies(["BOTH", "HALF", "NONE"])
    r = s.run(CMD + " --runs 3")
    check(r, {"exit": 1, "stdout": "fail T-001.9 median 0.5 threshold 1\nfailed: The guide lists its requirements\n"}, s)
    rec = s.record()
    assert [run["score"] for run in rec["runs"]] == [1.0, 0.5, 0.0], f"runs[*].score is {rec['runs']!r}"
    assert rec["runs"][0]["items"][0] == {"item": R1, "pass": True, "quote": Q1, "quote_found": True}, \
        f"runs[0].items[0] is {rec['runs'][0]['items'][0]!r}"


@given("J0")
def test_white_space_in_quotes(jscratch):
    """@prd T-374.2"""
    s = jscratch
    s.replies([
        {"items": [[R1, True, Q1], [R2, True, Q2]]},
        {"items": [[R1, True, "Open a terminal\tand  type"], [R2, True, Q2]]},
        {"items": [[R1, True, Q1], [R2, True, "  You need Python 3.11 and uv.  "]]},
    ])
    r = s.run(CMD + " --runs 3")
    check(r, {"exit": 0, "stdout": "pass T-001.9 median 1 threshold 1\n"}, s)
    rec = s.record()
    assert len(rec["runs"]) == 3, f"the record's runs holds {len(rec['runs'])}"
    for k, run in enumerate(rec["runs"]):
        assert all(item["quote_found"] is True for item in run["items"]), f"runs[{k}].items is {run['items']!r}"
        assert run["score"] == 1.0, f"runs[{k}].score is {run['score']!r}"


@given("J0")
def test_quote_not_found(jscratch):
    """@prd T-374.3"""
    s = jscratch
    quotes = ["Open a window and type the install command.", "open a terminal", "Press Enter!", "", "   "]
    s.replies([{"items": [[R1, True, q], [R2, True, Q2]]} for q in quotes])
    r = s.run(CMD + " --runs 5")
    check(r, {"exit": 1, "stdout": "fail T-001.9 median 0.5 threshold 1\nfailed: Each step names one action\n"}, s)
    rec = s.record()
    for k, q in enumerate(quotes):
        run = rec["runs"][k]
        assert run["items"][0] == {"item": R1, "pass": True, "quote": q, "quote_found": False}, \
            f"runs[{k}].items[0] is {run['items'][0]!r}"
        assert run["score"] == 0.5, f"runs[{k}].score is {run['score']!r}"


@given("J0", "JT 0.8")
def test_median_against_threshold(jscratch):
    """@prd T-374.4"""
    s = jscratch
    r1 = s.run(CMD, replies=["BOTH", "HALF", "BOTH"], label="run_1")
    check(r1, {"exit": 0, "stdout": "pass T-001.9 median 1 threshold 0.8\n"}, s, "run_1")
    r2 = s.run(CMD, replies=["HALF", "HALF", "BOTH"], label="run_2")
    check(r2, {"exit": 1, "stdout": "fail T-001.9 median 0.5 threshold 0.8\nfailed: The guide lists its requirements\n"},
          s, "run_2")


@given("J0", "JT 0.5")
def test_median_equal_to_threshold(jscratch):
    """@prd T-374.5"""
    s = jscratch
    s.replies(["HALF"])
    r = s.run(CMD + " --runs 1")
    check(r, {"exit": 0, "stdout": "pass T-001.9 median 0.5 threshold 0.5\n"}, s)
