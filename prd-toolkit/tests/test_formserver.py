"""formserver: the token, body cap, CSP, run loop and page assembly shared by the confirm form and the inbox."""
import dis
import functools
import gc
import itertools
import json
import os
import signal
import socket
import socketserver
import stat
import sys
import threading
import urllib.error
import urllib.request

import pytest
from confirm_fixture import make_confirm_repo
from prdlint import confirm, formserver, model


class State:
    def __init__(self):
        self.hits = 0


class H(formserver.Handler):
    def route(self, method, route, query):
        self.server.state.hits += 1
        if method == "GET":
            self.send_page("<html>x</html>")
        else:
            self.send_json(200, self.body_json())


def start(idle_minutes=120):
    state = State()
    server, token = formserver.make_server(H, idle_minutes=idle_minutes, state=state)
    out = []
    t = threading.Thread(target=lambda: out.append(formserver.run(server)))
    t.start()
    base = f"http://127.0.0.1:{server.server_address[1]}"
    return server, token, base, state, t, out


def fetch(url, data=None):
    req = urllib.request.Request(url, data=data, method="POST" if data is not None else "GET")
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return r.status, r.read(), r.headers
    except urllib.error.HTTPError as e:
        try:
            return e.code, e.read(), e.headers
        finally:
            e.close()


@pytest.fixture
def live():
    server, token, base, state, t, out = start()
    yield server, token, base, state, t, out
    server.shutdown()
    t.join(10)
    server.server_close()


def test_no_token_and_wrong_token_are_403_and_change_nothing(live):
    server, token, base, state, *_ = live
    assert fetch(base + "/x")[0] == 403
    assert fetch(base + "/x?token=wrong")[0] == 403
    assert fetch(base + "/x?token=wrong", b"{}")[0] == 403
    assert state.hits == 0
    assert fetch(f"{base}/x?token={token}")[0] == 200 and state.hits == 1


def test_binds_loopback_and_token_is_urlsafe(live):
    server, token, *_ = live
    assert server.server_address[0] == "127.0.0.1"
    assert len(token) == 32 and token.replace("-", "").replace("_", "").isalnum()


def test_page_carries_the_csp(live):
    _, token, base, *_ = live
    status, body, headers = fetch(f"{base}/x?token={token}")
    assert status == 200 and headers["Content-Security-Policy"] == formserver.CSP
    assert body == b"<html>x</html>"


def test_body_cap_is_413_and_json_roundtrips(live):
    _, token, base, state, *_ = live
    assert fetch(f"{base}/x?token={token}", b"x" * (formserver.MAX_BODY + 1))[0] == 413
    assert formserver.MAX_BODY == 1024 * 1024
    assert fetch(f"{base}/x?token={token}", b"{nope")[0] == 400
    status, body, _ = fetch(f"{base}/x?token={token}", json.dumps({"a": 1}).encode())
    assert status == 200 and json.loads(body) == {"a": 1}


def test_idle_returns_3():
    server, _, _, _, t, out = start(idle_minutes=0.05 / 60)
    t.join(15)
    server.server_close()
    assert out == [3]


def test_sigterm_from_a_thread_returns_3():
    def stop(*_):
        raise KeyboardInterrupt  # what prd_confirm.py's handler does

    server, _ = formserver.make_server(H, state=State())
    old = signal.signal(signal.SIGTERM, stop)
    timer = threading.Timer(0.2, lambda: os.kill(os.getpid(), signal.SIGTERM))
    timer.start()
    try:
        assert formserver.run(server) == 3
    finally:
        signal.signal(signal.SIGTERM, old)
        timer.join()
        server.server_close()


@functools.cache
def opnames(code):
    return {i.offset: i.opname for i in dis.get_instructions(code)}


