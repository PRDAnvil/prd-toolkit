"""stacks: what the stacks command takes and refuses, and a stack's missing tools (FR-588, FR-589).

Every input and expected value comes from docs/prd/prd-toolkit/test-cases/stacks.yaml (T-588.1 to
T-589.3) and the steps its header defines.
"""
from stacks_support import (  # noqa: F401  (stacks_case: fixture)
    GL_LINES,
    S0,
    SC,
    SL,
    T,
    check,
    check_files_unchanged,
    delete,
    delete_file,
    given,
    go_line,
    stacks_case,
)

# The five commands of T-588.2 and T-588.3, on the stack python; T-588.4 runs them on the stack rust.
FIVE_COMMANDS = (
    "python STACKS tools docs/prd/orders {}",
    "python STACKS behind docs/prd/orders {}",
    "python STACKS cases docs/prd/orders {}",
    "python STACKS record docs/prd/orders {} --status built --commit 4b57c73b FR-001",
    "python STACKS digest docs/prd/orders {} FR-001",
)


# -- FR-588 --


@given(SC)
def test_a_usage_error_prints_the_usage(stacks_case):
    """@prd T-588.1"""
    before = stacks_case.snapshot()
    for command in (
        "python STACKS",
        "python STACKS list docs/prd/orders go",
        "python STACKS tools docs/prd/orders",
        "python STACKS cases docs/prd/orders go --area import",
        "python STACKS record docs/prd/orders go --status live --commit 4b57c73b FR-001",
        "python STACKS record docs/prd/orders go --commit 4b57c73b FR-001",
        "python STACKS record docs/prd/orders go --status built FR-001",
        "python STACKS record docs/prd/orders go --status built --commit 4b57c73b",
        "python STACKS digest docs/prd/orders go",
        "python STACKS digest docs/prd/orders go FR-001 FR-002",
    ):
        r = stacks_case.stacks(command)
        check(r, exit=2, stdout="")
        first = r.stderr.splitlines()[:1]
        assert first and first[0].startswith("usage: prd_stacks.py"), f"{command}: stderr {r.stderr!r}"
    check_files_unchanged(stacks_case, before)


@given(S0, delete_file("prd.md"))
def test_a_folder_with_no_prd_is_refused(stacks_case):
    """@prd T-588.2"""
    before = stacks_case.snapshot()
    for command in FIVE_COMMANDS:
        r = stacks_case.stacks(command.format("python"))
        check(r, exit=2, stdout="", stderr=f"prd_stacks: {stacks_case.rtmp}/docs/prd/orders: no prd.md\n")
    check_files_unchanged(stacks_case, before)


@given(S0)
def test_a_prd_with_no_stacks_folder_is_refused(stacks_case):
    """@prd T-588.3"""
    before = stacks_case.snapshot()
    for command in FIVE_COMMANDS:
        r = stacks_case.stacks(command.format("python"))
        check(r, exit=2, stdout="", stderr=f"prd_stacks: {stacks_case.rtmp}/docs/prd/orders: no stacks/ folder\n")
    check_files_unchanged(stacks_case, before)


@given(SC)
def test_a_stack_the_prd_does_not_configure_is_refused(stacks_case):
    """@prd T-588.4"""
    before = stacks_case.snapshot()
    for command in FIVE_COMMANDS:
        r = stacks_case.stacks(command.format("rust"))
        check(r, exit=2, stdout="", stderr="prd_stacks: stack 'rust' is not a stack of this PRD\n")
    check_files_unchanged(stacks_case, before)


# -- FR-589 --


@given(SL, go_line(6, T("l_tools_here")))
def test_no_tool_is_missing(stacks_case):
    """@prd T-589.1"""
    check(stacks_case.stacks("python STACKS tools docs/prd/orders go"), exit=0, stdout="", stderr="")


@given(SL, go_line(6, T("l_tools_gone")))
def test_each_missing_tool_is_printed_once(stacks_case):
    """@prd T-589.2"""
    before = stacks_case.snapshot()
    check(
        stacks_case.stacks("python STACKS tools docs/prd/orders go"),
        exit=1,
        stdout="missing: no-such-program-xyz\nmissing: no-such-program-abc\n",
        stderr="",
    )
    check_files_unchanged(stacks_case, before)


@given(SL, delete("stacks/go.md", 6, was=GL_LINES[6]))
def test_a_stack_with_no_tools_line_misses_none(stacks_case):
    """@prd T-589.3"""
    for command in ("python STACKS tools docs/prd/orders go", "python STACKS tools docs/prd/orders python"):
        check(stacks_case.stacks(command), exit=0, stdout="", stderr="")
