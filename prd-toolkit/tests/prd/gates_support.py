"""Shared helper of the gates characterization tests (docs/prd/prd-toolkit/test-cases/gates.yaml).

Everything here comes from docs/prd/prd-toolkit/testing.md (Harness, Setup steps, Waits, Fixtures) and the
conventions at the top of test-cases/gates.yaml: the names GATES, CONFIRM, CHANGE, PRD, PRDW, MAIN, WT, LOG and
LOCK; the steps IC0 (as the inbox-cards Setup steps table states it), GV, GS, GB, GB1 and GR; RA, FP, INBOX, FORM
and REQ.

Steps N0, NE2, NA1, NR3 and NR4 and the fixture repo/vendored are borrowed as testing.md's table Borrowed steps
and helpers gives them; every other helper is defined here. A setup step that cannot be applied raises
SetupError inside the `case` fixture, so the test ends as an error, not a failure.
"""
from __future__ import annotations

import datetime
import http.client
import importlib
import json
import os
import re
import shlex
import socket
import subprocess
import sys
import threading
import time
import urllib.parse
from dataclasses import dataclass
from pathlib import Path

import pytest
import yaml

from status_next_support import N0, NE2, NA1, NR3, NR4  # testing.md, Borrowed steps and helpers
from lint_cli_support import load_vendored  # testing.md, Borrowed steps and helpers

REPO = Path(__file__).resolve().parents[3]  # tests/prd/<file> -> tests -> prd-toolkit -> the repository root
SCRIPTS_DIR = REPO / "prd-toolkit" / "scripts"
TEMPLATES = REPO / "prd-toolkit" / "templates"
SCRIPT = {
    "GATES": SCRIPTS_DIR / "prd_gates.py",
    "CONFIRM": SCRIPTS_DIR / "prd_confirm.py",
    "CHANGE": SCRIPTS_DIR / "prd_change.py",
}
FIXTURES = REPO / "docs" / "prd" / "prd-toolkit" / "contracts" / "fixtures"
ORDERS_REL = Path("docs") / "prd" / "orders"

# test-cases/gates.yaml, conventions.
Q1 = "Proposed class: code bug. Confirm it, or correct it to another class."
DRY = "dry run T-001.1, 0 open questions"
RA = {
    "Q-01": {"decision": "answer", "text": " The finance lead sets it. ", "reason": " Finance owns due days. "},
    "FR-008": {"decision": "correct", "text": "Write one invoice per customer and day.",
               "reason": "Two orders on one day gave two invoices."},
    "E-002": {"reason": "The log does not show which run wrote it."},
}

# testing.md, Harness (Subprocess environment) and the inbox-cards paragraph, whose IC0 the gates cases build on.
_DROPPED_ENV = (
    "PYTHONIOENCODING", "PYTHONPATH", "PYTHONHOME", "PRD_LINT_CI", "PRD_HELP_DIR", "PRD_IDS_IDENTITY",
    "GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR", "PRD_PLUGINS_FILE",
)
_ADDED_ENV = {"GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_NOSYSTEM": "1"}
RUN_TIMEOUT = 300  # seconds; a harness choice, so a hung command ends the test
SERVE_TIMEOUT = 120  # seconds; a harness choice for a serve run that should end on its own


class SetupError(Exception):
    """A setup step could not be applied: the test ends as an error, not a failure."""


def nc_text() -> str:
    """%NC%: the text of key nc of fixture prd-grammar/texts."""
    return yaml.safe_load((FIXTURES / "prd-grammar" / "texts.yaml").read_text(encoding="utf-8"))["nc"]


def subprocess_env() -> dict[str, str]:
    env = dict(os.environ)
    for name in _DROPPED_ENV:
        env.pop(name, None)
    env.update(_ADDED_ENV)
    return env


@dataclass
class Result:
    exit: int
    stdout: bytes
    stderr: bytes

    @property
    def out(self) -> str:
        return self.stdout.decode("utf-8")

    @property
    def err(self) -> str:
        return self.stderr.decode("utf-8")


def git(cwd: Path, *args: str) -> Result:
    proc = subprocess.run(["git", *args], cwd=cwd, env=subprocess_env(), capture_output=True, timeout=RUN_TIMEOUT)
    return Result(proc.returncode, proc.stdout, proc.stderr)


