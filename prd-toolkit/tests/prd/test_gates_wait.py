"""Waiting for a gate's answer (features/gates.md FR-539, FR-540; test-cases/gates.yaml)."""
import json
import os
import time

import pytest

from gates_support import case, dead_pid, given, one_json_line, sha1_key, write  # noqa: F401


def _logged(c):
    line = {"at": "9999-01-01T00:00:00Z", "prd": "orders", "worktree": c.MAIN, "gate": "error-class:E-001",
            "choice": "confirm", "reply": "Yes.", "by": "form"}
    write(c.LOG, json.dumps(line) + "\n")


@given("IC0", _logged)
def test_wait_answered(case):
    """@prd T-539.1"""
    r = case.run("python GATES wait PRD error-class:E-001 --timeout 30")
    assert r.exit == 0, r.err
    assert one_json_line(r.stdout) == {"interface": 1, "kind": "gates.outcome", "gate": "error-class:E-001",
                                       "worktree": case.MAIN, "choice": "confirm", "reply": "Yes.", "by": "form",
                                       "at": "9999-01-01T00:00:00Z"}


@given("IC0")
def test_wait_not_pending(case):
    """@prd T-539.2"""
    r = case.run("python GATES wait PRD error-class:E-999 --timeout 30")
    assert r.exit == 1, r.err
    assert one_json_line(r.stdout) == {"interface": 1, "kind": "gates.outcome", "gate": "error-class:E-999",
                                       "worktree": case.MAIN, "choice": None, "reply": None, "by": None, "at": None}


@given("IC0")
def test_wait_timeout(case):
    """@prd T-539.3"""
    r = case.run("python GATES wait PRD error-class:E-001 --timeout 1")
    assert r.exit == 3
    assert r.stdout == b""
    assert r.stderr == b"prd_gates: timed out waiting for error-class:E-001\n"


def _wait_for_marker(c, timeout: float = 30) -> None:
    folder = c.main / ".git" / "prd-gates-waiting"
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if folder.is_dir() and any(folder.iterdir()):
            return
        time.sleep(0.1)
    raise AssertionError(f"no waiting marker under {folder} within {timeout} s")


def _e207_symptom(r) -> bool:
    """T-539.4's symptom: wait exits 1 with the outcome's choice null."""
    if r.exit != 1:
        return False
    try:
        doc = json.loads(r.stdout.decode("utf-8"))
    except ValueError:
        return False
    return isinstance(doc, dict) and "choice" in doc and doc["choice"] is None


@pytest.mark.xfail(strict=True, raises=pytest.xfail.Exception)
@given("IC0")
def test_wait_unreadable_folder(case):
    """@prd T-539.4 known-failing E-207"""
    bg = case.start("python GATES wait PRD error-class:E-001 --timeout 6")
    _wait_for_marker(case)
    aside = case.tmp / "prd.md.aside"
    os.replace(case.PRD / "prd.md", aside)
    time.sleep(3)
    os.replace(aside, case.PRD / "prd.md")
    still_running = bg.running()
    r = bg.wait_end(30)
    if _e207_symptom(r):
        pytest.xfail("E-207: wait exited 1 with choice null once the PRD folder could not be read")
    assert still_running, f"wait had ended before prd.md was moved back: exit {r.exit}, stdout {r.out!r}, stderr {r.err!r}"
    assert r.exit == 3, (r.out, r.err)
    assert r.stdout == b""
    assert r.stderr == b"prd_gates: timed out waiting for error-class:E-001\n"


@given("IC0")
def test_wait_marker_removed(case):
    """@prd T-540.1"""
    r = case.run("python GATES wait PRD error-class:E-999 --timeout 30")
    assert r.exit == 1, r.err
    key = sha1_key(case.MAIN, "error-class:E-999")
    folder = case.main / ".git" / "prd-gates-waiting"
    left = [p.name for p in folder.iterdir() if p.name.startswith(key + "-")] if folder.is_dir() else []
    assert left == []


def _waiting(served) -> bool:
    status, body = served.req("GET", "/gates")
    assert status == 200, body
    cards = [c for c in body["worktrees"][0]["gates"] if c["id"] == "error-class:E-001"]
    assert len(cards) == 1, body
    return cards[0]["waiting"]


@given("IC0")
def test_card_waiting(case):
    """@prd T-540.2"""
    served = case.INBOX()
    key = sha1_key(case.MAIN, "error-class:E-001")
    folder = case.main / ".git" / "prd-gates-waiting"
    l1 = _waiting(served)
    mine = folder / f"{key}-{os.getpid()}"
    write(mine, str(os.getpid()))
    l2 = _waiting(served)
    mine.unlink()
    pid = dead_pid()
    gone = folder / f"{key}-{pid}"
    write(gone, str(pid))
    l3 = _waiting(served)
    assert [l1, l2, l3] == [False, True, False]
    assert not gone.exists()
