"""Shared helper of the deploy characterization tests (testing.md: Harness, Setup steps; test-cases/deploy.yaml header).

Everything here comes from docs/prd/prd-toolkit/testing.md (the deploy paragraph of Setup steps, which puts the deploy
cases on the build-check and tester-paths terms, Waits and Borrowed steps and helpers) and from the header of
docs/prd/prd-toolkit/test-cases/deploy.yaml: the names DEPLOY, DRIFT, ORD, LOGS, R, <RUN>, <D>, <H>, <H7>, LOG, RAN,
ROW and HOLD, and the steps DP0 to DC.

Every run, every command of a step and the test's own git commands use the tester-paths environment: the Subprocess
environment (Harness) minus GIT_DIR, GIT_WORK_TREE, GIT_INDEX_FILE, GIT_COMMON_DIR and PRD_PLUGINS_FILE, plus
GIT_CONFIG_GLOBAL=/dev/null and GIT_CONFIG_NOSYSTEM=1; the last two are also set in the test's own process (pytest's
monkeypatch) before the first step, so a borrowed step's `git init` inherits them.

A step that cannot be done raises SetupError inside the `scratch` fixture, so pytest reports the test as an error.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import os
import re
import selectors
import shlex
import shutil
import signal
import subprocess
import sys
import time
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

import pytest
import yaml

from status_next_support import NC1, NL1, NR1, NR2, NR3, NR4, NT1  # testing.md, Borrowed steps and helpers
from tester_paths_support import TP0  # testing.md, Borrowed steps and helpers

REPO = Path(__file__).resolve().parents[3]  # tests/prd/<file> -> tests -> prd-toolkit -> the repository root
SCRIPTS = REPO / "prd-toolkit" / "scripts"
DEPLOY = SCRIPTS / "prd_deploy.py"
DRIFT = SCRIPTS / "prd_drift.py"
LINT = SCRIPTS / "prd_lint.py"
TRACE = SCRIPTS / "prd_trace.py"
FIXTURES = REPO / "docs" / "prd" / "prd-toolkit" / "contracts" / "fixtures"
ORD = "docs/prd/orders"

# testing.md, Harness (Subprocess environment) and the tester-paths paragraph of Setup steps.
_DROPPED_ENV = (
    "PYTHONIOENCODING", "PYTHONPATH", "PYTHONHOME", "PRD_LINT_CI", "PRD_HELP_DIR", "PRD_IDS_IDENTITY",
    "GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR", "PRD_PLUGINS_FILE",
)
_ADDED_ENV = {"GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_NOSYSTEM": "1"}
RUN_TIMEOUT = 300  # seconds; a harness choice, so a hung command ends the test
POLL = 0.1  # the deploy header: a background condition is polled every 0.1 s ...
WAIT = 15.0  # ... for at most 15 s; HOLD waits at most 15 s for its `held` line
HOLD_CODE = ("import fcntl, sys, time; f = open(sys.argv[1], 'a+'); fcntl.flock(f, fcntl.LOCK_EX); "
             "print('held', flush=True); time.sleep(60)")


class SetupError(Exception):
    """A step could not be done: the test ends as an error, not a failure."""


class KnownFailure(Exception):
    """Raised by a known-failing test when it sees its case's `symptom:`; the only exception its xfail accepts."""


@lru_cache(maxsize=None)
def texts() -> dict:
    """Fixture deploy/texts."""
    return yaml.safe_load((FIXTURES / "deploy" / "texts.yaml").read_text(encoding="utf-8"))


@lru_cache(maxsize=None)
def status_files() -> dict:
    """Fixture status-next/files (read only to compare a log a borrowed NR step wrote)."""
    return yaml.safe_load((FIXTURES / "status-next" / "files.yaml").read_text(encoding="utf-8"))


def deploy_env(extra: dict | None = None) -> dict[str, str]:
    env = dict(os.environ)
    for name in _DROPPED_ENV:
        env.pop(name, None)
    env.update(_ADDED_ENV)
    if extra:
        env.update(extra)
    return env


def utc_today() -> str:
    return dt.datetime.now(dt.timezone.utc).date().isoformat()


def is_iso_utc(value) -> bool:
    """An ISO 8601 UTC time, written with the offset `+00:00` (the deploy header)."""
    if not isinstance(value, str) or not value.endswith("+00:00"):
        return False
    try:
        parsed = dt.datetime.fromisoformat(value)
    except ValueError:
        return False
    return parsed.utcoffset() == dt.timedelta(0)


def runbook_digest(folder: Path) -> str:
    """AC-401.3 as T-401.3 states it: SHA-256 over name, NUL, byte length, NUL, bytes, for operations.md then testing.md."""
    h = hashlib.sha256()
    for name in ("operations.md", "testing.md"):
        path = folder / name
        data = path.read_bytes() if path.is_file() else b""
        h.update(name.encode("utf-8") + b"\0" + str(len(data)).encode("ascii") + b"\0" + data)
    return h.hexdigest()