def watch(started, step, raised):
    """Call `started(frame)` as each function of this thread starts, `step(frame, offset)` before each instruction and
    `raised(frame)` at each exception, from the next call on. Returns what stops it. From Python 3.12 on, `sys.settrace`
    misses the instructions of a function's first call, so there `sys.monitoring` watches. No garbage collection runs
    during the watch: its weakref callbacks would add points that differ from run to run, and on Python 3.11, where one
    can run as the interpreter is about to call the trace function, stopping the watch in it frees that function, and
    the interpreter crashes."""
    gc.disable()
    if sys.version_info >= (3, 12):
        mon, tool, thread = sys.monitoring, 3, threading.get_ident()

        def on(event, act):
            def callback(code, offset, *_):  # the watched frame is the callback's caller
                if threading.get_ident() == thread:
                    act(sys._getframe(1), offset)
            mon.register_callback(tool, event, callback)

        def stop():
            if mon.get_tool(tool):
                mon.set_events(tool, 0)
                mon.free_tool_id(tool)
            gc.enable()

        ev = mon.events
        mon.use_tool_id(tool, "test_formserver")
        for event in (ev.PY_START, ev.PY_RESUME):
            on(event, lambda frame, offset: started(frame))
        for event in (ev.RAISE, ev.RERAISE):
            on(event, lambda frame, offset: raised(frame))
        on(ev.INSTRUCTION, step)
        mon.set_events(tool, ev.PY_START | ev.PY_RESUME | ev.RAISE | ev.RERAISE | ev.INSTRUCTION)
        return stop

    def on_call(frame, event, arg):
        started(frame)
        frame.f_trace_opcodes, frame.f_trace_lines = True, False
        return on_event

    def on_event(frame, event, arg):
        if event == "exception":
            raised(frame)
        elif event == "opcode":
            step(frame, frame.f_lasti)
        return on_event

    def stop():
        sys.settrace(tracer)
        gc.enable()

    tracer = sys.gettrace()
    sys.settrace(on_call)
    return stop


def watch_points(started, point):
    """`watch`, calling `started(frame)` as each function starts and `point(frame)` at each point where the interpreter
    can deliver a signal: after a call, at a function's start, on a backward jump. Returns what stops it."""
    last = {}  # each frame's last instruction

    def start(frame):
        started(frame)
        last[frame] = "RESUME"

    def raised(frame):  # a call that raised delivers no signal
        last[frame] = ""

    def step(frame, offset):
        if frame not in last:  # it started before the watch, or has not reached its RESUME
            return
        after, now = last[frame], opnames(frame.f_code)[offset]
        last[frame] = now
        if now != "RESUME" and (after == "RESUME" or
                                after.startswith("CALL") and not after.startswith("CALL_INTRINSIC") or
                                "JUMP_BACKWARD" in after and "NO_INTERRUPT" not in after):
            point(frame)

    return watch(start, step, raised)


def run_interrupted(n):
    """Run a new server with KeyboardInterrupt raised once, at the n-th point where the interpreter can deliver a
    signal. The interrupt also comes when the serve loop's second turn ends before that. Returns what the run gave
    (its value, or the exception), where, and if it was the end."""
    server, _ = formserver.make_server(H, state=State())
    points = turns = 0
    where, ended = None, False

    def interrupt(frame, end):
        nonlocal where, ended
        stop()
        where, ended = f"{frame.f_code.co_qualname}:{frame.f_lineno}", end
        raise KeyboardInterrupt

    def started(frame):
        nonlocal turns
        if frame.f_code.co_name == "service_actions":  # serve_forever calls it as each turn ends
            turns += 1
            if turns == 2:
                interrupt(frame, True)

    def point(frame):
        nonlocal points
        points += 1
        if points == n:
            interrupt(frame, False)

    stop = watch_points(started, point)
    try:
        got = formserver.run(server)
    except BaseException as e:  # noqa: BLE001 - the test judges it
        got = e
    finally:
        stop()
        server.server_close()
    return got, where, ended


