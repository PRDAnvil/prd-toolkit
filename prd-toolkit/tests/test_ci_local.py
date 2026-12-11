"""scripts/ci-local.sh runs the PR workflow's jobs locally in a clean HOME (prd-toolkit 0.8.1, Task 11)."""
import os
import subprocess
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "ci-local.sh"
REPO = SCRIPT.parent.parent

WORKFLOW = """\
name: stub
jobs:
  good:
    steps:
      - uses: actions/checkout@v4
      - run: "echo base=${{ github.event.pull_request.base.sha }}"
      - run: "echo home=$HOME"
  bad:
    steps:
      - run: "echo before"
      - run: "false"
      - run: "echo never-reached"
"""


def run(tmp_path, *args, jobs=None):
    wf = tmp_path / "wf.yml"
    wf.write_text(WORKFLOW, encoding="utf-8")
    env = dict(os.environ, CI_LOCAL_WORKFLOW=str(wf))
    env.pop("CI_LOCAL_JOBS", None)
    if jobs:
        env["CI_LOCAL_JOBS"] = jobs
    return subprocess.run([str(SCRIPT), *args], capture_output=True, text=True, env=env, cwd=tmp_path)


def head():
    return subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO, capture_output=True, text=True, check=True).stdout.strip()


def test_per_job_lines_and_exit_code(tmp_path):
    r = run(tmp_path, "HEAD")
    out = r.stdout + r.stderr
    assert r.returncode == 1, out
    assert "ci-local: good pass" in r.stdout
    assert "ci-local: bad fail" in r.stdout
    assert "never-reached" not in out


def test_base_sha_is_substituted_with_merge_base(tmp_path):
    r = run(tmp_path, "HEAD")
    assert f"base={head()}" in r.stdout + r.stderr


def test_home_is_not_the_real_one(tmp_path):
    r = run(tmp_path, "HEAD")
    homes = [l for l in (r.stdout + r.stderr).splitlines() if l.startswith("home=")]
    assert len(homes) == 1
    assert homes[0] != f"home={os.environ['HOME']}"


def test_job_subset_and_all_pass_exits_zero(tmp_path):
    r = run(tmp_path, "HEAD", jobs="good")
    assert r.returncode == 0, r.stdout + r.stderr
    assert "ci-local: good pass" in r.stdout
    assert "ci-local: bad" not in r.stdout  # a bare "bad" can be part of the base SHA the good job echoes


def run_wf(tmp_path, text, *args, script=SCRIPT):
    wf = tmp_path / "wf2.yml"
    wf.write_text(text, encoding="utf-8")
    env = dict(os.environ, CI_LOCAL_WORKFLOW=str(wf))
    env.pop("CI_LOCAL_JOBS", None)
    return subprocess.run([str(script), *args], capture_output=True, text=True, env=env, cwd=tmp_path)


def test_a_step_reading_stdin_does_not_eat_the_job_list(tmp_path):
    r = run_wf(tmp_path, "jobs:\n  first:\n    steps:\n      - run: cat >/dev/null\n  second:\n    steps:\n      - run: 'true'\n", "HEAD")
    assert r.returncode == 0, r.stdout + r.stderr
    assert "ci-local: first pass" in r.stdout
    assert "ci-local: second pass" in r.stdout


def test_leftover_expression_is_unsupported(tmp_path):
    r = run_wf(tmp_path, "jobs:\n  a:\n    steps:\n      - run: echo ${{ secrets.X }}\n", "HEAD")
    assert r.returncode == 2
    assert "ci-local: unsupported" in r.stderr


def test_unhonoured_key_is_unsupported(tmp_path):
    for where in ("    needs: b\n    steps:\n      - run: 'true'\n", "    steps:\n      - run: 'true'\n        working-directory: x\n"):
        r = run_wf(tmp_path, "jobs:\n  a:\n" + where, "HEAD")
        assert r.returncode == 2, r.stdout + r.stderr
        assert "ci-local: unsupported" in r.stderr


