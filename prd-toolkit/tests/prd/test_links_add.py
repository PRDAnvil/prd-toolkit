"""links: `add` on disk, by URL, and its refusals (test-cases/links.yaml, FR-438 to FR-440)."""
from links_support import SK, expect, file_lines, given, ws  # noqa: F401  (ws is the fixture)

ORDERS_ROW = "| orders | `../up` |  |  |  |"
CONSUMER_ROW = "| dash | `../down` |"


def _sk_with(row):
    return SK[:6] + [row] + SK[6:]


# -- FR-438 --

@given("LU", "LD")
def test_add_path_upstream_row(ws):
    """@prd T-438.1"""
    r = ws.run("LINKS add DASH ../up", ws.down)
    expect(ws, r, exit=0, stdout="links.md: added Upstreams row orders `../up`\n"
                                 "../up/docs/prd/orders/links.md: added Consumers row dash `../down`\n")
    assert file_lines(ws.dash / "links.md") == _sk_with(ORDERS_ROW)


@given("LU", "LD")
def test_add_path_consumer_row(ws):
    """@prd T-438.2"""
    r = ws.run("LINKS add DASH ../up", ws.down)
    expect(ws, r, exit=0, stdout_contains_line="../up/docs/prd/orders/links.md: added Consumers row dash `../down`")
    assert file_lines(ws.uord / "links.md") == SK + [CONSUMER_ROW]


@given("LU", "LD", lambda w: w.write(w.uord / "links.md", SK + [CONSUMER_ROW]))
def test_add_consumer_row_already_there(ws):
    """@prd T-438.3"""
    before = (ws.uord / "links.md").read_bytes()
    r = ws.run("LINKS add DASH ../up", ws.down)
    expect(ws, r, exit=0, stdout="links.md: added Upstreams row orders `../up`\n"
                                 "../up/docs/prd/orders/links.md: already has a Consumers row dash\n")
    assert (ws.uord / "links.md").read_bytes() == before


@given("LU", "LD", lambda w: w.write(w.dash / "links.md", _sk_with("| billing | `../billing` |  |  |  |")))
def test_add_after_last_row_needs_trimmed(ws):
    """@prd T-438.4"""
    setup_lines = file_lines(ws.dash / "links.md")
    r = ws.run("LINKS add DASH ../up --needs ' live in staging '", ws.down)
    expect(ws, r, exit=0, stdout_contains_line="links.md: added Upstreams row orders `../up`")
    want = setup_lines[:7] + ["| orders | `../up` |  |  | live in staging |"] + setup_lines[7:]
    assert file_lines(ws.dash / "links.md") == want


@given("LU", "LD", lambda w: w.write(w.dash / "links.md",
                                     ["# Links", "", "## Consumers", "", "| Consumer | Location |", "|---|---|"]))
def test_add_missing_upstreams_section(ws):
    """@prd T-438.5"""
    r = ws.run("LINKS add DASH ../up", ws.down)
    expect(ws, r, exit=0, stdout_contains_line="links.md: added Upstreams row orders `../up`")
    assert file_lines(ws.dash / "links.md") == _sk_with(ORDERS_ROW)


# -- FR-439 --

@given("LU", "LD", "LS")
def test_add_url_location(ws):
    """@prd T-439.1"""
    r = ws.run("LINKS add DASH file://<tmp>/up#docs/prd/orders", ws.down)
    expect(ws, r, exit=0, stdout=(
        "links.md: added Upstreams row orders `file://<tmp>/up#docs/prd/orders`\n"
        "orders is not on disk: add this row to the Consumers table of its links.md (file://<tmp>/up#docs/prd/orders): "
        "| dash | `<git URL of this repository>#docs/prd/dash` |\n"))
    assert file_lines(ws.dash / "links.md") == _sk_with(ws.sub("| orders | `file://<tmp>/up#docs/prd/orders` |  |  |  |"))
    assert not (ws.uord / "links.md").exists()


@given("LU", "LD", "LS", lambda w: w.git(w.down, "remote", "add", "origin", "https://example.com/down.git"))
def test_add_url_location_origin(ws):
    """@prd T-439.2"""
    r = ws.run("LINKS add DASH file://<tmp>/up#docs/prd/orders", ws.down)
    expect(ws, r, exit=0, stdout_contains_line=(
        "orders is not on disk: add this row to the Consumers table of its links.md (file://<tmp>/up#docs/prd/orders): "
        "| dash | `https://example.com/down.git#docs/prd/dash` |"))


# -- FR-440 --

@given("LU", "LD")
def test_add_itself(ws):
    """@prd T-440.1"""
    expect(ws, ws.run("LINKS add DASH .", ws.down), exit=1, stdout="",
           stderr="refused: a PRD cannot link to itself\n")
    assert not (ws.dash / "links.md").exists()


@given("LU", "LD", "LS", "LL")
def test_add_row_already_there(ws):
    """@prd T-440.2"""
    before = ((ws.dash / "links.md").read_bytes(), (ws.uord / "links.md").read_bytes())
    expect(ws, ws.run("LINKS add DASH ../up", ws.down), exit=1, stdout="",
           stderr="refused: links.md already has an Upstreams row 'orders'\n")
    assert ((ws.dash / "links.md").read_bytes(), (ws.uord / "links.md").read_bytes()) == before


@given("LU", "LD")
def test_add_bad_needs(ws):
    """@prd T-440.3"""
    expect(ws, ws.run("LINKS add DASH ../up --needs 'live in'", ws.down), exit=2, stdout="",
           stderr="prd_links: --needs 'live in': must be verified or live in <env>\n")
    expect(ws, ws.run("LINKS add DASH ../up --needs soon", ws.down), exit=2, stdout="",
           stderr="prd_links: --needs 'soon': must be verified or live in <env>\n")
    assert not (ws.dash / "links.md").exists()
    assert not (ws.uord / "links.md").exists()
