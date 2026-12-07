"""Characterization tests of `prd brief scope`'s document (features/briefs.md FR-359; test-cases/briefs.yaml)."""
from briefs_support import (  # noqa: F401
    REPO, C, assert_json_at, assert_keys_at, assert_refused, case_tmp, given, json_at, one_json, run, snapshot,
)

BLOCK_FR005 = (
    "### FR-005 Print the monthly report\n"
    "Status: approved\n"
    "Acceptance (EARS):\n"
    "- AC-005.1 When asked for a month, the report command shall print one line per order of that month.\n"
    "Errors: -\n"
    "Tests: T-005.1 [integration], T-005.2 [judged]  (test-cases/reports.yaml)"
)


@given("BN")
def test_scope_document(case_tmp):
    """@prd T-359.1"""
    tmp = case_tmp
    before = snapshot(tmp)
    res = run(tmp, "BRIEF scope docs/prd/orders reports")
    assert res.exit == 0, res.stderr
    assert res.err == b"", res.stderr
    doc = one_json(res)
    assert_keys_at(doc, {
        "": ["interface", "kind", "scope", "brief", "exists", "state", "made-from", "members"],
        "members.0": ["prd", "dir", "version", "area", "pack", "blocks", "glossary", "questions", "cited"],
        "members.0.pack": ["name", "version", "source", "guide", "render"],
    })
    assert_json_at(doc, {
        "interface": 1,
        "kind": "brief-scope",
        "scope": "reports",
        "brief": "briefs/reports.md",
        "exists": False,
        "state": "in-development",
        "made-from": {"orders": "1.0.0"},
        "members.0.prd": "orders",
        "members.0.dir": f"{tmp}/docs/prd/orders",
        "members.0.version": "1.0.0",
        "members.0.area": "reports",
    })
    assert len(doc["members"]) == 1, doc["members"]
    assert snapshot(tmp) == before


def _cited_part(stdout: str) -> str:
    """The lines after `## Cited` up to the line before the next `## ` line (or to the last line), joined by \\n,
    with empty lines removed at both ends."""
    lines = stdout.splitlines()
    assert "## Cited" in lines, f"prd context printed no `## Cited` line:\n{stdout}"
    part = lines[lines.index("## Cited") + 1:]
    for i, line in enumerate(part):
        if line.startswith("## "):
            part = part[:i]
            break
    while part and part[0] == "":
        part = part[1:]
    while part and part[-1] == "":
        part = part[:-1]
    return "\n".join(part)


@given("BN", "NQ1", "NQ2")
def test_blocks_glossary_questions_cited(case_tmp):
    """@prd T-359.2"""
    tmp = case_tmp
    run_1 = run(tmp, "BRIEF scope docs/prd/orders reports")
    run_2 = run(tmp, "CONTEXT docs/prd/orders --area reports")
    for res in (run_1, run_2):
        assert res.exit == 0, res.stderr
        assert res.err == b"", res.stderr
    doc = one_json(run_1)
    assert_json_at(doc, {
        "members.0.blocks.0": {"id": "FR-005", "title": "Print the monthly report", "status": "approved",
                               "text": BLOCK_FR005},
        "members.0.blocks.2.id": "FR-007",
        "members.0.blocks.2.status": "live (since 1.0.0)",
        "members.0.glossary": [{"term": "order", "meaning": "A customer's request for goods, stored once per order key"}],
        "members.0.questions": ["Who signs off the monthly report?",
                                "A-01: Reports count only shipped orders (awaiting Sample Owner)"],
    })
    blocks = json_at(doc, "members.0.blocks")
    assert [b["id"] for b in blocks] == ["FR-005", "FR-006", "FR-007"], blocks
    assert json_at(doc, "members.0.cited") == _cited_part(run_2.stdout)


@given("BN", "BP:plain")
def test_pack_guide_and_render(case_tmp):
    """@prd T-359.3"""
    tmp = case_tmp
    run_1 = run(tmp, "BRIEF scope docs/prd/orders import")
    run_2 = run(tmp, "BRIEF scope docs/prd/orders reports")
    for res in (run_1, run_2):
        assert res.exit == 0, res.stderr
        assert res.err == b"", res.stderr
    assert_json_at(one_json(run_1), {"members.0.pack": {
        "name": "service", "version": "1.0.0", "source": "prd-toolkit",
        "guide": f"{REPO}/prd-toolkit/packs/service/brief.md", "render": None}})
    assert_json_at(one_json(run_2), {"members.0.pack": {
        "name": "plain", "version": "1.0.0", "source": "plain-kit@example",
        "guide": f"{tmp}/plug/prd-packs/plain/brief.md", "render": None}})


@given("BN", "BP:bare")
def test_pack_without_brief_key(case_tmp):
    """@prd T-359.4"""
    tmp = case_tmp
    res = run(tmp, "BRIEF scope docs/prd/orders reports")
    assert res.exit == 0, res.stderr
    assert res.err == b"", res.stderr
    assert_json_at(one_json(res), {"members.0.pack": {
        "name": "bare", "version": "1.0.0", "source": "bare-kit@example", "guide": None, "render": None}})


@given("BN")
def test_scope_refusals(case_tmp):
    """@prd T-359.5"""
    tmp = case_tmp
    before = snapshot(tmp)
    assert_refused(run(tmp, "BRIEF scope docs/prd/nope reports"), 2, "prd_brief: scope: docs/prd/nope: no prd.md\n")
    assert_refused(run(tmp, "BRIEF scope docs/prd/orders billing"), 2, "prd_brief: scope: no area 'billing' in orders\n")
    assert_refused(run(tmp, "BRIEF scope docs/prd/orders CS-009"), 2,
                   "prd_brief: scope: no change-set record changes/CS-009.md in orders\n")
    assert snapshot(tmp) == before


@given("BCS", "BD")
def test_member_not_found(case_tmp):
    """@prd T-359.6"""
    tmp = case_tmp
    c_before = (tmp / "up" / C).read_bytes()
    assert_refused(run(tmp, "BRIEF scope docs/prd/orders CS-007", cwd=tmp / "up"), 2,
                   f"prd_brief: scope: member billing not found at {tmp}/down/docs/prd/billing\n")
    assert (tmp / "up" / C).read_bytes() == c_before


@given("BCS")
def test_change_set_scope(case_tmp):
    """@prd T-359.7"""
    tmp = case_tmp
    res = run(tmp, "BRIEF scope docs/prd/orders CS-007", cwd=tmp / "up")
    assert res.exit == 0, res.stderr
    assert res.err == b"", res.stderr
    doc = one_json(res)
    assert_keys_at(doc, {"made-from": ["orders", "billing"]})
    assert_json_at(doc, {
        "scope": "CS-007",
        "brief": "briefs/CS-007.md",
        "exists": True,
        "state": "in-development",
        "made-from": {"orders": "1.0.0", "billing": "1.0.0"},
        "members.0.prd": "orders",
        "members.0.area": "reports",
        "members.0.dir": f"{tmp}/up/docs/prd/orders",
        "members.1.prd": "billing",
        "members.1.area": "import",
        "members.1.dir": f"{tmp}/down/docs/prd/billing",
    })
    assert len(doc["members"]) == 2, doc["members"]