def test_substitution_is_the_merge_base_not_the_base(tmp_path):
    repo = tmp_path / "repo"
    (repo / "scripts").mkdir(parents=True)
    script = repo / "scripts" / "ci-local.sh"
    script.write_bytes(SCRIPT.read_bytes())
    script.chmod(0o755)

    def g(*a):
        return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *a], cwd=repo, capture_output=True, text=True, check=True).stdout.strip()

    g("init", "-q", "-b", "main")
    g("add", "scripts")
    g("commit", "-q", "-m", "a")
    fork = g("rev-parse", "HEAD")
    g("checkout", "-q", "-b", "feature")
    (repo / "f").write_text("b")
    g("add", "f")
    g("commit", "-q", "-m", "b")
    g("checkout", "-q", "main")
    (repo / "m").write_text("c")
    g("add", "m")
    g("commit", "-q", "-m", "c")
    main_head = g("rev-parse", "main")
    g("checkout", "-q", "feature")
    assert fork != main_head
    r = run_wf(tmp_path, "jobs:\n  a:\n    steps:\n      - run: echo got=${{ github.event.pull_request.base.sha }}\n", "main", script=script)
    assert r.returncode == 0, r.stdout + r.stderr
    assert f"got={fork}" in r.stdout
    assert main_head not in r.stdout


def test_each_job_gets_its_own_fresh_home(tmp_path):
    wf = ("jobs:\n  writer:\n    steps:\n      - run: 'touch \"$HOME/left-by-writer\" && ls -A \"$HOME\"'\n"
          "  reader:\n    steps:\n      - run: 'test -z \"$(ls -A \"$HOME\")\" && echo reader-home-empty'\n")
    r = run_wf(tmp_path, wf, "HEAD")
    assert r.returncode == 0, r.stdout + r.stderr
    assert "ci-local: writer pass" in r.stdout and "ci-local: reader pass" in r.stdout
    assert "reader-home-empty" in r.stdout


# -- narrow mode (issue #130): scripts/ci_local_narrow.py chooses the test-integration files --

import importlib.util

_spec = importlib.util.spec_from_file_location("ci_local_narrow", REPO / "scripts" / "ci_local_narrow.py")
narrow = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(narrow)

ADOPTION = """\
# Adoption map

| Area | State | Boundary |
|---|---|---|
| status | adopted | `prd-toolkit/scripts/prd_status.py` |
| status-next | adopted | `prd-toolkit/scripts/prdlint/nextpart.py` |
| help | adopted | `prd-toolkit/scripts/prd_help.py`, `prd-toolkit/references/help/**` |
| lint-cli | adopted | `prd-toolkit/scripts/prd_lint.py` |
| gates | not started | `prd-toolkit/scripts/prd_gates.py` |
| agents | not started | `prd-toolkit/agents/**` |
| site-docs | adopted | `scripts/site_docs.py` |
"""

SUITE_FILES = {
    "test_status_report.py": "from status_support import x\n",
    "status_support.py": "",
    "test_status_next_work.py": "from status_next_support import y\n",
    "status_next_support.py": "",
    "test_help_text.py": "from help_support import z\n",
    "help_support.py": "from lint_cli_support import w\n",
    "test_lint_cli_args.py": "from lint_cli_support import w\n",
    "lint_cli_support.py": "",
    "test_site_docs_check.py": "",
    "test_nfr_uv_cache.py": "",
}


def fake_root(tmp_path):
    root = tmp_path / "root"
    (root / "docs/prd/prd-toolkit").mkdir(parents=True)
    (root / "docs/prd/prd-toolkit/adoption.md").write_text(ADOPTION, encoding="utf-8")
    suite = root / "prd-toolkit/tests/prd"
    suite.mkdir(parents=True)
    for name, text in SUITE_FILES.items():
        (suite / name).write_text(text, encoding="utf-8")
    return root


def chosen(tmp_path, *changed):
    files, why = narrow.select(fake_root(tmp_path), list(changed))
    return files, why


