"""The stacks library (prdlint/stacks.py): the project's main stack, an area's main stack, and what a stack file holds."""
import os
import re
import subprocess
from pathlib import Path

import pytest
import yaml

from prdlint import context, model, stacks

FIXTURES = Path(__file__).resolve().parents[2] / "docs/prd/prd-toolkit/contracts/fixtures"

MAIN_STACK_LINE = "- Main stack: python\n"
PRD_MD = f"""---
prd: orders
version: 1.0.0
status: Approved
owner: Sample Owner
updated: 2026-12-27
---

# Orders service

## 1. Metadata & stack

- Language: Python 3.12
{MAIN_STACK_LINE}
## 2. Summary & goals

The orders service imports order files.
"""


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="")


def _feature(title: str, target: str, fr: str) -> str:
    """A features file: its level-1 heading, an optional Target: line, then its first requirement."""
    return f"# {title}\n\n{target}### {fr} A requirement\nStatus: approved\n"


def _main_stacks(folder: Path) -> list:
    prd = model.load(folder)
    return [stacks.project_main(prd)] + [stacks.main_stack(prd, area) for area in ("api", "import", "reports", "nfr")]


def test_an_areas_main_stack_is_its_target_lines_stack_else_the_projects(tmp_path):
    """@prd T-570.1"""
    folder = tmp_path / "docs/prd/orders"
    _write(folder / "prd.md", PRD_MD)
    _write(folder / "features/api.md", _feature("API", "Target: stack go\n\n", "FR-001"))
    _write(folder / "features/import.md", _feature("Import", "", "FR-002"))
    _write(folder / "features/reports.md", _feature("Reports", "Target: stack Go\n\n", "FR-003"))

    assert _main_stacks(folder) == ["python", "go", "python", "python", "python"]
    prd = model.load(folder)
    # reports' Target: line is malformed, since Go is no stack name: the area takes the project's main stack
    assert sorted(prd.targets) == ["api"]
    assert prd.profile_problems == [("features/reports.md", 3, model.TARGET_GRAMMAR)]

    assert PRD_MD.count(MAIN_STACK_LINE) == 1
    _write(folder / "prd.md", PRD_MD.replace(MAIN_STACK_LINE, ""))
    assert _main_stacks(folder) == [None, "go", None, None, None]


def _orders(folder: Path) -> Path:
    """Fixture lint-cli/orders, each key's text written to folder/<key>."""
    for rel, text in yaml.safe_load((FIXTURES / "lint-cli/orders.yaml").read_text(encoding="utf-8")).items():
        _write(folder / rel, text)
    return folder


def _edit(path: Path, old: str, new: str) -> None:
    text = path.read_text(encoding="utf-8")
    assert text.count(old) == 1, f"{path.name}: expected exactly one {old!r}"
    _write(path, text.replace(old, new))


def test_load_gives_each_configured_stack_and_no_stack_without_a_stacks_folder(tmp_path):
    """@prd T-572.8"""
    texts = yaml.safe_load((FIXTURES / "stacks/texts.yaml").read_text(encoding="utf-8"))
    first = _orders(tmp_path / "first/docs/prd/orders")
    _edit(first / "prd.md", "---\nprd: orders\n", "---\nformat: 3\nprd: orders\n")
    _edit(first / "prd.md", "- Language: Python 3.12\n", "- Language: Python 3.12\n- Main stack: python\n")
    _write(first / "stacks/python.md", texts["python"])
    _write(first / "stacks/go.md", texts["go"])

    found, findings = stacks.load(model.load(first))
    assert findings == []
    assert sorted(found) == ["go", "python"]
    python, go = found["python"], found["go"]
    assert (python.name, go.name) == ("python", "go")

    assert list(python.deliverables) == ["code"]
    assert (python.deliverables["code"].name, python.deliverables["code"].step) == ("code", None)
    assert list(go.deliverables) == ["binary-linux-amd64"]
    binary = go.deliverables["binary-linux-amd64"]
    assert (binary.name, binary.step, binary.output, binary.runs_on) == (
        "binary-linux-amd64", "GOOS=linux GOARCH=amd64 go build -o dist/orders ./cmd/orders", "go/dist/orders", "Linux on Intel")

    assert go.profile["Language"] == "Go 1.27 or later"
    assert go.areas == {"import": ["go/cmd/orders/**", "go/internal/**"]}
    assert list(go.built) == ["FR-001"]
    row = go.built["FR-001"]
    assert (row.status, row.digest, row.commit) == ("verified", "9c1e04a77b2f", "4b57c73b")
    assert python.areas == {} and python.built == {}

    second = _orders(tmp_path / "second/docs/prd/orders")
    assert stacks.load(model.load(second)) == ({}, [])


def _stacked(folder: Path) -> Path:
    """Fixture lint-cli/orders as a format-3 PRD: `- Main stack: python` in section 1 and the two stack files."""
    texts = yaml.safe_load((FIXTURES / "stacks/texts.yaml").read_text(encoding="utf-8"))
    _orders(folder)
    _edit(folder / "prd.md", "---\nprd: orders\n", "---\nformat: 3\nprd: orders\n")
    _edit(folder / "prd.md", "- Language: Python 3.12\n", "- Language: Python 3.12\n- Main stack: python\n")
    _write(folder / "stacks/python.md", texts["python"])
    _write(folder / "stacks/go.md", texts["go"])
    return folder


