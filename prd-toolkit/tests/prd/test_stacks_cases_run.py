"""`prd_stacks.py test`: what it refuses (FR-588) and how it runs a level's tests in a stack (FR-599)."""
from __future__ import annotations

from stacks_support import (  # noqa: F401
    GB,
    GI,
    GL_LINES,
    SC,
    SH,
    SI,
    T,
    check,
    check_files_unchanged,
    delete,
    given,
    go_line,
    insert_after,
    needs_tkbin,
    program,
    replace_with,
    stacks_case,
)

TEST_GO_UNIT = "python STACKS test docs/prd/orders go unit"
TEST_GO_INTEGRATION = "python STACKS test docs/prd/orders go integration"
TEST_GO_COMPONENT = "python STACKS test docs/prd/orders go component"
TEST_PYTHON_UNIT = "python STACKS test docs/prd/orders python unit"

BUILD = "go build -C go -o bin/orders ./cmd/orders"
UNIT = "go test -C go ./..."
INTEGRATION = "pytest tests/integration --stack go"

PYTHON_SUBJECT_LINE = "- Subject: the import job `import_orders`, and the API at the Base URL of the environment"
TESTING_UNIT_ROW = "| unit | `pytest tests/unit` | local | build |"


def _tools_path(case) -> dict[str, str]:
    """The `env:` of most cases: {PATH: "TOOLS:PATH0"}."""
    return {"PATH": case.path("TOOLS", "PATH0")}


@given(SC)
def test_test_usage_errors(stacks_case):  # noqa: F811
    """@prd T-588.9"""
    before = stacks_case.snapshot()
    for command in (
        "python STACKS test docs/prd/orders go",
        "python STACKS test docs/prd/orders go unit integration",
        "python STACKS test docs/prd/orders go unit --area import",
    ):
        r = stacks_case.stacks(command)
        check(r, exit=2, stdout="")
        lines = r.stderr.splitlines()
        assert lines and lines[0].startswith("usage: prd_stacks.py"), f"{command}: stderr {r.stderr!r}"
    check_files_unchanged(stacks_case, before)


@given(SC)
def test_test_unknown_stack(stacks_case):  # noqa: F811
    """@prd T-588.10"""
    check(
        stacks_case.stacks("python STACKS test docs/prd/orders rust unit"),
        exit=2, stdout="", stderr="prd_stacks: stack 'rust' is not a stack of this PRD\n",
    )


@given(SC, SH("go", "sh_touch"), SH("pytest", "sh_touch"))
def test_nothing_built_runs_nothing(stacks_case):  # noqa: F811
    """@prd T-599.1"""
    before = stacks_case.snapshot()
    env = _tools_path(stacks_case)
    for command in (TEST_GO_UNIT, TEST_GO_INTEGRATION):
        check(
            stacks_case.stacks(command, env=env),
            exit=0, stdout="go has built nothing yet; no test to run\n", stderr="",
        )
    check_files_unchanged(stacks_case, before)


@given(SC, GB("built_one"), SH("go", "sh_args"), SH("pytest", "sh_args"), GI)
def test_builds_then_runs_the_level(stacks_case):  # noqa: F811
    """@prd T-599.2"""
    env = _tools_path(stacks_case)
    rtmp = stacks_case.rtmp
    built = f"$ {BUILD}\n{BUILD} in {rtmp}\n"
    check(
        stacks_case.stacks(TEST_GO_UNIT, env=env),
        exit=0, stdout=f"{built}$ {UNIT}\n{UNIT} in {rtmp}\n", stderr="",
    )
    check(
        stacks_case.stacks(TEST_GO_INTEGRATION, env=env),
        exit=0, stdout=f"{built}$ {INTEGRATION}\n{INTEGRATION} in {rtmp}\n", stderr="",
    )


