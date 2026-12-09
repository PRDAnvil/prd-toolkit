"""prdlint.diagrams.check_svg, called in the test process (FR-484).

A CHECK case uses no <tmp> and makes neither of the header's two checks (the git check and the renderer check).
"""

import pytest

from publish_support import SVG, load_check_svg


@pytest.fixture
def CHECK(monkeypatch):
    return load_check_svg(monkeypatch)


def test_publish_svgcheck_admits(CHECK):
    """@prd T-484.1"""
    got = [CHECK(SVG("")),
           CHECK("\n  <?xml version=\"1.0\" encoding=\"UTF-8\"?>\n" + SVG("") + "\n")]
    assert got == [None, None]


def test_publish_svgcheck_one_element(CHECK):
    """@prd T-484.2"""
    inputs = [
        "",
        '<svg id="diagram-1"></svg><svg></svg>',
        '<p></p><svg id="diagram-1"></svg>',
        SVG("<!-- c -->"),
        SVG("<?x?>"),
        '<svg id="my-svg"></svg>',
        '<svg id="diagram-1x"></svg>',
    ]
    assert [CHECK(s) for s in inputs] == [
        "the SVG is not one <svg> element",
        "the SVG is not one <svg> element",
        "the SVG is not one <svg> element",
        "the SVG holds a comment, CDATA or processing instruction",
        "the SVG holds a comment, CDATA or processing instruction",
        "the SVG's root has no diagram-<n> ID",
        "the SVG's root has no diagram-<n> ID",
    ]


def test_publish_svgcheck_script(CHECK):
    """@prd T-484.3"""
    inputs = [
        "<script>x</script>",
        "<SCRIPT>x</SCRIPT>",
        "<svg:script>x</svg:script>",
        "<foreignObject></foreignObject>",
        '<g onload="x"></g>',
        '<g ONCLICK="x"></g>',
    ]
    assert [CHECK(SVG(x)) for x in inputs] == [
        "the SVG holds <script",
        "the SVG holds <script",
        "the SVG holds <script",
        "the SVG holds <foreignObject",
        "the SVG holds an on…= attribute",
        "the SVG holds an on…= attribute",
    ]


def test_publish_svgcheck_href_and_url(CHECK):
    """@prd T-484.4"""
    inputs = [
        '<a href="https://evil.example/"></a>',
        '<use href="#arrow"></use>',
        '<use href="#diagram-2-x"></use>',
        '<a href="&#x68;ttps://x"></a>',
        '<path style="fill:url(http://x)"></path>',
        '<path fill="url(#diagram-12-x)"></path>',
        '<path style="fill:&#x75;rl(http://x)"></path>',
    ]
    assert [CHECK(SVG(x)) for x in inputs] == [
        "the SVG holds an href that is not #…",
        "the SVG holds an href that is not #…",
        "the SVG holds an href that is not #…",
        "the SVG holds an href that is not #…",
        "the SVG holds a url( that is not url(#…)",
        "the SVG holds a url( that is not url(#…)",
        "the SVG holds a url( that is not url(#…)",
    ]


def test_publish_svgcheck_tags(CHECK):
    """@prd T-484.5"""
    inputs = [
        "<b>x</b>",
        "<DIV>x</DIV>",
        "<image></image>",
        '<animate attributeName="x"></animate>',
        '<g title="x></g>',
        "<title><g></g></title>",
    ]
    assert [CHECK(SVG(x)) for x in inputs] == [
        "the SVG holds <b>, which is not a drawing element",
        "the SVG holds <div>, which is not a drawing element",
        "the SVG holds <image>, which is not a drawing element",
        "the SVG holds <animate>, which is not a drawing element",
        "the SVG holds a tag that does not close",
        "the SVG holds a tag inside <title>, where HTML reads it",
    ]


def test_publish_svgcheck_css(CHECK):
    """@prd T-484.6"""
    inputs = [
        "<text>a\\b</text>",  # one backslash
        '<style>@import "x.css";</style>',
        "<style>@font-face{font-family:x}</style>",
        '<style>a{background:image-set("x" 1x)}</style>',
        '<g src="x"></g>',
    ]
    assert inputs[0].count("\\") == 1
    assert [CHECK(SVG(x)) for x in inputs] == [
        "the SVG holds a backslash, which CSS can use to hide url( or @import",
        "the SVG holds @import",
        "the SVG holds @font-face",
        "the SVG holds image-set(",
        "the SVG holds src=",
    ]


def test_publish_svgcheck_first_rule(CHECK):
    """@prd T-484.7"""
    got = [
        CHECK(SVG('<b onclick="x"><script></script></b>')),
        CHECK('<svg id="my-svg"><!-- x --></svg>'),
        CHECK(SVG('<b href="https://x"></b>')),
    ]
    assert got == [
        "the SVG holds <script",
        "the SVG holds a comment, CDATA or processing instruction",
        "the SVG holds an href that is not #…",
    ]
