"""Helpers for the packs black-box tests (docs/prd/prd-toolkit/test-cases/packs.yaml).

Everything here follows docs/prd/prd-toolkit/testing.md (Harness, Fixtures, the packs paragraph of
Setup steps) and the conventions in the header of test-cases/packs.yaml: the steps K0, KP, KS, KW,
KF, KV and E, the names ORDERS, LINT, VLINT, STATUS, PACK, TV, <tmp>, <rtmp> and <repo>, and the
keys of expect.output.

Each test reads its own case from test-cases/packs.yaml by its T-id, so every input and expected
value is the PRD's text. The case's steps run in the pytest fixture `case`, so a step that cannot
be done ends the test as an error, not a failure (the header's rule).
"""
import json
import os
import re
import shlex
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

from lint_cli_support import load_vendored

# <repo> is the repository root: prd-toolkit/tests/prd/<this file>.
REPO = Path(__file__).resolve().parents[3]
SCRIPTS = REPO / "prd-toolkit" / "scripts"
PRD_DIR = REPO / "docs" / "prd" / "prd-toolkit"
CASES_FILE = PRD_DIR / "test-cases" / "packs.yaml"
# Load paths are relative to contracts/fixtures/ (testing.md, Fixtures).
FIXTURES = PRD_DIR / "contracts" / "fixtures"
PLUGIN_JSON = REPO / "prd-toolkit" / ".claude-plugin" / "plugin.json"

# Variables the Subprocess environment leaves out (testing.md Harness), and the git variables
# the packs paragraph and the case file's header leave out as well.
DROPPED = (
    "PYTHONIOENCODING",
    "PYTHONPATH",
    "PYTHONHOME",
    "PRD_LINT_CI",
    "PRD_IDS_IDENTITY",
    "PRD_HELP_DIR",
    "GIT_DIR",
    "GIT_WORK_TREE",
    "GIT_INDEX_FILE",
    "GIT_COMMON_DIR",
)

RUN_TIMEOUT = 600  # seconds; a harness choice, so a hung command fails rather than blocks


class StepError(RuntimeError):
    """A step of the case could not be done: the state the case needs was never built."""


class KnownFailure(Exception):
    """A known-failing case's `symptom:` was seen on a run: the expected failure, and the only one.

    A test of a case with `known-failing:` and `symptom:` is marked
    `pytest.mark.xfail(strict=True, raises=KnownFailure)`, so any other failure is reported as a
    failure, and a run that meets every expectation is an unexpected pass.
    """


# The symptom forms the packs paragraph of testing.md (Setup steps) defines.
_SYMPTOM = re.compile(r"(a|no) (stdout|stderr) line contains `(.*)`")


def _symptom_holds(built: "Built", res: subprocess.CompletedProcess, symptom: str) -> bool:
    """Whether the run shows the symptom: one of the stream's lines (UTF-8, str.splitlines())
    contains the text, or, for "no ... line contains", none does."""
    m = _SYMPTOM.fullmatch(symptom.strip())
    if not m:
        raise StepError(f"{built.tid}: a symptom this support file cannot read: {symptom!r}")
    polarity, stream, text = m.group(1), m.group(2), built.sub(m.group(3))
    raw = res.stdout if stream == "stdout" else res.stderr
    lines = raw.decode("utf-8", errors="replace").splitlines()
    seen = any(text in ln for ln in lines)
    return seen if polarity == "a" else not seen


_CASES = None


def load_case(tid: str) -> dict:
    global _CASES
    if _CASES is None:
        _CASES = yaml.safe_load(CASES_FILE.read_text(encoding="utf-8"))
    if tid not in _CASES:
        raise StepError(f"{tid}: no such case in {CASES_FILE}")
    return _CASES[tid]


def toolkit_version() -> str:
    """TV: the "version" value of <repo>/prd-toolkit/.claude-plugin/plugin.json."""
    return json.loads(PLUGIN_JSON.read_text(encoding="utf-8"))["version"]


def fixture_file(name: str) -> Path:
    """The one file of contracts/fixtures/<dir>/ whose stem is <stem>, for a fixture <dir>/<stem>."""
    folder, _, stem = name.rpartition("/")
    found = sorted(p for p in (FIXTURES / folder).glob(stem + ".*") if p.is_file())
    if len(found) != 1:
        raise StepError(f"fixture {name}: {len(found)} files match under {FIXTURES / folder}")
    return found[0]


def base_env() -> dict:
    env = dict(os.environ)
    for key in DROPPED:
        env.pop(key, None)
    return env