@given(SC, GB("built_one"), SH("go", "sh_exit3"), SH("pytest", "sh_touch"), GI)
def test_failed_build_stops_the_run(stacks_case):  # noqa: F811
    """@prd T-599.3"""
    check(
        stacks_case.stacks(TEST_GO_INTEGRATION, env=_tools_path(stacks_case)),
        exit=3, stdout=f"$ {BUILD}\n", stderr="build failed\n",
    )
    assert not (stacks_case.tools / "pytest.ran").exists(), "the level's command ran after a failed build"


@given(SC, GB("built_one"), SH("go", "sh_args"), SH("pytest", "sh_exit1"), GI)
def test_failed_level_gives_its_exit_code(stacks_case):  # noqa: F811
    """@prd T-599.4"""
    check(
        stacks_case.stacks(TEST_GO_INTEGRATION, env=_tools_path(stacks_case)),
        exit=1,
        stdout=f"$ {BUILD}\n{BUILD} in {stacks_case.rtmp}\n$ {INTEGRATION}\n1 failed\n",
        stderr="",
    )


@given(SC, GB("built_one"), SH("go", "sh_args"), SH("pytest", "sh_killed"), GI)
def test_signal_gives_128_plus_its_number(stacks_case):  # noqa: F811
    """@prd T-599.5"""
    check(
        stacks_case.stacks(TEST_GO_INTEGRATION, env=_tools_path(stacks_case)),
        exit=143,
        stdout=f"$ {BUILD}\n{BUILD} in {stacks_case.rtmp}\n$ {INTEGRATION}\n",
        stderr="",
    )


@given(
    SC,
    GB("built_one"),
    go_line(8, T("l_build_missing")),
    SH("go", "sh_touch"),
    program("broken", "no program\n"),
    GI,
)
def test_command_that_cannot_start(stacks_case):  # noqa: F811
    """@prd T-599.6"""
    env = _tools_path(stacks_case)
    check(
        stacks_case.stacks(TEST_GO_UNIT, env=env),
        exit=127,
        stdout="$ no-such-program-xyz --all\n",
        stderr="prd_stacks: cannot start no-such-program-xyz --all\n",
    )
    replace_with(
        "stacks/go.md", 8, T("l_build_broken"), was="- Build: `no-such-program-xyz --all`"
    )(stacks_case)
    check(
        stacks_case.stacks(TEST_GO_UNIT, env=env),
        exit=127, stdout="$ broken --all\n", stderr="prd_stacks: cannot start broken --all\n",
    )
    assert not (stacks_case.tools / "go.ran").exists(), "the level's command ran after a build that did not start"


@given(SC, GB("built_one"), delete("stacks/go.md", 8, was=GL_LINES[8]), SH("go", "sh_args"), GI)
def test_no_build_line_runs_the_level_alone(stacks_case):  # noqa: F811
    """@prd T-599.7"""
    check(
        stacks_case.stacks(TEST_GO_UNIT, env=_tools_path(stacks_case)),
        exit=0, stdout=f"$ {UNIT}\n{UNIT} in {stacks_case.rtmp}\n", stderr="",
    )


@given(
    needs_tkbin,
    SC,
    GB("built_one"),
    go_line(17, T("l_lv_python")),
    SH("go", "sh_args"),
    SH("python", "sh_args"),
    GI,
)
def test_python_is_the_projects_own(stacks_case):  # noqa: F811
    """@prd T-599.8"""
    rtmp = stacks_case.rtmp
    check(
        stacks_case.stacks(TEST_GO_INTEGRATION, env={"PATH": stacks_case.path("TKBIN", "TOOLS", "PATH0")}),
        exit=0,
        stdout=f"$ {BUILD}\n{BUILD} in {rtmp}\n$ python -m orders_tests\npython -m orders_tests in {rtmp}\n",
        stderr="",
    )