def test_an_interrupt_at_any_point_of_the_start_ends_the_run_as_stopped():
    """@prd T-542.3"""
    wrong, places = [], []
    for n in itertools.count(1):
        got, where, ended = run_interrupted(n)
        places.append(where)
        if got != 3 and type(got) is not KeyboardInterrupt:  # the CLIs end a KeyboardInterrupt with exit 3
            wrong.append((n, where, repr(got)))
        if ended:
            break
    assert wrong == []
    for function in ("run", "BaseServer.serve_forever"):  # the points did cover the start and the loop
        assert any(p.startswith(f"{function}:") for p in places), function


class Cut(BaseException):
    """The test ends a run that would go on serving."""


def run_signalled(monkeypatch, signum, n):
    """Run a new server while one connection waits, and send this process `signum` once, at the n-th point where the
    interpreter can deliver it, from the moment the serve loop takes the connection to the end of that turn. A run is
    cut when that turn ends with no signal sent, or when it still serves after the turn that follows the signal's.
    Returns what the run gave (its value, or the exception) and where the signal came, None when that turn ended first."""
    server, _ = formserver.make_server(H, idle_minutes=120, state=State())
    points = turns = signalled = 0
    taken, where = False, None

    class Selector(socketserver._ServerSelector):
        def select(self, timeout=None):  # serve_forever calls it as each turn starts
            nonlocal turns
            turns += 1
            if where and turns > signalled + 1:
                raise Cut
            return super().select(timeout)

    def started(frame):
        nonlocal taken
        if frame.f_code.co_name == "_handle_request_noblock":
            taken = True
        elif frame.f_code.co_name == "select" and taken:
            stop()
            raise Cut

    def point(frame):
        nonlocal points, signalled, where
        points += taken
        if taken and points == n:
            stop()
            where, signalled = f"{frame.f_code.co_qualname}:{frame.f_lineno}", turns
            signal.raise_signal(signum)  # to this thread: os.kill may pick another, which delivers it later

    with monkeypatch.context() as patch, socket.create_connection(server.server_address) as client:
        patch.setattr(socketserver, "_ServerSelector", Selector)
        client.sendall(b"GET /ping HTTP/1.0\r\n\r\n")
        stop = watch_points(started, point)
        try:
            got = formserver.run(server)
        except BaseException as e:  # noqa: BLE001 - the test judges it
            got = e
        finally:
            stop()
            server.server_close()
    return got, where


@pytest.mark.parametrize("signum", [signal.SIGINT, signal.SIGTERM])
def test_a_signal_at_any_point_of_taking_a_request_ends_the_run(monkeypatch, signum):
    """@prd T-542.4"""
    def stop(*_):
        raise KeyboardInterrupt  # what the handlers of prd gates and prd confirm do

    wrong, places = [], []
    old, interval = {s: signal.signal(s, stop) for s in (signal.SIGINT, signal.SIGTERM)}, sys.getswitchinterval()
    sys.setswitchinterval(10)  # a request's thread runs only when this one waits, so each run has the same points
    try:
        for n in itertools.count(1):
            got, where = run_signalled(monkeypatch, signum, n)
            if where is None:
                break
            places.append(where)
            if got != 3 and type(got) is not KeyboardInterrupt:  # the CLIs end a KeyboardInterrupt with exit 3
                wrong.append((n, where, repr(got)))
    finally:
        sys.setswitchinterval(interval)
        for s, handler in old.items():
            signal.signal(s, handler)
    assert wrong == []
    for function in ("BaseServer._handle_request_noblock", "Thread.start", "Condition.wait",  # the hand-over
                     "Server.service_actions", "BaseServer.serve_forever"):  # and the end of the turn
        assert any(p.startswith(f"{function}:") for p in places), function


def test_finish_returns_0():
    server, _, _, _, t, out = start()
    server.finish()
    t.join(10)
    server.server_close()
    assert out == [0]


