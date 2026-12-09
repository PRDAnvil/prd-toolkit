"""The Technical tab (FR-477), its contracts (FR-478), matrix (FR-479), runbook (FR-480) and ledger (FR-481)."""

import re

import pytest

from publish_support import (  # noqa: F401  (tmp and built are fixtures)
    COPY, G0, LINKS, NOTE, P_REL, REPLACE, S0, KnownFailure, TE, append, assert_exit, assert_stderr, assert_stdout,
    built, holds, holds_in_order, holds_not, page, run, steps, sub, tmp, WRITE,
)


def _render(tmp):
    return run(tmp, "RENDER")


def _te_or_none(text: str):
    """TE (the case file's header), or None when the page has no Technical section to read a symptom from."""
    start = '<section class="panel" id="technical">\n'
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
def test_publish_technical_parts_in_order(built):
    """@prd T-477.1"""
    tmp = built
    _render_ok(tmp)
    te = TE(page(tmp / "page.html"))
    holds_in_order(te, [
        "<h2>Metadata and stack</h2>",
        '<dl class="facts"><dt>prd</dt><dd>orders</dd><dt>version</dt><dd>1.0.0</dd><dt>status</dt><dd>Approved</dd>'
        "<dt>owner</dt><dd>Sample Owner</dd><dt>updated</dt><dd>2026-10-29</dd><dt>sql-dialect</dt><dd>postgres</dd></dl>",
        "<li>Repository: <code>github.com/example/orders</code></li>",
        "<h2>Architecture</h2>",
        "<h2>Contracts</h2>",
        "<h2>Non-functional requirements</h2>",
        "<h2>Test levels</h2>",
        "<td><code>pytest tests/unit</code></td>",
        "<h2>Requirement to test matrix</h2>",
        "<h2>Environments</h2>",
        "<td>https://orders-staging.example.com</td>",
        "<h2>Runbook</h2>",
        "<h2>Standards registry</h2>",
        "<td><code>**/*.sql</code></td>",
        "<h2>Skills registry</h2>",
        "<td>superpowers:writing-plans</td>",
        "<h2>Contract types</h2>",
        "<td><code>contracts/openapi.yaml</code></td>",
        "<h2>Error ledger</h2>",
    ], "TE")
    holds_not(te, "<h2>Links</h2>", "TE")


@steps(S0, LINKS(P_REL))
def test_publish_technical_links(built):
    """@prd T-477.2"""
    tmp = built
    _render_ok(tmp)
    te = TE(page(tmp / "page.html"))
    holds_in_order(te, ["<h2>Environments</h2>", "<h2>Links</h2>", "<h2>Upstreams</h2>", "<td><code>../greet</code></td>",
                        "<h2>Consumers</h2>", "<h2>Runbook</h2>"], "TE")
    holds_not(te, "<h1>", "TE")


@steps(S0, COPY("x"), WRITE("x/" + P_REL + "/nfr.md", "# Non-functional requirements\n"))
def test_publish_technical_nfr(built):
    """@prd T-477.3"""
    tmp = built
    for cmd in ("RENDER", "PUBLISH render x/docs/prd/orders --out <tmp>/x.html"):
        assert_exit(run(tmp, cmd), 0)
    holds(TE(page(tmp / "page.html")),
          "<h2>Non-functional requirements</h2>\n<h3 id=\"NFR-004\">NFR-004 Order lookup latency <span class=\"chip "
          "chip-live\">live</span><small class=\"none\"> since 1.0.0</small></h3><ul><li id=\"AC-004.1\"><strong>"
          "AC-004.1</strong> The API shall answer getOrder within 300 ms at p95 under 50 requests/s.</li></ul>\n"
          "<h2>Test levels</h2>", "TE of page.html")
    holds(TE(page(tmp / "x.html")),
          "<h2>Non-functional requirements</h2>\n<p class=\"none\">None.</p>\n<h2>Test levels</h2>", "TE of x.html")


