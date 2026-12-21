"""The pending gates and their listing (features/gates.md FR-521 to FR-528; test-cases/gates.yaml)."""
import pytest

from gates_support import DRY, Q1, append_lines, assert_json_at, case, given, insert_after_under, one_json_line, replace_once, write  # noqa: F401

E001 = "error-class:E-001 The importer stops at row 1000"


@given("IC0", "GV")
def test_approval_gate(case):
    """@prd T-521.1"""
    r = case.run("python GATES list PRD --json")
    assert r.exit == 0, r.err
    assert_json_at(r.stdout, {
        "gates.0.id": "approval:main",
        "gates.0.kind": "approval",
        "gates.0.title": "Approve orders 1.0.0",
        "gates.0.question": "Refuse an empty import file. Approve it, or send it back with changes?",
        "gates.0.evidence": [DRY, "touches: FR-001"],
        "gates.0.choices": ["approve", "changes"],
        "gates.0.source": ".prd-review.json",
        "gates.1.id": "error-class:E-001",
    })


def _no_restate(c):
    v = c.verdict()
    del v["restate"]
    c.set_verdict(v)


@given("IC0", "GV", _no_restate)
def test_approval_gate_no_restate(case):
    """@prd T-521.2"""
    r = case.run("python GATES list PRD --json")
    assert r.exit == 0, r.err
    assert_json_at(r.stdout, {"gates.0.question": "Initial release Approve it, or send it back with changes?"})


def _ready_false(c):
    v = c.verdict()
    v["ready"] = False
    c.set_verdict(v)


def _digest_stale(c):
    append_lines(c.PRD / "nfr.md", ["x"])


def _not_pending(c):
    replace_once(c.PRD / "prd.md", "Initial release; pending", "Initial release; no dry run (fixture)")


def _not_json(c):
    write(c.PRD / ".prd-review.json", "{")


def _no_touches(c):
    v = c.verdict()
    del v["touches"]
    c.set_verdict(v)


@pytest.mark.parametrize("case", [
    pytest.param(("IC0", "GV", _ready_false), id="ready_false"),
    pytest.param(("IC0", "GV", _digest_stale), id="digest_stale"),
    pytest.param(("IC0", "GV", _not_pending), id="not_pending"),
    pytest.param(("IC0", "GV", _not_json), id="not_json"),
    pytest.param(("IC0", "GV", _no_touches), id="no_touches"),
], indirect=True)
def test_no_approval_gate(case):
    """@prd T-521.3"""
    r = case.run("python GATES list PRD")
    assert r.exit == 0, r.err
    assert r.out.splitlines() == [E001]


def _wt_gate(c):
    write(c.PRDW / "errors.md", "# Error ledger\n")
    c.GV(c.PRDW)


@given("IC0", _wt_gate)
def test_worktrees(case):
    """@prd T-522.1"""
    r1 = case.run("python GATES list PRD --worktrees --json")
    assert r1.exit == 0, r1.err
    doc1 = assert_json_at(r1.stdout, {"gates.0.id": "approval:other", "gates.0.path": case.WT,
                                      "gates.1.id": "error-class:E-001"})
    r2 = case.run("python GATES list PRD --json")
    # relations
    assert "path" not in doc1["gates"][1], doc1["gates"][1]
    doc2 = one_json_line(r2.stdout)
    assert [g["id"] for g in doc2["gates"]] == ["error-class:E-001"], doc2
    assert all("path" not in g for g in doc2["gates"]), doc2


@given("IC0")
def test_error_class_gate(case):
    """@prd T-523.1"""
    r = case.run("python GATES list PRD --json")
    assert r.exit == 0, r.err
    assert_json_at(r.stdout, {"gates.0.id": "error-class:E-001", "gates.0.kind": "error-class",
                              "gates.0.title": "The importer stops at row 1000", "gates.0.question": Q1,
                              "gates.0.evidence": [], "gates.0.source": "errors.md:3"})


@given("IC0", "NR3")
def test_deploy_step_gate(case):
    """@prd T-524.1"""
    r = case.run("python GATES list PRD --json")
    assert r.exit == 0, r.err
    assert_json_at(r.stdout, {
        "gates.1.id": "deploy-step:20261111T090000Z-all:2",
        "gates.1.title": "Run 20261111T090000Z-all step 2: Approve production",
        "gates.1.question": 'Approve production. read the staging result and reply "deploy production"',
        "gates.1.evidence": ['Check: the reply says "deploy production"'],
        "gates.1.choices": ["confirm"],
        "gates.1.source": "operations.md",
    })


