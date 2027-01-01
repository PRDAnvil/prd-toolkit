"""The prd-stack command file (FR-603), docs/prd/prd-toolkit/test-cases/commands.yaml."""
from __future__ import annotations

from commands_support import body, flat, missing, only_step

NAME = "prd-stack"


def test_body_names_the_arguments():
    """@prd T-603.1"""
    text = flat(body(NAME))
    expected = (
        "Add a language to a project that has a PRD, or extend one it has. "
        "Arguments, `[<PRD folder>] <stack> [<area> …]`: $ARGUMENTS"
    )
    assert text.startswith(expected), text[:300]


def test_first_step_invokes_the_skill_and_reads_the_procedure():
    """@prd T-603.2"""
    text = flat(only_step(NAME, 1))
    assert text.startswith("1. Invoke the prd-toolkit:adding-stacks skill first."), text
    assert missing(text, [
        "Its first instruction is a Read of `${CLAUDE_PLUGIN_ROOT}/skills/adding-stacks/running-a-stack.md`, "
        "whole (no offset, no limit): make it your next tool call.",
        "Run no command, fetch no page and edit no file before it.",
    ]) == [], text


def test_second_step_maps_the_arguments():
    """@prd T-603.3"""
    text = flat(only_step(NAME, 2))
    assert missing(text, [
        "A first argument that names a folder holding `prd.md` is the PRD folder.",
        "Otherwise find the one `docs/prd/*/prd.md`; if there is more than one, ask which PRD.",
        "The next argument is the stack, the name of its file `stacks/<stack>.md`; "
        "each argument after it is an area of the PRD.",
    ]) == [], text


def test_third_step_asks_for_what_the_arguments_leave_out():
    """@prd T-603.4"""
    text = flat(only_step(NAME, 3))
    assert missing(text, [
        "With no stack named, ask for one.",
        "With no area named, list the PRD's areas and ask which; never choose them yourself.",
    ]) == [], text


def test_fourth_step_follows_the_procedure():
    """@prd T-603.5"""
    text = flat(only_step(NAME, 4))
    assert missing(text, [
        "Follow `${CLAUDE_PLUGIN_ROOT}/skills/adding-stacks/running-a-stack.md` exactly, "
        "starting and stopping where it says, and report as it says.",
    ]) == [], text


def test_fourth_step_writes_and_installs_nothing_on_its_own():
    """@prd T-603.6"""
    text = flat(only_step(NAME, 4))
    assert missing(text, [
        "Nothing outside a scratch directory is written before the owner has decided every item; "
        "you install nothing; and no fact about the language comes from memory.",
    ]) == [], text
