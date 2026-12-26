"""Black-box test of NFR-567: a test's commit starts no background git maintenance."""
from __future__ import annotations

import subprocess
from pathlib import Path

from nfr_support import subprocess_env

_GIT_LOCATION = ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR")
_NO_RUNNER_CONFIG = {"GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_NOSYSTEM": "1"}


def _git(args: list[str], cwd: Path,
         extra: dict[str, str] | None = None) -> subprocess.CompletedProcess[bytes]:
    """Run git with the case's environment, plus `extra` for this command only. The session's
    own GIT_CONFIG_ settings are inherited: the test sets no other git setting."""
    env = subprocess_env({**_NO_RUNNER_CONFIG, **(extra or {})}, drop=_GIT_LOCATION)
    return subprocess.run(["git", *args], cwd=cwd, env=env, stdin=subprocess.DEVNULL,
                          capture_output=True)


def test_commit_starts_no_git_maintenance(tmp_path: Path) -> None:
    """@prd T-567.1"""
    repo = tmp_path / "repo"
    trace = tmp_path / "trace.txt"

    init = _git(["init", "-q", str(repo)], tmp_path)
    assert init.returncode == 0, init.stderr
    (repo / "notes.txt").write_text("hello\n", encoding="utf-8")
    add = _git(["add", "notes.txt"], repo)
    assert add.returncode == 0, add.stderr

    commit = _git(["-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                   "commit", "-q", "-m", "add notes"], repo, {"GIT_TRACE": str(trace)})
    assert commit.returncode == 0, commit.stderr

    lines = trace.read_text(encoding="utf-8", errors="replace").splitlines()
    assert any("git commit" in line for line in lines), lines
    started = [line for line in lines if "git maintenance" in line or "git gc" in line]
    assert started == []
