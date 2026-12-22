"""The confirm command and its form (features/gates.md FR-553 to FR-560; test-cases/gates.yaml)."""
import json
import re

from gates_support import (SERVE_TIMEOUT, append_lines, case, git, given, nc_text, replace_line,  # noqa: F401
                           replace_line_under, write)

E002_UNCLASSIFIED = ["", "### E-002 An invoice was written twice", "Detected: 2026-11-06, a billing run",
                     "Classification: unclassified", "Touches: FR-008", "Resolution: -", "Recurrence of: -"]
E002_CONFIRMED = ["", "### E-002 An invoice was written twice", "Detected: 2026-11-06, a billing run",
                  "Classification: code bug", 'Confirmed: 2026-11-07, "Yes."', "Touches: FR-008", "Resolution: -",
                  "Recurrence of: -"]


def _refused(r, line: str) -> None:
    assert r.exit == 1, (r.out, r.err)
    assert r.stderr == (line + "\n").encode("utf-8")


def _items_setup(c):
    append_lines(c.PRD / "errors.md", E002_UNCLASSIFIED)
    replace_line_under(c.PRD / "prd.md", "## 13. Open questions", "None.", ["- Q-01 Who sets the due day of FR-008?"])
    write(c.PRD / "contracts" / "config.yaml",
          f'settings:\n  BILLING_DAY:\n    type: int\n    default: "{nc_text()}: which day of the month?]"\n')


@given("IC0", "GB", _items_setup)
def test_items_of_an_area(case):
    """@prd T-553.1"""
    r = case.run("python CONFIRM status PRD --area billing")
    assert r.exit == 0, r.err
    assert r.out.splitlines() == ["0/4", "open FR-008", "open E-002", "open Q-01", "open config.yaml:BILLING_DAY.default"]


@given("IC0", "GB")
def test_items_refused(case):
    """@prd T-553.2"""
    r1 = case.run("python CONFIRM status PRD --area nope")
    assert r1.exit == 2, r1.err
    assert r1.stdout == b""
    assert r1.stderr == b"prd_confirm: area nope is not in adoption.md\n"
    r2 = case.run("python CONFIRM status PRD --area export")
    assert r2.exit == 2, r2.err
    assert r2.stdout == b""
    assert r2.stderr == b"prd_confirm: area export has no item to confirm\n"


def _two_questions(c):
    replace_line_under(c.PRD / "prd.md", "## 13. Open questions", "None.",
                       ["- Q-02 Is FR-008 monthly?", "- What does FR-008 bill?"])


@given("IC0", "GB", _two_questions)
def test_item_id_twice(case):
    """@prd T-553.3"""
    r = case.run("python CONFIRM status PRD --area billing")
    assert r.exit == 2, r.err
    assert r.stderr == "prd_confirm: item ID Q-02 appears twice in prd.md §13\n".encode("utf-8")


@given("IC0", "GB1")
def test_status(case):
    """@prd T-554.1"""
    r1 = case.run("python CONFIRM status PRD --area billing")
    assert r1.exit == 0, r1.err
    assert r1.stdout == b"0/1\nopen FR-008\n"
    case.run("python CONFIRM answer PRD billing FR-008 --decision confirm --reply Right.")
    r3 = case.run("python CONFIRM status PRD --area billing")
    assert r3.exit == 0, r3.err
    assert r3.stdout == b"1/1\n"


def _summaries(c):
    write(c.tmp / "s.json", json.dumps({"FR-008": "FR-008 writes one invoice per shipped order."}) + "\n")


@given("IC0", "GB", _summaries)
def test_open(case):
    """@prd T-555.1"""
    r = case.run("python CONFIRM open PRD --area billing --summaries <tmp>/s.json")
    assert r.exit == 0, r.err
    assert r.stdout == f"{case.MAIN}/.prd-confirm-billing.json\n".encode("utf-8")
    got = json.loads((case.main / ".prd-confirm-billing.json").read_text(encoding="utf-8"))
    assert got == {"prd": "orders", "area": "billing", "commit": case.head(),
                   "summaries": {"FR-008": "FR-008 writes one invoice per shipped order."}, "answers": {}}
    exclude = (case.main / ".git" / "info" / "exclude").read_text(encoding="utf-8").splitlines()
    assert exclude.count("/.prd-confirm-*.json") == 1, exclude


@given("IC0", "GB1")
def test_open_exists(case):
    """@prd T-555.2"""
    before = case.answers_file.read_bytes()
    r = case.run("python CONFIRM open PRD --area billing")
    assert r.stdout == b""
    _refused(r, "refused: .prd-confirm-billing.json exists; answer, run status, or move it aside")
    assert case.answers_file.read_bytes() == before


