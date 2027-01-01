"""The environment the launcher hands the stacks command, and every other command (FR-600).

Cases: docs/prd/prd-toolkit/test-cases/launcher.yaml, T-600.1 and T-600.2.
"""
from __future__ import annotations

from launcher_support import LS1, Run, log_lines, run_launcher, subprocess_path


def _check_silent(r: Run) -> None:
    """each_run: exit 0, and nothing on stdout or stderr."""
    assert (r.exit, r.stdout, r.stderr) == (0, b"", b"")


def test_stacks_gets_the_callers_path_and_virtual_env(tmp_path):
    """@prd T-600.1"""
    LS1(tmp_path)
    path = f"{tmp_path}/bin:{subprocess_path()}"
    venv = f"{tmp_path}/my env"
    args = ["stacks", "tools", "docs/prd/x", "go"]
    runs = (
        ("env1.log", {"VIRTUAL_ENV": venv}),
        ("env2.log", {}),
        ("env3.log", {"PRD_CALLER_PATH": "/old", "PRD_CALLER_VIRTUAL_ENV": "/old/env"}),
    )
    for log, own in runs:
        env = {"PATH": path, "UV_STUB_LOG": str(tmp_path / log), **own}
        _check_silent(run_launcher(args, tmp_path, env))

    assert log_lines(tmp_path / "env1.log") == [
        f"PATH={path}",
        f"VIRTUAL_ENV={venv}",
        f"PRD_CALLER_PATH={path}",
        f"PRD_CALLER_VIRTUAL_ENV={venv}",
    ]
    for log in ("env2.log", "env3.log"):
        assert log_lines(tmp_path / log) == [
            f"PATH={path}",
            "VIRTUAL_ENV is not set",
            f"PRD_CALLER_PATH={path}",
            "PRD_CALLER_VIRTUAL_ENV=",
        ], log


def test_any_other_command_gets_neither_variable(tmp_path):
    """@prd T-600.2"""
    LS1(tmp_path)
    path = f"{tmp_path}/bin:{subprocess_path()}"
    venv = f"{tmp_path}/my env"
    for log, args in (("lint.log", ["lint", "docs/prd/stacks"]), ("none.log", [])):
        env = {"PATH": path, "UV_STUB_LOG": str(tmp_path / log), "VIRTUAL_ENV": venv}
        _check_silent(run_launcher(args, tmp_path, env))

    for log in ("lint.log", "none.log"):
        assert log_lines(tmp_path / log) == [
            f"PATH={path}",
            f"VIRTUAL_ENV={venv}",
            "PRD_CALLER_PATH is not set",
            "PRD_CALLER_VIRTUAL_ENV is not set",
        ], log
