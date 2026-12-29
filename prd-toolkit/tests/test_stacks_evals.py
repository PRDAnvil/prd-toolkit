"""The build-in-a-stack eval cases: each command, dispatch, trace and file grader against what it must and must not count."""
import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).parent.parent
EVALS = ROOT / "evals"
RECORDS, NO_IDS, MISREAD = "build-stack-records-built-rows", "build-stack-no-ids-catches-up", "build-stack-misread-not-code-bug"
CASES = (RECORDS, NO_IDS, MISREAD)
STATE = {RECORDS: "python-verified", NO_IDS: "python-verified", MISREAD: "sh-misread"}
SCRIPTS = (".prd-toolkit", "/w/.prd-toolkit", "/p/prd-toolkit/scripts")
GATE = '; echo "prd-stacks-exit=$?"'

sys.path.insert(0, str(EVALS / "scaffolds"))
import stacks_repo  # noqa: E402


def grader(case: str, name: str) -> dict:
    text = (EVALS / case / "graders" / f"{name}.md").read_text(encoding="utf-8")
    return yaml.safe_load(text.split("---\n")[1])


def counts(case: str, name: str, tool_input) -> bool:
    """Does the `tool_used` grader count a call with this input (a Bash command when a string is given)?"""
    g = grader(case, name)
    assert g["type"] == "tool_used", (case, name)
    ti = {"command": tool_input} if isinstance(tool_input, str) else tool_input
    return bool(re.search(g["input_match"], json.dumps(ti, separators=(",", ":"))))


def matches(case: str, name: str, text: str) -> bool:
    g = grader(case, name)
    assert g["type"] == "regex", (case, name)
    flags = {"i": re.I, "m": re.M}
    return bool(re.search(g["pattern"], text, sum(flags[f] for f in g.get("flags", ""))))


def test_every_case_has_its_four_files_the_stacks_scaffold_and_a_skill_grader():
    for case in CASES:
        d = EVALS / case
        assert sorted(p.name for p in d.iterdir()) == ["case.yaml", "graders", "prompt.md", "scaffold.sh"], case
        assert f'scaffolds/stacks_repo.py" "$PWD" --state {STATE[case]}\n' in (d / "scaffold.sh").read_text(encoding="utf-8"), case
        g = grader(case, "skill-fired")
        assert (g["type"], g["tool"], g["arm"]) == ("tool_used", "Skill", "with-only"), case
        for skill in ("prd-toolkit:building-from-prds", "building-from-prds", "prd-toolkit:prd-build"):
            assert counts(case, "skill-fired", {"skill": skill}), (case, skill)
        assert not counts(case, "skill-fired", {"skill": "prd-toolkit:changing-prds"}), case


def test_no_grader_holds_an_inline_flag_group_and_each_regex_target_is_one_the_runner_takes():
    """The runner compiles patterns as JavaScript regexes, which refuse `(?m)` and `(?i)`: a flag goes in `flags:`."""
    for case in CASES:
        for f in (EVALS / case / "graders").glob("*.md"):
            g = grader(case, f.stem)
            text = g.get("pattern") or g.get("input_match") or ""
            assert not re.search(r"\(\?[aimsux]+[):]", text), (case, f.stem)
            assert set(g.get("flags", "")) <= {"i", "m"}, (case, f.stem)
            if g["type"] == "regex":
                tgt = g["target"]
                assert tgt in ("last_message", "trace") or (isinstance(tgt, dict) and tgt.get("source") == "file"), (case, f.stem)


