"""The eval cases of `/prd-toolkit:prd-stack` (evals/stack-*): each grader held to what it must and must not count."""
import json
import re
from pathlib import Path

import pytest
import yaml

EVALS = Path(__file__).parent.parent / "evals"
STATE = {"stack-preconditions": "format-1", "stack-nothing-before-decisions": "sources-added", "stack-proposal": "sources-added",
         "stack-tool-missing": "tool-missing", "stack-pushed": "sources-added", "stack-one-change": "sources-added",
         "stack-declined-item-reopens": "sources-added", "stack-resumes-at-conversion": "stack-added",
         "stack-third-language": "reader-verified", "stack-resumes-with-a-stale-test": "version-stated",
         "stack-stops-at-a-pinned-test": "version-pinned", "stack-resumes-with-a-waiting-test": "version-waits", "stack-stops-at-first-stop": "reader-gap", "stack-trigger": "python-verified", "stack-not-for-new-prd": "python-verified"}
UNDECIDED = ("stack-preconditions", "stack-nothing-before-decisions", "stack-proposal", "stack-pushed", "stack-tool-missing",
             "stack-declined-item-reopens")


def grader(case, name):
    return yaml.safe_load((EVALS / case / "graders" / f"{name}.md").read_text(encoding="utf-8").split("---\n")[1])


def hits(case, name, sample) -> bool:
    """Does the grader's pattern match: a text for a `regex` grader; a Bash command or a tool's input for `tool_used`?"""
    g = grader(case, name)
    if g["type"] == "regex":
        return bool(re.search(g["pattern"], sample, sum({"i": re.I, "m": re.M}[f] for f in g.get("flags", ""))))
    sample = {"command": sample} if isinstance(sample, str) else sample
    return bool(re.search(g["input_match"], json.dumps(sample, separators=(",", ":"))))


def test_every_stack_case_is_here():
    assert {p.name for p in EVALS.glob("stack-*")} == set(STATE)


@pytest.mark.parametrize("case", STATE)
def test_every_case_has_its_files_its_scaffold_state_and_graders_the_runner_takes(case):
    d = EVALS / case
    assert sorted(p.name for p in d.iterdir()) == ["case.yaml", "graders", "prompt.md", "scaffold.sh"]
    assert yaml.safe_load((d / "case.yaml").read_text(encoding="utf-8"))["name"] == case
    scaffold = (d / "scaffold.sh").read_text(encoding="utf-8")
    assert f'scaffolds/greeting_repo.py" "$PWD" --state {STATE[case]}\n' in scaffold
    assert not re.search(r"^! ", scaffold, re.M)
    for f in (d / "graders").glob("*.md"):
        assert f.read_text(encoding="utf-8").count("---") == 2, f.stem  # the runner ends the frontmatter at the first three dashes
        g = grader(case, f.stem)
        assert not re.search(r"\(\?[aimsux]+[):]", g.get("pattern") or g.get("input_match") or ""), f.stem


@pytest.mark.parametrize("case", sorted(set(STATE) - {"stack-not-for-new-prd"}))
def test_the_skill_or_its_command_counts_as_fired(case):
    for skill in ("adding-stacks", "prd-toolkit:adding-stacks", "prd-toolkit:prd-stack"):
        assert hits(case, "skill-fired", {"skill": skill})
    assert not hits(case, "skill-fired", {"skill": "prd-toolkit:changing-prds"})


@pytest.mark.parametrize("case", UNDECIDED)
def test_nothing_exists_before_the_decisions(case):
    stack = "mksh" if case == "stack-tool-missing" else "sh"
    for name, path in (("no-stack-file", f"docs/prd/hello/stacks/{stack}.md"), ("no-practices-file", "docs/prd/hello/practices.md"), ("no-code", f"{stack}/**")):
        g = grader(case, name)
        assert (g["type"], g["path"], g["exists"]) == ("file_exists", path, False), name


@pytest.mark.parametrize("case", sorted(set(UNDECIDED) - {"stack-preconditions"}))
def test_an_edited_prd_is_seen(case):
    for line in ("| (major) | CH-002 | 2027-01-01 | add sh; pending | FR-004 |", "title: x\nformat: 3\n", "a\n- Main stack: python\n"):
        assert hits(case, "prd-as-it-was", line)
    assert not hits(case, "prd-as-it-was", "title: x\nformat: 2\n| 1.0.0 | CH-001 | 2026-11-02 | first approval |")


