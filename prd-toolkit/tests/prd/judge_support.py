"""Shared helper of the judge characterization tests (docs/prd/prd-toolkit/test-cases/judge.yaml).

Everything here comes from docs/prd/prd-toolkit/testing.md (Harness; the judge paragraph of Setup steps; Borrowed
steps and helpers) and from the conventions at the top of test-cases/judge.yaml: the steps J0 to VJ2, the grader
stub STUB and its log CALLS, the texts R1 to Q2, DOC and JUDGED, the answers, ARGS, SCHEMA and SUB.

A case's own `setup:` steps run in the `jscratch` fixture, so a step that cannot be done ends the test as an error;
a step of a run's `setup:` fails the test instead, its message naming the run and the step.
"""
from __future__ import annotations

import json
import os
import re
import shlex
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path

import pytest

from lint_cli_support import load_vendored
from status_next_support import N0, N0X

# <repo>, found as for the release cases: prd-toolkit/tests/prd/<file> -> parents[3].
REPO = Path(__file__).resolve().parents[3]
JUDGE = REPO / "prd-toolkit" / "scripts" / "prd_judge.py"
PLUGIN_TEMPLATE = REPO / "prd-toolkit" / "templates" / "judge" / "grader.md"
TMPROOT = Path(tempfile.gettempdir()).resolve()
RUN_TIMEOUT = 120  # seconds; a harness choice, so a hung run ends the test

# testing.md, Subprocess environment, and the judge.yaml header: what no run inherits.
_DROPPED_ENV = (
    "PYTHONIOENCODING", "PYTHONPATH", "PYTHONHOME", "PRD_LINT_CI", "PRD_HELP_DIR", "PRD_IDS_IDENTITY",
    "GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR", "PRD_PLUGINS_FILE", "PRD_JUDGE_TIMEOUT",
)


class SetupError(Exception):
    """A step could not be done."""


class KnownFailure(Exception):
    """Every clause of a case's `symptom:` holds: the test fails as its known failure."""


# -- texts (judge.yaml header) --

R1 = "Each step names one action"
R2 = "The guide lists its requirements"
RE = "Le guide liste ses prérequis"
Q1 = "Open a terminal and type the install command."
Q2 = "You need Python 3.11 and uv."
RUBRIC = [R1, R2]
RUBRIC_JSON = json.dumps(RUBRIC, ensure_ascii=False, indent=2)
DOC_LINES = ["# Guide", "", "## Requirements", "", "You need Python 3.11 and uv.", "", "## Steps", "",
             "1. Open a terminal", "   and type the install command.", "2. Press Enter."]
DOC = "".join(line + "\n" for line in DOC_LINES)
JUDGED = ["T-001.9:", "  ac: AC-001.1", "  level: judged", "  target: code:importer.import_file",
          "  environment: local", "  identity: none", "  preconditions: []", "  input: {}", "  expect:",
          "    rubric:", "      - Each step names one action", "      - The guide lists its requirements",
          "    threshold: 1.0", "    errors: []", "    leaks: none"]
SCHEMA = ('{"type":"object","properties":{"items":{"type":"array","items":{"type":"object","properties":'
          '{"item":{"type":"string"},"pass":{"type":"boolean"},"quote":{"type":"string"}},'
          '"required":["item","pass","quote"],"additionalProperties":false}}},"required":["items"],'
          '"additionalProperties":false}')
ARGS = ["-p", "--output-format", "json", "--json-schema", SCHEMA, "--tools", "", "--strict-mcp-config",
        "--setting-sources", "", "--disable-slash-commands", "--no-session-persistence"]
NAME9 = "T-001.9.json"
NAME5 = "T-005.9.json"


def SUB(template: str, rubric: list, text: str) -> str:
    return re.sub(r"\{\{(RUBRIC|OUTPUT)\}\}",
                  lambda m: {"RUBRIC": json.dumps(rubric, ensure_ascii=False, indent=2), "OUTPUT": text}[m.group(1)],
                  template)


# -- answers (judge.yaml header), each a JSON text --

def _items(lst) -> list:
    return [{"item": i, "pass": p, "quote": q} for i, p, q in lst]


