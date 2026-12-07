"""links: the citations a PRD makes of upstream items (test-cases/links.yaml, FR-459)."""
from links_support import expect, given, ws  # noqa: F401  (ws is the fixture)

LOCKED = "links.md: locked orders 1.0.0 at <HU> (main)"


def _extra_features(w):
    # a fifth line that is `Traces: UJ-01; ` followed by the token table:orders/Refunds between two backticks
    w.write(w.dash / "features" / "extra.md",
            ["# Extra", "", "### FR-099 Extra", "Status: approved", "Traces: UJ-01; " + "`table:orders/Refunds`"])


def _code_target_case(w):
    w.append(w.dash / "test-cases" / "import.yaml", ["T-099.1:", "  ac: AC-001.1", "  target: code:orders/payments"])


@given("LU", "LD", "LS", "LL", _extra_features, _code_target_case)
def test_traces_token_is_a_citation(ws):
    """@prd T-459.1"""
    r = ws.run("LINKS sync DASH orders", ws.down)
    expect(ws, r, exit=0, stdout="wrote contracts/upstream/orders/schema.sql\n" + LOCKED + "\n")
    snapshot = ws.dash / "contracts" / "upstream" / "orders" / "schema.sql"
    assert snapshot.is_file(), f"{snapshot} was not written"
    text = snapshot.read_text(encoding="utf-8")
    assert "\n" in text, f"{snapshot} has no line after its first: {text!r}"
    after_first = text.split("\n", 1)[1]
    assert after_first == ("-- one row per order\nCREATE TABLE orders (id INT, amount INT);\n"
                           "COMMENT ON TABLE orders IS 'orders';\nCREATE TABLE refunds (id INT);\n"), after_first


def _prose_not_cited(w):
    w.write(w.dash / "notes.md", ["Reads `orders/orders.amount`.", "Path `orders/refunds.py` is code.", "```",
                                  "`orders/refunds.id`", "```"])
    w.append(w.dash / "errors.md", ["See `orders/refunds.id`."])


@given("LU", "LD", "LS", "LL", _prose_not_cited)
def test_prose_citations_skip_code_files_and_ledgers(ws):
    """@prd T-459.2"""
    r = ws.run("LINKS sync DASH orders", ws.down)
    expect(ws, r, exit=0, stdout="wrote contracts/upstream/orders/schema.sql\n" + LOCKED + "\n")
    lines = (ws.dash / "contracts" / "upstream" / "orders" / "schema.sql").read_text(encoding="utf-8").splitlines()
    assert not [line for line in lines if "refunds" in line], lines


@given("LU", "LD", lambda w: w.append(w.dash / "test-cases" / "import.yaml",
                                      ["T-099.1:", "  ac: AC-001.1", "  target: table:billing/invoices"]))
def test_no_links_md_no_citation(ws):
    """@prd T-459.3"""
    r = ws.run("LINT DASH", ws.dash)
    expect(ws, r, stdout_not_contains=["upstream-refs", "snapshot-cited", "links-format"])