def _set_line(path: Path, number: int, old: str, new: list[str]) -> None:
    """Line `number` of the file, which is `old`, becomes the lines of `new`."""
    lines = path.read_text(encoding="utf-8").split("\n")
    assert lines[number - 1] == old, f"{path.name}: line {number} is {lines[number - 1]!r}"
    lines[number - 1:number] = new
    _write(path, "\n".join(lines))


PYTHON_ROW = "| python | python | code | uv and Python 3.12 |"
GO_ROW = "| go | go | binary-linux-amd64 | Linux on Intel; the areas not yet in Go need Python |"
VARIANTS = ["", "## Variants", "", "| Variant | Stack | Deliverables | Needs |", "|---|---|---|---|", PYTHON_ROW, GO_ROW]


def _read_variants(folder: Path) -> list[tuple]:
    """Each variant of the folder's PRD, the model loaded again, as its name, stack, deliverables, needs and line."""
    return [(v.name, v.stack, v.deliverables, v.needs, v.line) for v in stacks.variants(model.load(folder))]


def test_variants_gives_one_variant_for_each_row_without_a_finding_and_none_without_the_section(tmp_path):
    """@prd T-578.10"""
    folder = _stacked(tmp_path / "first/docs/prd/orders")
    operations = folder / "operations.md"
    text = operations.read_text(encoding="utf-8")
    assert text.endswith("\n") and text.count("\n") == 47  # the fixture's operations.md has 47 lines
    _write(operations, text + "".join(line + "\n" for line in VARIANTS))
    lines = operations.read_text(encoding="utf-8").split("\n")
    assert (lines[52], lines[53]) == (PYTHON_ROW, GO_ROW)  # lines 53 and 54

    python = ("python", "python", ["code"], "uv and Python 3.12", 53)
    go = ("go", "go", ["binary-linux-amd64"], "Linux on Intel; the areas not yet in Go need Python", 54)
    assert _read_variants(folder) == [python, go]

    _set_line(operations, 54, GO_ROW, ["| go | rust | binary-linux-amd64 | Linux on Intel |"])
    assert _read_variants(folder) == [python]  # the row of go gives a finding: rust is no stack of the PRD

    operations.unlink()
    assert stacks.variants(model.load(folder)) == []

    second = _orders(tmp_path / "second/docs/prd/orders")  # its operations.md holds no Variants section
    assert stacks.variants(model.load(second)) == []


def test_a_digest_is_of_the_block_and_its_test_cases_and_of_no_status_or_source_line(tmp_path):
    """@prd T-575.1"""
    folder = _stacked(tmp_path / "docs/prd/orders")
    prd = model.load(folder)
    assert stacks.digest(prd, "FR-001", "go") == "2f0f47ea780c"
    assert stacks.digest(prd, "UJ-01", "go") == "9ffd424dcfd0"  # no Tests: line: the block's part alone

    _set_line(folder / "features/import.md", 4, "Status: live (since 1.0.0)",
              ["Status: verified", "Source: src/orders/importer.py:12 @4b57c73b", "  src/orders/rows.py:3 @4b57c73b"])
    assert stacks.digest(model.load(folder), "FR-001", "go") == "2f0f47ea780c"


def test_a_digest_takes_the_test_cases_in_the_order_of_their_numbers_and_a_missing_one_as_empty(tmp_path):
    """@prd T-575.2"""
    folder = _stacked(tmp_path / "docs/prd/orders")
    _set_line(folder / "features/import.md", 16,
              "Tests: T-001.1 [integration], T-001.2 [integration], T-001.3 [unit], T-001.4 [acceptance]  (test-cases/import.yaml)",
              ["Tests: T-001.10 [integration], T-001.1 [integration], T-001.2 [integration], T-001.3 [unit], "
               "T-001.4 [acceptance], T-001.9 [integration]  (test-cases/import.yaml)"])
    cases = folder / "test-cases/import.yaml"
    _write(cases, cases.read_text(encoding="utf-8") + "T-001.10:\n  ac: AC-001.2\n")
    assert stacks.digest(model.load(folder), "FR-001", "go") == "970172ddc31c"

    cases.unlink()  # no test-case file: every T-id's part is empty
    assert stacks.digest(model.load(folder), "FR-001", "go") == "366efb3913b0"


def test_a_digest_reads_carriage_returns_as_line_feeds_and_drops_trailing_white_space(tmp_path):
    """@prd T-575.3"""
    folder = _stacked(tmp_path / "docs/prd/orders")
    for rel in ("features/import.md", "test-cases/import.yaml"):
        lines = (folder / rel).read_bytes().decode("utf-8").split("\n")
        crlf = "".join((line + " \t" if line else "") + "\r\n" for line in lines[:-1]) + lines[-1] + "\r\n\r"
        (folder / rel).write_bytes(crlf.encode("utf-8"))
    assert (folder / "features/import.md").read_bytes().startswith(b"# Import \t\r\n\r\n### FR-001 Import an orders file \t\r\n")

    assert stacks.digest(model.load(folder), "FR-001", "go") == "2f0f47ea780c"