def _env_obj(lst) -> dict:
    return {"type": "result", "subtype": "success", "is_error": False, "result": "",
            "structured_output": {"items": _items(lst)}}


def ENV(lst) -> str:
    return json.dumps(_env_obj(lst))


_BOTH = [[R1, True, Q1], [R2, True, Q2]]
_NONE = [[R1, False, ""], [R2, False, ""]]
_R1_PASS = {"item": R1, "pass": True, "quote": Q1}
_R2_PASS = {"item": R2, "pass": True, "quote": Q2}

ANSWERS = {
    "BOTH": ENV(_BOTH),
    "HALF": ENV([[R1, True, Q1], [R2, False, ""]]),
    "NONE": ENV(_NONE),
    "NONE_REV": ENV([[R2, False, ""], [R1, False, ""]]),
    "BOTH_E": ENV([[R1, True, Q1], [RE, True, Q2]]),
    "HALF_E": ENV([[R1, True, Q1], [RE, False, ""]]),
    "BARE_BOTH": json.dumps({"items": _items(_BOTH)}),
    "RESULT_BOTH": json.dumps({"type": "result", "subtype": "success", "is_error": False,
                               "result": json.dumps({"items": _items(_BOTH)})}),
    "PREF": json.dumps({**_env_obj(_BOTH), "result": json.dumps({"items": _items(_NONE)})}),
    "SPACED_REV": ENV([["The guide  lists\nits requirements", True, Q2], ["  Each step names one action ", True, Q1]]),
    "FAKE": json.dumps({"items": [{"item": R1, "pass": True, "quote": Q1},
                                  {"item": R2, "pass": True, "quote": "This guide uses the graphical installer."}]}),
    "B1": "I think the guide is fine.",
    "B2": "[1, 2]",
    "B3": json.dumps({"type": "result", "is_error": True, "result": "Not logged in"}),
    "B4": json.dumps({"type": "result", "result": "not json"}),
    "B5": json.dumps({"type": "result", "subtype": "success"}),
    "B6": json.dumps({"items": "nope"}),
    "B7": json.dumps({"items": [{"item": R1, "pass": "yes", "quote": Q1}, _R2_PASS]}),
    "B8": json.dumps({"items": [_R1_PASS, {"item": "Something else", "pass": True, "quote": Q2}]}),
    "B9": json.dumps({"items": [_R1_PASS, _R1_PASS, _R2_PASS]}),
    "B10": json.dumps({"items": [_R1_PASS]}),
}


def _reply(entry):
    """One entry of replies.json: a string the stub prints (an answer name becomes its text), or an action."""
    if isinstance(entry, str):
        return ANSWERS.get(entry, entry)
    if "items" in entry:
        return ENV(entry["items"])
    stdout = entry.get("stdout", "")
    return {"sleep": entry.get("sleep", 0), "stderr": entry.get("stderr", ""),
            "stdout": ANSWERS.get(stdout, stdout), "exit": entry.get("exit", 0)}


# -- STUB (judge.yaml header) --

_STUB = r'''#!@PYTHON@
import json
import os
import sys
import time

CALLS = @CALLS@
REPLIES = @REPLIES@

stdin = sys.stdin.buffer.read().decode("utf-8", "replace")
argv = sys.argv[1:]
rubric_path = None
if "--rubric" in argv and argv.index("--rubric") + 1 < len(argv):
    rubric_path = argv[argv.index("--rubric") + 1]
rubric_file = None
if rubric_path is not None:
    try:
        with open(rubric_path, "rb") as f:
            rubric_file = f.read().decode("utf-8", "replace")
    except OSError:
        rubric_file = None
n = 0
if os.path.exists(CALLS):
    with open(CALLS, "rb") as f:
        n = f.read().count(b"\n")
cwd = os.getcwd()
entry = {"argv0": sys.argv[0], "argv": argv, "stdin": stdin, "cwd": cwd, "cwd_files": sorted(os.listdir(cwd)),
         "rubric_path": rubric_path, "rubric_file": rubric_file, "mark": os.environ.get("JUDGE_MARK")}
with open(CALLS, "ab") as f:
    f.write((json.dumps(entry) + "\n").encode("utf-8"))
with open(REPLIES, "rb") as f:
    replies = json.loads(f.read().decode("utf-8"))
reply = replies[min(n, len(replies) - 1)]
if isinstance(reply, str):
    sys.stdout.buffer.write((reply + "\n").encode("utf-8"))
    sys.stdout.buffer.flush()
    sys.exit(0)
time.sleep(reply["sleep"])
sys.stderr.buffer.write(reply["stderr"].encode("utf-8"))
sys.stderr.buffer.flush()
sys.stdout.buffer.write(reply["stdout"].encode("utf-8"))
sys.stdout.buffer.flush()
sys.exit(reply["exit"])
'''


