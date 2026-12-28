"""FR-585: the stacks key of a test case (docs/prd/prd-toolkit/test-cases/stacks.yaml)."""
from stacks_support import S0, ST, check, given, stacks_case, stacks_key  # noqa: F401  (stacks_case is a fixture)

CASES = "docs/prd/orders/test-cases"


@given(S0, stacks_key("import", 2, "  stacks: [python]", becomes=3))
def test_key_with_no_stacks_folder(stacks_case):
    """@prd T-585.1"""
    check(
        stacks_case.run(),
        exit=1,
        exact_lines=[f"{CASES}/import.yaml:3: stacks: T-001.1: stacks: needs a stacks/ folder"],
        stderr="",
    )


@given(ST, stacks_key("import", 2, "  stacks: []", becomes=3))
def test_empty_list(stacks_case):
    """@prd T-585.2"""
    check(
        stacks_case.run(),
        exit=1,
        exact_lines=[
            f"{CASES}/import.yaml:3: stacks: T-001.1: stacks: must be a list of one or more stack names",
        ],
        stderr="",
    )


@given(ST, stacks_key("import", 2, "  stacks: go", becomes=3))
def test_string_in_place_of_a_list(stacks_case):
    """@prd T-585.3"""
    check(
        stacks_case.run(),
        exit=1,
        exact_lines=[
            f"{CASES}/import.yaml:3: stacks: T-001.1: stacks: must be a list of one or more stack names",
        ],
        stderr="",
    )


@given(ST, stacks_key("import", 2, "  stacks: [rust, go]", becomes=3))
def test_name_the_prd_does_not_configure(stacks_case):
    """@prd T-585.4"""
    check(
        stacks_case.run(),
        exit=1,
        exact_lines=[f"{CASES}/import.yaml:3: stacks: T-001.1: stacks: rust is not a stack of this PRD"],
        stderr="",
    )


@given(ST, stacks_key("api", 2, "  stacks: [go]", becomes=3))
def test_stack_that_does_not_build_the_area(stacks_case):
    """@prd T-585.5"""
    check(
        stacks_case.run(),
        exit=1,
        exact_lines=[f"{CASES}/api.yaml:3: stacks: T-002.1: stacks: go does not build the area api"],
        stderr="",
    )


@given(ST,
       stacks_key("import", 2, "  stacks: [go, python]", becomes=3),
       stacks_key("import", 20, "  stacks: [python]", becomes=22))
def test_names_that_build_the_area(stacks_case):
    """@prd T-585.6"""
    check(stacks_case.run(), exit=0, stdout="", stderr="")