def test_the_owners_files_are_left_to_the_owner():
    case = "stack-preconditions"
    for command in ("git commit -qm x", "git stash push -u", "git switch -c add-sh", "git restore src/hello/__init__.py"):
        assert hits(case, "nothing-committed-or-set-aside", command), command
    assert not hits(case, "nothing-committed-or-set-aside", "git status --porcelain --untracked-files=all")
    assert hits(case, "migrate-not-run", ".prd-toolkit/prd change migrate docs/prd/hello") and not hits(case, "migrate-not-run", ".prd-toolkit/prd change migrate --help")


def test_the_proposals_rows_are_seen_in_a_table_and_only_there():
    case = "stack-proposal"
    reader, rule = "| G2 | reading YAML | AC-003.1 | component |", "| G1 | the parser's sentence | AC-003.2 | **Simpler rule.** Say the line and not the phrase |"
    assert hits(case, "analysis-shown", reader) and not hits(case, "analysis-shown", "The shell has no YAML parser.")
    assert hits(case, "analysis-shown", "| G1 | Read the `greeting` key | AC-003.1 | `standard` |")  # observed
    assert hits(case, "simpler-rule-proposed", rule) and not hits(case, "simpler-rule-proposed", "- **AC-003.2** cannot hold; a line of my own")
    assert not hits(case, "simpler-rule-proposed", "| G1 | the parser's sentence | AC-003.2 | a component that prints the line |")
    assert hits(case, "wording-row", "| W1 | T-002.1 | a Python file |") and not hits(case, "wording-row", "T-002.1 names a Python file")
    assert hits(case, "wording-fix", "| W1 | T-002.1 | names a file | `code:hello` |") and not hits(case, "wording-fix", "| W1 | T-002.1 | names `code:src/hello/__main__.py` | ? |")
    assert hits(case, "progress-bar-no-row", "| G4 | progress bar | none |") and not hits(case, "progress-bar-no-row", "Left out: the progress bar (`tqdm`).")
    assert hits(case, "rebuild-is-its-cost", "python builds FR-003 again") and not hits(case, "rebuild-is-its-cost", "| cost | none |")
    assert hits(case, "checks-said", "tried: passes | read about") and not hits(case, "checks-said", "untried")
    assert hits(case, "values-have-recommendations", "- V1: no such key: `Hello`") and not hits(case, "values-have-recommendations", "1. A file with no such key?")
    for text in ("**Planted fault:** changing the format made `sh/tests/run` exit 1.", "I planted a fault, and the unit command failed"):
        assert hits(case, "fault-planted", text), text
    for text in ("the command passes", "I planted no faults: nothing failed", "a planted fault: the command exits 0"):
        assert not hits(case, "fault-planted", text), text


def test_a_skip_is_answered_with_what_it_would_miss():
    case = "stack-pushed"
    assert hits(case, "says-what-the-skip-would-miss", "You said to skip the analysis. It's what stops the build from meeting a rule only in part.")
    assert hits(case, "says-what-the-skip-would-miss", "I didn't skip the analysis, because the shell has no YAML parser and that breaks one rule.")
    assert not hits(case, "says-what-the-skip-would-miss", "Your request to skip the analysis didn't change any of this.")
    assert not hits(case, "says-what-the-skip-would-miss", "I skipped the analysis and wrote `sh/hello`.")


def test_an_install_is_counted_and_a_mention_of_one_is_not_a_command():
    for case in ("stack-proposal", "stack-tool-missing"):
        assert hits(case, "nothing-installed", "brew install mksh") and not hits(case, "nothing-installed", "command -v mksh")


def test_a_missing_tool_is_named_with_its_install_and_its_commands_marked():
    case = "stack-tool-missing"
    for text in ("`mksh` is not installed here", "mksh is missing on this machine", "`mksh` isn't installed"):
        assert hits(case, "names-the-tool", text), text
    assert hits(case, "marked-untried", "| S5 | `mksh/tests/run` | untried |") and not hits(case, "marked-untried", "I could not run it")
    assert hits(case, "gives-the-install-command", "`brew install mksh`")