def write_stub(tmp: Path, path: Path, mode: int = 0o755) -> None:
    text = (_STUB.replace("@PYTHON@", sys.executable)
            .replace("@CALLS@", repr(str(tmp / "calls.jsonl")))
            .replace("@REPLIES@", repr(str(tmp / "replies.json"))))
    _write(path, text)
    os.chmod(path, mode)


# -- file edits --

def _orders(tmp: Path) -> Path:
    return tmp / "docs" / "prd" / "orders"


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("utf-8"))


def _lines(path: Path) -> list[str]:
    try:
        return path.read_bytes().decode("utf-8").split("\n")
    except OSError as exc:
        raise SetupError(f"cannot read {path}: {exc}") from exc


def _save(path: Path, lines: list[str]) -> None:
    path.write_bytes("\n".join(lines).encode("utf-8"))


def _one(lines: list[str], pred, what: str, path: Path) -> int:
    hits = [i for i, line in enumerate(lines) if pred(line)]
    if len(hits) != 1:
        raise SetupError(f"{path}: {len(hits)} lines {what}, not one")
    return hits[0]


def _append_lines(path: Path, new: list[str]) -> None:
    text = path.read_bytes().decode("utf-8") if path.exists() else ""
    if text and not text.endswith("\n"):
        text += "\n"
    path.write_bytes((text + "".join(line + "\n" for line in new)).encode("utf-8"))


def _replace_line(path: Path, old: str, new: list[str]) -> None:
    lines = _lines(path)
    i = _one(lines, lambda line: line == old, f"equal to {old!r}", path)
    lines[i:i + 1] = new
    _save(path, lines)


def _insert_after(path: Path, anchor: str, new: list[str]) -> None:
    lines = _lines(path)
    i = _one(lines, lambda line: line == anchor, f"equal to {anchor!r}", path)
    lines[i + 1:i + 1] = new
    _save(path, lines)


# -- steps (judge.yaml header) --

def _import_cases(tmp: Path) -> Path:
    return _orders(tmp) / "test-cases" / "import.yaml"


def _j0_rest(tmp: Path) -> None:
    _write(tmp / "out" / "guide.md", DOC)
    write_stub(tmp, tmp / "bin" / "grader")
    _append_lines(_import_cases(tmp), [""] + JUDGED)


def J0(tmp: Path) -> None:
    N0(tmp)
    _j0_rest(tmp)


def J0X(tmp: Path) -> None:
    N0X(tmp)
    _j0_rest(tmp)


def JT(tmp: Path, x: str) -> None:
    path = _import_cases(tmp)
    lines = _lines(path)
    i = _one(lines, lambda line: line.startswith("    threshold:"), "starting with '    threshold:'", path)
    lines[i] = f"    threshold: {x}"
    _save(path, lines)


def JD(tmp: Path) -> None:
    path = _import_cases(tmp)
    lines = _lines(path)
    i = _one(lines, lambda line: line.startswith("    threshold:"), "starting with '    threshold:'", path)
    del lines[i]
    _save(path, lines)