@dataclass
class Result:
    exit: int
    out: bytes
    err: bytes
    started: float  # time.time() just before the process started
    ended: float  # time.time() just after it ended

    @property
    def stdout(self) -> str:
        return self.out.decode("utf-8")

    @property
    def stderr(self) -> str:
        return self.err.decode("utf-8")

    @property
    def stdout_lines(self) -> list[str]:
        return self.stdout.splitlines()

    @property
    def stderr_lines(self) -> list[str]:
        return self.stderr.splitlines()

    @property
    def run_id(self) -> str | None:
        """The text after `run: ` on the first stdout line starting `run: ` (<RUN>)."""
        for line in self.stdout_lines:
            if line.startswith("run: "):
                return line[len("run: "):]
        return None

    @property
    def record_id(self) -> str | None:
        """The id a `record` run prints after `run=` (<ID>)."""
        for line in self.stdout_lines:
            if line.startswith("run="):
                return line[len("run="):]
        return None


@dataclass
class Background:
    proc: subprocess.Popen
    out: Path
    err: Path
    started: float

    def run_id(self) -> str | None:
        text = self.out.read_bytes().decode("utf-8", "replace") if self.out.exists() else ""
        for line in text.split("\n")[:-1]:  # only whole lines
            if line.startswith("run: "):
                return line[len("run: "):]
        return None

    def kill(self) -> None:
        """`kill: run_k`: SIGKILL to that process alone, then wait for it to exit."""
        if self.proc.poll() is None:
            self.proc.send_signal(signal.SIGKILL)
        self.proc.wait(timeout=RUN_TIMEOUT)


