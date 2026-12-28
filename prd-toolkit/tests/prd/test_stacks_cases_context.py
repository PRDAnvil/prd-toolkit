"""The context pack for a stack: the Header line, the Profile item and the JSON document (FR-581)."""
from stacks_support import (  # noqa: F401  (stacks_case: fixture)
    BN,
    F3,
    GM,
    MS,
    PY,
    S0,
    ST,
    check,
    delete_from,
    delete_lines,
    given,
    insert_after,
    json_doc,
    json_equal,
    keys_at,
    part_lines,
    stacks_case,
    value_at,
)

PRD_LINE = "PRD: docs/prd/orders version 1.0.0 mode decide"

NO_PROFILE = delete_lines(
    "stacks/go.md", 3,
    "## Profile",
    "",
    "- Language: Go 1.27 or later",
    "- Tools: `go` 1.27 or later",
    "- Unit tests: `go test ./...` in `go`",
    "",
    then="## Deliverables",
)
# prd.md without section 1 and section 4: one step of the case, two ranges.
NO_SECTIONS_1_4 = (
    delete_from("prd.md", "## 1. Metadata & stack", "## 2. Summary & goals"),
    delete_from("prd.md", "## 4. Architecture", "## 5. Standards registry"),
)


def check_header(r, area: str, stack_line: str | None) -> None:
    """The Header part: `## Header`, an empty line, the PRD line, the Area line, the Target line,
    `stack_line` unless None, the size line, and the part's one closing empty line."""
    part = part_lines(r, "Header")
    middle = [] if stack_line is None else [stack_line]
    assert len(part) == 2 + 4 + len(middle) + 1, part
    assert part[:3] == ["## Header", "", PRD_LINE], part
    assert part[3].startswith(f"Area: {area} ("), part
    assert part[4].startswith("Target: "), part
    assert part[5:-2] == middle, part
    assert part[-2].startswith("pack "), part
    assert part[-1] == "", part


@given(ST, BN)
def test_the_header_names_the_stack_and_says_main(stacks_case):
    """@prd T-581.1"""
    run_1 = stacks_case.context("python CTX docs/prd/orders --area import --stack go")
    run_2 = stacks_case.context("python CTX docs/prd/orders --area import --stack python")
    run_3 = stacks_case.context("python CTX docs/prd/orders --area import")
    for r in (run_1, run_2, run_3):
        check(r, exit=0, stderr="")
    check_header(run_1, "import", "Stack: go")
    check_header(run_2, "import", "Stack: python (main)")
    check_header(run_3, "import", None)
    assert [line for line in run_3.lines if line.startswith("Stack: ")] == []


@given(
    S0, F3, MS(16), PY, GM,
    insert_after("features/api.md", 2, "Target: stack go", "", becomes=3),
)
def test_the_header_of_an_area_whose_target_line_names_the_stack(stacks_case):
    """@prd T-581.2"""
    r = stacks_case.context("python CTX docs/prd/orders --area api --stack go")
    check(r, exit=0, stderr="")
    check_header(r, "api", "Stack: go (main)")


@given(ST)
def test_the_profile_is_the_last_item_of_the_stack_part(stacks_case):
    """@prd T-581.3"""
    run_1 = stacks_case.context("python CTX docs/prd/orders --area import --stack go")
    run_2 = stacks_case.context("python CTX docs/prd/orders --area import --stack python")
    for r in (run_1, run_2):
        check(r, exit=0, stderr="")
    part = part_lines(run_1, "Stack")
    assert part[-7:] == [
        "",
        "### Profile (stacks/go.md)",
        "",
        "- Language: Go 1.27 or later",
        "- Tools: `go` 1.27 or later",
        "- Unit tests: `go test ./...` in `go`",
        "",
    ], part
    profiles = [i for i, line in enumerate(part) if line.startswith("### Profile")]
    assert len(profiles) == 1, part
    assert "### 4. Architecture" in part[:profiles[0]], part
    part = part_lines(run_2, "Stack")
    assert part[-5:] == [
        "",
        "### Profile (stacks/python.md)",
        "",
        "- Language: Python 3.12",
        "",
    ], part