S0_DIGEST = "2f0f47ea780c"  # the digest of FR-001 in the folder as _stacked writes it (T-575.1)
STATUS_LINE = "Status: live (since 1.0.0)"  # line 4 of features/import.md
CASE_LINE = "    output: {status: ok, inserted: 1, skipped: 1}"  # line 29 of the test-case file, a line of T-001.2
CASE_LINE_CHANGED = "    output: {status: ok, inserted: 2, skipped: 0}"
TWELVE_HEX = re.compile(r"[0-9a-f]{12}")


def test_a_heading_line_inside_a_fenced_code_block_does_not_end_the_blocks_part(tmp_path):
    """@prd T-575.4"""
    folder = _stacked(tmp_path / "docs/prd/orders")
    _set_line(folder / "features/import.md", 4, STATUS_LINE, [STATUS_LINE, "```", "# import one file", "```"])
    first = stacks.digest(model.load(folder), "FR-001", "go")

    _set_line(folder / "test-cases/import.yaml", 29, CASE_LINE, [CASE_LINE_CHANGED])
    second = stacks.digest(model.load(folder), "FR-001", "go")

    assert TWELVE_HEX.fullmatch(first) and TWELVE_HEX.fullmatch(second)
    assert first != S0_DIGEST
    assert first != second  # the Tests: line after the fenced `# ` line still names T-001.2


def test_a_digest_reads_the_test_cases_from_the_file_the_tests_line_names(tmp_path):
    """@prd T-575.5"""
    folder = _stacked(tmp_path / "docs/prd/orders")
    (folder / "test-cases/import.yaml").rename(folder / "test-cases/importer.yaml")
    tests_line = "Tests: T-001.1 [integration], T-001.2 [integration], T-001.3 [unit], T-001.4 [acceptance]  "
    _set_line(folder / "features/import.md", 16, tests_line + "(test-cases/import.yaml)",
              [tests_line + "(test-cases/importer.yaml)"])
    first = stacks.digest(model.load(folder), "FR-001", "go")

    _set_line(folder / "test-cases/importer.yaml", 29, CASE_LINE, [CASE_LINE_CHANGED])
    second = stacks.digest(model.load(folder), "FR-001", "go")

    assert not (folder / "test-cases/import.yaml").exists()
    assert TWELVE_HEX.fullmatch(first) and TWELVE_HEX.fullmatch(second)
    assert first != second


def test_a_line_of_spaces_after_a_status_line_stays_in_the_blocks_part_as_an_empty_line(tmp_path):
    """@prd T-575.6"""
    folder = _stacked(tmp_path / "docs/prd/orders")
    _set_line(folder / "features/import.md", 4, STATUS_LINE, [STATUS_LINE, "   "])
    first = stacks.digest(model.load(folder), "FR-001", "go")

    _set_line(folder / "features/import.md", 5, "   ", [""])
    second = stacks.digest(model.load(folder), "FR-001", "go")

    assert TWELVE_HEX.fullmatch(first)
    assert first == second
    assert first != S0_DIGEST  # the line is no continuation line of the Status: line


TESTS_LINE = "Tests: T-001.1 [integration], T-001.2 [integration], T-001.3 [unit], T-001.4 [acceptance]  (test-cases/import.yaml)"


def _digests(folder: Path, *names: str) -> list[str]:
    """The digest of FR-001 in each of those stacks, the model loaded again."""
    prd = model.load(folder)
    return [stacks.digest(prd, "FR-001", name) for name in names]


def _append(path: Path, text: str) -> None:
    _write(path, path.read_text(encoding="utf-8") + text)


def test_a_digest_in_a_stack_leaves_out_the_test_cases_whose_stacks_list_does_not_name_it(tmp_path):
    """@prd T-575.7"""
    texts = _texts()
    folder = _stacked(tmp_path / "docs/prd/orders")
    cases = folder / "test-cases/import.yaml"
    assert _digests(folder, "go", "python", "rust") == [S0_DIGEST] * 3  # no case holds a `stacks` key

    _set_line(folder / "features/import.md", 16, TESTS_LINE, [texts["l_tests_5"]])
    _append(cases, texts["case_python"])
    assert _digests(folder, "go", "python", "rust") == [S0_DIGEST, "c97d7e4d46b4", S0_DIGEST]

    _set_line(cases, 75, "  stacks: [python]", ["  stacks: [go]"])
    assert _digests(folder, "go", "python", "rust") == ["6e76a33774c8", S0_DIGEST, S0_DIGEST]


TESTS_TWO_LINES = ["Tests: T-001.1 [integration], T-001.2 [integration], T-001.3 [unit], T-001.4 [acceptance],",
                   "  T-001.5 [integration]  (test-cases/import.yaml)"]
TESTS_FIRST = ("Tests: T-001.5 [integration], T-001.1 [integration], T-001.2 [integration], T-001.3 [unit], "
               "T-001.4 [acceptance]  (test-cases/import.yaml)")


