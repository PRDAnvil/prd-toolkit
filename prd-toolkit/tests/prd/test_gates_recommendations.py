"""Gates: `prd confirm open --recommendations` and the items that carry them (FR-566).

Cases: docs/prd/prd-toolkit/test-cases/gates.yaml, T-566.1 to T-566.5.
"""
from __future__ import annotations

import json

from gates_support import RA, SetupError, case, given, qwt, replace_line_under, replace_once, write  # noqa: F401

RUN_WAIT = 30  # seconds (testing.md, Waits)
R = "Because."
E002_HEADING = "### E-002 An invoice was written twice"
NOT_AN_OBJECT_OF_TEXT = "must be an object of text: reason, and optionally decision and text"


def write_json(path, value) -> None:
    write(path, json.dumps(value) + "\n")


def open_with(c, name: str):
    return c.run(f"python CONFIRM open PRD --area billing --recommendations <tmp>/{name}", timeout=RUN_WAIT)


def confirm_e002(c) -> None:
    """E-002's Classification line becomes `code bug`, with the Confirmed line inserted after it."""
    replace_line_under(c.PRD / "errors.md", E002_HEADING, "Classification: unclassified",
                       ["Classification: code bug", 'Confirmed: 2026-11-07, "yes"'])


def assert_refused(c, n: int, value, why: str) -> None:
    write_json(c.tmp / f"{n}.json", value)
    r = open_with(c, f"{n}.json")
    assert (r.exit, r.stderr) == (1, f"refused: {why}\n".encode("utf-8")), f"run {n}: {r}"
    assert not c.answers_file.exists(), f"run {n} wrote {c.answers_file}"


def write_ra(c) -> None:
    write_json(c.tmp / "r.json", RA)


def write_summaries(c) -> None:
    write_json(c.tmp / "s.json", {"FR-008": "FR-008 writes one invoice per shipped order."})


def open_ra(c) -> None:
    r = open_with(c, "r.json")
    if r.exit != 0:
        raise SetupError(f"prd_confirm.py open --recommendations exited {r.exit}: {r.err}")


@given("IC0", "GR", write_ra, write_summaries)
def test_open_keeps_the_recommendations(case):  # noqa: F811
    """@prd T-566.1"""
    r = case.run("python CONFIRM open PRD --area billing --summaries <tmp>/s.json --recommendations <tmp>/r.json",
                 timeout=RUN_WAIT)
    assert r.exit == 0, r
    assert r.stdout == f"{case.MAIN}/.prd-confirm-billing.json\n".encode("utf-8")

    doc = json.loads(case.answers_file.read_text(encoding="utf-8"))
    assert list(doc) == ["prd", "area", "commit", "summaries", "recommendations", "answers"]
    assert doc["summaries"] == {"FR-008": "FR-008 writes one invoice per shipped order."}
    assert doc["answers"] == {}
    assert list(doc["recommendations"]) == ["Q-01", "FR-008", "E-002"]
    assert doc["recommendations"] == {
        "Q-01": {"decision": "answer", "text": "The finance lead sets it.", "reason": "Finance owns due days.",
                 "fingerprint": case.FP("Q-01")},
        "FR-008": {"decision": "correct", "text": "Write one invoice per customer and day.",
                   "reason": "Two orders on one day gave two invoices.", "fingerprint": case.FP("FR-008")},
        "E-002": {"decision": None, "text": None, "reason": "The log does not show which run wrote it.",
                  "fingerprint": case.FP("E-002")},
    }


