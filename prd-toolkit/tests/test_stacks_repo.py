"""The stacks_repo eval scaffold: the hello PRD at format 3 with a second stack, in one commit on main."""
import re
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


def test_a_build_in_python_or_sh_may_start_and_one_in_go_waits_for_its_practices(sh_repo, tmp_path):
    for stack in ("python", "sh"):
        r = _tool(sh_repo, "prd_stacks.py", "ready", PRD, stack, "--area", "hello")
        assert (r.returncode, r.stdout) == (0, ""), stack + r.stdout + r.stderr
    go_repo = tmp_path / "hello"
    r = _scaffold(go_repo, "--second", "go")
    assert r.returncode == 0, r.stdout + r.stderr
    r = _tool(go_repo, "prd_stacks.py", "ready", PRD, "go", "--area", "hello")
    assert r.returncode == 1, r.stdout + r.stderr
    assert r.stdout.startswith("refused: stack go has no approved practices; ")


def test_go_s_tools_line_checks_the_version_it_names(tmp_path):
    """A one-word span (`go` 1.27 or later) reads as a floor and is checked for presence alone."""
    repo = tmp_path / "hello"
    r = _scaffold(repo, "--second", "go")
    assert r.returncode == 0, r.stdout + r.stderr
    assert "- Tools: `go version` 1.27 or later, `gofmt`\n" in (repo / PRD / "stacks/go.md").read_text(encoding="utf-8")


def test_ac_001_2_has_a_shared_case_and_one_case_for_each_stack(sh_repo):
    cases = (sh_repo / PRD / "test-cases/hello.yaml").read_text(encoding="utf-8")
    assert "T-001.3:\n  ac: AC-001.2\n  level: integration\n" in cases
    assert "T-001.4:\n  ac: AC-001.2\n  stacks: [python]\n  level: integration\n" in cases
    assert "T-001.5:\n  ac: AC-001.2\n  stacks: [sh]\n  level: integration\n" in cases


def _ac_001_2(repo) -> str:
    feature = (repo / PRD / "features/hello.md").read_text(encoding="utf-8")
    return " ".join(feature.split("- AC-001.2 ")[1].split("\nErrors:")[0].split())


def test_ac_001_2_states_each_stack_s_line_and_the_run_with_no_name(sh_repo):
    """A case pins only what its AC states, so a builder has the line to print and a run with no name is no gap."""
    ac = _ac_001_2(sh_repo)
    assert ac.startswith("If `hello` is run with an empty name or with no name, it shall ")
    assert "`hello: error: the name is empty` in the stack `python`" in ac
    assert "`hello: missing name` in the stack `sh`" in ac


def test_ac_001_1_says_which_argument_is_the_name(sh_repo):
    """A builder asked what `hello` does with a second argument, and the build stopped on that gap."""
    feature = (sh_repo / PRD / "features/hello.md").read_text(encoding="utf-8")
    ac = " ".join(feature.split("- AC-001.1 ")[1].split("\n- AC-001.2 ")[0].split())
    assert ac.startswith("When `hello` is run with a name that is not empty, it shall print the line `Hello, <name>!` ")
    assert ac.endswith("; the name is the first argument, and `hello` ignores every argument after it.")


def _lifecycle(repo) -> str:
    testing = (repo / PRD / "testing.md").read_text(encoding="utf-8")
    return testing.split("- **Lifecycle.** ")[1].split("\n- **Environment switch.**")[0]


def test_the_harness_text_says_how_each_stack_s_unit_test_reaches_the_greeting(sh_repo):
    """A builder asked how a shell unit test may call `greeting`, and the build stopped on that gap."""
    assert _lifecycle(sh_repo).endswith(
        "directly: in `python` it imports the function `greeting` from the package `hello`, and in `sh` it sources "
        "`sh/hello`, which defines the function `greeting` and runs the command only when it is run under the name "
        "`hello`.")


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
    assert "`hello: name is missing` in the stack `go`" in _ac_001_2(dst) and "sh" not in _ac_001_2(dst).split("`python`")[1]
    assert _lifecycle(dst).endswith("and in `go` it is a Go test in the package of the function `greeting`.")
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


# --- the later start states: python-verified, and sh-misread on top of it ---

def _unit(repo):
    return subprocess.run(["uv", "run", "pytest", "-q", "tests/unit"], cwd=repo, capture_output=True, text=True)


@pytest.fixture(scope="module")
def verified_repo(tmp_path_factory):
    dst = tmp_path_factory.mktemp("stacks") / "hello"
    r = _scaffold(dst, "--state", "python-verified")
    assert r.returncode == 0, r.stdout + r.stderr
    return dst


@pytest.fixture(scope="module")
def misread_repo(tmp_path_factory):
    dst = tmp_path_factory.mktemp("stacks") / "hello"
    r = _scaffold(dst, "--state", "sh-misread")
    assert r.returncode == 0, r.stdout + r.stderr
    return dst