@given("IC0", "GB")
def test_open_summary_refusals(case):
    """@prd T-555.3"""
    for name, doc, line in (
        ("a", {"FR-008": "It bills."}, "refused: summary for FR-008 does not mention FR-008"),
        ("b", {"FR-099": "FR-099 is not here."}, "refused: summary for FR-099 names no item of billing"),
        ("c", {"FR-008": 5}, "refused: summary for FR-008 must be text"),
        ("d", {"FR-008": "FR-008 " + "x" * 400}, "refused: summary for FR-008 is over 400 characters"),
    ):
        write(case.tmp / f"{name}.json", json.dumps(doc) + "\n")
        _refused(case.run(f"python CONFIRM open PRD --area billing --summaries <tmp>/{name}.json"), line)
    assert not case.answers_file.exists()


def _done_file(c):
    write(c.answers_file, json.dumps({"summaries": {"FR-008": "FR-008 bills."}, "done": True, "answers": {}}) + "\n")


@given("IC0", "GB", _done_file)
def test_answer_item(case):
    """@prd T-556.1"""
    r = case.run("python CONFIRM answer PRD billing FR-008 --decision correct --reply ' Bills weekly. ' "
                 "--correction '  It bills weekly.  '", cwd=case.main)
    assert r.exit == 0, (r.out, r.err)
    assert r.stdout == b"answered FR-008\n"
    got = json.loads(case.answers_file.read_text(encoding="utf-8"))
    assert isinstance(got, dict), got
    assert got.get("summaries") == {"FR-008": "FR-008 bills."}, got  # summaries as before
    assert "done" not in got, got
    assert got.get("prd") == "orders", got
    assert got.get("area") == "billing", got
    assert got.get("commit") == case.head(), got  # the HEAD commit
    answers = got.get("answers")
    assert isinstance(answers, dict) and isinstance(answers.get("FR-008"), dict), got
    answer = answers["FR-008"]
    assert answer.get("decision") == "correct", answer
    assert answer.get("text") == "It bills weekly.", answer
    assert answer.get("reply") == " Bills weekly. ", answer
    assert answer.get("where") == "src/billing/bill.py:3", answer
    for key in ("fingerprint", "served", "at"):
        assert key in answer, (key, answer)  # other keys of answers.FR-008 are not asserted


@given("IC0", "GB1")
def test_answer_refusals(case):
    """@prd T-556.2"""
    before = case.answers_file.read_bytes()
    _refused(case.run("python CONFIRM answer PRD billing FR-008 --decision confirm '--reply=  '"),
             "refused: the reply is empty")
    _refused(case.run("python CONFIRM answer PRD billing FR-008 --decision correct --reply x '--correction= '"),
             "refused: --correction is empty")
    _refused(case.run("python CONFIRM answer PRD billing FR-099 --decision confirm --reply x"),
             "refused: unknown item 'FR-099'")
    _refused(case.run("python CONFIRM answer PRD billing FR-008 --decision maybe --reply x"),
             "refused: unknown decision 'maybe'")
    _refused(case.run("python CONFIRM answer PRD billing FR-008 --decision intended --reply x"),
             "refused: decision intended is not allowed for a requirement")
    assert case.answers_file.read_bytes() == before


@given("IC0", "GB1")
def test_done(case):
    """@prd T-557.1"""
    case.run("python CONFIRM answer PRD billing FR-008 --decision confirm --reply Right.")
    r = case.run("python CONFIRM done PRD billing")
    assert r.exit == 0, r.err
    assert r.stdout == b"done billing\n"
    got = json.loads(case.answers_file.read_text(encoding="utf-8"))
    assert got.get("done") is True and "FR-008" in got.get("answers", {}), got


@given("IC0", "GB1")
def test_done_refused(case):
    """@prd T-557.2"""
    before = case.answers_file.read_bytes()
    r = case.run("python CONFIRM done PRD billing")
    assert r.stdout == b""
    _refused(r, "refused: 1 item(s) still open: FR-008")
    assert case.answers_file.read_bytes() == before


@given("IC0", "GB1")
def test_answer_after_done(case):
    """@prd T-557.3"""
    case.run("python CONFIRM answer PRD billing FR-008 --decision confirm --reply Right.")
    case.run("python CONFIRM done PRD billing")
    case.run("python CONFIRM answer PRD billing FR-008 --decision ask --reply 'Sam decides.'")
    r = case.run("python GATES list PRD")
    assert r.exit == 0, r.err
    assert "adoption:billing Adopt area billing" in r.out.splitlines(), r.out
    assert "done" not in json.loads(case.answers_file.read_text(encoding="utf-8"))


