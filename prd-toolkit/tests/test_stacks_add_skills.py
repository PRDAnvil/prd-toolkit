"""The skills' and agents' text for 0.8.63: a convert round, a component's interface, and a page no web tool returns.

Each pinned line answers a failure an eval case showed on the skills as 0.8.62 ships them (evals/BASELINE.md, **Adding a language**)."""
from pathlib import Path

ROOT = Path(__file__).parent.parent
BUILD, BUILDER = ROOT / "skills/building-from-prds/SKILL.md", ROOT / "agents/prd-builder.md"
TEST, DISPATCH, TESTER = ROOT / "skills/testing-from-prds/SKILL.md", ROOT / "skills/testing-from-prds/dispatching.md", ROOT / "agents/prd-tester.md"
SOURCING, PRACTICES = ROOT / "skills/sourcing-practices/SKILL.md", ROOT / "skills/sourcing-practices/running-practices.md"


def flat(path: Path) -> str:
    return " ".join(path.read_text(encoding="utf-8").split())


def part(path: Path, start: str, end: str) -> str:
    text = path.read_text(encoding="utf-8").split(f"\n{start}\n", 1)[1]
    return " ".join(text.split(f"\n{end}", 1)[0].split())


def test_the_builder_calls_a_component_only_through_its_stated_interface():
    text = flat(BUILD)
    assert "is called through the interface its requirements state, and only that" in text
    assert "An interface that cannot give what your AC asks is a QUESTION" in text and "never edit the component" in text
    assert "is a QUESTION, never a workaround and never an edit of the component" in flat(BUILDER)


def test_a_convert_round_changes_the_call_and_runs_nothing():
    assert "## The four modes" in TEST.read_text(encoding="utf-8")
    text = part(TEST, "### A convert round", "### ")
    assert "You read what a suite reads, write to the test roots and run nothing." in text
    assert "What stays, character for character, is the input, the expected values and the comparison, the test's name and its citation." in text
    assert "Keep the test's own values: a later build of that requirement rewrites the test on a `Rewrite:` line." in text
    assert "A test that cannot be converted so is a QUESTION, and stays as it is." in text
    for line in ("`<T-id>: converted <path>`", "`<T-id>: already reaches the subject (<path>)`"):
        assert line in text and line in flat(TESTER)
    assert "In convert mode (`Mode: convert`)" in flat(TESTER)


def test_the_caller_proves_a_conversion_in_order_before_it_commits():
    text = part(DISPATCH, "## A convert round", "## ")
    steps = ["1. **The main stack's full run is green**", "2. **Snapshot**", "3. **Judge the report**", "4. **The same run again**",
             "5. **Plant a fault in the main build**"]
    assert [text.index(s) for s in steps] == sorted(text.index(s) for s in steps)
    assert "nothing is committed until all of them do" in text
    assert "the same exit code, the same counts of passed, failed, skipped and expected failures, and the tests cite the same set of T-ids" in text
    assert ("Mode: convert PRD: docs/prd/<slug>/ Stack: <the project's main stack> T-ids (one per line, each with its test-case file): "
            "<every non-unit T-id of the chosen areas that a test cites>") in text


def test_a_page_no_web_tool_returns_is_fetched_to_a_file_and_read_there():
    text = flat(PRACTICES)
    assert "the page is not read yet: fetch it to a file with Bash in the session's scratch directory" in text
    assert "what an agent tells you about a page is no reading" in text
    assert "with WebFetch or fetched to a file and read there (step 4)" in flat(SOURCING)
