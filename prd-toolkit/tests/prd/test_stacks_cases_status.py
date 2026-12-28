"""A requirement's status in a stack, as the status command counts it (FR-576; test-cases/stacks.yaml)."""
from __future__ import annotations

from stacks_support import (  # noqa: F401 (stacks_case is a fixture)
    BL,
    BM,
    BN,
    ST,
    check,
    crlf_with_trailing_space,
    delete,
    given,
    replace_with,
    stacks_case,
)

IMPORT = "features/import.md"
STATUS_LINE = "Status: live (since 1.0.0)"
GO_REPORT = "python STATUS --stack go docs/prd/orders"


@given(ST, BN)
def test_t576_1_current_digest(stacks_case):
    """@prd T-576.1"""
    r = stacks_case.status(GO_REPORT)
    check(r, exit=0, stderr="",
          exact_lines=["## Stacks", "", "go import: live 0, verified 1, built 0, approved 0, behind 0"])


@given(ST, BN, replace_with(
    IMPORT, 8, "- AC-001.1 When an imported row has a fresh order_key, the importer shall insert the row",
    was="- AC-001.1 When an imported row has a new order_key, the importer shall insert the row"))
def test_t576_2_criterion_changed(stacks_case):
    """@prd T-576.2"""
    r = stacks_case.status(GO_REPORT)
    check(r, exit=0, stderr="",
          exact_lines=["## Stacks", "", "go import: live 0, verified 0, built 0, approved 1, behind 1"])


@given(ST, BN, replace_with(
    "test-cases/import.yaml", 29, "    output: {status: ok, inserted: 1, skipped: 2}",
    was="    output: {status: ok, inserted: 1, skipped: 1}"))
def test_t576_3_test_case_changed(stacks_case):
    """@prd T-576.3"""
    r = stacks_case.status(GO_REPORT)
    check(r, exit=0, stderr="",
          exact_lines=["## Stacks", "", "go import: live 0, verified 0, built 0, approved 1, behind 1"])


@given(ST, BN, replace_with(
    IMPORT, 4, "Status: verified", "Source: src/orders/importer.py:12 @4b57c73b", "  src/orders/rows.py:3 @4b57c73b",
    was=STATUS_LINE))
def test_t576_4_status_and_source_lines(stacks_case):
    """@prd T-576.4"""
    r = stacks_case.status(GO_REPORT)
    check(r, exit=0, stderr="",
          exact_lines=["## Stacks", "", "go import: live 0, verified 1, built 0, approved 0, behind 0"])


@given(ST, BN, crlf_with_trailing_space(IMPORT, 8, "  \t"))
def test_t576_5_line_endings_and_trailing_space(stacks_case):
    """@prd T-576.5"""
    r = stacks_case.status(GO_REPORT)
    check(r, exit=0, stderr="",
          exact_lines=["## Stacks", "", "go import: live 0, verified 1, built 0, approved 0, behind 0"])


@given(ST, BM, replace_with(
    IMPORT, 16,
    "Tests: T-001.1 [integration], T-001.2 [integration], T-001.3 [unit], T-001.4 [acceptance], "
    "T-001.9 [integration]  (test-cases/import.yaml)",
    was="Tests: T-001.1 [integration], T-001.2 [integration], T-001.3 [unit], T-001.4 [acceptance]  "
        "(test-cases/import.yaml)"))
def test_t576_6_missing_test_case(stacks_case):
    """@prd T-576.6"""
    r = stacks_case.status(GO_REPORT)
    check(r, exit=0, stderr="",
          exact_lines=["## Stacks", "", "go import: live 0, verified 1, built 0, approved 0, behind 0"])


@given(ST, delete("stacks/go.md", 25, was="| FR-001 | verified | 9c1e04a77b2f | 4b57c73b |"))
def test_t576_7_no_built_row(stacks_case):
    """@prd T-576.7"""
    r = stacks_case.status(GO_REPORT)
    check(r, exit=0, stderr="",
          exact_lines=["## Stacks", "", "go import: live 0, verified 0, built 0, approved 1, behind 0"])


@given(ST, BN, replace_with(IMPORT, 4, "Status: removed (since 1.0.0)", was=STATUS_LINE))
def test_t576_8_removed_block(stacks_case):
    """@prd T-576.8"""
    r = stacks_case.status(GO_REPORT)
    check(r, exit=0, stderr="",
          exact_lines=["## Stacks", "", "go import: live 0, verified 0, built 0, approved 0, behind 0"])


@given(ST, BL)
def test_t576_9_live_row(stacks_case):
    """@prd T-576.9"""
    r = stacks_case.status(GO_REPORT)
    check(r, exit=0, stderr="",
          exact_lines=["## Stacks", "", "go import: live 1, verified 0, built 0, approved 0, behind 0"])
