"""The summaries document: what render refuses (FR-468) and the summary box it shows (FR-476)."""

from publish_support import (  # noqa: F401  (tmp and built are fixtures)
    NOTE, P_REL, S0, Y600, Y601, BU, TE, append, assert_exit, assert_stderr, assert_stdout,
    built, holds, holds_not, page, run, steps, sub, tmp, WRITE,
)

REFUSED_SHAPE = "refused: summaries: must be an object with version and areas\n"


def _refused(tmp, summaries: str):
    return run(tmp, f"PUBLISH render P --out <tmp>/page.html --summaries <tmp>/{summaries}")


@steps(S0, WRITE("s1.json", "[]"), WRITE("s2.json", "\"text\""), WRITE("s3.json", "5"),
       WRITE("s4.json", "{\"version\": \"1.0.0\", \"areas\": []}"))
def test_publish_summaries_not_an_object(built):
    """@prd T-468.1"""
    tmp = built
    for name in ("s1.json", "s2.json", "s3.json", "s4.json"):
        r = _refused(tmp, name)
        assert_exit(r, 1)
        assert_stdout(r, "")
        assert_stderr(r, REFUSED_SHAPE)
    assert not (tmp / "page.html").exists()


@steps(S0, WRITE("s.json", "{\"version\": \"0.9.0\", \"areas\": {}}"))
def test_publish_summaries_version(built):
    """@prd T-468.2"""
    tmp = built
    r = _refused(tmp, "s.json")
    assert_exit(r, 1)
    assert_stdout(r, "")
    assert_stderr(r, "refused: summaries: version 0.9.0 is not the PRD's 1.0.0\n")
    assert not (tmp / "page.html").exists()


@steps(S0, WRITE(P_REL + "/features/empty.md", "# Empty\n"),
       WRITE("s.json", "{\"version\": \"1.0.0\", \"areas\": {\"nope\": {\"text\": \"x\", \"ids\": []}, "
                       "\"overview\": {\"text\": \"x\", \"ids\": []}, \"empty\": {\"text\": \"x\"}}}"))
def test_publish_summaries_unknown_area(built):
    """@prd T-468.3"""
    tmp = built
    r = _refused(tmp, "s.json")
    assert_exit(r, 1)
    assert_stdout(r, "")
    assert_stderr(r, "refused: summaries: area 'nope' does not exist\nrefused: summaries: area 'overview' does not "
                     "exist\nrefused: summaries: area 'empty' does not exist\n")
    assert not (tmp / "page.html").exists()


@steps(S0, WRITE("s.json", "{\"version\": \"1.0.0\", \"areas\": {\"import\": \"text\", \"api\": {\"ids\": "
                           "[\"FR-001\"]}, \"nfr\": {\"text\": 5}}}"))
def test_publish_summaries_entry_shape(built):
    """@prd T-468.4"""
    tmp = built
    r = _refused(tmp, "s.json")
    assert_exit(r, 1)
    assert_stdout(r, "")
    assert_stderr(r, "refused: summaries: import: must be an object with text and ids\n"
                     "refused: summaries: api: must be an object with text and ids\n"
                     "refused: summaries: nfr: must be an object with text and ids\n")
    assert not (tmp / "page.html").exists()


@steps(S0,
       WRITE("s1.json", "{\"version\": \"1.0.0\", \"areas\": {\"import\": {\"text\": \"x\", \"ids\": \"FR-001\"}}}"),
       WRITE("s2.json", "{\"version\": \"1.0.0\", \"areas\": {\"import\": {\"text\": \"x\", \"ids\": [1]}}}"),
       WRITE("s3.json", "{\"version\": \"1.0.0\", \"areas\": {\"import\": {\"text\": \"x\", \"ids\": [[\"FR-001\"]]}}}"),
       WRITE("s4.json", "{\"version\": \"1.0.0\", \"areas\": {\"import\": {\"text\": \"" + Y601 + "\", \"ids\": [1]}}}"))
def test_publish_summaries_ids_shape(built):
    """@prd T-468.5"""
    tmp = built
    for name in ("s1.json", "s2.json", "s3.json", "s4.json"):
        r = _refused(tmp, name)
        assert_exit(r, 1)
        assert_stdout(r, "")
        assert_stderr(r, "refused: summaries: import: ids must be a list of requirement IDs\n")
    assert not (tmp / "page.html").exists()


