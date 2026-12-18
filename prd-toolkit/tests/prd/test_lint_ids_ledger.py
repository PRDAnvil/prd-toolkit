"""Black-box tests of the id-claimed rule (FR-513), test-cases/lint-ids.yaml T-513.1 to T-513.4.

Each case's own setup runs in a fixture, so a setup step that fails ends the test as an error; a
step written {before: X, command: LINT} runs inside the test body and raises SetupStepError.
"""
from __future__ import annotations

from pathlib import Path

import pytest

from lint_ids_support import (
    FULL,
    I0,
    I1,
    IL,
    LOW,
    NOEA,
    SetupStepError,
    assert_exit,
    assert_lines_any_order_exact,
    assert_stderr_empty,
    git,
    ledger_commit,
    run_ledger_lint,
    warn,
)


@pytest.fixture
def tmp(tmp_path):
    return tmp_path


@pytest.fixture
def case_513_1(tmp, monkeypatch):
    I0(tmp, monkeypatch)
    IL(tmp, LOW, step="IL(LOW)")
    return tmp


@pytest.fixture
def case_513_2(tmp, monkeypatch):
    I0(tmp, monkeypatch)
    IL(tmp, NOEA, step="IL(NOEA)")
    return tmp


@pytest.fixture
def case_513_3(tmp, monkeypatch):
    folder = I1(tmp, monkeypatch)
    IL(tmp, NOEA, step="IL(NOEA)")
    return tmp, folder


@pytest.fixture
def case_513_4(tmp, monkeypatch):
    I0(tmp, monkeypatch)
    IL(tmp, FULL, step="IL(FULL)")
    missing = tmp / "missing.git"
    assert not missing.exists()
    git(tmp, "remote add", "remote", "add", "origin", str(missing))
    sha = ledger_commit(tmp, "update-ref refs/remotes/origin/prd-ids", {"orders.ids": NOEA})
    git(tmp, "update-ref refs/remotes/origin/prd-ids", "update-ref", "refs/remotes/origin/prd-ids", sha)
    return tmp, sha


def test_unclaimed_ids_above_seed(case_513_1):
    """@prd T-513.1"""
    r = run_ledger_lint(case_513_1)
    assert_exit(r, 0)
    assert_lines_any_order_exact(
        r,
        [
            warn("FR-003", "features/api.md:21"),
            warn("AC-003.2", "features/api.md:28"),
            warn("T-003.2", "test-cases/api.yaml:51"),
        ],
    )
    assert_stderr_empty(r)


def test_unclaimed_ids_no_seed(case_513_2):
    """@prd T-513.2"""
    r = run_ledger_lint(case_513_2)
    assert_exit(r, 0)
    assert_lines_any_order_exact(r, [warn("E-001", "errors.md:3"), warn("A-01", "prd.md:113")])
    assert_stderr_empty(r)


def test_no_finding_without_claim_to_check(case_513_3):
    """@prd T-513.3"""
    tmp, folder = case_513_3
    runs = []

    # run_1: a format-1 PRD.
    runs.append(run_ledger_lint(tmp))

    # run_2: a format-2 PRD whose ID ledger holds no orders.ids.
    try:
        folder.insert_after("prd.md", 3, "format: 2")
    except SetupStepError as exc:
        raise SetupStepError(f"step run_2 before: insert after line 3 of prd.md the line format: 2: {exc}") from exc
    sha = ledger_commit(tmp, "run_2 before", {"billing.ids": ["FR-001 2026-12-01 seed"]})
    git(tmp, "run_2 before", "update-ref", "refs/heads/prd-ids", sha)
    runs.append(run_ledger_lint(tmp))

    # run_3: no ref at all.
    git(tmp, "run_3 before", "update-ref", "-d", "refs/heads/prd-ids")
    runs.append(run_ledger_lint(tmp))

    # run_4: a seed line at or above every defined ID.
    IL(tmp, FULL, step="run_4 before: IL(FULL)")
    runs.append(run_ledger_lint(tmp))

    # run_5: a claim line for each ID with no seed.
    IL(tmp, NOEA + ["E-001 2026-12-02 claim", "A-01 2026-12-02 claim"], step="run_5 before: IL(NOEA + claims)")
    runs.append(run_ledger_lint(tmp))

    # each_run: {exit: 0, stdout: "", stderr: ""}
    for n, r in enumerate(runs, start=1):
        assert (r.returncode, r.stdout, r.stderr) == (0, "", ""), (
            f"run_{n}: exit {r.returncode}\n--- stdout ---\n{r.stdout}--- stderr ---\n{r.stderr}"
        )


def test_remote_ref_read_without_reaching_remote(case_513_4):
    """@prd T-513.4"""
    tmp, sha = case_513_4
    r = run_ledger_lint(tmp)
    assert_exit(r, 0)
    assert_lines_any_order_exact(r, [warn("E-001", "errors.md:3"), warn("A-01", "prd.md:113")])
    assert_stderr_empty(r)
    # effects: the one remote ref is still there, at the ledger commit the setup made.
    refs = git(tmp, "effects", "for-each-ref", "--format=%(refname)", "refs/remotes")
    assert refs.splitlines() == ["refs/remotes/origin/prd-ids"], refs
    assert git(tmp, "effects", "rev-parse", "refs/remotes/origin/prd-ids").strip() == sha
