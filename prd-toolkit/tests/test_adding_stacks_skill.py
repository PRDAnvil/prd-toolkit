"""The skill adding-stacks and its two files: the lines each baseline failure asked for, and that they agree with what they call."""
import re
from pathlib import Path

ROOT = Path(__file__).parent.parent
D = ROOT / "skills/adding-stacks"
SKILL, RUN, GAPS = D / "SKILL.md", D / "running-a-stack.md", D / "analysing-gaps.md"


def flat(path: Path) -> str:
    return " ".join(path.read_text(encoding="utf-8").split())


def part(path: Path, start: str) -> str:
    text = path.read_text(encoding="utf-8").split(f"\n## {start}\n", 1)[1]
    return " ".join(text.split("\n## ", 1)[0].split())


def test_the_skill_sends_a_session_to_the_procedure_first():
    text = flat(SKILL)
    assert "Read `${CLAUDE_PLUGIN_ROOT}/skills/adding-stacks/running-a-stack.md` whole before anything else" in text
    assert "Run no command, fetch no page and edit no file before you have read it." in text


def test_the_description_says_when_and_not_how():
    line = next(x for x in SKILL.read_text(encoding="utf-8").splitlines() if x.startswith("description:"))
    assert len(line) <= 1024 and line.startswith("description: Use when") and "/prd-toolkit:prd-stack" in line
    for word in ("proposal", "table", "convert", "approval"):
        assert word not in line, word


def test_every_red_flag_is_a_quote_from_a_run():
    flags = re.findall(r"^- .*(?:\n  .*)*", SKILL.read_text(encoding="utf-8").split("\n## Red Flags - STOP\n")[1].split("\n**All of these")[0], re.M)
    assert len(flags) == 9 and all(f.startswith('- "') for f in flags)
    rows = re.findall(r"^\| (.+?) \|", SKILL.read_text(encoding="utf-8").split("| Excuse | Reality |\n|---|---|\n")[1].split("\n\n")[0], re.M)
    assert len(rows) == 6 and all(r.startswith('"') and r.endswith('"') for r in rows)


def test_the_preconditions_are_reported_together_and_none_is_repaired():
    text = part(RUN, "The preconditions")
    assert "Run every check below before you report any of them, and change nothing to make one pass" in text
    for check in ("prd lint docs/prd/<slug>", "git status --porcelain --untracked-files=all", "git branch --show-current"):
        assert check in text
    assert "one report that names **every** one that failed" in text
    assert "`<scripts>/prd change migrate docs/prd/<slug>`" in text and "You never run it" in text


def test_a_change_that_waits_for_approval_is_known_when_the_stack_file_was_there_before():
    text = part(RUN, "The preconditions")
    assert "whose `stacks/<stack>.md` is new or edited is this procedure's own change, waiting for its approval" in text
    assert "is asked before the first file of the change is edited" in part(RUN, "5. The change")


def test_a_run_starts_where_the_work_is():
    text = part(RUN, "Where to start")
    assert "start at step 6. No source is read, no gap analysed, nothing proposed again." in text
    assert "steps 1 to 5 for the areas it does not list" in text


def test_a_file_the_areas_share_is_in_the_boundary_of_each():
    """Else the first build is refused: a build edits its own area's Boundary and the stack's test roots, no more."""
    setup = part(RUN, "1. Setup")
    assert "**A file they share** (a build script, a module file, a library of their own) is named in the Boundary row of **each** area and component that uses it" in setup
    assert "none of them inside another's" not in setup and "a small script, a shared file, that builds what is there" in setup
    assert "and each file it shares with the stack's other areas, which their rows name too" in part(GAPS, "3. A component")


def test_a_pasted_proposal_is_used_for_an_extension_too():
    text = part(RUN, "Where to start")
    pasted, some = text.index("**This conversation holds step 4's proposal**"), text.index("**It lists some of them, and there is no proposal:**")
    assert pasted < some and "whether the file is there or not" in text[pasted:some] and "Nothing is analysed again." in text[pasted:some]


def test_a_command_is_tried_and_seen_to_fail():
    text = part(RUN, "1. Setup")
    assert "**Plant a fault** in the program" in text and "A command that still exits 0 checks nothing: change it." in text
    assert "it must succeed with one program there and with two" in text and "also when one area is named" in text
    assert "each command nobody could run is marked `untried` in the proposal. Never run the install command" in text


def test_the_proposal_is_four_tables_and_fixed_parts():
    text = part(RUN, "4. The proposal")
    for table in ("| **Setup** (S1, S2, …) |", "| **Gaps** (G1, G2, …) |", "| **Practices and linters** (P1, P2, …) |", "| **Wording** (W1, W2, …) |"):
        assert table in text
    parts = ["`Left out, no requirement depends on it:", "**Values** (V1, V2, …)", "Each component's requirements in draft", "**Tried:**", "**After a yes:**"]
    assert [text.index(p) for p in parts] == sorted(text.index(p) for p in parts)
    assert "each of them there even when it holds nothing" in text
    # Observed, 2 runs of 3: a request to skip the analysis was refused without a word on what it would have missed.
    assert "the message opens with one line on it: `You asked to skip <the step>; it found <what would have been missed>.`" in text
    assert "`<main stack> builds <FR-nnn> again`" in text
    assert "**A row the owner refuses or changes reopens each row that rests on it.**" in text and "Nothing is written until no row is open." in text