@steps(S0, WRITE("s.json", "{\"version\": \"1.0.0\", \"areas\": {\"import\": {\"text\": \"x\", \"ids\": "
                           "[\"FR-999\", \"FR-002\", \"AC-001.1\", \"FR-001\"]}}}"))
def test_publish_summaries_ids_defined(built):
    """@prd T-468.6"""
    tmp = built
    r = _refused(tmp, "s.json")
    assert_exit(r, 1)
    assert_stdout(r, "")
    assert_stderr(r, "refused: summaries: import: FR-999 is not defined\n"
                     "refused: summaries: import: FR-002 belongs to area 'api'\n"
                     "refused: summaries: import: AC-001.1 is not defined\n")
    assert not (tmp / "page.html").exists()


@steps(S0,
       WRITE("s600.json", "{\"version\": \"1.0.0\", \"areas\": {\"import\": {\"text\": \"" + Y600 + "\", \"ids\": []}}}"),
       WRITE("s601.json", "{\"version\": \"1.0.0\", \"areas\": {\"import\": {\"text\": \"" + Y601 + "\", \"ids\": []}}}"))
def test_publish_summaries_text_length(built):
    """@prd T-468.7"""
    tmp = built
    r1 = run(tmp, "PUBLISH render P --out <tmp>/ok.html --summaries <tmp>/s600.json")
    r2 = run(tmp, "PUBLISH render P --out <tmp>/no.html --summaries <tmp>/s601.json")
    assert_exit(r1, 0)
    assert_stdout(r1, sub(tmp, "wrote <tmp>/ok.html\n"))
    assert_stderr(r1, NOTE)
    assert_exit(r2, 1)
    assert_stdout(r2, "")
    assert_stderr(r2, "refused: summaries: import: text is 601 characters; at most 600\n")
    assert (tmp / "ok.html").exists()
    holds(page(tmp / "ok.html"), Y600, "ok.html")
    assert not (tmp / "no.html").exists()


@steps(S0, WRITE("s.json", "{\"version\": \"2.0.0\", \"areas\": {\"api\": {\"text\": \"" + Y601 + "\", \"ids\": "
                           "[\"FR-001\"]}, \"nope\": {\"text\": \"x\"}}}"))
def test_publish_summaries_several_problems(built):
    """@prd T-468.8"""
    tmp = built
    r = _refused(tmp, "s.json")
    assert_exit(r, 1)
    assert_stdout(r, "")
    assert_stderr(r, "refused: summaries: version 2.0.0 is not the PRD's 1.0.0\n"
                     "refused: summaries: api: FR-001 belongs to area 'import'\n"
                     "refused: summaries: api: text is 601 characters; at most 600\n"
                     "refused: summaries: area 'nope' does not exist\n")
    assert not (tmp / "page.html").exists()


@steps(S0, WRITE("s.json", "null"))  # "write <tmp>/s.json as `null`": that text and nothing after it
def test_publish_summaries_null(built):
    """@prd T-468.9"""
    tmp = built
    r = run(tmp, "PUBLISH render P --out <tmp>/page.html --summaries <tmp>/s.json")
    assert_exit(r, 1)
    assert_stdout(r, "")
    assert_stderr(r, "refused: summaries: must be an object with version and areas\n")
    # effects: <tmp>/page.html does not exist
    assert not (tmp / "page.html").exists(), "<tmp>/page.html exists"


@steps(S0, WRITE("s.json", '{"version": "1.0.0"}'))  # the case's `{\"version\": \"1.0.0\"}`, \" a plain "
def test_publish_summaries_no_areas_key(built):
    """@prd T-468.10"""
    tmp = built
    r = run(tmp, "PUBLISH render P --out <tmp>/page.html --summaries <tmp>/s.json")
    assert_exit(r, 1)
    assert_stdout(r, "")
    assert_stderr(r, "refused: summaries: must be an object with version and areas\n")
    # effects: <tmp>/page.html does not exist
    assert not (tmp / "page.html").exists(), "<tmp>/page.html exists"


@steps(S0, WRITE("s.json", "{\"version\": \"1.0.0\", \"areas\": {\"api\": {\"text\": \"Reps look orders up. <b>x</b> "
                           "**y**\", \"ids\": [\"UJ-01\", \"FR-002\", \"FR-003\"]}}}"))
