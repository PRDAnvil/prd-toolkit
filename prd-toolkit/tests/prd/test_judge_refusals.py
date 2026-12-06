"""FR-379, FR-380, FR-381: refuse a case, an output file or a folder it cannot judge (test-cases/judge.yaml)."""
from judge_support import check, given, jscratch  # noqa: F401  (jscratch is a fixture)

CMD = "python JUDGE docs/prd/orders T-001.9 out/guide.md"
LINT_HINT = "prd_judge: hint: run prd_lint.py on RTMP/docs/prd/orders"
RUBRIC_MSG = "prd_judge: cannot judge T-001.9: T-001.9: rubric must be a non-empty list of non-empty strings"


def _refused(s, command, lines):
    s.replies(["BOTH"])
    r = s.run(command)
    check(r, {"exit": 2, "stdout": "", "stderr_exact_lines": lines}, s)
    assert s.calls() == [], f"CALLS is {s.calls()!r}"


# -- FR-379 --

@given("J0")
def test_no_such_case(jscratch):
    """@prd T-379.1"""
    _refused(jscratch, "python JUDGE docs/prd/orders T-009.9 out/guide.md", [
        "prd_judge: cannot judge T-009.9: no test case T-009.9 in RTMP/docs/prd/orders/test-cases/",
        "prd_judge: hint: check the T-id"])


@given("J0")
def test_not_a_judged_case(jscratch):
    """@prd T-379.2"""
    _refused(jscratch, "python JUDGE docs/prd/orders T-001.1 out/guide.md", [
        "prd_judge: cannot judge T-001.1: T-001.1 is not a judged case (its expect has no rubric:)",
        "prd_judge: hint: judge only a case with rubric:"])


@given("J0", "JB1")
def test_empty_rubric(jscratch):
    """@prd T-379.3"""
    _refused(jscratch, CMD, [RUBRIC_MSG, LINT_HINT])


@given("J0", "JB2")
def test_blank_rubric_item(jscratch):
    """@prd T-379.4"""
    _refused(jscratch, CMD, [RUBRIC_MSG, LINT_HINT])


@given("J0", "JB3")
def test_repeated_rubric_item(jscratch):
    """@prd T-379.5"""
    _refused(jscratch, CMD, [
        "prd_judge: cannot judge T-001.9: T-001.9: rubric repeats an item, so an answer cannot name each one",
        "prd_judge: hint: make each item distinct"])


@given("J0")
def test_bad_threshold(jscratch):
    """@prd T-379.6"""
    s = jscratch
    s.replies(["BOTH"])
    lines = ["prd_judge: cannot judge T-001.9: T-001.9: threshold must be a number in (0, 1]", LINT_HINT]
    for k, step in enumerate(["JT 0", "JT 1.5", "JT true", "JT '0.8'", "JD"], 1):
        label = f"run_{k}"
        r = s.run(CMD, setup=[step], label=label)
        check(r, {"exit": 2, "stdout": "", "stderr_exact_lines": lines}, s, label)
        assert s.calls() == [], f"{label}: CALLS is {s.calls()!r}"


@given("J0")
def test_bad_runs(jscratch):
    """@prd T-379.7"""
    s = jscratch
    s.replies(["BOTH"])
    lines = ["prd_judge: cannot judge T-001.9: T-001.9: runs must be an integer of at least 1", LINT_HINT]
    for k, step in enumerate(["JR 0", "JR true", "JR 2.5", "JR '3'"], 1):
        label = f"run_{k}"
        r = s.run(CMD, setup=[step], label=label)
        check(r, {"exit": 2, "stdout": "", "stderr_exact_lines": lines}, s, label)
        assert s.calls() == [], f"{label}: CALLS is {s.calls()!r}"


