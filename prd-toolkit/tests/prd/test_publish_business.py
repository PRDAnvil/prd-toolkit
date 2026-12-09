"""The Business tab (FR-474) and how a requirement block shows (FR-475)."""

import pytest

from publish_support import (  # noqa: F401  (tmp and built are fixtures)
    COPY, ERR2, NOTE, P_REL, REPLACE, S0, KnownFailure, SetupError, BU, assert_exit, assert_stderr, assert_stdout,
    between, built, holds, holds_in_order, holds_not, page, run, steps, sub, tmp,
)


def _render(tmp):
    r = run(tmp, "RENDER")
    return r


def _bu_or_none(text: str):
    """BU (the case file's header), or None when the page has no Business section to read a symptom from."""
    start = '<section class="panel" id="business">\n'
    i = text.find(start)
    if i < 0:
        return None
    j = text.find("\n</section>", i + len(start))
    return None if j < 0 else text[i + len(start):j]


def _render_ok(tmp):
    r = _render(tmp)
    assert_exit(r, 0)
    assert_stdout(r, sub(tmp, "wrote <tmp>/page.html\n"))
    assert_stderr(r, NOTE)
    return r


@steps(S0)
def test_publish_business_parts_in_order(built):
    """@prd T-474.1"""
    tmp = built
    _render_ok(tmp)
    bu = BU(page(tmp / "page.html"))
    holds_in_order(bu, [
        "<h2>Summary and goals</h2>",
        "<p>Personas: a sales rep (looks up own orders) and an admin (also deletes orders).</p>",
        "<h2>Glossary</h2>",
        "<td>The person or company an order belongs to</td>",
        "<h2>User journeys</h2>",
        '<h2>Requirements: api</h2><h3 id="FR-002">',
        '<h3 id="FR-003">',
        '<h2>Requirements: import</h2><h3 id="FR-001">',
        "<h2>Open assumptions</h2>",
        "<h2>Open questions</h2>",
        "<h2>Running in each environment</h2>",
        "<h2>Open error entries</h2>",
    ], "BU")
    uj = '<h3 id="UJ-01">'
    assert bu.count(uj) == 1, f"{uj} appears {bu.count(uj)} times"
    holds_not(bu, "Requirements: nfr", "BU")
    holds_not(bu, 'id="NFR-004"', "BU")


def _delete_uj01(tmp):
    f = tmp / "n" / P_REL / "features" / "api.md"
    lines = f.read_bytes().decode("utf-8").split("\n")
    starts = [i for i, line in enumerate(lines) if line == "### UJ-01 Rep looks up an order"]
    if len(starts) != 1:
        raise SetupError(f"`### UJ-01 Rep looks up an order` found {len(starts)} times in {f}")
    i = starts[0]
    if lines[i + 4] != "Traces: FR-002, FR-003" or lines[i + 5] != "":
        raise SetupError(f"the UJ-01 block of {f} is not five lines and an empty line")
    del lines[i:i + 6]
    f.write_bytes("\n".join(lines).encode("utf-8"))


@steps(S0, COPY("n"), _delete_uj01)
def test_publish_business_user_journeys(built):
    """@prd T-474.2"""
    tmp = built
    for cmd in ("RENDER", "PUBLISH render n/docs/prd/orders --out <tmp>/n.html"):
        assert_exit(run(tmp, cmd), 0)
    holds(BU(page(tmp / "page.html")),
          "<h2>User journeys</h2>\n<h3 id=\"UJ-01\">UJ-01 Rep looks up an order <span class=\"chip chip-live\">live"
          "</span><small class=\"none\"> since 1.0.0</small></h3><p>1. Rep asks for an order by id → 2. API returns "
          "it, or ORDER_NOT_FOUND.</p>\n<h2>Requirements: api</h2>", "BU of page.html")
    holds(BU(page(tmp / "n.html")),
          "<h2>User journeys</h2>\n<p class=\"none\">None.</p>\n<h2>Requirements: api</h2>", "BU of n.html")


