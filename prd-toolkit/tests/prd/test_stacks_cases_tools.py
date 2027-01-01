"""`prd_stacks.py tools`: the versions of a stack's checked tools (FR-589).

Cases: docs/prd/prd-toolkit/test-cases/stacks.yaml, T-589.5 to T-589.13 and T-589.15.
"""
import os
import sys
import time

from stacks_support import (
    GI,
    SH,
    SL,
    T,
    check,
    empty_tools_folder,
    given,
    go_line,
    needs_tkbin,
    program,
    replace,
    stacks_case,  # noqa: F401  (the fixture `given` parametrizes)
)

TOOLS_GO = "python STACKS tools docs/prd/orders go"


def tools_line(key: str):
    """"replace line 6 of stacks/go.md with texts.<key>"."""
    return go_line(6, T(key))


@given(SL, tools_line("l_tools_present"), SH("go", "sh_touch"), SH("gofmt", "sh_touch"))
def test_unchecked_tools_are_not_run(stacks_case):
    """@prd T-589.5"""
    r = stacks_case.stacks(TOOLS_GO, env={"PATH": stacks_case.path("TOOLS", "PATH0")})
    check(r, exit=0, stdout="", stderr="")
    for name in ("go.ran", "gofmt.ran"):
        assert not (stacks_case.tools / name).exists(), f"tools/{name} exists: the program ran"


@given(
    SL,
    tools_line("l_tools_new"),
    SH("go", "sh_go_new"),
    SH("jdk", "sh_jdk"),
    SH("exact", "sh_exact"),
    SH("hundred", "sh_hundred"),
    SH("errtool", "sh_stderr"),
)
def test_new_enough_tools_print_nothing(stacks_case):
    """@prd T-589.6"""
    r = stacks_case.stacks(TOOLS_GO, env={"PATH": stacks_case.path("TOOLS", "PATH0")})
    check(r, exit=0, stdout="", stderr="")


@given(SL, tools_line("l_tools_old"), SH("go", "sh_go_old"), SH("sha256sum", "sh_sha"))
def test_old_tools_are_printed(stacks_case):
    """@prd T-589.7"""
    r = stacks_case.stacks(TOOLS_GO, env={"PATH": stacks_case.path("TOOLS", "PATH0")})
    check(r, exit=1, stdout="old: go 1.25.4, needs 1.27\nold: sha256sum 9.4, needs 9.5\n", stderr="")


@given(
    SL,
    tools_line("l_tools_unknown"),
    SH("fails", "sh_fails"),
    SH("silent", "sh_silent"),
    SH("go", "sh_touch"),
    program("broken", "no program\n"),
)
def test_unreadable_versions_are_unknown(stacks_case):
    """@prd T-589.8"""
    r = stacks_case.stacks(TOOLS_GO, env={"PATH": stacks_case.path("TOOLS", "PATH0")})
    check(
        r,
        exit=1,
        stdout=(
            "unknown: fails, needs 1.0\nunknown: silent, needs 1.0\n"
            "unknown: go, needs 1.27\nunknown: broken, needs 1.0\n"
        ),
        stderr="",
    )
    assert not (stacks_case.tools / "go.ran").exists(), "tools/go.ran exists: go ran"


def _exists(pid: int) -> bool:
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:  # a process of another user holds the id
        return True
    return True


@given(SL, tools_line("l_tools_slow"), SH("slow", "sh_slow"))
def test_slow_tool_is_killed_with_its_group(stacks_case):
    """@prd T-589.9"""
    start = time.monotonic()
    # testing.md, Waits: the run is waited for up to 60 seconds; a wait that runs out fails the test.
    r = stacks_case.stacks(TOOLS_GO, env={"PATH": stacks_case.path("TOOLS", "PATH0")}, timeout=60)
    ended = time.monotonic()
    check(r, exit=1, stdout="unknown: slow, needs 1.0\n", stderr="")
    assert 9 <= ended - start <= 30, f"the run took {ended - start:.1f} seconds"

    lines = (stacks_case.tools / "slow.pids").read_text(encoding="utf-8").splitlines()
    assert len(lines) == 2, f"tools/slow.pids holds {lines!r}, not two lines"
    left = [int(line) for line in lines]
    while left := [pid for pid in left if _exists(pid)]:
        assert time.monotonic() - ended < 5, f"processes {left} still exist 5 seconds after the run"
        time.sleep(0.1)