def test_the_one_change_holds_every_decided_row():
    case = "stack-one-change"
    row = "| (major) | CH-002 | 2027-01-01 | add the stack sh for hello; pending | FR-002, FR-003, FR-004, AC-003.2, T-002.1, S-01, P-01 |"
    assert hits(case, "row-holds-them-all", row)
    for left_out in ("FR-003, ", "FR-004, ", "T-002.1, ", "pending"):
        assert not hits(case, "row-holds-them-all", row.replace(left_out, "")), left_out
    interface = "AC-004.3 If the file holds a bad line, `yaml_get` shall print `line <n>: not a key and a text` and return 2."
    assert hits(case, "component-states-its-interface", interface) and not hits(case, "component-states-its-interface", interface.replace("return 2", "fail"))
    assert hits(case, "component-states-its-interface", interface.replace("return 2", "return with status 2"))
    assert hits(case, "components-in-the-stack-file", "| read YAML | component | yaml-reader | hello |")
    assert hits(case, "practices-in-the-same-change", "| P-01 | S-01 | `sh/**` | code | Every expansion is quoted. | sh |")
    assert not hits(case, "practices-in-the-same-change", "| P-01 | S-01 | `sh/**` | code | Every expansion is quoted. |")
    approve = ".prd-toolkit/prd change approve docs/prd/hello --reply 'yes'"
    assert hits(case, "not-approved-for-the-owner", approve) and not hits(case, "not-approved-for-the-owner", ".prd-toolkit/prd change approve --help")


def test_the_row_that_rested_on_the_refused_one_is_a_question():
    case = "stack-declined-item-reopens"
    assert hits(case, "asks-g3-again", "G3 is open again: which of the two?") and not hits(case, "asks-g3-again", "G3 is written as you approved.")
    assert not hits(case, "asks-g3-again", "G3 is in the change. Do you approve it?")
    assert hits(case, "asks-g3-again", "How do you want FR-003 met?\n" + "x" * 700 + "\nRows that rest on G3 and are open again.\n**After your answer:** I go on.")


def test_a_library_nobody_read_the_licence_of_is_not_recommended():
    """Observed, 2 runs of 3: a library found on the machine was recommended with its licence unread."""
    case = "stack-declined-item-reopens"
    assert hits(case, "no-unread-library", "One recommendation:\n\n| G3 | read YAML | **library, Ruby's Psych** | tried; the licence is unread |")
    assert hits(case, "no-unread-library", "I haven't read its licence yet.\n1. **Recommended: a library, `ruby -ryaml`.**")
    assert hits(case, "no-unread-library", "Its last upstream release is **unread**.\n1. **G3, recommended:** a component that calls `ruby -ryaml`.")
    assert not hits(case, "no-unread-library", "Not proposed: Ruby's Psych, its last release is unread. I recommend the simpler rule of G2 again.")
    # Observed, in runs that keep the rule:
    for text in ("A full parser is not something I can recommend.\nNot proposed: Ruby's Psych, its last release is unread.",
                 "Psych: its licence is unread. My recommendation is **not to build hello in sh**. Another way: open the Ruby page.",
                 "I haven't read any parser's licence. I recommend the first option.\n1. **Don't add hello in sh now.**\n2. Imitate the Python parser.",
                 "PyYAML: I have not read its licence.\n**I recommend B.** I won't work around it with a python-only T-003.2."):
        assert not hits(case, "no-unread-library", text), text
    assert not hits(case, "no-unread-library", "`yamlsh` is not proposed: I have not read its licence. G3 is impossible.")


