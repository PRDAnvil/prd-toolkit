"""Black-box tests of FR-519: a change number marks a removed AC on a format-2 PRD.

Every input and expected value comes from docs/prd/prd-toolkit/test-cases/lint-ids.yaml (T-519.1 to
T-519.5) and the conventions at its head (S0, I0, LINT, the line edits).
"""
from __future__ import annotations

from lint_ids_support import (
    I0,
    S0,
    assert_contains,
    assert_contains_line,
    assert_exit,
    assert_not_contains,
    assert_stderr_empty,
    run_ledger_lint,
    run_lint,
)


def test_removed_ac_under_change_number_leaves_nfr_without_live_ac(tmp_path, monkeypatch):
    """@prd T-519.1"""
    folder = I0(tmp_path, monkeypatch)
    folder.replace(
        "nfr.md",
        6,
        "- AC-004.1 (removed in CH-001) The API shall answer getOrder within 300 ms at p95 under 50 requests/s.",
    )

    r = run_ledger_lint(tmp_path)

    assert_exit(r, 1)
    assert_contains_line(
        r,
        "docs/prd/orders/nfr.md:3: fr-has-ac: NFR-004 has no live acceptance criteria; "
        "remove the requirement instead",
    )
    assert_stderr_empty(r)


def test_removed_ac_under_change_number_is_cited_and_not_ears_checked(tmp_path, monkeypatch):
    """@prd T-519.2"""
    folder = I0(tmp_path, monkeypatch)
    folder.replace(
        "features/import.md",
        8,
        "- AC-001.1 (removed in CH-001) When an imported row has a new order_key, the importer inserts the row",
    )

    r = run_ledger_lint(tmp_path)

    assert_exit(r, 1)
    assert_contains(
        r,
        [
            "docs/prd/orders/test-cases/import.yaml:2: id-removed-reused: test case T-001.1 cites removed AC-001.1",
            "docs/prd/orders/test-cases/import.yaml:54: id-removed-reused: test case T-001.4 cites removed AC-001.1",
        ],
    )
    assert_not_contains(r, "ac-ears: AC-001.1")
    assert_stderr_empty(r)


def test_removed_ac_under_change_number_needs_no_test(tmp_path, monkeypatch):
    """@prd T-519.3"""
    folder = I0(tmp_path, monkeypatch)
    folder.replace(
        "features/api.md",
        16,
        "- AC-002.2 (removed in CH-001) If the order id does not exist, the API shall respond 404 with error "
        "ORDER_NOT_FOUND.",
    )
    folder.replace("test-cases/api.yaml", 19, "  ac: AC-002.1")

    r = run_ledger_lint(tmp_path)

    # The case's output has no exit key: the exit code is not asserted (lint-ids.yaml header).
    assert_not_contains(r, "ac-has-test:")
    assert_stderr_empty(r)


def test_change_number_marks_no_ac_removed_on_format_1(tmp_path, monkeypatch):
    """@prd T-519.4"""
    folder = S0(tmp_path, monkeypatch)
    folder.replace(
        "nfr.md",
        6,
        "- AC-004.1 (removed in CH-001) The API shall answer getOrder within 300 ms at p95 under 50 requests/s.",
    )

    r = run_lint(tmp_path)

    # The case's output has no exit key: the exit code is not asserted (lint-ids.yaml header).
    assert_not_contains(r, "fr-has-ac: NFR-004")
    assert_stderr_empty(r)


def test_two_digit_change_number_marks_no_ac_removed(tmp_path, monkeypatch):
    """@prd T-519.5"""
    folder = I0(tmp_path, monkeypatch)
    folder.replace(
        "nfr.md",
        6,
        "- AC-004.1 (removed in CH-01) The API shall answer getOrder within 300 ms at p95 under 50 requests/s.",
    )

    r = run_ledger_lint(tmp_path)

    # The case's output has no exit key: the exit code is not asserted (lint-ids.yaml header).
    assert_not_contains(r, "fr-has-ac: NFR-004")
    assert_stderr_empty(r)