def test_a_digest_in_a_stack_takes_a_left_out_entry_off_the_tests_field_with_its_comma(tmp_path):
    """@prd T-575.8"""
    folder = _stacked(tmp_path / "first/docs/prd/orders")
    _append(folder / "test-cases/import.yaml", _texts()["case_python"])
    _set_line(folder / "features/import.md", 16, TESTS_LINE, TESTS_TWO_LINES)
    # an entry on a line of its own leaves with the comma before it and that line's start
    assert _digests(folder, "go", "python") == [S0_DIGEST, "ab2a356684a5"]

    lines = (folder / "features/import.md").read_text(encoding="utf-8").split("\n")
    assert lines[15:17] == TESTS_TWO_LINES
    lines[15:17] = [TESTS_FIRST]
    _write(folder / "features/import.md", "\n".join(lines))
    # a first entry leaves with the comma and the space after it
    assert _digests(folder, "go", "python") == [S0_DIGEST, "440e5c7f05ad"]

    second = _stacked(tmp_path / "second/docs/prd/orders")
    _set_line(second / "test-cases/import.yaml", 20, "  ac: AC-001.2", ["  ac: AC-001.2", "  stacks: [python]"])
    # go's field is `Tests: T-001.1 [integration], T-001.3 [unit], T-001.4 [acceptance]  (test-cases/import.yaml)`,
    # and its text has no part for T-001.2
    assert _digests(second, "go", "python") == ["78b4c217f478", "a0782643e4a7"]


def test_digest_answers_for_any_stack_name_and_raises_type_error_without_one(tmp_path):
    """@prd T-575.9"""
    texts = _texts()
    folder = _stacked(tmp_path / "docs/prd/orders")
    cases = folder / "test-cases/import.yaml"
    _set_line(folder / "features/import.md", 16, TESTS_LINE, [texts["l_tests_5"]])
    _append(cases, texts["case_rust"])
    # the folder configures neither rust nor ada
    assert _digests(folder, "go", "python", "rust", "ada") == [S0_DIGEST, S0_DIGEST, "0a64f97e8632", S0_DIGEST]

    _set_line(cases, 75, "  stacks: [rust]", ["  stacks: go"])
    assert _digests(folder, "go", "python") == ["2f23ff27102a"] * 2  # a value that is no list leaves the case in

    with pytest.raises(TypeError):
        stacks.digest(model.load(folder), "FR-001")


def _requirement(items: list, ident: str) -> list[str]:
    """The lines of the pack's one Requirements item of that ID."""
    (item,) = [i for i in items if i.part == "Requirements" and i.id == ident]
    return item.text.split("\n")


def test_build_pack_takes_a_stack_and_gives_a_block_its_status_in_it(tmp_path):
    """@prd T-581.27"""
    texts = yaml.safe_load((FIXTURES / "stacks/texts.yaml").read_text(encoding="utf-8"))
    folder = _stacked(tmp_path / "docs/prd/orders")
    _set_line(folder / "stacks/go.md", 25, "| FR-001 | verified | 9c1e04a77b2f | 4b57c73b |", [texts["l_built_now"]])
    prd = model.load(folder)
    written = "Status: live (since 1.0.0)"

    in_go = context.build_pack(prd, "import", None, stack="go")
    assert "Status: verified" in _requirement(in_go, "FR-001")
    assert not any(written in item.text.split("\n") for item in in_go)

    plain = context.build_pack(prd, "import", None)
    assert plain == context.build_pack(prd, "import", None, stack=None)
    assert written in _requirement(plain, "FR-001")

    with pytest.raises(context.ContextError) as refused:
        context.build_pack(prd, None, None, stack="go")
    assert str(refused.value) == "--stack needs --area"


def _texts() -> dict:
    return yaml.safe_load((FIXTURES / "stacks/texts.yaml").read_text(encoding="utf-8"))


def _leveled(folder: Path) -> Path:
    """Fixture lint-cli/orders as a format-3 PRD whose second stack has levels: `- Main stack: python` in section 1,
    stacks/python.md with a Subject line and stacks/go.md with a Levels table and every Profile line a build reads."""
    texts = _texts()
    _orders(folder)
    _edit(folder / "prd.md", "---\nprd: orders\n", "---\nformat: 3\nprd: orders\n")
    _edit(folder / "prd.md", "- Language: Python 3.12\n", "- Language: Python 3.12\n- Main stack: python\n")
    _write(folder / "stacks/python.md", texts["python_subject"])
    _write(folder / "stacks/go.md", texts["go_levels"])
    return folder


def test_load_gives_a_stack_its_levels_and_none_without_a_levels_section(tmp_path):
    """@prd T-582.12"""
    first = _leveled(tmp_path / "first/docs/prd/orders")
    found, _ = stacks.load(model.load(first))
    go = found["go"].levels
    assert list(go) == ["unit", "integration"]
    assert (go["unit"].command, go["unit"].timeout, go["unit"].line) == ("go test -C go ./...", None, 16)
    assert (go["integration"].command, go["integration"].timeout, go["integration"].line) == (
        "pytest tests/integration --stack go", None, 17)
    assert found["python"].levels is None

    second = _stacked(tmp_path / "second/docs/prd/orders")
    found, _ = stacks.load(model.load(second))
    assert found["go"].levels is None
    assert found["python"].levels is None