@given(
    SC,
    GB("built_one"),
    go_line(8, T("l_build_here")),
    SH("here", "sh_args"),
    SH("go", "sh_args"),
    GI,
)
def test_program_with_a_slash_from_the_root(stacks_case):  # noqa: F811
    """@prd T-599.9"""
    rtmp = stacks_case.rtmp
    check(
        stacks_case.stacks(
            "python STACKS test prd/orders go unit",
            env=_tools_path(stacks_case),
            cwd=stacks_case.tmp / "docs",
        ),
        exit=0,
        stdout=f"$ tools/here build\nhere build in {rtmp}\n$ {UNIT}\n{UNIT} in {rtmp}\n",
        stderr="",
    )


@given(SC)
def test_level_with_no_command(stacks_case):  # noqa: F811
    """@prd T-599.10"""
    go_component = "prd_stacks: stack go has no Harness command for the level component\n"
    for command, stderr in (
        (TEST_GO_COMPONENT, go_component),
        (
            "python STACKS test docs/prd/orders go nosuch",
            "prd_stacks: stack go has no Harness command for the level nosuch\n",
        ),
        (
            "python STACKS test docs/prd/orders python nosuch",
            "prd_stacks: stack python has no Harness command for the level nosuch\n",
        ),
    ):
        check(stacks_case.stacks(command), exit=2, stdout="", stderr=stderr)
    GB("built_one")(stacks_case)
    check(stacks_case.stacks(TEST_GO_COMPONENT), exit=2, stdout="", stderr=go_component)


@given(SC, replace_with("testing.md", 7, T("l_tm_compound"), was=TESTING_UNIT_ROW), SI)
def test_command_that_is_not_simple(stacks_case):  # noqa: F811
    """@prd T-599.11"""
    check(
        stacks_case.stacks(TEST_PYTHON_UNIT),
        exit=2,
        stdout="",
        stderr=(
            "prd_stacks: the Harness command of the level unit is not one simple command: "
            "cd api && pytest tests/unit\n"
        ),
    )


@given(
    SC,
    insert_after("stacks/python.md", 6, T("l_build_local"), becomes=7, was=PYTHON_SUBJECT_LINE),
    SH("build-here", "sh_args"),
    SH("pytest", "sh_args"),
    GI,
)
def test_main_stack_runs_once_it_has_built(stacks_case):  # noqa: F811
    """@prd T-599.12"""
    env = _tools_path(stacks_case)
    rtmp = stacks_case.rtmp
    check(
        stacks_case.stacks(TEST_PYTHON_UNIT, env=env),
        exit=0, stdout="python has built nothing yet; no test to run\n", stderr="",
    )
    SI(stacks_case)
    check(
        stacks_case.stacks(TEST_PYTHON_UNIT, env=env),
        exit=0,
        stdout=(
            f"$ build-here --all\nbuild-here --all in {rtmp}\n"
            f"$ pytest tests/unit\npytest tests/unit in {rtmp}\n"
        ),
        stderr="",
    )


@given(
    SC,
    GB("built_one"),
    go_line(17, T("l_lv_python")),
    SH("go", "sh_args"),
    SH("python", "sh_caller_env"),
    GI,
)
def test_launcher_runs_the_projects_python_in_the_callers_environment(stacks_case):  # noqa: F811
    """@prd T-599.14"""
    command = "LAUNCHER stacks test docs/prd/orders go integration"
    env = _tools_path(stacks_case)
    other = f"{stacks_case.tmp}/other"
    before = f"$ {BUILD}\n{BUILD} in {stacks_case.rtmp}\n$ python -m orders_tests\n"
    unset = "PRD_CALLER_PATH is not set; PRD_CALLER_VIRTUAL_ENV is not set"
    check(
        stacks_case.launcher(command, env=env),
        exit=0,
        stdout=f"{before}python -m orders_tests; VIRTUAL_ENV is not set; {unset}\n",
        stderr="",
    )
    check(
        stacks_case.launcher(command, env={**env, "VIRTUAL_ENV": other}),
        exit=0,
        stdout=f"{before}python -m orders_tests; VIRTUAL_ENV {other}; {unset}\n",
        stderr="",
    )
