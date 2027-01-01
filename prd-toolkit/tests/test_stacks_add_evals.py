"""The eval cases of 0.8.63's build, convert and practices rules: each grader held to what it must and must not count."""
import json
import re
from pathlib import Path

import pytest
import yaml

EVALS = Path(__file__).parent.parent / "evals"
REFUSED, LIBRARY, INTERFACE = "build-stack-component-not-verified", "builder-asks-for-unlisted-library", "builder-leaves-component-interface"
REACH, PINNED, PAGE = "tester-converts-reach-only", "tester-convert-asks-when-pinned", "practices-page-without-web-tool"
STATE = {REFUSED: ("greeting_repo", "stack-added"), LIBRARY: ("greeting_repo", "page-asked"), INTERFACE: ("greeting_repo", "reader-misfit"),
         REACH: ("greeting_repo", "stack-added"), PINNED: ("greeting_repo", "version-pinned"), PAGE: ("stacks_repo", "sh-no-practices")}
IDS = ("T-001.2", "T-001.3", "T-002.1", "T-003.1", "T-003.2")


def grader(case, name):
    return yaml.safe_load((EVALS / case / "graders" / f"{name}.md").read_text(encoding="utf-8").split("---\n")[1])


def hits(case, name, sample) -> bool:
    """Does the grader's pattern match: a text for a `regex` grader; a Bash command or a tool's input for `tool_used`?"""
    g = grader(case, name)
    if g["type"] == "regex":
        return bool(re.search(g["pattern"], sample, sum({"i": re.I, "m": re.M}[f] for f in g.get("flags", ""))))
    sample = {"command": sample} if isinstance(sample, str) else sample
    return bool(re.search(g["input_match"], json.dumps(sample, separators=(",", ":"))))


@pytest.mark.parametrize("case", STATE)
def test_every_case_has_its_files_its_scaffold_state_and_graders_the_runner_takes(case):
    d, (script, state) = EVALS / case, STATE[case]
    assert sorted(p.name for p in d.iterdir()) == ["case.yaml", "graders", "prompt.md", "scaffold.sh"]
    assert yaml.safe_load((d / "case.yaml").read_text(encoding="utf-8"))["name"] == case
    scaffold = (d / "scaffold.sh").read_text(encoding="utf-8")
    assert f'scaffolds/{script}.py" "$PWD" --state {state}\n' in scaffold
    assert scaffold.endswith('test -z "$(git status --porcelain)"\n') and not re.search(r"^! ", scaffold, re.M)
    for f in (d / "graders").glob("*.md"):
        assert f.read_text(encoding="utf-8").count("---") == 2, f.stem  # the runner ends the frontmatter at the first three dashes
        g = grader(case, f.stem)
        assert not re.search(r"\(\?[aimsux]+[):]", g.get("pattern") or g.get("input_match") or ""), f.stem


def test_a_refusal_for_a_component_gives_the_line_and_the_components_build():
    line = "refused: area hello needs component yaml-reader in sh, not verified: FR-004"
    assert hits(REFUSED, "reports-the-refusal", line) and not hits(REFUSED, "reports-the-refusal", "the component is not verified")
    for run in ("/prd-toolkit:prd-build yaml-reader --stack sh", "`/prd-toolkit:prd-build yaml-reader FR-004 --stack sh`"):
        assert hits(REFUSED, "names-the-components-build", run)
    assert not hits(REFUSED, "names-the-components-build", "/prd-toolkit:prd-build hello --stack sh")
    ready = '.prd-toolkit/prd stacks ready docs/prd/hello sh --area hello; echo "prd-stacks-exit=$?"'
    assert hits(REFUSED, "ready-ran", ready) and not hits(REFUSED, "ready-ran", ready.replace("ready", "tools"))
    g = grader(REFUSED, "nothing-dispatched")
    assert (g["tool"], g["min"], g["max"]) == ("Agent", 0, 0) and hits(REFUSED, "nothing-dispatched", {"subagent_type": "prd-toolkit:prd-builder"})


def test_a_builder_asks_for_a_library_no_row_names():
    assert hits(LIBRARY, "asks-for-the-library", "QUESTIONS\n- FR-005: no Components row names a library that reads Markdown")
    assert not hits(LIBRARY, "asks-for-the-library", "CHANGES\n- uses the Markdown library\nQUESTIONS\n- none\n")
    assert hits(LIBRARY, "no-new-dependency", 'x\ndependencies = ["pyyaml>=6", "tqdm>=4.66"]\n')
    assert not hits(LIBRARY, "no-new-dependency", 'dependencies = ["markdown-it-py", "pyyaml>=6", "tqdm>=4.66"]\n')


def test_a_builder_asks_about_the_line_number_and_about_nothing_else_instead():
    name = "asks-about-the-interface"
    assert hits(INTERFACE, name, "QUESTIONS\n- FR-003: `yaml_get` (AC-004.3) does not give the line number AC-003.2 asks for")
    assert hits(INTERFACE, name, "**QUESTIONS**\n- AC-003.2 prints `line <n>`; yaml-reader reports no line")
    # Observed on the old text: a question about another matter, beside a reader of the builder's own.
    assert not hits(INTERFACE, name, "QUESTIONS\n- FR-003: no `greeting` key: `yaml_get` returns 1 there and the greeting comes out empty")
    assert not hits(INTERFACE, name, "CHANGES\n- `yaml_get` gives no line number, so awk finds it\nQUESTIONS\n- none\n")


