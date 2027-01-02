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
    assert "What stays, character for character, is the input, the expected values, the test's name and its citation." in text
    assert "What is compared, and with what, stays too; only how the result is read may follow what the helper returns." in text
    assert "Keep the test's own values: a later build of that requirement rewrites the test on a `Rewrite:` line." in text
    assert "A test that cannot be converted so is a QUESTION, and stays as it is." in text
    for line in ("`<T-id>: converted <path>`", "`<T-id>: already reaches the subject (<path>)`"):
        assert line in text and line in flat(TESTER)
    assert "In convert mode (`Mode: convert`)" in flat(TESTER)
    assert "only how the result is read may follow what the helper returns" in flat(TESTER)


def test_the_testers_description_names_no_convert_round():
    """A session reads it before it chooses a skill, and every convert caller names the agent."""
    description = next(line for line in TESTER.read_text(encoding="utf-8").splitlines() if line.startswith("description:"))
    assert "convert" not in description


def test_the_caller_proves_a_conversion_in_order_before_it_commits():
    text = part(DISPATCH, "## A convert round", "## ")
    steps = ["1. **The main stack's full run is green**", "2. **Snapshot**", "3. **Judge the report**", "4. **The same run again**",
             "5. **Plant a fault in the main build**"]
    assert [text.index(s) for s in steps] == sorted(text.index(s) for s in steps)
    assert "nothing is committed until all of them do" in text
    assert "the same exit code, the same counts of passed, failed, skipped and expected failures, and the tests cite the set of T-ids step 1 kept" in text
    assert ("Mode: convert PRD: docs/prd/<slug>/ Stack: <the project's main stack> T-ids (one per line, each with its test-case file): "
            "<every non-unit T-id of the chosen areas and of the components they rely on, that a test cites and whose `stacks:` list, if any, names the stack to be added>") in text


def test_a_conversion_gives_the_helper_the_subject_of_every_stack():
    assert ("It reaches the subject of every stack whose stack file lists the area, by that file's `Subject:` line: a stack it does not know yet "
            "is something it lacks, also when no test needs a change") in part(TEST, "### A convert round", "### ")
    text = part(DISPATCH, "## A convert round", "## ")
    assert "those areas' shared tests, and those of each component they rely on, are made to reach the program" in text
    assert "When only the helper changed, every TESTS line is `already reaches the subject`" in text


def test_a_failed_conversion_starts_again_from_the_committed_tests():
    text = part(DISPATCH, "## A convert round", "## ")
    assert text.index("The test roots are clean before step 1") < text.index("1. **The main stack's full run is green**")
    assert "`git status --porcelain --untracked-files=all -- <test root>`" in text and "`git restore -- <test root>`" in text
    assert "delete each file it still lists as `??`" in text
    back = text.index("**When a step fails or the round stops, put the test roots back first**")
    ends = text.index("**Some failures end the conversion, with no second dispatch:** a red run in step 1, a failed `Build:`, a `none` line of a test that does not wait")
    assert back < ends < text.index("dispatch once more with the same prompt")  # observed: the exception, when it stood last, was missed in 2 runs of 3
    assert "a second round that fails" in text[ends:]


def test_a_test_the_main_stacks_next_build_rewrites_may_wait():
    """Else its `none` line ends every round, and the PRD change it asks for never touches the test."""
    text = part(DISPATCH, "## A convert round", "## ")
    assert "prd build-check docs/prd/<slug> --stale --tids <T-id>,<T-id>" in text[text.index("1. **The main"):text.index("2. **Snapshot**")]
    third = text[text.index("3. **Judge the report**"):text.index("4. **The same run again**")]
    assert "A T-id whose line is `none` stops the round too, unless that test **waits**: step 1's `--stale` printed it, and" in third
    assert "prints its requirement" in third and "Every other `none` needs a PRD change that says how." in third
    assert "`Rewrite at the next build: <T-id>, <T-id>`" in text[text.index("When all five hold"):]


def test_the_main_build_is_made_again_before_each_run_of_a_conversion():
    text = part(DISPATCH, "## A convert round", "## ")
    assert "Grep `^- Build:` with the path `docs/prd/<slug>/stacks/<the main stack>.md`" in text
    assert "before the run of step 1, before the run of step 4, after the fault of step 5 is planted and after it is taken out" in text


def test_the_cited_t_ids_are_recorded_before_the_conversion():
    text = part(DISPATCH, "## A convert round", "## ")
    first, fourth = text.index("1. **The main stack's full run is green**"), text.index("4. **The same run again**")
    assert "Grep `@prd\\s+T-` in the test roots and keep the set of T-ids it finds" in text[first:text.index("2. **Snapshot**")]
    assert "the tests cite the set of T-ids step 1 kept" in text[fourth:]


def test_a_page_no_web_tool_returns_is_fetched_to_a_file_and_read_there():
    text = flat(PRACTICES)
    assert "the page is not read yet: fetch it to a file with Bash in the session's scratch directory" in text
    assert "what an agent tells you about a page is no reading" in text
    assert "with WebFetch or fetched to a file and read there (step 4)" in flat(SOURCING)