def test_load_gives_a_stack_the_profile_lines_a_build_reads(tmp_path):
    """@prd T-583.12"""
    folder = _leveled(tmp_path / "docs/prd/orders")
    found, _ = stacks.load(model.load(folder))
    go, python = found["go"], found["python"]

    assert go.tools == ["go", "gofmt"]
    assert go.subject == "the command `go/bin/orders`"
    assert go.build == "go build -C go -o bin/orders ./cmd/orders"
    assert go.test_roots == ["go/"]
    assert go.runner_setup == ["go version"]

    assert python.tools == []
    assert python.subject == "the import job `import_orders`, and the API at the Base URL of the environment"
    assert python.build is None
    assert python.test_roots is None
    assert python.runner_setup == []


def test_load_gives_a_stack_the_reason_of_its_practices_line_and_none_for_a_line_lint_reports(tmp_path):
    """@prd T-583.14"""
    texts, got = _texts(), []
    for key in ("l_practices_bare", "l_practices_empty", "l_practices_yes", "l_practices_more", "l_practices_spike"):
        folder = _two_areas(tmp_path / key / "docs/prd/orders")
        setup = "- Runner setup: `go version`"
        _set_line(folder / "stacks/go.md", 10, setup, [setup, texts[key]])
        found, _ = stacks.load(model.load(folder))
        got.append((found["go"].no_practices, found["python"].no_practices))
    assert got == [(None, None), (None, None), (None, None), (None, None), ("a throwaway spike", None)]


def test_builds_says_whether_a_stack_builds_an_area(tmp_path):
    """@prd T-584.1"""
    prd = model.load(_leveled(tmp_path / "first/docs/prd/orders"))
    pairs = [("python", "import"), ("go", "import"), ("python", "api"), ("go", "api"), ("python", "nfr"),
             ("go", "nfr"), ("rust", "import"), ("go", "billing")]
    assert [stacks.builds(prd, stack, area) for stack, area in pairs] == [
        True, True, True, False, True, False, False, False]

    plain = model.load(_orders(tmp_path / "second/docs/prd/orders"))  # no stacks folder: no stack builds an area
    assert [stacks.builds(plain, stack, "import") for stack in ("python", "go")] == [False, False]


def test_builders_lists_the_main_stack_first_and_then_the_stacks_that_list_the_area(tmp_path):
    """@prd T-584.2"""
    first = _leveled(tmp_path / "first/docs/prd/orders")
    _write(first / "stacks/ada.md", _texts()["ada"])
    prd = model.load(first)
    assert stacks.builders(prd, "import") == ["python", "ada", "go"]
    assert stacks.builders(prd, "api") == ["python", "ada"]
    assert stacks.builders(prd, "nfr") == ["python"]

    plain = model.load(_orders(tmp_path / "second/docs/prd/orders"))
    assert stacks.builders(plain, "import") == []


def test_commands_gives_a_stack_its_harness_commands_by_level(tmp_path):
    """@prd T-584.3"""
    folder = _leveled(tmp_path / "docs/prd/orders")
    prd = model.load(folder)

    python = stacks.commands(prd, "python")  # the project's main stack: the levels of testing.md
    assert list(python) == ["unit", "integration", "component", "system", "e2e", "acceptance", "smoke"]
    assert python["unit"] == "pytest tests/unit"
    assert python["acceptance"] == "python3 tools/acceptance_report.py"

    go = stacks.commands(prd, "go")
    assert list(go.items()) == [("unit", "go test -C go ./..."), ("integration", "pytest tests/integration --stack go")]
    assert stacks.commands(prd, "rust") == {}

    _set_line(folder / "stacks/go.md", 16, "| unit | `go test -C go ./...` |", [_texts()["l_lv_env"]])
    again = stacks.commands(model.load(folder), "go")  # the unit row's command is no simple command, so None
    assert list(again.items()) == [("integration", "pytest tests/integration --stack go")]


def test_roots_gives_a_stack_its_test_roots(tmp_path):
    """@prd T-584.4"""
    prd = model.load(_leveled(tmp_path / "first/docs/prd/orders"))
    assert stacks.roots(prd, "python") == ["tests/"]  # the test roots of testing.md, as written
    assert stacks.roots(prd, "go") == ["go/"]
    assert stacks.roots(prd, "rust") == []

    second = model.load(_stacked(tmp_path / "second/docs/prd/orders"))  # its stacks/go.md holds no Test roots line
    assert stacks.roots(second, "go") == []


def test_boundary_gives_the_globs_of_an_area_in_a_stack(tmp_path):
    """@prd T-584.5"""
    folder = _leveled(tmp_path / "docs/prd/orders")
    _append(folder / "stacks/go.md", _texts()["l_api"] + "\n")
    api = folder / "features/api.md"
    lines = api.read_text(encoding="utf-8").split("\n")
    _write(api, "\n".join(lines[:2] + ["Target: stack go", ""] + lines[2:]))
    pairs = [("go", "import"), ("go", "api"), ("python", "import"), ("rust", "import")]

    prd = model.load(folder)  # no adoption.md: api is a born area of stacks/go.md
    assert [stacks.boundary(prd, stack, area) for stack, area in pairs] == [
        ["go/cmd/orders/**", "go/internal/**"], ["go/internal/api/**"], None, None]

    _edit(folder / "prd.md", "Not applicable: new project.\n", "See adoption.md.\n")
    _write(folder / "adoption.md",
           f"# Adoption map\n\n| Area | State | Boundary |\n|---|---|---|\n{_texts()['a_api']}\n")
    prd = model.load(folder)  # with an adoption.md api is no born area: its row there gives its Boundary
    assert [stacks.boundary(prd, stack, area) for stack, area in pairs] == [
        ["go/cmd/orders/**", "go/internal/**"], ["src/orders/api/**"], None, None]