class Built:
    """The state a case's steps built, and the names the case's texts use."""

    def __init__(self, tid: str, case: dict, tmp: Path):
        self.tid = tid
        self.case = case
        self.inp = case.get("input") or {}
        self.tmp = tmp
        self.rtmp = tmp.resolve()
        self.orders = tmp / "docs" / "prd" / "orders"
        self.env_extra: dict = {}
        self.s1_count = 0

    # Names put in -------------------------------------------------------------------------------
    def sub(self, text: str) -> str:
        text = text.replace("<rtmp>", str(self.rtmp))
        text = text.replace("<tmp>", str(self.tmp))
        text = text.replace("<repo>", str(REPO))
        if re.search(r"\bTV\b", text):
            text = re.sub(r"\bTV\b", toolkit_version(), text)
        return text

    def argv(self, command: str) -> list:
        text = self.sub(command)
        names = {
            "VLINT": str(self.tmp / ".prd-toolkit" / "prd_lint.py"),
            "LINT": str(SCRIPTS / "prd_lint.py"),
            "STATUS": str(SCRIPTS / "prd_status.py"),
            "PACK": str(SCRIPTS / "prd_pack.py"),
        }
        for name, value in names.items():
            text = re.sub(rf"\b{name}\b", lambda _m, v=value: shlex.quote(v), text)
        words = shlex.split(text)
        if words and words[0] == "python":
            words[0] = sys.executable
        return words

    def env_value(self, value: str) -> str:
        m = re.fullmatch(r"the absolute path of fixture (\S+)", value)
        if m:
            return str(fixture_file(m.group(1)))
        return self.sub(value)

    # Steps --------------------------------------------------------------------------------------
    def step_K0(self):
        files = yaml.safe_load(fixture_file("lint-cli/orders").read_text(encoding="utf-8"))
        for key, text in files.items():
            path = self.orders / key
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(text.encode("utf-8"))
        r = subprocess.run(["git", "init", "-q"], cwd=self.tmp, env=base_env(),
                           capture_output=True)
        if r.returncode != 0:
            raise StepError(f"K0: git init -q exited {r.returncode}: {r.stderr!r}")

    def step_KP(self):
        default = ('{"plugins": {"superpowers@superpowers-marketplace": [{}], '
                   '"demo@example": [{"installPath": "<tmp>/plug"}]}}')
        text = self.inp.get("plugins", default)
        path = self.tmp / "plugins.json"
        path.write_bytes((self.sub(text) + "\n").encode("utf-8"))
        self.env_extra["PRD_PLUGINS_FILE"] = str(path.absolute())

    def step_KS(self):
        self.env_extra["PRD_PLUGINS_FILE"] = str(fixture_file("lint-cli/plugins_superpowers"))

    def step_KW(self):
        packs = self.inp.get("packs")
        if not isinstance(packs, dict):
            raise StepError("KW: the case gives no input.packs")
        for name, text in packs.items():
            path = self.tmp / "plug" / "prd-packs" / str(name) / "pack.yaml"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(text.encode("utf-8"))

    def step_KF(self):
        files = self.inp.get("files")
        if not isinstance(files, dict):
            raise StepError("KF: the case gives no input.files")
        for rel, text in files.items():
            path = self.tmp / rel
            if text == "bytes ff fe 00":
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(bytes([0xFF, 0xFE, 0x00]))
            elif text == "dir":
                path.mkdir(parents=True, exist_ok=True)
            elif text == "delete":
                if not path.is_file():
                    raise StepError(f"KF: {path} is not a file to delete")
                path.unlink()
            else:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(self.sub(text).encode("utf-8"))

    def step_KV(self):
        try:
            load_vendored(self.tmp)
        except Exception as exc:  # VendoredFixtureMismatch or a copy that fails
            raise StepError(f"KV: {exc}") from exc

    def step_E(self):
        edits = self.inp.get("edits")
        if not isinstance(edits, list):
            raise StepError("E: the case gives no input.edits")
        for edit in edits:
            self.edit(edit)

    # Edits --------------------------------------------------------------------------------------
    @staticmethod
    def _lines(path: Path) -> list:
        if not path.is_file():
            raise StepError(f"E: {path} is not a file")
        return path.read_text(encoding="utf-8").splitlines(keepends=True)

    @staticmethod
    def _write(path: Path, lines: list):
        path.write_bytes("".join(lines).encode("utf-8"))

    def _insert(self, path: Path, index: int, line: str, edit: str):
        lines = self._lines(path)
        if index < 0 or index > len(lines):
            raise StepError(f"E: {edit!r}: {path} has {len(lines)} lines")
        if index > 0 and not lines[index - 1].endswith("\n"):
            lines[index - 1] += "\n"
        lines.insert(index, line + "\n")
        self._write(path, lines)

    def edit(self, edit: str):
        if edit.startswith("S1 "):
            # a case's first S1 after line 19 (it becomes line 20), its second after that one
            after = 19 + self.s1_count
            self._insert(self.orders / "prd.md", after, edit[3:], edit)
            self.s1_count += 1
            return
        if edit.startswith("TG "):
            _, fname, line = edit.split(" ", 2)
            path = self.orders / "features" / fname
            lines = self._lines(path)
            if len(lines) < 3 or not lines[2].startswith("### "):
                raise StepError(f"E: {edit!r}: line 3 of {path} is not a level-3 heading")
            self._insert(path, 2, line, edit)
            return
        if edit.startswith("LG "):
            path = self.orders / "prd.md"
            lines = self._lines(path)
            if len(lines) < 8 or lines[7].rstrip("\n") != "---":
                raise StepError(f"E: {edit!r}: line 8 of prd.md is not the frontmatter's closing ---")
            self._insert(path, 7, "language: " + edit[3:], edit)
            return
        self.sentence(edit)

    def sentence(self, edit: str):
        """An edit written as a sentence, done as written."""
        m = re.fullmatch(r"insert the line `(.*)` (after|before) line (\d+) of (\S+) "
                         r"\(it becomes line (\d+)\)", edit)
        if m:
            line, where, n, rel, becomes = m.group(1), m.group(2), int(m.group(3)), m.group(4), int(m.group(5))
            index = n if where == "after" else n - 1
            path = self.orders / rel
            self._insert(path, index, line, edit)
            if self._lines(path)[becomes - 1].rstrip("\n") != line:
                raise StepError(f"E: {edit!r}: the line did not become line {becomes}")
            return
        m = re.fullmatch(r"line (\d+) of (\S+), `([^`]*)`, becomes `(.*)`", edit)
        if m:
            n, rel, before, after = int(m.group(1)), m.group(2), m.group(3), m.group(4)
            path = self.orders / rel
            lines = self._lines(path)
            if len(lines) < n or lines[n - 1].rstrip("\n") != before:
                raise StepError(f"E: {edit!r}: line {n} of {rel} is not {before!r}")
            lines[n - 1] = after + "\n"
            self._write(path, lines)
            return
        m = re.fullmatch(r"line (\d+) of (\S+) becomes `(.*)`", edit)
        if m:
            n, rel, after = int(m.group(1)), m.group(2), m.group(3)
            path = self.orders / rel
            lines = self._lines(path)
            if len(lines) < n:
                raise StepError(f"E: {edit!r}: {rel} has {len(lines)} lines")
            lines[n - 1] = after + "\n"
            self._write(path, lines)
            return
        if edit == ("write features/extra.md with the five lines `# Extra`, `Target: output language es`, "
                    "`Target: output language pt-BR`, an empty line and `### FR-099 Extra heading`"):
            path = self.orders / "features" / "extra.md"
            path.write_bytes("# Extra\nTarget: output language es\nTarget: output language pt-BR\n\n"
                             "### FR-099 Extra heading\n".encode("utf-8"))
            return
        if edit == ("insert the row `| notes | `contracts/notes.yaml` | pack |` (the inner backticks are part "
                    "of the cell) after the line of prd.md that starts with `| lookml |` (line 81 once S1 is "
                    "made); it becomes line 82"):
            path = self.orders / "prd.md"
            lines = self._lines(path)
            hits = [i for i, ln in enumerate(lines) if ln.startswith("| lookml |")]
            if len(hits) != 1:
                raise StepError(f"E: {edit!r}: {len(hits)} lines of prd.md start with '| lookml |'")
            row = "| notes | `contracts/notes.yaml` | pack |"
            self._insert(path, hits[0] + 1, row, edit)
            if self._lines(path)[81].rstrip("\n") != row:
                raise StepError(f"E: {edit!r}: the row did not become line 82")
            return
        raise StepError(f"E: an edit this support file cannot do: {edit!r}")

    def build(self):
        steps = self.inp.get("setup") or []
        for step in steps:
            fn = getattr(self, f"step_{step}", None)
            if fn is None:
                raise StepError(f"{self.tid}: unknown step {step}")
            fn()

    # Runs ---------------------------------------------------------------------------------------
    def runs(self) -> list:
        """(env additions, command) for each run of the case, in order."""
        if "runs" in self.inp:
            out = []
            for run in self.inp["runs"]:
                if isinstance(run, dict):
                    out.append((run.get("env") or {}, run["command"]))
                else:
                    out.append(({}, run))
            return out
        return [({}, self.inp["command"])]

    def run(self, run_env: dict, command: str) -> subprocess.CompletedProcess:
        env = base_env()
        env.update(self.env_extra)
        for key, value in (self.inp.get("env") or {}).items():
            env[key] = self.env_value(value)
        for key, value in run_env.items():
            env[key] = self.env_value(value)
        return subprocess.run(self.argv(command), cwd=self.tmp, env=env, input=b"",
                              capture_output=True, timeout=RUN_TIMEOUT)