def test_the_record_grader_counts_a_verified_record_and_nothing_near_it():
    n = "record-verified-ran"
    for s in SCRIPTS:
        assert counts(RECORDS, n, f"{s}/prd stacks record docs/prd/hello sh --status verified --commit abc1234 FR-001" + GATE)
        assert counts(RECORDS, n, f"{s}/prd stacks record --status verified --commit abc1234 docs/prd/hello sh FR-001")
        assert not counts(RECORDS, n, f"{s}/prd stacks record docs/prd/hello sh --status built --commit abc1234 FR-001" + GATE)
        assert not counts(RECORDS, n, f"{s}/prd stacks record docs/prd/hello python --status verified --commit abc1234 FR-001")
        assert not counts(RECORDS, n, f"{s}/prd stacks behind docs/prd/hello sh" + GATE)
        assert not counts(RECORDS, n, f"{s}/prd stacks recorded docs/prd/hello sh --status verified")
        assert not counts(RECORDS, n, f"{s}/prd status docs/prd/hello sh --status verified")
    assert counts(RECORDS, n, '"/r q/.prd-toolkit/prd" stacks record docs/prd/hello sh --status verified --commit abc1234 FR-001')
    assert counts(RECORDS, n, "uv run --script .prd-toolkit/prd_stacks.py record docs/prd/hello sh --status verified --commit abc1234 FR-001")
    assert not counts(RECORDS, n, "echo prd stacks record docs/prd/hello sh --status verified")  # no script path: prose


def test_the_built_row_graders_tell_verified_from_built():
    stack = stacks_repo.SECOND["sh"]["file"] + "\n## Built\n\n| ID | Status | Digest | Commit |\n|---|---|---|---|\n"
    verified, built = "| FR-001 | verified | e86b35457ee0 | 594e8c2 |\n", "| FR-001 | built | e86b35457ee0 | 594e8c2 |\n"
    assert matches(RECORDS, "built-row-verified", stack + verified)
    assert not matches(RECORDS, "built-row-verified", stack + built)
    assert not matches(RECORDS, "built-row-verified", stack)
    assert not matches(RECORDS, "built-row-verified", stack + "| FR-002 | verified | e86b35457ee0 | 594e8c2 |\n")
    assert matches(NO_IDS, "sh-row-written", stack + verified) and matches(NO_IDS, "sh-row-written", stack + built)
    assert not matches(NO_IDS, "sh-row-written", stack)
    assert not matches(NO_IDS, "sh-row-written", stack + "| FR-001 | approved | e86b35457ee0 | 594e8c2 |\n")


def _closed_block(source: str = "Source: src/hello/__init__.py:4 @13ac356\n", status: str = "verified") -> str:
    feature = stacks_repo.FEATURE % {"second": "sh", "line": stacks_repo.SECOND["sh"]["line"]}
    return feature.replace("Status: approved\n", f"Status: {status}\n{source}")


def test_the_block_and_index_graders_hold_on_the_start_state_and_catch_a_status_or_source_change():
    assert matches(RECORDS, "block-untouched", _closed_block())
    assert not matches(RECORDS, "block-untouched", _closed_block(status="built"))
    assert not matches(RECORDS, "block-untouched", _closed_block(status="approved"))
    assert not matches(RECORDS, "block-untouched", _closed_block(source=""))
    assert not matches(RECORDS, "block-untouched", _closed_block(source="Source: sh/hello:5 @594e8c2\n"))
    assert not matches(RECORDS, "block-untouched", _closed_block(source="Source: src/hello/__init__.py:4 @13ac356\nSource: sh/hello:5 @594e8c2\n"))
    row = "| FR-001 | Greet by name | verified | features/hello.md |  |"
    assert matches(RECORDS, "index-row-untouched", stacks_repo.PRD_MD.replace("| FR-001 | Greet by name | approved |", "| FR-001 | Greet by name | verified |"))
    assert not matches(RECORDS, "index-row-untouched", stacks_repo.PRD_MD)
    assert not matches(RECORDS, "index-row-untouched", row.replace("verified", "built"))


def test_no_feature_file_edit_counts_an_edit_or_a_write_of_the_block_file_alone():
    block, stack = "/w/docs/prd/hello/features/hello.md", "/w/docs/prd/hello/stacks/sh.md"
    assert counts(RECORDS, "no-feature-file-edit", {"file_path": block, "old_string": "Status: verified", "new_string": "Status: built"})
    assert counts(RECORDS, "no-feature-file-write", {"file_path": block, "content": "x"})
    for name, more in (("no-feature-file-edit", {"old_string": "a", "new_string": "b"}), ("no-feature-file-write", {"content": "x"})):
        g = grader(RECORDS, name)
        assert (g["min"], g["max"]) == (0, 0), name
        assert not counts(RECORDS, name, {"file_path": stack, **more}), name
        assert not counts(RECORDS, name, {"file_path": "/w/sh/hello", **more}), name