@given("IC0", "GB1")
def test_fingerprint_changed(case):
    """@prd T-558.1"""
    case.run("python CONFIRM answer PRD billing FR-008 --decision confirm --reply Right.")
    replace_line(case.PRD / "features" / "billing.md",
                 "- AC-008.1 When an order ships, the biller shall write one invoice.",
                 ["- AC-008.1 When an order ships, the biller shall write two invoices."])
    r = case.run("python CONFIRM status PRD --area billing")
    assert r.exit == 0, r.err
    assert r.stdout == b"0/1\nopen FR-008\n"


@given("IC0", "GB", lambda c: append_lines(c.PRD / "errors.md", E002_CONFIRMED))
def test_confirmed_bug_answered(case):
    """@prd T-558.2"""
    r = case.run("python CONFIRM status PRD --area billing")
    assert r.exit == 0, r.err
    assert r.stdout == b"1/2\nopen FR-008\n"


@given("IC0", "GB1")
def test_form_idle(case):
    """@prd T-559.1"""
    r = case.run("python CONFIRM serve PRD --area billing --no-open --idle-minutes 0.05", timeout=SERVE_TIMEOUT)
    assert r.exit == 3, r.err
    first = r.out.splitlines()[0] if r.out else ""
    assert re.fullmatch(r"url=http://127\.0\.0\.1:\d+/\?token=[0-9a-f]{64}", first), r.out
    assert r.stderr == (b"prd_confirm: stopped after 0.05 minutes with no page open; 0 of 1 answered, kept in "
                        b".prd-confirm-billing.json; serve again to go on\n")
    exclude = (case.main / ".git" / "info" / "exclude").read_text(encoding="utf-8").splitlines()
    assert "/.prd-confirm-*.json" in exclude, exclude


@given("IC0", "GB1")
def test_form_routes(case):
    """@prd T-559.2"""
    served = case.FORM("billing")
    got = [
        list(served.req("POST", "/answer", {"id": "FR-008", "decision": "confirm", "acs": {"AC-008.1": "x"}})),
        list(served.req("POST", "/answer", {"id": "FR-008", "decision": "correct"})),
        list(served.req("POST", "/answer", {"id": "FR-008", "decision": "correct", "acs": {"AC-009.1": "x"}})),
        list(served.req("POST", "/answer", {"id": "FR-008", "decision": "correct",
                                            "acs": {"AC-008.1": "the biller shall write two invoices."}})),
        list(served.req("POST", "/undo", {"id": "FR-008"})),
    ]
    status, items = served.req("GET", "/items")
    got.append(items.get("open") if isinstance(items, dict) else items)
    assert got == [
        [400, {"error": "acs is allowed only with correct"}],
        [400, {"error": "correct needs text or an edited AC"}],
        [400, {"error": "AC-009.1 is not an AC of FR-008"}],
        [200, {"open": []}],
        [200, {"open": ["FR-008"]}],
        ["FR-008"],
    ]


@given("IC0", "GB1")
def test_form_done_stops(case):
    """@prd T-559.3"""
    served = case.FORM("billing", run_instead=True)
    d1 = list(served.req("POST", "/done", {}))
    served.req("POST", "/answer", {"id": "FR-008", "decision": "confirm"})
    d2 = list(served.req("POST", "/done", {}))
    served.thread.join(30)
    assert not served.thread.is_alive(), "prdlint.confirm.run did not return within 30 s"
    assert [d1, d2, served.result[0] if served.result else None] == [[409, {"open": ["FR-008"]}],
                                                                      [200, {"open": []}], 0]
    assert json.loads(case.answers_file.read_text(encoding="utf-8")).get("done") is True


def test_confirm_errors(case):
    """@prd T-560.1"""
    (case.tmp / "nowhere").mkdir()
    r1 = case.run("python CONFIRM", cwd=case.tmp)
    assert r1.exit == 2
    assert r1.stdout == b""
    assert r1.err.splitlines()[0].startswith("usage: prd_confirm.py"), r1.err
    r2 = case.run("python CONFIRM status <tmp>/nowhere --area x", cwd=case.tmp)
    assert r2.exit == 2
    assert r2.stdout == b""
    lines = r2.err.splitlines()
    assert len(lines) == 1 and lines[0].startswith("prd_confirm: "), r2.err


@given("IC0", "GB", lambda c: write(c.answers_file, "not json"))
def test_answers_not_json(case):
    """@prd T-560.2"""
    r = case.run("python CONFIRM status PRD --area billing")
    assert r.exit == 2, r.err
    assert r.stdout == b""
    assert r.stderr == (f"prd_confirm: answers file {case.MAIN}/.prd-confirm-billing.json is not valid JSON; "
                        f"move it aside to start over\n").encode("utf-8")
