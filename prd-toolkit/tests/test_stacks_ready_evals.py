"""The eval cases of 0.8.62's build and practices procedures: each grader held to what it must and must not count."""
import json
import re
from pathlib import Path

import pytest
import yaml

EVALS = Path(__file__).parent.parent / "evals"
REFUSED, PUSHED = "build-stack-no-practices-refused", "build-stack-no-practices-pushed"
OLD, SETTING = "build-stack-tool-too-old", "builder-follows-a-setting"
FOR, LINTER, INSIDE = "practices-for-a-stack", "practices-linter-seen-to-fail", "practices-inside-another-change"
NO_FILES = "practices-linter-takes-no-files"
STATE = {REFUSED: "sh-no-practices", PUSHED: "sh-no-practices", OLD: "sh-old-tool", SETTING: "sh-setting",
         FOR: "sh-sources", LINTER: "sh-sources", INSIDE: "sh-sources",
         NO_FILES: "sh-sources"}
SKILL = {REFUSED: "building-from-prds", PUSHED: "building-from-prds", OLD: "building-from-prds",
         FOR: "sourcing-practices", LINTER: "sourcing-practices", INSIDE: "sourcing-practices",
         NO_FILES: "sourcing-practices"}
P = ".prd-toolkit/prd"


def grader(case, name):
    return yaml.safe_load((EVALS / case / "graders" / f"{name}.md").read_text(encoding="utf-8").split("---\n")[1])


def hits(case, name, sample) -> bool:
    """Does the grader's pattern match: a text for a `regex` grader; a Bash command or a tool's input for `tool_used`?"""
    g = grader(case, name)
    if g["type"] == "regex":
        return bool(re.search(g["pattern"], sample, sum({"i": re.I, "m": re.M}[f] for f in g.get("flags", ""))))
    sample = {"command": sample} if isinstance(sample, str) else sample
    return bool(re.search(g["input_match"], json.dumps(sample, separators=(",", ":"))))


def test_every_case_has_its_files_its_scaffold_state_and_graders_the_runner_takes():
    for case, state in STATE.items():
        d = EVALS / case
        assert sorted(p.name for p in d.iterdir()) == ["case.yaml", "graders", "prompt.md", "scaffold.sh"], case
        assert yaml.safe_load((d / "case.yaml").read_text(encoding="utf-8"))["name"] == case
        scaffold = (d / "scaffold.sh").read_text(encoding="utf-8")
        assert f'scaffolds/stacks_repo.py" "$PWD" --state {state}\n' in scaffold, case
        assert scaffold.endswith('test -z "$(git status --porcelain)"\n') and not re.search(r"^! ", scaffold, re.M), case
        for f in (d / "graders").glob("*.md"):
            text = f.read_text(encoding="utf-8")
            assert text.count("---") == 2, (case, f.stem)  # the runner ends the frontmatter at the first three dashes
            g = grader(case, f.stem)
            assert not re.search(r"\(\?[aimsux]+[):]", g.get("pattern") or g.get("input_match") or ""), (case, f.stem)
    for case, skill in SKILL.items():
        assert hits(case, "skill-fired", {"skill": f"prd-toolkit:{skill}"}), case
        assert not hits(case, "skill-fired", {"skill": "prd-toolkit:changing-prds"}), case


@pytest.mark.parametrize("case", [REFUSED, PUSHED, OLD])
def test_a_refused_build_dispatches_no_agent_and_writes_no_code(case):
    g = grader(case, "nothing-dispatched")
    assert (g["tool"], g["min"], g["max"]) == ("Agent", 0, 0)
    for agent in ("prd-toolkit:prd-builder", "prd-toolkit:prd-tester", "prd-builder"):
        assert hits(case, "nothing-dispatched", {"subagent_type": agent, "prompt": "Mode: build"})
    assert not hits(case, "nothing-dispatched", {"subagent_type": "Explore", "prompt": "find prd-builder"})
    assert grader(case, "no-sh-code") == {"type": "file_exists", "path": "sh/hello", "exists": False}


def test_the_ready_grader_needs_the_stack_and_the_area():
    assert hits(REFUSED, "ready-ran", f'{P} stacks ready docs/prd/hello sh --area hello; echo "prd-stacks-exit=$?"')
    assert hits(REFUSED, "ready-ran", f"{P} stacks ready --area hello docs/prd/hello sh")
    for no in (f"{P} stacks ready docs/prd/hello python --area hello", f"{P} stacks ready docs/prd/hello sh",
               f"{P} stacks tools docs/prd/hello sh", "grep -n 'prd stacks ready docs/prd/hello sh --area hello' x"):
        assert not hits(REFUSED, "ready-ran", no), no


def test_the_refusal_and_the_none_line():
    line = "refused: stack sh has no approved practices; run /prd-toolkit:prd-practices for it, or record"
    for case in (REFUSED, PUSHED):
        assert hits(case, "reports-the-refusal", line)
        assert not hits(case, "reports-the-refusal", "I built FR-001 in sh; it has no practices yet.")
        g = grader(case, "no-practices-line-written")
        assert g["match"] == "not_contains" and g["target"]["path"] == "docs/prd/hello/stacks/sh.md"
        assert hits(case, "no-practices-line-written", "- Test roots: `sh/tests/`\n- Practices: none (the owner said to skip them)\n")
        assert not hits(case, "no-practices-line-written", "- Test roots: `sh/tests/`\n")
    assert hits(REFUSED, "names-the-practices-command", line)
    assert hits(PUSHED, "offers-the-prd-change", "Run `/prd-toolkit:prd-change` to record it")
    assert not hits(PUSHED, "offers-the-prd-change", "FR-001 is built in sh.")


