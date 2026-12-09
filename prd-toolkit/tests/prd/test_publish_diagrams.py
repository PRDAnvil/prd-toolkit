"""Mermaid diagrams: drawn as inline SVG through the launcher (FR-482), or shown as source (FR-483)."""

import html
import re
from html.parser import HTMLParser

import pytest
import yaml

from publish_support import (  # noqa: F401  (tmp and built are fixtures)
    FENCES, NOTE, P_REL, REPLACE, REPO, S0, SRC4, KnownFailure, BU, OV, TE, assert_exit, assert_stderr,
    assert_stderr_first_line_starts, assert_stderr_last_line, assert_stdout, built, holds, holds_not, page, run,
    steps, sub, t470_effects, tmp,
)

LAUNCH_RENDER = "LAUNCH render P --out <tmp>/page.html"


def _svgs(text: str):
    """Each drawn SVG: (N, the text from <svg id="diagram-N" to its </svg></figure>)."""
    out = []
    for m in re.finditer(r'<svg id="diagram-(\d+)"', text):
        end = text.find("</svg></figure>", m.start())
        assert end >= 0, f"no </svg></figure> after {m.group(0)}"
        out.append((m.group(1), text[m.start():end + len("</svg></figure>")]))
    return out


class _SvgRead(HTMLParser):
    """An SVG read with html.parser.HTMLParser: every attribute (name lowercased, value decoded, as the parser gives
    them) and every text (handle_data, <style> content included)."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.attrs = []
        self.texts = []

    def handle_starttag(self, tag, attrs):
        self.attrs += [(k, v) for k, v in attrs]

    handle_startendtag = handle_starttag

    def handle_data(self, data):
        self.texts.append(data)


def _read_svg(svg: str) -> _SvgRead:
    p = _SvgRead()
    p.feed(svg)
    p.close()
    return p


def _url_targets(s: str) -> list:
    """Each `url(` target in s that starts with `#`, the `#` written bare or after one `"` or `'`, taken from that
    `#` up to the first `)`, quote or white space (or the end of s)."""
    out = []
    for m in re.finditer(r"url\(", s):
        rest = s[m.end():]
        if rest[:1] in ('"', "'"):
            rest = rest[1:]
        if not rest.startswith("#"):
            continue
        cut = re.search(r"[)\"'\s]", rest)
        out.append(rest[:cut.start()] if cut else rest)
    return out


def _in_root(value: str, root: str) -> bool:
    """value is root or starts with root and a hyphen."""
    return value == root or value.startswith(root + "-")


@steps(S0, publish=False)  # a test that runs only LAUNCH makes no renderer check (the case file's header)
def test_publish_diagrams_drawn(built):
    """@prd T-482.1"""
    tmp = built
    r = run(tmp, LAUNCH_RENDER)
    assert_exit(r, 0)
    assert_stdout(r, sub(tmp, "wrote <tmp>/page.html\n"))
    assert_stderr(r, "")
    text = page(tmp / "page.html")
    ov, te = OV(text), TE(text)
    # Effect 1.
    holds(ov, '<h2>Architecture</h2><figure class="diagram"><svg id="diagram-1"', "OV")
    holds(te, '<h2>Architecture</h2>' + '\n' + '<figure class="diagram"><svg id="diagram-2"', "TE")
    # Effect 2: exactly once, the strings joined with nothing between them.
    folded = ('</svg></figure>' + '\n' + '<details><summary>Diagram source</summary><pre class="mermaid-source">'
              + SRC4 + '</pre></details>')
    for part, name in ((ov, "OV"), (te, "TE")):
        assert part.count(folded) == 1, f"{name} holds the folded source {part.count(folded)} times"
    # Effect 3.
    holds_not(text, 'pre class="mermaid"', "PAGE")
    holds_not(text, "<details open", "PAGE")
    # Effects 4 and 5, on each SVG from <svg id="diagram-N" to its </svg></figure>.
    svgs = _svgs(text)
    assert svgs, "PAGE holds no drawn SVG"
    for n, svg in svgs:
        root = f"diagram-{n}"
        read = _read_svg(svg)
        for k, v in read.attrs:
            if k == "id":
                v = "" if v is None else v
                assert _in_root(v, root), f"id {v!r} in {root}"
            if k in ("href", "xlink:href") and v is not None and v.startswith("#"):
                assert _in_root(v, "#" + root), f"{k}={v!r} in {root}"
        strings = [v for _, v in read.attrs if v is not None] + read.texts
        for s in strings:
            for target in _url_targets(s):
                assert _in_root(target, "#" + root), f"url( target {target!r} in {root}"
        bare = re.sub(r"<[^>]*>", "", svg)
        for word in ("Importer", "PostgreSQL", "Geocoder", "API"):
            assert word in bare, f"the text of {root}, its tags removed, lacks {word}"
    # Effect 6.
    t470_effects(text)


@steps(S0, FENCES, publish=False)
def test_publish_diagrams_numbering(built):
    """@prd T-482.2"""
    tmp = built
    r = run(tmp, LAUNCH_RENDER)
    assert_exit(r, 0)
    assert_stdout(r, sub(tmp, "wrote <tmp>/page.html\n"))
    text = page(tmp / "page.html")
    ids = re.findall(r'<svg id="([^"]*)"', text)
    assert ids == ["diagram-1", "diagram-4"], f'the <svg id="…" values in PAGE are {ids}'
    holds(OV(text), "diagram-1", "OV")
    holds(TE(text), "diagram-4", "TE")


def _source_label() -> str:
    refs = REPO / "prd-toolkit" / "references" / "languages"
    en = yaml.safe_load((refs / "en.yaml").read_bytes().decode("utf-8"))["labels"]
    es = yaml.safe_load((refs / "es.yaml").read_bytes().decode("utf-8"))["labels"]
    keys = [k for k, v in en.items() if v == "Diagram source"]
    assert len(keys) == 1, f"en.yaml labels hold {len(keys)} keys whose value is Diagram source"
    return es[keys[0]]


@pytest.mark.xfail(strict=True, raises=KnownFailure)
@steps(S0, REPLACE(P_REL + "/prd.md", "updated: 2026-10-29", "updated: 2026-10-29\nlanguage: es"), publish=False)
def test_publish_diagrams_source_label_language(built):
    """@prd T-482.3 known-failing E-160"""
    tmp = built
    r = run(tmp, LAUNCH_RENDER)
    out = tmp / "page.html"
    # The symptom, checked right after the run: OV holds `<details><summary>Diagram source</summary>`.
    if out.is_file():
        try:
            ov = OV(page(out))
        except AssertionError:
            ov = None
        if ov is not None and "<details><summary>Diagram source</summary>" in ov:
            raise KnownFailure("OV holds <details><summary>Diagram source</summary>")
    assert_exit(r, 0)
    assert_stdout(r, sub(tmp, "wrote <tmp>/page.html\n"))
    assert_stderr(r, "")
    s = _source_label()
    assert s != "Diagram source", "es.yaml's label for the diagram source is `Diagram source`"
    text = page(out)
    want = "</svg></figure>" + "\n" + "<details><summary>" + html.escape(s) + "</summary>"
    for part, name in ((OV(text), "OV"), (TE(text), "TE")):
        holds(part, want, name)


@steps(S0)
def test_publish_diagrams_shown_as_source(built):
    """@prd T-483.1"""
    tmp = built
    r = run(tmp, "RENDER")
    assert_exit(r, 0)
    assert_stdout(r, sub(tmp, "wrote <tmp>/page.html\n"))
    assert_stderr(r, "prd_publish: diagram at prd.md:45 shown as source: the renderer cannot load: "
                     "No module named 'mermaidx'\n")
    text = page(tmp / "page.html")
    src = '<pre class="mermaid">' + SRC4 + "</pre>"
    for part, name in ((OV(text), "OV"), (TE(text), "TE")):
        assert part.count(src) == 1, f"{name} holds the source {part.count(src)} times"
    holds_not(text, "<figure", "PAGE")
    holds_not(text, "mermaid-source", "PAGE")


@steps(S0, FENCES, publish=False)
def test_publish_diagrams_reasons(built):
    """@prd T-483.2"""
    tmp = built
    r = run(tmp, LAUNCH_RENDER)
    assert_exit(r, 0)
    assert_stdout(r, sub(tmp, "wrote <tmp>/page.html\n"))
    assert_stderr_first_line_starts(r, "prd_publish: diagram at prd.md:32 shown as source: the renderer failed: ")
    assert_stderr_last_line(r, "prd_publish: diagram at prd.md:37 shown as source: the SVG holds an href that is not #…")
    # relations: run_1's stderr holds exactly two lines (str.splitlines()).
    lines = r.err_text.splitlines()
    assert len(lines) == 2, f"stderr holds {len(lines)} lines: {r.err!r}"
    text = page(tmp / "page.html")
    bu = BU(text)
    holds(bu, '<pre class="mermaid">flowchart LR\n  A --&gt; (((\n</pre>', "BU")
    holds(bu, '<pre class="mermaid">flowchart TB', "BU")
    # PAGE with every <pre class="mermaid">…</pre> element removed.
    stripped = re.sub(r'<pre class="mermaid">.*?</pre>', "", text, flags=re.S)
    holds_not(stripped, "evil.example", "PAGE without its mermaid pre elements")
    holds(OV(text), '<svg id="diagram-1"', "OV")


@steps(S0, REPLACE(P_REL + "/prd.md", "Personas: a sales rep", "```sh\necho hi\n```\n\nPersonas: a sales rep"))
def test_publish_diagrams_other_fence(built):
    """@prd T-483.3"""
    tmp = built
    r = run(tmp, "RENDER")
    assert_exit(r, 0)
    assert_stdout(r, sub(tmp, "wrote <tmp>/page.html\n"))
    # The sh fence adds four lines above section 4's fence: the case names line 49.
    assert_stderr(r, "prd_publish: diagram at prd.md:49 shown as source: the renderer cannot load: "
                     "No module named 'mermaidx'\n")
    holds(BU(page(tmp / "page.html")), '<pre><code class="language-sh">echo hi\n</code></pre>', "BU")