@given("J0")
def test_refusal_before_output_and_grader(jscratch):
    """@prd T-379.8"""
    s = jscratch
    s.replies(["BOTH"])
    nothing = {"PRD_JUDGE_CLAUDE": "<tmp>/bin/nothing"}
    runs = [
        ({}, nothing, "python JUDGE docs/prd/orders T-009.9 out/missing.md",
         "prd_judge: cannot judge T-009.9: no test case T-009.9 in RTMP/docs/prd/orders/test-cases/"),
        ({}, nothing, "python JUDGE docs/prd/orders T-001.1 out/missing.md",
         "prd_judge: cannot judge T-001.1: T-001.1 is not a judged case (its expect has no rubric:)"),
        ({"setup": ["JT 7"]}, None, "python JUDGE docs/prd/orders T-001.9 out/missing.md",
         "prd_judge: cannot judge T-001.9: T-001.9: threshold must be a number in (0, 1]"),
    ]
    for k, (extra, env, command, first) in enumerate(runs, 1):
        label = f"run_{k}"
        r = s.run(command, run_env=env, setup=extra.get("setup", ()), label=label)
        check(r, {"exit": 2, "stdout": "", "stderr_first_line": first}, s, label)
        lines = r.err.splitlines()
        assert len(lines) == 2, f"{label}: stderr holds {len(lines)} lines, not two: {r.err!r}"
        for text in ("out/missing.md", "bin/nothing", "bin/grader"):
            assert text not in r.err, f"{label}: stderr holds {text!r}: {r.err!r}"
        assert s.calls() == [], f"{label}: CALLS is {s.calls()!r}"


# -- FR-380 --

@given("J0")
def test_output_file_unreadable(jscratch):
    """@prd T-380.1"""
    s = jscratch
    s.replies(["BOTH"])
    runs = [
        ("python JUDGE docs/prd/orders T-001.9 out/missing.md",
         "prd_judge: cannot judge T-001.9: output file out/missing.md: No such file or directory"),
        ("python JUDGE docs/prd/orders T-001.9 out", "prd_judge: cannot judge T-001.9: output file out: Is a directory"),
    ]
    for k, (command, first) in enumerate(runs, 1):
        label = f"run_{k}"
        r = s.run(command, label=label)
        check(r, {"exit": 2, "stdout": "", "stderr_last_line": "prd_judge: hint: build the output first, then judge it",
                  "stderr_first_line": first}, s, label)
        assert s.calls() == [], f"{label}: CALLS is {s.calls()!r}"
        s.assert_no_record(label)


@given("J0", "JL")
def test_output_file_not_utf8(jscratch):
    """@prd T-380.2"""
    s = jscratch
    _refused(s, "python JUDGE docs/prd/orders T-001.9 out/latin.md", [
        "prd_judge: cannot judge T-001.9: output file out/latin.md is not UTF-8 text",
        "prd_judge: hint: judge a text output"])
    s.assert_no_record()


# -- FR-381 --

@given("J0")
def test_folder_without_prd_md(jscratch):
    """@prd T-381.1"""
    s = jscratch
    s.replies(["BOTH"])
    for k, (folder, err) in enumerate([("nowhere", "prd_judge: RTMP/nowhere: no prd.md\n"),
                                       ("docs/prd", "prd_judge: RTMP/docs/prd: no prd.md\n")], 1):
        label = f"run_{k}"
        r = s.run(f"python JUDGE {folder} T-001.9 out/guide.md", label=label)
        check(r, {"exit": 2, "stdout": "", "stderr": err}, s, label)
        assert s.calls() == [], f"{label}: CALLS is {s.calls()!r}"


@given("J0", "JU")
def test_adoption_table_in_section_8(jscratch):
    """@prd T-381.2"""
    s = jscratch
    s.replies(["BOTH"])
    r = s.run(CMD)
    check(r, {"exit": 2, "stdout": "", "stderr":
              "prd_judge: RTMP/docs/prd/orders/prd.md: section 8: the adoption map moved to adoption.md in "
              "prd-toolkit 0.3; move the table there and leave \"See adoption.md.\"\n"}, s)
    assert s.calls() == [], f"CALLS is {s.calls()!r}"


@given("J0", "JF")
def test_internal_error(jscratch):
    """@prd T-381.3"""
    s = jscratch
    s.replies(["BOTH"])
    before = (s.tmp / "afile").read_bytes()
    r = s.run(CMD + " --runs 1 --record-dir afile")
    check(r, {"exit": 2, "stdout": "", "stderr_single_line_starts": "prd_judge: internal error: FileExistsError: "}, s)
    assert (s.tmp / "afile").read_bytes() == before, "<tmp>/afile changed"