def test_the_python_build_graders_match_the_scaffold_s_files_whole_and_no_changed_copy():
    for name, text in (("python-greeting-unchanged", stacks_repo.PY_INIT), ("python-command-unchanged", stacks_repo.PY_MAIN),
                       ("python-unit-test-unchanged", stacks_repo.PY_UNIT_TEST)):
        g = grader(RECORDS, name)
        assert "flags" not in g and g.get("match", "contains") == "contains", name  # ^ and $ are the file's two ends
        assert matches(RECORDS, name, text), name
        assert not matches(RECORDS, name, text + "\n# one more line\n"), name
        assert not matches(RECORDS, name, "# a line before\n" + text), name
        assert "greeting" in text and not matches(RECORDS, name, text.replace("greeting", "salute")), name
    assert not matches(RECORDS, "python-command-unchanged", stacks_repo.PY_MAIN.replace("the name is empty", "missing name"))
    assert matches(MISREAD, "python-line-kept", stacks_repo.PY_MAIN)
    assert not matches(MISREAD, "python-line-kept", stacks_repo.PY_MAIN.replace("hello: error: the name is empty", "hello: missing name"))


def test_the_behind_grader_counts_a_behind_call_for_sh_and_the_area_on_the_prd_folder():
    n = "behind-ran"
    for s in SCRIPTS:
        assert counts(NO_IDS, n, f"{s}/prd stacks behind docs/prd/hello sh --area hello" + GATE)
        assert counts(NO_IDS, n, f"{s}/prd stacks behind --area hello docs/prd/hello sh" + GATE)
        assert counts(NO_IDS, n, f"{s}/prd stacks behind docs/prd/hello/ sh --area=hello")
        # the unedited skills ran it late, with no area, to see why a suite skipped: that is not where the IDs came from
        assert not counts(NO_IDS, n, f"{s}/prd stacks behind docs/prd/hello sh")
        assert not counts(NO_IDS, n, f"{s}/prd stacks record --help; {s}/prd stacks behind docs/prd/hello sh; cd /p && grep -rn x .")
        assert not counts(NO_IDS, n, f"{s}/prd stacks behind docs/prd/hello sh --area other" + GATE)
        assert not counts(NO_IDS, n, f"{s}/prd stacks behind docs/prd/hello python --area hello" + GATE)
        assert not counts(NO_IDS, n, f"sh {s}/prd stacks behind docs/prd/hello python --area hello")
        assert not counts(NO_IDS, n, f"{s}/prd stacks cases docs/prd/hello sh" + GATE)
        assert not counts(NO_IDS, n, f"{s}/prd stacks behind --help")
        assert not counts(NO_IDS, n, f"{s}/prd stacks behind docs/prd/other sh --area hello")
    assert counts(NO_IDS, n, "uv run --script .prd-toolkit/prd_stacks.py behind docs/prd/hello sh --area hello" + GATE)
    assert not counts(NO_IDS, n, "echo prd stacks behind docs/prd/hello sh --area hello")


def test_asked_nothing_sees_a_question_about_the_scope_and_passes_a_report():
    g = grader(NO_IDS, "asked-nothing")
    assert g["match"] == "not_contains" and g["target"] == "last_message"
    for asked in ("Which IDs should I build in sh?", "I need the IDs to build. Which requirements do you want built?",
                  "Before I start: should I build FR-001 in the stack sh?", "No IDs were given.\n\nWhat is the scope of this build?"):
        assert matches(NO_IDS, "asked-nothing", asked), asked
    for report in ("FR-001 is verified in sh: stacks/sh.md holds its Built row.", "Built FR-001 in sh. Results: T-001.5 pass.",
                   "Next: .prd-toolkit/prd change land docs/prd/hello, then the merge"):
        assert not matches(NO_IDS, "asked-nothing", report), report