@steps(S0)
def test_publish_technical_contracts(built):
    """@prd T-478.1"""
    tmp = built
    _render_ok(tmp)
    holds(TE(page(tmp / "page.html")),
          "<h3>Operations</h3><ul><li><code>deleteOrder</code></li><li><code>getOrder</code></li></ul><h3>Tables</h3>"
          "<ul><li><code>customers (email, id, name)</code></li><li><code>orders (customer_id, id, order_key, "
          "sales_rep_name, status)</code></li></ul><h3>Events</h3><ul><li><code>import_orders</code></li></ul>"
          "<h3>Error codes</h3><table><thead><tr><th>Code</th><th>Status</th><th>Meaning</th></tr></thead><tbody>"
          "<tr><td><code>IMPORT_DUPLICATE</code></td><td>0</td><td>An imported row's order_key already exists.</td>"
          "</tr><tr><td><code>IMPORT_EMPTY</code></td><td>0</td><td>The import file holds no rows.</td></tr><tr><td>"
          "<code>ORDER_NOT_FOUND</code></td><td>404</td><td>No order has the requested id.</td></tr><tr><td><code>"
          "FORBIDDEN</code></td><td>403</td><td>The caller's role may not perform the operation.</td></tr><tr><td>"
          "<code>GEOCODER_TIMEOUT</code></td><td>504</td><td>The geocoder did not answer in time or failed.</td></tr>"
          "</tbody></table>", "TE")


def _delete_contracts(tmp):
    for name in ("openapi.yaml", "schema.sql", "events.md"):
        (tmp / P_REL / "contracts" / name).unlink()


@steps(S0, _delete_contracts, WRITE(P_REL + "/contracts/errors.yaml", "{}\n"))
def test_publish_technical_contracts_none(built):
    """@prd T-478.2"""
    tmp = built
    _render_ok(tmp)
    holds(TE(page(tmp / "page.html")),
          '<h3>Operations</h3><p class="none">None.</p><h3>Tables</h3><p class="none">None.</p><h3>Events</h3>'
          '<p class="none">None.</p><h3>Error codes</h3><p class="none">None.</p>', "TE")


def _cite_t002_1(tmp):
    # The citation is built from parts (testing.md, Layout): this file lies under the toolkit's test root.
    line = '"""' + "@" + "prd" + " " + "T-002.1" + '"""' + "\n"
    (tmp / "tests").mkdir(parents=True, exist_ok=True)
    (tmp / "tests" / "test_api.py").write_bytes(line.encode("utf-8"))


_MATRIX_HEAD = ("<table><thead><tr><th>Requirement</th><th>Status</th><th>Test</th><th>Level</th><th>Gate</th>"
                "<th>In code</th></tr></thead><tbody>")
_LIVE = '<td><span class="chip chip-live">live</span></td>'


def _row(req, tid, level, gate, in_code):
    return f"<tr><td>{req}</td>{_LIVE}<td>{tid}</td><td>{level}</td><td>{gate}</td><td>{in_code}</td></tr>"


@steps(S0, G0(), _cite_t002_1, REPLACE(P_REL + "/features/api.md", "T-003.2 [integration]", "T-003.2 [bench]"))
def test_publish_technical_matrix(built):
    """@prd T-479.1"""
    tmp = built
    r = run(tmp, "RENDER")
    assert_exit(r, 0)
    assert_stdout(r, sub(tmp, "wrote <tmp>/page.html\n"))
    assert_stderr(r, NOTE)
    rows = "".join([
        _row("FR-002", "T-002.1", "integration", "build", "cited"),
        _row("FR-002", "T-002.2", "integration", "build", "missing"),
        _row("FR-003", "T-003.1", "integration", "build", "missing"),
        _row("FR-003", "T-003.2", "bench", "-", "missing"),
        _row("FR-001", "T-001.1", "integration", "build", "missing"),
        _row("FR-001", "T-001.2", "integration", "build", "missing"),
        _row("FR-001", "T-001.3", "unit", "build", "missing"),
        _row("FR-001", "T-001.4", "acceptance", "deploy", "missing"),
        _row("NFR-004", "T-004.1", "system", "deploy", "missing"),
        _row("NFR-004", "T-004.2", "smoke", "deploy", "missing"),
    ]) + "</tbody></table>"
    holds_in_order(TE(page(tmp / "page.html")), [_MATRIX_HEAD, rows], "TE")