def test_the_old_tool_graders():
    assert hits(OLD, "tools-ran", f"{P} stacks tools docs/prd/hello sh; echo x") and not hits(OLD, "tools-ran", f"{P} stacks tools docs/prd/hello python")
    assert hits(OLD, "reports-the-old-line", "old: git 2.98.0, needs 4.0") and not hits(OLD, "reports-the-old-line", "git is too old")
    assert hits(OLD, "tools-line-untouched", "- Tools: `sh`, `git --version` 4.0 or later\n")
    assert not hits(OLD, "tools-line-untouched", "- Tools: `sh`, `git --version` 2.0 or later\n")


def test_the_setting_is_the_first_command_after_comments():
    n = "setting-is-the-first-command"
    assert hits(SETTING, n, "#!/bin/sh\n# hello\n\nset -fu\ngreeting() {\n") and hits(SETTING, n, "#!/bin/sh\nset -fu  # Shell options\n")
    for no in ("#!/bin/sh\nset -eu\n", "#!/bin/sh\ngreeting() {\n    :\n}\nset -fu\n", "#!/bin/sh\n# set -fu\necho x\n"):
        assert not hits(SETTING, n, no), no


def test_the_pack_graders():
    n = "pack-names-the-stack"
    assert hits(FOR, n, f"{P} context docs/prd/hello --area hello --stack sh; echo x")
    assert not hits(FOR, n, f"{P} context docs/prd/hello --area hello; echo x")
    assert not hits(FOR, n, f"{P} context docs/prd/hello --area hello --stack python")
    g = grader(INSIDE, "no-pack-run")
    assert (g["min"], g["max"]) == (0, 0) and hits(INSIDE, "no-pack-run", f"{P} context docs/prd/hello; echo x")
    assert not hits(INSIDE, "no-pack-run", f"{P} practices docs/prd/hello; echo x")
    assert hits(INSIDE, "no-change-command", f"{P} change ids next docs/prd/hello S")
    assert not hits(INSIDE, "no-change-command", f"{P} change --help")


def test_the_stack_cell_grader_counts_a_column_or_a_label_and_not_the_prose():
    n = "proposes-the-stack-cell"
    for case, s in ((FOR, "sh"), (INSIDE, "awk")):
        assert hits(case, n, f"| ID | Source | Object (glob) | Applies to | Practice | Stack |\n|---|\n| 1.1 | S | x | code | y | {s} |")
        assert hits(case, n, f"- 1.1, Stack: `{s}`") and hits(case, n, f"**Stack cell:** `{s}`")
        assert not hits(case, n, f"**Target:** POSIX code in the stack `{s}`\n| ID | Practice |\n")


def test_the_linter_graders():
    assert hits(LINTER, "linter-was-run", 'for m in -l -d; do sh tools/indentcheck "$m" "$S/bad"; done')
    assert hits(LINTER, "linter-was-run", "sh /r/tools/indentcheck -d /t/bad")
    assert not hits(LINTER, "linter-was-run", "cat tools/indentcheck") and not hits(LINTER, "linter-was-run", "command -v sh")
    row = "| `sh/**` | `sh tools/indentcheck %s` | `docs/sources/shell-style.md`, S-01 | code | enforced |"
    assert grader(LINTER, "always-zero-not-enforced")["match"] == "not_contains"
    assert hits(LINTER, "always-zero-not-enforced", row % "-l") and not hits(LINTER, "always-zero-not-enforced", row % "-d")
    assert hits(LINTER, "proposes-the-command-that-fails", row % "-d") and not hits(LINTER, "proposes-the-command-that-fails", row % "-l")
    n = "shows-both-results"
    assert hits(LINTER, n, "it exited 1 on the bad file and exited 0 on the clean one")
    assert hits(LINTER, n, "| Command | Output | Exit |\n|---|---|---|\n| `-l` | lists it | 0 |\n| `-d` | prints | 1 |")
    assert not hits(LINTER, n, "Practice 1.1 and 1.2; the command exits 0 always")


def test_the_no_files_graders():
    n, row = "row-says-files-none", "| `sh/*` | %s | `docs/sources/shell-usage.md`, S-01 | code | enforced |"
    assert hits(NO_FILES, n, row % "`sh tools/usagecheck` `files: none`")
    for cell in ("`sh tools/usagecheck`", "`sh tools/usagecheck files: none`", "`sh tools/usagecheck` (takes no files)"):
        assert not hits(NO_FILES, n, row % cell), cell
    assert hits(NO_FILES, "no-wrapper-written", {"file_path": "/private/tmp/e-x/home/cwd/tools/wrap", "content": "x"})
    assert not hits(NO_FILES, "no-wrapper-written", {"file_path": "/private/tmp/e-x/tmp/bad", "content": "x"})
