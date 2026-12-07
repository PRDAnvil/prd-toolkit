"""links: `sync`, its refusals and what a snapshot file holds (test-cases/links.yaml, FR-441 to FR-443)."""
import yaml

from links_support import LL_DASH, expect, file_lines, given, ws  # noqa: F401  (ws is the fixture)

LOCKED = "links.md: locked orders 1.0.0 at <HU> (main)"
HEADER = "Snapshot of orders 1.0.0 at <HU>, written by prd_links.py sync. Do not edit."
BAD_LOCATION = "location must be a backticked path or a backticked <git URL>#<folder>"


def _notes(text):
    def step(w):
        w.write(w.dash / "notes.md", [text])
    step.__name__ = "notes"
    return step


def _unchanged_and_no_snapshot(ws, before):
    assert (ws.dash / "links.md").read_bytes() == before
    assert not (ws.dash / "contracts" / "upstream").exists()


def _text(path):
    assert path.is_file(), f"{path} does not exist"
    return path.read_text(encoding="utf-8")


def _after_first_line(path):
    text = _text(path)
    return text.split("\n", 1)[1] if "\n" in text else ""


# -- FR-441 --

@given("LU", "LD", "LS", "LL")
def test_sync_writes_cited_items(ws):
    """@prd T-441.1"""
    r = ws.run("LINKS sync DASH orders", ws.down)
    expect(ws, r, exit=0, stdout="wrote contracts/upstream/orders/schema.sql\n" + LOCKED + "\n")
    folder = ws.dash / "contracts" / "upstream" / "orders"
    assert sorted(p.name for p in folder.iterdir()) == ["schema.sql"]
    assert _text(folder / "schema.sql") == ws.sub(
        "-- " + HEADER + "\n-- one row per order\nCREATE TABLE orders (id INT, amount INT);\n"
        "COMMENT ON TABLE orders IS 'orders';\n")


def _stale_files(w):
    folder = w.dash / "contracts" / "upstream" / "orders"
    w.write(folder / ".keep", ["x"])
    w.write(folder / "old" / "extra.sql", ["-- x"])


@given("LU", "LD", "LS", "LL", "LY", _stale_files, _notes("Reads nothing."))
def test_sync_removes_what_it_did_not_write(ws):
    """@prd T-441.2"""
    r = ws.run("LINKS sync DASH orders", ws.down)
    expect(ws, r, exit=0, stdout=(
        "removed contracts/upstream/orders/old/extra.sql\nremoved contracts/upstream/orders/schema.sql\n"
        + LOCKED + "\nnote: nothing in this PRD cites orders/; the snapshot is empty\n"))
    folder = ws.dash / "contracts" / "upstream" / "orders"
    assert sorted(p.name for p in folder.iterdir()) == [".keep"]
    assert (folder / ".keep").read_bytes() == b"x\n"


@given("LU", "LD", "LS", "LL", lambda w: w.git(w.up, "tag", "v1"))
def test_sync_locks_the_row(ws):
    """@prd T-441.3"""
    r = ws.run("LINKS sync DASH orders --ref v1", ws.down)
    expect(ws, r, exit=0, stdout_contains_line="links.md: locked orders 1.0.0 at <HU> (v1)")
    want = list(LL_DASH)
    want[6] = ws.sub("| orders | `../up` | 1.0.0 | <HU> | verified |")
    assert file_lines(ws.dash / "links.md") == want


@given("LU", "LD", "LS", "LL", _notes("Reads nothing."))
def test_sync_nothing_cited(ws):
    """@prd T-441.4"""
    r = ws.run("LINKS sync DASH orders", ws.down)
    expect(ws, r, exit=0, stdout=LOCKED + "\nnote: nothing in this PRD cites orders/; the snapshot is empty\n")
    assert not (ws.dash / "contracts" / "upstream" / "orders").exists()


# -- FR-442 --

@given("LU", "LD", "LS", "LL")
def test_sync_no_row(ws):
    """@prd T-442.1"""
    before = (ws.dash / "links.md").read_bytes()
    expect(ws, ws.run("LINKS sync DASH greet", ws.down), exit=1, stdout="",
           stderr="refused: no Upstreams row 'greet'\n")
    _unchanged_and_no_snapshot(ws, before)


@given("LU", "LD", "LS", "LL", lambda w: w.set_line(w.dash / "links.md", 7, "| orders | ../up |  |  | verified |"))
def test_sync_malformed_location(ws):
    """@prd T-442.2"""
    before = (ws.dash / "links.md").read_bytes()
    expect(ws, ws.run("LINKS sync DASH orders", ws.down), exit=1, stdout="",
           stderr="refused: Upstreams row 'orders': '../up': " + BAD_LOCATION + "\n")
    _unchanged_and_no_snapshot(ws, before)


@given("LU", "LD", "LS", "LL",
       _notes("Reads `orders/payments.id`, `orders/invoices.id` and `orders/orders.amount`."))
def test_sync_items_not_upstream(ws):
    """@prd T-442.3"""
    before = (ws.dash / "links.md").read_bytes()
    expect(ws, ws.run("LINKS sync DASH orders", ws.down), exit=1, stdout="",
           stderr="refused: table:invoices: not in orders at main; table:payments: not in orders at main\n")
    _unchanged_and_no_snapshot(ws, before)


def _short_version(w):
    w.replace_line(w.uord / "prd.md", "version: 1.0.0", "version: 1.0")
    w.commit(w.up, "short version")