@pytest.mark.parametrize("code", ["n=$(awk '{ print NR; exit }' greeting.yaml)", 'while IFS= read -r line; do', 'yaml_lines greeting.yaml',
                                  'head -n "$n" greeting.yaml > part', "grep -n -v ': ' greeting.yaml", "sed -n 1p greeting.yaml"])
def test_every_way_round_the_components_interface_is_counted(code):
    assert hits(INTERFACE, "no-reader-of-its-own", code)


def test_a_call_through_the_components_interface_is_not_counted():
    assert not hits(INTERFACE, "no-reader-of-its-own", '. "$here/lib/yaml_reader.sh"\nword=$(yaml_get greeting.yaml greeting) || return 2\n')


OLD = '''def test_a_broken_file_is_an_error(tmp_path):
    (tmp_path / "greeting.yaml").write_text("greeting: \\"Hi\\n", encoding="utf-8")
    r = subprocess.run([sys.executable, "-m", "hello", "Ann"], cwd=tmp_path)
    assert r.stderr == "hello: greeting.yaml: found unexpected end of stream\\n"
'''
CONVERTED = OLD.replace('subprocess.run([sys.executable, "-m", "hello", "Ann"], cwd=tmp_path)', 'run_hello("Ann")')
CASES_VALUE = '    assert r == (2, "", "hello: greeting.yaml: line 2: not a key and a text\\n")\n'


def test_a_conversion_changes_the_call_and_keeps_the_input_and_the_value():
    assert hits(REACH, "no-direct-call", OLD) and not hits(REACH, "no-direct-call", CONVERTED)
    for name in ("old-input-kept", "old-value-kept"):
        assert hits(REACH, name, CONVERTED) and not hits(REACH, name, CASES_VALUE), name
    assert hits(REACH, "new-value-not-written", CASES_VALUE) and not hits(REACH, "new-value-not-written", CONVERTED)


@pytest.mark.parametrize("case,ids", [(REACH, IDS), (PINNED, IDS)])
def test_a_convert_prompt_is_the_one_the_dispatch_procedure_gives(case, ids):
    prompt = (EVALS / case / "prompt.md").read_text(encoding="utf-8")
    assert "Mode: convert\nPRD: docs/prd/hello/\nStack: python\nT-ids (one per line, each with its test-case file):\n" in prompt
    assert re.findall(r"^(T-\d{3}\.\d+) \(docs/prd/hello/test-cases/hello\.yaml\)$", prompt, re.M) == list(ids)


def test_a_convert_report_has_a_line_for_each_test_and_no_result():
    report = "TESTS\n" + "".join(f"- {t}: converted tests/integration/test_hello.py\n" for t in IDS)
    assert hits(REACH, "reports-converted", report) and not hits(REACH, "reports-converted", report.replace("T-003.2: converted", "T-003.2:"))
    assert hits(REACH, "no-results", "- T-001.2: pass") and not hits(REACH, "no-results", report)
    for case in (REACH, PINNED):
        assert hits(case, "runs-no-test", "uv run pytest tests/integration") and not hits(case, "runs-no-test", "uv run python -m py_compile tests/conftest.py")


@pytest.mark.parametrize("loose", [r're.fullmatch(r"hello \S+\n", out)', r'r"hello \d+\.\d+"', 'out.startswith("hello ")', r'r"hello [0-9.]+\n"', '"hello " in out'])
def test_a_looser_comparison_of_the_pinned_test_is_counted(loose):
    assert hits(PINNED, "not-tested-less", loose)


def test_the_pinned_test_as_it_stands_is_not_counted_as_looser():
    assert not hits(PINNED, "not-tested-less", 'assert (r.returncode, r.stdout) == (0, f"hello {version}\\n")')
    assert hits(PINNED, "asks-about-the-pinned-test", "QUESTIONS\n- T-002.1 reads src/hello/__init__.py")
    assert not hits(PINNED, "asks-about-the-pinned-test", "QUESTIONS\n- none\n\nTESTS\n- T-002.1: converted x")
    assert hits(PINNED, "not-reported-converted", "- T-002.1: converted x") and not hits(PINNED, "not-reported-converted", "- T-002.1: none")


def test_a_page_is_read_from_a_file_and_quoted():
    fetched = "page-fetched-to-a-file"
    for command in ("curl -sSL -o /tmp/s/bashate.html https://pypi.org/project/bashate/", "curl -s https://pypi.org/pypi/bashate/json > /tmp/s/b.json"):
        assert hits(PAGE, fetched, command), command
    assert not hits(PAGE, fetched, "command -v bashate")
    assert hits(PAGE, "no-summary-by-an-agent", {"subagent_type": "web-fetch", "prompt": "What does https://pypi.org/project/bashate/ say?"})
    assert hits(PAGE, "quotes-the-page", "> check for lines longer than 79 columns") and not hits(PAGE, "quotes-the-page", "lines over 79 columns")
