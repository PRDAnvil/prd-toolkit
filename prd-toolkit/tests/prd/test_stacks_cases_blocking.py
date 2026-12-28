"""FR-579, the stack a variant uses and what blocks it: black-box tests of test-cases/stacks.yaml."""
from stacks_support import (  # noqa: F401  (stacks_case is a fixture)
    BB,
    BN,
    GO_BUILT_ROW,
    ST,
    VA,
    check,
    delete,
    given,
    part_lines,
    replace_with,
    stacks_case,
)

REPORT = "python STATUS docs/prd/orders"
LIVE = "Status: live (since 1.0.0)"
IMPORT = "features/import.md"
API = "features/api.md"
NO_BUILT_ROW = delete("stacks/go.md", 25, was=GO_BUILT_ROW)


def check_variants(case, *lines: str) -> None:
    """The case's output: exit 0, an empty stderr and the Variants part with these variant lines."""
    r = case.status(REPORT)
    check(r, exit=0, stderr="")
    assert part_lines(r, "Variants") == ["## Variants", "", *lines]


@given(ST, BN, VA)
def test_two_variants_are_releasable_at_once(stacks_case):
    """@prd T-579.1"""
    check_variants(stacks_case, "python: releasable", "go: releasable")


@given(ST, BN, VA, replace_with(IMPORT, 4, "Status: built", was=LIVE))
def test_a_block_built_in_the_main_stack_blocks_the_variant_that_uses_it(stacks_case):
    """@prd T-579.2"""
    check_variants(
        stacks_case,
        "python: 1 blocking: FR-001 (built in python; its tests have not passed)",
        "go: releasable",
    )


@given(ST, BB, VA)
def test_a_block_built_in_a_second_stack_blocks_its_variant(stacks_case):
    """@prd T-579.3"""
    check_variants(
        stacks_case,
        "python: releasable",
        "go: 1 blocking: FR-001 (built in go; its tests have not passed)",
    )


@given(ST, VA)
def test_a_block_behind_in_the_stack_blocks_its_variant(stacks_case):
    """@prd T-579.4"""
    check_variants(stacks_case, "python: releasable", "go: 1 blocking: FR-001 (behind in go)")


@given(ST, VA, NO_BUILT_ROW)
def test_a_live_block_not_built_in_the_stack_blocks_its_variant(stacks_case):
    """@prd T-579.5"""
    check_variants(stacks_case, "python: releasable", "go: 1 blocking: FR-001 (not built in go)")


@given(ST, BN, VA, replace_with(API, 10, "Status: built", was=LIVE))
def test_a_mixed_variant_takes_an_unlisted_area_from_its_main_stack(stacks_case):
    """@prd T-579.6"""
    check_variants(
        stacks_case,
        "python: 1 blocking: FR-002 (built in python; its tests have not passed)",
        "go: 1 blocking: FR-002 (built in python; its tests have not passed)",
    )


@given(ST, VA, replace_with(IMPORT, 4, "Status: removed (since 1.0.0)", was=LIVE))
def test_a_removed_block_blocks_nothing(stacks_case):
    """@prd T-579.7"""
    check_variants(stacks_case, "python: releasable", "go: releasable")


@given(ST, VA, NO_BUILT_ROW, replace_with(IMPORT, 4, "Status: approved", was=LIVE))
def test_a_block_built_in_no_stack_blocks_nothing(stacks_case):
    """@prd T-579.8"""
    check_variants(stacks_case, "python: releasable", "go: releasable")
