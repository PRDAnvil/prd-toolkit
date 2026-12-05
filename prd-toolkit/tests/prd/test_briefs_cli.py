"""Characterization tests of the brief command line (features/briefs.md FR-353; test-cases/briefs.yaml)."""
import re

from briefs_support import R, assert_refused, case_tmp, given, run, snapshot, write_key_to  # noqa: F401

NOT_A_BRIEF = "prd_brief: {}: not a brief file; a brief is briefs/<name>.md in a PRD folder\n"


@given("B0")
def test_usage_errors(case_tmp):
    """@prd T-353.1"""
    tmp = case_tmp
    before = snapshot(tmp)
    r_before = (tmp / R).read_bytes()
    for command in ("BRIEF", "BRIEF nope", "BRIEF check", "BRIEF render R", "BRIEF check R --bogus",
                    "BRIEF scope docs/prd/orders"):
        res = run(tmp, command)
        assert res.exit == 2, f"{command}: exit {res.exit}\n{res.stderr}"
        assert res.out == b"", f"{command}: stdout:\n{res.stdout}"
        err = res.stderr.splitlines()
        assert err and err[0].startswith("usage: prd_brief.py"), f"{command}: stderr:\n{res.stderr}"
        assert err[-1].startswith("prd_brief.py: error: "), f"{command}: stderr:\n{res.stderr}"
    assert (tmp / R).read_bytes() == r_before
    assert snapshot(tmp) == before


@given()
def test_help(case_tmp):
    """@prd T-353.2"""
    tmp = case_tmp
    commands = ("BRIEF -h", "BRIEF --help", "BRIEF check -h", "BRIEF collect --help")
    runs = [run(tmp, c) for c in commands]
    # each_run: {exit: 0, stderr: ""}
    for command, res in zip(commands, runs):
        assert res.exit == 0, f"{command}: exit {res.exit}\nstderr:\n{res.stderr}"
        assert res.err == b"", f"{command}: stderr:\n{res.stderr}"
    # relation 1: in each run, the first stdout line starts with `usage: prd_brief.py`
    for command, res in zip(commands, runs):
        lines = res.stdout.splitlines()
        assert lines and lines[0].startswith("usage: prd_brief.py"), f"{command}: stdout:\n{res.stdout}"
    # relation 2: run_1's stdout and run_2's are equal, and each holds scope, check, render and collect as whole words
    run_1, run_2 = runs[0], runs[1]
    assert run_1.out == run_2.out, f"run_1 stdout:\n{run_1.stdout}\nrun_2 stdout:\n{run_2.stdout}"
    for res in (run_1, run_2):
        for word in ("scope", "check", "render", "collect"):
            assert re.search(rf"\b{word}\b", res.stdout), f"help does not hold the word {word}:\n{res.stdout}"


@given("B0", "W briefs/reports.txt: brief_reports", write_key_to("brief_reports", "x/briefs/a.md"))
def test_not_a_brief_file(case_tmp):
    """@prd T-353.3"""
    tmp = case_tmp
    for command, brief in (
        ("BRIEF check docs/prd/orders/briefs/none.md", "docs/prd/orders/briefs/none.md"),
        ("BRIEF check docs/prd/orders/prd.md", "docs/prd/orders/prd.md"),
        ("BRIEF check docs/prd/orders/briefs/reports.txt", "docs/prd/orders/briefs/reports.txt"),
        ("BRIEF check x/briefs/a.md", "x/briefs/a.md"),
        ("BRIEF render docs/prd/orders/briefs --out out.html", "docs/prd/orders/briefs"),
    ):
        assert_refused(run(tmp, command), 2, NOT_A_BRIEF.format(brief))
    assert not (tmp / "out.html").exists()