@given("IC0", "GR")
def test_open_refuses_a_malformed_recommendation(case):  # noqa: F811
    """@prd T-566.2"""
    runs = [
        ([], f"recommendations {case.tmp}/1.json must be a JSON object mapping item ID to recommendation"),
        ({"FR-099": {"reason": R}}, "recommendation for FR-099 names no item of billing"),
        ({"Q-01": "Ask finance."}, f"recommendation for Q-01 {NOT_AN_OBJECT_OF_TEXT}"),
        ({"Q-01": {"reason": R, "note": "x"}}, f"recommendation for Q-01 {NOT_AN_OBJECT_OF_TEXT}"),
        ({"Q-01": {"decision": None, "reason": R}}, f"recommendation for Q-01 {NOT_AN_OBJECT_OF_TEXT}"),
        ({"Q-01": {"decision": "answer", "text": "Finance."}}, "recommendation for Q-01 has no reason"),
        ({"Q-01": {"reason": "x" * 601}}, "recommendation for Q-01: the reason is over 600 characters"),
        ({"Q-01": {"text": "Finance.", "reason": R}}, "recommendation for Q-01 has text and no decision"),
        ({"FR-008": {"decision": "confirm", "reason": R}},
         "recommendation for FR-008 is confirm; recommend only what should not be confirmed"),
        ({"E-002": {"decision": "intended", "text": "Keep it.", "reason": R}},
         "recommendation for E-002: intended on a bug takes no text"),
    ]
    for n, (value, why) in enumerate(runs, start=1):
        assert_refused(case, n, value, why)


@given("IC0", "GR")
def test_open_refuses_what_the_form_would_refuse(case):  # noqa: F811
    """@prd T-566.3"""
    runs = [
        ({"Q-01": {"decision": "maybe", "reason": R}}, "recommendation for Q-01: unknown decision 'maybe'"),
        ({"FR-008": {"decision": "intended", "reason": R}},
         "recommendation for FR-008: decision intended is not allowed for a requirement"),
        ({"FR-008": {"decision": "correct", "reason": R}},
         "recommendation for FR-008: correct needs text or an edited AC"),
        ({"Q-01": {"decision": "fix", "reason": R}},
         "recommendation for Q-01: a fix needs its words: what should it do instead?"),
        ({"E-002": {"decision": "bug", "reason": R}}, "recommendation for E-002: bug needs text"),
    ]
    for n, (value, why) in enumerate(runs, start=1):
        assert_refused(case, n, value, why)

    confirm_e002(case)
    assert_refused(case, 6, {"E-002": {"decision": "bug", "reason": R}},
                   "recommendation for E-002: E-002 is confirmed in errors.md; "
                   "change it through /prd-toolkit:prd-error")


@given("IC0", "GR")
def test_open_needs_one_for_each_open_error_and_question(case):  # noqa: F811
    """@prd T-566.4"""
    rest = "give each open error and question one, or a reason with no decision"
    assert_refused(case, 1, {}, f"no recommendation for E-002, Q-01; {rest}")
    assert_refused(case, 2, {"E-002": {"reason": R}}, f"no recommendation for Q-01; {rest}")

    confirm_e002(case)
    write_json(case.tmp / "3.json", {"Q-01": {"text": "  ", "reason": " " + "x" * 600 + " "}})
    r = open_with(case, "3.json")
    assert r.exit == 0, r
    assert r.stdout == f"{case.MAIN}/.prd-confirm-billing.json\n".encode("utf-8")
    assert case.answers_file.is_file()


@given("IC0", "GR", write_ra, open_ra)
def test_items_carry_their_recommendation(case):  # noqa: F811
    """@prd T-566.5"""
    def rec(served, path: str) -> list:
        status, body = served.req("GET", path)
        assert status == 200, (status, body)
        return [[item["id"], item["recommendation"]] for item in body["items"]]

    inbox_items = f"/adoption/billing/items?wt={qwt(case.MAIN)}"
    inbox = case.INBOX()
    a = rec(inbox, inbox_items)
    b = rec(case.FORM("billing"), "/items")
    replace_once(case.PRD / "features" / "billing.md", "the biller shall write one invoice.",
                 "the biller shall write two invoices.")
    c = rec(inbox, inbox_items)

    correct = {"decision": "correct", "text": "Write one invoice per customer and day.",
               "reason": "Two orders on one day gave two invoices."}
    e002 = ["E-002", {"decision": None, "text": None, "reason": "The log does not show which run wrote it."}]
    q01 = ["Q-01", {"decision": "answer", "text": "The finance lead sets it.", "reason": "Finance owns due days."}]
    first = [["FR-008", correct], e002, q01]
    assert [a, b, c] == [first, first, [["FR-008", None], e002, q01]]
