"""The `Practices` line of a stack file's Profile, as lint checks it (FR-583, AC-583.10)."""
from __future__ import annotations

from stacks_support import PL, SC, check, given, practices_line, stacks_case  # noqa: F401

FINDING = (
    "docs/prd/orders/stacks/go.md:11: stacks: Profile: Practices: must be 'none (<reason>)'; got '{}'"
)


@given(SC, PL("l_practices_bare"))
def test_practices_line_form(stacks_case):  # noqa: F811
    """@prd T-583.13"""
    check(stacks_case.run(), exit=1, exact_lines=[FINDING.format("none")], stderr="")

    practices_line("l_practices_empty")(stacks_case)
    check(stacks_case.run(), exit=1, exact_lines=[FINDING.format("none ()")], stderr="")

    practices_line("l_practices_yes")(stacks_case)
    check(stacks_case.run(), exit=1, exact_lines=[FINDING.format("yes")], stderr="")

    practices_line("l_practices_more")(stacks_case)
    check(stacks_case.run(), exit=1, exact_lines=[FINDING.format("none (a spike) for now")], stderr="")

    practices_line("l_practices_spike")(stacks_case)
    check(stacks_case.run(), exit=0, stdout="", stderr="")
