"""What an area pack gives for its stack: the Profile item, the Tests fields, the Levels part and the Area
line (FR-581, FR-594; docs/prd/prd-toolkit/test-cases/stacks.yaml)."""
from __future__ import annotations

import re

from stacks_support import (
    AM,
    CG6,
    CP,
    F3,
    GI,
    GL,
    GM,
    LIVE,
    MS,
    PS,
    PY,
    S0,
    SL,
    ST,
    T5,
    T6,
    T6W,
    TG,
    check,
    given,
    insert_after,
    json_doc,
    json_equal,
    part_lines,
    stacks_case,  # noqa: F401  (the fixture `given` parametrizes)
    texts,
)

# The Tests: line of FR-001 once go leaves out T-001.5 (T-594.1, T-594.2).
TESTS_GO = (
    "Tests: T-001.1 [integration], T-001.2 [integration], T-001.3 [unit], T-001.4 [acceptance], "
    "T-001.6 [integration]  (test-cases/import.yaml)"
)
NOT_FOR_GO = "Not for stack go: T-001.5"
NOT_FOR_PYTHON = "Not for stack python: T-001.6"

LEVELS_HEAD = [
    "## Levels",
    "",
    "| Level | Harness command | Environment | Gate |",
    "|---|---|---|---|",
]
LEVELS_GO = [
    *LEVELS_HEAD,
    "| unit | `go test -C go ./...` | local | build |",
    "| integration | `pytest tests/integration --stack go` | ci | build |",
    "",
]
LEVELS_PYTHON = [
    *LEVELS_HEAD,
    "| unit | `pytest tests/unit` | local | build |",
    "| integration | `pytest tests/integration` | ci | build |",
    "| component | `pytest tests/component` | ci | build |",
    "| system | `pytest tests/system` | staging | deploy |",
    "| e2e | `pytest tests/e2e` | staging | deploy |",
    "| acceptance | `python3 tools/acceptance_report.py` | staging | deploy |",
    "| smoke | `pytest tests/smoke` | production | deploy |",
    "",
]
NO_LEVELS = "None: stack go has no level with a command."


def run_all(case, *commands):
    """Each run of the case, in order, in its one folder; `each_run` is {exit: 0, stderr: ""} throughout."""
    results = [case.context(command) for command in commands]
    for r in results:
        check(r, exit=0, stderr="")
    return results


def after(lines: list[str], line: str, count: int) -> list[str]:
    """The `count` lines directly after `line`, which `lines` holds exactly once."""
    shown = "\n".join(lines)
    assert lines.count(line) == 1, f"{line!r} stands {lines.count(line)} times, not once, in:\n{shown}"
    i = lines.index(line) + 1
    got = lines[i:i + count]
    assert len(got) == count, f"fewer than {count} lines follow {line!r} in:\n{shown}"
    return got


def check_left_out(lines: list[str], tests_line: str, not_for: str) -> None:
    """`tests_line` is directly followed by `not_for`, and that line by the one that starts `Traces: `."""
    first, second = after(lines, tests_line, 2)
    assert first == not_for
    assert second.startswith("Traces: "), f"{second!r} does not start with 'Traces: '"


def check_area_line(r, expected: str) -> None:
    """Exactly one stdout line starts `Area: `, and it is `expected`."""
    assert [line for line in r.lines if line.startswith("Area: ")] == [expected]


def levels_entry(r) -> dict:
    """The one entry of the JSON document's `parts` whose `title` is `Levels`."""
    found = [entry for entry in json_doc(r)["parts"] if entry["title"] == "Levels"]
    assert len(found) == 1, f"{len(found)} entries have the title 'Levels', not one: {found!r}"
    return found[0]