def test_applies_says_whether_a_test_case_applies_to_a_stack(tmp_path):
    """@prd T-585.7"""
    folder = _leveled(tmp_path / "docs/prd/orders")
    cases_file = folder / "test-cases/import.yaml"
    _set_line(cases_file, 2, "  ac: AC-001.1", ["  ac: AC-001.1", "  stacks: [python]"])
    _set_line(cases_file, 21, "  ac: AC-001.2", ["  ac: AC-001.2", "  stacks: go"])  # the ac: line of T-001.2
    prd = model.load(folder)
    cases = {case.id: case for case in prd.test_cases}
    one, two, three, api = cases["T-001.1"], cases["T-001.2"], cases["T-001.3"], cases["T-002.1"]
    assert (one.data["stacks"], two.data["stacks"]) == (["python"], "go")
    assert "stacks" not in three.data and "stacks" not in api.data

    pairs = [(one, "python"), (one, "go"), (two, "python"), (two, "go"), (three, "python"), (three, "go"),
             (api, "python"), (api, "go"), (three, "rust")]
    # two's value is no list, so it is read as no key; go does not build the area api; rust is no stack of the PRD
    assert [stacks.applies(prd, case, stack) for case, stack in pairs] == [
        True, False, True, True, True, True, True, False, False]


def _two_areas(folder: Path) -> Path:
    """`_leveled`, with a row of the area api as the last line of stacks/go.md: go lists the areas import and api,
    python stays the main stack of both, and the file holds 24 lines and no `## Built` section."""
    _leveled(folder)
    go = folder / "stacks/go.md"
    assert go.read_text(encoding="utf-8").count("\n") == 23
    _append(go, _texts()["l_api"] + "\n")
    return folder


def _with_components(folder: Path, key: str | None) -> Path:
    """`_two_areas` with the Components section texts.<key> at the end of stacks/go.md, whose first row is line 30, or
    with none for no key, and with go the main stack of the area api, a born area of that file."""
    _two_areas(folder)
    _append(folder / "stacks/go.md", _texts()[key] if key else "")
    _set_line(folder / "features/api.md", 2, "", ["", "Target: stack go", ""])
    return folder


def _components(rows: list) -> list[tuple]:
    return [(row.need, row.answer, row.where, row.areas, row.line) for row in rows]


def test_load_gives_a_stack_its_components_and_components_of_those_of_one_area(tmp_path):
    """@prd T-601.16"""
    pairs = [("go", "import"), ("go", "api"), ("go", "nfr"), ("python", "import"), ("rust", "import")]

    def read(key: str) -> tuple:
        prd = model.load(_with_components(tmp_path / key / "docs/prd/orders", key))
        found, _ = stacks.load(prd)
        assert found["python"].components is None
        return found["go"].components, [_components(stacks.components_of(prd, *pair)) for pair in pairs]

    arguments = ("parse arguments", "standard", "`flag`", ["import"], 30)
    html = ("write HTML", "library", "`github.com/example/html` v1.4.0", ["import", "api"], 31)
    yaml_row = ("read YAML", "component", "api", ["import"], 32)
    go, of = read("co_clean")
    assert _components(go) == [arguments, html, yaml_row]
    assert of == [[arguments, html, yaml_row], [html], [], [], []]

    go, _ = read("co_twice")
    assert [row.line for row in go] == [30, 31, 32]

    go, _ = read("co_two")
    assert [row.line for row in go] == [30, 31]

    go, of = read("co_fifth")
    assert go == []
    assert of == [[], [], [], [], []]


LIVE = "Status: live (since 1.0.0)"  # the Status: line of every block of fixture lint-cli/orders


def test_missing_tools_lists_each_tool_that_is_not_on_the_path_once_in_the_tools_lines_order(tmp_path):
    """@prd T-589.4"""
    folder = _leveled(tmp_path / "docs/prd/orders")
    _set_line(folder / "stacks/go.md", 6, "- Tools: `go` 1.27 or later, `gofmt`", [_texts()["l_tools_gone"]])
    prd = model.load(folder)

    assert stacks.missing_tools(prd, "go") == ["no-such-program-xyz", "no-such-program-abc"]  # git is on the PATH
    assert stacks.missing_tools(prd, "python") == []  # its file holds no Tools line
    assert stacks.missing_tools(prd, "rust") == []  # no stack of the PRD


