"""Characterization tests of `prd brief render`'s page (features/briefs.md FR-362; test-cases/briefs.yaml)."""
from briefs_support import (  # noqa: F401
    P, Page, assert_holds, assert_holds_in_order, assert_lacks, assert_lines, assert_refused, case_tmp, given,
    last_list_items, page_raw, page_text, page_words, run, snapshot, text_of,
)

IN_DEVELOPMENT = ("This is being built. Some figures come from real data, but it isn't finished; "
                  "don't use it for decisions until it's live.")
PROPOSED = ("This describes a change that is still being decided. Some figures come from real data, but nothing here "
            "exists yet; don't use it for decisions.")
LIVE = "This describes what is live today. Figures are as of the dates shown."


def _rendered(tmp):
    res = run(tmp, "BRIEF render R --out out.html")
    assert res.exit == 0, res.stdout + res.stderr
    assert res.err == b"", res.stderr
    return tmp / "out.html"


@given("B0")
def test_out_inside_prd_folder(case_tmp):
    """@prd T-362.1"""
    tmp = case_tmp
    before = snapshot(tmp)
    for command in ("BRIEF render R --out docs/prd/orders/x.html",
                    "BRIEF render R --out docs/prd/orders/briefs/../../orders/y.html"):
        assert_refused(run(tmp, command), 1, "refused: --out is inside the PRD folder\n")
    assert snapshot(tmp) == before
    assert not (P(tmp) / "x.html").exists()
    assert not (P(tmp) / "y.html").exists()


@given("B0", "L 32: One line per order of the month you ask for.")
def test_findings_block_render(case_tmp):
    """@prd T-362.2"""
    tmp = case_tmp
    assert_lines(run(tmp, "BRIEF render R --out out.html"), 1,
                 ["R:32: brief-claim-unmarked: a paragraph in '## What you'll see' has no ids marker"])
    assert not (tmp / "out.html").exists()


@given("B0", "BP:drawn", "BK")
def test_page_loads_nothing(case_tmp):
    """@prd T-362.3"""
    tmp = case_tmp
    run_1 = run(tmp, "BRIEF scope docs/prd/orders reports")
    run_2 = run(tmp, "BRIEF render R --out out.html")
    for res in (run_1, run_2):
        assert res.exit == 0, res.stdout + res.stderr
        assert res.err == b"", res.stderr
    assert run_2.out == b"wrote out.html\n", run_2.stdout
    text = page_text(tmp / "out.html")
    assert_holds(text, ["<svg", "Detail", "(sample)"])
    assert_lacks(text, ["<script", "<link", "<iframe", "<img", "@import", r"re:\ssrc\s*=",
                        r"""re:href\s*=\s*["'](?!#)""", r"""re:url\((?!["']?(#|data:))"""])


@given("B0")
def test_title_and_disclaimer(case_tmp):
    """@prd T-362.4"""
    tmp = case_tmp
    out = _rendered(tmp)
    assert_holds_in_order(page_text(out), [
        "<title>Monthly report — what you'll get</title>",
        "<h1>Monthly report — what you'll get</h1>",
        IN_DEVELOPMENT,
        "<h2",
    ])
    page = Page(page_raw(out))
    h1s = page.nodes("h1")
    assert len(h1s) == 1, f"{len(h1s)} h1 elements"
    end = page.index("end", h1s[0])
    p_at = next((i for i in range(end + 1, len(page.events))
                 if page.events[i][0] == "start" and page.events[i][1].tag == "p"), None)
    assert p_at is not None, "no <p after the h1"
    between = [v for k, v in page.events[end + 1:p_at] if k == "data"]
    assert all(not t.strip() for t in between), f"text between the h1 and the paragraph: {between!r}"
    assert text_of(page.events[p_at][1]) == IN_DEVELOPMENT


@given("B0", "L 5: state: proposed")
def test_proposed_disclaimer(case_tmp):
    """@prd T-362.5"""
    text = page_text(_rendered(case_tmp))
    assert_holds_in_order(text, ["</h1>", PROPOSED, "<h2"])
    assert_lacks(text, ["This is being built.", "This describes what is live today."])


@given("B0", "L 5: state: live")
def test_live_disclaimer(case_tmp):
    """@prd T-362.6"""
    text = page_text(_rendered(case_tmp))
    assert_holds_in_order(text, ["</h1>", LIVE, "<h2"])
    assert_lacks(text, ["This is being built.", "still being decided"])


@given("B0")
def test_sections_and_no_answers(case_tmp):
    """@prd T-362.7"""
    out = _rendered(case_tmp)  # exit 0, stderr ""
    text = page_text(out)
    assert_holds(text, ["One line per order of the month you ask for.", "Two stores send their orders a week late."])
    assert_lacks(text, ["<!--", "Start in October", r"re:>\s*Answers\s*<"])
    page = Page(page_raw(out))
    assert [text_of(h) for h in page.nodes("h2")] == [
        "Why", "What you'll see", "How the numbers are decided", "Questions for you", "What it won't do",
        "How you'll know it's right", "What happens next",
    ]


@given("B0")
def test_figures_and_footnotes(case_tmp):
    """@prd T-362.8"""
    out = _rendered(case_tmp)
    text = page_text(out)
    assert_holds_in_order(text, [
        "Last month held 1234<sup>1</sup> orders.", "<table", "North", "600", "South", "400", "3 more", "234",
        "Total", "1234", "</table>", "<sup>2</sup>",
        "Orders in November 2026: as of 2026-12-05T15:20:00Z; development data",
        "Orders by store: as of 2026-12-05T15:20:00Z",
    ])
    assert_lacks(text, ["%LB%", "SELECT"])
    assert last_list_items(Page(page_raw(out))) == [
        "Orders in November 2026: as of 2026-12-05T15:20:00Z; development data",
        "Orders by store: as of 2026-12-05T15:20:00Z",
    ]


CSP_META = ("<meta http-equiv=\"Content-Security-Policy\" "
            "content=\"default-src 'none'; style-src 'unsafe-inline'; img-src data:\">")


@given("B0")
def test_content_security_policy_first(case_tmp):
    """@prd T-362.9"""
    text = page_text(_rendered(case_tmp))
    assert_holds_in_order(text, ["<head", CSP_META, "<style", "</head>"])
    head_at = text.find("<head")
    meta_end = text.find(CSP_META, head_at) + len(CSP_META)
    first_style = text.find("<style")
    assert first_style >= meta_end, f"a <style at {first_style} comes before the end of the meta element at {meta_end}"