@given(*SL)
def test_profile_item_prints_every_line(stacks_case):  # noqa: F811
    """@prd T-581.28"""
    (r,) = run_all(stacks_case, "python CTX docs/prd/orders --area import --stack go")
    assert part_lines(r, "Stack")[-10:] == [
        "",
        "### Profile (stacks/go.md)",
        "",
        "- Language: Go 1.27 or later",
        "- Tools: `go` 1.27 or later, `gofmt`",
        "- Subject: the command `go/bin/orders`",
        "- Build: `go build -C go -o bin/orders ./cmd/orders`",
        "- Test roots: `go/`",
        "- Runner setup: `go version`",
        "",
    ]


@given(SL, T6, CP, CG6)
def test_tests_field_leaves_out_other_stacks_cases(stacks_case):  # noqa: F811
    """@prd T-594.1"""
    run_1, run_2, run_3 = run_all(
        stacks_case,
        "python CTX docs/prd/orders --area import --stack go",
        "python CTX docs/prd/orders --area import --stack python",
        "python CTX docs/prd/orders --area import",
    )
    check_left_out(part_lines(run_1, "Requirements"), TESTS_GO, NOT_FOR_GO)
    check_left_out(part_lines(run_2, "Requirements"), texts()["l_tests_5"], NOT_FOR_PYTHON)
    assert part_lines(run_3, "Requirements") == part_lines(run_2, "Requirements")
    check(run_1, not_contains="T-001.5 [")
    check(run_2, not_contains="T-001.6 [")
    check(run_3, not_contains="T-001.6 [")


@given(SL, T6W, CP, CG6)
def test_tests_field_of_two_lines(stacks_case):  # noqa: F811
    """@prd T-594.2"""
    run_1, run_2, run_3 = run_all(
        stacks_case,
        "python CTX docs/prd/orders --area import --stack go",
        "python CTX docs/prd/orders --area import",
        "python CTX docs/prd/orders --area import --stack go --json",
    )
    check_left_out(part_lines(run_1, "Requirements"), TESTS_GO, NOT_FOR_GO)
    check_left_out(part_lines(run_2, "Requirements"), texts()["l_tests_5"], NOT_FOR_PYTHON)
    for r in (run_1, run_2):
        continued = [line for line in part_lines(r, "Requirements") if re.match(r"  T-\d+\.\d+", line)]
        assert continued == []

    found = [entry for entry in json_doc(run_3)["parts"] if entry["id"] == "FR-001"]
    assert len(found) == 1, f"{len(found)} entries have the id 'FR-001', not one: {found!r}"
    assert after(found[0]["text"].splitlines(), TESTS_GO, 1) == [NOT_FOR_GO]


@given(S0, T5, CP)
def test_no_stacks_folder_leaves_nothing_out(stacks_case):  # noqa: F811
    """@prd T-594.3"""
    run_1, run_2 = run_all(
        stacks_case,
        "python CTX docs/prd/orders --area import",
        "python CTX docs/prd/orders --area import --json",
    )
    (following,) = after(part_lines(run_1, "Requirements"), texts()["l_tests_5"], 1)
    assert following.startswith("Traces: "), f"{following!r} does not start with 'Traces: '"
    check(run_1, not_contains="Not for stack ")
    check(run_2, not_contains="Not for stack ")


@given(SL, insert_after("test-cases/api.yaml", 1, "  stacks: [python]", becomes=2, was="T-002.1:"))
def test_block_of_an_area_the_stack_does_not_list(stacks_case):  # noqa: F811
    """@prd T-594.4"""
    (r,) = run_all(stacks_case, "python CTX docs/prd/orders --area import --req FR-002 --stack go")
    lines = part_lines(r, "Requirements")
    check_left_out(
        lines, "Tests: T-002.2 [integration]  (test-cases/api.yaml)", "Not for stack go: T-002.1"
    )
    assert after(lines, "### FR-002 Get an order (area: api)", 1) == ["Status: live (since 1.0.0)"]