def test_assemble_replaces_only_the_include_line(tmp_path):
    (tmp_path / "p.html").write_text("<p>panel</p>\n  <b>x</b>\n", encoding="utf-8")
    page = tmp_path / "page.html"
    page.write_bytes(b"<a>\r\n   <!-- include: p.html -->\n<!-- include: p.html --> tail\n<z>\n")
    assert formserver.assemble(page) == "<a>\r\n<p>panel</p>\n  <b>x</b>\n<!-- include: p.html --> tail\n<z>\n"


def test_assemble_honours_include_dir_and_missing_raises(tmp_path):
    inc = tmp_path / "inc"
    inc.mkdir()
    (inc / "p.html").write_text("P", encoding="utf-8")
    page = tmp_path / "page.html"
    page.write_text("a\n<!-- include: p.html -->\nb\n", encoding="utf-8")
    assert formserver.assemble(page, inc) == "a\nP\nb\n"
    with pytest.raises(formserver.PageError, match="include p.html not found"):
        formserver.assemble(page)


def test_includes_do_not_nest(tmp_path):
    (tmp_path / "p.html").write_text("<!-- include: q.html -->", encoding="utf-8")
    page = tmp_path / "page.html"
    page.write_text("<!-- include: p.html -->\n", encoding="utf-8")
    assert "<!-- include: q.html -->" in formserver.assemble(page)


def test_write_json_atomic_mode_and_no_temp(tmp_path):
    f = tmp_path / "a.json"
    formserver.write_json_atomic(f, {"k": 1}, mode=0o600)
    assert json.loads(f.read_text()) == {"k": 1}
    assert stat.S_IMODE(f.stat().st_mode) == 0o600
    assert [p.name for p in tmp_path.iterdir()] == ["a.json"]


def test_confirm_reexports():
    assert confirm.CSP == formserver.CSP and confirm.MAX_BODY == formserver.MAX_BODY


def test_confirm_form_answer_keeps_summaries_and_reopens_done(tmp_path):
    repo, prd_dir = make_confirm_repo(tmp_path)
    prd = model.load(prd_dir)
    items = confirm.build_items(prd, "notes")
    path = confirm.answers_path(repo, "notes")
    confirm.save_answers(path, {"prd": "notes", "area": "notes", "commit": "x", "done": True,
                                "summaries": {"FR-001": "FR-001 adds."}, "answers": {}})
    server, token = confirm.make_server(prd, "notes", items, {}, "<html></html>")
    t = threading.Thread(target=lambda: confirm.run(server))
    t.start()
    base = f"http://127.0.0.1:{server.server_address[1]}"
    try:
        status, *_ = fetch(f"{base}/answer?token={token}", json.dumps({"id": "FR-002", "decision": "confirm"}).encode())
        assert status == 200
        d = json.loads(path.read_text())
        assert d["summaries"] == {"FR-001": "FR-001 adds."} and "done" not in d and "FR-002" in d["answers"]
        for i in items:
            body = {"id": i.id, "decision": {"requirement": "confirm", "bug": "intended", "question": "intended",
                                              "marker": "answer"}[i.kind]}
            if i.kind == "marker":
                body["text"] = "ok"
            fetch(f"{base}/answer?token={token}", json.dumps(body).encode())
        assert fetch(f"{base}/done?token={token}", b"{}")[0] == 200
        t.join(10)
        assert json.loads(path.read_text())["done"] is True
    finally:
        server.shutdown()
        t.join(10)
        server.server_close()


def test_ping_is_200_with_the_token_and_403_without_touching(live):
    server, token, base, state, *_ = live
    status, body, _ = fetch(f"{base}/ping?token={token}")
    assert status == 200 and json.loads(body) == {"ok": True} and state.hits == 0
    server.last = before = server.last - 30
    assert fetch(f"{base}/ping")[0] == 403 and fetch(f"{base}/ping?token=wrong")[0] == 403
    assert server.last == before
    fetch(f"{base}/ping?token={token}")
    assert server.last > before