def test_publish_summaries_box(built):
    """@prd T-476.1"""
    tmp = built
    r1 = run(tmp, "PUBLISH render P --out <tmp>/page.html --summaries <tmp>/s.json")
    r2 = run(tmp, "PUBLISH render P --out <tmp>/plain.html")
    for r in (r1, r2):
        assert_exit(r, 0)
        assert_stderr(r, NOTE)
    bu = BU(page(tmp / "page.html"))
    holds(bu, '<h2>Requirements: api</h2><div class="summary"><p class="label">Summary by Claude of UJ-01, FR-002, '
              'FR-003, PRD 1.0.0</p><p>Reps look orders up. &lt;b&gt;x&lt;/b&gt; **y**</p><p class="label">Blocks: '
              '<a href="#UJ-01">UJ-01</a> <a href="#FR-002">FR-002</a> <a href="#FR-003">FR-003</a></p></div>'
              '<h3 id="FR-002">', "BU")
    holds(bu, '<h2>Requirements: import</h2><h3 id="FR-001">', "BU")
    holds_not(page(tmp / "plain.html"), 'class="summary"', "plain.html")


def _ids_json(ids: str) -> str:
    return "{\"version\": \"1.0.0\", \"areas\": {\"api\": {\"text\": \"x\", \"ids\": " + ids + "}}}"


def _append_three(tmp):
    append(tmp / P_REL / "features" / "api.md",
           "\n### FR-005 Five\nStatus: approved\n\n### FR-006 Six\nStatus: approved\n\n### FR-007 Seven\n"
           "Status: approved\n")


@steps(S0, _append_three,
       WRITE("a.json", _ids_json("[\"FR-005\", \"FR-006\", \"FR-007\", \"FR-002\", \"UJ-01\"]")),
       WRITE("b.json", _ids_json("[\"FR-002\", \"FR-003\", \"FR-005\"]")),
       WRITE("c.json", _ids_json("[\"FR-007\", \"FR-006\", \"FR-005\"]")))
def test_publish_summaries_label_ranges(built):
    """@prd T-476.2"""
    tmp = built
    for name in ("a", "b", "c"):
        r = run(tmp, f"PUBLISH render P --out <tmp>/{name}.html --summaries <tmp>/{name}.json")
        assert_exit(r, 0)
    holds(page(tmp / "a.html"), '<p class="label">Summary by Claude of FR-005–FR-007, FR-002, UJ-01, PRD 1.0.0</p>',
          "a.html")
    holds(page(tmp / "b.html"), '<p class="label">Summary by Claude of FR-002, FR-003, FR-005, PRD 1.0.0</p>', "b.html")
    holds(page(tmp / "c.html"), '<p class="label">Summary by Claude of FR-007, FR-006, FR-005, PRD 1.0.0</p>', "c.html")


@steps(S0, WRITE("e.json", _ids_json("[]")),
       WRITE("n.json", "{\"version\": \"1.0.0\", \"areas\": {\"api\": {\"text\": \"x\"}}}"))
def test_publish_summaries_no_ids(built):
    """@prd T-476.3"""
    tmp = built
    for name in ("e", "n"):
        r = run(tmp, f"PUBLISH render P --out <tmp>/{name}.html --summaries <tmp>/{name}.json")
        assert_exit(r, 0)
    for name in ("e", "n"):
        text = page(tmp / f"{name}.html")
        holds(text, '<h2>Requirements: api</h2><div class="summary"><p class="label">Summary by Claude of area api, '
                    'PRD 1.0.0</p><p>x</p></div><h3 id="FR-002">', f"{name}.html")
        holds_not(text, "Blocks:", f"{name}.html")


@steps(S0, WRITE("s.json", "{\"version\": \"1.0.0\", \"areas\": {\"nfr\": {\"text\": \"Lookups are quick.\", "
                           "\"ids\": [\"NFR-004\"]}}}"))
def test_publish_summaries_nfr_box(built):
    """@prd T-476.4"""
    tmp = built
    r = run(tmp, "PUBLISH render P --out <tmp>/page.html --summaries <tmp>/s.json")
    assert_exit(r, 0)
    assert_stdout(r, sub(tmp, "wrote <tmp>/page.html\n"))
    assert_stderr(r, NOTE)
    text = page(tmp / "page.html")
    holds(TE(text), '<h2>Non-functional requirements</h2>\n<div class="summary"><p class="label">Summary by Claude of '
                    'NFR-004, PRD 1.0.0</p><p>Lookups are quick.</p><p class="label">Blocks: <a href="#NFR-004">'
                    'NFR-004</a></p></div><h3 id="NFR-004">', "TE")
    holds_not(BU(text), "Lookups are quick.", "BU")
