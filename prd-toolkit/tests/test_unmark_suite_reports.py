"""A --fixes build's suite names its un-marked regression tests, and the tester reports them by what the harness printed (E-140)."""
from pathlib import Path

ROOT = Path(__file__).parent.parent
RUN = ROOT / "skills/building-from-prds/running-a-build.md"
DISPATCH = ROOT / "skills/testing-from-prds/dispatching.md"
TESTING = ROOT / "skills/testing-from-prds/SKILL.md"
TESTER = ROOT / "agents/prd-tester.md"


def flat(path: Path) -> str:
    return " ".join(path.read_text(encoding="utf-8").split())


def test_the_build_puts_the_unmark_line_on_its_suites():
    t = flat(RUN)
    assert ("A `--fixes` build's `suite` (step 5, and each test-misread round) adds the same `Un-mark:` line "
            "after the T-ids, with only its build-gate regression T-ids.") in t


def test_the_dispatch_template_carries_the_unmark_line_for_write_and_suite():
    t = DISPATCH.read_text(encoding="utf-8")
    assert "Un-mark: <T-ids> (known-failing <E-nnn>)   (write and suite of a --fixes build)" in t


def test_the_tester_skill_reports_an_unmarked_test_by_what_the_harness_printed():
    t = flat(TESTING)
    assert ("In a suite whose prompt carries `Un-mark: <T-ids> (known-failing <E-nnn>)`, each T-id on that line is "
            "an ordinary test, though its case still carries `known-failing: <E-nnn>` (the build removes that line "
            "after this suite). Report it by what the harness printed: `<T-id>: pass` when it passed, "
            "`<T-id>: fail: <one line>` when it failed. Never `<T-id>: known-failing <E-nnn>` or "
            "`fail: unexpected pass` for it, and never put its marker or tag back.") in t


def test_the_tester_agent_reports_an_unmarked_test_by_what_the_harness_printed():
    t = flat(TESTER)
    assert ("In a suite, a T-id on the prompt's `Un-mark:` line is reported by what the harness printed "
            "(`<T-id>: pass` when it passed), though its case still carries `known-failing:`; its marker and tag "
            "are never put back.") in t
