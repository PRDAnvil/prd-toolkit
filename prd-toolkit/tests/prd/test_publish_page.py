"""The page as a whole: what it never loads (FR-470), its header (FR-471) and its tabs (FR-472)."""

import datetime
import re
import subprocess

import pytest

from publish_support import (  # noqa: F401  (tmp and built are fixtures)
    COPY, ERR2, G, G0, NOTE, P_REL, REPLACE, S0, KnownFailure, BODY, BU, HEAD, assert_exit, assert_stderr,
    assert_stderr_first_line_starts, assert_stdout, before_style_end, built, git, holds, holds_in_order,
    holds_not, page, run, steps, sub, t470_effects, tmp,
)


def _render(tmp):
    r = run(tmp, "RENDER")
    assert_exit(r, 0)
    assert_stdout(r, sub(tmp, "wrote <tmp>/page.html\n"))
    return r


@steps(S0,
       REPLACE(P_REL + "/features/import.md", "- AC-001.1 When",
               "- AC-001.1 ![x](https://evil.example/a.png) ![d](data:image/png;base64,AAAA) [j](javascript:alert(1)) "
               "<script>alert(1)</script> When"),
       REPLACE(P_REL + "/prd.md", "| customer |", "| <iframe></iframe><object></object><embed><link rel=x> |"))
def test_publish_page_loads_nothing(built):
    """@prd T-470.1"""
    tmp = built
    r = _render(tmp)
    assert_stderr(r, NOTE)
    t470_effects(page(tmp / "page.html"))


@steps(S0,
       REPLACE(P_REL + "/features/import.md", "- AC-001.1 When an imported row",
               "- AC-001.1 <b>bold</b> $title {{x}} ![x](https://evil.example/a.png) "
               "![d](data:image/png;base64,AAAA) [j](javascript:alert(1)) [r](notes/a.md) When an imported row"))
def test_publish_page_text_as_text(built):
    """@prd T-470.2"""
    tmp = built
    r = run(tmp, "RENDER")
    assert_exit(r, 0)
    assert_stdout(r, sub(tmp, "wrote <tmp>/page.html\n"))
    assert_stderr(r, NOTE)
    text = page(tmp / "page.html")
    bu = BU(text)
    holds(bu, '<li id="AC-001.1"><strong>AC-001.1</strong> &lt;b&gt;bold&lt;/b&gt; $title {{x}} '
              '!<a href="https://evil.example/a.png">x</a> ', "BU")
    # "as text" (the case file's header): every tag, from a `<` to the next `>`, removed.
    bu_text = re.sub(r"<[^>]*>", "", bu)
    for t in ("data:image/png;base64,AAAA", "javascript:alert(1)", "notes/a.md"):
        holds(bu_text, t, "BU as text")
    for t in ('href="data:', 'href="javascript:', 'href="notes/a.md"'):
        holds_not(text, t, "PAGE")


@steps(S0, REPLACE(P_REL + "/prd.md", "## 13. Open questions\n\nNone.\n", "## 13. Open questions\n"))
def test_publish_page_empty_part_none(built):
    """@prd T-470.3"""
    tmp = built
    r = _render(tmp)
    assert_stderr(r, NOTE)
    holds(BU(page(tmp / "page.html")),
          "<h2>Open questions</h2>\n<p class=\"none\">None.</p>\n<h2>Running in each environment</h2>", "BU")


@steps(S0, COPY("b"), REPLACE("b/" + P_REL + "/prd.md", "# Orders service\n", ""))
def test_publish_page_header_title(built):
    """@prd T-471.1"""
    tmp = built
    day0 = datetime.date.today()
    r1 = run(tmp, "RENDER")
    day1 = datetime.date.today()
    r2 = run(tmp, "PUBLISH render b/docs/prd/orders --out <tmp>/b.html")
    for r in (r1, r2):
        assert_exit(r, 0)
        assert_stderr_first_line_starts(r, "prd_publish: diagram at prd.md:")
    assert_stdout(r1, sub(tmp, "wrote <tmp>/page.html\n"))
    assert_stdout(r2, sub(tmp, "wrote <tmp>/b.html\n"))
    text = page(tmp / "page.html")
    head = HEAD(text)
    expected = {
        "<h1>Orders service</h1>\n<dl class=\"facts\"><dt>Project</dt><dd>orders</dd><dt>PRD version</dt><dd>1.0.0</dd>"
        "<dt>Status</dt><dd>Approved</dd><dt>Commit</dt><dd>no commit</dd><dt>Generated</dt><dd>"
        + d.isoformat() + "</dd></dl>"
        for d in (day0, day1)
    }
    assert head in expected, f"HEAD is {head!r}"
    holds(text, "<title>orders PRD 1.0.0</title>", "page.html")
    assert HEAD(page(tmp / "b.html")).startswith("<h1>orders</h1>")