@dataclass
class State:
    tmp: Path
    io: Path  # a folder outside <tmp> for the runs' captured stdout and stderr (a harness choice)
    RUN: str | None = None  # <RUN>
    run2: str | None = None  # <RUN2> of T-423.5
    h2: str | None = None  # <H2> of T-423.5
    rec_id: str | None = None  # <ID> of T-424.7
    E: str | None = None  # <E> of step DE0
    in_setup: bool = True
    head_before_deploy: str | None = None
    head_after_steps: str | None = None
    holds: list = field(default_factory=list)
    backgrounds: list = field(default_factory=list)
    _n: int = 0

    # -- names --

    @property
    def R(self) -> str:
        return os.path.realpath(self.tmp).replace(os.sep, "/")

    @property
    def ord(self) -> Path:
        return self.tmp / ORD

    @property
    def logs(self) -> Path:
        return self.tmp / ".git" / "prd-toolkit" / "deploys"

    @property
    def H(self) -> str:
        """<H>: the `head` of <RUN>'s log header; with no run, HEAD before the first step that runs DEPLOY, or after the
        last step when no step runs it."""
        if self.RUN:
            log = self.logs / f"{self.RUN}.jsonl"
            if log.is_file():
                records = self.LOG(self.RUN)
                if records and records[0].get("kind") == "header" and isinstance(records[0].get("head"), str):
                    return records[0]["head"]
        if self.head_before_deploy:
            return self.head_before_deploy
        if self.head_after_steps:
            return self.head_after_steps
        return self.head()

    @property
    def H7(self) -> str:
        return self.H[:7]

    @staticmethod
    def D_of(run_id: str) -> str:
        """<D>: a run id's first eight characters written YYYY-MM-DD."""
        return f"{run_id[0:4]}-{run_id[4:6]}-{run_id[6:8]}"

    @property
    def D(self) -> str:
        return self.D_of(self.need("RUN"))

    def ROW(self, env: str) -> str:
        return f"| {env} | 1.0.0 | {self.H7} | {self.D} | {self.need('RUN')} |"

    def need(self, name: str) -> str:
        value = getattr(self, name)
        if not value:
            raise SetupError(f"<{name}> is not known yet")
        return value

    def sub(self, text: str) -> str:
        """Replace the deploy names in a command or a row, before it is split."""
        text = re.sub(r"\bDEPLOY\b", str(DEPLOY), text)
        text = re.sub(r"\bDRIFT\b", str(DRIFT), text)
        text = re.sub(r"\bORD\b", ORD, text)
        text = text.replace("<tmp>", str(self.tmp))
        if "<RUN2>" in text:
            text = text.replace("<RUN2>", self.need("run2"))
        if "<H2>" in text:
            text = text.replace("<H2>", self.need("h2"))
        if "<RUN>" in text:
            text = text.replace("<RUN>", self.need("RUN"))
        if "<D>" in text:
            text = text.replace("<D>", self.D)
        if "<H7>" in text:
            text = text.replace("<H7>", self.H7)
        if "<H>" in text:
            text = text.replace("<H>", self.H)
        if "<E>" in text:
            text = text.replace("<E>", self.need("E"))
        if "<ID>" in text:
            text = text.replace("<ID>", self.need("rec_id"))
        return text

    def argv(self, command: str) -> list[str]:
        words = shlex.split(self.sub(command))
        if words and words[0] == "python":
            words[0] = sys.executable
        return words

    # -- runs --

    def _files(self, kind: str) -> tuple[Path, Path]:
        self._n += 1
        return self.io / f"{kind}{self._n}.out", self.io / f"{kind}{self._n}.err"

    def run(self, command: str, env: dict | None = None, timeout: float = RUN_TIMEOUT) -> Result:
        """Run a case's command text in <tmp>; stdout and stderr go to files, read back as bytes."""
        argv = self.argv(command)
        if self.in_setup and self.head_before_deploy is None and str(DEPLOY) in argv:
            self.head_before_deploy = self.head_or_none()
        out, err = self._files("run")
        with open(out, "wb") as fo, open(err, "wb") as fe:
            started = time.time()
            proc = subprocess.Popen(argv, cwd=self.tmp, env=deploy_env(env), stdin=subprocess.DEVNULL,
                                    stdout=fo, stderr=fe)
            try:
                proc.wait(timeout=timeout)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()
                raise AssertionError(f"{command!r} did not end within {timeout} s")
            ended = time.time()
        result = Result(proc.returncode, out.read_bytes(), err.read_bytes(), started, ended)
        if self.RUN is None and result.run_id:
            self.RUN = result.run_id
        return result

    def start(self, command: str, env: dict | None = None) -> Background:
        """A run with `background: true`."""
        out, err = self._files("bg")
        fo, fe = open(out, "wb"), open(err, "wb")
        started = time.time()
        proc = subprocess.Popen(self.argv(command), cwd=self.tmp, env=deploy_env(env), stdin=subprocess.DEVNULL,
                                stdout=fo, stderr=fe)
        fo.close()
        fe.close()
        bg = Background(proc, out, err, started)
        self.backgrounds.append(bg)
        return bg

    def started_step(self, bg: Background, step: int, level: str | None = None) -> bool:
        """The `until` condition: LOG(<RUN>) holds a start record with that step (and level)."""
        run_id = bg.run_id()
        if not run_id:
            return False
        path = self.logs / f"{run_id}.jsonl"
        if not path.is_file():
            return False
        for line in path.read_bytes().decode("utf-8", "replace").split("\n")[:-1]:
            try:
                rec = json.loads(line)
            except ValueError:
                continue
            if (isinstance(rec, dict) and rec.get("kind") == "start" and rec.get("step") == step
                    and (level is None or rec.get("level") == level)):
                return True
        return False

    @staticmethod
    def poll(condition) -> bool:
        deadline = time.monotonic() + WAIT
        while True:
            if condition():
                return True
            if time.monotonic() >= deadline:
                return False
            time.sleep(POLL)

    # -- reads --

    def LOG(self, run_id: str) -> list:
        text = (self.logs / f"{run_id}.jsonl").read_bytes().decode("utf-8")
        return [json.loads(line) for line in text.split("\n") if line != ""]

    def RAN(self) -> list[str]:
        path = self.tmp / "ran.log"
        return path.read_text(encoding="utf-8").splitlines() if path.exists() else []

    def jsonl(self) -> list[str]:
        """The names of LOGS' files ending in .jsonl (none when LOGS does not exist)."""
        if not self.logs.is_dir():
            return []
        return sorted(p.name for p in self.logs.iterdir() if p.name.endswith(".jsonl"))

    def steps_of(self, run_id: str, step: int) -> list[dict]:
        return [r for r in self.LOG(run_id) if r.get("kind") == "step" and r.get("step") == step]

    def step_record(self, run_id: str, step: int, level: str | None = None) -> dict:
        """The one record with kind `step` and step n (for a tests step, the one of the level named)."""
        found = [r for r in self.steps_of(run_id, step) if level is None or r.get("level") == level]
        assert len(found) == 1, f"LOG({run_id}) holds {len(found)} step records of step {step}: {found}"
        return found[0]

    # -- git --

    def git(self, *args: str, cwd: Path | None = None, input: bytes | None = None) -> str:
        proc = subprocess.run(["git", *args], cwd=cwd or self.tmp, env=deploy_env(), input=input,
                              capture_output=True, timeout=RUN_TIMEOUT)
        if proc.returncode != 0:
            raise SetupError(f"git {' '.join(args)} exited {proc.returncode}: "
                             f"{proc.stderr.decode('utf-8', 'replace')}")
        return proc.stdout.decode("utf-8")

    def commit(self, message: str, cwd: Path | None = None, allow_empty: bool = False) -> None:
        self.git("add", "-A", cwd=cwd)
        self.git("commit", "-q", *(["--allow-empty"] if allow_empty else []), "-m", message, cwd=cwd)

    def head(self) -> str:
        return self.git("rev-parse", "HEAD").strip()

    def head_or_none(self) -> str | None:
        proc = subprocess.run(["git", "rev-parse", "HEAD"], cwd=self.tmp, env=deploy_env(), capture_output=True)
        return proc.stdout.decode("utf-8").strip() if proc.returncode == 0 else None

    def porcelain(self) -> list[str]:
        return self.git("status", "--porcelain").splitlines()

    # -- file edits --

    def path(self, rel: str) -> Path:
        """A relative path in a step: relative to <tmp>; `ORD/x` is inside the PRD folder."""
        return self.ord / rel[len("ORD/"):] if rel.startswith("ORD/") else self.tmp / rel

    def write(self, rel: str, text: str) -> None:
        path = self.path(rel)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text.encode("utf-8"))

    def _lines(self, rel: str) -> list[str]:
        path = self.path(rel)
        if not path.is_file():
            raise SetupError(f"{path}: no such file")
        text = path.read_bytes().decode("utf-8")
        if not text.endswith("\n"):
            raise SetupError(f"{path} does not end in a newline")
        return text[:-1].split("\n")

    def _put(self, rel: str, lines: list[str]) -> None:
        self.path(rel).write_bytes(("\n".join(lines) + "\n").encode("utf-8"))

    def set_lines(self, rel: str, first: int, last: int, new: list[str]) -> None:
        """Lines first to last (1-based, both included) become `new`."""
        lines = self._lines(rel)
        if not 1 <= first <= last <= len(lines):
            raise SetupError(f"{rel} has {len(lines)} lines; no lines {first} to {last}")
        lines[first - 1:last] = new
        self._put(rel, lines)

    def set_line(self, rel: str, n: int, new: str) -> None:
        self.set_lines(rel, n, n, [new])

    def delete_lines(self, rel: str, first: int, last: int) -> None:
        self.set_lines(rel, first, last, [])

    def line(self, rel: str, n: int) -> str:
        lines = self._lines(rel)
        if not 1 <= n <= len(lines):
            raise SetupError(f"{rel} has no line {n}")
        return lines[n - 1]

    def append_lines(self, rel: str, new: list[str]) -> None:
        path = self.path(rel)
        if not path.is_file():
            raise SetupError(f"{path}: no such file to append to")
        text = path.read_bytes().decode("utf-8")
        if text and not text.endswith("\n"):
            text += "\n"
        path.write_bytes((text + "".join(line + "\n" for line in new)).encode("utf-8"))

    def append_text(self, rel: str, extra: str) -> None:
        path = self.path(rel)
        if not path.is_file():
            raise SetupError(f"{path}: no such file to append to")
        text = path.read_bytes().decode("utf-8")
        if text and not text.endswith("\n"):
            text += "\n"
        path.write_bytes((text + extra).encode("utf-8"))

    def block_status(self, fr: str, old: str, new: str, rel: str = "ORD/features/import.md") -> None:
        """Under the block heading `### <fr> …`, the first line equal to `old` before the next heading becomes `new`."""
        lines = self._lines(rel)
        heads = [i for i, line in enumerate(lines) if line.startswith(f"### {fr} ")]
        if len(heads) != 1:
            raise SetupError(f"{rel}: expected one heading for {fr}, found {len(heads)}")
        for j in range(heads[0] + 1, len(lines)):
            if lines[j].startswith("#"):
                break
            if lines[j] == old:
                lines[j] = new
                self._put(rel, lines)
                return
        raise SetupError(f"{rel}: no line {old!r} under {fr}")

    def index_cell(self, fr: str, column: str, value: str) -> None:
        """The `column` cell of the <fr> row under `## 11. Requirement index` in ORD/prd.md becomes `value`."""
        rel = "ORD/prd.md"
        lines = self._lines(rel)
        try:
            start = lines.index("## 11. Requirement index")
        except ValueError:
            raise SetupError("ORD/prd.md has no `## 11. Requirement index`")
        end = next((j for j in range(start + 1, len(lines)) if lines[j].startswith("## ")), len(lines))
        table = [i for i in range(start + 1, end) if lines[i].startswith("|")]
        if len(table) < 2:
            raise SetupError("no Requirement index table")
        header = [c.strip() for c in lines[table[0]].split("|")]
        if column not in header:
            raise SetupError(f"the Requirement index has no column {column}")
        col = header.index(column)
        rows = [i for i in table[2:] if lines[i].split("|")[1].strip() == fr]
        if len(rows) != 1:
            raise SetupError(f"expected one Requirement index row {fr}, found {len(rows)}")
        cells = lines[rows[0]].split("|")
        cells[col] = f" {value} "
        lines[rows[0]] = "|".join(cells)
        self._put(rel, lines)

    def frontmatter(self, rel: str, old: str, new: str) -> None:
        lines = self._lines(rel)
        if not lines or lines[0] != "---" or "---" not in lines[1:]:
            raise SetupError(f"{rel}: no frontmatter")
        end = lines.index("---", 1)
        hits = [i for i in range(1, end) if lines[i] == old]
        if len(hits) != 1:
            raise SetupError(f"{rel}: expected one frontmatter line {old!r}, found {len(hits)}")
        lines[hits[0]] = new
        self._put(rel, lines)

    # -- teardown --

    def cleanup(self) -> None:
        for bg in self.backgrounds:
            if bg.proc.poll() is None:
                bg.proc.kill()
                bg.proc.wait()
        for proc in self.holds:
            if proc.poll() is None:
                proc.kill()
            proc.wait()
            if proc.stdout:
                proc.stdout.close()


