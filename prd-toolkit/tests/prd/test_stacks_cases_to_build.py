"""stacks: the requirements a stack has still to build, and the test cases in force for it (FR-590, FR-591).

Every input and expected value comes from docs/prd/prd-toolkit/test-cases/stacks.yaml (T-590.1 to
T-591.3) and the steps its header defines.
"""
from stacks_support import (  # noqa: F401  (stacks_case: fixture)
    BUILT_MIX_LINES,
    CP,
    GB_built_mix,
    GO_IMPORT_ROW,
    SC,
    T,
    T5,
    check,
    delete,
    given,
    replace_with,
    stacks_case,
    status_line,
)

# The edits T-590.3 and T-590.5 make after SC: FR-002 removed, FR-003 as-built, FR-001 approved.
REMOVED_AS_BUILT_APPROVED = (
    status_line("api", 10, "Status: removed (since 1.1.0)"),
    status_line("api", 22, "Status: as-built"),
    status_line("import", 4, "Status: approved"),
)


# -- FR-590 --


@given(SC, GB_built_mix)
def test_behind_prints_each_state(stacks_case):
    """@prd T-590.1"""
    check(
        stacks_case.stacks("python STACKS behind docs/prd/orders go"),
        exit=0,
        stdout="UJ-01 api not built\nFR-002 api behind\nFR-003 api built\n",
        stderr="",
    )


@given(SC, GB_built_mix, replace_with("stacks/go.md", 32, T("l_built_3stale"), was=BUILT_MIX_LINES[32]))
def test_a_built_row_with_a_stale_digest_is_behind(stacks_case):
    """@prd T-590.2"""
    check(
        stacks_case.stacks("python STACKS behind docs/prd/orders go"),
        exit=0,
        stdout="UJ-01 api not built\nFR-002 api behind\nFR-003 api behind\n",
        stderr="",
    )


@given(SC, REMOVED_AS_BUILT_APPROVED)
def test_a_removed_or_as_built_block_is_not_to_build(stacks_case):
    """@prd T-590.3"""
    check(
        stacks_case.stacks("python STACKS behind docs/prd/orders go"),
        exit=0,
        stdout="UJ-01 api not built\nFR-001 import not built\n",
        stderr="",
    )


@given(
    SC,
    GB_built_mix,
    status_line("api", 10, "Status: approved"),
    status_line("api", 22, "Status: built"),
)
def test_the_main_stack_reads_the_status_lines(stacks_case):
    """@prd T-590.4"""
    check(
        stacks_case.stacks("python STACKS behind docs/prd/orders python"),
        exit=0,
        stdout="FR-002 api not built\nFR-003 api built\n",
        stderr="",
    )


@given(SC, REMOVED_AS_BUILT_APPROVED)
def test_behind_for_one_area(stacks_case):
    """@prd T-590.5"""
    r1 = stacks_case.stacks("python STACKS behind docs/prd/orders go --area import")
    r2 = stacks_case.stacks("python STACKS behind docs/prd/orders go --area api")
    r3 = stacks_case.stacks("python STACKS behind docs/prd/orders python --area nfr")
    check(r1, exit=0, stdout="FR-001 import not built\n", stderr="")
    check(r2, exit=0, stdout="UJ-01 api not built\n", stderr="")
    check(r3, exit=0, stdout="", stderr="")


@given(SC)
def test_an_area_the_stack_does_not_build_is_refused(stacks_case):
    """@prd T-590.6"""
    r1 = stacks_case.stacks("python STACKS behind docs/prd/orders go --area nfr")
    r2 = stacks_case.stacks("python STACKS behind docs/prd/orders go --area billing")
    check(r1, exit=1, stdout="", stderr="prd_stacks: stack go does not build the area nfr\n")
    check(r2, exit=1, stdout="", stderr="prd_stacks: stack go does not build the area billing\n")


# -- FR-591 --


@given(SC, GB_built_mix, T5, CP)
def test_cases_in_force_for_a_second_stack(stacks_case):
    """@prd T-591.1"""
    check(
        stacks_case.stacks("python STACKS cases docs/prd/orders go"),
        exit=0,
        stdout="T-001.1\nT-001.2\nT-001.3\nT-001.4\nT-003.1\nT-003.2\n",
        stderr="",
    )


@given(SC, GB_built_mix, T5, CP, status_line("api", 10, "Status: approved"))
def test_cases_in_force_for_the_main_stack(stacks_case):
    """@prd T-591.2"""
    check(
        stacks_case.stacks("python STACKS cases docs/prd/orders python"),
        exit=0,
        stdout="T-001.1\nT-001.2\nT-001.3\nT-001.4\nT-001.5\nT-002.1\nT-002.2\nT-003.1\nT-003.2\n"
               "T-004.1\nT-004.2\n",
        stderr="",
    )


@given(SC, GB_built_mix, delete("stacks/go.md", 23, was=GO_IMPORT_ROW))
def test_a_case_of_an_area_no_longer_listed_is_not_in_force(stacks_case):
    """@prd T-591.3"""
    check(
        stacks_case.stacks("python STACKS cases docs/prd/orders go"),
        exit=0,
        stdout="T-003.1\nT-003.2\n",
        stderr="",
    )
