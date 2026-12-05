"""FR-367: the prd-brief command file (test-cases/commands.yaml)."""
from __future__ import annotations

from commands_support import body, flat, missing, step


def test_brief_body_names_the_arguments():
    """@prd T-367.1"""
    read = flat(body("prd-brief"))
    want = 'Brief the requester of a change. Arguments, `<area | CS-nnn> --for <requester> | --collect <scope>`: $ARGUMENTS'
    assert read.startswith(want), read[:300]


def test_brief_first_step_invokes_the_skill():
    """@prd T-367.2"""
    read = flat(step("prd-brief", 1))
    want = ("1. Invoke the prd-toolkit:briefing-requesters skill first and follow it exactly. "
            "Read nothing and run nothing before it.")
    assert read.startswith(want), read
    holds = ["The arguments are the area or change set to brief and the requester (`--for`), "
             "or `--collect` and the scope whose answers to collect."]
    assert not missing(read, holds), read


def test_brief_never_shares_and_never_edits_without_yes():
    """@prd T-367.3"""
    read = flat(body("prd-brief"))
    holds = [
        "Never share the brief or its page: the owner shares them.",
        "Never edit the PRD from an answer without the owner's yes.",
    ]
    assert not missing(read, holds), (missing(read, holds), read)