# -- steps of this area (test-cases/deploy.yaml header) --

def _step(label: str, fn):
    fn.__name__ = label
    return fn


def must(command: str, code: int, label: str | None = None):
    """A step "`<command>` must exit <code>"."""
    def step(st: State) -> Result:
        r = st.run(command)
        if r.exit != code:
            raise SetupError(f"{command!r} exited {r.exit}, not {code}: stdout {r.stdout!r} stderr {r.stderr!r}")
        return r
    return _step(label or command, step)


def commit(message: str):
    return _step(f"commit {message}", lambda st: st.commit(message))


def append(rel: str, line: str):
    return _step(f"append {line} to {rel}", lambda st: st.append_lines(rel, [line]))


def write(rel: str, text: str):
    return _step(f"write {rel}", lambda st: st.write(rel, text))


def git(*args: str):
    return _step("git " + " ".join(args), lambda st: st.git(*args))


def DP0(st: State) -> None:
    t = texts()
    TP0(st.tmp)
    st.write("ORD/operations.md", t["operations"])
    st.write("ORD/testing.md", t["testing"])
    st.write("tools/step.py", t["step_py"])
    st.write("tools/prod.json", t["prod_json"])
    st.write("tools/list.json", t["list_json"])
    st.write(".gitignore", t["gitignore"])
    st.block_status("FR-002", "Status: built", "Status: verified")
    st.index_cell("FR-002", "Status", "verified")
    st.commit("deploy fixture")
    for script in (LINT, TRACE):
        r = st.run(f"python {script} ORD")
        if r.exit != 0:
            raise SetupError(f"{script.name} ORD exited {r.exit} after DP0:\n{r.stdout}{r.stderr}")


