"""Black-box test of FR-513 on a PRD that names its trunk (docs/prd/prd-toolkit/test-cases/lint-ids.yaml).

Every input and expected value comes from the test case and the conventions at the head of that file:
I0, "insert X after line N of F", "a ledger commit of <files>", FULL, NOEA, LINT and WARN.
"""
from __future__ import annotations

from pathlib import Path

import pytest

from lint_ids_support import (
    FULL,
    NOEA,
    I0,
    SetupStepError,
    assert_exit,
    assert_lines_any_order_exact,
    assert_stderr_empty,
    git,
    ledger_commit,
    run_ledger_lint,
    warn,
)


def _absent(tmp: Path, name: str, step: str) -> str:
    """`<tmp>/<name>, a folder that does not exist`: the path, as text; one that exists is a step error."""
    path = tmp / name
    if path.exists() or path.is_symlink():
        raise SetupStepError(f"step {step}: {path} exists, and the step names a folder that does not")
    return str(path)


@pytest.fixture
def trunk_dev_two_remotes(tmp_path, monkeypatch) -> Path:
    """T-513.5's setup, in the case's order. It runs in a fixture, so a step that cannot be done
    (SetupStepError) ends the test as an error, not a failure."""
    folder = I0(tmp_path, monkeypatch)

    # insert after line 2 of prd.md (prd: orders) the line trunk: dev
    step = "insert after line 2 of prd.md the line trunk: dev"
    lines = (folder.root / "prd.md").read_text(encoding="utf-8").splitlines()
    if len(lines) < 2 or lines[1] != "prd: orders":
        raise SetupStepError(f"step {step}: line 2 of prd.md is not `prd: orders`")
    folder.insert_after("prd.md", 2, "trunk: dev")

    # in <tmp>: git remote add origin <tmp>/missing.git, a folder that does not exist
    step = "git remote add origin"
    git(tmp_path, step, "remote", "add", "origin", _absent(tmp_path, "missing.git", step))

    # in <tmp>: git remote add upstream <tmp>/missing-up.git, a folder that does not exist
    step = "git remote add upstream"
    git(tmp_path, step, "remote", "add", "upstream", _absent(tmp_path, "missing-up.git", step))

    # in <tmp>: git config branch.dev.remote upstream
    git(tmp_path, "git config branch.dev.remote", "config", "branch.dev.remote", "upstream")

    # git update-ref refs/remotes/origin/prd-ids <a ledger commit of `orders.ids` holding the lines FULL>
    step = "git update-ref refs/remotes/origin/prd-ids"
    sha = ledger_commit(tmp_path, step, {"orders.ids": FULL})
    git(tmp_path, step, "update-ref", "refs/remotes/origin/prd-ids", sha)

    # git update-ref refs/remotes/upstream/prd-ids <a ledger commit of `orders.ids` holding the lines NOEA>
    step = "git update-ref refs/remotes/upstream/prd-ids"
    sha = ledger_commit(tmp_path, step, {"orders.ids": NOEA})
    git(tmp_path, step, "update-ref", "refs/remotes/upstream/prd-ids", sha)

    return tmp_path


def test_lint_ids_ledger_ref_of_the_trunks_remote(trunk_dev_two_remotes):
    """@prd T-513.5"""
    r = run_ledger_lint(trunk_dev_two_remotes)
    assert_exit(r, 0)
    assert_lines_any_order_exact(r, [warn("E-001", "errors.md:3"), warn("A-01", "prd.md:114")])
    assert_stderr_empty(r)
