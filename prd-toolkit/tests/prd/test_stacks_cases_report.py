"""The Stacks part of the status report and --stack (FR-577; test-cases/stacks.yaml)."""
from __future__ import annotations

from stacks_support import (  # noqa: F401 (stacks_case is a fixture)
    AD,
    BN,
    F3,
    GM,
    MS,
    PY,
    S0,
    ST,
    check,
    given,
    json_doc,
    json_equal,
    keys_at,
    part_lines,
    part_titles,
    stacks_case,
    value_at,
)

REPORT = "python STATUS docs/prd/orders"
REPORT_JSON = "python STATUS --json docs/prd/orders"
TITLES = [
    "## Next", "## Header", "## Requirements", "## Areas", "## Adoption map", "## Not built", "## Not verified",
    "## Open errors", "## Upstreams", "## Consumers", "## Change sets", "## CI", "## Deployed", "## Matrix",
]
NO_RUST = "stack 'rust' is not a stack of this PRD"


@given(ST, BN)
def test_t577_1_part_after_matrix(stacks_case):
    """@prd T-577.1"""
    r = stacks_case.status(REPORT)
    check(r, exit=0, stderr="")
    assert part_titles(r) == TITLES + ["## Stacks"]
    assert part_lines(r, "Stacks") == [
        "## Stacks", "", "go import: live 0, verified 1, built 0, approved 0, behind 0"]


@given(S0, F3, MS(16), PY, GM)
def test_t577_2_no_listed_area(stacks_case):
    """@prd T-577.2"""
    r = stacks_case.status(REPORT)
    check(r, exit=0, stderr="")
    assert part_titles(r) == TITLES + ["## Stacks"]
    assert part_lines(r, "Stacks") == ["## Stacks", "", "None."]


@given(S0)
def test_t577_3_no_stacks_folder(stacks_case):
    """@prd T-577.3"""
    r = stacks_case.status(REPORT)
    check(r, exit=0, stderr="")
    assert part_titles(r) == TITLES


@given(S0)
def test_t577_4_no_stacks_folder_json(stacks_case):
    """@prd T-577.4"""
    r = stacks_case.status(REPORT_JSON)
    check(r, exit=0, stderr="")
    doc = json_doc(r)
    assert keys_at(doc, "") == ["interface", "kind", "prd", "version", "items"]
    assert [item for item in doc["items"] if item["part"] == "Stacks"] == []


@given(ST, BN)
def test_t577_5_json_items_and_key(stacks_case):
    """@prd T-577.5"""
    r = stacks_case.status(REPORT_JSON)
    check(r, exit=0, stderr="")
    doc = json_doc(r)
    assert keys_at(doc, "") == ["interface", "kind", "prd", "version", "items", "stacks"]
    assert keys_at(doc, "stacks") == ["go"]
    assert keys_at(doc, "stacks.go") == ["import"]
    assert keys_at(doc, "stacks.go.import") == ["live", "verified", "built", "approved", "behind"]
    stacks = {"go": {"import": {"live": 0, "verified": 1, "built": 0, "approved": 0, "behind": []}}}
    assert json_equal(value_at(doc, "stacks"), stacks), doc["stacks"]
    items = doc["items"]
    assert list(items[-1].items()) == [
        ("part", "Stacks"),
        ("id", "go/import"),
        ("text", "go import: live 0, verified 1, built 0, approved 0, behind 0"),
    ]
    assert items[-2]["part"] == "Matrix"
    assert [item for item in items[:-1] if item["part"] == "Stacks"] == []


@given(ST)
def test_t577_6_stack_json(stacks_case):
    """@prd T-577.6"""
    r = stacks_case.status("python STATUS --json --stack go docs/prd/orders")
    check(r, exit=0, stderr="")
    doc = json_doc(r)
    expected = {
        "interface": 1, "kind": "status", "prd": "orders", "version": "1.0.0",
        "items": [{"part": "Stacks", "id": "go/import",
                   "text": "go import: live 0, verified 0, built 0, approved 1, behind 1"}],
        "stacks": {"go": {"import": {"live": 0, "verified": 0, "built": 0, "approved": 1, "behind": ["FR-001"]}}},
    }
    assert json_equal(doc, expected), doc
    assert list(doc)[:6] == ["interface", "kind", "prd", "version", "items", "stacks"]


@given(ST)
def test_t577_7_stack_with_no_area(stacks_case):
    """@prd T-577.7"""
    r1 = stacks_case.status("python STATUS --stack python docs/prd/orders")
    r2 = stacks_case.status("python STATUS --json --stack python docs/prd/orders")
    for r in (r1, r2):
        check(r, exit=0, stderr="")
    check(r1, exact_lines=["## Stacks", "", "None."])
    doc = json_doc(r2)
    expected = {
        "interface": 1, "kind": "status", "prd": "orders", "version": "1.0.0",
        "items": [{"part": "Stacks", "id": None, "text": "None."}],
        "stacks": {},
    }
    assert json_equal(doc, expected), doc


@given(ST)
def test_t577_8_unknown_stack(stacks_case):
    """@prd T-577.8"""
    r = stacks_case.status("python STATUS --stack rust docs/prd/orders")
    check(r, exit=2, stdout="", stderr=f"prd_status: {NO_RUST}\n")


@given(ST)
def test_t577_9_unknown_stack_json(stacks_case):
    """@prd T-577.9"""
    r = stacks_case.status("python STATUS --json --stack rust docs/prd/orders")
    check(r, exit=2, stderr=f"prd_status: {NO_RUST}\n")
    doc = json_doc(r)
    assert json_equal(doc, {"interface": 1, "kind": "status", "error": NO_RUST}), doc


@given(S0)
def test_t577_10_stack_without_stacks_folder(stacks_case):
    """@prd T-577.10"""
    r = stacks_case.status("python STATUS --stack go docs/prd/orders")
    check(r, exit=2, stdout="", stderr="prd_status: stack 'go' is not a stack of this PRD\n")


@given(ST, BN, AD)
def test_t577_11_order_of_lines(stacks_case):
    """@prd T-577.11"""
    r = stacks_case.status(REPORT)
    check(r, exit=0, stderr="")
    assert part_lines(r, "Stacks") == [
        "## Stacks",
        "",
        "ada import: live 0, verified 0, built 0, approved 1, behind 0",
        "ada api: live 0, verified 0, built 0, approved 3, behind 0",
        "go import: live 0, verified 1, built 0, approved 0, behind 0",
    ]