def DF1(st):
    st.set_line("ORD/operations.md", 13, "   Run: `python3 tools/step.py fail 3`")
    st.commit("fail step 1")


def DF2(st):
    st.set_line("ORD/operations.md", 14, "   Check: `python3 tools/step.py ok check-staging` prints `done`")
    st.commit("prints done")


def DF3(st):
    st.set_line("ORD/operations.md", 26, "   Check: `python3 tools/step.py ok check-production` matches `x+`")
    st.commit("matches x")


def DF4(st):
    st.set_line("ORD/operations.md", 14, "   Check: `python3 tools/step.py fail 2` prints `ok`")
    st.commit("check fails")


def DF5(st):
    st.set_line("ORD/operations.md", 14, "   Check: `python3 tools/step.py ok check-staging` prints `it's done`")
    st.commit("prints quote")


def DX1(st):
    st.set_line("ORD/operations.md", 13,
                "   Run: `python3 tools/step.py say $PRD_ENV && python3 tools/step.py ok deploy-staging`")
    st.commit("shell run")


def DS1(st):
    st.set_line("ORD/operations.md", 13, "   Run: `python3 tools/step.py slow`")
    st.commit("slow run")


def DB1(st):
    st.set_line("ORD/operations.md", 13, "   Run: `python3 tools/step.py big`")
    st.commit("big output")


def DR2(st):
    st.set_line("ORD/operations.md", 15, "   Rollback: `python3 tools/step.py slow`")
    st.commit("slow rollback")


def DN1(st):
    st.delete_lines("ORD/operations.md", 15, 15)
    st.commit("no rollback")


def DH1(st):
    st.delete_lines("ORD/operations.md", 24, 26)
    st.commit("no step 5")


def DM1(st):
    st.set_line("ORD/operations.md", 12, "1. Deploy to staging (actor: agent)")
    st.commit("no env")


def DM2(st):
    st.set_line("ORD/operations.md", 13, "   Run: python3 tools/step.py ok deploy-staging")
    st.commit("bare run")


def DM3(st):
    st.delete_lines("ORD/operations.md", 11, 26)
    st.commit("no steps")


def DM4(st):
    st.append_lines("ORD/operations.md", ["6. Tidy staging (actor: agent) (env: staging)",
                                          "   Run: `python3 tools/step.py ok tidy`"])
    st.commit("staging after production")


def DM5(st):
    lines = st._lines("ORD/prd.md")
    try:
        start = lines.index("## 8. Adoption map")
    except ValueError:
        raise SetupError("ORD/prd.md has no `## 8. Adoption map`")
    end = next((j for j in range(start + 1, len(lines)) if lines[j].startswith("## ")), len(lines))
    hits = [i for i in range(start + 1, end) if lines[i] == "Not applicable: new project."]
    if len(hits) != 1:
        raise SetupError(f"expected one `Not applicable: new project.` under section 8, found {len(hits)}")
    lines[hits[0]:hits[0] + 1] = ["| Area | State | Boundary |", "|---|---|---|", "| import | adopted | `src/**` |"]
    st._put("ORD/prd.md", lines)
    st.commit("old map")


def DT1(st):
    st.set_line("ORD/testing.md", 10, "| system | `python3 tools/step.py slow` | staging | deploy | 1 |")
    st.commit("slow system")


def DT2(st):
    st.set_line("ORD/operations.md", 17, "   Run: tests system, smoke")
    st.set_line("ORD/testing.md", 10, "| system | `python3 tools/step.py fail 6` | staging | deploy | 5 |")
    st.commit("system fails")


def DT3(st):
    st.set_line("ORD/operations.md", 17, "   Run: tests system, smoke")
    st.commit("two levels")


def DT4(st):
    st.set_line("ORD/operations.md", 17, "   Run: tests system, smoke")
    st.set_line("ORD/testing.md", 11, "| smoke | `python3 tools/step.py slow` | staging | deploy | |")
    st.commit("slow smoke")


def DG1(st):
    st.set_line("ORD/features/import.md", 22, "Tests: T-003.1 [integration], T-003.2 [system]  (test-cases/import.yaml)")
    st.append_text("ORD/test-cases/import.yaml", texts()["case_t0032"])
    st.commit("a deploy-gate test")
    r = st.run(f"python {LINT} ORD")
    if r.exit != 0:
        raise SetupError(f"prd_lint exited {r.exit} after DG1:\n{r.stdout}{r.stderr}")