SITE = "tests/prd/test_site_docs_check.py"


def test_narrow_one_area_runs_its_files_and_site_docs(tmp_path):
    files, why = chosen(tmp_path, "prd-toolkit/scripts/prd_status.py")
    assert files == [SITE, "tests/prd/test_status_report.py"]
    assert why == "narrowed: site-docs status"


def test_narrow_longest_area_wins_status_next_is_not_status(tmp_path):
    files, _ = chosen(tmp_path, "prd-toolkit/scripts/prdlint/nextpart.py")
    assert files == [SITE, "tests/prd/test_status_next_work.py"]


def test_narrow_features_test_cases_and_own_tests_select_the_area(tmp_path):
    for path in ("docs/prd/prd-toolkit/features/help.md", "docs/prd/prd-toolkit/test-cases/help.yaml",
                 "prd-toolkit/tests/prd/test_help_text.py", "prd-toolkit/references/help/en.yaml"):
        files, _ = chosen(tmp_path / path.replace("/", "-"), path)
        assert files == ["tests/prd/test_help_text.py", SITE], path


def test_narrow_hyphenated_area_from_features(tmp_path):
    files, _ = chosen(tmp_path, "docs/prd/prd-toolkit/test-cases/status-next.yaml")
    assert files == [SITE, "tests/prd/test_status_next_work.py"]


def test_narrow_nfr(tmp_path):
    files, _ = chosen(tmp_path, "docs/prd/prd-toolkit/nfr.md")
    assert files == ["tests/prd/test_nfr_uv_cache.py", SITE]


def test_narrow_neutral_files_select_only_site_docs(tmp_path):
    files, why = chosen(tmp_path, "docs/prd/prd-toolkit/prd.md", ".prd-toolkit/prd_status.py", "prd-toolkit/tests/test_x.py",
                        "prd-toolkit/agents/prd-tester.md", "CLAUDE.md")
    assert files == [SITE]
    assert why == "narrowed: site-docs"


def test_narrow_shared_files_run_the_whole_suite(tmp_path):
    cases = {
        "docs/prd/prd-toolkit/contracts/cli.yaml": "shared file",
        "docs/prd/prd-toolkit/testing.md": "shared file",
        "prd-toolkit/pyproject.toml": "shared file",
        "prd-toolkit/tests/conftest.py": "shared test file",
        "prd-toolkit/tests/fixtures/valid/orders/prd.md": "shared test file",
        "prd-toolkit/tests/prd/lint_cli_support.py": "support file other areas import",
        "prd-toolkit/scripts/prdlint/model.py": "no adopted area claims it",
        "prd-toolkit/scripts/prd_gates.py": "no adopted area claims it",
    }
    for path, reason in cases.items():
        files, why = chosen(tmp_path / reason.replace(" ", "-") / path.replace("/", "-"), "prd-toolkit/scripts/prd_status.py", path)
        assert files == ["tests/prd"], path
        assert why == f"full: {path} ({reason})"


def test_narrow_own_support_file_is_not_shared(tmp_path):
    files, _ = chosen(tmp_path, "prd-toolkit/tests/prd/status_support.py")
    assert files == [SITE, "tests/prd/test_status_report.py"]


# -- ci-local.sh --narrow, end to end on a scratch repository --

NARROW_WF = ("jobs:\n  other:\n    steps:\n      - run: echo other-ran\n"
             "  test-integration:\n    steps:\n      - run: \"echo pytest -q -n auto tests/prd\"\n")