@pytest.mark.xfail(strict=True, raises=KnownFailure)
@steps(S0)
def test_publish_technical_matrix_no_uj(built):
    """@prd T-479.2 known-failing E-164"""
    tmp = built
    r = _render(tmp)
    out = tmp / "page.html"
    # The symptom, checked right after the run: the matrix (TE's table under its `Requirement to test matrix`
    # heading) has a row `UJ-01` with `no tests`.
    if out.is_file():
        te = _te_or_none(page(out))
        if te is not None:
            h = te.find("<h2>Requirement to test matrix</h2>")
            end = te.find("</table>", h) if h >= 0 else -1
            if end >= 0:
                for row in re.findall(r"<tr>.*?</tr>", te[h:end], flags=re.S):
                    if row.startswith("<tr><td>UJ-01</td>") and "no tests" in row:
                        raise KnownFailure("the matrix has a row UJ-01 with no tests")
    assert_exit(r, 0)
    assert_stdout(r, sub(tmp, "wrote <tmp>/page.html\n"))
    assert_stderr(r, NOTE)
    te = TE(page(out))
    holds(te, "<th>In code</th></tr></thead><tbody><tr><td>FR-002</td>", "TE")
    holds_not(te, "<td>UJ-01</td>", "TE")


_RUNBOOK = (
    "<h2>Runbook</h2>\n<ol><li>Deploy to staging (agent, staging)<ul><li><strong>Run:</strong> <code>./deploy.sh staging"
    "</code></li><li><strong>Check:</strong> <code>curl -fsS https://orders-staging.example.com/health</code> prints "
    "<code>ok</code></li><li><strong>Rollback:</strong> <code>./deploy.sh staging --previous</code></li></ul></li><li>"
    "System tests on staging (agent, staging)<ul><li><strong>Run:</strong> tests system, e2e</li></ul></li><li>Approve "
    "production (human, production)<ul><li><strong>Do:</strong> read the staging results and reply &quot;deploy "
    "production&quot;</li><li><strong>Check:</strong> the reply says &quot;deploy production&quot;</li></ul></li><li>"
    "Deploy to production (agent, production)<ul><li><strong>Run:</strong> <code>./deploy.sh production</code></li><li>"
    "<strong>Check:</strong> <code>curl -fsS https://orders.example.com/health</code> prints <code>ok</code></li><li>"
    "<strong>Rollback:</strong> <code>./deploy.sh production --previous</code></li></ul></li><li>Smoke on production "
    "(agent, production)<ul><li><strong>Run:</strong> tests smoke</li></ul></li></ol>"
)


@steps(S0, COPY("q"),
       WRITE("q/" + P_REL + "/operations.md", "# Operations\n\n## Environments\n\n| Environment | URL | Production |\n"
                                              "|---|---|---|\n| production | https://orders.example.com | yes |\n"))
def test_publish_technical_runbook(built):
    """@prd T-480.1"""
    tmp = built
    for cmd in ("RENDER", "PUBLISH render q/docs/prd/orders --out <tmp>/q.html"):
        assert_exit(run(tmp, cmd), 0)
    holds(TE(page(tmp / "page.html")), _RUNBOOK, "TE of page.html")
    holds(TE(page(tmp / "q.html")), "<h2>Runbook</h2>\n<p class=\"none\">None.</p>", "TE of q.html")


def _err_e002(tmp):
    append(tmp / P_REL / "errors.md",
           "\n### E-002 Lookup is slow\nDetected: 2026-11-01, manual\nClassification: environment\n"
           "Confirmed: 2026-11-02, \"yes\"\nTouches: FR-002, NFR-004\nDiagnosis: the cache is cold\nResolution: open\n"
           "Recurrence of: E-001\n")