def step_git(cwd: Path, *args: str) -> None:
    r = git(cwd, *args)
    if r.exit != 0:
        raise SetupError(f"git {' '.join(args)} in {cwd} exited {r.exit}: {r.err}")


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("utf-8"))


def append_lines(path: Path, lines: list[str]) -> None:
    text = path.read_text(encoding="utf-8")
    if text and not text.endswith("\n"):
        text += "\n"
    path.write_bytes((text + "".join(line + "\n" for line in lines)).encode("utf-8"))


def replace_once(path: Path, old: str, new: str) -> None:
    text = path.read_text(encoding="utf-8")
    if text.count(old) != 1:
        raise SetupError(f"{path}: expected the text {old!r} once, found {text.count(old)}")
    path.write_bytes(text.replace(old, new).encode("utf-8"))


def replace_line(path: Path, old: str, new: list[str]) -> None:
    lines = path.read_text(encoding="utf-8").split("\n")
    hits = [i for i, line in enumerate(lines) if line == old]
    if len(hits) != 1:
        raise SetupError(f"{path}: expected one line {old!r}, found {len(hits)}")
    lines[hits[0]:hits[0] + 1] = new
    path.write_bytes("\n".join(lines).encode("utf-8"))


def replace_line_under(path: Path, heading: str, old: str, new: list[str]) -> None:
    """Replace the one line `old` that follows the line `heading` (before the next `## ` heading)."""
    lines = path.read_text(encoding="utf-8").split("\n")
    if lines.count(heading) != 1:
        raise SetupError(f"{path}: expected one line {heading!r}")
    start = lines.index(heading) + 1
    end = next((j for j in range(start, len(lines)) if lines[j].startswith("## ")), len(lines))
    hits = [i for i in range(start, end) if lines[i] == old]
    if len(hits) != 1:
        raise SetupError(f"{path}: expected one line {old!r} under {heading!r}, found {len(hits)}")
    lines[hits[0]:hits[0] + 1] = new
    path.write_bytes("\n".join(lines).encode("utf-8"))


def insert_after_under(path: Path, heading: str, anchor: str, line: str) -> None:
    lines = path.read_text(encoding="utf-8").split("\n")
    if lines.count(heading) != 1:
        raise SetupError(f"{path}: expected one line {heading!r}")
    start = lines.index(heading) + 1
    hits = [i for i in range(start, len(lines)) if lines[i] == anchor]
    if not hits:
        raise SetupError(f"{path}: no line {anchor!r} under {heading!r}")
    lines.insert(hits[0] + 1, line)
    path.write_bytes("\n".join(lines).encode("utf-8"))


def sha1_key(worktree: str, gate: str) -> str:
    import hashlib
    return hashlib.sha1((worktree + "\0" + gate).encode("utf-8")).hexdigest()


def dead_pid() -> int:
    """The pid of a finished `python -c pass`."""
    proc = subprocess.Popen([sys.executable, "-c", "pass"], env=subprocess_env())
    proc.wait(timeout=60)
    return proc.pid


def free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def today_window(before: datetime.date, after: datetime.date) -> list[str]:
    return sorted({before.isoformat(), after.isoformat()})


def one_json_line(stdout: bytes) -> dict:
    """stdout_json: the whole stdout one line ending in a newline, parsed as one JSON object."""
    text = stdout.decode("utf-8")
    assert text.endswith("\n") and len(text.splitlines()) == 1, f"stdout is not one line:\n{text}"
    doc = json.loads(text)
    assert isinstance(doc, dict), f"stdout is not a JSON object:\n{text}"
    return doc


def json_at(doc, path: str):
    value = doc
    for part in path.split("."):
        value = value[int(part)] if isinstance(value, list) else value[part]
    return value


def assert_json_at(stdout: bytes, expected: dict) -> dict:
    doc = one_json_line(stdout)
    for path, value in expected.items():
        try:
            got = json_at(doc, path)
        except (KeyError, IndexError, TypeError) as exc:
            raise AssertionError(f"{path}: not in the document ({exc!r}):\n{doc}") from exc
        assert got == value, f"{path}: {got!r} != {value!r}"
    return doc