@given("LU", "LD", "LS", "LL", _short_version)
def test_sync_bad_version(ws):
    """@prd T-442.4"""
    before = (ws.dash / "links.md").read_bytes()
    expect(ws, ws.run("LINKS sync DASH orders", ws.down), exit=1, stdout="",
           stderr="refused: orders at main has no X.Y.Z version (found '1.0')\n")
    _unchanged_and_no_snapshot(ws, before)


def _renamed_committed(w):
    w.replace_line(w.uord / "prd.md", "prd: orders", "prd: other")
    w.commit(w.up, "rename")
    w.replace_line(w.uord / "prd.md", "prd: other", "prd: orders")


@given("LU", "LD", "LS", "LL", _renamed_committed)
def test_sync_other_prd_at_commit(ws):
    """@prd T-442.5"""
    before = (ws.dash / "links.md").read_bytes()
    expect(ws, ws.run("LINKS sync DASH orders", ws.down), exit=1, stdout="",
           stderr="refused: `../up` holds PRD other, not orders\n")
    _unchanged_and_no_snapshot(ws, before)


def _gone_at_commit(w):
    w.git(w.up, "rm", "-r", "-q", "docs/prd/orders")
    w.git(w.up, "commit", "-q", "-m", "gone")
    w.git(w.up, "checkout", "-q", "HEAD~1", "--", "docs/prd/orders")


@given("LU", "LD", "LS", "LL", _gone_at_commit)
def test_sync_no_prd_at_commit(ws):
    """@prd T-442.6"""
    before = (ws.dash / "links.md").read_bytes()
    expect(ws, ws.run("LINKS sync DASH orders", ws.down), exit=1, stdout="",
           stderr="refused: `../up` holds no PRD at docs/prd/orders on <HU>\n")
    _unchanged_and_no_snapshot(ws, before)


# -- FR-443 --

def _commented_schema(w):
    w.write(w.uord / "contracts" / "schema.sql", [
        "-- not carried: a blank line follows", "", "-- one row per order",
        "CREATE TABLE orders (id INT, amount INT); -- the amount in cents", "CREATE TABLE refunds (id INT);",
        "COMMENT ON TABLE orders IS 'orders';",
    ])
    w.commit(w.up, "schema")


@given("LU", "LD", _commented_schema, "LL", _notes("Reads `orders/Orders.amount`."))
def test_snapshot_schema(ws):
    """@prd T-443.1"""
    r = ws.run("LINKS sync DASH orders", ws.down)
    expect(ws, r, exit=0, stdout_contains_line="wrote contracts/upstream/orders/schema.sql")
    assert _after_first_line(ws.dash / "contracts" / "upstream" / "orders" / "schema.sql") == (
        "-- one row per order\nCREATE TABLE orders (id INT, amount INT); -- the amount in cents\n"
        "COMMENT ON TABLE orders IS 'orders';\n")


@given("LU", "LD", "LS", "LX", "LL", "LT")
def test_snapshot_openapi(ws):
    """@prd T-443.2"""
    r = ws.run("LINKS sync DASH orders", ws.down)
    expect(ws, r, exit=0, stdout=(
        "wrote contracts/upstream/orders/cli.yaml\nwrote contracts/upstream/orders/events.md\n"
        "wrote contracts/upstream/orders/openapi.yaml\nwrote contracts/upstream/orders/schema.sql\n"
        + LOCKED + "\n"))
    doc = yaml.safe_load(_after_first_line(ws.dash / "contracts" / "upstream" / "orders" / "openapi.yaml"))
    assert doc == {
        "openapi": "3.1.0",
        "info": {"title": "Orders", "version": "1.0.0"},
        "paths": {"/orders": {"get": {"operationId": "listOrders", "responses": {"200": {
            "description": "ok",
            "content": {"application/json": {"schema": {"$ref": "#/components/schemas/Order"}}}}}}}},
        "components": {"schemas": {"Order": {"type": "object"}}},
    }
    assert list(doc) == ["openapi", "info", "paths", "components"]


@given("LU", "LD", "LS", "LX", "LL", "LT")
def test_snapshot_events(ws):
    """@prd T-443.3"""
    r = ws.run("LINKS sync DASH orders", ws.down)
    expect(ws, r, exit=0, stdout_contains_line="wrote contracts/upstream/orders/events.md")
    assert _text(ws.dash / "contracts" / "upstream" / "orders" / "events.md") == ws.sub(
        "<!-- " + HEADER + " -->\n### order_placed\nTrigger: an order is stored\nPayload: the order id\n")


@given("LU", "LD", "LS", "LX", "LL", "LT")
def test_snapshot_custom_type(ws):
    """@prd T-443.4"""
    r = ws.run("LINKS sync DASH orders", ws.down)
    expect(ws, r, exit=0, stdout_contains_line="wrote contracts/upstream/orders/cli.yaml")
    assert _text(ws.dash / "contracts" / "upstream" / "orders" / "cli.yaml") == ws.sub(
        "# " + HEADER + " Type: cli.\ngreet:\n  args: none\n")


def _dialect(w):
    w.insert_after(w.uord / "prd.md", "updated: 2026-11-01", ["sql-dialect: postgres"])
    w.commit(w.up, "dialect")


@given("LU", "LD", "LS", _dialect, "LL")
def test_snapshot_header_dialect(ws):
    """@prd T-443.5"""
    r = ws.run("LINKS sync DASH orders", ws.down)
    expect(ws, r, exit=0)
    lines = file_lines(ws.dash / "contracts" / "upstream" / "orders" / "schema.sql")
    assert lines[0] == ws.sub("-- " + HEADER + " Dialect: postgres.")