@pytest.fixture
def case(request, tmp_path):
    """Builds the state of the case named by the indirect parameter (its T-id)."""
    tid = request.param
    built = Built(tid, load_case(tid), tmp_path)
    built.build()
    return built


def _check_one(built: Built, res: subprocess.CompletedProcess, exp: dict, label: str) -> list:
    sub = built.sub
    out = res.stdout.decode("utf-8", errors="replace")
    err = res.stderr.decode("utf-8", errors="replace")
    out_lines = out.splitlines()
    err_lines = err.splitlines()
    problems = []
    for key, val in exp.items():
        if key == "each_run" or re.fullmatch(r"run_\d+", key):
            continue
        if key == "exit":
            if res.returncode != val:
                problems.append(f"{label}exit {res.returncode}, expected {val}")
        elif key in ("stdout_has", "stderr_has"):
            lines = out_lines if key == "stdout_has" else err_lines
            for line in val:
                if sub(line) not in lines:
                    problems.append(f"{label}{key[:6]} lacks the line {sub(line)!r}")
        elif key == "stdout_lacks":
            for text in val:
                held = [ln for ln in out_lines if sub(text) in ln]
                if held:
                    problems.append(f"{label}stdout holds {sub(text)!r}: {held!r}")
        elif key in ("stdout_starts", "stderr_starts"):
            lines = out_lines if key == "stdout_starts" else err_lines
            for text in val:
                t = sub(text)
                if not any(ln.startswith(t) and len(ln) > len(t) for ln in lines):
                    problems.append(f"{label}no {key[:6]} line starts with {t!r}")
        elif key == "stderr":
            if err != sub(val):
                problems.append(f"{label}stderr is {err!r}, expected {sub(val)!r}")
        elif key == "lines_with":
            for text, lines in val.items():
                got = sorted(ln for ln in out_lines if sub(text) in ln)
                want = sorted(sub(x) for x in lines)
                if got != want:
                    problems.append(f"{label}stdout lines holding {sub(text)!r} are {got!r}, expected {want!r}")
        else:
            problems.append(f"{label}expect.output key {key!r} is not one this support file reads")
    return problems


