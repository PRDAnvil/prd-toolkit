"""Gates characterization test: the approval card's base falls back to the PRD's trunk (AC-547.1).

Everything here comes from docs/prd/prd-toolkit/test-cases/gates.yaml (T-547.3 and the file's conventions),
features/gates.md (AC-547.1), contracts/cli.yaml (`prd_gates.listing`) and testing.md (Harness, Setup steps).
"""
from __future__ import annotations

from gates_support import DRY, case, given, replace_line, step_git  # noqa: F401  (case is the pytest fixture)


def _trunk_dev(c) -> None:
    """T-547.3's own setup steps, between IC0 and GV, each as the case writes it."""
    # run `git branch dev` in <tmp>/main
    step_git(c.main, "branch", "dev")
    # in PRD/prd.md the line `version: 1.0.0` becomes the two lines `version: 1.1.0` and `trunk: dev`
    replace_line(c.PRD / "prd.md", "version: 1.0.0", ["version: 1.1.0", "trunk: dev"])
    # git add -A and git commit -q -m trunk in <tmp>/main
    step_git(c.main, "add", "-A")
    step_git(c.main, "commit", "-q", "-m", "trunk")
    # run `git switch -q -c feat` in <tmp>/main
    step_git(c.main, "switch", "-q", "-c", "feat")


def _gv(c) -> None:
    """GV(PRD, 'dry run T-001.1, 0 open questions'): after every other step that edits PRD."""
    c.GV(c.PRD, DRY)


@given("IC0", _trunk_dev, _gv)
def test_approval_card_base_is_the_prds_trunk(case):
    """@prd T-547.3"""
    inbox = case.INBOX(case.PRD)
    status, listing = inbox.req("GET", "/gates")
    assert isinstance(listing, dict), f"GET /gates gave {status} and no JSON object: {listing!r}"
    groups = listing.get("worktrees")
    assert groups, f"GET /gates gave {status} and no group: {listing!r}"
    cards = groups[0].get("gates")
    assert cards, f"the first group holds no card: {groups[0]!r}"
    card = cards[0]

    expected_card = {"id": "approval:feat", "version": {"from": "1.0.0", "to": "1.1.0"}}
    diff = card.get("diff")
    ret = {
        "card_at": {key: card.get(key) for key in expected_card},
        "diff_holds_line": isinstance(diff, str) and "+trunk: dev" in diff.splitlines(),
    }
    assert ret == {"card_at": expected_card, "diff_holds_line": True}, f"the card's diff:\n{diff}"