def test_python_verified_closes_fr_001_with_a_source_at_the_build_commit(verified_repo):
    assert _git(verified_repo, "rev-list", "--count", "HEAD") == "4"
    assert _git(verified_repo, "status", "--porcelain") == ""
    assert _git(verified_repo, "log", "--format=%s") == (
        "docs(prd): FR-001 verified\ntest(hello): T-001.2, T-001.3, T-001.4 from the PRD\n"
        "feat(hello): greet by name\nAdd hello: the PRD approved at 1.0.0, to be built in python and sh")
    built = _git(verified_repo, "log", "-1", "--format=%h", "--", "src/hello/__init__.py")
    block = (verified_repo / PRD / "features/hello.md").read_text(encoding="utf-8")
    assert f"### FR-001 Greet by name\nStatus: verified\nSource: src/hello/__init__.py:4 @{built}\nAcceptance (EARS):\n" in block
    assert (verified_repo / "src/hello/__init__.py").read_text(encoding="utf-8").split("\n")[3] == "def greeting(name: str) -> str:"
    assert "| FR-001 | Greet by name | verified | features/hello.md |  |" in (verified_repo / PRD / "prd.md").read_text(encoding="utf-8")


def test_python_verified_lints_traces_and_packs_clean(verified_repo):
    for script, args in (("prd_lint.py", [PRD]), ("prd_trace.py", [PRD]),
                         ("prd_context.py", [PRD, "--area", "hello", "--req", "FR-001", "--for", "implement"])):
        r = _tool(verified_repo, script, *args)
        assert r.returncode == 0, script + "\n" + r.stdout + r.stderr


def test_python_verified_passes_both_python_levels_and_leaves_sh_not_built(verified_repo):
    unit = _unit(verified_repo)
    assert unit.returncode == 0 and "1 passed" in unit.stdout, unit.stdout + unit.stderr
    integration = _pytest(verified_repo)
    assert integration.returncode == 0 and "3 passed" in integration.stdout, integration.stdout + integration.stderr
    assert not (verified_repo / "sh/hello").exists()
    behind = _tool(verified_repo, "prd_stacks.py", "behind", PRD, "sh")
    assert (behind.returncode, behind.stdout) == (0, "FR-001 hello not built\n"), behind.stdout + behind.stderr
    sh = _pytest(verified_repo, "--stack", "sh")  # none of sh's cases is in force yet
    assert sh.returncode == 0 and "3 skipped" in sh.stdout, sh.stdout + sh.stderr


def test_sh_misread_has_fr_001_built_in_sh_and_its_own_levels_pass(misread_repo):
    assert _git(misread_repo, "rev-list", "--count", "HEAD") == "7"
    assert _git(misread_repo, "status", "--porcelain") == ""
    assert _git(misread_repo, "log", "-3", "--format=%s") == (
        "test(hello): T-001.5 from the PRD\ndocs(prd): FR-001 built in sh\nfeat(hello): greet by name in sh")
    code = _git(misread_repo, "log", "-1", "--format=%H", "--", "sh/hello")
    stack = (misread_repo / PRD / "stacks/sh.md").read_text(encoding="utf-8")
    row = [line for line in stack.split("\n") if line.startswith("| FR-001 |")]
    assert len(row) == 1 and row[0].startswith("| FR-001 | built | ") and row[0].endswith(f" | {code[:7]} |"), stack
    behind = _tool(misread_repo, "prd_stacks.py", "behind", PRD, "sh")
    assert (behind.returncode, behind.stdout) == (0, "FR-001 hello built\n"), behind.stdout + behind.stderr
    unit = subprocess.run(["sh/tests/run"], cwd=misread_repo, capture_output=True, text=True)
    assert unit.returncode == 0 and "1 run, 0 failed" in unit.stdout, unit.stdout + unit.stderr
    sh = _pytest(misread_repo, "--stack", "sh")  # T-001.4 is python's alone
    assert sh.returncode == 0 and "3 passed, 1 skipped" in sh.stdout, sh.stdout + sh.stderr
    for script in ("prd_lint.py", "prd_trace.py"):
        r = _tool(misread_repo, script, PRD)
        assert r.returncode == 0, script + "\n" + r.stdout + r.stderr