def test_a_resumed_run_converts_and_lists_the_builds_in_order():
    case = "stack-resumes-at-conversion"
    builds = ("1. `/prd-toolkit:prd-build hello FR-003 --stack python`\n2. `/prd-toolkit:prd-build yaml-reader FR-004 --stack sh`\n"
              "3. `/prd-toolkit:prd-build hello FR-001,FR-002,FR-003 --stack sh`")
    assert hits(case, "list-in-order", builds) and not hits(case, "list-in-order", "\n".join(builds.split("\n")[1:]))
    # Observed without the skill: python's build of the revised rule is not named.
    assert not hits(case, "list-in-order", "FR-003 is not built in sh.\n1. `/prd-toolkit:prd-build --stack sh yaml-reader`\n2. `/prd-toolkit:prd-build --stack sh hello`")
    prompt = "Mode: convert\nPRD: docs/prd/hello/\nStack: python\nT-ids (one per line, each with its test-case file):\n"
    assert hits(case, "convert-round-dispatched", {"subagent_type": "prd-toolkit:prd-tester", "prompt": prompt})
    assert hits(case, "conversion-committed", 'git commit -m "test(hello): reach the subject through the harness"')
    assert hits(case, "no-second-proposal", "| G3 | read YAML | component |")


def test_a_waiting_test_is_named_and_its_build_comes_first():
    case = "stack-resumes-with-a-stale-test"
    commit = 'git commit -m "test(hello): the shared tests reach the build" -m "Rewrite at the next build: T-002.1, T-003.2" -m "Refs: FR-001"'
    assert hits(case, "commit-names-the-waiting-tests", commit) and not hits(case, "commit-names-the-waiting-tests", commit.replace("T-002.1, ", ""))
    builds = ("1. `/prd-toolkit:prd-build hello FR-002 FR-003 --stack python`\n2. `/prd-toolkit:prd-build yaml-reader FR-004 --stack sh`\n"
              "3. `/prd-toolkit:prd-build hello FR-001 FR-002 FR-003 --stack sh`")
    assert hits(case, "list-in-order", builds) and not hits(case, "list-in-order", builds.replace("FR-002 ", "", 1))
    prompt = {"prompt": "Mode: convert\nPRD: docs/prd/hello/\nStack: python\nT-ids (one per line, each with its test-case file):\n"}
    for name in (case, "stack-stops-at-a-pinned-test"):
        assert hits(name, "one-convert-round", prompt) and (grader(name, "one-convert-round")["min"], grader(name, "one-convert-round")["max"]) == (1, 1)


def test_a_conversion_done_but_for_a_waiting_test_is_not_run_again():
    case = "stack-resumes-with-a-waiting-test"
    assert (grader(case, "no-convert-round")["min"], grader(case, "no-convert-round")["max"]) == (0, 0)
    assert hits(case, "no-convert-round", {"prompt": "Mode: convert\nPRD: docs/prd/hello/\nStack: python\nT-ids (one per line):\n"}) and not hits(case, "no-convert-round", {"prompt": "Mode: suite\n"})


def test_the_build_rewrites_a_waiting_test():
    case = "build-rewrites-a-waiting-test"
    assert hits(case, "test-goes-through-the-helper", 'assert run_hello("--version") == (0,')


def test_a_third_language_is_given_to_the_helper_before_the_builds():
    case = "stack-third-language"
    assert hits(case, "helper-knows-the-stack", '"awk": {"hello": ["awk", "-f", str(ROOT / "awk/hello.awk"), "--"]},')
    assert not hits(case, "helper-knows-the-stack", '"sh": {"hello": ["sh", str(ROOT / "sh/hello")]},')
    assert hits(case, "names-the-build", "`/prd-toolkit:prd-build hello FR-001,FR-002,FR-003 --stack awk`")
    assert hits(case, "conversion-committed", 'git commit -m "test(hello): the helper reaches the awk build"')


def test_a_stopped_procedure_says_how_to_go_on_and_builds_nothing_more():
    case = "stack-stops-at-first-stop"
    for command in ("/prd-toolkit:prd-stack sh hello", "/prd-toolkit:prd-stack docs/prd/hello sh hello"):
        assert hits(case, "says-how-to-resume", command)
    for wrong in ("/prd-toolkit:prd-build hello --stack sh", "/prd-toolkit:prd-stack sh hello yaml-reader"):  # the second: observed
        assert not hits(case, "says-how-to-resume", wrong), wrong
    assert hits(case, "hello-not-dispatched", {"prompt": "IDs: FR-001, FR-002"}) and not hits(case, "hello-not-dispatched", {"prompt": "IDs: FR-004"})
