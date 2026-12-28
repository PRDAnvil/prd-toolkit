"""The requirement blocks of the context pack for a stack: Status: lines, Source: lines and the Code
part (FR-581)."""
from stacks_support import (  # noqa: F401  (stacks_case: fixture)
    BB,
    BN,
    GI,
    ST,
    check,
    delete,
    given,
    insert_after,
    json_doc,
    keys_at,
    part_lines,
    part_titles,
    replace_with,
    stacks_case,
    value_at,
)

FR_001 = "### FR-001 Import an orders file"
LIVE = "Status: live (since 1.0.0)"
SOURCE = "Source: src/orders/importer.py:3 @4b57c73b"
SOURCE_MORE = "  src/orders/cli.py:9 @4b57c73b"

# Two steps of a case: the Source: line after line 4 of features/import.md (its line 5), then the
# continuation line directly after it (its line 6).
SOURCE_LINES = insert_after("features/import.md", 4, SOURCE, SOURCE_MORE, becomes=5)
# The Source: line whose commit the work tree of GI does not hold.
STALE_SOURCE = insert_after(
    "features/import.md", 4, "Source: src/importer.py:3 @4b57c73", becomes=5
)


def requirements(*after_heading: str) -> list[str]:
    """`pack_part_lines` of Requirements for the area import: FR-001 with `after_heading`, its
    Status: line and any Source: lines, directly after its heading line."""
    return [
        "## Requirements",
        "",
        FR_001,
        *after_heading,
        "Flow: 1. Importer reads a file \u2192 2. validates each row's postal code with the geocoder",
        "      \u2192 3. looks up orders.order_key \u2192 4a. new: inserts  4b. exists: skips and logs",
        "Acceptance (EARS):",
        "- AC-001.1 When an imported row has a new order_key, the importer shall insert the row",
        "  into `orders`.",
        "- AC-001.2 When an imported row's order_key already exists, the importer shall skip the row",
        "  and log `IMPORT_DUPLICATE` once for it.",
        "- AC-001.3 If the import file is empty, the importer shall finish with status `empty`,",
        "  log `IMPORT_EMPTY` and insert no rows.",
        "Errors: IMPORT_DUPLICATE, IMPORT_EMPTY (contracts/errors.yaml)",
        "Edge cases: the same key twice in one file \u2192 AC-001.2",
        "Tests: T-001.1 [integration], T-001.2 [integration], T-001.3 [unit], T-001.4 [acceptance]"
        "  (test-cases/import.yaml)",
        "Traces: `orders.order_key` UNIQUE; fixtures orders/one_existing, customers/two_customers",
        "",
    ]


def lines_after(lines: list[str], line: str, count: int) -> list[str]:
    """The `count` lines directly after `line`, which `lines` holds exactly once."""
    assert lines.count(line) == 1, f"{line!r} stands {lines.count(line)} times in {lines!r}"
    i = lines.index(line)
    return lines[i + 1:i + 1 + count]


@given(ST, BN)
def test_the_status_line_is_the_status_in_the_stack(stacks_case):
    """@prd T-581.7"""
    run_1 = stacks_case.context("python CTX docs/prd/orders --area import --stack go")
    run_2 = stacks_case.context("python CTX docs/prd/orders --area import --stack go --json")
    for r in (run_1, run_2):
        check(r, exit=0, stderr="")
    assert part_lines(run_1, "Requirements") == requirements("Status: verified")
    entries = [e for e in value_at(json_doc(run_2), "parts") if e["id"] == "FR-001"]
    assert len(entries) == 1, entries
    assert entries[0]["text"].split("\n")[:2] == [FR_001, "Status: verified"]


@given(ST)
def test_a_block_that_is_behind_reads_approved_behind(stacks_case):
    """@prd T-581.8"""
    r = stacks_case.context("python CTX docs/prd/orders --area import --stack go")
    check(r, exit=0, stderr="")
    assert part_lines(r, "Requirements") == requirements("Status: approved (behind)")


@given(
    ST,
    delete("stacks/go.md", 25, was="| FR-001 | verified | 9c1e04a77b2f | 4b57c73b |"),
)
def test_a_block_with_no_built_row_reads_approved(stacks_case):
    """@prd T-581.9"""
    r = stacks_case.context("python CTX docs/prd/orders --area import --stack go")
    check(r, exit=0, stderr="")
    assert part_lines(r, "Requirements") == requirements("Status: approved")


@given(ST, BB)
def test_a_block_whose_built_row_says_built_reads_built(stacks_case):
    """@prd T-581.10"""
    r = stacks_case.context("python CTX docs/prd/orders --area import --stack go")
    check(r, exit=0, stderr="")
    assert part_lines(r, "Requirements") == requirements("Status: built")


@given(
    ST, BN,
    replace_with("features/import.md", 4, "Status: removed (since 1.0.0)", was=LIVE),
)
def test_a_removed_block_keeps_its_status_line(stacks_case):
    """@prd T-581.11"""
    r = stacks_case.context("python CTX docs/prd/orders --area import --stack go")
    check(r, exit=0, stderr="")
    assert part_lines(r, "Requirements") == requirements("Status: removed (since 1.0.0)")


@given(
    ST, BN,
    insert_after("features/api.md", 10, "Source: src/orders/api.py:12 @4b57c73b", becomes=11),
)
def test_a_block_of_an_area_the_stack_does_not_list(stacks_case):
    """@prd T-581.12"""
    r = stacks_case.context(
        "python CTX docs/prd/orders --area import --req FR-001,FR-002 --stack go"
    )
    check(r, exit=0, stderr="")
    part = part_lines(r, "Requirements")
    status, flow = lines_after(part, "### FR-002 Get an order (area: api)", 2)
    assert status == LIVE, part
    assert flow.startswith("Flow: 1. Caller sends GET /orders/{id}"), part
    assert lines_after(part, FR_001, 1) == ["Status: verified"], part
    assert [line for line in r.lines if line.startswith("Source:")] == []


