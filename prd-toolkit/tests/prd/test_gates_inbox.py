"""The decision inbox's routes (features/gates.md FR-546 to FR-552; test-cases/gates.yaml)."""
import json
import socket
import threading

import pytest

from gates_support import (DRY, Q1, TEMPLATES, assemble, case, given, qwt, write)  # noqa: F401

SIGNOFF_Q = "Sample Owner walks the steps of T-001.9 and reports the result: pass or fail."
CSP = ("default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'; "
       "base-uri 'none'; form-action 'none'")


@given("IC0", "NR3")
def test_deploy_step_once(case):
    """@prd T-546.1"""
    served = case.INBOX()
    status, body = served.req("GET", "/gates")
    assert status == 200, body
    got = [{"path": g["path"], "ids": [c["id"] for c in g["gates"]]} for g in body["worktrees"]]
    assert got == [{"path": case.MAIN, "ids": ["error-class:E-001", "deploy-step:20261111T090000Z-all:2"]},
                   {"path": case.WT, "ids": []}]


def _three_lines(c):
    lines = []
    for at, prd, gate in (("2020-01-01T00:00:00Z", "orders", "g1"), ("9999-01-01T00:00:00Z", "orders", "g2"),
                          ("9999-01-01T00:00:00Z", "other", "g3")):
        lines.append(json.dumps({"at": at, "prd": prd, "worktree": c.MAIN, "gate": gate, "choice": "confirm",
                                 "reply": "x", "by": "cli"}))
    write(c.LOG, "".join(line + "\n" for line in lines))


@given("IC0", _three_lines)
def test_answers_since_start(case):
    """@prd T-546.2"""
    served = case.INBOX()
    status, body = served.req("GET", "/gates")
    assert status == 200, body
    assert [a["gate"] for a in body["answers"]] == ["g2"]


@given("IC0", "GV")
def test_approval_card(case):
    """@prd T-547.1"""
    served = case.INBOX()
    status, body = served.req("GET", "/gates")
    assert status == 200, body
    card = body["worktrees"][0]["gates"][0]  # C: the first card of the first group
    expected_card_at = {"id": "approval:main", "restate": "Refuse an empty import file.", "touches": ["FR-001"],
                        "bump": {"level": "minor", "decided": []}, "impact": {"lines": []},
                        "dry_run": {"record": "dry run T-001.1, 0 open questions"}, "diff_truncated": False,
                        "version": {"from": "1.0.0", "to": "1.0.0"}, "waiting": False}
    missing = [key for key in expected_card_at if key not in card]
    assert not missing, (missing, sorted(card))
    # card_at: the keys of C the case lists, no other key, and diff never.
    card_at = {key: card[key] for key in expected_card_at}
    line = ("+| 1.0.0 | 2026-11-01 | Initial release; pending | FR-001, FR-002, FR-003, FR-004, FR-005, FR-006, "
            "FR-007 |")
    diff = card.get("diff")
    diff_holds_line = isinstance(diff, str) and line in diff.splitlines()
    assert {"card_at": card_at, "diff_holds_line": diff_holds_line} == {
        "card_at": expected_card_at, "diff_holds_line": True}


@given("IC0", "NR3", "NA1", "GS")
def test_card_keys_by_kind(case):
    """@prd T-547.2"""
    served = case.INBOX()
    status, body = served.req("GET", "/gates")
    assert status == 200, body
    got = {}
    for card in body["worktrees"][0]["gates"]:
        if card["id"].startswith("error-class:"):
            continue
        keys = list(card)
        after = keys[keys.index("url") + 1:]
        got[card["id"]] = {k: card[k] for k in after if k != "waiting"}
    assert got == {
        "deploy-step:20261111T090000Z-all:2": {"run": "20261111T090000Z-all", "step": 2, "env": "production",
                                               "actor": "human",
                                               "do": 'read the staging result and reply "deploy production"',
                                               "check": 'the reply says "deploy production"'},
        "adoption:billing": {"area": "billing"},
        "signoff:T-001.9": {"tid": "T-001.9", "owner": "Sample Owner", "input": {},
                            "expect": {"output": {}, "effects": [], "errors": [], "leaks": "none"}},
    }


