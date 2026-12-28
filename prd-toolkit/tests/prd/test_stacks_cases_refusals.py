"""The --stack requests the context command refuses, and the order of its checks (FR-581)."""
from stacks_support import (  # noqa: F401  (stacks_case: fixture)
    F3, GM, MS, PY, S0, ST, check, given, insert_after, stacks_case,
)


@given(ST)
def test_stack_needs_area(stacks_case):
    """@prd T-581.19"""
    run_1 = stacks_case.context("python CTX docs/prd/orders --stack go")
    run_2 = stacks_case.context("python CTX docs/prd/orders --stack rust")
    for r in (run_1, run_2):
        check(r, exit=2, stdout="", stderr="prd_context: --stack needs --area\n")


@given(ST)
def test_the_checks_of_for_and_req_come_first(stacks_case):
    """@prd T-581.20"""
    run_1 = stacks_case.context("python CTX docs/prd/orders --for implement --stack go")
    run_2 = stacks_case.context("python CTX docs/prd/orders --req FR-001 --stack go")
    run_3 = stacks_case.context("python CTX docs/prd/orders --req , --stack go")
    check(run_1, exit=2, stdout="", stderr="prd_context: --for implement needs --area\n")
    check(run_2, exit=2, stdout="", stderr="prd_context: --req needs --area\n")
    check(run_3, exit=2, stdout="", stderr="prd_context: --req names no ID\n")


@given(ST)
def test_a_value_that_is_no_stack_of_the_prd(stacks_case):
    """@prd T-581.21"""
    run_1 = stacks_case.context("python CTX docs/prd/orders --area import --stack rust")
    run_2 = stacks_case.context("python CTX docs/prd/orders --area import --stack Go")
    run_3 = stacks_case.context("python CTX docs/prd/orders --area nope --stack rust")
    check(run_1, exit=2, stdout="", stderr="prd_context: stack 'rust' is not a stack of this PRD\n")
    check(run_2, exit=2, stdout="", stderr="prd_context: stack 'Go' is not a stack of this PRD\n")
    check(run_3, exit=2, stdout="")
    lines = run_3.stderr.splitlines()
    assert len(lines) == 1, run_3.stderr
    assert lines[0].startswith("prd_context: unknown area 'nope'; areas: "), run_3.stderr


@given(S0)
def test_a_prd_with_no_stacks_folder_configures_no_stack(stacks_case):
    """@prd T-581.22"""
    r = stacks_case.context("python CTX docs/prd/orders --area import --stack python")
    check(r, exit=2, stdout="", stderr="prd_context: stack 'python' is not a stack of this PRD\n")


@given(ST)
def test_the_json_error_document_of_each_refusal(stacks_case):
    """@prd T-581.23"""
    run_1 = stacks_case.context("python CTX docs/prd/orders --area import --stack rust --json")
    run_2 = stacks_case.context("python CTX docs/prd/orders --stack go --json")
    run_3 = stacks_case.context("python CTX docs/prd/orders --area api --stack go --json")
    check(
        run_1,
        exit=2,
        stdout='{"interface": 1, "kind": "context", "error": "stack \'rust\' is not a stack of this PRD"}\n',
        stderr="prd_context: stack 'rust' is not a stack of this PRD\n",
    )
    check(
        run_2,
        exit=2,
        stdout='{"interface": 1, "kind": "context", "error": "--stack needs --area"}\n',
        stderr="prd_context: --stack needs --area\n",
    )
    check(
        run_3,
        exit=2,
        stdout='{"interface": 1, "kind": "context", "error": '
               '"stack \'go\' neither is the main stack of area \'api\' nor lists it"}\n',
        stderr="prd_context: stack 'go' neither is the main stack of area 'api' nor lists it\n",
    )


@given(ST)
def test_a_stack_that_neither_is_main_nor_lists_the_area(stacks_case):
    """@prd T-581.24"""
    run_1 = stacks_case.context("python CTX docs/prd/orders --area api --stack go")
    run_2 = stacks_case.context("python CTX docs/prd/orders --area api --stack go --for implement")
    run_3 = stacks_case.context("python CTX docs/prd/orders --area api --stack go --req FR-999")
    for r in (run_1, run_2, run_3):
        check(
            r,
            exit=2,
            stdout="",
            stderr="prd_context: stack 'go' neither is the main stack of area 'api' nor lists it\n",
        )


@given(
    S0, F3, MS(16), PY, GM,
    insert_after("features/api.md", 2, "Target: stack go", "", becomes=3),
)
def test_the_project_main_stack_on_an_area_with_its_own(stacks_case):
    """@prd T-581.25"""
    run_1 = stacks_case.context("python CTX docs/prd/orders --area api --stack python")
    run_2 = stacks_case.context("python CTX docs/prd/orders --area import --stack go")
    check(
        run_1,
        exit=2,
        stdout="",
        stderr="prd_context: stack 'python' neither is the main stack of area 'api' nor lists it\n",
    )
    check(
        run_2,
        exit=2,
        stdout="",
        stderr="prd_context: stack 'go' neither is the main stack of area 'import' nor lists it\n",
    )
