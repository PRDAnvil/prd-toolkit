"""Starting, stopping and standing by for the decision inbox (features/gates.md FR-541 to FR-545)."""
import json
import os
import re
import signal
import socket
import subprocess
import sys
import time

from gates_support import (SERVE_TIMEOUT, case, dead_pid, free_port, given, load_vendored, one_json_line,  # noqa: F401
                           subprocess_env, write)

URL = r"url=http://127\.0\.0\.1:\d+/\?token=[A-Za-z0-9_-]{32}"


def _first_line(r) -> str:
    lines = r.out.splitlines()
    assert lines, f"stdout is empty; stderr {r.err!r}"
    return lines[0]


@given("IC0")
def test_serve_url(case):
    """@prd T-541.1"""
    r1 = case.run("python GATES serve PRD --no-open --idle-minutes 0.05", timeout=SERVE_TIMEOUT)
    assert r1.exit == 3, r1.err
    assert re.fullmatch(URL, _first_line(r1)), r1.out
    assert not case.LOCK.exists()
    r2 = case.run("python GATES serve PRD --no-open --idle-minutes 0.05 --gate error-class:E-001",
                  timeout=SERVE_TIMEOUT)
    assert r2.exit == 3, r2.err
    assert re.fullmatch(URL + "#gate=error-class:E-001", _first_line(r2)), r2.out
    assert not case.LOCK.exists()


@given("IC0")
def test_lock_file(case):
    """@prd T-541.2"""
    served = case.INBOX()
    record = json.loads(case.LOCK.read_text(encoding="utf-8"))
    mode = oct(os.stat(case.LOCK).st_mode & 0o777)
    served.stop()
    got = {"keys": list(record), "port": record.get("port") == served.server.server_address[1],
           "token": record.get("token") == served.token, "prd": record.get("prd"), "mode": mode,
           "after": case.LOCK.exists()}
    assert got == {"keys": ["pid", "port", "token", "started", "prd"], "port": True, "token": True,
                   "prd": "orders", "mode": "0o600", "after": False}


@given("IC0")
def test_serve_json(case):
    """@prd T-541.3"""
    r = case.run("python GATES --json serve PRD --no-open", timeout=SERVE_TIMEOUT)
    assert r.exit == 2, r.err
    assert r.stderr == b"prd_gates: serve prints no JSON document\n"
    assert one_json_line(r.stdout) == {"interface": 1, "kind": "gates", "error": "serve prints no JSON document"}
    assert not case.LOCK.exists()


@given("IC0")
def test_idle_stop(case):
    """@prd T-542.1"""
    r = case.run("python GATES serve PRD --no-open --idle-minutes 0.05", timeout=30)  # testing.md, Waits
    assert r.exit == 3, r.err
    assert not case.LOCK.exists()


@given("IC0")
def test_sigterm_stop(case):
    """@prd T-542.2"""
    bg = case.start("python GATES serve PRD --no-open")
    bg.wait_line("stdout", lambda line: line.startswith("url="), 30, "starting url=")
    bg.proc.send_signal(signal.SIGTERM)
    r = bg.wait_end(30)
    assert r.exit == 3, r.err
    assert not case.LOCK.exists()


@given("IC0")
def test_one_live_inbox(case):
    """@prd T-543.1"""
    served = case.INBOX()
    lock = case.LOCK.read_bytes()
    r = case.run("python GATES serve PRD --no-open", timeout=60)
    assert r.exit == 1, r.err
    assert r.stdout == b""
    assert r.stderr == (f"prd_gates: an inbox is already serving at "
                        f"http://127.0.0.1:{served.port}/?token={served.token}\n").encode("utf-8")
    assert case.LOCK.read_bytes() == lock


def _stale_lock(c):
    write(c.LOCK, json.dumps({"pid": dead_pid(), "port": 9, "token": "old", "started": "2026-01-01T00:00:00Z",
                              "prd": "orders"}))


@given("IC0", _stale_lock)
def test_stale_lock(case):
    """@prd T-543.2"""
    r = case.run("python GATES serve PRD --no-open --idle-minutes 0.05", timeout=SERVE_TIMEOUT)
    assert r.exit == 3, r.err
    assert re.fullmatch(URL, _first_line(r)), r.out
    assert not case.LOCK.exists()


@given("IC0")
def test_gate_not_pending(case):
    """@prd T-544.1"""
    r = case.run("python GATES serve PRD --no-open --gate error-class:E-999", timeout=30)
    assert r.exit == 1, r.err
    assert r.stdout == b""
    assert r.stderr == b"prd_gates: error-class:E-999 is not pending\n"
    assert not case.LOCK.exists()


@given("IC0")
def test_standby_idles(case):
    """@prd T-544.2"""
    served = case.INBOX()
    r = case.run("python GATES serve PRD --no-open --gate error-class:E-001 --idle-minutes 0.05", timeout=30)
    assert r.exit == 3, r.err
    assert r.stdout == b""
    first = r.err.splitlines()[0] if r.err else ""
    assert first.startswith(f"prd_gates: an inbox is already serving at "
                            f"http://127.0.0.1:{served.port}/?token={served.token}"), r.err


def _already(served) -> str:
    return f"prd_gates: an inbox is already serving at http://127.0.0.1:{served.port}/?token={served.token}"


ANSWER = "python GATES answer PRD error-class:E-001 --reply Yes."
NOT_PENDING = "prd_gates: error-class:E-001 is not pending"