def test_tool_problems_gives_the_lines_of_the_missing_and_the_old_tools_in_the_tools_lines_order(tmp_path, monkeypatch):
    """@prd T-589.14"""
    texts = _texts()
    folder = _leveled(tmp_path / "docs/prd/orders")
    _set_line(folder / "stacks/go.md", 6, "- Tools: `go` 1.27 or later, `gofmt`", [texts["l_tools_mixed"]])
    for name, key in (("jdk", "sh_jdk"), ("go", "sh_go_old")):
        _write(tmp_path / "tools" / name, texts[key])
        (tmp_path / "tools" / name).chmod(0o755)
    monkeypatch.setenv("PATH", f"{tmp_path / 'tools'}{os.pathsep}{os.environ['PATH']}")
    prd = model.load(folder)

    assert stacks.tool_problems(prd, "go", tmp_path) == [
        "missing: no-such-program-xyz", "old: go 1.25.4, needs 1.27"]  # jdk's 21 is new enough for 17
    assert stacks.tool_problems(prd, "python", tmp_path) == []  # its file holds no Tools line
    assert stacks.tool_problems(prd, "rust", tmp_path) == []  # no stack of the PRD


def test_not_ready_gives_the_reason_a_build_may_not_start_until_the_stack_has_built_or_has_a_practice(tmp_path):
    """@prd T-598.13"""
    texts = _texts()
    bare = _two_areas(tmp_path / "bare/docs/prd/orders")
    built = _two_areas(tmp_path / "built/docs/prd/orders")
    _append(built / "stacks/go.md", texts["built_one"])
    practiced = _two_areas(tmp_path / "practiced/docs/prd/orders")
    _write(practiced / "practices.md", texts["practices"] + texts["p_go"])

    prds = [model.load(folder) for folder in (bare, built, practiced)]
    assert [(stacks.not_ready(prd, "go", "import"), stacks.has_built(prd, "go")) for prd in prds] == [
        (["stack go has no approved practices; run /prd-toolkit:prd-practices for it, "
          "or record '- Practices: none (<reason>)' in stacks/go.md"], False),
        ([], True),
        ([], False)]
    assert stacks.has_built(prds[0], "rust") is False  # no stack of the PRD


def _with_reader(folder: Path, key: str | None) -> Path:
    """`_two_areas`, with the areas reader and lines, whose main stack is go and whose rows end the Areas table of
    stacks/go.md, and then the Components section texts.<key>, whose first row is line 32, or none for no key."""
    texts = _texts()
    _two_areas(folder)
    _append(folder / "stacks/go.md", f"{texts['l_reader']}\n{texts['l_lines']}\n{texts[key] if key else ''}")
    _write(folder / "features/reader.md", texts["reader"])
    _write(folder / "features/lines.md", texts["lines"])
    return folder


def test_not_ready_gives_a_reason_for_each_component_of_the_area_that_is_not_verified_in_the_stack(tmp_path):
    """@prd T-598.23"""
    first = _with_components(tmp_path / "first/docs/prd/orders", "co_clean")
    _set_line(first / "features/api.md", 24, LIVE, ["Status: built"])  # FR-003, in its area's main stack
    assert stacks.not_ready(model.load(first), "go", "import") == [
        "stack go has no approved practices; run /prd-toolkit:prd-practices for it, "
        "or record '- Practices: none (<reason>)' in stacks/go.md",
        "area import needs component api in go, not verified: FR-003"]

    # reader's FR-009 is removed and its FR-011 verified; go lists api and has built none of its blocks
    second = model.load(_with_reader(tmp_path / "second/docs/prd/orders", "co_chain"))
    assert {area: stacks.not_ready(second, "go", area) for area in ("import", "reader", "lines")} == {
        "import": ["area import needs component reader in go, not verified: FR-010",
                   "area import needs component api in go, not verified: UJ-01, FR-002, FR-003"],
        "reader": ["area reader needs component api in go, not verified: UJ-01, FR-002, FR-003",
                   "area reader needs component lines in go, not verified: FR-012"],
        "lines": []}


def test_undeployed_areas_are_the_components_whose_main_stack_is_not_the_projects(tmp_path):
    """@prd T-602.1"""
    def undeployed(folder: Path) -> set[str]:
        return stacks.undeployed_areas(model.load(folder))

    assert undeployed(_orders(tmp_path / "a/docs/prd/orders")) == set()  # no stacks folder
    assert undeployed(_with_components(tmp_path / "b/docs/prd/orders", None)) == set()  # no Components section
    assert undeployed(_with_components(tmp_path / "c/docs/prd/orders", "co_clean")) == {"api"}

    main = _two_areas(tmp_path / "d/docs/prd/orders")
    _append(main / "stacks/go.md", _texts()["co_clean"])
    assert undeployed(main) == set()  # api is a component of go, and its main stack is the project's

    # api, a component too, keeps python; lines is a component that only the component reader relies on
    assert undeployed(_with_reader(tmp_path / "e/docs/prd/orders", "co_chain")) == {"reader", "lines"}

    python = _with_reader(tmp_path / "f/docs/prd/orders", None)  # python, the project's main stack, has the table
    _append(python / "stacks/python.md",
            "\n## Areas\n\n| Area | Boundary |\n|---|---|\n| reader | `src/reader/**` |\n" + _texts()["co_reader"])
    assert undeployed(python) == {"reader"}


