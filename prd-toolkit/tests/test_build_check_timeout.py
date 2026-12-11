"""The build check's time limit on a git command or the vendor run (FR-197)."""
import os
import sys
import time
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from prdlint import buildcheck  # noqa: E402


def test_timeout_is_120_seconds():
    """@prd T-197.2"""
    assert buildcheck.TIMEOUT == 120


def test_a_run_past_the_limit_raises_a_tool_error_naming_it(tmp_path, monkeypatch):
    """@prd T-197.3"""
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    git = bin_dir / "git"
    git.write_text("#!/bin/sh\nexec sleep 30\n")
    git.chmod(0o755)
    monkeypatch.setenv("PATH", f"{bin_dir}:{os.environ['PATH']}")
    monkeypatch.setattr(buildcheck, "TIMEOUT", 1)

    start = time.monotonic()
    with pytest.raises(buildcheck.ToolError) as err:
        buildcheck._run(["git", "--no-pager", "diff", "base..HEAD"])
    assert time.monotonic() - start < 10
    assert str(err.value) == "git diff timed out after 1 s"

    start = time.monotonic()
    with pytest.raises(buildcheck.ToolError) as err:
        buildcheck._run(["sleep", "30"], what="vendor")
    assert time.monotonic() - start < 10
    assert str(err.value) == "vendor timed out after 1 s"