@given("IC0", "GS")
def test_answer_in_inbox(case):
    """@prd T-548.1"""
    served = case.INBOX()
    s1, b1 = served.req("POST", "/answer", {"worktree": case.MAIN, "gate": "error-class:E-001", "question": Q1,
                                            "choice": "correct", "class": "spec gap", "words": "  It is a gap.  "})
    s2, b2 = served.req("POST", "/answer", {"worktree": case.MAIN, "gate": "signoff:T-001.9", "question": SIGNOFF_Q,
                                            "result": "pass", "words": ""})
    statuses = [s1, b1.get("gate") if isinstance(b1, dict) else b1,
                b1.get("result", {}).get("exit") if isinstance(b1, dict) else None, s2]
    log = [{"reply": json.loads(line)["reply"], "by": json.loads(line)["by"]} for line in case.log_lines()]
    assert {"statuses": statuses, "log": log} == {
        "statuses": [200, "error-class:E-001", 0, 200],
        "log": [{"reply": "Correct it to spec gap: It is a gap. (form)", "by": "form"},
                {"reply": "Pass (form)", "by": "form"}],
    }, (b1, b2)


@given("IC0")
def test_answer_button_refusals(case):
    """@prd T-548.2"""
    errors = (case.PRD / "errors.md").read_bytes()
    served = case.INBOX()
    base = {"worktree": case.MAIN, "gate": "error-class:E-001", "question": Q1}
    got = [list(served.req("POST", "/answer", dict(base, **extra))) for extra in (
        {"choice": "correct", "words": "", "class": "spec gap"},
        {"choice": "correct", "words": "why"},
        {"choice": "correct", "words": "why", "class": "unclassified"},
        {"choice": "approve", "words": ""},
    )]
    assert got == [
        [400, {"error": "refused: Correct it to … needs your words"}],
        [400, {"error": "refused: Correct it to… needs a class"}],
        [400, {"error": "refused: class must be one of code bug, spec gap, invalid requirement, environment, "
                        "standard, not a defect; got 'unclassified'"}],
        [400, {"error": "refused: a error-class gate has no button 'approve'"}],
    ]
    assert (case.PRD / "errors.md").read_bytes() == errors
    assert not case.LOG.exists()


@given("IC0")
def test_answer_gate_changed(case):
    """@prd T-548.3"""
    served = case.INBOX()
    got = list(served.req("POST", "/answer", {"worktree": case.MAIN, "gate": "error-class:E-001",
                                              "question": "An older question", "choice": "confirm", "words": ""}))
    assert got == [409, {"error": "refused: the gate changed; list again"}]
    assert not case.LOG.exists()


@given("IC0", "NA1")
def test_request_checks(case):
    """@prd T-549.1"""
    errors = (case.PRD / "errors.md").read_bytes()
    served = case.INBOX()
    status, listing = served.req("GET", "/gates")
    assert status == 200, listing
    adoption = [c for g in listing["worktrees"] if g.get("path") == case.MAIN for c in g["gates"]
                if c["id"] == "adoption:billing"]
    assert len(adoption) == 1, listing
    adoption_q = adoption[0]["question"]  # its gate's question
    elsewhere = f"{case.tmp}/elsewhere"  # <tmp> unresolved, a path that does not exist
    assert not (case.tmp / "elsewhere").exists()
    base = {"worktree": case.MAIN, "gate": "error-class:E-001", "question": Q1, "choice": "confirm", "words": ""}

    def without(key):
        body = dict(base)
        del body[key]
        return body

    bodies = [without("worktree"), dict(base, worktree=elsewhere), without("gate"), without("question"),
              dict(base, words=5), without("choice"), dict(base, gate="adoption:billing", question=adoption_q),
              dict(base, words="a\u0000b")]
    got = [list(served.req("POST", "/answer", body)) for body in bodies]
    assert got == [
        [400, {"error": "name the worktree by its absolute path"}],
        [404, {"error": f"{elsewhere} is not a worktree of this repository holding docs/prd/orders"}],
        [400, {"error": "name the gate"}],
        [400, {"error": "send the question the page showed; the inbox never answers without it"}],
        [400, {"error": "words and class must be text"}],
        [400, {"error": "send the button: choice"}],
        [400, {"error": "an adoption gate is answered item by item, then Done, through /adoption/<area>/"}],
        [400, {"error": "refused: --reply holds a NUL character"}],
    ]
    assert (case.PRD / "errors.md").read_bytes() == errors
    assert not case.LOG.exists()


