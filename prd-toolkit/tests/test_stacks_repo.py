"""The stacks_repo eval scaffold: the hello PRD at format 3 with a second stack, in one commit on main."""
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent
SCRIPT = ROOT / "evals/scaffolds/stacks_repo.py"
PRD = "docs/prd/hello"


def _git(repo, *args):
    return subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True, check=True).stdout.strip()


def _scaffold(dst, *args):
    return subprocess.run([sys.executable, "-B", str(SCRIPT), str(dst), *args], capture_output=True, text=True)


def _tool(repo, script, *args):
    """One of the plugin's own scripts, run on the scaffolded repository."""
    return subprocess.run(["uv", "run", "--script", str(ROOT / "scripts" / script), *args], cwd=repo,
                          capture_output=True, text=True)


def _pytest(repo, *args):
    return subprocess.run(["uv", "run", "pytest", "-q", "tests/integration", *args], cwd=repo, capture_output=True, text=True)


@pytest.fixture(scope="module")
def sh_repo(tmp_path_factory):
    dst = tmp_path_factory.mktemp("stacks") / "hello"
    r = _scaffold(dst)
    assert r.returncode == 0, r.stdout + r.stderr
    return dst


def test_default_is_one_commit_on_main_with_a_clean_tree(sh_repo):
    assert _git(sh_repo, "branch", "--show-current") == "main"
    assert _git(sh_repo, "rev-list", "--count", "HEAD") == "1"
    assert _git(sh_repo, "status", "--porcelain") == ""


def test_prd_is_format_3_approved_at_1_0_0_with_fr_001_approved(sh_repo):
    prd_md = (sh_repo / PRD / "prd.md").read_text(encoding="utf-8")
    assert prd_md.startswith("---\nformat: 3\nprd: hello\nversion: 1.0.0\nstatus: Approved\n")
    assert "\n- Main stack: python\n" in prd_md
    assert "| FR-001 | Greet by name | approved | features/hello.md |  |" in prd_md
    assert "### FR-001 Greet by name\nStatus: approved\n" in (sh_repo / PRD / "features/hello.md").read_text(encoding="utf-8")
    assert not (sh_repo / PRD / "adoption.md").exists()


def test_prd_lints_clean_with_this_toolkit(sh_repo):
    r = _tool(sh_repo, "prd_lint.py", PRD)
    assert r.returncode == 0, r.stdout + r.stderr


def test_stack_files_python_has_a_subject_and_sh_has_levels_and_an_areas_row(sh_repo):
    python = (sh_repo / PRD / "stacks/python.md").read_text(encoding="utf-8")
    assert "- Subject: the command `python -m hello`" in python
    assert "## Levels" not in python
    sh = (sh_repo / PRD / "stacks/sh.md").read_text(encoding="utf-8")
    assert "## Levels\n\n| Level | Harness command |\n|---|---|\n| unit | `sh/tests/run` |\n" in sh
    assert "| integration | `uv run pytest tests/integration --stack sh` |" in sh
    assert "## Areas\n\n| Area | Boundary |\n|---|---|\n| hello | `sh/hello` |\n" in sh
    assert "## Built" not in sh


def test_stacks_behind_prints_fr_001_for_the_second_stack(sh_repo):
    r = _tool(sh_repo, "prd_stacks.py", "behind", PRD, "sh")
    assert (r.returncode, r.stdout) == (0, "FR-001 hello not built\n"), r.stdout + r.stderr


def test_ac_001_2_has_a_shared_case_and_one_case_for_each_stack(sh_repo):
    cases = (sh_repo / PRD / "test-cases/hello.yaml").read_text(encoding="utf-8")
    assert "T-001.3:\n  ac: AC-001.2\n  level: integration\n" in cases
    assert "T-001.4:\n  ac: AC-001.2\n  stacks: [python]\n  level: integration\n" in cases
    assert "T-001.5:\n  ac: AC-001.2\n  stacks: [sh]\n  level: integration\n" in cases


