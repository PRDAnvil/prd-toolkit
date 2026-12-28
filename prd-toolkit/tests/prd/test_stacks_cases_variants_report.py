"""FR-580, the Variants part of the status report: black-box tests of test-cases/stacks.yaml."""
from stacks_support import (  # noqa: F401  (stacks_case is a fixture)
    BN,
    S0,
    ST,
    VA,
    append,
    check,
    given,
    json_doc,
    json_equal,
    keys_at,
    part_lines,
    part_titles,
    replace_with,
    stacks_case,
    value_at,
)

REPORT = "python STATUS docs/prd/orders"
REPORT_JSON = "python STATUS --json docs/prd/orders"
# The report's titles up to the Matrix part, as T-580.1, T-580.3, T-580.4 and T-580.8 list them.
TITLES = [
    "## Next", "## Header", "## Requirements", "## Areas", "## Adoption map", "## Not built",
    "## Not verified", "## Open errors", "## Upstreams", "## Consumers", "## Change sets", "## CI",
    "## Deployed", "## Matrix",
]


def check_item(item: dict, part: str, id_: str | None, text: str) -> None:
    """An entry of `items` with exactly the keys part, id and text, in that order, and these values."""
    assert list(item) == ["part", "id", "text"], item
    assert item == {"part": part, "id": id_, "text": text}


@given(ST, BN, VA)
def test_the_variants_part_is_the_last_part(stacks_case):
    """@prd T-580.1"""
    r = stacks_case.status(REPORT)
    check(r, exit=0, stderr="")
    assert part_titles(r) == [*TITLES, "## Stacks", "## Variants"]
    assert part_lines(r, "Variants") == ["## Variants", "", "python: releasable", "go: releasable"]


@given(
    ST,
    VA,
    replace_with("features/api.md", 10, "Status: built", was="Status: live (since 1.0.0)"),
)
def test_the_blocking_ids_come_in_the_matrix_order(stacks_case):
    """@prd T-580.2"""
    r = stacks_case.status(REPORT)
    check(r, exit=0, stderr="")
    assert part_lines(r, "Variants") == [
        "## Variants",
        "",
        "python: 1 blocking: FR-002 (built in python; its tests have not passed)",
        "go: 2 blocking: FR-002 (built in python; its tests have not passed), FR-001 (behind in go)",
    ]


@given(
    ST,
    BN,
    append(
        "operations.md",
        "",
        "## Variants",
        "",
        "| Variant | Stack | Deliverables | Needs |",
        "|---|---|---|---|",
        "| ada | ada | code | none |",
        so=("| ada | ada | code | none |", 53),
    ),
)
def test_a_section_that_gives_no_variant_prints_none(stacks_case):
    """@prd T-580.3"""
    r = stacks_case.status(REPORT)
    check(r, exit=0, stderr="")
    assert part_titles(r) == [*TITLES, "## Stacks", "## Variants"]
    assert part_lines(r, "Variants") == ["## Variants", "", "None."]


@given(ST, BN)
def test_no_variants_section_gives_no_part_no_item_and_no_key(stacks_case):
    """@prd T-580.4"""
    run_1 = stacks_case.status(REPORT)
    run_2 = stacks_case.status(REPORT_JSON)
    check(run_1, exit=0, stderr="")
    check(run_2, exit=0, stderr="")

    assert part_titles(run_1) == [*TITLES, "## Stacks"]

    doc = json_doc(run_2)
    assert keys_at(doc, "") == ["interface", "kind", "prd", "version", "items", "stacks"]
    assert [item for item in doc["items"] if item["part"] == "Variants"] == []


@given(ST, VA)
def test_json_gives_the_variants_items_and_object(stacks_case):
    """@prd T-580.5"""
    r = stacks_case.status(REPORT_JSON)
    check(r, exit=0, stderr="")
    doc = json_doc(r)

    assert keys_at(doc, "") == ["interface", "kind", "prd", "version", "items", "stacks", "variants"]
    assert keys_at(doc, "variants") == ["python", "go"]
    assert keys_at(doc, "variants.python") == ["stack", "deliverables", "releasable", "blocking"]
    assert keys_at(doc, "variants.go") == ["stack", "deliverables", "releasable", "blocking"]

    want = {
        "python": {"stack": "python", "deliverables": ["code"], "releasable": True, "blocking": []},
        "go": {
            "stack": "go",
            "deliverables": ["binary-linux-amd64"],
            "releasable": False,
            "blocking": [{"id": "FR-001", "reason": "behind in go"}],
        },
    }
    got = value_at(doc, "variants")
    assert json_equal(got, want), f"variants is {got!r}, not {want!r}"

    items = doc["items"]
    assert len(items) >= 3, items
    check_item(items[-2], "Variants", "python", "python: releasable")
    check_item(items[-1], "Variants", "go", "go: 1 blocking: FR-001 (behind in go)")
    assert items[-3]["part"] == "Stacks", items[-3]


@given(
    ST,
    BN,
    append(
        "operations.md",
        "",
        "## Variants",
        "",
        "| Variant | Stack | Deliverables | Needs |",
        "|---|---|---|---|",
        "| ada | ada | code | none |",
        so=("| ada | ada | code | none |", 53),
    ),
)
def test_json_with_no_variant_gives_a_none_item_and_an_empty_object(stacks_case):
    """@prd T-580.6"""
    r = stacks_case.status(REPORT_JSON)
    check(r, exit=0, stderr="")
    doc = json_doc(r)

    assert keys_at(doc, "") == ["interface", "kind", "prd", "version", "items", "stacks", "variants"]
    assert value_at(doc, "variants") == {}
    check_item(doc["items"][-1], "Variants", None, "None.")
    assert len([item for item in doc["items"] if item["part"] == "Variants"]) == 1


@given(ST, VA)
def test_with_stack_the_report_holds_no_variants(stacks_case):
    """@prd T-580.7"""
    run_1 = stacks_case.status("python STATUS --stack go docs/prd/orders")
    run_2 = stacks_case.status("python STATUS --json --stack go docs/prd/orders")
    check(run_1, exit=0, stderr="")
    check(run_2, exit=0, stderr="")

    line = "go import: live 0, verified 0, built 0, approved 1, behind 1"
    check(run_1, exact_lines=["## Stacks", "", line])

    want = {
        "interface": 1,
        "kind": "status",
        "prd": "orders",
        "version": "1.0.0",
        "items": [{"part": "Stacks", "id": "go/import", "text": line}],
        "stacks": {
            "go": {
                "import": {
                    "live": 0, "verified": 0, "built": 0, "approved": 1, "behind": ["FR-001"],
                }
            }
        },
    }
    got = json_doc(run_2)
    assert json_equal(got, want), f"stdout is {got!r}, not {want!r}"


@given(S0, VA)
def test_with_no_stacks_folder_the_report_holds_no_stacks_and_no_variants(stacks_case):
    """@prd T-580.8"""
    run_1 = stacks_case.status(REPORT)
    run_2 = stacks_case.status(REPORT_JSON)
    check(run_1, exit=0, stderr="")
    check(run_2, exit=0, stderr="")

    assert part_titles(run_1) == TITLES

    doc = json_doc(run_2)
    assert keys_at(doc, "") == ["interface", "kind", "prd", "version", "items"]
    assert [item for item in doc["items"] if item["part"] == "Variants"] == []