def scratch_repo(tmp_path, changed):
    repo = tmp_path / "repo"
    (repo / "scripts").mkdir(parents=True)
    for name in ("ci-local.sh", "ci_local_narrow.py"):
        (repo / "scripts" / name).write_bytes((SCRIPT.parent / name).read_bytes())
    (repo / "scripts" / "ci-local.sh").chmod(0o755)
    root = fake_root(tmp_path)
    for p in root.rglob("*"):
        if p.is_file():
            dest = repo / p.relative_to(root)
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(p.read_bytes())

    def g(*a):
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false",
                        "-c", "core.hooksPath=/dev/null", *a], cwd=repo, capture_output=True, text=True, check=True)

    g("init", "-q", "-b", "main")
    g("add", "-A")
    g("commit", "-q", "-m", "base")
    g("checkout", "-q", "-b", "feature")
    target = repo / changed
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text("changed\n", encoding="utf-8")
    g("add", "-A")
    g("commit", "-q", "-m", "change")
    return repo


def run_narrow(tmp_path, changed, *args, env_narrow=None):
    repo = scratch_repo(tmp_path, changed)
    wf = tmp_path / "wf.yml"
    wf.write_text(NARROW_WF, encoding="utf-8")
    env = dict(os.environ, CI_LOCAL_WORKFLOW=str(wf))
    env.pop("CI_LOCAL_JOBS", None)
    env.pop("CI_LOCAL_NARROW", None)
    if env_narrow:
        env["CI_LOCAL_NARROW"] = env_narrow
    return subprocess.run([str(repo / "scripts" / "ci-local.sh"), *args], capture_output=True, text=True, env=env, cwd=tmp_path)


def test_narrow_flag_rewrites_only_test_integration(tmp_path):
    r = run_narrow(tmp_path, "prd-toolkit/scripts/prd_status.py", "--narrow", "main")
    assert r.returncode == 0, r.stdout + r.stderr
    lines = r.stdout.splitlines()
    assert "ci-local: test-integration narrowed: site-docs status" in lines
    assert f"ci-local:   {SITE}" in lines
    assert "pytest -q -n auto tests/prd/test_site_docs_check.py tests/prd/test_status_report.py" in lines
    assert "other-ran" in lines
    assert lines[-2:] == ["ci-local: other pass", "ci-local: test-integration pass (narrowed)"]


def test_narrow_env_var_is_the_flag(tmp_path):
    r = run_narrow(tmp_path, "prd-toolkit/scripts/prd_status.py", "main", env_narrow="1")
    assert r.returncode == 0, r.stdout + r.stderr
    assert "ci-local: test-integration pass (narrowed)" in r.stdout.splitlines()


def test_narrow_shared_file_runs_whole_suite_unmarked(tmp_path):
    r = run_narrow(tmp_path, "docs/prd/prd-toolkit/testing.md", "--narrow", "main")
    assert r.returncode == 0, r.stdout + r.stderr
    lines = r.stdout.splitlines()
    assert "ci-local: test-integration full: docs/prd/prd-toolkit/testing.md (shared file)" in lines
    assert "pytest -q -n auto tests/prd" in lines
    assert lines[-1] == "ci-local: test-integration pass"


def test_narrow_failing_job_says_narrowed(tmp_path):
    repo_wf = NARROW_WF.replace("echo pytest -q -n auto tests/prd", "false pytest -q -n auto tests/prd")
    repo = scratch_repo(tmp_path, "prd-toolkit/scripts/prd_status.py")
    wf = tmp_path / "wf.yml"
    wf.write_text(repo_wf, encoding="utf-8")
    env = dict(os.environ, CI_LOCAL_WORKFLOW=str(wf))
    env.pop("CI_LOCAL_JOBS", None)
    env.pop("CI_LOCAL_NARROW", None)
    r = subprocess.run([str(repo / "scripts" / "ci-local.sh"), "--narrow", "main"], capture_output=True, text=True, env=env, cwd=tmp_path)
    assert r.returncode == 1
    assert r.stdout.splitlines()[-1] == "ci-local: test-integration fail (narrowed)"


def test_without_the_flag_nothing_is_narrowed(tmp_path):
    r = run_narrow(tmp_path, "prd-toolkit/scripts/prd_status.py", "main")
    assert r.returncode == 0, r.stdout + r.stderr
    assert "narrow" not in r.stdout + r.stderr
    assert "pytest -q -n auto tests/prd" in r.stdout.splitlines()
