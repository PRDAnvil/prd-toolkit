"""What an area pack gives of its stack's components: the Components item of the Stack part and the
Components part (FR-594; docs/prd/prd-toolkit/test-cases/stacks.yaml)."""
from __future__ import annotations

from stacks_support import (
    A3,
    GB,
    GB_co,
    GI,
    LIVE,
    RD,
    SC,
    TG,
    check,
    given,
    json_doc,
    json_equal,
    part_lines,
    part_titles,
    replace_now,
    replace_with,
    stacks_case,  # noqa: F401  (the fixture `given` parametrizes)
    texts,
)

PACK = "python CTX docs/prd/orders"
ITEM = "### Components (stacks/go.md)"
TABLE_HEAD = ["| Need | Answer | Where | Areas |", "|---|---|---|---|"]

UJ_01 = "### UJ-01 Rep looks up an order (area: api)"
FR_002 = "### FR-002 Get an order (area: api)"
FR_003 = "### FR-003 Delete an order (area: api)"
FR_010 = "### FR-010 Read a mapping (area: reader)"
FR_011 = "### FR-011 Read a list (area: reader)"
FR_012 = "### FR-012 Split a text into lines (area: lines)"


def pack(case, options: str, *, exit: int = 0):
    r = case.context(f"{PACK} {options}")
    check(r, exit=exit, stderr="")
    return r


def clean_rows() -> list[str]:
    """Lines 30, 31 and 32 of stacks/go.md as GB:co_clean wrote them after SC: the text's last three
    lines, its first being line 25."""
    lines = texts()["co_clean"].splitlines()
    assert len(lines) == 8, f"texts.co_clean holds {len(lines)} lines, not 8"
    return lines[5:]


def starting(lines: list[str], text: str) -> list[str]:
    return [line for line in lines if line.startswith(text)]


def check_stack_part_ends(r, *lines: str) -> list[str]:
    """The Stack part ends with `lines` and then its one closing empty line; returns what stands before."""
    part = part_lines(r, "Stack")
    want = [*lines, ""]
    assert part[-len(want):] == want, f"the Stack part does not end with {want!r}:\n" + "\n".join(part)
    return part[:-len(want)]


def headed(part: list[str]) -> list[tuple[str, str | None]]:
    """Each line of the part that starts `### `, with the line after it."""
    return [
        (line, part[i + 1] if i + 1 < len(part) else None)
        for i, line in enumerate(part) if line.startswith("### ")
    ]


def check_entry(entry: dict, expected: dict) -> None:
    got = {key: entry[key] for key in expected}
    assert json_equal(got, expected), f"{entry!r} does not hold {expected!r}"


@given(SC, GB_co("co_clean"))
def test_stack_part_ends_with_the_areas_rows(stacks_case):  # noqa: F811
    """@prd T-594.14"""
    run_1 = pack(stacks_case, "--area import --stack go")
    run_2 = pack(stacks_case, "--area api --stack go")
    run_3 = pack(stacks_case, "--area import --stack python")

    before = check_stack_part_ends(run_1, "", ITEM, "", *TABLE_HEAD, *clean_rows())
    assert before[-1] == "- Runner setup: `go version`"
    check_stack_part_ends(run_2, "", ITEM, "", *TABLE_HEAD, clean_rows()[1])
    assert starting(run_3.lines, "### Components") == []


@given(SC, GB_co("co_main"))
def test_components_item_with_no_row_for_the_area(stacks_case):  # noqa: F811
    """@prd T-594.15"""
    none = ("", ITEM, "", "None for this area.")
    check_stack_part_ends(pack(stacks_case, "--area api --stack go"), *none)

    replace_now(
        "stacks/go.md", 28, "| Need | Answer | Where | Areas | Notes |", was=TABLE_HEAD[0]
    )(stacks_case)
    check_stack_part_ends(pack(stacks_case, "--area import --stack go"), *none)


@given(SC, TG, GB_co("co_clean"))
def test_components_item_without_the_stack_option(stacks_case):  # noqa: F811
    """@prd T-594.16"""
    run_1 = pack(stacks_case, "--area api")
    run_2 = pack(stacks_case, "--area api --stack go")
    for r in (run_1, run_2):
        check_stack_part_ends(r, "", ITEM, "", *TABLE_HEAD, clean_rows()[1])

    assert starting(run_1.lines, "### Profile") == []
    profile = starting(run_2.lines, "### Profile")
    components = starting(run_2.lines, "### Components")
    assert len(profile) == 1 and len(components) == 1, f"{profile!r}, {components!r}"
    assert run_2.lines.index(profile[0]) < run_2.lines.index(components[0])


