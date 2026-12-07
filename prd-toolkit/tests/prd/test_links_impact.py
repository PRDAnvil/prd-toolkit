"""links: `impact`, the consumers a working-tree change reaches (test-cases/links.yaml, FR-449)."""
from links_support import expect, given, ws  # noqa: F401  (ws is the fixture)


def _refunds_reason(w):
    w.replace_line(w.uord / "contracts" / "schema.sql", "CREATE TABLE refunds (id INT);",
                   "CREATE TABLE refunds (id INT, reason TEXT);")


def _orders_wider(w):
    w.replace_line(w.uord / "contracts" / "schema.sql", "CREATE TABLE orders (id INT, amount INT);",
                   "CREATE TABLE orders (id INT, amount BIGINT);")


def _consumer_gone(w):
    w.set_line(w.uord / "links.md", 12, "| dash | `../gone` |")


def _empty_commit(w):
    tree = w.git(w.up, "mktree", stdin=b"")
    w.vars["<E>"] = w.git(w.up, "commit-tree", tree, "-m", "empty")


@given("LU", "LD", "LS", "LL", "LY", _refunds_reason)
def test_impact_uncited_change(ws):
    """@prd T-449.1"""
    expect(ws, ws.run("LINKS impact UORD", ws.up), exit=0, stdout="changed: table:refunds\n")


@given("LU", "LD", "LS", "LL", "LY", _orders_wider)
def test_impact_cited_change(ws):
    """@prd T-449.2"""
    expect(ws, ws.run("LINKS impact UORD", ws.up), exit=1,
           stdout="changed: table:orders\nconsumer dash: table:orders\n")


@given("LU", "LD", "LS", "LL", "LY", _consumer_gone, _refunds_reason)
def test_impact_consumer_unreachable(ws):
    """@prd T-449.3"""
    expect(ws, ws.run("LINKS impact UORD", ws.up), exit=3,
           stdout="changed: table:refunds\nconsumer dash: unreachable\n")


@given("LU", "LD", "LS", "LL", "LY", _empty_commit)
def test_impact_no_prd_at_base(ws):
    """@prd T-449.4"""
    expect(ws, ws.run("LINKS impact UORD --base <E>", ws.up), exit=1,
           stdout="changed: table:orders\nchanged: table:refunds\nconsumer dash: table:orders\n")


@given("LU", "LD", "LS", "LL", "LY")
def test_impact_base_no_commit(ws):
    """@prd T-449.5"""
    expect(ws, ws.run("LINKS impact UORD --base nope", ws.up), exit=2, stdout="",
           stderr="prd_links: this repository has no ref nope\n")