def DU1(st):
    st.block_status("FR-002", "Status: verified", "Status: built")
    st.index_cell("FR-002", "Status", "built")
    st.commit("built again")


def DW1(st):
    st.set_lines("ORD/operations.md", 5, 8, [
        "| Environment | URL | Production | Branch |",
        "|---|---|---|---|",
        "| staging | https://orders-staging.example.com | no | release |",
        "| production | https://orders.example.com | yes | main |",
    ])
    st.commit("branches")
    st.git("checkout", "-q", "-b", "work")


def _dash(st: State, branch: str) -> None:
    dash = st.tmp / "dash"
    dash.mkdir()
    TP0(dash)
    shutil.move(str(dash / "docs/prd/orders"), str(dash / "docs/prd/dash"))
    prd_md = dash / "docs/prd/dash/prd.md"
    lines = prd_md.read_bytes().decode("utf-8").split("\n")
    end = lines.index("---", 1) if lines and lines[0] == "---" and "---" in lines[1:] else None
    hits = [i for i in range(1, end or 0) if lines[i] == "prd: orders"]
    if len(hits) != 1:
        raise SetupError(f"{prd_md}: expected one frontmatter line `prd: orders`, found {len(hits)}")
    lines[hits[0]] = "prd: dash"
    prd_md.write_bytes("\n".join(lines).encode("utf-8"))
    st.commit("dash", cwd=dash)
    st.git("branch", "-m", branch, cwd=dash)


def DL1(st):
    _dash(st, "main")


def DL4(st):
    """DL1 with its last command `git branch -m trunk` in place of `git branch -m main`."""
    _dash(st, "trunk")


def DL2(st):
    st.write("ORD/links.md", texts()["links"])
    st.commit("links")


def DL3(st):
    st.write("ORD/changes/CS-001.md", texts()["cs_001"])
    st.commit("change set")


def DY1(st):
    st.append_lines("ORD/operations.md", [""])
    st.append_text("ORD/operations.md", texts()["drift_tables"])
    st.write("ORD/contracts/config.yaml", texts()["config_yaml"])
    st.commit("drift")


def DY2(st):
    st.append_lines("ORD/operations.md", [""])
    st.append_text("ORD/operations.md", texts()["drift_bad"])
    st.commit("bad drift")


def DY4(st):
    st.append_lines("ORD/operations.md", [""])
    st.append_text("ORD/operations.md", texts()["drift_schema"])
    st.commit("schema drift")


def DY5(st):
    DY2(st)
    st.write("ORD/contracts/config.yaml", "- a\n")
    st.commit("config list")


def DE0(st):
    tree = st.git("mktree", input=b"").strip()
    st.E = st.git("commit-tree", tree, "-m", "empty").strip()


def replace(rel: str, old: str, new: str):
    """A step "in <file> the line `<old>` becomes `<new>`": the one whole line equal to `old` becomes `new`; a step that
    does not find exactly one such line ends the test as an error."""
    def step(st):
        lines = st._lines(rel)
        hits = [i for i, line in enumerate(lines) if line == old]
        if len(hits) != 1:
            raise SetupError(f"{rel}: expected one line {old!r}, found {len(hits)}")
        lines[hits[0]] = new
        st._put(rel, lines)
    return _step(f"in {rel} {old} becomes {new}", step)


DK2_ROW = "| (minor) | CH-004 | 2026-12-01 | Report the daily total; no dry run (wording only) | FR-005 |"


def DK2(st):
    """A format-2 PRD whose change CH-004 has not landed (the deploy header, step DK2)."""
    rel = "ORD/prd.md"
    lines = st._lines(rel)
    if not lines or lines[0] != "---" or "---" not in lines[1:]:
        raise SetupError(f"{rel}: no frontmatter")
    end = lines.index("---", 1)
    hits = [i for i in range(1, end) if lines[i] == "version: 1.0.0"]
    if len(hits) != 1:
        raise SetupError(f"{rel}: expected one frontmatter line `version: 1.0.0`, found {len(hits)}")
    lines[hits[0]:hits[0] + 1] = ["version: 1.0.0", "format: 2"]
    try:
        start = lines.index("## 14. Changelog")
    except ValueError:
        raise SetupError(f"{rel} has no `## 14. Changelog`")
    stop = next((j for j in range(start + 1, len(lines)) if lines[j].startswith("## ")), len(lines))
    heads = [i for i in range(start + 1, stop) if lines[i] == "| Version | Date | Change | IDs |"]
    if len(heads) != 1:
        raise SetupError(f"{rel}: expected one line `| Version | Date | Change | IDs |` under section 14, "
                         f"found {len(heads)}")
    head = heads[0]
    sep = head + 1
    if sep >= stop or not re.fullmatch(r"\|(-+\|)+", lines[sep]):
        raise SetupError(f"{rel}: no separator line after the section 14 header")
    lines[head] = "| Version | Change no. | Date | Change | IDs |"
    lines[sep] = "|---|---|---|---|---|"
    prefix = "| 1.0.0 | 2026-11-01 |"
    rows = [i for i in range(sep + 1, stop) if lines[i].startswith(prefix)]
    if len(rows) != 1:
        raise SetupError(f"{rel}: expected one section 14 row starting {prefix!r}, found {len(rows)}")
    row = rows[0]
    lines[row] = "| 1.0.0 | - | 2026-11-01 |" + lines[row][len(prefix):]
    lines.insert(row + 1, DK2_ROW)
    if row + 1 != sep + 2 or row + 1 != len(lines) - 1:
        raise SetupError(f"{rel}: the CH-004 row is not section 14's second body row and prd.md's last line")
    st._put(rel, lines)
    st.commit("format 2")
    for script in (LINT, TRACE):
        r = st.run(f"python {script} ORD")
        if r.exit != 0:
            raise SetupError(f"{script.name} ORD exited {r.exit} after DK2:\n{r.stdout}{r.stderr}")