@steps(S0, COPY("a"),
       REPLACE("a/" + P_REL + "/prd.md", "| A-01 | Reps see only their own orders | confirmed |",
               "| A-01 | Reps see only their own orders | confirmed |\n| A-02 | Admins work weekdays | open |\n"
               "| A-03 | Files arrive nightly | awaiting Sam Rivera |"))
def test_publish_business_open_assumptions(built):
    """@prd T-474.3"""
    tmp = built
    for cmd in ("RENDER", "PUBLISH render a/docs/prd/orders --out <tmp>/a.html"):
        assert_exit(run(tmp, cmd), 0)
    holds(BU(page(tmp / "page.html")), "<h2>Open assumptions</h2>\n<p class=\"none\">None.</p>", "BU of page.html")
    bu = BU(page(tmp / "a.html"))
    holds(bu, "<h2>Open assumptions</h2>\n<table><thead><tr><th>ID</th><th>Assumption</th><th>Status</th></tr>"
              "</thead><tbody><tr><td>A-02</td><td>Admins work weekdays</td><td>open</td></tr><tr><td>A-03</td>"
              "<td>Files arrive nightly</td><td>awaiting Sam Rivera</td></tr></tbody></table>", "BU of a.html")
    holds_not(bu, "<td>A-01</td>", "BU of a.html")


@steps(S0, COPY("s"),
       REPLACE("s/" + P_REL + "/operations.md", "| production | 1.0.0 | 3f2c1a9 | 2026-11-02 | 20261102T103000Z-production |",
               "| staging | 0.9.0 | 1a2b3c4 | 2026-10-30 | 20261030T090000Z-staging |"))
def test_publish_business_environments(built):
    """@prd T-474.4"""
    tmp = built
    for cmd in ("RENDER", "PUBLISH render s/docs/prd/orders --out <tmp>/s.html"):
        assert_exit(run(tmp, cmd), 0)
    # `<h2>…</h2>`, a line break, then the table: the strings joined with nothing between them.
    holds(BU(page(tmp / "page.html")),
          "<h2>Running in each environment</h2>" "\n" "<table><thead><tr><th>Environment</th><th>PRD version</th>"
          "<th>Commit</th><th>Date</th></tr></thead><tbody><tr><td>production</td><td>1.0.0</td><td>3f2c1a9</td>"
          "<td>2026-11-02</td></tr></tbody></table>", "BU of page.html")
    bu = BU(page(tmp / "s.html"))
    tbody = ("<tbody><tr><td>staging</td><td>0.9.0</td><td>1a2b3c4</td><td>2026-10-30</td></tr><tr><td>production</td>"
             "<td>not deployed</td><td></td><td></td></tr></tbody>")
    holds(bu, tbody, "BU of s.html")
    # "that table": the table that holds the tbody, from its `<table>` (the last one before the tbody) to its
    # `</table>` (the first one after it).
    at = bu.find(tbody)
    start = bu.rfind("<table>", 0, at)
    assert start >= 0, "BU of s.html: no <table> before the environments tbody"
    end = bu.find("</table>", at + len(tbody))
    assert end >= 0, "BU of s.html: no </table> after the environments tbody"
    table = bu[start:end + len("</table>")]
    holds_not(table, "<td>local</td>", "the environments table of s.html")
    holds_not(table, "<td>ci</td>", "the environments table of s.html")


@steps(S0, COPY("o"), ERR2("o/" + P_REL))
def test_publish_business_open_error_entries(built):
    """@prd T-474.5"""
    tmp = built
    for cmd in ("RENDER", "PUBLISH render o/docs/prd/orders --out <tmp>/o.html"):
        assert_exit(run(tmp, cmd), 0)
    bu = BU(page(tmp / "page.html"))
    assert bu.endswith("<h2>Open error entries</h2>\n<p class=\"none\">None.</p>"), f"BU of page.html ends {bu[-120:]!r}"
    bu = BU(page(tmp / "o.html"))
    assert bu.endswith("<h2>Open error entries</h2>\n<ul><li>E-002 Lookup is slow</li></ul>"), \
        f"BU of o.html ends {bu[-120:]!r}"


