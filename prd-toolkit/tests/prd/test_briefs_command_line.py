"""The brief command line (features/briefs.md FR-368; test-cases/briefs.yaml T-368.1 to T-368.3).

Every input, expected value and effect comes from the test cases, the briefs header and testing.md; the steps, the
environment and the runs are briefs_support.py's.
"""
from __future__ import annotations

import re

from briefs_support import R, assert_refused, case_tmp, given, run, snapshot, write_key_to  # noqa: F401


@given("B0")
def test_usage_errors_exit_2(case_tmp):
    """@prd T-368.1"""
    tmp = case_tmp
    before = snapshot(tmp)
    runs = [
        "BRIEF",
        "BRIEF nope",
        "BRIEF check",
        "BRIEF render R",
        "BRIEF check R --bogus",
        "BRIEF scope docs/prd/orders",
    ]
    for command in runs:
        res = run(tmp, command)
        assert res.exit == 2, f"{command}: exit {res.exit}, expected 2\nstdout:\n{res.stdout}\nstderr:\n{res.stderr}"
        assert res.out == b"", f"{command}: stdout is not empty:\n{res.stdout}"
        err_lines = res.stderr.splitlines()
        assert err_lines, f"{command}: stderr is empty"
        assert err_lines[0].startswith("usage: prd_brief.py"), f"{command}: first stderr line:\n{res.stderr}"
        assert err_lines[-1].startswith("prd_brief.py: error: "), f"{command}: last stderr line:\n{res.stderr}"
    # effects: R is unchanged and no other file under <tmp> is written
    after = snapshot(tmp)
    assert after.get(R) == before[R], f"{R} changed"
    assert after == before, (
        f"files under <tmp> changed: added {sorted(set(after) - set(before))}, "
        f"removed {sorted(set(before) - set(after))}, "
        f"changed {sorted(k for k in set(before) & set(after) if before[k] != after[k])}"
    )


def test_help_exits_0(case_tmp):
    """@prd T-368.2"""
    tmp = case_tmp
    runs = ["BRIEF -h", "BRIEF --help", "BRIEF check -h", "BRIEF collect --help"]
    results = []
    for command in runs:
        res = run(tmp, command)
        assert res.exit == 0, f"{command}: exit {res.exit}, expected 0\nstdout:\n{res.stdout}\nstderr:\n{res.stderr}"
        assert res.err == b"", f"{command}: stderr is not empty:\n{res.stderr}"
        out_lines = res.stdout.splitlines()
        assert out_lines, f"{command}: stdout is empty"
        assert out_lines[0].startswith("usage: prd_brief.py"), f"{command}: first stdout line:\n{res.stdout}"
        results.append(res)
    run_1, run_2 = results[0], results[1]
    assert run_1.out == run_2.out, f"run_1's stdout and run_2's differ:\n{run_1.stdout}\n---\n{run_2.stdout}"
    for res, name in ((run_1, "run_1"), (run_2, "run_2")):
        for word in ("scope", "check", "render", "collect"):
            assert re.search(rf"\b{word}\b", res.stdout), f"{name}'s stdout lacks the word {word}:\n{res.stdout}"


_NOT_A_BRIEF = "prd_brief: {}: not a brief file; a brief is briefs/<name>.md in a PRD folder\n"


@given("B0", "W briefs/reports.txt: brief_reports", write_key_to("brief_reports", "x/briefs/a.md"))
def test_not_a_brief_file(case_tmp):
    """@prd T-368.3"""
    tmp = case_tmp
    cases = [
        ("BRIEF check docs/prd/orders/briefs/none.md", "docs/prd/orders/briefs/none.md"),
        ("BRIEF check docs/prd/orders/prd.md", "docs/prd/orders/prd.md"),
        ("BRIEF check docs/prd/orders/briefs/reports.txt", "docs/prd/orders/briefs/reports.txt"),
        ("BRIEF check x/briefs/a.md", "x/briefs/a.md"),
        ("BRIEF render docs/prd/orders/briefs --out out.html", "docs/prd/orders/briefs"),
    ]
    for command, brief in cases:
        res = run(tmp, command)
        assert_refused(res, 2, _NOT_A_BRIEF.format(brief))
    # effects: <tmp>/out.html does not exist
    assert not (tmp / "out.html").exists(), "<tmp>/out.html exists"
