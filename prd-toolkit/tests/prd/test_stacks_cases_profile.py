"""FR-583: the Profile lines a build in a stack reads (docs/prd/prd-toolkit/test-cases/stacks.yaml)."""
from stacks_support import (  # noqa: F401  (stacks_case is a fixture)
    F3, GL, GL_LINES, MS, PY, S0, SL, T, check, delete, given, go_line, stacks_case,
)

GO = "docs/prd/orders/stacks/go.md"


@given(SL, go_line(8, T("l_build_two")))
def test_build_with_two_commands(stacks_case):
    """@prd T-583.1"""
    check(
        stacks_case.run(),
        exit=1,
        exact_lines=[
            f"{GO}:8: stacks: Profile: Build: must be one simple command in backticks; "
            "got '`go generate -C go ./...` and `go build -C go -o bin/orders ./cmd/orders`'",
        ],
        stderr="",
    )


@given(SL, go_line(8, "- Build: go build -C go ./cmd/orders"))
def test_build_with_no_backticks(stacks_case):
    """@prd T-583.2"""
    check(
        stacks_case.run(),
        exit=1,
        exact_lines=[
            f"{GO}:8: stacks: Profile: Build: must be one simple command in backticks; "
            "got 'go build -C go ./cmd/orders'",
        ],
        stderr="",
    )


@given(SL, go_line(9, "- Test roots: go"))
def test_test_roots_with_no_backticks(stacks_case):
    """@prd T-583.3"""
    check(
        stacks_case.run(),
        exit=1,
        exact_lines=[
            f"{GO}:9: stacks: Profile: Test roots: must be one or more backticked directories, "
            "comma-separated; got 'go'",
        ],
        stderr="",
    )


@given(SL, go_line(9, T("l_roots_out")))
def test_test_roots_outside_the_repository(stacks_case):
    """@prd T-583.4"""
    check(
        stacks_case.run(),
        exit=1,
        any_order_exact=[
            f"{GO}:9: stacks: Profile: Test roots: '.' is not a directory inside the repository",
            f"{GO}:9: stacks: Profile: Test roots: '/opt/go' is not a directory inside the repository",
            f"{GO}:9: stacks: Profile: Test roots: 'go/../lib' is not a directory inside the repository",
        ],
        stderr="",
    )


@given(SL, go_line(9, T("l_roots_overlap")))
def test_test_roots_that_overlap_testing_md(stacks_case):
    """@prd T-583.5"""
    check(
        stacks_case.run(),
        exit=1,
        any_order_exact=[
            f"{GO}:9: stacks: Profile: Test roots: 'tests/' overlaps testing.md's test root 'tests/'",
            f"{GO}:9: stacks: Profile: Test roots: './tests/unit/go/' overlaps testing.md's test root 'tests/'",
        ],
        stderr="",
    )


@given(SL, go_line(10, "- Runner setup: go version"))
def test_runner_setup_with_no_backticks(stacks_case):
    """@prd T-583.6"""
    check(
        stacks_case.run(),
        exit=1,
        exact_lines=[
            f"{GO}:10: stacks: Profile: Runner setup: must be one or more backticked commands, "
            "comma-separated; got 'go version'",
        ],
        stderr="",
    )


@given(SL, delete("stacks/go.md", 7, was=GL_LINES[7]))
def test_stack_with_no_subject(stacks_case):
    """@prd T-583.7"""
    check(
        stacks_case.run(),
        exit=1,
        exact_lines=[
            f"{GO}:3: stacks: Profile needs a '- Subject: <text>' line: "
            "shared tests run against this stack's build",
        ],
        stderr="",
    )


@given(S0, F3, MS(16), PY, GL)
def test_main_stack_with_no_subject(stacks_case):
    """@prd T-583.8"""
    check(
        stacks_case.run(),
        exit=1,
        exact_lines=[
            "docs/prd/orders/stacks/python.md:3: stacks: Profile needs a '- Subject: <text>' line: "
            "shared tests run against this stack's build",
        ],
        stderr="",
    )


@given(SL, delete("stacks/go.md", 9, was=GL_LINES[9]))
def test_unit_level_with_no_test_roots(stacks_case):
    """@prd T-583.9"""
    check(
        stacks_case.run(),
        exit=1,
        exact_lines=[
            f"{GO}:3: stacks: Profile needs a '- Test roots: <directories>' line: "
            "this stack's unit tests need their own place",
        ],
        stderr="",
    )


@given(SL)
def test_every_line_a_build_reads(stacks_case):
    """@prd T-583.10"""
    check(stacks_case.run(), exit=0, stdout="", stderr="")


@given(SL, go_line(6, "- Tools: go 1.27 or later"))
def test_tools_with_no_code_span(stacks_case):
    """@prd T-583.11"""
    check(stacks_case.run(), exit=0, stdout="", stderr="")