@given(ST, NO_PROFILE)
def test_a_stack_file_with_no_profile_section_gives_no_item(stacks_case):
    """@prd T-581.4"""
    r = stacks_case.context("python CTX docs/prd/orders --area import --stack go")
    check(r, exit=0, stderr="")
    assert [line for line in r.lines if line.startswith("### Profile")] == []
    assert "### 4. Architecture" in part_lines(r, "Stack")
    assert "Stack: go" in part_lines(r, "Header")


@given(ST, NO_SECTIONS_1_4)
def test_the_profile_alone_when_prd_md_holds_neither_section(stacks_case):
    """@prd T-581.5"""
    run_1 = stacks_case.context("python CTX docs/prd/orders --area import --stack go")
    run_2 = stacks_case.context("python CTX docs/prd/orders --area import")
    for r in (run_1, run_2):
        check(r, exit=0, stderr="")
    assert part_lines(run_1, "Stack") == [
        "## Stack",
        "",
        "### Profile (stacks/go.md)",
        "",
        "- Language: Go 1.27 or later",
        "- Tools: `go` 1.27 or later",
        "- Unit tests: `go test ./...` in `go`",
        "",
    ]
    assert part_lines(run_2, "Stack") == ["## Stack", "", "None.", ""]


@given(ST, NO_PROFILE, NO_SECTIONS_1_4)
def test_none_when_the_stack_part_holds_no_item(stacks_case):
    """@prd T-581.6"""
    r = stacks_case.context("python CTX docs/prd/orders --area import --stack go")
    check(r, exit=0, stderr="")
    assert part_lines(r, "Stack") == ["## Stack", "", "None.", ""]


@given(ST, BN)
def test_the_json_document_holds_the_stack_after_the_area(stacks_case):
    """@prd T-581.17"""
    run_1 = stacks_case.context("python CTX docs/prd/orders --area import --stack go --json")
    run_2 = stacks_case.context("python CTX docs/prd/orders --area import --json")
    run_3 = stacks_case.context("python CTX docs/prd/orders --area import --stack python --json")
    for r in (run_1, run_2, run_3):
        check(r, exit=0, stderr="")
    doc = json_doc(run_1)
    assert keys_at(doc, "") == ["interface", "kind", "prd", "mode", "area", "stack", "ids", "parts"]
    assert value_at(doc, "area") == "import"
    assert value_at(doc, "stack") == "go"
    assert keys_at(json_doc(run_2), "") == ["interface", "kind", "prd", "mode", "area", "ids", "parts"]
    doc = json_doc(run_3)
    assert keys_at(doc, "") == ["interface", "kind", "prd", "mode", "area", "stack", "ids", "parts"]
    assert value_at(doc, "area") == "import"
    assert value_at(doc, "stack") == "python"


@given(ST)
def test_the_json_entry_of_the_profile_item(stacks_case):
    """@prd T-581.18"""
    r = stacks_case.context("python CTX docs/prd/orders --area import --stack go --json")
    check(r, exit=0, stderr="")
    entries = [e for e in value_at(json_doc(r), "parts") if e["title"] == "Stack"]
    assert entries, "no entry of `parts` has the title `Stack`"
    want = {
        "id": None,
        "file": "stacks/go.md",
        "line": 3,
        "stale": False,
        "counted": True,
        "moved": None,
        "text": "\n".join([
            "### Profile (stacks/go.md)",
            "",
            "- Language: Go 1.27 or later",
            "- Tools: `go` 1.27 or later",
            "- Unit tests: `go test ./...` in `go`",
        ]),
    }
    got = {key: value for key, value in entries[-1].items() if key in want}
    assert json_equal(got, want), entries[-1]