@given(ST, BN, SOURCE_LINES)
def test_the_source_lines_are_left_out_for_another_stack(stacks_case):
    """@prd T-581.13"""
    run_1 = stacks_case.context("python CTX docs/prd/orders --area import --stack go")
    run_2 = stacks_case.context("python CTX docs/prd/orders --area import --stack go --json")
    for r in (run_1, run_2):
        check(r, exit=0, stderr="")
    assert part_lines(run_1, "Requirements") == requirements("Status: verified")
    parts = value_at(json_doc(run_2), "parts")
    assert [e for e in parts if "src/orders/" in e["text"]] == []


@given(ST, BN, STALE_SOURCE, GI)
def test_no_code_part_and_exit_0_for_another_stack(stacks_case):
    """@prd T-581.14"""
    run_1 = stacks_case.context(
        "python CTX docs/prd/orders --area import --stack go --for implement"
    )
    run_2 = stacks_case.context("python CTX docs/prd/orders --area import --for implement")
    run_3 = stacks_case.context(
        "python CTX docs/prd/orders --area import --stack go --for implement --json"
    )
    check(run_1, exit=0, stderr="")
    check(run_2, exit=1, stderr="")
    check(run_3, exit=0, stderr="")
    titles = part_titles(run_2)
    assert "## Code" in titles, titles
    assert part_titles(run_1) == [title for title in titles if title != "## Code"]
    code = part_lines(run_2, "Code")
    assert "### src/importer.py:3 @4b57c73" in code, code
    assert any(line.startswith("STALE: ") for line in code), code
    assert [line for line in run_1.lines if line.startswith(("Source:", "STALE:"))] == []
    assert [e for e in value_at(json_doc(run_3), "parts") if e["title"] == "Code"] == []


def index_in_part(lines: list[str], title: str, prefix: str) -> int:
    """The index in `lines` of the one line of the part `## <title>` that starts with `prefix`."""
    head = f"## {title}"
    assert lines.count(head) == 1, f"{head!r} stands {lines.count(head)} times"
    start = lines.index(head)
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")), len(lines))
    found = [i for i in range(start, end) if lines[i].startswith(prefix)]
    assert len(found) == 1, f"{len(found)} lines of {head!r} start with {prefix!r}: {lines[start:end]!r}"
    return found[0]


@given(ST, BN, SOURCE_LINES)
def test_the_pack_of_the_main_stack_is_the_pack_without_stack(stacks_case):
    """@prd T-581.15"""
    run_1 = stacks_case.context("python CTX docs/prd/orders --area import --stack python")
    run_2 = stacks_case.context("python CTX docs/prd/orders --area import")
    for r in (run_1, run_2):
        check(r, exit=0, stderr="")
    # Split at "\n" alone, so joining the lines again gives the same bytes.
    lines = run_1.stdout_bytes.decode("utf-8").split("\n")
    others = run_2.stdout_bytes.decode("utf-8").split("\n")
    lines[index_in_part(lines, "Header", "pack ")] = others[index_in_part(others, "Header", "pack ")]
    assert lines.count("Stack: python (main)") == 1, run_1.stdout
    lines.remove("Stack: python (main)")
    # The Stack part ends with its last item and one closing empty line; the four lines stand before it.
    start = lines.index("## Stack")
    end = next(i for i in range(start + 1, len(lines)) if lines[i].startswith("## "))
    assert lines[end - 5:end] == [
        "", "### Profile (stacks/python.md)", "", "- Language: Python 3.12", "",
    ], lines[start:end]
    del lines[end - 5:end - 1]
    assert "\n".join(lines).encode("utf-8") == run_2.stdout_bytes
    part = part_lines(run_1, "Requirements")
    assert lines_after(part, FR_001, 3) == [LIVE, SOURCE, SOURCE_MORE], part


@given(ST, BN, STALE_SOURCE, GI)
def test_the_code_part_and_exit_code_of_the_main_stack(stacks_case):
    """@prd T-581.16"""
    run_1 = stacks_case.context(
        "python CTX docs/prd/orders --area import --stack python --for implement"
    )
    run_2 = stacks_case.context("python CTX docs/prd/orders --area import --for implement")
    for r in (run_1, run_2):
        check(r, exit=1, stderr="")
    code = part_lines(run_1, "Code")
    assert code == part_lines(run_2, "Code")
    assert any(line.startswith("STALE: ") for line in code), code
    assert part_titles(run_1) == part_titles(run_2)


@given(ST, BN, SOURCE_LINES)
def test_without_stack_the_pack_reads_no_stack_file(stacks_case):
    """@prd T-581.26"""
    run_1 = stacks_case.context("python CTX docs/prd/orders --area import")
    run_2 = stacks_case.context("python CTX docs/prd/orders --area import --json")
    for r in (run_1, run_2):
        check(r, exit=0, stderr="")
    assert part_lines(run_1, "Requirements") == requirements(LIVE, SOURCE, SOURCE_MORE)
    assert [line for line in run_1.lines if line.startswith(("Stack: ", "### Profile"))] == []
    doc = json_doc(run_2)
    assert keys_at(doc, "") == ["interface", "kind", "prd", "mode", "area", "ids", "parts"]
    stack_files = ("stacks/go.md", "stacks/python.md")
    assert [e for e in value_at(doc, "parts") if e["file"] in stack_files] == []