def entry_lines(errors_md: Path, eid: str) -> list[str]:
    """An entry's lines: from its `### <E-id> ` heading up to, not including, the next `### ` line."""
    lines = errors_md.read_text(encoding="utf-8").splitlines()
    starts = [i for i, line in enumerate(lines) if line.startswith(f"### {eid} ")]
    assert len(starts) == 1, f"{errors_md}: {len(starts)} headings for {eid}"
    end = next((j for j in range(starts[0] + 1, len(lines)) if lines[j].startswith("### ")), len(lines))
    return lines[starts[0]:end]


def assemble(page: Path, include_dir: Path) -> str:
    """A page with each line that is only `<!-- include: <name> -->` (leading spaces allowed) replaced, line
    ending included, by the text of include_dir/<name>; includes are not nested (AC-552.1)."""
    out = []
    for line in page.read_text(encoding="utf-8").splitlines(keepends=True):
        m = re.fullmatch(r" *<!-- include: (\S+) -->", line.rstrip("\r\n"))
        out.append((include_dir / m.group(1)).read_text(encoding="utf-8") if m else line)
    return "".join(out)


# -- a command run in the background (testing.md, Waits) --

class Background:
    def __init__(self, argv: list[str], cwd: Path):
        self.proc = subprocess.Popen(argv, cwd=cwd, env=subprocess_env(),
                                     stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.out: list[bytes] = []
        self.err: list[bytes] = []
        self.ended_at: float | None = None
        self._readers = [threading.Thread(target=self._read, args=(self.proc.stdout, self.out), daemon=True),
                         threading.Thread(target=self._read, args=(self.proc.stderr, self.err), daemon=True)]
        for t in self._readers:
            t.start()
        self._waiter = threading.Thread(target=self._wait, daemon=True)
        self._waiter.start()

    @staticmethod
    def _read(stream, sink: list[bytes]) -> None:
        for line in iter(stream.readline, b""):
            sink.append(line)

    def _wait(self) -> None:
        self.proc.wait()
        self.ended_at = time.monotonic()

    def running(self) -> bool:
        return self.ended_at is None

    def wait_line(self, which: str, pred, timeout: float, what: str) -> str:
        sink = self.out if which == "stdout" else self.err
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            for raw in list(sink):
                line = raw.decode("utf-8").rstrip("\n")
                if pred(line):
                    return line
            if not self.running() and all(not t.is_alive() for t in self._readers):
                break
            time.sleep(0.1)
        pytest.fail(f"no {which} line {what} within {timeout} s; stdout {b''.join(self.out)!r}, "
                    f"stderr {b''.join(self.err)!r}")

    def wait_end(self, timeout: float) -> Result:
        self._waiter.join(timeout)
        if self._waiter.is_alive():
            self.kill()
            pytest.fail(f"the command did not end within {timeout} s; stdout {b''.join(self.out)!r}, "
                        f"stderr {b''.join(self.err)!r}")
        for t in self._readers:
            t.join(30)
        return Result(self.proc.returncode, b"".join(self.out), b"".join(self.err))

    def kill(self) -> None:
        if self.proc.poll() is None:
            self.proc.kill()
            try:
                self.proc.wait(10)
            except subprocess.TimeoutExpired:
                pass


# -- INBOX, FORM and REQ (test-cases/gates.yaml, conventions) --

class Served:
    """A server serving in a daemon thread of the test process."""

    def __init__(self, server, token: str, target=None):
        self.server = server
        self.token = token
        self.port = server.server_address[1]
        self.result: list = []
        fn = target or server.serve_forever
        self.thread = threading.Thread(target=lambda: self.result.append(fn()), daemon=True)
        self.thread.start()
        self.closed = False

    def stop(self) -> None:
        """server.shutdown() then server.server_close(); idempotent, and never blocks past 10 seconds."""
        if self.closed:
            return
        self.closed = True
        if self.thread.is_alive():
            t = threading.Thread(target=self.server.shutdown, daemon=True)
            t.start()
            t.join(10)
        self.server.server_close()

    def req(self, method: str, path: str, body=None, token=True, headers=None):
        """REQ: (status, parsed JSON body); the header X-Prd-Token unless token is False."""
        status, head, raw = self.http(method, path, body, token, headers)
        try:
            return status, json.loads(raw.decode("utf-8"))
        except ValueError:
            return status, raw.decode("utf-8", "replace")

    def http(self, method: str, path: str, body=None, token=True, headers=None):
        """(status, headers mapping (lower-case names), body bytes)."""
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=30)
        hdrs = dict(headers or {})
        if token is True:
            hdrs["X-Prd-Token"] = self.token
        elif isinstance(token, str):
            hdrs["X-Prd-Token"] = token
        data = None
        if body is not None:
            data = json.dumps(body).encode("utf-8")
            hdrs["Content-Type"] = "application/json"
            hdrs["Content-Length"] = str(len(data))
        try:
            conn.request(method, path, body=data, headers=hdrs)
            resp = conn.getresponse()
            raw = resp.read()
            return resp.status, {k.lower(): v for k, v in resp.getheaders()}, raw
        finally:
            conn.close()

    def raw(self, data: bytes, shut_write: bool = False):
        """Send raw bytes from a thread and read one response: (status, parsed JSON body)."""
        s = socket.create_connection(("127.0.0.1", self.port), timeout=30)

        def send():
            try:
                s.sendall(data)
                if shut_write:
                    s.shutdown(socket.SHUT_WR)
            except OSError:
                pass

        sender = threading.Thread(target=send, daemon=True)
        sender.start()
        buf = b""
        try:
            while b"\r\n\r\n" not in buf:
                chunk = s.recv(65536)
                if not chunk:
                    break
                buf += chunk
            head, _, body = buf.partition(b"\r\n\r\n")
            lines = head.decode("iso-8859-1").split("\r\n")
            status = int(lines[0].split()[1])
            length = None
            for line in lines[1:]:
                name, _, value = line.partition(":")
                if name.strip().lower() == "content-length":
                    length = int(value.strip())
            while length is not None and len(body) < length:
                chunk = s.recv(65536)
                if not chunk:
                    break
                body += chunk
        finally:
            sender.join(30)
            s.close()
        try:
            return status, json.loads(body.decode("utf-8"))
        except ValueError:
            return status, body.decode("utf-8", "replace")


