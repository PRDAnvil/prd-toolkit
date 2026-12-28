"""Trace in a PRD with stacks: the T-ids no test cites, per stack (FR-084, FR-085).

Every expected value is the test case's (docs/prd/prd-toolkit/test-cases/trace.yaml).
"""
from __future__ import annotations

from pathlib import Path

from trace_support import (  # noqa: F401  (scratch is a fixture)
    AT_PRD, assert_exact_lines, given_steps, run_trace, scratch, write_lines,
)

AT = "docs/prd/orders/features/import.md:8: "
ADD = f"add `{AT_PRD} T-001.1` to the test that proves it"


def go_main(tmp: Path) -> None:
    write_lines(tmp / "go/main.go", ["package main"])


def assert_silent(r) -> None:
    assert r.stdout == ""
    assert r.stderr == ""
    assert r.exit == 0


@given_steps("N0E", "KS", "KL", "KB:l_built_unit")
def test_unit_case_not_cited_under_the_stacks_roots(scratch):
    """@prd T-084.8"""
    r = run_trace(scratch, "docs/prd/orders")
    assert_exact_lines(r.stdout, [
        AT + "status-current: FR-001 is verified in stack go but T-001.1 has no citing test",
        AT + "t-implemented: T-001.1 (FR-001) is cited by no test under the test roots of stack go; " + ADD + " there",
    ])
    assert r.stderr == ""
    assert r.exit == 1


@given_steps("N0E", "KS", "KL", "KB:l_built_unit", "KG")
def test_unit_case_cited_under_each_stacks_roots(scratch):
    """@prd T-084.9"""
    assert_silent(run_trace(scratch, "docs/prd/orders"))


@given_steps("N0E", "KS", go_main)
def test_shared_case_cited_once_serves_both_stacks(scratch):
    """@prd T-084.10"""
    assert_silent(run_trace(scratch, "docs/prd/orders"))


@given_steps("N0E", "KS", "KL")
def test_requirement_behind_in_the_stack_asks_for_no_citation(scratch):
    """@prd T-084.11"""
    assert_silent(run_trace(scratch, "docs/prd/orders"))


@given_steps("N0E", "KS", "KL", "KB:l_built_unit", "TU", "KG")
def test_unit_case_not_cited_under_the_main_stacks_roots(scratch):
    """@prd T-084.12"""
    r = run_trace(scratch, "docs/prd/orders")
    assert_exact_lines(r.stdout, [
        AT + "status-current: FR-001 is verified but T-001.1 has no citing test",
        AT + "t-implemented: T-001.1 (FR-001) is cited by no test; " + ADD,
    ])
    assert r.stderr == ""
    assert r.exit == 1


@given_steps("N0E", "KS", "TS:approved", "TU")
def test_shared_case_a_second_stack_has_built_is_cited_nowhere(scratch):
    """@prd T-084.13"""
    r = run_trace(scratch, "docs/prd/orders")
    assert_exact_lines(r.stdout, [
        AT + "status-current: FR-001 is verified in stack go but T-001.1 has no citing test",
        AT + "t-implemented: T-001.1 (FR-001), which stack go has built, is cited by no test; " + ADD,
    ])
    assert r.stderr == ""
    assert r.exit == 1


@given_steps("N0E", "KS", "KC:go")
def test_main_stack_is_not_asked_for_a_case_it_leaves_out(scratch):
    """@prd T-084.14"""
    assert_silent(run_trace(scratch, "docs/prd/orders"))


@given_steps("N0E", "KS", "KL", "KB:l_built_unit_built")
def test_status_current_for_a_unit_case_of_a_built_block_in_a_stack(scratch):
    """@prd T-085.5"""
    r = run_trace(scratch, "docs/prd/orders")
    assert_exact_lines(r.stdout, [
        AT + "status-current: FR-001 is built in stack go but T-001.1 has no citing test",
        AT + "t-implemented: T-001.1 (FR-001) is cited by no test under the test roots of stack go; " + ADD + " there",
    ])
    assert r.stderr == ""
    assert r.exit == 1