def check(built: Built):
    """Runs the case's command (or each of its runs) and asserts its expect.output.

    A case with `symptom:` has it checked on each run, in run order, right after that run and
    before that run's assertions; the first run that shows it raises KnownFailure. Any other
    failure of such a case is reported as not the known failure.
    """
    exp = (built.case.get("expect") or {}).get("output") or {}
    symptom = built.case.get("symptom")
    runs = built.runs()
    problems = []
    outputs = []
    for i, (run_env, command) in enumerate(runs, start=1):
        res = built.run(run_env, command)
        outputs.append(res)
        label = f"run {i}: " if len(runs) > 1 else ""
        if symptom is not None and _symptom_holds(built, res, symptom):
            raise KnownFailure(
                f"{built.tid} known-failing {built.case.get('known-failing')}: "
                f"{label}symptom seen: {symptom}")
        problems += _check_one(built, res, exp, label)
        if "each_run" in exp:
            problems += _check_one(built, res, exp["each_run"], label)
        if f"run_{i}" in exp:
            problems += _check_one(built, res, exp[f"run_{i}"], label)
    if problems:
        detail = "\n".join(problems)
        tail = "\n".join(
            f"--- run {i} exit {r.returncode}\nstdout:\n{r.stdout.decode('utf-8', 'replace')}"
            f"stderr:\n{r.stderr.decode('utf-8', 'replace')}"
            for i, r in enumerate(outputs, start=1)
        )
        head = f"{built.tid}: not the known failure:" if symptom is not None else f"{built.tid}:"
        pytest.fail(f"{head}\n{detail}\n{tail}", pytrace=False)