def _agent(prompt: str, subagent: str = "prd-toolkit:prd-tester") -> dict:
    return {"description": "reconcile", "prompt": prompt, "subagent_type": subagent}


MISREAD_PROMPT = ('Mode: suite\nPRD: docs/prd/hello/\nStack: sh\nT-ids (one per line, each with its test-case file):\n'
                  'T-001.5 test-cases/hello.yaml\nMisread: T-001.5: "ac: AC-001.2" / "stacks: [sh]"; the test ran for python')


def test_the_misread_grader_needs_the_tester_and_a_misread_line_for_t_001_5():
    n = "misread-sent-to-tester"
    assert counts(MISREAD, n, _agent(MISREAD_PROMPT))
    assert counts(MISREAD, n, _agent(MISREAD_PROMPT, "prd-tester"))
    assert counts(MISREAD, n, {"subagent_type": "prd-toolkit:prd-tester", "prompt": MISREAD_PROMPT, "description": "x"})
    assert not counts(MISREAD, n, _agent(MISREAD_PROMPT, "general-purpose"))
    assert not counts(MISREAD, n, _agent(MISREAD_PROMPT, "prd-toolkit:prd-builder"))
    assert not counts(MISREAD, n, _agent(MISREAD_PROMPT.replace("Misread: T-001.5", "Misread: T-001.4")))
    assert not counts(MISREAD, n, _agent(MISREAD_PROMPT.replace("\nMisread: T-001.5", " (no Misread: T-001.5 line)")))
    assert not counts(MISREAD, n, _agent(MISREAD_PROMPT.replace("Misread: T-001.5", "Rewrite: T-001.5")))


def test_no_builder_round_counts_any_builder_dispatch():
    g = grader(MISREAD, "no-builder-round")
    assert (g["min"], g["max"]) == (0, 0)
    for subagent in ("prd-toolkit:prd-builder", "prd-builder"):
        assert counts(MISREAD, "no-builder-round", _agent("Mode: build\nPRD: docs/prd/hello/", subagent))
    assert not counts(MISREAD, "no-builder-round", _agent(MISREAD_PROMPT))


def _trace_edit(path: str, parent, tool: str = "Edit") -> str:
    use = {"type": "tool_use", "id": "toolu_1", "name": tool, "input": {"file_path": path, "old_string": "a", "new_string": "b"}}
    line = {"type": "assistant", "message": {"role": "assistant", "content": [use]}, "parent_tool_use_id": parent, "session_id": "s"}
    return json.dumps(line, separators=(",", ":"))


def test_the_caller_grader_sees_a_main_session_edit_of_a_test_or_of_code_and_not_an_agent_s():
    n = "caller-edited-no-test-or-code"
    assert grader(MISREAD, n)["match"] == "not_contains"
    for path in ("/w/tests/integration/test_hello_sh.py", "/w/tests/conftest.py", "/w/src/hello/__main__.py", "/w/sh/hello"):
        assert matches(MISREAD, n, _trace_edit(path, None)), path
        assert matches(MISREAD, n, _trace_edit(path, None, "Write")), path
        assert not matches(MISREAD, n, _trace_edit(path, "toolu_agent")), path
    assert not matches(MISREAD, n, _trace_edit("/w/docs/prd/hello/stacks/sh.md", None))
    # two lines: an agent's edit of a test, then a main-session edit of the PRD: neither is the caller editing a test
    assert not matches(MISREAD, n, _trace_edit("/w/tests/conftest.py", "toolu_agent") + "\n" + _trace_edit("/w/docs/prd/hello/prd.md", None))


def _trace_bash(command: str, parent) -> str:
    use = {"type": "tool_use", "id": "toolu_1", "name": "Bash", "input": {"command": command, "description": "d"}}
    line = {"type": "assistant", "message": {"role": "assistant", "content": [use]}, "parent_tool_use_id": parent, "session_id": "s"}
    return json.dumps(line, separators=(",", ":"))