@given(RD, GB_co("co_reader", heading=28), GI)
def test_components_part_holds_the_components_blocks(stacks_case):  # noqa: F811
    """@prd T-594.17"""
    run_1 = pack(stacks_case, "--area import --stack go --for implement")
    run_2 = pack(stacks_case, "--area import --stack go")
    run_3 = pack(stacks_case, "--area import --stack python --for implement")

    assert part_lines(run_1, "Components") == [
        "## Components",
        "",
        "### FR-010 Read a mapping (area: reader)",
        "Status: approved",
        "Acceptance (EARS):",
        "- AC-010.1 When `reader.Read` is given a mapping, the reader shall return its keys in the order of the text.",
        "Errors: -",
        "Traces: FR-012",
        "",
        "### FR-011 Read a list (area: reader)",
        "Status: verified",
        "Acceptance (EARS):",
        "- AC-011.1 When `reader.Read` is given a list, the reader shall return its items in the order of the text.",
        "Errors: -",
        "Traces: -",
        "",
    ]
    titles = part_titles(run_1)
    i = titles.index("## Requirements")
    assert titles[i:i + 3] == ["## Requirements", "## Components", "## Levels"]

    assert "## Components" not in run_2.lines
    assert "## Components" not in run_3.lines
    assert starting(run_3.lines, "### Components") == []


@given(
    RD,
    GB_co("co_chain", heading=28),
    GB("built_api", heading=38),
    replace_with(
        "features/api.md", 15, "  return the order with its status and its total.",
        was="  return the order with its status.",
    ),
    GI,
)
def test_components_part_order_and_status_lines(stacks_case):  # noqa: F811
    """@prd T-594.18"""
    run_1 = pack(stacks_case, "--area import --stack go --for implement")
    run_2 = pack(stacks_case, "--area reader --stack go --for implement", exit=1)

    part_1 = part_lines(run_1, "Components")
    part_2 = part_lines(run_2, "Components")
    assert headed(part_1) == [
        (FR_010, "Status: approved"),
        (FR_011, "Status: verified"),
        (UJ_01, "Status: live"),
        (FR_002, "Status: approved (behind)"),
        (FR_003, "Status: live"),
    ]
    assert starting(part_2, "### ") == [UJ_01, FR_002, FR_003, FR_012]
    for part in (part_1, part_2):
        left = [line for line in part if line.startswith(("Tests:", "Source:")) or "T-010.2" in line]
        assert left == []


@given(SC, TG, GB_co("co_clean"), GI)
def test_components_part_only_when_a_component_has_a_block(stacks_case):  # noqa: F811
    """@prd T-594.19"""
    run_1 = pack(stacks_case, "--area api --stack go --for implement")
    assert ITEM in run_1.lines
    assert "## Components" not in run_1.lines

    run_2 = pack(stacks_case, "--area import --stack go --for implement")
    assert headed(part_lines(run_2, "Components")) == [(UJ_01, LIVE), (FR_002, LIVE), (FR_003, LIVE)]

    A3("removed (since 1.1.0)")(stacks_case)
    run_3 = pack(stacks_case, "--area import --stack go --for implement")
    assert ITEM in run_3.lines
    assert "## Components" not in run_3.lines


@given(RD, GB_co("co_reader", heading=28), GI)
def test_components_entries_of_the_json_document(stacks_case):  # noqa: F811
    """@prd T-594.20"""
    parts = json_doc(pack(stacks_case, "--area import --stack go --for implement --json"))["parts"]
    titles = [entry["title"] for entry in parts]

    stack = [entry for entry in parts if entry["title"] == "Stack"]
    assert stack, f"no entry has the title 'Stack': {titles!r}"
    check_entry(stack[-1], {
        "id": None,
        "file": "stacks/go.md",
        "line": 28,
        "stale": False,
        "counted": True,
        "moved": None,
        "text": "\n".join([ITEM, "", *TABLE_HEAD, "| read YAML | component | reader | import |"]),
    })

    assert "Requirements" in titles, titles
    last = max(i for i, title in enumerate(titles) if title == "Requirements")
    assert [i for i, title in enumerate(titles) if title == "Components"] == [last + 1, last + 2], titles
    for entry, (block, line) in zip(parts[last + 1:last + 3], (("FR-010", 5), ("FR-011", 24))):
        check_entry(entry, {
            "id": block,
            "file": "features/reader.md",
            "line": line,
            "stale": False,
            "counted": True,
            "moved": None,
        })


@given(SC, GI)
def test_components_of_another_stack_change_no_byte(stacks_case):  # noqa: F811
    """@prd T-594.21"""
    with_stack = "--area import --stack python --for implement"
    without = "--area import --for implement"
    run_1 = pack(stacks_case, with_stack)
    run_2 = pack(stacks_case, without)

    GB_co("co_clean")(stacks_case)
    run_3 = pack(stacks_case, with_stack)
    run_4 = pack(stacks_case, without)
    assert run_3.stdout_bytes == run_1.stdout_bytes
    assert run_4.stdout_bytes == run_2.stdout_bytes