def _must_pass(st: State, step: str, *scripts: Path) -> None:
    for script in scripts:
        r = st.run(f"python {script} ORD")
        if r.exit != 0:
            raise SetupError(f"{script.name} ORD exited {r.exit} after {step}:\n{r.stdout}{r.stderr}")


READER = "ORD/features/reader.md"


def DCG(st):
    """A component born in go: the area reader, whose one block is FR-008, `verified`; no Components section yet."""
    NC1(st.tmp)
    st.commit("a component")
    _must_pass(st, "DCG", LINT, TRACE)


def DCT(key: str):
    """DCT:<key>: append texts.<key>, a Components section, to ORD/stacks/go.md."""
    def step(st):
        st.append_text("ORD/stacks/go.md", texts()[key])
        st.commit("components")
        _must_pass(st, f"DCT:{key}", LINT)
    return _step(f"DCT {key}", step)


def DCS(word: str):
    """DCS:<word>: FR-008's `Status:` line becomes `Status: <word>` and its index Status cell <word>'s first word; no
    commit."""
    def step(st):
        lines = st._lines(READER)
        hits = [i for i, line in enumerate(lines) if line.startswith("Status:")]
        if len(hits) != 1 or not lines[hits[0] - 1].startswith("### FR-008 "):
            raise SetupError(f"{READER}: expected one `Status:` line, under FR-008; found lines {hits}")
        lines[hits[0]] = f"Status: {word}"
        st._put(READER, lines)
        st.index_cell("FR-008", "Status", word.split()[0])
    return _step(f"DCS {word}", step)


def DG8(st):
    """A deploy-gate test case, T-008.2, of the component's FR-008, which no test cites."""
    lines = st._lines(READER)
    hits = [i for i, line in enumerate(lines) if line.startswith("Tests:")]
    if len(hits) != 1:
        raise SetupError(f"{READER}: expected one `Tests:` line, found {len(hits)}")
    lines[hits[0]] = "Tests: T-008.1 [integration], T-008.2 [system]  (test-cases/reader.yaml)"
    st._put(READER, lines)
    st.append_text("ORD/test-cases/reader.yaml", texts()["case_t0082"])
    st.commit("a deploy-gate test of the component")
    _must_pass(st, "DG8", LINT)


DST = must("python DEPLOY run ORD --until staging", 0, "DST")
DHU = must("python DEPLOY run ORD", 3, "DHU")
DFR = must("python DEPLOY run ORD", 4, "DFR")


def DHS(st):
    DHU(st)
    must('python DEPLOY confirm ORD --run <RUN> --step 3 --reply "deploy production"', 0)(st)


def DPR(st):
    DHU(st)
    must('python DEPLOY confirm ORD --run <RUN> --step 3 --reply "deploy production" --step 4 --reply "backup ok"',
         0)(st)
    must("python DEPLOY resume ORD --run <RUN>", 0)(st)


def DLV_for(*ids: str):
    def step(st):
        for fr in ids:
            st.block_status(fr, "Status: verified", "Status: live (since 1.0.0)")
            st.index_cell(fr, "Status", "live")
    return _step("DLV " + ",".join(ids), step)


DLV = DLV_for("FR-002", "FR-003")
DLV.__name__ = "DLV"


def DE(n: int, cls: str, suffix: str = ""):
    """DE(N, C), and DE2(N, C) with suffix `-2`: errors.md line 3 becomes texts.failure_entry, filled in."""
    def step(st):
        lines = st._lines("ORD/errors.md")
        if len(lines) < 3 or not lines[2].startswith("No entries yet"):
            raise SetupError("ORD/errors.md line 3 is not the placeholder line")
        entry = (texts()["failure_entry"].replace("<RUN>", st.need("RUN") + suffix).replace("<N>", str(n))
                 .replace("<CLASS>", cls).replace("<today>", utc_today()))
        new = entry[:-1].split("\n") if entry.endswith("\n") else entry.split("\n")
        if len(new) != 7:
            raise SetupError(f"texts.failure_entry has {len(new)} lines, not seven")
        lines[2:3] = new
        st._put("ORD/errors.md", lines)
    return _step(f"DE{'2' if suffix else ''}({n}, {cls})", step)


def DE2(n: int, cls: str):
    return DE(n, cls, suffix="-2")


def DC(*rows: str):
    """DC[rows]: append the Deployed table with each row (DC[] appends nothing), then commit --allow-empty."""
    def step(st):
        filled = []
        for row in rows:
            m = re.fullmatch(r"ROW\((\w+)\)", row)
            filled.append(st.ROW(m.group(1)) if m else st.sub(row))
        if filled:
            st.append_lines("ORD/operations.md", ["", "## Deployed", "", "| Environment | PRD version | Commit | Date | Run |",
                                                  "|---|---|---|---|---|", *filled])
        st.commit(f"docs(prd): deploy {st.need('RUN')}", allow_empty=True)
    return _step(f"DC[{', '.join(rows)}]", step)


