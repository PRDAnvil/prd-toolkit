"""The drift command's limit on a row's command (FR-431), read and run without waiting out 120 s."""
import inspect
import time

from deploy_fixture import deploy_repo
from prdlint import drift, model

OPS = "docs/prd/orders/operations.md"
DRIFT = """## Drift

| Environment | Check | Introspection command |
|---|---|---|
| production | version | `cat .deploy/production/version` |
| production | config | `cat .deploy/production/settings.json` |
"""
SLEEP_ROW = "| staging | version | `sleep 30` |"


def test_row_command_limit_defaults_to_120_seconds():
    """@prd T-431.6: with no timeout given, a row's command gets 120 s."""
    assert inspect.signature(drift.drift_findings).parameters["timeout"].default == 120


def test_row_past_the_limit_is_killed_and_kept_as_a_tool_error(tmp_path):
    """@prd T-431.7: a row's command past a 1 s limit is killed, and the row keeps the timed-out line."""
    root = deploy_repo(tmp_path)
    ops = root / OPS
    text = ops.read_text(encoding="utf-8")
    assert DRIFT in text
    ops.write_text(text.replace(DRIFT, DRIFT.split("| production | version |")[0] + SLEEP_ROW + "\n"), encoding="utf-8")
    line = ops.read_text(encoding="utf-8").splitlines().index(SLEEP_ROW) + 1
    prd = model.load(root / "docs/prd/orders")

    start = time.monotonic()
    findings, errors = drift.drift_findings(prd, root, "staging", timeout=1)
    assert time.monotonic() - start < 10

    assert [f for f in findings if f.rule == "drift-version"] == []
    assert errors == [f"operations.md:{line}: drift staging version: timed out after 1 s"]