@pytest.mark.xfail(strict=True, raises=KnownFailure)
@steps(S0, REPLACE(P_REL + "/features/api.md", "Flow: 1. Rep asks for an order by id → 2. API",
                   "Flow: 1. Rep asks for an order by id →\n  2. API"))
def test_publish_business_flow_continuation(built):
    """@prd T-474.6 known-failing E-158"""
    tmp = built
    r = _render(tmp)
    out = tmp / "page.html"
    # The symptom, checked right after the run, exactly as the case quotes it.
    symptom = '<small class="none"> since 1.0.0</small></h3><p>1. Rep asks for an order by id →</p>'
    if out.is_file():
        bu = _bu_or_none(page(out))
        if bu is not None and symptom in bu:
            raise KnownFailure("BU holds " + symptom)
    assert_exit(r, 0)
    assert_stdout(r, sub(tmp, "wrote <tmp>/page.html\n"))
    assert_stderr(r, NOTE)
    holds(BU(page(out)), '<small class="none"> since 1.0.0</small></h3><p>1. Rep asks for an order by id → 2. API '
                         'returns it, or ORDER_NOT_FOUND.</p>', "BU")


@pytest.mark.xfail(strict=True, raises=KnownFailure)
@steps(S0, REPLACE(P_REL + "/prd.md", "| A-01 | Reps see only their own orders | confirmed |",
                   "| A-01 | Reps see only their own orders | confirmed |\n| A-02 | Admins work weekdays | corrected |"))
def test_publish_business_corrected_assumption(built):
    """@prd T-474.7 known-failing E-161"""
    tmp = built
    r = _render(tmp)
    out = tmp / "page.html"
    # The symptom, checked right after the run: BU holds `<td>A-02</td>`.
    if out.is_file():
        bu = _bu_or_none(page(out))
        if bu is not None and "<td>A-02</td>" in bu:
            raise KnownFailure("BU holds <td>A-02</td>")
    assert_exit(r, 0)
    assert_stdout(r, sub(tmp, "wrote <tmp>/page.html\n"))
    assert_stderr(r, NOTE)
    bu = BU(page(out))
    holds(bu, "<h2>Open assumptions</h2>\n<p class=\"none\">None.</p>", "BU")
    holds_not(bu, "<td>A-02</td>", "BU")


@steps(S0)
def test_publish_business_block(built):
    """@prd T-475.1"""
    tmp = built
    _render_ok(tmp)
    holds(BU(page(tmp / "page.html")),
          '<h3 id="FR-002">FR-002 Get an order <span class="chip chip-live">live</span><small class="none"> since 1.0.0'
          '</small></h3><ul><li id="AC-002.1"><strong>AC-002.1</strong> When a rep requests an existing order through '
          '<code>op:getOrder</code>, the API shall return the order with its status.</li><li id="AC-002.2"><strong>'
          'AC-002.2</strong> If the order id does not exist, the API shall respond 404 with error ORDER_NOT_FOUND.'
          '</li></ul>', "BU")


@steps(S0, REPLACE(P_REL + "/features/import.md", "Status: live (since 1.0.0)", "Status: as-built"),
       REPLACE(P_REL + "/features/import.md", "- AC-001.3 If the import file",
               "- AC-001.3 (removed in 1.1.0) If the import file"))
def test_publish_business_asbuilt_and_removed(built):
    """@prd T-475.2"""
    tmp = built
    _render_ok(tmp)
    bu = BU(page(tmp / "page.html"))
    holds(bu, '<h3 id="FR-001">FR-001 Import an orders file <span class="chip chip-asbuilt">as-built</span>'
              '<small class="none"></small></h3>', "BU")
    holds(bu, '<li id="AC-001.3"><span class="removed"><strong>AC-001.3</strong> If the import file is empty, the '
              'importer shall finish with status <code>empty</code>, log <code>IMPORT_EMPTY</code> and insert no rows.'
              '</span> (removed)</li>', "BU")