@given(SL, GI)
def test_levels_of_a_second_stack_and_of_the_main_stack(stacks_case):  # noqa: F811
    """@prd T-594.5"""
    run_1, run_2, run_3 = run_all(
        stacks_case,
        "python CTX docs/prd/orders --area import --stack go --for implement",
        "python CTX docs/prd/orders --area import --stack python --for implement",
        "python CTX docs/prd/orders --area import --for implement",
    )
    assert part_lines(run_1, "Levels") == LEVELS_GO
    assert part_lines(run_2, "Levels") == LEVELS_PYTHON
    assert part_lines(run_3, "Levels") == part_lines(run_2, "Levels")


@given(ST, GI)
def test_levels_of_a_stack_with_no_command(stacks_case):  # noqa: F811
    """@prd T-594.6"""
    run_1, run_2 = run_all(
        stacks_case,
        "python CTX docs/prd/orders --area import --stack go --for implement",
        "python CTX docs/prd/orders --area import --stack go --for implement --json",
    )
    assert part_lines(run_1, "Levels") == ["## Levels", "", NO_LEVELS, ""]
    entry = levels_entry(run_2)
    assert entry["text"] == NO_LEVELS
    assert entry["id"] is None
    assert entry["line"] is None


@given(S0, F3, MS(16), PS, GL, TG, GI)
def test_levels_of_an_area_whose_main_stack_is_not_the_projects(stacks_case):  # noqa: F811
    """@prd T-594.7"""
    run_1, run_2, run_3 = run_all(
        stacks_case,
        "python CTX docs/prd/orders --area api --for implement",
        "python CTX docs/prd/orders --area api --stack go --for implement",
        "python CTX docs/prd/orders --area api --for implement --json",
    )
    assert part_lines(run_1, "Levels") == LEVELS_GO
    assert part_lines(run_2, "Levels") == LEVELS_GO

    entry = levels_entry(run_3)
    expected = {
        "id": None,
        "file": "stacks/go.md",
        "line": 14,
        "stale": False,
        "counted": True,
        "moved": None,
        "text": "\n".join(part_lines(run_1, "Levels")[2:6]),
    }
    assert json_equal({key: entry[key] for key in expected}, expected), f"{entry!r} is not {expected!r}"

    assert [line for line in run_1.lines if line.startswith("Stack: ")] == []
    assert "Stack: go (main)" in run_2.lines


@given(SL, AM("a_apart"))
def test_area_line_gives_the_stacks_boundary(stacks_case):  # noqa: F811
    """@prd T-594.8"""
    run_1, run_2, run_3 = run_all(
        stacks_case,
        "python CTX docs/prd/orders --area import --stack go",
        "python CTX docs/prd/orders --area import --stack python",
        "python CTX docs/prd/orders --area import",
    )
    check_area_line(run_1, "Area: import (adopted; Boundary: go/cmd/orders/**, go/internal/**)")
    check_area_line(run_2, "Area: import (adopted; Boundary: src/orders/**)")
    check_area_line(run_3, "Area: import (adopted; Boundary: src/orders/**)")


@given(*SL)
def test_area_line_with_no_adoption_row(stacks_case):  # noqa: F811
    """@prd T-594.9"""
    run_1, run_2 = run_all(
        stacks_case,
        "python CTX docs/prd/orders --area import --stack go",
        "python CTX docs/prd/orders --area import",
    )
    check_area_line(run_1, "Area: import (-; Boundary: go/cmd/orders/**, go/internal/**)")
    check_area_line(run_2, "Area: import (-)")


@given(
    S0, F3, MS(16), PY, GM, TG, AM("a_api"),
    insert_after("features/api.md", 10, "Source: src/orders/api.py:3 @4b57c73b", was=LIVE),
)
def test_area_line_and_source_of_the_areas_main_stack(stacks_case):  # noqa: F811
    """@prd T-594.10"""
    (r,) = run_all(stacks_case, "python CTX docs/prd/orders --area api --stack go")
    check_area_line(r, "Area: api (adopted; Boundary: src/orders/api/**)")
    assert "Stack: go (main)" in r.lines
    assert after(part_lines(r, "Requirements"), "### FR-002 Get an order", 2) == [
        "Status: live (since 1.0.0)",
        "Source: src/orders/api.py:3 @4b57c73b",
    ]
