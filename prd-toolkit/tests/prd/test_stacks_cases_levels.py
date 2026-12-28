"""FR-582: a stack file's Levels table (docs/prd/prd-toolkit/test-cases/stacks.yaml)."""
from stacks_support import (  # noqa: F401  (stacks_case is a fixture)
    GL_LINES, SL, T, append, check, delete_lines, given, go_line, insert_after, now_holds, stacks_case,
)

GO = "docs/prd/orders/stacks/go.md"
HEADER_FINDING = (
    "stacks: Levels header must be '| Level | Harness command |' or '| Level | Harness command | Timeout |'"
)
# The header line with the Timeout column and its delimiter line, as T-582.9 and T-582.10 write them.
TIMEOUT_HEADER = (
    go_line(14, "| Level | Harness command | Timeout |"),
    go_line(15, "|---|---|---|"),
)


@given(SL, append("stacks/python.md", "", "## Levels", "", "| Level | Harness command |", "|---|---|",
                  T("l_py_unit"), so=("## Levels", 8)))
def test_main_stack_with_a_levels_section(stacks_case):
    """@prd T-582.1"""
    check(
        stacks_case.run(),
        exit=1,
        exact_lines=[
            "docs/prd/orders/stacks/python.md:8: stacks: Levels: python is the project's main stack; "
            "its levels are testing.md's",
        ],
        stderr="",
    )


@given(SL, go_line(14, "| Name | Harness command |"))
def test_wrong_header(stacks_case):
    """@prd T-582.2"""
    check(stacks_case.run(), exit=1, exact_lines=[f"{GO}:14: {HEADER_FINDING}"], stderr="")


@given(SL,
       delete_lines("stacks/go.md", 14, *(GL_LINES[n] for n in (14, 15, 16, 17)), then=""),
       now_holds("stacks/go.md", 12, "## Levels", "", "", "## Areas"))
def test_section_with_no_table(stacks_case):
    """@prd T-582.3"""
    check(stacks_case.run(), exit=1, exact_lines=[f"{GO}:12: {HEADER_FINDING}"], stderr="")


@given(SL, insert_after("stacks/go.md", 17, T("l_lv_perf"), becomes=18))
def test_level_testing_md_lacks(stacks_case):
    """@prd T-582.4"""
    check(
        stacks_case.run(),
        exit=1,
        exact_lines=[f"{GO}:18: stacks: level 'performance' is not a level of testing.md"],
        stderr="",
    )


@given(SL, insert_after("stacks/go.md", 17, T("l_lv_unit2"), becomes=18))
def test_level_twice(stacks_case):
    """@prd T-582.5"""
    check(
        stacks_case.run(),
        exit=1,
        exact_lines=[f"{GO}:18: stacks: level 'unit' appears twice"],
        stderr="",
    )


@given(SL, go_line(16, T("l_lv_env")))
def test_command_with_an_env_prefix(stacks_case):
    """@prd T-582.6"""
    check(
        stacks_case.run(),
        exit=1,
        exact_lines=[
            f"{GO}:16: stacks: level unit: Harness command must be one simple command in backticks; "
            "got '`GOFLAGS=-count=1 go test -C go ./...`'",
        ],
        stderr="",
    )


@given(SL, go_line(17, T("l_lv_and")))
def test_command_with_two_commands(stacks_case):
    """@prd T-582.7"""
    check(
        stacks_case.run(),
        exit=1,
        exact_lines=[
            f"{GO}:17: stacks: level integration: Harness command must be one simple command in backticks; "
            "got '`go vet -C go ./... && pytest tests/integration --stack go`'",
        ],
        stderr="",
    )


@given(SL, go_line(16, "| unit | go test -C go ./... |"))
def test_command_with_no_backticks(stacks_case):
    """@prd T-582.8"""
    check(
        stacks_case.run(),
        exit=1,
        exact_lines=[
            f"{GO}:16: stacks: level unit: Harness command must be one simple command in backticks; "
            "got 'go test -C go ./...'",
        ],
        stderr="",
    )


@given(SL, *TIMEOUT_HEADER, go_line(16, T("l_lv_t_ok")), go_line(17, T("l_lv_t_bad")))
def test_timeout_that_is_no_whole_number(stacks_case):
    """@prd T-582.9"""
    check(
        stacks_case.run(),
        exit=1,
        exact_lines=[
            f"{GO}:17: stacks: level integration: Timeout '2m' is not a whole number of seconds of at least 1",
        ],
        stderr="",
    )


@given(SL, *TIMEOUT_HEADER, go_line(16, T("l_lv_t_ok")), go_line(17, T("l_lv_t_empty")))
def test_timeout_column_with_an_empty_cell(stacks_case):
    """@prd T-582.10"""
    check(stacks_case.run(), exit=0, stdout="", stderr="")


@given(SL, go_line(17, T("l_lv_same")))
def test_command_of_testing_md(stacks_case):
    """@prd T-582.11"""
    check(
        stacks_case.run(),
        exit=1,
        exact_lines=[
            f"{GO}:17: stacks: level integration: Harness command is testing.md's own, "
            "so it would test the build of python",
        ],
        stderr="",
    )