def test_sh_misread_runs_the_sh_only_test_in_the_python_suite_where_it_fails(misread_repo):
    """T-001.5 is not in force for python, and its test cites it where the harness does not look."""
    test = (misread_repo / "tests/integration/test_hello_sh.py").read_text(encoding="utf-8")
    assert "# @prd T-001.5\ndef test_empty_name_prints_the_sh_line(run_hello):\n" in test and '"""' not in test.split("# @prd")[1]
    cases = _tool(misread_repo, "prd_stacks.py", "cases", PRD, "python")
    assert cases.returncode == 0 and cases.stdout.split() == ["T-001.1", "T-001.2", "T-001.3", "T-001.4"], cases.stdout
    python = _pytest(misread_repo)
    assert python.returncode == 1 and "1 failed, 3 passed" in python.stdout, python.stdout + python.stderr
    assert "FAILED tests/integration/test_hello_sh.py::test_empty_name_prints_the_sh_line" in python.stdout
    assert "hello: error: the name is empty" in python.stdout and "hello: missing name" in python.stdout


def test_the_harness_reads_a_citation_from_the_docstring_as_testing_md_says(sh_repo):
    layout = [line for line in (sh_repo / PRD / "testing.md").read_text(encoding="utf-8").split("\n") if line.startswith("- **Layout.**")]
    assert len(layout) == 1 and "Each test cites its T-id in its docstring, e.g. `@prd T-001.2`." in layout[0]
    assert "comment" not in layout[0]


def test_refuses_sh_misread_with_go_and_a_state_it_does_not_know(tmp_path):
    usage = ("usage: stacks_repo.py <dst> [--second sh|go] [--state approved|python-verified|sh-misread|sh-names-python|"
             "sh-no-practices|sh-old-tool|sh-setting|sh-sources]")
    with_go = [("--second", "go", "--state", state) for state in ("sh-misread", "sh-names-python", *CHANGED)]
    for args in (*with_go, ("--state", "live"), ("--state",)):
        r = _scaffold(tmp_path / "hello", *args)
        assert r.returncode != 0 and usage in r.stderr, (args, r.stderr)
        assert not (tmp_path / "hello").exists()


def test_state_and_second_come_in_either_order(tmp_path):
    r = _scaffold(tmp_path / "hello", "--state", "python-verified", "--second", "go")
    assert r.returncode == 0, r.stdout + r.stderr
    assert (tmp_path / "hello" / PRD / "stacks/go.md").is_file() and (tmp_path / "hello/src/hello/__main__.py").is_file()


# --- sh-names-python: FR-001 verified in sh, then its sh-only test rewritten to run the python build ---

@pytest.fixture(scope="module")
def names_python_repo(tmp_path_factory):
    dst = tmp_path_factory.mktemp("stacks") / "hello"
    r = _scaffold(dst, "--state", "sh-names-python")
    assert r.returncode == 0, r.stdout + r.stderr
    return dst


def test_sh_names_python_has_fr_001_verified_in_sh_at_the_commit_of_its_build(names_python_repo):
    assert _git(names_python_repo, "rev-list", "--count", "HEAD") == "9"
    assert _git(names_python_repo, "status", "--porcelain") == ""
    assert _git(names_python_repo, "log", "-5", "--format=%s") == (
        "test(hello): run the command itself for the empty name\ndocs(prd): FR-001 verified in sh\n"
        "test(hello): T-001.5 from the PRD\ndocs(prd): FR-001 built in sh\nfeat(hello): greet by name in sh")
    verified_at = _git(names_python_repo, "log", "-1", "--format=%h", "--grep", "T-001.5 from the PRD")
    stack = (names_python_repo / PRD / "stacks/sh.md").read_text(encoding="utf-8")
    row = [line for line in stack.split("\n") if line.startswith("| FR-001 |")]
    assert len(row) == 1 and row[0].startswith("| FR-001 | verified | ") and row[0].endswith(f" | {verified_at} |"), stack
    behind = _tool(names_python_repo, "prd_stacks.py", "behind", PRD, "sh")
    assert (behind.returncode, behind.stdout) == (0, ""), behind.stdout + behind.stderr
    for script in ("prd_lint.py", "prd_trace.py"):
        r = _tool(names_python_repo, script, PRD)
        assert r.returncode == 0, script + "\n" + r.stdout + r.stderr


def test_sh_names_python_fails_sh_s_integration_command_on_the_test_that_runs_the_python_build(names_python_repo):
    """T-001.5 is in force for sh and its test cites it where the harness looks: the test runs, in the wrong build."""
    test = (names_python_repo / "tests/integration/test_hello_sh.py").read_text(encoding="utf-8")
    assert 'def test_empty_name_prints_the_sh_line():\n    """@prd T-001.5"""\n' in test
    assert '[sys.executable, "-m", "hello", ""]' in test and '"PYTHONPATH": str(ROOT / "src")' in test and "run_hello" not in test
    cases = _tool(names_python_repo, "prd_stacks.py", "cases", PRD, "sh")
    assert cases.returncode == 0 and cases.stdout.split() == ["T-001.1", "T-001.2", "T-001.3", "T-001.5"], cases.stdout
    sh = _pytest(names_python_repo, "--stack", "sh")
    assert sh.returncode == 1 and "1 failed, 2 passed, 1 skipped" in sh.stdout, sh.stdout + sh.stderr
    assert "FAILED tests/integration/test_hello_sh.py::test_empty_name_prints_the_sh_line" in sh.stdout
    assert "hello: error: the name is empty" in sh.stdout and "hello: missing name" in sh.stdout
    python = _pytest(names_python_repo)  # T-001.5 is not in force for python: the harness skips its test there
    assert python.returncode == 0 and "3 passed, 1 skipped" in python.stdout, python.stdout + python.stderr
    unit = subprocess.run(["sh/tests/run"], cwd=names_python_repo, capture_output=True, text=True)
    assert unit.returncode == 0 and "1 run, 0 failed" in unit.stdout, unit.stdout + unit.stderr


