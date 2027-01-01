"""The prd-practices command's stack argument (docs/prd/prd-toolkit/test-cases/commands.yaml)."""
from __future__ import annotations

from commands_support import flat, missing, step


def test_prd_practices_step_3_takes_a_stack_as_what_to_source():
    """@prd T-293.5"""
    text = flat(step("prd-practices", 3))
    assert missing(text, [
        "It may also name a stack of a PRD that has a `stacks/` folder: the targets are then the areas that "
        "stack builds, their packs are run for that stack, as step 2 of the procedure says, and each practice "
        "taken names the stack.",
    ]) == []
