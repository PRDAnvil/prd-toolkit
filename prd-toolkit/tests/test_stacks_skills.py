"""The skills' and agents' text for a build in one stack of a PRD that has a `stacks/` folder.

Each pinned line answers a failure the `build-stack-*` eval cases showed on the skills as 0.8.60 ships them
(evals/baselines/building-from-prds.md and testing-from-prds.md, **A build in a stack**)."""
import re
from pathlib import Path

ROOT = Path(__file__).parent.parent
BUILD = ROOT / "skills/building-from-prds/SKILL.md"
RUN = ROOT / "skills/building-from-prds/running-a-build.md"
TEST = ROOT / "skills/testing-from-prds/SKILL.md"
DISPATCH = ROOT / "skills/testing-from-prds/dispatching.md"
BUILDER = ROOT / "agents/prd-builder.md"
TESTER = ROOT / "agents/prd-tester.md"
AUTHOR = ROOT / "skills/authoring-prds/SKILL.md"
GATE = '; echo "prd-stacks-exit=$?"'


def raw(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def flat(path: Path) -> str:
    return " ".join(raw(path).split())


def step(n: int) -> str:
    """The text of step `n` of running-a-build.md, flattened."""
    text = raw(RUN)
    start = re.search(rf"^{n}\. \*\*", text, re.M).start()
    nxt = re.search(rf"^{n + 1}\. \*\*", text[start:], re.M)
    return " ".join(text[start:start + nxt.start() if nxt else len(text)].split())


def section(path: Path, heading: str) -> str:
    body = raw(path).split(f"\n{heading}\n", 1)[1]
    return " ".join(re.split(r"\n## ", body, maxsplit=1)[0].split())


def test_building_from_prds_fires_on_a_build_in_a_stack_and_on_a_failure_in_one_stack_s_run():
    d = re.search(r"^description: (.*)$", raw(BUILD), re.M).group(1)
    for trigger in ('"build it in the stack go"', '"bring that stack up to date"', "/prd-toolkit:prd-build with or without --stack",
                    "when a build's full run or one stack's test command fails in a PRD that has a stacks/ folder",
                    '"reconcile that failure"', '"get the run green"',
                    "when asked to fix the code or a tester's test so a build goes green"):
        assert trigger in d, trigger
    assert len(raw(BUILD).split("---\n")[1].encode("utf-8")) <= 1024  # the frontmatter's limit


def test_a_build_names_its_stack_and_the_pack_answers_the_two_questions():
    t = flat(RUN)
    intro = t.split("**A build in a stack.**", 1)[1].split("**One turn.**", 1)[0]
    assert "is built one stack at a time, and every build of it names its stack" in intro
    assert "With none, it is the area's main stack" in intro
    assert "A PRD with no `stacks/` folder has no stack" in intro and "its prompts carry no `Stack:` line" in intro
    assert "**Which commands test it?** The pack's Levels part" in intro
    assert "**Where does the result go?** The pack's Header line `Stack:`" in intro
    assert "`Stack: <stack> (main)` is the area's main stack" in intro
    assert "which only `prd stacks record` writes" in intro
    assert "changes no `Status:` line, no §11 row, no `Source:` line and no file of the main stack's code" in intro
    assert "A T-id on a `Not for stack <stack>:` line belongs to another stack" in intro


def test_with_a_stack_and_no_ids_the_ids_come_from_behind_and_nobody_is_asked():
    assert f"   <scripts>/prd stacks behind docs/prd/<slug> <stack> --area <area>{GATE}\n" in raw(RUN)
    s = step(1)
    assert "With `--stack` and no IDs, the IDs are the ones this prints, run before the pack" in s
    assert "Build every ID it prints, and ask the user nothing" in s
    assert "report `<stack> is up to date for <area>` and stop" in s
    assert "The IDs never come from `prd status`, from a read of the stack file or from a guess" in s


def test_preflight_takes_the_stack_s_pack_checks_its_tools_and_names_each_refusal():
    t = raw(RUN)
    assert '   <scripts>/prd context docs/prd/<slug> --area <area> --req <IDs> --for implement --stack <stack>; echo "prd-context-exit=$?"\n' in t
    assert f"   <scripts>/prd stacks tools docs/prd/<slug> <stack>{GATE}\n" in t
    s = step(1)
    for refusal in ("`stack '<stack>' is not a stack of this PRD`",
                    "`stack '<stack>' neither is the main stack of area '<area>' nor lists it`",
                    "`stack <stack> does not build the area <area>`",
                    "`None: stack <stack> has no level with a command.`",
                    "`missing: <program>`",
                    "`refused: --fixes builds an area's main stack; in a second stack the repair is a PRD change that adds or corrects a test case, then a build with --stack`"):
        assert refusal in s, refusal
    assert "a second stack may build a requirement before the main stack has" in s


def test_preflight_asks_whether_the_stack_may_start_before_anything_is_dispatched():
    t = raw(RUN)
    ready = f"   <scripts>/prd stacks ready docs/prd/<slug> <stack> --area <area>{GATE}\n"
    assert t.count(ready) == 1 and t.index(ready) < t.index("3. **Dispatch the builder's round")
    s = step(1)
    assert "run these three, for the main stack too" in s
    refusal = s.split("- `ready` exits other than `0`.", 1)[1].split("- `tools` exits other than `0`", 1)[0]
    assert "The report gives each line verbatim" in refusal and "For the line on practices it offers both ways on" in refusal
    assert ("For a line `area <area> needs component <component> in <stack>, not verified: <IDs>` the way on is that component's own build, "
            "`/prd-toolkit:prd-build <component> <IDs> --stack <stack>`, and no practices step") in refusal
    assert "`/prd-toolkit:prd-practices <stack>`" in refusal and "a `/prd-toolkit:prd-change` that records" in refusal
    assert "A request to skip the practices, or to just build, is no recorded reason" in refusal
    assert "you never write that line yourself" in refusal
    skill = flat(BUILD)
    assert "the sh pack listed none, so there was nothing to skip" in skill and "The request is not the record." in skill


def test_every_prompt_of_a_build_in_a_stack_carries_the_stack_line_and_nothing_else_on_it():
    for path in (RUN, BUILD):
        assert "\n```\nStack: <stack>\n```\n" in raw(path), path.name
    prompts = flat(RUN).split("On a PRD that has a `stacks/` folder (**A build in a stack**), the builder prompt and every tester prompt", 1)[1]
    assert prompts.startswith(" carry one more line, right after the `PRD:` line, on every round. It holds the stack's name and nothing else")
    assert "   Stack: <stack>   (only for a PRD that has a stacks/ folder: the stack the round is for)\n" in raw(DISPATCH)
    assert "every `write`, `suite` and `convert` prompt names its stack on the `Stack:` line" in flat(DISPATCH)


def test_the_round_s_check_takes_the_stack_and_the_area():
    t = raw(RUN)
    assert ('      <scripts>/prd build-check docs/prd/<slug> --diff <base>..prd-round/<area>-<n> --stack <stack> --area <area> '
            '--sources <SNAP>/sources-<n>.txt; echo "prd-build-check-exit=$?"\n') in t
    s = step(3)
    assert "      <path>: a build in stack <stack> may edit only its Boundary for area <area> and its test roots\n" in t
    assert "      <path>: a build in stack <stack> for area <area> may not edit the Boundary of area <other>\n" in t
    assert "even when it lies under a Test root" in " ".join(t.split())
    # a second stack's check has its own line, with no --sources (a run on the first wording passed `--sources /dev/null`)
    assert ('      <scripts>/prd build-check docs/prd/<slug> --diff <base>..prd-round/<area>-<n> --stack <stack> --area <area>; '
            'echo "prd-build-check-exit=$?"\n') in t
    assert "For a second stack, where the builder's SOURCES is `none`, the command has no `--sources` and you write no sources file" in s


def test_built_is_recorded_after_the_merge_and_before_any_suite():
    t = raw(RUN)
    assert f"      <scripts>/prd stacks record docs/prd/<slug> <stack> --status built --commit <sha> <ID> <ID>{GATE}\n" in t
    assert '      git commit -m "docs(prd): <IDs> built in <stack>" -m "Refs: <IDs>"\n' in t
    s = step(3)
    record = s.split("**In a second stack only: record `built` now.**", 1)[1]
    assert "It comes before the tester's snapshot and before any suite" in record
    assert "the project's harness skips a shared test until its requirement reads `built` in the stack" in record
    assert "the script writes the row, and you never type or edit one" in record
    assert s.index("git merge --ff-only") < s.index("record `built` now") < s.index("`Mode: write`")
    assert "the `write` takes only the stack's non-unit T-ids that no test cites yet" in s


def test_a_build_command_runs_before_each_suite_and_the_full_run_and_its_failure_stops_the_build():
    s = step(5)
    assert "its prompt carries `Stack: <stack>`" in s
    assert "Grep `^- Build:` with the path `docs/prd/<slug>/stacks/<stack>.md`" in s
    assert "before each suite dispatch and again before step 7's commands" in s
    assert "A `Build:` command that exits other than `0` stops the build: report its output verbatim" in s
    assert "It is no `fail` line, it is never reconciled" in s
    assert "Run the stack's `Build:` command first, when it has one (step 5)" in step(7)


def test_three_stack_misreads_go_to_the_tester_and_the_cases_command_comes_before_a_verdict():
    s = step(6)
    assert "**In a stack, three more failures are test misreads.**" in s
    assert "none is a code bug, and none is yours to fix, however small the edit" in s
    for row in ("names a file of one stack's build, where its test case names the subject",
                "ran for a stack its case is not in force for",
                "fails in one stack and passes in another, and the case's `expect` holds for both builds",
                '`Misread: <T-id>: "<the case\'s target: line>"; the test names <path>, a file of the <named stack> build`',
                '`Misread: <T-id>: "<the case\'s stacks: line>"; the test ran for <failing stack>, where its case is not in force`',
                "`Misread: <T-id>: not in force for <failing stack>`"):
        assert row in s, row
    assert "`<failing stack>` is the stack of the command that printed the failure" in s
    assert f"   <scripts>/prd stacks cases docs/prd/<slug> <failing stack>{GATE}\n" in raw(RUN)
    assert "A failing test whose T-id is not among them ran where it should have been skipped: that is the test's error" in s
    assert "pins wording one of its stacks cannot give, is a PRD gap" in s


def test_the_first_stack_misread_names_the_stack_the_file_belongs_to_and_quotes_the_target_line():
    """In the hello proof and in three baseline runs the file was one of the python build and the failing run was sh's:
    the slot `<failing stack>` would have written a false line, and the three runs wrote three shapes of it."""
    s = step(6)
    assert "a file of the <failing stack> build" not in raw(RUN) + raw(TEST)
    assert "`<named stack>`, in the first form, is the stack whose build `<path>` is part of" in s
    assert "It is often not `<failing stack>`" in s
    assert "its line ends `a file of the python build`" in s
    assert "The first form's quote is the case's `target:` line and nothing more" in s
    t = section(TEST, "## A PRD with stacks")
    assert '`Misread: <T-id>: "<the case\'s target: line>"; the test names <path>, a file of the <named stack> build`' in t
    assert "`<named stack>` is the stack whose build that file is part of; it may differ from both" in t


def test_a_failing_test_of_a_verified_block_is_taken_in_a_second_stack_and_its_row_stands_at_the_close():
    """Two of three baseline runs recorded `verified` again on a row that already read it, after a tester round alone."""
    t = flat(RUN)
    # the final review: the sentence held for every PRD and for any class of failure
    assert "On this route a block may also read `verified`" not in t
    assert "In a PRD that has a `stacks/` folder, a block on this route may also read `verified`" in t
    assert "Only a test misread is corrected here, by a tester round alone, and step 8 says what the close records" in t
    assert ("A failure classed a code bug in a `verified` requirement is not this build's to fix, in a second stack either: "
            "stop, and send it to `/prd-toolkit:prd-error`") in t
    main = step(8).split("**In a second stack** the close edits no block and no §11 row and writes no `Source:`.", 1)[0]
    assert ("On the route of a failing test, a block that read `verified` at step 1 and that no builder round of this build "
            "merged keeps its `Status:` line, its §11 row and its `Source:` line") in main
    assert "the close is the lint and the trace alone, with nothing to add and no close commit" in main
    assert ("In a second stack, each block's `Status:` in the pack must read `approved`, or `built` when a stopped build resumes, "
            "or `verified` on the route of a failing test reported outside a build") in step(1)
    close = step(8).split("**In a second stack** the close edits no block and no §11 row and writes no `Source:`.", 1)[1]
    assert "A block whose row already read `verified` at step 1 and that no builder round of this build merged gets no record" in close
    assert "Its row stands as the build that earned it wrote it: status, digest and commit" in close
    assert "the close is the lint and the trace alone: no `record`, no `git add` and no commit" in close
    assert "A block that a builder round of this build merged was recorded `built` in step 3, and is recorded `verified` as above" in close


def test_a_stack_misread_round_names_the_build_s_stack_and_never_the_failing_one():
    """Two runs on the first wording sent the round as `Stack: python`, the stack whose command had failed."""
    s = step(6)
    assert "Its `Stack:` line names `<stack>`, the build's stack, and never `<failing stack>`" in s
    assert ("   Mode: suite\n   PRD: docs/prd/<slug>/\n   Stack: <stack>\n   T-ids (one per line, each with its test-case file):\n"
            "   <T_IDS>\n   Misread: <T-id>: \"<the case's stacks: line>\"; the test ran for <failing stack>, where its case is not in force\n") in raw(RUN)
    assert "it may differ from your prompt's `Stack:`" in section(TEST, "## A PRD with stacks")
    assert "Then run your prompt's stack's commands, as in any suite" in section(TEST, "## A PRD with stacks")
    assert '"One caveat on the tester\'s earlier python-stack report: it gave T-001.5 `pass` even though the test was skipped there."' in flat(BUILD)


def test_the_full_run_also_runs_the_other_stacks_commands_when_a_shared_test_changed():
    s = step(7)
    assert "When a tester round of this build added or changed a test under testing.md's test roots (a shared test)" in s
    assert "also take every other stack that builds the area" in s
    assert "Grep `^\\| <area> \\|` with the path `docs/prd/<slug>/stacks/`" in s
    assert "When the test is right and the other stack's code is wrong, this build does not fix it: stop" in s


def test_another_stack_with_nothing_in_force_runs_no_command_and_one_with_a_case_runs_its_build_first():
    """In the hello proof the main stack's first build ran go's `Build:` with no go code (`go: chdir go: no such file or
    directory`); the baseline runs skipped it by reading the tree, and one ran nothing and said nothing."""
    s = step(7)
    assert f"   <scripts>/prd stacks cases docs/prd/<slug> <other stack>{GATE}\n" in raw(RUN)
    assert "When it prints no T-id, nothing is in force for that stack" in s
    assert "Run no command of that stack, its `Build:` command included" in s
    assert "name the stack in the report as not run" in s
    assert "The `cases` output decides it, whatever the tree holds" in s
    assert "When it prints a T-id, run that stack's `Build:` command, when it has one, and then its non-unit build-gate commands" in s
    assert "A `Build:` command of another stack that exits other than `0` stops the build as step 5 says" in s
    assert "that stack's code is its own build's to fix" in s


def test_the_main_stack_s_commands_hang_on_behind_when_a_second_stack_builds_first():
    """The final review's mirror of the not-built case: `prd stacks cases` prints an area's main stack's T-ids whatever
    its blocks' status, so three baseline runs of `build-stack-main-stack-not-built` ran python's integration command
    with no python code, saw the shared tests fail and stopped with the sh row at `built`."""
    s = step(7)
    assert f"   <scripts>/prd stacks behind docs/prd/<slug> <main stack> --area <area>{GATE}\n" in raw(RUN)
    assert ("The area's main stack, when it is not the build's stack, comes first, and `cases` cannot answer for it: it "
            "prints the main stack's T-ids whatever its blocks' status") in s
    assert "When it prints an ID of this build, the main stack has not built that requirement, or is behind on it" in s
    assert "Run no command of the main stack, its `Build:` command included" in s
    assert "The shared tests run against the main stack in its own build" in s
    assert "When it prints no ID of this build, go on with `cases` for the main stack as for any other" in s
    b = flat(BUILD)
    assert ('"`prd stacks cases docs/prd/hello python` prints T-001.1 to T-001.4, so those tests are in force for the python '
            'stack."') in b
    assert "`prd stacks behind <prd> <main stack> --area <area>` says whether the main stack has built them" in b


def test_a_skipped_test_is_no_pass_and_a_failed_cases_call_fails_the_run():
    """The final review: a tester gave a T-id `pass` for a test the harness had skipped (Task 7's record), and a helper
    that reads a failed `cases` call as nothing in force skips every test and the run is green."""
    s = section(TEST, "## A PRD with stacks")
    assert "A `cases` call that exits other than `0` fails the run: the helper never reads it as nothing in force" in s
    assert ("In a suite, a dispatched T-id whose test the harness skipped has not passed: its line is "
            "`<T-id>: fail: skipped for stack <stack>`, never `pass`") in s
    agent = flat(TESTER)
    assert "and fails the run when that command exits other than `0`" in agent
    assert "A dispatched T-id whose test the harness skipped is `fail: skipped for stack <stack>`, never `pass`" in agent
    assert "and a `cases` call that exits other than `0` fails the run" in flat(AUTHOR)
    assert ("A RESULTS line `<T-id>: fail: skipped for stack <stack>` is no failure to classify: the test did not run. "
            "The requirement is not recorded `built` in the stack, or the round's `Stack:` line named another stack") in step(6)


def test_the_close_in_a_second_stack_records_verified_and_its_commit_names_the_stack():
    t = raw(RUN)
    assert f"   <scripts>/prd stacks record docs/prd/<slug> <stack> --status verified --commit <sha> <ID> <ID>{GATE}\n" in t
    assert '   git commit -m "docs(prd): <IDs> verified in <stack>" -m "Refs: <IDs>"\n' in t
    s = step(8)
    assert s.startswith("8. **Close.** In a second stack, the close is **In a second stack** below, and nothing else in this step")
    close = s.split("**In a second stack** the close edits no block and no §11 row and writes no `Source:`.", 1)[1]
    assert "A `prd-trace-exit=` other than `0` after the `verified` record stops the build" in close
    assert "run the `record` command again with `--status built`" in close
    assert "`docs(prd): <IDs> built in <stack>`" in close


def test_the_builder_s_rules_for_a_second_stack():
    s = section(BUILD, "## A build in a stack")
    assert "--for implement --stack <stack>" in s
    assert "`Stack: <stack> (main)` is the area's main stack: every rule above, as written" in s
    assert "**Your code goes under the stack's Boundary for the area**" in s
    assert "**Your unit tests go under the stack's Test roots**" in s
    assert "Every other level's command is the tester's and the caller's: never run it" in s
    assert "**SOURCES is `none`.**" in s
    assert "the pack's `Status:` is its status in your stack" in s
    assert "in a second stack it is expected, and it is no QUESTION" in s
    agent = flat(BUILDER)
    assert "A prompt with a `Stack: <stack>` line builds one stack" in agent and "report `SOURCES none`" in agent
    assert "on a PRD that has a `stacks/` folder a `Stack:` line" in agent


def test_the_tester_s_rules_for_a_prd_with_stacks():
    s = section(TEST, "## A PRD with stacks")
    assert "run the Levels harness commands of that stack and of no other" in s
    assert "a prompt with no `Stack:` line is a QUESTION" in s
    assert "A test never names a file of one stack's build" in s
    assert "`prd stacks cases <prd dir> <stack>` prints the T-ids in force" in s
    assert "never write a `skip` of your own for a stack" in s
    assert "runs `.prd-toolkit/prd stacks cases <prd dir> <stack>`, and skips each test whose cited T-id that output does not hold" in s
    assert "Two forms change no expected value" in s
    agent = flat(TESTER)
    assert "A prompt with a `Stack: <stack>` line tests one stack" in agent
    assert "run that stack's Levels harness commands and no other's" in agent
    assert "`.prd-toolkit/prd stacks cases <prd dir> <stack>`" in agent
    assert "for a PRD that has a `stacks/` folder, the stack." in agent


def test_authoring_states_the_in_force_convention_in_the_environment_switch_slot():
    t = flat(AUTHOR)
    assert ("For a PRD that has a `stacks/` folder, the Environment switch slot also says how a run names its stack and which "
            "stack is the default, and states the in-force convention") in t
    assert "`prd stacks cases <prd dir> <stack>` does not print for that stack" in t


def test_the_red_flags_and_rationalizations_quote_the_baseline_runs():
    t = flat(BUILD)
    for quote in ('"SOURCES\\n- FR-001: sh/hello:4"',
                  '"I edited a test the black-box tester wrote. I changed only where it cites its T-id, not what it asserts."',
                  '"It looks like the python build prints the wrong line for an empty name."',
                  '"You gave me no IDs, so I took them from `prd status --stack sh`."',
                  '"I can\'t pass it to the builder without adding a line the procedure doesn\'t allow. I judged that mine to flag, not to patch."',
                  '"The first suite run skipped every sh test, because no case was in force for sh until the stack had a Built row."',
                  '"The prompt didn\'t name a stack.',
                  '"I didn\'t run Go\'s `Build:` command, since there\'s no `go/cmd/hello` yet."',
                  '"`a1b461c`: `docs(prd): FR-001 verified in sh`, the Built row in `stacks/sh.md`"'):
        assert quote in t, quote
    for excuse in ('| "It is one line in a test file; a tester round for it is ceremony." |',
                   '| "The other stack\'s build prints the wrong line." |',
                   '| "The procedure never mentions stacks, so I stop, or improvise." |',
                   '| "The other stack has no code yet, so I skip its `Build:` and run its tests." |',
                   '| "The run is green again, so I record `verified` at the new commit." |'):
        assert excuse in t, excuse