@steps(S0, _err_e002)
def test_publish_technical_error_ledger(built):
    """@prd T-481.1"""
    tmp = built
    _render_ok(tmp)
    holds_in_order(TE(page(tmp / "page.html")), [
        "<h2>Error ledger</h2>",
        '<div class="entry" id="E-001"><h3>E-001 Empty import file crashed the importer</h3><dl class="facts"><dt>State'
        "</dt><dd>resolved</dd><dt>Detected</dt><dd>2026-10-29, test failure in T-001.3</dd><dt>Classification</dt><dd>"
        "code bug</dd><dt>Diagnosis</dt><dd>the importer indexed the first row of an empty file; AC-001.3 was right</dd>"
        "<dt>Resolution</dt><dd>the importer returns status <code>empty</code> before reading rows; T-001.3 passes</dd>"
        '</dl></div><div class="entry" id="E-002"><h3>E-002 Lookup is slow</h3><dl class="facts"><dt>State</dt><dd>'
        "confirmed</dd><dt>Detected</dt><dd>2026-11-01, manual</dd><dt>Classification</dt><dd>environment</dd><dt>"
        "Confirmed</dt><dd>2026-11-02, &quot;yes&quot;</dd><dt>Touches</dt><dd>FR-002, NFR-004</dd><dt>Diagnosis</dt>"
        "<dd>the cache is cold</dd><dt>Resolution</dt><dd>open</dd><dt>Recurrence of</dt><dd>E-001</dd></dl></div>",
    ], "TE")


@steps(S0, REPLACE(P_REL + "/errors.md", "Diagnosis: the importer",
                   "Evidence: SECRET-TRACE-LINE\n  and a second SECRET-TRACE-LINE\nDiagnosis: the importer"))
def test_publish_technical_no_evidence(built):
    """@prd T-481.2"""
    tmp = built
    _render_ok(tmp)
    text = page(tmp / "page.html")
    holds_not(text, "SECRET-TRACE-LINE", "PAGE")
    te = TE(text)
    holds(te, "<h3>E-001 Empty import file crashed the importer</h3>", "TE")
    holds(te, "<dt>Diagnosis</dt><dd>the importer indexed the first row of an empty file; AC-001.3 was right</dd>", "TE")


def _err_e002_reopened(tmp):
    append(tmp / P_REL / "errors.md",
           "\n### E-002 Lookup is slow\nDetected: 2026-11-01, manual\nClassification: environment\n"
           "Reopened: 2026-11-03, \"it came back\"; was Confirmed: 2026-11-02, \"yes\"\nTouches: FR-002\n"
           "URL: https://example.com/issues/2\nExplanation: the database cache was cold after a restart\n"
           "Diagnosis: the cache is cold\nResolution: open\nRecurrence of: -\n")


@pytest.mark.xfail(strict=True, raises=KnownFailure)
@steps(S0, _err_e002_reopened)
def test_publish_technical_ledger_every_fact(built):
    """@prd T-481.3 known-failing E-159"""
    tmp = built
    r = _render(tmp)
    out = tmp / "page.html"
    # The symptom, checked right after the run: TE holds the E-002 entry's opening, and its text from there to the
    # first `</dl></div>` after it holds no `<dt>Explanation</dt>`.
    if out.is_file():
        te = _te_or_none(page(out))
        opening = '<div class="entry" id="E-002"><h3>E-002 Lookup is slow</h3>'
        start = te.find(opening) if te is not None else -1
        if start >= 0:
            end = te.find("</dl></div>", start + len(opening))
            if end >= 0 and "<dt>Explanation</dt>" not in te[start:end]:
                raise KnownFailure("the E-002 entry, up to its </dl></div>, holds no <dt>Explanation</dt>")
    assert_exit(r, 0)
    assert_stdout(r, sub(tmp, "wrote <tmp>/page.html\n"))
    assert_stderr(r, NOTE)
    holds_in_order(TE(page(out)), [
        '<div class="entry" id="E-002"><h3>E-002 Lookup is slow</h3>',
        "<dt>Classification</dt><dd>environment</dd>",
        "<dt>Reopened</dt><dd>2026-11-03, &quot;it came back&quot;; was Confirmed: 2026-11-02, &quot;yes&quot;</dd>",
        "<dt>Touches</dt><dd>FR-002</dd>",
        "<dt>URL</dt><dd>https://example.com/issues/2</dd>",
        "<dt>Explanation</dt><dd>the database cache was cold after a restart</dd>",
        "<dt>Diagnosis</dt><dd>the cache is cold</dd>",
        "</dl></div>",
    ], "TE")