@given("IC0", "NR3", "NR5")
def test_deploy_step_confirmed(case):
    """@prd T-524.2"""
    r = case.run("python GATES list PRD")
    assert r.exit == 0, r.err
    assert r.out.splitlines() == [E001]


@given("IC0", "NR4")
def test_unreadable_run_log(case):
    """@prd T-525.1"""
    r = case.run("python GATES list PRD --json")
    assert r.exit == 0, r.err
    assert_json_at(r.stdout, {
        "gates.1.id": "deploy-step:20261112T090000Z-all:unreadable",
        "gates.1.title": "run log 20261112T090000Z-all could not be read",
        "gates.1.question": "Expecting value: line 1 column 1 (char 0)",
        "gates.1.evidence": [],
        "gates.1.choices": [],
        "gates.1.source": "operations.md",
    })


@given("IC0", "NR4")
def test_unreadable_run_log_answer(case):
    """@prd T-525.2"""
    r = case.run("python GATES answer PRD deploy-step:20261112T090000Z-all:unreadable --reply go")
    assert r.exit == 1
    assert r.stdout == b""
    assert r.stderr == (b"refused: run log 20261112T090000Z-all could not be read: "
                        b"Expecting value: line 1 column 1 (char 0)\n")
    assert not case.LOG.exists()


@given("IC0", "GB1")
def test_adoption_gate(case):
    """@prd T-526.1"""
    r = case.run("python GATES list PRD --json")
    assert r.exit == 0, r.err
    assert_json_at(r.stdout, {
        "gates.1.id": "adoption:billing",
        "gates.1.title": "Adopt area billing",
        "gates.1.question": "1 of 1 items of area billing are open. Answer each, then mark the area done.",
        "gates.1.evidence": [],
        "gates.1.choices": ["confirm", "correct", "bug", "ask", "done"],
        "gates.1.source": ".prd-confirm-billing.json",
        "gates.1.items": ["FR-008"],
    })


@given("IC0", "NA1")
def test_adoption_gate_no_items(case):
    """@prd T-526.2"""
    r = case.run("python GATES list PRD --json")
    assert r.exit == 0, r.err
    assert_json_at(r.stdout, {
        "gates.1.id": "adoption:billing",
        "gates.1.question": "0 of 0 items of area billing are open. Answer each, then mark the area done.",
        "gates.1.choices": ["done"],
        "gates.1.items": [],
    })


@given("IC0", "NA1")
def test_adoption_gate_done_or_missing(case):
    """@prd T-526.3"""
    write(case.answers_file, '{"done": true}\n')
    r1 = case.run("python GATES list PRD")
    assert r1.exit == 0, r1.err
    assert r1.out.splitlines() == [E001]
    case.answers_file.unlink()
    r2 = case.run("python GATES list PRD")
    assert r2.exit == 0, r2.err
    assert r2.out.splitlines() == [E001]


@given("IC0", "GS")
def test_signoff_gate(case):
    """@prd T-527.1"""
    r = case.run("python GATES list PRD --json")
    assert r.exit == 0, r.err
    assert_json_at(r.stdout, {
        "gates.1.id": "signoff:T-001.9",
        "gates.1.title": "Sign off T-001.9",
        "gates.1.question": "Sample Owner walks the steps of T-001.9 and reports the result: pass or fail.",
        "gates.1.evidence": ["Open the import page", "Upload a file with no header"],
        "gates.1.choices": ["pass", "fail"],
        "gates.1.source": f"test-cases/import.yaml:{case.L9}",
    })


def _signed(c):
    insert_after_under(c.PRD / "testing.md", "## Sign-offs", "|---|---|---|---|",
                       "| T-001.9 | Sample Owner | 2026-11-05 | pass |")


@given("IC0", "GS", _signed)
def test_signoff_signed(case):
    """@prd T-527.2"""
    r = case.run("python GATES list PRD")
    assert r.exit == 0, r.err
    assert r.out.splitlines() == [E001]


@given("IC0", "NR3", "NA1", "GS", "GV")
def test_order(case):
    """@prd T-528.1"""
    r = case.run("python GATES list PRD")
    assert r.exit == 0, r.err
    assert r.out.splitlines() == [
        "approval:main Approve orders 1.0.0",
        E001,
        "deploy-step:20261111T090000Z-all:2 Run 20261111T090000Z-all step 2: Approve production",
        "adoption:billing Adopt area billing",
        "signoff:T-001.9 Sign off T-001.9",
    ]