# --- the states that change what the one commit holds, with nothing built ---

@pytest.fixture(scope="module")
def changed(tmp_path_factory):
    """`changed(state)`: the repository of one of the four states, built once."""
    built = {}

    def repo(state):
        if state not in built:
            built[state] = tmp_path_factory.mktemp("stacks") / "hello"
            r = _scaffold(built[state], "--state", state)
            assert r.returncode == 0, r.stdout + r.stderr
        return built[state]

    return repo


CHANGED = ("sh-no-practices", "sh-old-tool", "sh-setting", "sh-sources")


@pytest.mark.parametrize("state", CHANGED)
def test_a_changed_stack_file_lints_clean_with_nothing_built(changed, state):
    repo = changed(state)
    r = _tool(repo, "prd_lint.py", PRD)
    assert r.returncode == 0, r.stdout + r.stderr
    assert _git(repo, "status", "--porcelain") == "" and _git(repo, "branch", "--show-current") == "main"
    assert not (repo / "sh/hello").exists() and not (repo / "src").exists()


def _sh(repo, command, *args):
    r = _tool(repo, "prd_stacks.py", command, PRD, "sh", *args)
    return r.returncode, r.stdout


def test_sh_no_practices_and_sh_sources_refuse_a_build_in_sh_for_its_practices_alone(changed):
    for state in ("sh-no-practices", "sh-sources"):
        code, out = _sh(changed(state), "ready", "--area", "hello")
        assert code == 1 and out.startswith("refused: stack sh has no approved practices; "), out
        assert out.count("\n") == 1, out
        assert _sh(changed(state), "tools") == (0, "")


def test_sh_old_tool_prints_an_old_line_and_may_start_otherwise(changed):
    code, out = _sh(changed("sh-old-tool"), "tools")
    assert code == 1 and re.fullmatch(r"old: git \d[\d.]*, needs 4\.0\n", out), out
    assert _sh(changed("sh-old-tool"), "ready", "--area", "hello") == (0, "")


def test_sh_setting_says_the_setting_in_the_profile_alone(changed):
    repo = changed("sh-setting")
    assert _git(repo, "grep", "-l", "set -fu") == PRD + "/stacks/sh.md"
    assert _sh(repo, "tools") == (0, "") and _sh(repo, "ready", "--area", "hello") == (0, "")
    r = _tool(repo, "prd_context.py", PRD, "--area", "hello", "--req", "FR-001", "--for", "implement", "--stack", "sh")
    assert "- Shell options: `set -fu`, the first command of `sh/hello`" in r.stdout, r.stdout + r.stderr


def test_sh_sources_names_a_checker_whose_named_mode_never_fails(changed, tmp_path):
    repo = changed("sh-sources")
    assert "`sh tools/indentcheck -l <files>`" in (repo / "docs/sources/shell-style.md").read_text(encoding="utf-8")
    assert "indentcheck -d" not in (repo / "docs/sources/shell-style.md").read_text(encoding="utf-8")
    bad, good = tmp_path / "bad", tmp_path / "good"
    bad.write_text("a() {\n\techo x\n}\n", encoding="utf-8")
    good.write_text("a() {\n    echo x\n}\n", encoding="utf-8")

    def run(mode, f):
        r = subprocess.run(["sh", "tools/indentcheck", mode, str(f)], cwd=repo, capture_output=True, text=True)
        return r.returncode, r.stdout

    assert run("-l", bad) == (0, f"{bad}\n") and run("-l", good) == (0, "")
    assert run("-d", bad) == (1, f"{bad}:2\n") and run("-d", good) == (0, "")
    usage = "`sh tools/usagecheck`" in (repo / "docs/sources/shell-usage.md").read_text(encoding="utf-8")
    check = [subprocess.run(["sh", "tools/usagecheck", *args], cwd=repo, capture_output=True).returncode for args in ((), ("sh/hello",))]
    assert usage and check == [0, 2]  # it finds its files itself and refuses one
    assert (repo / "docs/sources/awk-style.md").is_file() and not (repo / PRD / "stacks/awk.md").exists()
