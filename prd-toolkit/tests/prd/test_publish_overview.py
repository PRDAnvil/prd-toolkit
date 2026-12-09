"""The Overview tab (FR-473)."""

from publish_support import (  # noqa: F401  (tmp and built are fixtures)
    COPY, ERR2, ERR3, LINKS, NOTE, P_REL, PARTS, REPLACE, S0, SRC4, OV, SetupError, assert_exit, assert_stderr,
    assert_stdout, built, holds, holds_in_order, holds_not, page, run, steps, sub, tmp, WRITE,
)


def _render(tmp):
    r = run(tmp, "RENDER")
    assert_exit(r, 0)
    assert_stdout(r, sub(tmp, "wrote <tmp>/page.html\n"))
    assert_stderr(r, NOTE)
    return r


@steps(S0, PARTS(P_REL), LINKS(P_REL))
def test_publish_overview_parts_in_order(built):
    """@prd T-473.1"""
    tmp = built
    r = run(tmp, "RENDER")
    assert_exit(r, 0)
    assert_stdout(r, sub(tmp, "wrote <tmp>/page.html\n"))
    # The case's setup adds lines above section 4's fence, so it names its own line, 53 (the header's NOTE rule).
    assert_stderr(r, "prd_publish: diagram at prd.md:53 shown as source: the renderer cannot load: "
                     "No module named 'mermaidx'\n")
    ov = OV(page(tmp / "page.html"))
    assert ov.startswith('<p class="none">1.0.0 · Approved · Owner: Sample Owner · Updated 2026-10-29</p>'), \
        f"OV starts {ov[:120]!r}"
    # "holds in order": each string found after the end of the one before; "a followed by b and c" is one string,
    # the three joined with nothing between them (the case file's header).
    holds_in_order(ov, [
        "<h2>What it is</h2><p>The orders service imports order files from the warehouse and lets sales reps look up\n"
        "and admins delete orders through an HTTP API.</p>",
        "<h2>Principles</h2>",
        "<li><strong>Plain.</strong> Say it once.</li>",
        '<h2>Architecture</h2><pre class="mermaid">' + SRC4 + "</pre>",
        "<h2>Areas</h2>",
        "<h2>Open errors</h2>",
        "<h2>Linked PRDs</h2>",
        "<h2>Getting started</h2>",
        "Install the service.",
    ], "OV")
    assert ov.endswith('<p class="none">A snapshot of the PRD at version 1.0.0. The PRD in the repository is the '
                       'authority.</p>'), f"OV ends {ov[-160:]!r}"


@steps(S0)
def test_publish_overview_absent_parts(built):
    """@prd T-473.2"""
    tmp = built
    _render(tmp)
    ov = OV(page(tmp / "page.html"))
    for h in ("<h2>Principles</h2>", "<h2>Linked PRDs</h2>", "<h2>Getting started</h2>"):
        holds_not(ov, h, "OV")
    for h in ("<h2>What it is</h2>", "<h2>Architecture</h2>", "<h2>Areas</h2>", "<h2>Open errors</h2>"):
        holds(ov, h, "OV")


def _fr003_verified(tmp):
    f = tmp / P_REL / "features" / "api.md"
    lines = f.read_bytes().decode("utf-8").split("\n")
    if len(lines) < 22 or lines[21] != "Status: live (since 1.0.0)":
        raise SetupError(f"line 22 of {f} is not FR-003's `Status: live (since 1.0.0)`")
    lines[21] = "Status: verified"
    f.write_bytes("\n".join(lines).encode("utf-8"))


@steps(S0,
       WRITE(P_REL + "/adoption.md", "# Adoption\n\n| Area | State | Boundary |\n|---|---|---|\n"
                                     "| api | adopted | `src/api/**` |\n"),
       _fr003_verified,
       REPLACE(P_REL + "/features/import.md", "Status: live (since 1.0.0)", "Status: removed"))
def test_publish_overview_areas_table(built):
    """@prd T-473.3"""
    tmp = built
    _render(tmp)
    holds(OV(page(tmp / "page.html")),
          "<h2>Areas</h2><table><thead><tr><th>Area</th><th>Adoption</th><th>Requirements</th></tr></thead><tbody>"
          "<tr><td>api</td><td>adopted</td><td>1 live, 1 verified</td></tr><tr><td>import</td><td>-</td><td>-</td></tr>"
          "</tbody></table>", "OV")


@steps(S0, COPY("one"), ERR2("one/" + P_REL), COPY("two"), ERR2("two/" + P_REL), ERR3("two/" + P_REL))
def test_publish_overview_open_errors(built):
    """@prd T-473.4"""
    tmp = built
    for cmd in ("RENDER", "PUBLISH render one/docs/prd/orders --out <tmp>/one.html",
                "PUBLISH render two/docs/prd/orders --out <tmp>/two.html"):
        assert_exit(run(tmp, cmd), 0)
    holds(OV(page(tmp / "page.html")), "<h2>Open errors</h2><p>No open errors.</p>", "OV of page.html")
    holds(OV(page(tmp / "one.html")), "<h2>Open errors</h2><p>1 open error; the Technical tab lists them</p>",
          "OV of one.html")
    holds(OV(page(tmp / "two.html")), "<h2>Open errors</h2><p>2 open errors; the Technical tab lists them</p>",
          "OV of two.html")


@steps(S0, LINKS(P_REL), COPY("up"),
       REPLACE("up/" + P_REL + "/links.md", "\n| dashboards | `git@example.com:org/bi.git#docs/prd/dashboards` |", ""))
def test_publish_overview_linked_prds(built):
    """@prd T-473.5"""
    tmp = built
    for cmd in ("RENDER", "PUBLISH render up/docs/prd/orders --out <tmp>/up.html"):
        assert_exit(run(tmp, cmd), 0)
    holds(OV(page(tmp / "page.html")),
          "<h2>Linked PRDs</h2><h3>Upstreams</h3><ul><li><code>../greet</code></li></ul><h3>Consumers</h3><ul><li><code>"
          "git@example.com:org/bi.git#docs/prd/dashboards</code></li></ul>", "OV of page.html")
    holds(OV(page(tmp / "up.html")),
          "<h2>Linked PRDs</h2><h3>Upstreams</h3><ul><li><code>../greet</code></li></ul><h3>Consumers</h3>"
          "<p class=\"none\">None.</p>", "OV of up.html")
