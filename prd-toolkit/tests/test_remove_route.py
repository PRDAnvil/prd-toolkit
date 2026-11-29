"""E-110: the tests that cite T-ids a PRD change removed have a route out: a `Remove:` line the caller adds,
which the tester (non-unit tests) or the builder (unit tests) acts on, and which the change and build procedures
dispatch. Without it no agent may delete such a test, and trace's test-cites-live stops every later build."""
from pathlib import Path

ROOT = Path(__file__).parent.parent
TESTER_SKILL = ROOT / "skills/testing-from-prds/SKILL.md"
DISPATCHING = ROOT / "skills/testing-from-prds/dispatching.md"
AGENT = ROOT / "agents/prd-tester.md"
BUILD = ROOT / "skills/building-from-prds/running-a-build.md"
BUILDER_SKILL = ROOT / "skills/building-from-prds/SKILL.md"
CHANGE = ROOT / "skills/changing-prds/SKILL.md"
LINE = "`Remove: <T-ids> (removed in <X.Y.Z>)`"


def flat(path: Path) -> str:
    return " ".join(path.read_text(encoding="utf-8").split())


def test_tester_removes_only_the_tests_of_removed_t_ids():
    s = flat(TESTER_SKILL)
    assert LINE in s
    assert "a T-id that still has a case in `test-cases/` is a QUESTION" in s
    assert "`<T-id>: removed from <path> (<test>)`" in s and "`<T-id>: no citing test`" in s
    assert "never a test that also cites a T-id the line does not name" in s


def test_the_agent_names_the_route():
    s = flat(AGENT)
    assert LINE in s and "removed from" in s


def test_the_caller_checks_nothing_cites_a_removed_t_id_after_the_round():
    s = flat(DISPATCHING)
    assert LINE in s
    assert "no match may remain" in s


def test_the_build_dispatches_the_route():
    s = flat(BUILD)
    assert LINE in s
    assert "**A removal round.**" in s and "test-cites-live" in s
    assert "unit T-ids a change removed go to the builder" in s


def test_the_builder_removes_its_own_unit_tests():
    s = flat(BUILDER_SKILL)
    assert LINE in s and "unit tests that cite them" in s


def test_the_change_names_where_a_removed_case_s_test_goes():
    s = flat(CHANGE)
    assert "the test that cites it leaves through the build's `Remove:` line" in s