def test_there_is_no_implementation_and_the_sh_unit_runner_is_executable(sh_repo):
    tracked = _git(sh_repo, "ls-files").split("\n")
    assert not [p for p in tracked if p.startswith("src/") or p == "sh/hello"]
    assert not [p for p in tracked if p.startswith("tests/") and p != "tests/conftest.py"]
    assert _git(sh_repo, "ls-files", "--stage", "sh/tests/run").startswith("100755 ")
    assert ".prd-toolkit/prd" in tracked and "CLAUDE.md" in tracked


def test_harness_skips_a_test_whose_case_is_not_in_force_for_the_runs_stack(sh_repo, tmp_path):
    repo = tmp_path / "hello"
    shutil.copytree(sh_repo, repo, symlinks=True)
    (repo / "tests/integration").mkdir(parents=True)
    (repo / "tests/integration/test_planted.py").write_text(
        'def test_shared():\n    """@prd T-001.3"""\n\n\n'
        'def test_sh_only():\n    """@prd T-001.5"""\n    raise AssertionError("ran")\n', encoding="utf-8")
    main = _pytest(repo)  # the main stack: the sh-only case is not in force, so its test is skipped
    assert main.returncode == 0 and "1 passed, 1 skipped" in main.stdout, main.stdout + main.stderr
    before = _pytest(repo, "--stack", "sh")  # sh has not built FR-001: none of its cases is in force
    assert before.returncode == 0 and "2 skipped" in before.stdout, before.stdout + before.stderr
    rec = _tool(repo, "prd_stacks.py", "record", PRD, "sh", "--status", "built", "--commit", _git(repo, "rev-parse", "HEAD"), "FR-001")
    assert rec.returncode == 0, rec.stdout + rec.stderr
    after = _pytest(repo, "--stack", "sh")  # built in sh: both cases are in force, and the planted test runs
    assert after.returncode == 1 and "1 failed, 1 passed" in after.stdout, after.stdout + after.stderr


def test_second_go_writes_the_go_stack_file_and_no_go_code(tmp_path):
    dst = tmp_path / "hello"
    r = _scaffold(dst, "--second", "go")
    assert r.returncode == 0, r.stdout + r.stderr
    tracked = _git(dst, "ls-files").split("\n")
    assert not [p for p in tracked if p.endswith(".go") or p.startswith("go/")]
    go = (dst / PRD / "stacks/go.md").read_text(encoding="utf-8")
    assert "- Build: `go build -C go -o bin/hello ./cmd/hello`" in go
    assert "| unit | `go test -C go ./...` |" in go
    assert not (dst / PRD / "stacks/sh.md").exists()
    assert "T-001.5:\n  ac: AC-001.2\n  stacks: [go]\n" in (dst / PRD / "test-cases/hello.yaml").read_text(encoding="utf-8")
    lint = _tool(dst, "prd_lint.py", PRD)
    assert lint.returncode == 0, lint.stdout + lint.stderr
    behind = _tool(dst, "prd_stacks.py", "behind", PRD, "go")
    assert (behind.returncode, behind.stdout) == (0, "FR-001 hello not built\n"), behind.stdout + behind.stderr
    assert _git(dst, "rev-list", "--count", "HEAD") == "1" and _git(dst, "status", "--porcelain") == ""


def test_refuses_a_non_empty_destination(tmp_path):
    (tmp_path / "x.txt").write_text("x", encoding="utf-8")
    r = _scaffold(tmp_path)
    assert r.returncode != 0
    assert "refusing a non-empty destination" in r.stderr
    assert sorted(p.name for p in tmp_path.iterdir()) == ["x.txt"]


def test_refuses_a_second_stack_it_does_not_know(tmp_path):
    r = _scaffold(tmp_path / "hello", "--second", "rust")
    assert r.returncode != 0
    assert "usage: stacks_repo.py <dst> [--second sh|go]" in r.stderr
    assert not (tmp_path / "hello").exists()
