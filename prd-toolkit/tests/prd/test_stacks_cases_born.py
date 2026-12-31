"""Born areas: an area whose main stack is not the project's, with its Boundary in that stack's file
(test-cases/stacks.yaml: FR-573, FR-574, FR-577 and FR-594)."""
from stacks_support import (
    AM, SC, SL, TG, Case, GB_built_mix, SetupError, T, append, check, given, json_doc, json_equal,
    part_lines, stacks_case,  # noqa: F401  (stacks_case is a fixture)
)

GO = "docs/prd/orders/stacks/go.md"
IMPORT_LINE = "go import: live 0, verified 0, built 0, approved 1, behind 0"


def api_row_without_backticks(case: Case) -> None:
    """Replace line 24 of stacks/go.md, the row SC's step GA wrote, with one whose Boundary has no backtick."""
    f = case.file("stacks/go.md")
    if len(f.rows) != 24 or f.rows[23][1] != "| api | `go/internal/api/**` |":
        raise SetupError(f"stacks/go.md: line 24 is not the last line and the row of api: {f.now()!r}")
    f.rows[23][1] = "| api | go/internal/api/** |"
    f.save()


def area_lines(r) -> list[str]:
    return [line for line in r.lines if line.startswith("Area: ")]


@given(SC, TG)
def test_born_area_row_is_clean(stacks_case):  # noqa: F811
    """@prd T-573.10"""
    check(stacks_case.run(), exit=0, stdout="", stderr="")


@given(SL, append("stacks/python.md", "", "## Areas", "", "| Area | Boundary |", "|---|---|",
                  "| import | `src/orders/**` |", so=("| import | `src/orders/**` |", 12)))
def test_project_main_stack_area_has_no_row(stacks_case):  # noqa: F811
    """@prd T-573.11"""
    check(stacks_case.run(), exit=1, stderr="", exact_lines=[
        "docs/prd/orders/stacks/python.md:12: stacks: area 'import' has python as its main stack; "
        "its Boundary is its adoption.md row",
    ])


@given(SC, TG, api_row_without_backticks,
       append("stacks/go.md", T("l_api"), so=("| api | `go/internal/api/**` |", 25)))
def test_born_area_row_keeps_the_other_checks(stacks_case):  # noqa: F811
    """@prd T-573.12"""
    check(stacks_case.run(), exit=1, stderr="", any_order_exact=[
        f"{GO}:24: stacks: area api: Boundary must be one or more backticked globs, comma-separated; "
        "got 'go/internal/api/**'",
        f"{GO}:25: stacks: area 'api' appears twice",
    ])


@given(SC, TG, GB_built_mix)
def test_built_rows_of_a_born_area_are_reported(stacks_case):  # noqa: F811
    """@prd T-574.9"""
    check(stacks_case.run(), exit=1, stderr="", any_order_exact=[
        f"{GO}:31: stacks: 'FR-002' is not a requirement of an area this stack lists",
        f"{GO}:32: stacks: 'FR-003' is not a requirement of an area this stack lists",
    ])


@given(SC, TG)
def test_status_leaves_a_born_area_out(stacks_case):  # noqa: F811
    """@prd T-577.12"""
    r1 = stacks_case.status("python STATUS docs/prd/orders")
    check(r1, exit=0, stderr="")
    assert part_lines(r1, "Stacks") == ["## Stacks", "", IMPORT_LINE]

    r2 = stacks_case.status("python STATUS --json --stack go docs/prd/orders")
    check(r2, exit=0, stderr="")
    doc = json_doc(r2)
    want = {
        "interface": 1, "kind": "status", "prd": "orders", "version": "1.0.0",
        "items": [{"part": "Stacks", "id": "go/import", "text": IMPORT_LINE}],
        "stacks": {"go": {"import": {"live": 0, "verified": 0, "built": 0, "approved": 1, "behind": []}}},
    }
    assert json_equal(doc, want), f"{doc!r} is not {want!r}"


@given(SC, TG)
def test_pack_of_a_born_area_gives_its_row(stacks_case):  # noqa: F811
    """@prd T-594.12"""
    r1 = stacks_case.context("python CTX docs/prd/orders --area api --stack go")
    r2 = stacks_case.context("python CTX docs/prd/orders --area api")
    r3 = stacks_case.context("python CTX docs/prd/orders --area import --stack go")
    for r in (r1, r2, r3):
        check(r, exit=0, stderr="")
    assert area_lines(r1) == ["Area: api (-; Boundary: go/internal/api/**)"]
    assert "Stack: go (main)" in r1.lines
    assert area_lines(r2) == ["Area: api (-; Boundary: go/internal/api/**)"]
    assert [line for line in r2.lines if line.startswith("Stack: ")] == []
    assert area_lines(r3) == ["Area: import (-; Boundary: go/cmd/orders/**, go/internal/**)"]


@given(SC, TG, AM("a_api"))
def test_adoption_row_wins_over_the_stack_row(stacks_case):  # noqa: F811
    """@prd T-594.13"""
    for command in ("python CTX docs/prd/orders --area api --stack go", "python CTX docs/prd/orders --area api"):
        r = stacks_case.context(command)
        check(r, exit=0, stderr="")
        assert area_lines(r) == ["Area: api (adopted; Boundary: src/orders/api/**)"], command