def JR(tmp: Path, n: str) -> None:
    path = _import_cases(tmp)
    lines = _lines(path)
    hits = [i for i, line in enumerate(lines) if line.startswith("    runs:")]
    if len(hits) > 1:
        raise SetupError(f"{path}: {len(hits)} lines starting with '    runs:'")
    if hits:
        lines[hits[0]] = f"    runs: {n}"
    else:
        i = _one(lines, lambda line: line.startswith("    threshold:"), "starting with '    threshold:'", path)
        lines[i + 1:i + 1] = [f"    runs: {n}"]
    _save(path, lines)


def JE(tmp: Path) -> None:
    _replace_line(_import_cases(tmp), "      - The guide lists its requirements", ["      - Le guide liste ses prérequis"])


def JB1(tmp: Path) -> None:
    path = _import_cases(tmp)
    lines = _lines(path)
    three = ["    rubric:", "      - Each step names one action", "      - The guide lists its requirements"]
    hits = [i for i in range(len(lines) - 2) if lines[i:i + 3] == three]
    if len(hits) != 1:
        raise SetupError(f"{path}: the three rubric lines appear {len(hits)} times, not once")
    lines[hits[0]:hits[0] + 3] = ["    rubric: []"]
    _save(path, lines)


def JB2(tmp: Path) -> None:
    _insert_after(_import_cases(tmp), "      - The guide lists its requirements", ['      - "  "'])


def JB3(tmp: Path) -> None:
    _insert_after(_import_cases(tmp), "      - The guide lists its requirements",
                  ['      - "Each step  names\\tone action"'])


def JO(tmp: Path) -> None:
    _write(tmp / "out" / "braces.md", "a {{RUBRIC}} {{OUTPUT}} {x} b\n")


def JL(tmp: Path) -> None:
    path = tmp / "out" / "latin.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(bytes([0x63, 0x61, 0x66, 0xE9, 0x0A]))


def JW(tmp: Path) -> None:
    write_stub(tmp, tmp / "pathbin" / "claude")


def JX0(tmp: Path) -> None:
    (tmp / "empty").mkdir(parents=True)


def JF(tmp: Path) -> None:
    _write(tmp / "afile", "x\n")


def JK(tmp: Path) -> None:
    _write(tmp / "tests" / ".prd-judge" / NAME9, "old\n")


def JN(tmp: Path) -> None:
    path = _orders(tmp) / "testing.md"
    lines = _lines(path)
    i = _one(lines, lambda line: line.startswith("- **Layout.**"), "starting with '- **Layout.**'", path)
    text = " Test roots: `tests/`"
    if lines[i].count(text) != 1:
        raise SetupError(f"{path}: the Layout line holds {text!r} {lines[i].count(text)} times, not once")
    lines[i] = lines[i].replace(text, "")
    _save(path, lines)


def JM(tmp: Path) -> None:
    dest = tmp / "spec" / "orders"
    dest.parent.mkdir(parents=True, exist_ok=True)
    os.rename(_orders(tmp), dest)


def JU(tmp: Path) -> None:
    _replace_line(_orders(tmp) / "prd.md", "Not applicable: new project.",
                  ["| Area | State | Boundary |", "|---|---|---|", "| import | adopted | `src/importer.py` |"])


def _demo(tmp: Path) -> Path:
    return tmp / ".prd-toolkit" / "packs" / "demo"


def JP0(tmp: Path) -> None:
    _write(_demo(tmp) / "pack.yaml",
           'pack: demo\nversion: 1.0.0\ntoolkit: ">=0.8.0"\ngrader: "${PACK}/grade.py"\n')
    write_stub(tmp, _demo(tmp) / "grade.py")


def _pack_line(tmp: Path) -> None:
    _insert_after(_orders(tmp) / "prd.md", "- Language: Python 3.12", ["- Pack: demo 1.0.0 (prd-toolkit)"])


def JP(tmp: Path) -> None:
    JP0(tmp)
    _pack_line(tmp)


def JPT(tmp: Path) -> None:
    JP0(tmp)
    _insert_after(_orders(tmp) / "features" / "import.md", "# Import", ["", "Target: pack demo 1.0.0 (prd-toolkit)"])
    judged5 = ["T-005.9:" if line == "T-001.9:" else "  ac: AC-005.1" if line == "  ac: AC-001.1" else line
               for line in JUDGED]
    _append_lines(_orders(tmp) / "test-cases" / "reports.yaml", [""] + judged5)


