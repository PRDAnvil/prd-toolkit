"""A requirement's status in a stack when a test case is one stack's own (FR-576), black box:
test-cases/stacks.yaml."""
from stacks_support import (  # noqa: F401  (stacks_case is a fixture)
    BG,
    BN,
    CASE_5_OUTPUT,
    CG,
    CP,
    CR,
    ST,
    T5,
    check,
    given,
    json_doc,
    json_equal,
    replace_with,
    stacks_case,
    stacks_key,
)

STATUS_GO = "python STATUS --stack go docs/prd/orders"
VERIFIED = ["## Stacks", "", "go import: live 0, verified 1, built 0, approved 0, behind 0"]
BEHIND = ["## Stacks", "", "go import: live 0, verified 0, built 0, approved 1, behind 1"]

# "replace line 85 of test-cases/import.yaml with …": the output line of T-001.5, changed.
OUTPUT_CHANGED = replace_with(
    "test-cases/import.yaml", 85, "    output: {status: ok, inserted: 1, skipped: 1}", was=CASE_5_OUTPUT
)


@given(ST, BN, T5, CP)
def test_a_case_of_python_alone_added_leaves_go_verified(stacks_case):
    """@prd T-576.10"""
    check(stacks_case.status(STATUS_GO), exit=0, exact_lines=VERIFIED, stderr="")


@given(ST, BN, T5, CG)
def test_a_case_of_go_alone_added_puts_go_behind(stacks_case):
    """@prd T-576.11"""
    run_1 = stacks_case.status(STATUS_GO)
    run_2 = stacks_case.status("python STATUS --json --stack go docs/prd/orders")
    check(run_1, exit=0, exact_lines=BEHIND, stderr="")
    check(run_2, exit=0, stderr="")
    doc = json_doc(run_2)
    expected = {
        "interface": 1,
        "kind": "status",
        "prd": "orders",
        "version": "1.0.0",
        "items": [
            {
                "part": "Stacks",
                "id": "go/import",
                "text": "go import: live 0, verified 0, built 0, approved 1, behind 1",
            }
        ],
        "stacks": {"go": {"import": {"live": 0, "verified": 0, "built": 0, "approved": 1, "behind": ["FR-001"]}}},
    }
    assert json_equal(doc, expected), f"stdout is {doc!r}, not {expected!r}"


@given(ST, BN, stacks_key("import", 20, "  stacks: [python]", becomes=21))
def test_a_shared_case_made_pythons_alone_puts_go_behind(stacks_case):
    """@prd T-576.12"""
    check(stacks_case.status(STATUS_GO), exit=0, exact_lines=BEHIND, stderr="")


@given(ST, T5, CG, BG)
def test_a_row_with_the_digest_that_covers_gos_own_case_is_verified(stacks_case):
    """@prd T-576.13"""
    check(stacks_case.status(STATUS_GO), exit=0, exact_lines=VERIFIED, stderr="")


@given(ST, T5, CG, BG, OUTPUT_CHANGED)
def test_gos_own_case_changed_puts_go_behind(stacks_case):
    """@prd T-576.14"""
    check(stacks_case.status(STATUS_GO), exit=0, exact_lines=BEHIND, stderr="")


@given(ST, BN, T5, CP, OUTPUT_CHANGED)
def test_pythons_own_case_changed_leaves_go_verified(stacks_case):
    """@prd T-576.15"""
    check(stacks_case.status(STATUS_GO), exit=0, exact_lines=VERIFIED, stderr="")


@given(ST, BN, T5, CR)
def test_a_case_of_a_stack_the_folder_lacks_leaves_go_verified(stacks_case):
    """@prd T-576.16"""
    check(stacks_case.status(STATUS_GO), exit=0, exact_lines=VERIFIED, stderr="")
