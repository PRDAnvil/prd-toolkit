"""FR-383: record every judged case (test-cases/judge.yaml)."""
import hashlib
import json

import pytest

from judge_support import (  # noqa: F401  (jscratch is a fixture)
    NAME9, Q1, Q2, R1, RE, KnownFailure, check, given, jscratch,
)

CMD = "python JUDGE docs/prd/orders T-001.9 out/guide.md"
PASS = "pass T-001.9 median 1 threshold 1\n"


@given("J0", "JE", "JK")
def test_record_bytes(jscratch):
    """@prd T-383.1"""
    s = jscratch
    s.replies(["BOTH_E", "HALF_E", "BOTH_E"])
    r = s.run(CMD)
    check(r, {"exit": 0, "stdout": PASS}, s)
    first = {"items": [{"item": R1, "pass": True, "quote": Q1, "quote_found": True},
                       {"item": RE, "pass": True, "quote": Q2, "quote_found": True}], "score": 1.0}
    second = {"items": [{"item": R1, "pass": True, "quote": Q1, "quote_found": True},
                        {"item": RE, "pass": False, "quote": "", "quote_found": False}], "score": 0.5}
    rec = {
        "tid": "T-001.9",
        "output": f"{s.rtmp.as_posix()}/out/guide.md",
        "sha256": hashlib.sha256((s.tmp / "out" / "guide.md").read_bytes()).hexdigest(),
        "threshold": 1.0,
        "model": None,
        "grader": "default",
        "runs": [first, second, first],
        "median": 1.0,
        "verdict": "pass",
    }
    expected = (json.dumps(rec, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    got = (s.tmp / "tests" / ".prd-judge" / NAME9).read_bytes()
    assert got == expected, f"the record's bytes are {got!r}, expected {expected!r}"


@given("J0")
def test_record_dir_option(jscratch):
    """@prd T-383.2"""
    s = jscratch
    s.replies(["HALF"])
    r = s.run(CMD + " --runs 1 --record-dir rec/here")
    check(r, {"exit": 1}, s)
    rec = s.record(f"rec/here/{NAME9}")
    assert rec["verdict"] == "fail" and rec["median"] == 0.5, f"verdict {rec['verdict']!r}, median {rec['median']!r}"
    assert not (s.tmp / "tests" / ".prd-judge").exists(), "a folder <tmp>/tests/.prd-judge exists"


@given("J0", "JN")
def test_no_test_root(jscratch):
    """@prd T-383.3"""
    s = jscratch
    s.replies(["BOTH"])
    r = s.run(CMD + " --runs 1")
    check(r, {"exit": 0}, s)
    assert s.record(f".prd-judge/{NAME9}")["verdict"] == "pass", "the record's verdict is not pass"
    assert not (s.tmp / "tests" / ".prd-judge").exists(), "a folder <tmp>/tests/.prd-judge exists"


@given("J0", "JM")
def test_repository_root_from_git(jscratch):
    """@prd T-383.4"""
    s = jscratch
    s.replies(["BOTH"])
    r = s.run("python JUDGE spec/orders T-001.9 out/guide.md --runs 1")
    check(r, {"exit": 0}, s)
    assert s.record(f"tests/.prd-judge/{NAME9}")["verdict"] == "pass", "the record's verdict is not pass"


@given("J0X", "JM")
def test_repository_root_outside_git(jscratch):
    """@prd T-383.5"""
    s = jscratch
    s.replies(["BOTH"])
    r = s.run("python JUDGE spec/orders T-001.9 out/guide.md --runs 1")
    check(r, {"exit": 0}, s)
    assert s.record(f"spec/orders/tests/.prd-judge/{NAME9}")["verdict"] == "pass", "the record's verdict is not pass"
    assert not (s.tmp / "tests" / ".prd-judge").exists(), "a folder <tmp>/tests/.prd-judge exists"


@given("J0")
def test_no_record_on_exit_2(jscratch):
    """@prd T-383.6"""
    s = jscratch
    runs = [([{"exit": 1, "stderr": "x\n"}], " --runs 1"), (["BOTH", "B1", "B1"], " --runs 2")]
    for k, (replies, opts) in enumerate(runs, 1):
        label = f"run_{k}"
        r = s.run(CMD + opts, replies=replies, label=label)
        check(r, {"exit": 2, "stdout": ""}, s, label)
        assert not (s.tmp / "tests" / ".prd-judge").exists(), f"after {label} a folder <tmp>/tests/.prd-judge exists"


@pytest.mark.xfail(strict=True, raises=KnownFailure)
@given("J0", "JP")
def test_pack_graded_record_names_no_model(jscratch):
    """@prd T-383.7 known-failing E-129"""
    s = jscratch
    s.replies(["BOTH"])
    r = s.run(CMD + " --runs 1 --model sonnet")
    if s.has_record() and s.record().get("model") == "sonnet":
        raise KnownFailure(f"E-129: the record's model is 'sonnet'; {r}")
    check(r, {"exit": 0, "stdout": PASS}, s)
    rec = s.record()
    assert rec["grader"] == "${PACK}/grade.py", f"grader {rec['grader']!r}"
    assert rec["model"] is None, f"model {rec['model']!r}"