def test_one_change_holds_it_all_under_changing_prds_own_gate():
    text = part(RUN, "5. The change")
    assert "One `/prd-toolkit:prd-change`, with one approval" in text and "the owner's alone" in text
    assert "lists each one as a decision of its own (`changing-prds` step 1)" in text
    assert "carry it to step 5 as a decision the user confirms" in flat(ROOT / "skills/changing-prds/SKILL.md")


def test_the_conversion_takes_the_components_the_main_stack_builds_too():
    """Else the component's shared tests start the main build, and the new stack's run passes on it."""
    text = part(RUN, "6. The shared tests")
    assert "**and of every component they rely on, directly or through others**" in text
    assert "starts the main build whatever stack the run is for, and passes there" in text


def test_the_conversion_is_done_only_when_the_helper_knows_the_stack():
    text = part(RUN, "6. The shared tests")
    assert "**the helper gives this stack's subject for each of those areas**" in text
    assert "A helper written for two stacks does not know a third" in text


def test_a_test_that_waits_stops_the_new_stack_and_not_the_main_one():
    text = part(RUN, "6. The shared tests")
    assert "**A test may wait for the main stack's next build,** and only then" in text
    assert "the conversion's commit names it" in text and "still prints its requirement" in text
    assert "**No build in `<stack>` starts while a test waits**" in part(RUN, "7. The builds")
    assert "Only a test that the main stack's next build rewrites may wait for that build, and no build in the new stack starts while one waits." in flat(SKILL)


def test_the_list_takes_every_change_since_the_stack_was_added():
    text = part(RUN, "7. The builds")
    assert "every §14 row from the first that names the stack to the last" in text and "the requirement of each test that waits" in text


def test_no_build_starts_after_a_conversion_that_failed():
    text = part(RUN, "6. The shared tests")
    assert "run its **A convert round** for those T-ids, every step of it" in text and "\n## A convert round\n" in (ROOT / "skills/testing-from-prds/dispatching.md").read_text(encoding="utf-8")
    assert "**When that procedure ends without success, no build starts,** the main stack's included" in text
    assert "once more" not in text  # the limit on rounds is dispatching.md's to state


def test_the_builds_run_in_order_and_stop_at_the_first_that_stops():
    text = part(RUN, "7. The builds")
    order = ["1. **What was revised since the stack was added, in its main stack.**", "2. **The components**", "3. **The named areas,**"]
    assert [text.index(x) for x in order] == sorted(text.index(x) for x in order)
    assert "**Print the whole list before the first build,**" in text and "**The first build that stops, stops the procedure.**" in text
    assert "`/prd-toolkit:prd-stack <stack> <areas>`, with the areas the owner named and no component" in part(RUN, "Going on later")


def test_the_four_questions_are_asked_in_order():
    text = part(GAPS, "2. Answer each need: four questions, in this order")
    order = ["1. **Does the PRD ask for more than it means to?**", "2. **Does the language's own library cover it?**", "3. **Is there a library that does?**", "4. **Otherwise** → `component`"]
    assert [text.index(x) for x in order] == sorted(text.index(x) for x in order)
    assert "**A need met in part is not met.**" in text
    # Observed: a library recommended with its licence unread, and one recommended inside a "component" with its last release unread.
    assert "**Read its licence and its last release before you write the row,**" in text
    assert "and so is one that would do a component's work" in text and "`Not proposed: <library>, its <licence or last release> is unread;" in text
    assert "**When none of the four answers it, the Answer is `none`.**" in text
    assert "A library you would read later is neither" in text
    assert "each library the main stack imports ends in one of two places" in part(GAPS, "1. List the needs")


def test_every_file_the_skill_names_exists():
    for path in (SKILL, RUN, GAPS):
        for name in re.findall(r"\$\{CLAUDE_PLUGIN_ROOT\}/([\w./-]+\.md)", path.read_text(encoding="utf-8")):
            assert (ROOT / name).is_file(), f"{path.name}: {name}"
    practices = (ROOT / "skills/sourcing-practices/running-practices.md").read_text(encoding="utf-8")
    assert "**Inside another change**" in flat(RUN) and re.search(r"(?:\*\*|## )Inside another change", practices)


def test_the_related_skills_name_it():
    for skill in ("changing-prds", "authoring-prds"):
        related = flat(ROOT / f"skills/{skill}/SKILL.md").split("## Related skills")[1]
        assert "**prd-toolkit:adding-stacks** (`/prd-toolkit:prd-stack`)" in related