def HOLD(rel: str):
    """HOLD(<path>): start the lock helper after creating <path>'s folder, wait at most 15 s for `held`."""
    def step(st):
        path = st.logs / rel[len("LOGS/"):] if rel.startswith("LOGS/") else st.path(rel)
        path.parent.mkdir(parents=True, exist_ok=True)
        proc = subprocess.Popen([sys.executable, "-c", HOLD_CODE, str(path)], cwd=st.tmp, env=deploy_env(),
                                stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        st.holds.append(proc)
        sel = selectors.DefaultSelector()
        sel.register(proc.stdout, selectors.EVENT_READ)
        deadline = time.monotonic() + WAIT
        buf = b""
        try:
            while b"held\n" not in buf:
                left = deadline - time.monotonic()
                if left <= 0:
                    raise SetupError(f"HOLD({rel}): no `held` line within {WAIT} s")
                if sel.select(timeout=left):
                    chunk = os.read(proc.stdout.fileno(), 64)
                    if not chunk:
                        raise SetupError(f"HOLD({rel}): the helper ended before printing `held`")
                    buf += chunk
        finally:
            sel.close()
    return _step(f"HOLD({rel})", step)


def kill_when_started(st: State, command: str, step: int, level: str | None = None) -> Background:
    """A case's runs `{background: true, command, until: LOG(<RUN>) holds a start record with step n [and level l]}`
    and `{kill: run_1}`; part of the test body, so a condition that does not hold within 15 s fails the test."""
    bg = st.start(command)
    held = st.poll(lambda: st.started_step(bg, step, level))
    bg.kill()
    assert held, f"LOG(<RUN>) held no start record of step {step} {level or ''} within {WAIT} s"
    if st.RUN is None:
        st.RUN = bg.run_id()
    return bg


def killed_in_setup(command: str, step: int):
    """T-425.2's setup step: start the run in the background; once LOG(<RUN>) holds a start record with that step,
    send it SIGKILL and wait for it to exit (polled every 0.1 s for at most 15 s, else the test ends as an error)."""
    def do(st):
        bg = st.start(command)
        if not st.poll(lambda: st.started_step(bg, step)):
            raise SetupError(f"no start record of step {step} within {WAIT} s")
        bg.kill()
        if st.RUN is None:
            st.RUN = bg.run_id()
    return _step(f"killed {command}", do)


STEPS = {
    "TP0": lambda st: TP0(st.tmp), "NR1": lambda st: NR1(st.tmp), "NR2": lambda st: NR2(st.tmp),
    "NR3": lambda st: NR3(st.tmp), "NR4": lambda st: NR4(st.tmp), "NL1": lambda st: NL1(st.tmp),
    "NT1": lambda st: NT1(st.tmp),
    "DP0": DP0, "DF1": DF1, "DF2": DF2, "DF3": DF3, "DF4": DF4, "DF5": DF5, "DX1": DX1, "DS1": DS1,
    "DB1": DB1, "DR2": DR2, "DN1": DN1, "DH1": DH1, "DM1": DM1, "DM2": DM2, "DM3": DM3, "DM4": DM4, "DM5": DM5,
    "DT1": DT1, "DT2": DT2, "DT3": DT3, "DT4": DT4, "DG1": DG1, "DU1": DU1, "DW1": DW1, "DL1": DL1, "DL4": DL4,
    "DL2": DL2, "DL3": DL3, "DY1": DY1, "DY2": DY2, "DY4": DY4, "DY5": DY5, "DE0": DE0, "DK2": DK2,
    "DCG": DCG, "DG8": DG8,
    "DST": DST, "DHU": DHU, "DHS": DHS, "DPR": DPR, "DFR": DFR, "DLV": DLV,
}


@pytest.fixture
def scratch(request, tmp_path, tmp_path_factory, monkeypatch):
    """<tmp>: the scratch repository the case's setup steps build, in the order the case lists them."""
    for name, value in _ADDED_ENV.items():
        monkeypatch.setenv(name, value)
    st = State(tmp=tmp_path, io=tmp_path_factory.mktemp("deploy-io"))
    try:
        for step in request.param:
            (STEPS[step] if isinstance(step, str) else step)(st)
        st.in_setup = False
        st.head_after_steps = st.head_or_none()
        yield st
    finally:
        st.cleanup()


def given(*steps):
    """Mark a test with its case's `setup:` list; the `scratch` fixture runs the steps."""
    label = "+".join(s if isinstance(s, str) else s.__name__ for s in steps) or "none"
    label = re.sub(r"[^A-Za-z0-9+.,()-]", "_", label)
    return pytest.mark.parametrize("scratch", [list(steps)], indirect=True, ids=[label])


# -- assertions --

def exact_lines(text: str, expected: list[str]) -> None:
    assert text.splitlines() == expected


def only_keys(record: dict, keys: list[str]) -> None:
    assert sorted(record) == sorted(keys), f"keys {sorted(record)} are not exactly {sorted(keys)}"