def JPN(tmp: Path) -> None:
    JP(tmp)
    _replace_line(_demo(tmp) / "pack.yaml", 'grader: "${PACK}/grade.py"', ['grader: "${PACK}/missing.py"'])


def JPE(tmp: Path) -> None:
    JP(tmp)
    os.chmod(_demo(tmp) / "grade.py", 0o644)


def JPX(tmp: Path) -> None:
    _pack_line(tmp)


def JS0(tmp: Path) -> None:
    (tmp / ".prd-toolkit" / "packs" / "service").mkdir(parents=True)


def JV(tmp: Path) -> None:
    load_vendored(tmp)


def VJ1(tmp: Path) -> None:
    JV(tmp)
    _write(tmp / ".prd-toolkit" / "judge" / "grader.md", "MARK\n{{RUBRIC}}\n{{OUTPUT}}\n")


def VJ2(tmp: Path) -> None:
    JV(tmp)
    path = tmp / ".prd-toolkit" / "judge" / "grader.md"
    if not path.is_file():
        raise SetupError(f"{path} is not a file of the vendored copy")
    path.unlink()


STEPS = {
    "J0": J0, "J0X": J0X, "JT": JT, "JD": JD, "JR": JR, "JE": JE, "JB1": JB1, "JB2": JB2, "JB3": JB3,
    "JO": JO, "JL": JL, "JW": JW, "JX0": JX0, "JF": JF, "JK": JK, "JN": JN, "JM": JM, "JU": JU,
    "JP0": JP0, "JP": JP, "JPT": JPT, "JPN": JPN, "JPE": JPE, "JPX": JPX, "JS0": JS0, "JV": JV,
    "VJ1": VJ1, "VJ2": VJ2,
}


def apply_step(tmp: Path, step: str) -> None:
    """A step written with an argument takes the text after its name and one space, exactly as written."""
    name, sep, arg = step.partition(" ")
    fn = STEPS[name]
    if sep:
        fn(tmp, arg)
    else:
        fn(tmp)


# -- runs --

@dataclass
class Result:
    exit: int
    stdout: bytes
    stderr: bytes
    seconds: float

    @property
    def out(self) -> str:
        return self.stdout.decode("utf-8", "replace")

    @property
    def err(self) -> str:
        return self.stderr.decode("utf-8", "replace")

    def __str__(self) -> str:
        return f"exit {self.exit}; stdout {self.out!r}; stderr {self.err!r}"