@given(SL, tools_line("l_tools_mixed"), SH("jdk", "sh_jdk"), SH("go", "sh_go_old"))
def test_missing_and_old_tools_in_line_order(stacks_case):
    """@prd T-589.10"""
    r = stacks_case.stacks(TOOLS_GO, env={"PATH": stacks_case.path("TOOLS", "PATH0")})
    check(r, exit=1, stdout="missing: no-such-program-xyz\nold: go 1.25.4, needs 1.27\n", stderr="")


@given(needs_tkbin, SL, tools_line("l_tools_python_version"), SH("python", "sh_python2"))
def test_project_python_is_checked(stacks_case):
    """@prd T-589.11"""
    r = stacks_case.stacks(TOOLS_GO, env={"PATH": stacks_case.path("TKBIN", "TOOLS", "PATH0")})
    check(r, exit=1, stdout="old: python 2.7.18, needs 3.0\n", stderr="")


@given(needs_tkbin, SL, tools_line("l_tools_python"), empty_tools_folder)
def test_toolkit_python_does_not_count(stacks_case):
    """@prd T-589.12"""
    r = stacks_case.stacks(TOOLS_GO, env={"PATH": stacks_case.path("TKBIN", "TOOLS")})
    check(r, exit=1, stdout="missing: python\n", stderr="")


@given(SL, tools_line("l_tools_venv"), SH("venv", "sh_venv"), SH("here", "sh_here"))
def test_environment_and_directory_of_a_checked_tool(stacks_case):
    """@prd T-589.13"""
    env = {"PATH": stacks_case.path("TOOLS", "PATH0")}

    run_1 = stacks_case.stacks(TOOLS_GO, env={**env, "VIRTUAL_ENV": sys.prefix})
    check(run_1, exit=1, stdout="old: venv 1.0, needs 2.0\n", stderr="")

    run_2 = stacks_case.stacks(TOOLS_GO, env={**env, "VIRTUAL_ENV": str(stacks_case.tmp / "other")})
    check(run_2, exit=0, stdout="", stderr="")

    replace("stacks/go.md", 6, T("l_tools_here_version"))(stacks_case)
    run_3 = stacks_case.stacks(TOOLS_GO, env=env)
    check(run_3, exit=1, stdout="old: here 2.0, needs 9.0\n", stderr="")

    GI(stacks_case)
    run_4 = stacks_case.stacks(TOOLS_GO, env=env)
    check(run_4, exit=1, stdout="old: here 3.0, needs 9.0\n", stderr="")


@given(SL, tools_line("l_tools_python_version"), SH("python", "sh_python2"), SH("venv", "sh_venv"))
def test_launcher_checks_the_projects_tools(stacks_case):
    """@prd T-589.15"""
    command = "LAUNCHER stacks tools docs/prd/orders go"
    env = {"PATH": stacks_case.path("TOOLS", "PATH0")}

    run_1 = stacks_case.launcher(command, env=env)
    check(run_1, exit=1, stdout="old: python 2.7.18, needs 3.0\n", stderr="")

    replace("stacks/go.md", 6, T("l_tools_venv"))(stacks_case)
    run_2 = stacks_case.launcher(command, env=env)
    check(run_2, exit=1, stdout="old: venv 1.0, needs 2.0\n", stderr="")

    run_3 = stacks_case.launcher(command, env={**env, "VIRTUAL_ENV": f"{stacks_case.tmp}/other"})
    check(run_3, exit=0, stdout="", stderr="")