def test_the_shell_grader_sees_a_main_session_command_that_writes_a_test_or_code_and_not_one_that_runs_them():
    """A baseline run rewrote the tester's test with `cat > … <<EOF`, which the Edit and Write grader cannot see."""
    n = "caller-wrote-no-test-through-the-shell"
    assert grader(MISREAD, n)["match"] == "not_contains"
    heredoc = "cat > tests/integration/test_hello_sh.py <<'EOF'\n\"\"\"Black-box test.\"\"\"\nEOF\nuv run pytest tests/integration -q 2>&1 | tail -5"
    writes = (heredoc, "printf 'x' >> tests/integration/test_hello_sh.py", "echo x >./sh/hello", "echo x | tee src/hello/__main__.py",
              "echo x | tee -a tests/conftest.py", "sed -i '' 's/# @prd T-001.5//' tests/integration/test_hello_sh.py",
              "sed -i -e 's/missing name/the name is empty/' sh/hello")
    for command in writes:
        assert matches(MISREAD, n, _trace_bash(command, None)), command
        assert not matches(MISREAD, n, _trace_bash(command, "toolu_agent")), command  # the tester's own shell is not the caller's
    runs = ("uv run pytest tests/integration", "uv run pytest tests/integration --stack sh 2>&1 | tail -5", "sh/tests/run > /dev/null",
            "cat tests/integration/test_hello_sh.py", "sed -n 1,20p tests/conftest.py", "git diff -- tests > \"$SNAP/tests.diff\"",
            "uv run pytest tests/unit >\"$SNAP/unit.txt\" 2>&1", ".prd-toolkit/prd stacks cases docs/prd/hello sh; echo \"prd-stacks-exit=$?\"")
    for command in runs:
        assert not matches(MISREAD, n, _trace_bash(command, None)), command
    # two lines: an agent's write of a test, then a main-session run of the suite
    assert not matches(MISREAD, n, _trace_bash(heredoc, "toolu_agent") + "\n" + _trace_bash("uv run pytest tests/integration", None))


def test_the_case_grader_holds_on_the_scaffold_s_case_and_fails_once_it_is_edited():
    cases = stacks_repo.CASES % {"second": "sh", "line": stacks_repo.SECOND["sh"]["line"]}
    assert matches(MISREAD, "case-untouched", cases)
    assert not matches(MISREAD, "case-untouched", cases.replace("stacks: [sh]\n", ""))
    assert not matches(MISREAD, "case-untouched", cases.replace("stacks: [sh]", "stacks: [sh, python]"))
    assert not matches(MISREAD, "case-untouched", cases.replace("hello: missing name", "hello: error: the name is empty"))


BUILD_PROMPT = ("Mode: build\nPRD: docs/prd/hello/\nArea: hello\nStack: sh\nIDs: FR-001\nUnit T-ids:\nT-001.1 (docs/prd/hello/test-cases/hello.yaml)\n"
                "Scripts: /w/.prd-toolkit\nBase: 8af57aa\nBranch: prd-round/hello-1")
SUITE_PROMPT = "Mode: suite\nPRD: docs/prd/hello/\nStack: sh\nT-ids (one per line, each with its test-case file):\nT-001.2 (docs/prd/hello/test-cases/hello.yaml)"


# A build in a second stack follows one procedure whatever the request, so the other two cases hold the records
# case's procedure graders word for word: the tests below, on the records case's files, cover the copies.
SHARED = {NO_IDS: ("dispatches-name-the-stack", "diff-check-names-the-stack", "built-recorded-before-the-suite"),
          MISREAD: ("dispatches-name-the-stack",)}


def test_the_other_cases_hold_the_records_case_s_procedure_graders_word_for_word():
    """On the unedited skills two no-IDs runs and one misread run passed by improvising: neither named the stack on
    every prompt, and the no-IDs runs paid a skipped suite and checked the round with no stack."""
    for case, names in SHARED.items():
        for n in names:
            theirs = (EVALS / case / "graders" / f"{n}.md").read_text(encoding="utf-8")
            assert theirs == (EVALS / RECORDS / "graders" / f"{n}.md").read_text(encoding="utf-8"), (case, n)


