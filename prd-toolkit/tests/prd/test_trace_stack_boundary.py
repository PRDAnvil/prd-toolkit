"""A stack file's Boundary rows: the commit rule in a range and in the commit-msg hook (FR-090, FR-093), and a
tracked file inside both a stack's Boundary and its area's (FR-587).

Every expected value is the test case's (docs/prd/prd-toolkit/test-cases/trace.yaml).
"""
from __future__ import annotations

from pathlib import Path

from trace_support import (  # noqa: F401  (scratch is a fixture)
    git, git_out, given_steps, orders, replace_line, run_hook, run_trace, scratch, write_lines,
)

NO_REFS = "no `Refs:` trailer (`Refs: FR-001`, or `Refs: none (no behaviour change)`)"
ACCEPTED = "prd-toolkit: accepted forms: Refs: FR-001, E-002 | Refs: none (no behaviour change)"


def write_hello(tmp: Path) -> None:
    write_lines(tmp / "go/cmd/hello/main.go", ["package main"])


def commit_hello(tmp: Path) -> None:
    write_hello(tmp)
    git(tmp, "add", "-A")
    git(tmp, "commit", "-q", "-m", "hello")


def commit_stacks(tmp: Path) -> None:
    git(tmp, "add", "-A")
    git(tmp, "commit", "-q", "-m", "stacks", "-m", "Refs: none (no behaviour change)")


def stage_hello(tmp: Path) -> None:
    write_hello(tmp)
    git(tmp, "add", "go/cmd/hello/main.go")


def two_more_tracked_files(tmp: Path) -> None:
    write_lines(tmp / "src/zed.py", ["x = 1"])
    write_lines(tmp / "src/lib/util.py", ["x = 1"])
    git(tmp, "add", "src")


def area_boundary_python_only(tmp: Path) -> None:
    replace_line(orders(tmp) / "adoption.md", 5, "| import | adopted | `src/*.py` |",
                 old="| import | adopted | `src/**` |")


def tracked_go_file_in_src(tmp: Path) -> None:
    write_lines(tmp / "src/main.go", ["package main"])
    git(tmp, "add", "src/main.go")


def go_main_all_tracked(tmp: Path) -> None:
    write_lines(tmp / "go/main.go", ["package main"])
    git(tmp, "add", "-A")


def untracked_app(tmp: Path) -> None:
    write_lines(tmp / "src/app.py", ["x = 1"])


def assert_silent(r) -> None:
    assert r.stdout == ""
    assert r.stderr == ""
    assert r.exit == 0


@given_steps("N0E", "TA:adopted", "KS", "TB", commit_hello)
def test_range_commit_inside_a_stacks_boundary(scratch):
    """@prd T-090.10"""
    sha8 = git_out(scratch, "rev-parse", "HEAD")[:8]
    r = run_trace(scratch, "docs/prd/orders", "--range", "HEAD~1..HEAD")
    assert r.stdout == (f"docs/prd/orders/prd.md:1: commit-refs: commit {sha8} touches go/cmd/hello/main.go "
                        f"inside the Boundary: {NO_REFS}\n")
    assert r.stderr == ""
    assert r.exit == 1


@given_steps("N0E", "TA:adopted", "TB", commit_hello, "KS", commit_stacks)
def test_range_commit_made_before_the_stack_file(scratch):
    """@prd T-090.11"""
    assert_silent(run_trace(scratch, "docs/prd/orders", "--range", "HEAD~2..HEAD"))


@given_steps("N0E", "TA:adopted", "KS", "TB", stage_hello, "TM:add hello")
def test_commit_msg_hook_inside_a_stacks_boundary(scratch):
    """@prd T-093.15"""
    r = run_hook(scratch, "commit-msg", "docs/prd/orders", "msg.txt")
    assert r.stdout == ""
    assert r.stderr == f"prd-toolkit: {NO_REFS}\n{ACCEPTED}\n"
    assert r.exit == 1


@given_steps("N0E", "TA:adopted", "KS", "KA:`src/**`", "TX")
def test_one_tracked_file_inside_both_boundaries(scratch):
    """@prd T-587.1"""
    r = run_trace(scratch, "docs/prd/orders")
    assert r.stdout == ("docs/prd/orders/stacks/go.md:20: stack-boundary: area import: src/app.py is inside this "
                        "Boundary and the Boundary of the area's adoption.md row\n")
    assert r.stderr == ""
    assert r.exit == 1


@given_steps("N0E", "TA:adopted", "KS", "KA:`src/**`", "TX", two_more_tracked_files)
def test_three_tracked_files_inside_both_boundaries(scratch):
    """@prd T-587.2"""
    r = run_trace(scratch, "docs/prd/orders")
    assert r.stdout == ("docs/prd/orders/stacks/go.md:20: stack-boundary: area import: src/app.py is inside this "
                        "Boundary and the Boundary of the area's adoption.md row (and 2 more)\n")
    assert r.stderr == ""
    assert r.exit == 1


@given_steps("N0E", "TA:adopted", area_boundary_python_only, "KS", "KA:`src/*.go`", "TX", tracked_go_file_in_src)
def test_boundaries_that_share_a_folder_and_no_file(scratch):
    """@prd T-587.3"""
    assert_silent(run_trace(scratch, "docs/prd/orders"))


@given_steps("N0E", "KS", "KA:`**`", go_main_all_tracked)
def test_no_stack_boundary_finding_without_an_adoption_map(scratch):
    """@prd T-587.4"""
    assert_silent(run_trace(scratch, "docs/prd/orders"))


@given_steps("N0E", "TA:adopted", "KS", "KA:`src/**`", untracked_app)
def test_an_untracked_file_inside_both_boundaries(scratch):
    """@prd T-587.5"""
    assert_silent(run_trace(scratch, "docs/prd/orders"))