def qwt(path: str) -> str:
    return urllib.parse.quote(path, safe="/")


# -- the case: names, steps, runs --

class Case:
    def __init__(self, tmp: Path, monkeypatch):
        self.tmp = tmp
        self.mp = monkeypatch
        self.main = tmp / "main"
        self.wt = tmp / "wt"
        self.PRD = self.main / ORDERS_REL
        self.PRDW = self.wt / ORDERS_REL
        self.LOG = self.main / ".git" / "prd-gates-log.jsonl"
        self.LOCK = self.main / ".git" / "prd-inbox-orders.json"
        self.L9: int | None = None
        self.served: list[Served] = []
        self.background: list[Background] = []
        for name, value in _ADDED_ENV.items():
            monkeypatch.setenv(name, value)

    @property
    def MAIN(self) -> str:
        return str(self.main.resolve())

    @property
    def WT(self) -> str:
        return str(self.wt.resolve())

    # -- names and commands --

    def names(self) -> dict[str, str]:
        return {"GATES": str(SCRIPT["GATES"]), "CONFIRM": str(SCRIPT["CONFIRM"]), "CHANGE": str(SCRIPT["CHANGE"]),
                "PRDW": str(self.PRDW), "PRD": str(self.PRD), "MAIN": self.MAIN, "WT": self.WT}

    def sub(self, text: str) -> str:
        text = text.replace("<tmp>", str(self.tmp))
        names = self.names()
        return re.sub(r"\b(GATES|CONFIRM|CHANGE|PRDW|PRD|MAIN|WT)\b", lambda m: names[m.group(1)], text)

    def argv(self, text: str) -> list[str]:
        words = shlex.split(self.sub(text))
        if words and words[0] == "python":
            words[0] = sys.executable
        return words

    def run(self, text: str, cwd: Path | None = None, timeout: float = RUN_TIMEOUT) -> Result:
        try:
            proc = subprocess.run(self.argv(text), cwd=cwd or self.main, env=subprocess_env(),
                                  stdin=subprocess.DEVNULL, capture_output=True, timeout=timeout)
        except subprocess.TimeoutExpired as exc:
            pytest.fail(f"{text!r} did not end within {timeout} s; stdout {exc.stdout!r}, stderr {exc.stderr!r}")
        return Result(proc.returncode, proc.stdout, proc.stderr)

    def start(self, text: str, cwd: Path | None = None) -> Background:
        bg = Background(self.argv(text), cwd or self.main)
        self.background.append(bg)
        return bg

    # -- steps --

    def IC0(self, root: Path | None = None) -> None:
        """inbox-cards step IC0, with `root` (default <tmp>) as its <tmp>."""
        root = root or self.tmp
        main = root / "main"
        N0(main)
        NE2(main)
        for args in (("symbolic-ref", "HEAD", "refs/heads/main"), ("config", "user.name", "Sample"),
                     ("config", "user.email", "sample@example.com"), ("config", "commit.gpgsign", "false"),
                     ("config", "core.hooksPath", "/dev/null"), ("add", "-A"), ("commit", "-q", "-m", "base"),
                     ("worktree", "add", "-q", str(root / "wt"), "-b", "other")):
            step_git(main, *args)

    def NA1(self) -> None:
        NA1(self.main)

    def NR3(self) -> None:
        NR3(self.main)

    def NR4(self) -> None:
        NR4(self.main)

    def NR5(self) -> None:
        log = self.main / ".git" / "prd-toolkit" / "deploys" / "20261111T090000Z-all.jsonl"
        if not log.is_file():
            raise SetupError("NR5 runs after NR3: the run log 20261111T090000Z-all is missing")
        append_lines(log, ['{"kind": "confirm", "step": 2, "reply": "deploy production"}'])

    def GV(self, P: Path | None = None, R: str | None = DRY) -> dict:
        P = P or self.PRD
        replace_once(P / "prd.md", "Initial release; no dry run (fixture)", "Initial release; pending")
        root = P.parents[2]
        r = subprocess.run([sys.executable, str(SCRIPT["CHANGE"]), "digest", str(P)], cwd=root,
                           env=subprocess_env(), capture_output=True, timeout=RUN_TIMEOUT)
        if r.returncode != 0:
            raise SetupError(f"prd_change.py digest {P} exited {r.returncode}: {r.stderr!r}")
        verdict = {"interface": 1, "kind": "review", "digest": r.stdout.decode("utf-8").strip(),
                   "restate": "Refuse an empty import file.", "touches": ["FR-001"], "impact": {"lines": []},
                   "bump": {"level": "minor", "decided": []}, "dry_run": {"record": R}, "ready": True}
        write(P / ".prd-review.json", json.dumps(verdict) + "\n")
        return verdict

    def verdict(self, P: Path | None = None) -> dict:
        return json.loads(((P or self.PRD) / ".prd-review.json").read_text(encoding="utf-8"))

    def set_verdict(self, verdict: dict, P: Path | None = None) -> None:
        write((P or self.PRD) / ".prd-review.json", json.dumps(verdict) + "\n")

    def GS(self) -> None:
        path = self.PRD / "test-cases" / "import.yaml"
        text = path.read_text(encoding="utf-8")
        if not text.endswith("\n"):
            text += "\n"
        before = text.count("\n")
        block = [
            "", "T-001.9:", "  ac: AC-001.1", "  level: acceptance", "  target: code:importer.import_file",
            "  environment: local", "  identity: none", "  preconditions: []", "  input: {}", "  expect:",
            "    output: {}", "    effects: []", "    errors: []", "    leaks: none", "  signoff: Sample Owner",
            "  steps:", "  - Open the import page", "  - Upload a file with no header",
        ]
        path.write_bytes((text + "".join(line + "\n" for line in block)).encode("utf-8"))
        self.L9 = before + 2  # the blank line, then the key

    BILLING = [
        "# Billing", "", "### FR-008 Bill a shipped order", "Status: as-built", "Source: src/billing/bill.py:3",
        "Acceptance (EARS):", "- AC-008.1 When an order ships, the biller shall write one invoice.", "Errors: -",
        "Tests: T-008.1 [integration]  (test-cases/billing.yaml)", "Traces: `BILLING_DAY`",
    ]

    @property
    def answers_file(self) -> Path:
        return self.main / ".prd-confirm-billing.json"

    def GB(self) -> None:
        self.NA1()
        write(self.PRD / "features" / "billing.md", "".join(line + "\n" for line in self.BILLING))
        if not self.answers_file.is_file():
            raise SetupError(f"{self.answers_file} does not exist")
        self.answers_file.unlink()

    def GB1(self) -> None:
        self.GB()
        write(self.answers_file, "{}\n")

    E002 = [
        "### E-002 An invoice was written twice", "Detected: 2026-11-06, a billing run",
        "Classification: unclassified", "Touches: FR-008", "Resolution: -", "Recurrence of: -",
    ]

    def GR(self) -> None:
        self.GB()
        append_lines(self.PRD / "errors.md", ["", *self.E002])
        replace_line_under(self.PRD / "prd.md", "## 13. Open questions", "None.",
                           ["- Q-01 Who sets the due day of FR-008?"])

    # -- what a case reads --

    def FP(self, item_id: str) -> str:
        """FP(<id>): the fingerprint of billing's item of that id, as the PRD folder stands now."""
        self.inprocess()
        confirm = importlib.import_module("prdlint.confirm")
        model = importlib.import_module("prdlint.model")
        found = [item.fingerprint for item in confirm.build_items(model.load(self.PRD), "billing")
                 if item.id == item_id]
        assert len(found) == 1, f"billing has {len(found)} items {item_id}"
        return found[0]

    def head(self, cwd: Path | None = None) -> str:
        r = git(cwd or self.main, "rev-parse", "HEAD")
        assert r.exit == 0, r.err
        return r.out.strip()

    def log_lines(self) -> list[str]:
        return self.LOG.read_bytes().decode("utf-8").splitlines() if self.LOG.is_file() else []

    # -- in-process calls (testing.md, In-process calls) --

    def inprocess(self, scripts: Path = SCRIPTS_DIR) -> None:
        for name in _DROPPED_ENV:
            self.mp.delenv(name, raising=False)
        for name, value in _ADDED_ENV.items():
            self.mp.setenv(name, value)
        self.mp.syspath_prepend(str(scripts))
        self.mp.chdir(self.main)

    def INBOX(self, P: Path | None = None) -> Served:
        self.inprocess()
        gates = importlib.import_module("prdlint.gates")
        server, token = gates.make_inbox(P or self.PRD)
        served = Served(server, token)
        self.served.append(served)
        return served

    def FORM(self, area: str, run_instead: bool = False) -> Served:
        self.inprocess()
        confirm = importlib.import_module("prdlint.confirm")
        model = importlib.import_module("prdlint.model")
        prd = model.load(self.PRD)
        html = assemble(TEMPLATES / "confirm" / "form.html", TEMPLATES / "confirm")
        server, token = confirm.make_server(prd, area, confirm.build_items(prd, area), {}, html)
        served = Served(server, token, target=(lambda: confirm.run(server)) if run_instead else None)
        self.served.append(served)
        return served

    def close(self) -> None:
        for served in self.served:
            try:
                served.stop()
            except Exception:  # teardown never hides the test's own result
                pass
        for bg in self.background:
            bg.kill()


STEP_NAMES = ("IC0", "NA1", "NR3", "NR4", "NR5", "GV", "GS", "GB", "GB1", "GR")


@pytest.fixture
def case(request, tmp_path, monkeypatch):
    """The case's state: its `setup:` steps run here, so a step that cannot be done ends the test as an error."""
    c = Case(tmp_path, monkeypatch)
    try:
        for step in getattr(request, "param", ()):
            if isinstance(step, str):
                getattr(c, step)()
            else:
                step(c)
        yield c
    finally:
        c.close()


def given(*steps):
    """Mark a test with its case's `setup:` steps (names of STEP_NAMES, or callables taking the Case)."""
    return pytest.mark.parametrize("case", [steps], indirect=True, ids=["setup"])
