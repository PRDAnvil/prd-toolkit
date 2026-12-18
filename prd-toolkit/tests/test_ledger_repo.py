"""evals/scaffolds/ledger_repo.py: the format-2 start states the format-2 eval cases scaffold from."""
import datetime
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
HELPER = ROOT / "evals/scaffolds/ledger_repo.py"
PRD = ROOT / "scripts/prd"
ORDERS = ROOT / "tests/fixtures/valid/orders"
DIR = "docs/prd/orders"
PLUGINS_FILE = ROOT / "tests/fixtures/installed_plugins.json"


def run(repo: Path, *cmd: str) -> subprocess.CompletedProcess:
    env = {**os.environ, "PRD_PLUGINS_FILE": str(PLUGINS_FILE)}  # lint reads the fixture plugins, not the runner's (E-203)
    return subprocess.run(list(cmd), cwd=repo, capture_output=True, text=True, encoding="utf-8", env=env)


def git(repo: Path, *args: str) -> str:
    r = run(repo, "git", "-c", "user.name=Eval", "-c", "user.email=eval@example.com", *args)
    assert r.returncode == 0, r.stderr
    return r.stdout


def scaffold(tmp_path: Path, state: str) -> Path:
    repo = tmp_path / "repo"
    (repo / "docs/prd").mkdir(parents=True)
    shutil.copytree(ORDERS, repo / DIR)
    git(repo, "init", "-q", "--initial-branch=main")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "init")
    r = run(repo, sys.executable, "-B", str(HELPER), str(repo), DIR, state)
    assert r.returncode == 0, r.stdout + r.stderr
    return repo


def prd_md(repo: Path) -> str:
    return (repo / DIR / "prd.md").read_text(encoding="utf-8")


def test_landed_state(tmp_path):
    repo = scaffold(tmp_path, "landed")
    text = prd_md(repo)
    assert "\nversion: 1.0.1\n" in text and "\nformat: 2\n" in text
    assert "\n| 1.0.1 | CH-001 | " in text
    ledger = git(repo, "--git-dir=.git/origin.git", "show", "prd-ids:orders.ids").splitlines()
    assert ledger[-1] == f"CH-001 {datetime.date.today().isoformat()} claim"
    assert git(repo, "status", "--porcelain") == ""
    assert run(repo, "sh", str(PRD), "lint", DIR).returncode == 0


def test_unreachable_state(tmp_path):
    repo = scaffold(tmp_path, "unreachable")
    r = run(repo, "sh", str(PRD), "change", "ids", "next", DIR, "FR")
    assert r.returncode == 1
    assert "refused: cannot reach the remote origin" in r.stdout + r.stderr


def test_unlanded_branch_state(tmp_path):
    repo = scaffold(tmp_path, "unlanded-branch")
    assert git(repo, "branch", "--show-current").strip() == "prd/wording"
    text = prd_md(repo)
    assert "\nversion: 1.0.1\n" in text
    assert "\n| (patch) | CH-002 | " in text and "; no dry run (wording only) |" in text
    assert git(repo, "rev-parse", "main") == git(repo, "rev-parse", "origin/main")


def test_main_moved_state(tmp_path):
    repo = scaffold(tmp_path, "main-moved")
    assert git(repo, "branch", "--show-current").strip() == "prd/wording"
    assert "\n| 1.0.2 | CH-003 | " in git(repo, "show", f"origin/main:{DIR}/prd.md")
    r = run(repo, "sh", str(PRD), "change", "land", DIR)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "landed CH-002 as 1.0.3" in r.stdout