def test_to_build_lists_the_blocks_a_stack_has_still_to_build_area_by_area(tmp_path):
    """@prd T-590.7"""
    folder = _two_areas(tmp_path / "docs/prd/orders")
    _set_line(folder / "features/api.md", 10, LIVE, ["Status: removed (since 1.1.0)"])  # FR-002
    _set_line(folder / "features/api.md", 22, LIVE, ["Status: as-built"])  # FR-003
    _set_line(folder / "features/import.md", 4, LIVE, ["Status: approved"])  # FR-001
    prd = model.load(folder)

    # go lists both areas and has no Built row; the area api comes before the area import
    assert stacks.to_build(prd, "go") == [("UJ-01", "api", "not built"), ("FR-001", "import", "not built")]
    assert stacks.to_build(prd, "go", "import") == [("FR-001", "import", "not built")]
    assert stacks.to_build(prd, "go", "nfr") == []  # an area go does not build
    assert stacks.to_build(prd, "python") == [("FR-001", "import", "not built")]  # the main stack: its Status: line
    assert stacks.to_build(prd, "rust") == []  # no stack of the PRD


def test_in_force_lists_the_t_ids_of_the_test_cases_in_force_for_a_stack_in_the_order_of_their_numbers(tmp_path):
    """@prd T-591.4"""
    texts = _texts()
    folder = _two_areas(tmp_path / "docs/prd/orders")
    _append(folder / "stacks/go.md", texts["built_mix"])
    _set_line(folder / "features/import.md", 16, TESTS_LINE, [texts["l_tests_5"]])
    _append(folder / "test-cases/import.yaml", texts["case_python"])
    prd = model.load(folder)

    # FR-001 is verified in go and FR-003 built; FR-002 is behind; T-001.5 holds `stacks: [python]`
    assert stacks.in_force(prd, "go") == ["T-001.1", "T-001.2", "T-001.3", "T-001.4", "T-003.1", "T-003.2"]
    assert stacks.in_force(prd, "python") == [
        "T-001.1", "T-001.2", "T-001.3", "T-001.4", "T-001.5", "T-002.1", "T-002.2", "T-003.1", "T-003.2",
        "T-004.1", "T-004.2"]
    assert stacks.in_force(prd, "rust") == []  # no stack of the PRD


def test_record_refuses_each_id_once_writes_every_row_or_none_and_replaces_a_row_in_its_place(tmp_path):
    """@prd T-592.9"""
    prd_dir = _two_areas(tmp_path / "docs/prd/orders")
    go = prd_dir / "stacks/go.md"
    _append(go, _texts()["built_mix"])
    written = go.read_bytes()
    assert written.count(b"\n") == 32 and written.endswith(b"\n")
    prd = model.load(prd_dir)

    refused = stacks.record(prd_dir, prd, "go", "verified", "0a1b2c3d", ["FR-001", "NFR-004", "FR-999", "NFR-004"])
    assert refused == ["NFR-004: stack go does not list the area nfr", "FR-999 is not a requirement of this PRD"]
    assert go.read_bytes() == written

    with pytest.raises(ValueError):
        stacks.record(prd_dir, prd, "go", "live", "0a1b2c3d", ["FR-001"])
    assert go.read_bytes() == written

    assert stacks.record(prd_dir, prd, "go", "built", "0a1b2c3d", ["FR-002"]) == []
    before, after = written.split(b"\n"), go.read_bytes().split(b"\n")
    assert after[30] == b"| FR-002 | built | 2a91efdc1115 | 0a1b2c3d |"  # line 31, the row of FR-002
    assert len(after) == len(before) and after[:30] + after[31:] == before[:30] + before[31:]


def test_build_pack_takes_the_test_cases_its_stack_leaves_out_off_a_blocks_tests_field(tmp_path):
    """@prd T-594.11"""
    texts = _texts()
    folder = _leveled(tmp_path / "docs/prd/orders")
    _set_line(folder / "features/import.md", 16, TESTS_LINE, [texts["l_tests_6"]])
    _append(folder / "test-cases/import.yaml", texts["case_python"])  # T-001.5, stacks: [python]
    _append(folder / "test-cases/import.yaml", texts["case_go6"])  # T-001.6, stacks: [go]
    prd = model.load(folder)

    in_go = _requirement(context.build_pack(prd, "import", None, stack="go"), "FR-001")
    assert "Not for stack go: T-001.5" in in_go
    assert not any("T-001.5 [" in line for line in in_go)

    # without a stack, the pack's stack is the area's main stack
    plain = _requirement(context.build_pack(prd, "import", None), "FR-001")
    assert "Not for stack python: T-001.6" in plain
    assert not any("T-001.6 [" in line for line in plain)


def test_build_pack_gives_an_areas_components_and_their_requirements_to_an_implement_pack(tmp_path):
    """@prd T-594.22"""
    folder = _with_reader(tmp_path / "docs/prd/orders", "co_reader")
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    prd = model.load(folder)

    implement = context.build_pack(prd, "import", None, "implement", stack="go")
    at = [n for n, item in enumerate(implement) if item.part == "Components"]
    last = max(n for n, item in enumerate(implement) if item.part == "Requirements")
    assert at == [last + 1, last + 2]
    assert [implement[n].id for n in at] == ["FR-010", "FR-011"]
    table = [item for item in implement if item.part == "Stack"][-1]
    assert table.text.split("\n")[0] == "### Components (stacks/go.md)"

    decide = context.build_pack(prd, "import", None, stack="go")
    assert not any(item.part == "Components" for item in decide)
    assert [item for item in decide if item.part == "Stack"][-1] == table