@given("IC0", "GB1")
def test_adoption_routes(case):
    """@prd T-550.1"""
    served = case.INBOX()
    wt = qwt(case.MAIN)
    i_status, i_body = served.req("GET", f"/adoption/billing/items?wt={wt}")
    a = list(served.req("POST", f"/adoption/billing/answer?wt={wt}", {"id": "FR-008", "decision": "confirm"}))
    u = list(served.req("POST", f"/adoption/billing/undo?wt={wt}", {"id": "FR-008"}))
    got = [i_status, list(i_body), [item["id"] for item in i_body["items"]], i_body["open"], a, u]
    assert got == [200, ["area", "items", "answers", "open", "changed"], ["FR-008"], ["FR-008"],
                   [200, {"open": []}], [200, {"open": ["FR-008"]}]]


def _adoption_question(served) -> str:
    status, body = served.req("GET", "/gates")
    assert status == 200, body
    return next(c["question"] for g in body["worktrees"] for c in g["gates"] if c["id"] == "adoption:billing")


@given("IC0", "GB1")
def test_adoption_done(case):
    """@prd T-550.2"""
    served = case.INBOX()
    wt = qwt(case.MAIN)
    q = _adoption_question(served)
    d1 = list(served.req("POST", f"/adoption/billing/done?wt={wt}", {"question": q}))
    d2 = list(served.req("POST", f"/adoption/billing/done?wt={wt}", {}))
    served.req("POST", f"/adoption/billing/answer?wt={wt}", {"id": "FR-008", "decision": "confirm"})
    q2 = _adoption_question(served)
    d3 = list(served.req("POST", f"/adoption/billing/done?wt={wt}", {"question": q}))
    d4 = list(served.req("POST", f"/adoption/billing/done?wt={wt}", {"question": q2}))
    assert [d1, d2, d3, d4] == [
        [409, {"open": ["FR-008"]}],
        [400, {"error": "send the question the page showed; the inbox never answers without it"}],
        [409, {"open": [], "error": "refused: the gate changed; list again"}],
        [200, {"open": []}],
    ]
    lines = case.log_lines()
    assert len(lines) == 1, lines
    one = json.loads(lines[0])
    assert (one["gate"], one["choice"], one["reply"], one["by"]) == ("adoption:billing", "done", "Done (form)", "form")
    assert json.loads(case.answers_file.read_text(encoding="utf-8")).get("done") is True


@given("IC0", "GB1")
def test_adoption_route_refusals(case):
    """@prd T-550.3"""
    served = case.INBOX()
    wt = qwt(case.MAIN)
    got = [list(served.req("GET", "/adoption/billing/items")),
           list(served.req("GET", f"/adoption/nope/items?wt={wt}")),
           list(served.req("GET", f"/adoption/export/items?wt={wt}")),
           list(served.req("POST", f"/adoption/billing/items?wt={wt}", {})),
           list(served.req("GET", f"/adoption/billing/answer?wt={wt}"))]
    assert got == [
        [400, {"error": "name the worktree: ?wt=<absolute path>"}],
        [404, {"error": "area nope is not in adoption.md"}],
        [404, {"error": f"area export has no answers file in {case.MAIN}"}],
        [404, {"error": "no such request"}],
        [404, {"error": "no such request"}],
    ]


@given("IC0")
def test_token(case):
    """@prd T-551.1"""
    errors = (case.PRD / "errors.md").read_bytes()
    served = case.INBOX()
    # a valid confirm body: T-549.1's base body (test-cases/gates.yaml, conventions)
    confirm = {"worktree": case.MAIN, "gate": "error-class:E-001", "question": Q1, "choice": "confirm", "words": ""}
    r1 = list(served.req("GET", "/gates", token=False))  # no token
    r2 = list(served.req("GET", "/gates?token=wrong", token=False))  # a wrong token in the query
    r3_status, _ = served.req("GET", "/gates", token=True)  # the header X-Prd-Token <token>: status only
    r4 = list(served.req("GET", "/", token=True))  # the header on /, no query
    r5 = list(served.req("POST", "/answer", confirm, token=False))  # no token, a valid confirm body
    forbidden = [403, {"error": "missing or wrong token"}]
    got = [r1, r2, f"status {r3_status}", r4, r5]
    assert got == [forbidden, forbidden, "status 200", forbidden, forbidden]
    assert (case.PRD / "errors.md").read_bytes() == errors
    assert not case.LOG.exists()


