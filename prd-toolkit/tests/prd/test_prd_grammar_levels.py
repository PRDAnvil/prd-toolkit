"""AC-305.15: prd-format.md gives a stack file's Levels table, what builds an area and the stacks: key of a
test case (docs/prd/prd-toolkit/test-cases/prd-grammar.yaml)."""
from prd_grammar_support import REF, holds_flat


def test_format_reference_gives_stack_levels_and_stacks_key():
    """@prd T-305.15"""
    holds_flat(
        REF("prd-format.md"),
        [
            "## Levels",
            "| Level | Harness command |",
            "A stack builds an area when it is the area's main stack or its Areas table lists the area",
            "The file of the project's main stack has no `## Levels` section: its levels are those of `testing.md`",
            "`stacks:` (optional) lists the stacks the case applies to",
        ],
    )