def _answer(case) -> float:
    """Run ANSWER in <tmp>/main, which must exit 0; return the monotonic clock read just before the run's process
    starts (testing.md, the gates paragraph: the start a relation of T-544.4 or T-544.5 counts from)."""
    started_at = time.monotonic()
    answer = case.run(ANSWER, cwd=case.main, timeout=30)
    assert answer.exit == 0, f"{ANSWER!r} exited {answer.exit}, not 0; stdout {answer.out!r}, stderr {answer.err!r}"
    return started_at


@given("IC0")
def test_standby_takes_over(case):
    """@prd T-544.3"""
    served = case.INBOX()
    port, token = served.port, served.token
    bg = case.start("python GATES serve PRD --no-open --gate error-class:E-001 --idle-minutes 0.2")
    bg.wait_line("stderr", lambda line: line.startswith(_already(served)), 30, "already serving")
    served.stop()
    first = bg.wait_line("stdout", lambda line: line.startswith("url="), 30, "url= after the takeover")
    conn_status, conn_body = served.req("GET", "/ping", token=token)
    r = bg.wait_end(60)
    assert r.exit == 3, r.err
    assert r.out.splitlines()[0] == f"url=http://127.0.0.1:{port}/?token={token}#gate=error-class:E-001", first
    assert [conn_status, conn_body] == [200, {"ok": True}]
    assert not case.LOCK.exists()


@given("IC0")
def test_standby_gate_answered(case):
    """@prd T-544.4"""
    served = case.INBOX()
    bg = case.start("python GATES serve PRD --no-open --gate error-class:E-001")
    bg.wait_line("stderr", lambda line: line.startswith(_already(served)), 30, "already serving")
    answer_started_at = _answer(case)
    r = bg.wait_end(30)
    assert r.exit == 1, r.err
    assert r.err.splitlines()[-1] == NOT_PENDING, r.err
    # relations: the standby ends at least 5 seconds after the answer's run starts
    assert bg.ended_at - answer_started_at >= 5, bg.ended_at - answer_started_at


@given("IC0")
def test_standby_unreadable_folder(case):
    """@prd T-544.5"""
    served = case.INBOX()
    bg = case.start("python GATES serve PRD --no-open --gate error-class:E-001")
    bg.wait_line("stderr", lambda line: line.startswith(_already(served)), 30, "already serving")
    prd_md, aside = case.PRD / "prd.md", case.tmp / "prd.md.aside"
    assert prd_md.is_file(), f"cannot move {prd_md} aside: it is missing"
    os.replace(prd_md, aside)
    time.sleep(8)
    assert aside.is_file(), f"cannot move {aside} back: it is missing"
    os.replace(aside, prd_md)
    still_running = bg.running()
    answer_started_at = _answer(case)
    r = bg.wait_end(30)
    # relations: the standby was still running just after the test moved prd.md back
    assert still_running, "the standby had ended before prd.md was moved back"
    assert r.exit == 1, r.err
    assert r.err.splitlines()[-1] == NOT_PENDING, r.err
    # relations: the standby ends at least 5 seconds after the answer's run starts
    assert bg.ended_at - answer_started_at >= 5, bg.ended_at - answer_started_at


@given("IC0")
def test_port_in_use(case):
    """@prd T-545.1"""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        s.listen(1)
        n = s.getsockname()[1]
        r = case.run(f"python GATES serve PRD --no-open --port {n}", timeout=60)
    assert r.exit == 2, r.err
    assert r.stdout == b""
    assert r.stderr == f"prd_gates: port {n} is in use\n".encode("utf-8")
    assert not case.LOCK.exists()


def _vendored_no_panel(c):
    dest = load_vendored(c.tmp / "vendored")
    (dest / "confirm" / "panel.html").unlink()


@given("IC0", _vendored_no_panel)
def test_include_missing(case):
    """@prd T-545.2"""
    r = case.run("python <tmp>/vendored/.prd-toolkit/prd_gates.py serve PRD --no-open", timeout=60)
    assert r.exit == 2, r.err
    assert r.stdout == b""
    assert r.stderr == b"prd_gates: cannot start the inbox: include panel.html not found\n"
    assert not case.LOCK.exists()


_PROG = r"""
import sys, threading
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import prdlint.gates as gates
server, token = gates.make_inbox(Path(sys.argv[2]))
print(server.server_address[1], token, flush=True)
threading.Thread(target=server.serve_forever, daemon=True).start()
sys.stdin.read()
server.shutdown()
server.server_close()
"""


def _vendored_no_page(c):
    dest = load_vendored(c.tmp / "vendored")
    (dest / "gates" / "inbox.html").unlink()


@given("IC0", _vendored_no_page)
def test_page_not_installed(case):
    """@prd T-545.3"""
    import http.client
    proc = subprocess.Popen([sys.executable, "-c", _PROG, str(case.tmp / "vendored" / ".prd-toolkit"), str(case.PRD)],
                            cwd=case.main, env=subprocess_env(), stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE)
    try:
        line = proc.stdout.readline().decode("utf-8").split()
        assert len(line) == 2, (line, proc.stderr.read1(65536) if proc.poll() is not None else b"")
        port, token = int(line[0]), line[1]
        conn = http.client.HTTPConnection("127.0.0.1", port, timeout=30)
        conn.request("GET", f"/?token={token}")
        resp = conn.getresponse()
        status, body = resp.status, resp.read().decode("utf-8")
        conn.close()
    finally:
        try:
            proc.communicate(b"", timeout=30)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.communicate()
    assert status == 200
    assert "The inbox page is not installed. This inbox answers GET /gates and POST /answer." in body, body