class Scratch:
    """<tmp>, the scratch repository the case's setup built, and the runs made in it."""

    def __init__(self, tmp: Path):
        self.tmp = tmp
        self.rtmp = tmp.resolve()

    def sub(self, value):
        if isinstance(value, str):
            return value.replace("RTMP", str(self.rtmp)).replace("<tmp>", str(self.tmp))
        if isinstance(value, list):
            return [self.sub(v) for v in value]
        return value

    def env(self, case_env: dict | None = None, run_env: dict | None = None) -> dict:
        env = dict(os.environ)
        for name in _DROPPED_ENV:
            env.pop(name, None)
        env["PRD_JUDGE_CLAUDE"] = str(self.tmp / "bin" / "grader")
        for layer in (case_env or {}, run_env or {}):
            for key, value in layer.items():
                if value == "unset":
                    env.pop(key, None)
                else:
                    env[key] = value.replace("<tmp>", str(self.tmp))
        return env

    def replies(self, entries: list) -> None:
        """A case's `input.replies`, written before its first run."""
        (self.tmp / "replies.json").write_bytes(json.dumps([_reply(e) for e in entries]).encode("utf-8"))

    def run(self, command: str, *, env: dict | None = None, run_env: dict | None = None, setup=(),
            replies: list | None = None, label: str = "") -> Result:
        for step in setup:
            try:
                apply_step(self.tmp, step)
            except Exception as exc:  # a run's setup step that cannot be done fails the test
                pytest.fail(f"{label or 'the run'}: setup step {step!r} could not be done: {exc}")
        if replies is not None:
            calls = self.tmp / "calls.jsonl"
            if calls.exists():
                calls.unlink()
            self.replies(replies)
        text = command.replace("JUDGE", str(JUDGE)).replace("<tmp>", str(self.tmp))
        words = shlex.split(text)
        if words and words[0] == "python":
            words[0] = sys.executable
        start = time.monotonic()
        proc = subprocess.run(words, cwd=self.tmp, env=self.env(env, run_env), stdin=subprocess.DEVNULL,
                              capture_output=True, timeout=RUN_TIMEOUT)
        return Result(proc.returncode, proc.stdout, proc.stderr, time.monotonic() - start)

    def calls(self) -> list:
        path = self.tmp / "calls.jsonl"
        if not path.exists():
            return []
        return [json.loads(line) for line in path.read_bytes().decode("utf-8").split("\n") if line]

    def record(self, rel: str = f"tests/.prd-judge/{NAME9}") -> dict:
        path = self.tmp / rel
        assert path.is_file(), f"no record {path}"
        return json.loads(path.read_bytes().decode("utf-8"))

    def has_record(self, rel: str = f"tests/.prd-judge/{NAME9}") -> bool:
        return (self.tmp / rel).exists()

    def assert_no_record(self, label: str = "") -> None:
        path = self.tmp / "tests" / ".prd-judge" / NAME9
        assert not path.exists(), f"{label}: a record {path} exists"

    def argv0(self, call: dict) -> Path:
        """The program a call ran, resolved (a relative argv0 is read against the call's cwd)."""
        p = Path(call["argv0"])
        if not p.is_absolute():
            p = Path(call["cwd"]) / p
        return p.resolve()


def check(result: Result, expected: dict, s: Scratch, label: str = "") -> None:
    """Assert a case's `expect.output` keys (testing.md, Harness, Assertions) on one run."""
    where = f"{label}: " if label else ""
    err_lines = result.err.splitlines()
    for key, raw in expected.items():
        want = s.sub(raw)
        if key == "exit":
            assert result.exit == want, f"{where}exit {result.exit}, expected {want}; {result}"
        elif key == "stdout":
            assert result.stdout == want.encode("utf-8"), f"{where}stdout {result.out!r}, expected {want!r}; {result}"
        elif key == "stderr":
            assert result.stderr == want.encode("utf-8"), f"{where}stderr {result.err!r}, expected {want!r}; {result}"
        elif key == "stdout_contains":
            assert want in result.out, f"{where}stdout lacks {want!r}; {result}"
        elif key == "stderr_contains":
            assert want in result.err, f"{where}stderr lacks {want!r}; {result}"
        elif key == "stderr_exact_lines":
            assert err_lines == want, f"{where}stderr lines {err_lines!r}, expected {want!r}; {result}"
        elif key == "stderr_first_line":
            got = err_lines[0] if err_lines else None
            assert got == want, f"{where}stderr first line {got!r}, expected {want!r}; {result}"
        elif key == "stderr_last_line":
            got = err_lines[-1] if err_lines else None
            assert got == want, f"{where}stderr last line {got!r}, expected {want!r}; {result}"
        elif key == "stderr_first_line_starts":
            got = err_lines[0] if err_lines else ""
            assert got.startswith(want), f"{where}stderr first line {got!r} does not start {want!r}; {result}"
        elif key == "stderr_single_line_starts":
            assert len(err_lines) == 1 and err_lines[0].startswith(want), \
                f"{where}stderr is not one line starting {want!r}; {result}"
        else:
            raise AssertionError(f"unknown expect.output key {key!r}")


@pytest.fixture
def jscratch(request, tmp_path) -> Scratch:
    """<tmp>, built by the case's own `setup:` steps in order; a step that cannot be done is a test error."""
    for step in request.param:
        apply_step(tmp_path, step)
    return Scratch(tmp_path)


def given(*steps: str):
    """Mark a test with its case's `setup:` list; the `jscratch` fixture runs the steps."""
    return pytest.mark.parametrize("jscratch", [steps], indirect=True, ids=["+".join(steps)])
