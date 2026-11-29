"""scripts/ci-local.sh keeps uv's managed Pythons visible to each job, as it keeps uv's cache (E-108)."""
import os
import subprocess
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "ci-local.sh"

WORKFLOW = """\
name: stub
jobs:
  show:
    steps:
      - run: "echo uv-python-dir=${UV_PYTHON_INSTALL_DIR:-unset}"
"""


def run(tmp_path, **extra):
    wf = tmp_path / "wf.yml"
    wf.write_text(WORKFLOW, encoding="utf-8")
    env = dict(os.environ, CI_LOCAL_WORKFLOW=str(wf))
    env.pop("CI_LOCAL_JOBS", None)
    env.pop("UV_PYTHON_INSTALL_DIR", None)
    env.update(extra)
    return subprocess.run([str(SCRIPT), "HEAD"], capture_output=True, text=True, env=env, cwd=tmp_path)


def shown(r):
    lines = [l for l in (r.stdout + r.stderr).splitlines() if l.startswith("uv-python-dir=")]
    assert len(lines) == 1, r.stdout + r.stderr
    return lines[0].split("=", 1)[1]


def test_a_job_sees_uv_managed_pythons_of_the_real_home(tmp_path):
    r = run(tmp_path)
    assert r.returncode == 0, r.stdout + r.stderr
    assert shown(r) == f"{os.environ['HOME']}/.local/share/uv/python"


def test_a_set_uv_python_install_dir_is_kept(tmp_path):
    keep = tmp_path / "pythons"
    r = run(tmp_path, UV_PYTHON_INSTALL_DIR=str(keep))
    assert r.returncode == 0, r.stdout + r.stderr
    assert shown(r) == str(keep)