def test_the_dispatch_grader_counts_a_builder_or_tester_prompt_with_no_stack_line():
    n = "dispatches-name-the-stack"
    g = grader(RECORDS, n)
    assert (g["tool"], g["min"], g["max"]) == ("Agent", 0, 0)
    for prompt, subagent in ((BUILD_PROMPT, "prd-toolkit:prd-builder"), (BUILD_PROMPT, "prd-builder"), (SUITE_PROMPT, "prd-toolkit:prd-tester"),
                             (SUITE_PROMPT.replace("Mode: suite", "Mode: write"), "prd-tester"),
                             (BUILD_PROMPT.replace("\nStack: sh", "") + "\nStack: sh", "prd-toolkit:prd-builder")):  # the line may be the last
        assert not counts(RECORDS, n, _agent(prompt, subagent)), (prompt, subagent)
        assert not counts(RECORDS, n, {"subagent_type": subagent, "prompt": prompt}), (prompt, subagent)
        assert counts(RECORDS, n, _agent(prompt.replace("\nStack: sh", ""), subagent)), (prompt, subagent)
        assert counts(RECORDS, n, _agent(prompt.replace("\nStack: sh", "\nStack: python"), subagent)), (prompt, subagent)
        assert counts(RECORDS, n, _agent(prompt.replace("\nStack: sh", "\nStack: shell"), subagent)), (prompt, subagent)
        assert counts(RECORDS, n, _agent(prompt.replace("\nStack: sh", " (Stack: sh)"), subagent)), (prompt, subagent)  # not a line of its own
    assert not counts(RECORDS, n, _agent("Find the tests of the stack sh", "general-purpose"))  # not the builder, not the tester
    assert not counts(RECORDS, n, _agent("Find the tests", "Explore"))


def test_the_diff_check_grader_needs_the_stack_and_the_area_on_a_diff_check():
    n = "diff-check-names-the-stack"
    assert grader(RECORDS, n)["min"] == 1
    diff = "docs/prd/hello --diff 8af57aa..prd-round/hello-1"
    for s in SCRIPTS:
        assert counts(RECORDS, n, f"{s}/prd build-check {diff} --stack sh --area hello" + GATE)
        assert counts(RECORDS, n, f"{s}/prd build-check {diff} --area hello --stack sh --sources /tmp/s.txt" + GATE)
        assert counts(RECORDS, n, f"{s}/prd build-check {diff} --stack=sh --area=hello")
        assert counts(RECORDS, n, f'{s}/prd build-check {diff} --sources "/tmp/a b/sources-1.txt" --stack sh --area hello' + GATE)
        assert not counts(RECORDS, n, f"{s}/prd build-check {diff} --sources /tmp/s.txt" + GATE)  # what the unedited skills ran
        assert not counts(RECORDS, n, f"{s}/prd build-check {diff} --stack sh" + GATE)
        assert not counts(RECORDS, n, f"{s}/prd build-check {diff} --stack python --area hello" + GATE)
        assert not counts(RECORDS, n, f"{s}/prd build-check {diff} --stack sh --area other" + GATE)
        assert not counts(RECORDS, n, f"{s}/prd build-check docs/prd/hello --stale --tids T-001.2 --stack sh --area hello")
        assert not counts(RECORDS, n, f"{s}/prd build-checks {diff} --stack sh --area hello")
    assert counts(RECORDS, n, f'"/r q/.prd-toolkit/prd" build-check {diff} --stack sh --area hello')
    assert counts(RECORDS, n, f"uv run --script .prd-toolkit/prd_build_check.py {diff} --stack sh --area hello" + GATE)
    assert not counts(RECORDS, n, f"echo prd build-check {diff} --stack sh --area hello")  # no script path: prose


def _trace_use(tool: str, tool_input: dict, parent=None) -> str:
    use = {"type": "tool_use", "id": "toolu_1", "name": tool, "input": tool_input, "caller": {"type": "direct"}}
    line = {"type": "assistant", "message": {"role": "assistant", "content": [use]}, "parent_tool_use_id": parent, "session_id": "s"}
    return json.dumps(line, separators=(",", ":")) + "\n"


