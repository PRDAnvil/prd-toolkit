"""E-181: the adoption runs every build-gate level before it asks for approval.

An area's own suite and trace leave out the tests of other areas. A contract item the extraction adds can break
one of them (the site-docs coverage check, six adoptions running), and CI then fails the approval commit. Step 5
must run the build-gate levels first and record each failure the adoption causes as an errors.md entry.
"""
from test_adopting_skill import SKILL, step


def _gate_and_approve() -> tuple[str, str]:
    """Step 5's text before its Approval item, and from that item on."""
    text = step(SKILL.read_text(encoding="utf-8"), 5)
    before, sep, after = text.partition("**Approval.**")
    assert sep, "step 5 has no **Approval.** item"
    return before, after


def test_build_gate_levels_run_before_approval():
    before, _ = _gate_and_approve()
    assert "every build-gate level" in before
    assert "`testing.md` Levels" in before
    assert 'echo "prd-levels-exit=$?"' not in before  # a harness command is run as it stands, with no gate tail


def test_a_failure_the_adoption_causes_is_recorded_before_approval():
    before, _ = _gate_and_approve()
    assert "a test of another area" in before
    assert "<scripts>/prd error new" in before
    assert "fails on the adoption's base" in before  # a failure that predates the area does not block


def test_approval_shows_the_build_gate_results():
    _, after = _gate_and_approve()
    assert "the build-gate levels' results" in after
