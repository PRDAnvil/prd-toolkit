"""FR-305: what prd-format.md says ready and a deploy do with a component (test-cases/prd-grammar.yaml)."""

from prd_grammar_support import REF, holds_flat


def test_ready_refuses_while_a_component_is_not_verified():
    """@prd T-305.26"""
    holds_flat(
        REF("prd-format.md"),
        [
            "`prd stacks ready` also refuses while a component the area relies on is not verified in that stack, "
            "whether or not the stack has built anything: it prints a `refused:` line for each such component and "
            "exits 1"
        ],
    )


def test_component_of_another_main_stack_takes_no_part_in_a_deploy():
    """@prd T-305.27"""
    holds_flat(
        REF("prd-format.md"),
        [
            "A component whose main stack is not the project's main stack takes no part in a deploy, because a "
            "deploy ships only the project's main stack today"
        ],
    )
