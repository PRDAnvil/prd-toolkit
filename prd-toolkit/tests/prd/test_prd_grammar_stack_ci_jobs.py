"""prd-grammar: prd-format.md states what a second stack's CI jobs run (AC-305.23).

Written from docs/prd/prd-toolkit/test-cases/prd-grammar.yaml alone. The case reads the whole text of
REF(prd-format.md) and applies `holds_flat` on flat(text), as the case file's header defines it. The
expected value below is the test case's.
"""

from __future__ import annotations

from prd_grammar_support import REF, holds_flat, tok


def test_prd_format_states_a_second_stacks_ci_jobs():
    """@prd T-305.23"""
    holds_flat(
        REF("prd-format.md"),
        tok(
            [
                "In the generated CI file, each level of a stack other than the project's main stack whose "
                "`testing.md` row has the Gate `build` gets the job `test-<stack>-<level>`, which runs "
                "`prd stacks test <prd_dir> <stack> <level>`: the stack's `Build` command, when it has one, and "
                "then the level's Harness command. For a stack that has built nothing it runs neither and passes.",
            ]
        ),
    )
