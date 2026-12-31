"""prd-grammar: prd-format.md states the stacks folder and the stack part of a Target: line (AC-305.12).

Written from docs/prd/prd-toolkit/test-cases/prd-grammar.yaml alone. The case reads the whole text of
REF(prd-format.md) and applies `holds_flat` on flat(text), as the case file's header defines it. Every
expected value below is the test case's.
"""

from __future__ import annotations

from prd_grammar_support import REF, holds_flat, tok


def test_prd_format_states_the_stacks_folder():
    """@prd T-305.12"""
    holds_flat(
        REF("prd-format.md"),
        tok(
            [
                "A PRD that has a `stacks/` folder is format 3",
                "stacks/<stack>.md optional: one file per stack",
                "# Stack: <stack>",
                "- Main stack: <stack>",
                "## Profile",
                "## Deliverables",
                "## Areas",
                "## Built",
                "| Deliverable | Step | Output | Runs on |",
                "| Area | Boundary |",
                "| ID | Status | Digest | Commit |",
                "`Language`, `Tools`, `Subject`, `Build`, `Test roots`, `Runner setup`, `Code`, `Libraries` "
                "and `Practices`",
                "the rule `stacks`",
                "`stack <stack>`",
                "Target: must be one or more of pack <name> <X.Y.Z> (<source>), stack <stack>, output language "
                "<code> and url <address>, comma-separated, in that order",
            ]
        ),
    )