@steps(S0, COPY("d"), REPLACE("d/" + P_REL + "/prd.md", "status: Approved", "status: Draft"),
       COPY("r"), REPLACE("r/" + P_REL + "/prd.md", "status: Approved", "status: In review"))
def test_publish_page_status_flag(built):
    """@prd T-471.2"""
    tmp = built
    for cmd in ("RENDER", "PUBLISH render d/docs/prd/orders --out <tmp>/d.html",
                "PUBLISH render r/docs/prd/orders --out <tmp>/r.html"):
        assert_exit(run(tmp, cmd), 0)
    text = page(tmp / "page.html")
    holds_not(BODY(text), "status-flag", "BODY of page.html")
    holds(HEAD(text), "<dt>Status</dt><dd>Approved</dd>", "HEAD of page.html")
    holds(HEAD(page(tmp / "d.html")), '<dt>Status</dt><dd><span class="status-flag">Draft</span></dd>', "HEAD of d.html")
    holds(HEAD(page(tmp / "r.html")), '<dt>Status</dt><dd><span class="status-flag">In review</span></dd>',
          "HEAD of r.html")


def _short_head(tmp) -> str:
    return git(tmp, "-C", str(tmp), "rev-parse", "--short", "HEAD").strip()


# H, read right after step G (the cases' notes), kept per test by its resolved <tmp>.
_H: dict = {}


def _read_h(tmp) -> None:
    _H[str(tmp)] = _short_head(tmp)


@steps(S0, G, _read_h, COPY("e"), G0("e"))
def test_publish_page_commit(built):
    """@prd T-471.3"""
    tmp = built
    h = _H.pop(str(tmp))
    r1 = run(tmp, "RENDER")
    r2 = run(tmp, "PUBLISH render e/docs/prd/orders --out <tmp>/e.html")
    for r in (r1, r2):
        assert_exit(r, 0)
    holds(HEAD(page(tmp / "page.html")), f"<dt>Commit</dt><dd>{h}</dd>", "HEAD of page.html")
    holds(HEAD(page(tmp / "e.html")), "<dt>Commit</dt><dd>no commit</dd>", "HEAD of e.html")


@pytest.mark.xfail(strict=True, raises=KnownFailure)
@steps(S0, G, _read_h, ERR2(P_REL))
def test_publish_page_commit_uncommitted(built):
    """@prd T-471.4 known-failing E-165"""
    tmp = built
    h = _H.pop(str(tmp))
    r = run(tmp, "RENDER")
    out = tmp / "page.html"
    # The symptom, checked right after the run: HEAD holds `<dt>Commit</dt><dd>H</dd>`, the hash with nothing after it.
    if out.is_file():
        text = page(out)
        i = text.find("<header>\n")
        j = text.find("\n</header>", i + len("<header>\n")) if i >= 0 else -1
        if j >= 0 and f"<dt>Commit</dt><dd>{h}</dd>" in text[i + len("<header>\n"):j]:
            raise KnownFailure("HEAD holds <dt>Commit</dt><dd>H</dd>, the hash with nothing after it")
    assert_exit(r, 0)
    assert_stdout(r, sub(tmp, "wrote <tmp>/page.html\n"))
    holds(HEAD(page(out)), f"<dt>Commit</dt><dd>{h} (uncommitted changes)</dd>", "HEAD")


@steps(S0)
def test_publish_page_tabs(built):
    """@prd T-472.1"""
    tmp = built
    r = run(tmp, "RENDER")
    assert_exit(r, 0)
    assert_stdout(r, sub(tmp, "wrote <tmp>/page.html\n"))
    assert_stderr(r, NOTE)
    text = page(tmp / "page.html")
    assert text.startswith("<!doctype html>\n<html lang=\"en\">"), f"PAGE starts {text[:40]!r}"
    holds_in_order(text, [
        '<input class="tab-input" type="radio" name="tab" id="tab-overview" checked>',
        '<input class="tab-input" type="radio" name="tab" id="tab-business">',
        '<input class="tab-input" type="radio" name="tab" id="tab-technical">',
        '<label for="tab-overview">Overview</label>',
        '<label for="tab-business">Business</label>',
        '<label for="tab-technical">Technical</label>',
        '<section class="panel" id="overview">',
        '<section class="panel" id="business">',
        '<section class="panel" id="technical">',
    ], "PAGE")
    assert text.count(" checked>") == 1, f"' checked>' appears {text.count(' checked>')} times"
    holds_not(text, "<script", "PAGE")


@steps(S0)
def test_publish_page_print_style(built):
    """@prd T-472.2"""
    tmp = built
    r = _render(tmp)
    assert_stderr(r, NOTE)
    holds(before_style_end(page(tmp / "page.html")),
          "@media print { .panel { display: block; } .tabs { display: none; } }", "PAGE before its first </style>")