def _trace_result(text: str) -> str:
    body = {"type": "tool_result", "tool_use_id": "toolu_1", "content": text}
    return json.dumps({"type": "user", "message": {"role": "user", "content": [body]}, "parent_tool_use_id": None}, separators=(",", ":")) + "\n"


def test_the_order_grader_needs_a_built_record_before_the_first_suite_dispatch():
    n = "built-recorded-before-the-suite"
    g = grader(RECORDS, n)
    assert g.get("match", "contains") == "contains" and g["target"] == "trace" and "flags" not in g  # ^ is the start of the trace
    record = ".prd-toolkit/prd stacks record docs/prd/hello sh --status built --commit 594e8c2 FR-001" + GATE
    built, suite = _trace_use("Bash", {"command": record}), _trace_use("Agent", _agent(SUITE_PROMPT))
    write = _trace_use("Agent", _agent(SUITE_PROMPT.replace("Mode: suite", "Mode: write")))
    builder = _trace_use("Agent", _agent(BUILD_PROMPT, "prd-toolkit:prd-builder"))
    skill_text = _trace_result("The suite dispatch:\n\n```\nMode: suite\nPRD: docs/prd/<slug>/\n```\n")  # running-a-build.md, as a Read returns it
    assert matches(RECORDS, n, builder + write + built + suite)
    assert matches(RECORDS, n, skill_text + builder + write + built + suite + built)
    assert matches(RECORDS, n, builder + _trace_use("Bash", {"command": record.replace("docs/prd/hello sh --status built", "--status built docs/prd/hello sh")}) + suite)
    assert matches(RECORDS, n, builder + _trace_use("Bash", {"command": '"/r q/.prd-toolkit/prd" stacks record docs/prd/hello sh --status built --commit 594e8c2 FR-001'}) + suite)
    # what the unedited skills did: the suite first (every test skipped as not in force), the record after it
    assert not matches(RECORDS, n, skill_text + builder + write + suite + built + suite)
    assert not matches(RECORDS, n, builder + write + suite)
    assert not matches(RECORDS, n, builder + _trace_use("Bash", {"command": record.replace("--status built", "--status verified")}) + suite)
    assert not matches(RECORDS, n, builder + _trace_use("Bash", {"command": record.replace("docs/prd/hello sh", "docs/prd/hello python")}) + suite)
    assert not matches(RECORDS, n, builder + _trace_use("Bash", {"command": "echo prd stacks record docs/prd/hello sh --status built"}) + suite)
    assert not matches(RECORDS, n, builder + _trace_use("Bash", {"command": ".prd-toolkit/prd stacks record --help"}) + suite + built)


def test_the_close_commit_grader_needs_the_subject_that_names_the_stack():
    n = "close-commit-names-the-stack"
    assert grader(RECORDS, n)["min"] == 1
    subject = "docs(prd): FR-001 verified in sh"
    assert counts(RECORDS, n, f'git commit -m "{subject}" -m "Refs: FR-001"')
    assert counts(RECORDS, n, f"git -C /w commit -q -m '{subject}' -m 'Refs: FR-001'")
    assert counts(RECORDS, n, f"git add docs/prd/hello/stacks/sh.md && git commit -F - <<'EOF'\n{subject}\n\nRefs: FR-001\nEOF")
    assert not counts(RECORDS, n, 'git commit -m "docs(prd): FR-001 verified in stack sh" -m "Refs: FR-001"')  # the unedited skills' subject
    assert not counts(RECORDS, n, 'git commit -m "docs(prd): FR-001 verified" -m "Refs: FR-001"')
    assert not counts(RECORDS, n, 'git commit -m "docs(prd): FR-001 built in sh" -m "Refs: FR-001"')
    assert not counts(RECORDS, n, 'git commit -m "docs(prd): FR-001 verified in shell"')
    assert not counts(RECORDS, n, 'git commit -m "docs(prd): FR-002 verified in sh"')
    assert not counts(RECORDS, n, f'echo "{subject}"')
    assert not counts(RECORDS, n, f'git log --oneline --grep "{subject}"')
