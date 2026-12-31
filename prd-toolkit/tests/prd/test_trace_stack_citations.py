"""Trace in a PRD with stacks: the citations it reads and the stale ones it reports (FR-082, FR-083).

Every expected value is the test case's (docs/prd/prd-toolkit/test-cases/trace.yaml).
"""
from __future__ import annotations

from pathlib import Path

from trace_support import (  # noqa: F401  (scratch is a fixture)
    append_line, cite, given_steps, run_trace, scratch, write_go_test,
)


def python_test_cites_the_new_case(tmp: Path) -> None:
    append_line(tmp / "tests/test_orders.py", cite("T-001.2"))


def go_test_cites_the_new_case(tmp: Path) -> None:
    write_go_test(tmp, "T-001.2")


def go_test_cites_an_unknown_case(tmp: Path) -> None:
    write_go_test(tmp, "T-009.1")


@given_steps("N0E", "KS", "KC:py", python_test_cites_the_new_case, go_test_cites_the_new_case)
def test_citation_of_a_case_the_stack_leaves_out(scratch):
    """@prd T-082.3"""
    r = run_trace(scratch, "docs/prd/orders")
    assert r.stdout == "go/import_test.go:2: test-cites-live: cites T-001.2, which does not apply to stack go\n"
    assert r.stderr == ""
    assert r.exit == 1


@given_steps("N0E", "KS", "KC:go", "KB:l_built_go2", python_test_cites_the_new_case)
def test_citation_of_another_stacks_case_under_the_shared_root(scratch):
    """@prd T-082.4"""
    r = run_trace(scratch, "docs/prd/orders")
    assert r.stdout == ""
    assert r.stderr == ""
    assert r.exit == 0


@given_steps("N0E", "KS", go_test_cites_an_unknown_case)
def test_citations_are_read_under_a_stacks_test_root(scratch):
    """@prd T-083.8"""
    r = run_trace(scratch, "docs/prd/orders")
    assert r.stdout == "go/import_test.go:2: test-cites-live: cites T-009.1, which does not exist in the PRD\n"
    assert r.stderr == ""
    assert r.exit == 1


@given_steps("N0E", "KS")
def test_a_stack_test_root_that_does_not_exist(scratch):
    """@prd T-083.9"""
    r = run_trace(scratch, "docs/prd/orders")
    assert r.stdout == ""
    assert r.stderr == ""
    assert r.exit == 0