@given("IC0")
def test_ping_and_unknown(case):
    """@prd T-551.2"""
    served = case.INBOX()
    got = [list(served.req("GET", "/ping")), list(served.req("GET", "/nothing"))]
    assert got == [[200, {"ok": True}], [404, {"error": "no such request"}]]


def _by_hand(port: int, data: bytes, shut_write: bool = False):
    """One request written by hand on a socket, its answer read to the end of the connection (T-551.3).

    The bytes are sent from a thread, so the answer is read while they are sent; a reset while sending them is
    ignored, and a reset while reading the answer fails the test. Returns (status, parsed JSON body)."""
    sock = socket.create_connection(("127.0.0.1", port), timeout=30)

    def send():
        try:
            sock.sendall(data)
            if shut_write:
                sock.shutdown(socket.SHUT_WR)
        except OSError:
            pass  # a reset while sending is ignored

    sender = threading.Thread(target=send, daemon=True)
    sender.start()
    answer = b""
    try:
        while True:
            try:
                chunk = sock.recv(65536)
            except ConnectionResetError as exc:
                pytest.fail(f"the connection was reset while reading the answer, after {answer!r}: {exc!r}")
            if not chunk:
                break
            answer += chunk
    finally:
        sender.join(30)
        sock.close()
    head, sep, body = answer.partition(b"\r\n\r\n")
    assert sep, f"no complete answer head: {answer!r}"
    status_line = head.decode("iso-8859-1").split("\r\n")[0]
    status = int(status_line.split()[1])
    try:
        return status, json.loads(body.decode("utf-8"))
    except ValueError:
        return status, body.decode("utf-8", "replace")


@given("IC0")
def test_post_bodies(case):
    """@prd T-551.3"""
    served = case.INBOX()

    def head(length=None):
        lines = ["POST /answer HTTP/1.1", "Host: 127.0.0.1", f"X-Prd-Token: {served.token}",
                 "Content-Type: application/json", "Connection: close"]
        if length is not None:
            lines.append(f"Content-Length: {length}")
        return ("\r\n".join(lines) + "\r\n\r\n").encode("ascii")

    big = 1048577
    got = [list(_by_hand(served.port, head())),
           list(_by_hand(served.port, head(big) + b"x" * big)),
           list(_by_hand(served.port, head(10) + b"{}", shut_write=True)),
           list(_by_hand(served.port, head(4) + b"nope")),
           list(_by_hand(served.port, head(2) + b"[]"))]
    assert got == [
        [400, {"error": "a POST needs a Content-Length"}],
        [413, {"error": "request body is over 1 MB"}],
        [400, {"error": "body is shorter than its Content-Length"}],
        [400, {"error": "body is not JSON"}],
        [400, {"error": "body must be a JSON object"}],
    ]


@given("IC0")
def test_headers(case):
    """@prd T-551.4"""
    served = case.INBOX()
    got = []
    for path, token in (("/gates", True), (f"/?token={served.token}", False)):
        status, headers, raw = served.http("GET", path, token=token)
        got.append([headers.get("content-type"), headers.get("cache-control"),
                    headers.get("content-length") == str(len(raw))])
    assert got == [["application/json; charset=utf-8", "no-store", True],
                   ["text/html; charset=utf-8", "no-store", True]]


@given("IC0")
def test_served_page(case):
    """@prd T-552.1"""
    served = case.INBOX()
    status, headers, raw = served.http("GET", f"/?token={served.token}", token=False)
    body = raw.decode("utf-8")
    expected = assemble(TEMPLATES / "gates" / "inbox.html", TEMPLATES / "confirm")
    external = any(s in body for s in ("<script src", "<link", "@import", "url("))
    assert [status, headers.get("content-security-policy"), body == expected, external] == [200, CSP, True, False]


@given("IC0", "GB1")
def test_form_page(case):
    """@prd T-552.2"""
    served = case.FORM("billing")
    status, headers, raw = served.http("GET", f"/?token={served.token}", token=False)
    expected = assemble(TEMPLATES / "confirm" / "form.html", TEMPLATES / "confirm")
    assert [status, raw.decode("utf-8") == expected] == [200, True]
