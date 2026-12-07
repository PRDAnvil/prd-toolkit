"""Characterization tests of `prd brief collect --answers` (features/briefs.md FR-363; test-cases/briefs.yaml)."""
import json

from briefs_support import (  # noqa: F401
    R, assert_json_at, assert_keys_at, assert_refused, case_tmp, files, given, one_json, run, snapshot, tok,
    write_line_to, write_text,
)

COLLECT = "BRIEF collect R --answers <tmp>/answers.json"


def _collect(tmp):
    res = run(tmp, COLLECT)
    assert res.exit == 0, res.stdout + res.stderr
    assert res.err == b"", res.stderr
    return one_json(res)


@given("B0", "BA")
def test_worklist_document(case_tmp):
    """@prd T-363.1"""
    tmp = case_tmp
    before = snapshot(tmp)
    doc = _collect(tmp)
    assert_keys_at(doc, {
        "": ["interface", "kind", "brief", "items"],
        "items.0": ["n", "who", "when", "via", "text", "anchor", "question", "ids"],
    })
    assert_json_at(doc, {
        "interface": 1,
        "kind": "brief-worklist",
        "brief": "reports",
        "items.3": {"n": 4, "who": "Lee", "when": "2026-12-09", "via": "email", "text": "Looks right to me — thanks.",
                    "anchor": "unanchored", "question": None, "ids": []},
    })
    answers = json.loads(files("answers"))
    items = doc["items"]
    assert len(items) == 7, items
    assert [item["n"] for item in items] == [1, 2, 3, 4, 5, 6, 7]
    for item, answer in zip(items, answers):
        for key in ("who", "when", "via", "text"):
            assert item[key] == answer[key], (item, answer)
    assert snapshot(tmp) == before


@given("B0", "BA")
def test_question_anchor(case_tmp):
    """@prd T-363.2"""
    assert_json_at(_collect(case_tmp), {
        "items.0": {"n": 1, "who": "Dana", "when": "2026-12-08", "via": "doc comment",
                    "text": "Start in February; older rows are noise.", "anchor": "question", "question": "Q1",
                    "ids": ["AC-005.1"]},
    })


@given("B0", "BA")
def test_quote_anchors(case_tmp):
    """@prd T-363.3"""
    assert_json_at(_collect(case_tmp), {
        "items.1": {"n": 2, "who": "Dana", "when": "2026-12-08", "via": "doc comment", "text": "Keep the total.",
                    "anchor": "claim", "question": None, "ids": ["FR-006"]},
        "items.5": {"n": 6, "who": "Dana", "when": "2026-12-08", "via": "doc comment", "text": "Only North is late.",
                    "anchor": "question", "question": "Q2", "ids": []},
    })


@given("B0", "BA")
def test_unanchored(case_tmp):
    """@prd T-363.4"""
    assert_json_at(_collect(case_tmp), {
        "items.2": {"n": 3, "who": "Dana", "when": "2026-12-08", "via": "doc comment", "text": "Can it go out weekly?",
                    "anchor": "unanchored", "question": None, "ids": []},
        "items.3.anchor": "unanchored",
        "items.4": {"n": 5, "who": "Dana", "when": "2026-12-08", "via": "conversation", "text": "Not sure.",
                    "anchor": "unanchored", "question": None, "ids": []},
        "items.6": {"n": 7, "who": "Dana", "when": "2026-12-08", "via": "doc comment", "text": "Yes.",
                    "anchor": "unanchored", "question": None, "ids": []},
    })


@given("B0", write_line_to("a1.json", "not json"), write_line_to("a2.json", '{"who": "Dana"}'),
       write_line_to("a3.json", '[{"who": "Dana", "when": "2026-12-08", "text": "Hi"}]'))
def test_bad_answers_files(case_tmp):
    """@prd T-363.5"""
    tmp = case_tmp
    r_before = (tmp / R).read_bytes()
    for name, reason in (("a1.json", "not JSON"), ("a2.json", "not a list"),
                         ("a3.json", "answer 1 needs who, when, via and text as strings"),
                         ("none.json", "cannot read")):
        assert_refused(run(tmp, f"BRIEF collect R --answers <tmp>/{name}"), 2,
                       f"prd_brief: collect: {tmp}/{name}: {reason}\n")
    assert (tmp / R).read_bytes() == r_before


_Q_JSON = ('[{"who": "Dana", "when": "2026-12-08", "via": "doc comment", "text": "Good.", '
           '"anchor": {"quote": "Last month held 1234 orders."}}, '
           '{"who": "Dana", "when": "2026-12-08", "via": "doc comment", "text": "Fine.", '
           '"anchor": {"quote": "A month with no orders prints nothing."}}, '
           '{"who": "Dana", "when": "2026-12-08", "via": "doc comment", "text": "Hm.", '
           '"anchor": {"quote": "held %LB%F1%RB% orders"}}]')


def _write_q_json(tmp):
    """write <tmp>/q.json as the one line of the case, its %LB% and %RB% tokens replaced."""
    write_text(tmp / "q.json", tok(_Q_JSON))


@given("B0", "L 59: A month with **no** orders prints `nothing`. <!-- ids: FR-007 -->", _write_q_json)
def test_quotes_match_the_page_text(case_tmp):
    """@prd T-363.6"""
    res = run(case_tmp, "BRIEF collect R --answers <tmp>/q.json")
    assert res.exit == 0, res.stdout + res.stderr
    assert res.err == b"", res.stderr
    assert_json_at(one_json(res), {
        "items.0": {"n": 1, "who": "Dana", "when": "2026-12-08", "via": "doc comment", "text": "Good.",
                    "anchor": "claim", "question": None, "ids": ["FR-006"]},
        "items.1": {"n": 2, "who": "Dana", "when": "2026-12-08", "via": "doc comment", "text": "Fine.",
                    "anchor": "claim", "question": None, "ids": ["FR-007"]},
        "items.2": {"n": 3, "who": "Dana", "when": "2026-12-08", "via": "doc comment", "text": "Hm.",
                    "anchor": "unanchored", "question": None, "ids": []},
    })
