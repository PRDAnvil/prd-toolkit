"""The launcher cases of FR-366 (test-cases/launcher.yaml): the requirements file the launcher hands uv."""

from __future__ import annotations

from pathlib import Path

from launcher_support import LC, LS0, SCRIPTS, log_lines, run_launcher, subprocess_path


def _expected_log(here: str, requirements: str, *args: str) -> list[str]:
    return [
        "python", "find", "--system", ">=3.11,<3.15", "--",
        "run", "--quiet", "--no-project", "--project", here,
        "--python", ">=3.11,<3.15",
        "--with-requirements", f"{here}/{requirements}",
        "python", f"{here}/prd_dispatch.py", *args, "--",
    ]


def _check(r, name: str) -> None:
    assert r.exit == 0, (name, r.stderr)
    assert r.stdout == b"", name
    assert r.stderr == b"", name


def test_publish_and_brief_take_the_publish_requirements(tmp_path: Path) -> None:
    """@prd T-366.1"""
    LS0(tmp_path)
    path = f"{tmp_path}/bin:{subprocess_path()}"
    r1 = run_launcher(["brief", "check", "docs/prd/x/briefs/a.md"], cwd=tmp_path,
                      env={"PATH": path, "UV_STUB_LOG": f"{tmp_path}/brief.log"})
    _check(r1, "run_1")
    r2 = run_launcher(["publish", "docs/prd/x"], cwd=tmp_path,
                      env={"PATH": path, "UV_STUB_LOG": f"{tmp_path}/publish.log"})
    _check(r2, "run_2")
    assert log_lines(tmp_path / "brief.log") == _expected_log(
        SCRIPTS, "requirements-publish.txt", "brief", "check", "docs/prd/x/briefs/a.md")
    assert log_lines(tmp_path / "publish.log") == _expected_log(
        SCRIPTS, "requirements-publish.txt", "publish", "docs/prd/x")


def test_other_commands_or_no_publish_file_take_the_plain_requirements(tmp_path: Path) -> None:
    """@prd T-366.2"""
    LS0(tmp_path)
    here = LC(tmp_path)
    path = f"{tmp_path}/bin:{subprocess_path()}"
    r1 = run_launcher(["brief", "check", "docs/prd/x/briefs/a.md"], cwd=tmp_path,
                      env={"PATH": path, "UV_STUB_LOG": f"{tmp_path}/copy.log"},
                      launcher=f"{tmp_path}/v/prd")
    _check(r1, "run_1")
    r2 = run_launcher(["lint", "docs/prd/x"], cwd=tmp_path,
                      env={"PATH": path, "UV_STUB_LOG": f"{tmp_path}/lint.log"})
    _check(r2, "run_2")
    assert log_lines(tmp_path / "copy.log") == _expected_log(
        here, "requirements.txt", "brief", "check", "docs/prd/x/briefs/a.md")
    assert log_lines(tmp_path / "lint.log") == _expected_log(
        SCRIPTS, "requirements.txt", "lint", "docs/prd/x")
