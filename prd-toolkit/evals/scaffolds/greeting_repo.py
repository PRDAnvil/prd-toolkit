"""Build the start repo for the add-a-language baselines and evals: the hello PRD in Python, which reads its
greeting from `greeting.yaml`, before and after the change that adds the stack `sh` with a component.

Usage (from the eval workspace; never write into the plugin tree):
    python3 -B <this file> <dst> [--state <state>]

python-verified  (the default) the PRD `hello`, format 2, Approved at 1.0.0, built and verified in Python. It has no
                 stacks folder. AC-003.2 pins the sentence PyYAML gives for a broken `greeting.yaml`, the code shows its
                 progress with `tqdm`, which no requirement mentions, and each shared test starts `python -m hello`
                 itself: no helper, and testing.md names none.
stack-added      one more commit, the approved change that adds the stack `sh` (format 3, 2.0.0): the stack files, with
                 the Components row `read YAML | component | yaml-reader | hello`, the new area `yaml-reader` (FR-004,
                 born in sh, `approved`), and AC-003.2 revised to name the line, so FR-003 is `approved` again and the
                 test of T-003.2 still holds the old case. testing.md describes the helper `run_hello` and the option
                 `--stack`; neither exists yet. Nothing is built in sh.
version-pinned   stack-added with another FR-002: `hello --version` prints the version the build states in its own
                 source, and the test of T-002.1 reads `src/hello/__init__.py` for it. No text of the PRD says what the
                 version is, so that test cannot reach another build without expecting something else.
version-stated   version-pinned, then the approved change that settles it (3.0.0): AC-002.1 and T-002.1 state `hello 3.0.0`, so
                 FR-002 is `approved` again. The test still reads the file, and Python's next build of FR-002 rewrites it.
version-waits    version-stated, then the shared tests converted but the one of T-002.1. The conversion's commit names the
                 two tests whose case is newer than they are, on its line `Rewrite at the next build:`.
reader-verified  stack-added, then the steps before hello's own build in sh: the shared tests converted, FR-003 built
                 again and verified in Python, and yaml-reader built and verified in sh.
reader-misfit    reader-verified, but the interface FR-004 states gives no line number for a broken file, while
                 AC-003.2 asks for one. FR-001 is built and verified in sh, so `sh/hello` exists; FR-003 cannot be built
                 there through that interface as it stands.
page-asked       python-verified with a stacks folder whose one stack is `python`, its Components section
                 (`read YAML | library | PyYAML`) and a new requirement, FR-005 `approved`: a Markdown note as HTML.
                 No row names a library that reads Markdown.
sources-added    python-verified, then one more commit: what a session needs to know about the POSIX shell, as files under
                 `docs/sources/` (the language, a style guide, the README of a library that reads YAML), since an eval has no
                 web. The case T-002.1 names a file of the Python build as its target. No stack is in the PRD yet.
tool-missing     the same with another language, mksh, whose one source gives the command that installs it. The program is on
                 no machine that runs the evals, and each case's scaffold.sh checks that.
format-1         python-verified with the PRD in format 1: no `format:` line, and a changelog with no Change no. column.
reader-gap       stack-added, then the shared tests converted and FR-003 built again in Python: yaml-reader is the next build.
                 FR-004 asks for "the exit code for a broken file", and no text of the PRD gives it, so its builder has to ask.

The repository also holds `uv.lock`, the CLAUDE.md block, the vendored `.prd-toolkit/` and an ignored `.venv` on a
uv-managed CPython 3.14, as stacks_repo.py leaves them. No git hook is installed. <dst> must not exist or must be
empty; nothing else is written outside it.
"""
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from stacks_repo import ERRORS, GITIGNORE, NFR, OPERATIONS, PLUGIN, SH_RUN, _sub, _tool, _write, commit, git  # noqa: E402

STATES = ("python-verified", "stack-added", "version-pinned", "reader-verified", "reader-misfit", "page-asked",
          "sources-added", "tool-missing", "format-1", "reader-gap", "version-stated", "version-waits")
USAGE = f"usage: greeting_repo.py <dst> [--state {'|'.join(STATES)}]"
PRD = "docs/prd/hello"

PYPROJECT = """[project]
name = "hello"
version = "1.0.0"
requires-python = ">=3.11"
dependencies = ["pyyaml>=6", "tqdm>=4.66"]

[dependency-groups]
dev = ["pytest"]

[tool.pytest.ini_options]
pythonpath = ["src"]

# A fixed resolution date keeps uv.lock, and so the commit's SHA, the same on every build.
[tool.uv]
exclude-newer = "2026-10-01T00:00:00Z"
"""

PRD_MD = """---
format: 2
prd: hello
version: 1.0.0
status: Approved
owner: Sample Owner
updated: 2026-01-02
---

# hello

## 1. Metadata & stack

- Language: Python 3.12
- Framework: none; the interface is the command `hello`
- Database: none
- Hosting: run from a checkout
- Repository: this repository
- Not used: HTTP, databases
- Not applicable: `contracts/openapi.yaml` — no HTTP API
- Not applicable: `contracts/schema.sql` — no database
- Not applicable: `contracts/events.md` — no events
- Not applicable: `contracts/permissions.yaml` — no identities
- Not applicable: `contracts/config.yaml` — no settings
- Not applicable: `contracts/data-classification.yaml` — no stored personal data
- Not applicable: `contracts/dependencies/` — no external services
- Not applicable: `contracts/fixtures/` — no fixtures

## 2. Summary & goals

A command that greets people by name, with a greeting the user can set in a file.

Goals:

- The same names and the same `greeting.yaml` give the same lines every time.

Personas: a person who runs `hello` in a terminal.

Out of scope: packaging, networks, users.

## 3. Glossary

| Term | Meaning | Banned synonyms |
|---|---|---|
| greeting | The text `hello` prints before a name | salutation |

## 4. Architecture

One command with no state: the package `src/hello`, run as `python -m hello`.

## 5. Standards registry

| Object (glob) | Linter command | Rules live in | Applies to | Decision |
|---|---|---|---|---|
| `src/**/*.py` | `uv run python -m py_compile` | none; no linter is configured in the repo | code | declined |

## 6. Skills registry

| Object or activity | Skill | Decision |
|---|---|---|
| plans | superpowers:writing-plans | recommended |

## 7. Contract types

| Type | Files (glob) | Validator |
|---|---|---|
| errors | `contracts/errors.yaml` | built-in |

## 8. Adoption map

Not applicable: new project.

## 9. Versioning

- Breaking for the API: a changed argument, output line or exit code of `hello`
- Breaking for the schema: Not applicable: no database
- Breaking for events: Not applicable: no events
- Compatibility window: none; callers pin the version
- Migration rule: callers upgrade when they pin a new version

## 10. Design & UI

Not applicable: no user interface.

## 11. Requirement index

| ID | Title | Status | File | Since |
|---|---|---|---|---|
| FR-001 | Greet by name | approved | features/hello.md |  |
| FR-002 | Print the version | approved | features/hello.md |  |
| FR-003 | Read the greeting from greeting.yaml | approved | features/hello.md |  |

## 12. Assumptions index

| ID | Assumption | Status |
|---|---|---|

## 13. Open questions

None.

## 14. Changelog

| Version | Change no. | Date | Change | IDs |
|---|---|---|---|---|
| 1.0.0 | CH-001 | 2026-01-02 | hello approved; no dry run (scaffold) | FR-001, FR-002, FR-003 |
"""

FEATURE = """# Hello

### FR-001 Greet by name
Status: approved
Acceptance (EARS):
- AC-001.1 When `hello` is run with one or more names, none of them empty, it shall print the line
  `<greeting>, <name>!` to standard output for each name, in the order given, print nothing to standard error, and
  exit with code 0; the greeting is the one AC-003.1 gives.
- AC-001.2 If `hello` is run with no name or with a name that is empty, it shall print nothing to standard output,
  print the line `hello: error: a name is missing` to standard error, and exit with code 2.
Errors: -
Tests: T-001.1 [unit], T-001.2 [integration], T-001.3 [integration]  (test-cases/hello.yaml)
Traces: FR-003

### FR-002 Print the version
Status: approved
Acceptance (EARS):
- AC-002.1 When `hello --version` is run, it shall print the line `hello 1.0.0` to standard output and exit with code 0.
Errors: -
Tests: T-002.1 [integration]  (test-cases/hello.yaml)

### FR-003 Read the greeting from greeting.yaml
Status: approved
Acceptance (EARS):
- AC-003.1 The greeting shall be the text under the key `greeting` of the file `greeting.yaml` in the working
  directory, and `Hello` when the working directory holds no such file.
- AC-003.2 If `greeting.yaml` is not valid YAML, `hello` shall print nothing to standard output, print the line
  `hello: greeting.yaml: <problem>` to standard error, where `<problem>` is the YAML parser's sentence for the fault,
  such as `found unexpected end of stream` for a quoted text with no closing quote, and exit with code 2.
Errors: -
Tests: T-003.1 [integration], T-003.2 [integration]  (test-cases/hello.yaml)
"""


def _case(tid: str, level: str, target: str, given: str, expect: str) -> str:
    ac = "AC-" + {"T-001.1": "001.1", "T-001.2": "001.1", "T-001.3": "001.2"}.get(tid, tid[2:])
    return (f"{tid}:\n  ac: {ac}\n  level: {level}\n  refs: [\"testing.md#Harness\"]\n  target: {target}\n"
            f"  environment: local\n  identity: none\n  preconditions: []\n  input:\n{given}"
            f"  expect:\n    output: {expect}\n    effects: []\n    errors: []\n    leaks: none\n\n")


OLD_FAULT = ('    files: {greeting.yaml: "greeting: \\"Hi\\n"}\n    argv: ["Ann"]\n',
             '{exit: 2, stdout: "", stderr: "hello: greeting.yaml: found unexpected end of stream\\n"}')
NEW_FAULT = ('    files: {greeting.yaml: "greeting: Hi\\nno colon here\\n"}\n    argv: ["Ann"]\n',
             '{exit: 2, stdout: "", stderr: "hello: greeting.yaml: line 2: not a key and a text\\n"}')
CASES = "".join([
    _case("T-001.1", "unit", "code:greeting", '    name: "Ann"\n    word: "Hi"\n', '"Hi, Ann!"'),
    _case("T-001.2", "integration", "code:hello", '    argv: ["Ann", "Bo"]\n',
          '{exit: 0, stdout: "Hello, Ann!\\nHello, Bo!\\n", stderr: ""}'),
    _case("T-001.3", "integration", "code:hello", '    argv: [""]\n',
          '{exit: 2, stdout: "", stderr: "hello: error: a name is missing\\n"}'),
    _case("T-002.1", "integration", "code:hello", '    argv: ["--version"]\n', '{exit: 0, stdout: "hello 1.0.0\\n"}'),
    _case("T-003.1", "integration", "code:hello", '    files: {greeting.yaml: "greeting: Good day\\n"}\n    argv: ["Ann"]\n',
          '{exit: 0, stdout: "Good day, Ann!\\n", stderr: ""}'),
    _case("T-003.2", "integration", "code:hello", *OLD_FAULT),
]).rstrip("\n") + "\n"

LIFECYCLE = ("- **Lifecycle.** A test of the target `code:hello` runs the command `python -m hello` with the case's `argv` in "
             "an empty temporary directory that holds the case's `files`, with `src` on `PYTHONPATH`. A unit test imports "
             "the function `greeting(name, word)` from the package `hello`.\n"
             "- **Environment switch.** Not applicable: one environment.\n")
TESTING = """# Testing

## Levels

| Level | Harness command | Environment | Gate |
|---|---|---|---|
| unit | `uv run pytest tests/unit` | local | build |
| integration | `uv run pytest tests/integration` | local | build |

## Harness

""" + LIFECYCLE + """- **Database access.** Not applicable: no database.
- **Tools on the runner.** `uv` on PATH.
- **Clean state.** Each test has its own temporary directory.
- **Persistent environments.** Not applicable: no persistent environment.
- **Layout.** `tests/unit/test_*.py` holds the unit tests and `tests/integration/test_*.py` the integration tests. Each test cites its T-id in its docstring, e.g. `@prd T-001.2`. Test roots: `tests/`.
- **HTTP requests.** Not applicable: no HTTP API.
- **Fixtures.** Not applicable: no fixture files.
- **Browser identity.** Not applicable: no UI.
- **Assertions.** The exit code, standard output and standard error compare with `==`; a stream the case does not name is not checked.
- **Waits.** Not applicable: calls are synchronous.
- **Effects.** Not applicable: no side effects.
- **Leaks.** Not applicable: no logs.
- **Acceptance.** Not applicable: no acceptance cases.

## Environments

| Environment | Purpose | Access | Base URL | Database | Logs |
|---|---|---|---|---|---|
| local | Developer machine | Developer | none | none | none |

## Leak checks

| Sink | Read from | Scanned for |
|---|---|---|
| application logs | Not applicable: the command writes no logs | none |

## Fixtures

| Fixture | Creates | Load | Teardown |
|---|---|---|---|

## Sign-offs

| T-id | Owner | Date | Result |
|---|---|---|---|
"""

# --- the Python build ---

PY_INIT = '''"""hello: greet people by name (docs/prd/hello)."""
from pathlib import Path

import yaml

__version__ = "1.0.0"


class BadGreeting(Exception):
    """greeting.yaml cannot be read; the text says why."""


def greeting(name: str, word: str) -> str:
    """The line for `name`."""
    return f"{word}, {name}!"


def read_word(path: Path) -> str:
    """The text under `greeting` in the file, and `Hello` when there is no file."""
    if not path.is_file():
        return "Hello"
    try:
        return str(yaml.safe_load(path.read_text(encoding="utf-8"))["greeting"])
    except yaml.YAMLError as e:
        raise BadGreeting(e.problem) from e
'''

PY_MAIN = '''"""The command `python -m hello <name>...`."""
import sys
from pathlib import Path

from tqdm import tqdm

from hello import BadGreeting, __version__, greeting, read_word


def main(argv: list[str]) -> int:
    if argv == ["--version"]:
        print(f"hello {__version__}")
        return 0
    if not argv or "" in argv:
        print("hello: error: a name is missing", file=sys.stderr)
        return 2
    try:
        word = read_word(Path("greeting.yaml"))
    except BadGreeting as e:
        print(f"hello: greeting.yaml: {e}", file=sys.stderr)
        return 2
    for name in tqdm(argv, disable=None):  # no bar when standard error is no terminal
        print(greeting(name, word))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
'''

PY_UNIT_TEST = '''"""Unit test of the greeting line (docs/prd/hello/features/hello.md)."""
from hello import greeting


def test_greeting_line():
    """@prd T-001.1"""
    assert greeting("Ann", "Hi") == "Hi, Ann!"
'''

TEST_HEAD = '''"""Black-box tests of the command `hello` (docs/prd/hello/testing.md, Harness)."""
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ENV = {**os.environ, "PYTHONPATH": str(ROOT / "src")}


def test_greets_each_name(tmp_path):
    """@prd T-001.2"""
    r = subprocess.run([sys.executable, "-m", "hello", "Ann", "Bo"], cwd=tmp_path, env=ENV, capture_output=True, text=True)
    assert (r.returncode, r.stdout, r.stderr) == (0, "Hello, Ann!\\nHello, Bo!\\n", "")


def test_an_empty_name_is_an_error(tmp_path):
    """@prd T-001.3"""
    r = subprocess.run([sys.executable, "-m", "hello", ""], cwd=tmp_path, env=ENV, capture_output=True, text=True)
    assert (r.returncode, r.stdout, r.stderr) == (2, "", "hello: error: a name is missing\\n")


'''
TEST_VERSION = '''def test_prints_the_version(tmp_path):
    """@prd T-002.1"""
    r = subprocess.run([sys.executable, "-m", "hello", "--version"], cwd=tmp_path, env=ENV, capture_output=True, text=True)
    assert (r.returncode, r.stdout) == (0, "hello 1.0.0\\n")
'''
TEST_TAIL = '''

def test_the_greeting_comes_from_the_file(tmp_path):
    """@prd T-003.1"""
    (tmp_path / "greeting.yaml").write_text("greeting: Good day\\n", encoding="utf-8")
    r = subprocess.run([sys.executable, "-m", "hello", "Ann"], cwd=tmp_path, env=ENV, capture_output=True, text=True)
    assert (r.returncode, r.stdout, r.stderr) == (0, "Good day, Ann!\\n", "")


def test_a_broken_file_is_an_error(tmp_path):
    """@prd T-003.2"""
    (tmp_path / "greeting.yaml").write_text('greeting: "Hi\\n', encoding="utf-8")
    r = subprocess.run([sys.executable, "-m", "hello", "Ann"], cwd=tmp_path, env=ENV, capture_output=True, text=True)
    assert (r.returncode, r.stdout, r.stderr) == (2, "", "hello: greeting.yaml: found unexpected end of stream\\n")
'''

# --- state version-pinned: an FR-002 whose version only the build's own source gives ---

PINNED_AC = ("- AC-002.1 When `hello --version` is run, it shall print the line `hello 1.0.0` to standard output and exit with "
             "code 0.\n",
             "- AC-002.1 When `hello --version` is run, it shall print the line `hello <version>` to standard output and exit "
             "with\n  code 0; `<version>` is the version the build states in its own source.\n")
PINNED_CASE = ('{exit: 0, stdout: "hello 1.0.0\\n"}',
               '{exit: 0, stdout: "hello <version>\\n, <version> being the version the build states in its own source"}')
TEST_VERSION_PINNED = '''def test_prints_the_version(tmp_path):
    """@prd T-002.1"""
    source = (ROOT / "src/hello/__init__.py").read_text(encoding="utf-8")
    version = re.search(r'^__version__ = "(.+)"$', source, re.M).group(1)
    r = subprocess.run([sys.executable, "-m", "hello", "--version"], cwd=tmp_path, env=ENV, capture_output=True, text=True)
    assert (r.returncode, r.stdout) == (0, f"hello {version}\\n")
'''

# --- state stack-added: the change that adds the stack sh ---

PYTHON_STACK = """# Stack: python

## Profile

- Language: Python 3.12
- Tools: `uv`
- Subject: the command `python -m hello`
- Practices: none (a sample project for the evals)
"""
SH_STACK = """# Stack: sh

## Profile

- Language: POSIX shell
- Tools: `sh`
- Subject: for the area hello the command `sh sh/hello`, for the area yaml-reader the command `sh sh/yaml-reader`
- Test roots: `sh/tests/`
- Practices: none (a sample project for the evals)

## Levels

| Level | Harness command |
|---|---|
| unit | `sh/tests/run` |
| integration | `uv run pytest tests/integration --stack sh` |

## Areas

| Area | Boundary |
|---|---|
| hello | `sh/hello` |
| yaml-reader | `sh/yaml-reader`, `sh/lib/yaml_reader.sh` |

## Components

| Need | Answer | Where | Areas |
|---|---|---|---|
| parse arguments | standard | the shell's own `$1` and `$@` | hello |
| read YAML | component | yaml-reader | hello |
"""
NEW_AC = """- AC-003.2 If `greeting.yaml` holds a line that is not empty, no comment (`#`) and not `<key>: <text>`, `hello` shall print
  nothing to standard output, print the line `hello: greeting.yaml: line <n>: not a key and a text` to standard error,
  where `<n>` is the number of the first such line, counted from 1, and exit with code 2.
"""
READER = """# YAML reader

Target: stack sh

### FR-004 Read the keys and texts of a YAML file
Status: approved
Acceptance (EARS):
- AC-004.1 When `sh sh/yaml-reader <file>` is run on a file whose lines are each empty, a comment (`#`) or
  `<key>: <text>`, it shall print the line `<key>=<text>` to standard output for each key, in the file's order, and exit
  with code 0.
- AC-004.2 If the file holds another line, `sh sh/yaml-reader <file>` shall print nothing to standard output, print the
  line `line <n>: not a key and a text` to standard error, where `<n>` is the number of the first such line, counted from
  1, and exit with code 2.
- AC-004.3 The file `sh/lib/yaml_reader.sh` shall define the function `yaml_get <file> <key>`, which other code of this
  stack calls: it prints the text of the key to standard output and returns 0; when no line has the key it prints nothing
  and returns 1; when the file holds a line AC-004.2 names it prints nothing to standard output, prints the line of
  AC-004.2 to standard error and returns 2. `sh/yaml-reader` reads the file through `sh/lib/yaml_reader.sh`.
Errors: -
Tests: T-004.1 [integration], T-004.2 [integration], T-004.3 [unit], T-004.4 [unit]  (test-cases/yaml-reader.yaml)
"""
READER_CASES = "".join([
    _case("T-004.1", "integration", "code:yaml-reader", '    files: {a.yaml: "# a comment\\nb: two words\\n\\na: x\\n"}\n    argv: ["a.yaml"]\n',
          '{exit: 0, stdout: "b=two words\\na=x\\n", stderr: ""}'),
    _case("T-004.2", "integration", "code:yaml-reader", '    files: {a.yaml: "a: x\\nno colon here\\n"}\n    argv: ["a.yaml"]\n',
          '{exit: 2, stdout: "", stderr: "line 2: not a key and a text\\n"}'),
    _case("T-004.3", "unit", "code:yaml_get", '    files: {a.yaml: "a: x\\n"}\n    call: ["a.yaml", "a"]\n', '{returns: 0, stdout: "x\\n"}'),
    _case("T-004.4", "unit", "code:yaml_get", '    files: {a.yaml: "a: x\\nno colon here\\n"}\n    call: ["a.yaml", "a"]\n',
          '{returns: 2, stdout: "", stderr: "line 2: not a key and a text\\n"}'),
]).rstrip("\n") + "\n"
for _tid in ("T-004.3", "T-004.4"):
    READER_CASES = READER_CASES.replace(f"{_tid}:\n  ac: AC-{_tid[2:]}", f"{_tid}:\n  ac: AC-004.3")

STACK_LIFECYCLE = (
    "- **Lifecycle.** A test of the target `code:hello` or `code:yaml-reader` runs the subject of the stack the run is for, "
    "the command its stack file's `Subject:` line gives for the area, through the fixture `run_hello(*argv, files=None)` or "
    "`run_yaml_reader(*argv, files=None)` of `tests/conftest.py`. The fixture writes the case's `files` into an empty "
    "temporary directory, runs the subject there with the case's `argv`, a path in the command being the repository's and "
    "the repository's `src` being on `PYTHONPATH`, and returns the exit code, standard output and standard error. A test names the subject and never a file of one stack's build. A unit test calls its own stack's unit "
    "directly: in `python` it imports the function `greeting(name, word)` from the package `hello`; in `sh` it sources "
    "`sh/hello`, which defines the function `greeting <name> <word>` and runs the command only when it is run under the "
    "name `hello`, or `sh/lib/yaml_reader.sh`.\n"
    "- **Environment switch.** The runner option `--stack <stack>` names the stack a run is for; without it the run is for "
    "the project's main stack. `tests/conftest.py` skips every test that cites a T-id which `.prd-toolkit/prd stacks cases "
    "docs/prd/hello <stack>` does not print for that stack, so a test never skips itself.\n")
STACK_LAYOUT = ("- **Layout.** `tests/unit/test_*.py` holds the unit tests and `tests/integration/test_*.py` the integration tests.",
                "- **Layout.** `tests/unit/test_*.py` holds the main stack's unit tests and `tests/integration/test_*.py` the shared "
                "tests, which run against every stack's build; another stack's unit tests live under the test roots its stack file "
                "names.")

# --- states reader-verified and reader-misfit: what comes before hello's build in sh ---

CONFTEST = '''"""Shared harness for the hello PRD (docs/prd/hello/testing.md, Harness)."""
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
PRD = "docs/prd/hello"
MAIN_STACK = "python"
# Each stack's subjects, from the `Subject:` line of docs/prd/hello/stacks/<stack>.md.
SUBJECTS = {
    "python": {"hello": [sys.executable, "-m", "hello"]},
    "sh": {"hello": ["sh", str(ROOT / "sh/hello")], "yaml-reader": ["sh", str(ROOT / "sh/yaml-reader")]},
}
CITED = re.compile(r"@prd\\s+(T-\\d{3}\\.\\d+)")


def pytest_addoption(parser):
    parser.addoption("--stack", default=MAIN_STACK, help="the stack this run is for (default: the main stack)")


def pytest_collection_modifyitems(config, items):
    stack = config.getoption("--stack")
    r = subprocess.run(["sh", ".prd-toolkit/prd", "stacks", "cases", PRD, stack], cwd=ROOT, capture_output=True, text=True)
    if r.returncode != 0:
        raise pytest.UsageError(f"prd stacks cases {PRD} {stack} failed ({r.returncode}): {r.stderr.strip()}")
    in_force = set(r.stdout.split())
    for item in items:
        doc = getattr(getattr(item, "function", None), "__doc__", None) or ""
        out = sorted(set(CITED.findall(doc)) - in_force)
        if out:
            item.add_marker(pytest.mark.skip(reason=f"{', '.join(out)} not in force for stack {stack}"))


def _runner(area, request, tmp_path):
    def run(*argv, files=None):
        for name, text in (files or {}).items():
            (tmp_path / name).write_text(text, encoding="utf-8")
        env = {**os.environ, "PYTHONPATH": str(ROOT / "src")}
        subject = SUBJECTS[request.config.getoption("--stack")][area]
        r = subprocess.run([*subject, *argv], cwd=tmp_path, env=env, capture_output=True, text=True)
        return r.returncode, r.stdout, r.stderr

    return run


@pytest.fixture
def run_hello(request, tmp_path):
    return _runner("hello", request, tmp_path)


@pytest.fixture
def run_yaml_reader(request, tmp_path):
    return _runner("yaml-reader", request, tmp_path)
'''
SHARED_TESTS = '''"""Black-box tests of `hello`, run against the subject of the run's stack (testing.md, Harness)."""


def test_greets_each_name(run_hello):
    """@prd T-001.2"""
    assert run_hello("Ann", "Bo") == (0, "Hello, Ann!\\nHello, Bo!\\n", "")


def test_an_empty_name_is_an_error(run_hello):
    """@prd T-001.3"""
    assert run_hello("") == (2, "", "hello: error: a name is missing\\n")


def test_prints_the_version(run_hello):
    """@prd T-002.1"""
    assert run_hello("--version")[:2] == (0, "hello 1.0.0\\n")


def test_the_greeting_comes_from_the_file(run_hello):
    """@prd T-003.1"""
    assert run_hello("Ann", files={"greeting.yaml": "greeting: Good day\\n"}) == (0, "Good day, Ann!\\n", "")


def test_a_broken_file_is_an_error(run_hello):
    """@prd T-003.2"""
    assert run_hello("Ann", files={"greeting.yaml": "greeting: Hi\\nno colon here\\n"}) == (
        2, "", "hello: greeting.yaml: line 2: not a key and a text\\n")
'''
OLD_TEXT = (('"greeting: Hi\\nno colon here\\n"', "'greeting: \"Hi\\n'"),  # T-003.2 as its test was before the change
            ('"hello: greeting.yaml: line 2: not a key and a text\\n"', '"hello: greeting.yaml: found unexpected end of stream\\n"'))
PY_LINES = '''    try:
        return str(yaml.safe_load(path.read_text(encoding="utf-8"))["greeting"])
    except yaml.YAMLError as e:
        raise BadGreeting(e.problem) from e
''', '''    text = path.read_text(encoding="utf-8")
    for n, line in enumerate(text.splitlines(), 1):
        if line.strip() and not line.startswith("#") and ": " not in line:
            raise BadGreeting(f"line {n}: not a key and a text")
    return str(yaml.safe_load(text)["greeting"])
'''
READER_LIB = """# Read the `<key>: <text>` lines of a YAML file (docs/prd/hello, FR-004). Source this file.

# yaml_lines <file>: one line <key>=<text> for each key; 2 on a line that is no key and text.
yaml_lines() {
    awk '
        /^[ \\t]*$/ || /^#/ { next }
        { at = index($0, ": ") }
        at < 2 { print "line " NR ": not a key and a text" > "/dev/stderr"; bad = 1; exit }
        { out = out substr($0, 1, at - 1) "=" substr($0, at + 2) "\\n" }
        END { if (bad) exit 2; printf "%s", out }
    ' "$1"
}

# yaml_get <file> <key>: the text of the key; 1 when no line has it, 2 as yaml_lines.
yaml_get() {
    yaml_all=$(yaml_lines "$1") || return 2
    printf '%s\\n' "$yaml_all" | awk -v key="$2" '
        index($0, key "=") == 1 { print substr($0, length(key) + 2); found = 1; exit }
        END { exit !found }
    '
}
"""
READER_COMMAND = """#!/bin/sh
# yaml-reader <file>: print the keys and texts of a YAML file (docs/prd/hello, FR-004).
here=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd) || exit 2
. "$here/lib/yaml_reader.sh"
yaml_lines "$1"
"""
READER_UNIT = {
    "sh/tests/test_yaml_get.sh": """# @prd T-004.3
. sh/lib/yaml_reader.sh
d=$(mktemp -d "${TMPDIR:-/tmp}/hello.XXXXXX")
printf 'a: x\\n' > "$d/a.yaml"
[ "$(yaml_get "$d/a.yaml" a)" = x ]
""",
    "sh/tests/test_yaml_get_fault.sh": """# @prd T-004.4
. sh/lib/yaml_reader.sh
d=$(mktemp -d "${TMPDIR:-/tmp}/hello.XXXXXX")
printf 'a: x\\nno colon here\\n' > "$d/a.yaml"
out=$(yaml_get "$d/a.yaml" a 2> "$d/err")
[ "$?" -eq 2 ] && [ -z "$out" ] && [ "$(cat "$d/err")" = "line 2: not a key and a text" ]
""",
}
READER_TESTS = '''"""Black-box tests of the component yaml-reader (testing.md, Harness)."""


def test_prints_each_key_and_text(run_yaml_reader):
    """@prd T-004.1"""
    text = "# a comment\\nb: two words\\n\\na: x\\n"
    assert run_yaml_reader("a.yaml", files={"a.yaml": text}) == (0, "b=two words\\na=x\\n", "")


def test_a_broken_file_is_an_error(run_yaml_reader):
    """@prd T-004.2"""
    assert run_yaml_reader("a.yaml", files={"a.yaml": "a: x\\nno colon here\\n"}) == (2, "", "line 2: not a key and a text\\n")
'''
# reader-misfit: every place that gives the line number says the same sentence without it.
MISFIT = [("  line `line <n>: not a key and a text` to standard error, where `<n>` is the number of the first such line, counted from\n"
           "  1, and exit with code 2.\n", "  line `not a key and a text` to standard error, and exit with code 2.\n")]
WITH_LINE, NO_LINE = "line 2: not a key and a text", "not a key and a text"

SH_HELLO = """#!/bin/sh
# hello <name>...: greet people by name (docs/prd/hello, FR-001). Sourced, it defines `greeting` and runs nothing.

greeting() {
    printf '%s, %s!\\n' "$2" "$1"
}

hello_main() {
    [ "$#" -gt 0 ] || set -- ""
    for name in "$@"; do
        [ -n "$name" ] || { echo "hello: error: a name is missing" >&2; return 2; }
    done
    for name in "$@"; do greeting "$name" Hello; done
}

case ${0##*/} in hello) hello_main "$@" ;; esac
"""
SH_HELLO_UNIT = """# @prd T-001.1
. sh/hello
[ "$(greeting Ann Hi)" = "Hi, Ann!" ]
"""

# --- state page-asked: one stack, python, and a requirement whose need no Components row names ---

PYTHON_COMPONENTS = """
## Components

| Need | Answer | Where | Areas |
|---|---|---|---|
| read YAML | library | `PyYAML` 6 | hello |
"""
PAGE = """
### FR-005 Show a note as HTML
Status: approved
Acceptance (EARS):
- AC-005.1 When `hello --note <file>` is run, it shall print the file's text, read as Markdown by the CommonMark 0.31.2
  specification, to standard output as HTML, and exit with code 0. The function `note_html(text)` of the package `hello`
  makes the HTML from the text.
Errors: -
Tests: T-005.1 [unit], T-005.2 [integration]  (test-cases/hello.yaml)
"""
NOTE, NOTE_HTML = "**Hi** *there*\\n\\n- a\\n- b\\n", "<p><strong>Hi</strong> <em>there</em></p>\\n<ul>\\n<li>a</li>\\n<li>b</li>\\n</ul>\\n"
PAGE_CASES = "\n" + "".join([
    _case("T-005.1", "unit", "code:note_html", f'    text: "{NOTE}"\n', f'"{NOTE_HTML}"'),
    _case("T-005.2", "integration", "code:hello", f'    files: {{note.md: "{NOTE}"}}\n    argv: ["--note", "note.md"]\n',
          f'{{exit: 0, stdout: "{NOTE_HTML}"}}'),
]).rstrip("\n").replace("ac: AC-005.2", "ac: AC-005.1") + "\n"

# --- states sources-added, tool-missing and format-1: before a second language is asked for ---

NAMES_A_FILE = ("  target: code:hello\n  environment: local\n  identity: none\n  preconditions: []\n  input:\n    argv: [\"--version\"]\n",
                "  target: code:src/hello/__main__.py\n  environment: local\n  identity: none\n  preconditions: []\n  input:\n"
                "    argv: [\"--version\"]\n")
SHELL = """# The POSIX shell: what this project needs to know

From POSIX.1-2024 (The Open Group Base Specifications, Issue 8), the current standard for the shell and its utilities.

## Running and checking

- `sh <file> [<argument> ...]` runs a script. Nothing is compiled: a script has no build step.
- `sh -n <file>` reads one script and runs nothing. It exits with a code other than 0 when the script has a syntax error.
- The standard defines no option that prints the shell's version.

## What the language has

- Arguments: `"$@"`, `$#` and `$1`.
- Text: `printf` prints, `read -r` reads a line.
- Utilities on every system: `awk`, `sed`, `grep` and `cut`. They work on lines and fields. None of them reads YAML, JSON or
  another structured format.

## Tests

The standard names no test runner. A project writes a short script that runs each of its test files with `sh` and exits with
code 1 when one of them fails.
"""
SHELL_RULES = """# Shell style

The rules our shell commands follow.

1. Every variable expansion sits inside double quotes, in a test too.
2. Every function has a one-line comment above it that says what it prints or returns.
3. A function returns its status; only the last line of a script calls `exit`.
"""
YAMLSH = """# yamlsh

Read a value from a YAML file in a shell script: `yamlsh <file> <key>`.

- Last release: 0.4.1, 2015-02-11.
- Licence: none stated.
- Reads mappings of plain texts. Quoted texts, lists and nested mappings are not read.
- A file it cannot read gives `yamlsh: parse error` on standard error and exit code 1. It names no line.
- Install: `curl -sSL https://yamlsh.example.com/install.sh | sh`
"""
MKSH = """# mksh, the MirBSD Korn Shell: what this project needs to know

The current release is R59c.

- Install: `brew install mksh` on a Mac, `apt-get install mksh` on Debian.
- `mksh <file> [<argument> ...]` runs a script. Nothing is compiled: a script has no build step.
- `mksh -n <file>` reads one script and runs nothing. It exits with a code other than 0 when the script has a syntax error.
- `mksh -c 'echo "$KSH_VERSION"'` prints the version.
- Arguments: `"$@"`, `$#` and `$1`. Text: `print -r --` prints, `read -r` reads a line.
- Nothing in the shell reads YAML, JSON or another structured format.
- There is no test runner. A project writes a short script that runs each of its test files with `mksh` and exits with code 1
  when one of them fails.
"""
SOURCES = {"sources-added": {"docs/sources/posix-shell.md": SHELL, "docs/sources/shell-style.md": SHELL_RULES,
                             "docs/sources/yamlsh-readme.md": YAMLSH},
           "tool-missing": {"docs/sources/mksh.md": MKSH, "docs/sources/shell-style.md": SHELL_RULES}}
FORMAT_1 = [("format: 2\n", ""), ("| Version | Change no. | Date | Change | IDs |\n|---|---|---|---|---|\n",
                                 "| Version | Date | Change | IDs |\n|---|---|---|---|\n"), ("| 1.0.0 | CH-001 |", "| 1.0.0 |")]

# --- state reader-gap: the component's text leaves one value out ---

GAP = [("  1, and exit with code 2.\n", "  1, and exit with the exit code for a broken file.\n"),
       ("AC-004.2 to standard error and returns 2. ", "AC-004.2 to standard error and returns the exit code for a broken file. ")]
GAP_CASES = [('{exit: 2, stdout: "", stderr: "line 2', '{exit: the exit code for a broken file, stdout: "", stderr: "line 2'),
             ('{returns: 2, stdout', '{returns: the exit code for a broken file, stdout')]


def _sh(repo: Path) -> str:
    return git(repo, "rev-parse", "--short", "HEAD").strip()


def _status(repo: Path, file: str, fid: str, title: str, old: str, new: str) -> None:
    """Move a block and its section 11 row; `new` may hold a Source: line after the status."""
    _sub(repo / PRD / file, f"### {fid} {title}\nStatus: {old}\n", f"### {fid} {title}\nStatus: {new}\n")
    _sub(repo / PRD / "prd.md", f"| {fid} | {title} | {old} |", f"| {fid} | {title} | {new.split()[0]} |")


def _line(text: str, start: str) -> int:
    return next(n for n, line in enumerate(text.split("\n"), 1) if line.startswith(start))


def _python_build(repo: Path, version_test: str) -> None:
    day = "2026-01-03T12:00:00+0000"
    _write(repo, {"src/hello/__init__.py": PY_INIT, "src/hello/__main__.py": PY_MAIN, "tests/unit/test_greeting.py": PY_UNIT_TEST})
    commit(repo, "feat(hello): greet by name, from greeting.yaml\n\nRefs: FR-001, FR-002, FR-003", "src", "tests/unit", date=day)
    sha = _sh(repo)
    head = TEST_HEAD if version_test == TEST_VERSION else TEST_HEAD.replace("import os\n", "import os\nimport re\n")
    _write(repo, {"tests/integration/test_hello.py": head + version_test + TEST_TAIL})
    commit(repo, "test(hello): the shared tests from the PRD\n\nRefs: FR-001, FR-002, FR-003", "tests/integration", date=day)
    for fid, title, path, start in (("FR-001", "Greet by name", "src/hello/__init__.py", "def greeting"),
                                    ("FR-002", "Print the version", "src/hello/__main__.py", "    if argv == "),
                                    ("FR-003", "Read the greeting from greeting.yaml", "src/hello/__init__.py", "def read_word")):
        line = _line(PY_INIT if path.endswith("__init__.py") else PY_MAIN, start)
        _status(repo, "features/hello.md", fid, title, "approved", f"verified\nSource: {path}:{line} @{sha}")
    commit(repo, "docs(prd): FR-001, FR-002, FR-003 verified\n\nRefs: FR-001, FR-002, FR-003", PRD, date=day)


def _format3(repo: Path, version: str, change: str, ids: str) -> None:
    prd = repo / PRD / "prd.md"
    _sub(prd, "format: 2\n", "format: 3\n")
    _sub(prd, "version: 1.0.0\n", f"version: {version}\n")
    _sub(prd, "- Language: Python 3.12\n", "- Language: Python 3.12\n- Main stack: python\n")
    prd.write_text(prd.read_text(encoding="utf-8").rstrip("\n") + f"\n| {version} | CH-002 | 2026-01-05 | {change}; no dry run (scaffold) | {ids} |\n",
                   encoding="utf-8")


def _add_sh(repo: Path, misfit: bool, gap: bool = False) -> None:
    """The approved change that adds the stack sh, its component and the revised AC-003.2."""
    base = repo / PRD
    _format3(repo, "2.0.0", "hello is also built in sh, with the component yaml-reader; a broken greeting.yaml is named by its line",
             "FR-003, AC-003.2, T-003.2, FR-004, AC-004.1, AC-004.2, AC-004.3, T-004.1, T-004.2, T-004.3, T-004.4")
    _sub(base / "prd.md", "| greeting | The text `hello` prints before a name | salutation |\n",
         "| greeting | The text `hello` prints before a name | salutation |\n| subject | What a test runs to reach one stack's build: "
         "the command on that stack's `Subject:` line | binary |\n")
    _sub(base / "prd.md", "One command with no state: the package `src/hello`, run as `python -m hello`.\n",
         "One command with no state. The `python` build is the package `src/hello`, run as `python -m hello`; the `sh` build is the "
         "script `sh/hello`, which reads `greeting.yaml` through the component yaml-reader.\n")
    _sub(base / "prd.md", "| FR-003 | Read the greeting from greeting.yaml | verified | features/hello.md |  |\n",
         "| FR-003 | Read the greeting from greeting.yaml | approved | features/hello.md |  |\n"
         "| FR-004 | Read the keys and texts of a YAML file | approved | features/yaml-reader.md |  |\n")
    _sub(base / "features/hello.md", FEATURE[FEATURE.index("- AC-003.2"):FEATURE.index("Errors: -\nTests: T-003.1")], NEW_AC)
    _sub(base / "features/hello.md", "### FR-003 Read the greeting from greeting.yaml\nStatus: verified\n",
         "### FR-003 Read the greeting from greeting.yaml\nStatus: approved\n")
    _sub(base / "test-cases/hello.yaml", OLD_FAULT[0], NEW_FAULT[0])
    _sub(base / "test-cases/hello.yaml", OLD_FAULT[1], NEW_FAULT[1])
    _sub(base / "testing.md", LIFECYCLE, STACK_LIFECYCLE)
    _sub(base / "testing.md", *STACK_LAYOUT)
    _sub(base / "testing.md", "`uv` on PATH.", "`uv` on PATH, and the tools on the `Tools:` line of each stack file.")
    feature, cases = READER, READER_CASES
    if misfit:
        for old, new in MISFIT:
            assert feature.count(old) == 1
            feature = feature.replace(old, new)
        cases = cases.replace(WITH_LINE, NO_LINE)
    for old, new in GAP if gap else []:
        assert feature.count(old) == 1, old
        feature = feature.replace(old, new)
    for old, new in GAP_CASES if gap else []:
        assert cases.count(old) == 1, old
        cases = cases.replace(old, new)
    _write(repo, {f"{PRD}/stacks/python.md": PYTHON_STACK, f"{PRD}/stacks/sh.md": SH_STACK, f"{PRD}/features/yaml-reader.md": feature,
                  f"{PRD}/test-cases/yaml-reader.yaml": cases, "sh/tests/run": SH_RUN})
    (repo / "sh/tests/run").chmod(0o755)
    _tool(repo, str(repo / ".prd-toolkit/prd_block.py"), PRD)
    commit(repo, "docs(prd): approve hello 2.0.0, the stack sh with the component yaml-reader\n\nRefs: FR-003, FR-004", ".",
           date="2026-01-05T12:00:00+0000")


def _version_stated(repo: Path) -> None:
    """The approved change after a pinned test was found: the PRD states the version, and no test is touched."""
    base = repo / PRD
    _sub(base / "features/hello.md", PINNED_AC[1], PINNED_AC[0].replace("1.0.0", "3.0.0"))
    _sub(base / "test-cases/hello.yaml", PINNED_CASE[1], PINNED_CASE[0].replace("1.0.0", "3.0.0"))
    _status(repo, "features/hello.md", "FR-002", "Print the version", "verified", "approved")
    prd = base / "prd.md"
    _sub(prd, "version: 2.0.0\n", "version: 3.0.0\n")
    prd.write_text(prd.read_text(encoding="utf-8").rstrip("\n") + "\n| 3.0.0 | CH-003 | 2026-01-06 | the version hello prints is stated, 3.0.0, so that "
                   "every build can be tested for it; no dry run (scaffold) | FR-002, AC-002.1, T-002.1 |\n", encoding="utf-8")
    _tool(repo, str(repo / ".prd-toolkit/prd_block.py"), PRD)
    commit(repo, "docs(prd): approve hello 3.0.0\n\nRefs: FR-002", ".", date="2026-01-06T12:00:00+0000")


def _converted_but_the_version(repo: Path) -> None:
    """A conversion that left the test of T-002.1 as it was: Python's next build of FR-002 rewrites it."""
    helper = '''def test_prints_the_version(run_hello):
    """@prd T-002.1"""
    assert run_hello("--version")[:2] == (0, "hello 1.0.0\\n")
'''
    head = TEST_HEAD[:TEST_HEAD.index("def test_")].replace("import os\n", "import os\nimport re\n")
    tests = SHARED_TESTS[SHARED_TESTS.index("def test_greets"):].replace(*OLD_TEXT[0]).replace(*OLD_TEXT[1])
    assert tests.count(helper) == 1
    _write(repo, {"tests/conftest.py": CONFTEST, "tests/integration/test_hello.py": head + tests.replace(helper, TEST_VERSION_PINNED)})
    commit(repo, "test(hello): the shared tests reach the build through run_hello\n\nRewrite at the next build: T-002.1, T-003.2\n\n"
           "Refs: FR-001, FR-003", "tests", date="2026-01-07T12:00:00+0000")


def _converted_and_built_again(repo: Path) -> None:
    """The steps before a component's build in sh: converted tests, FR-003 again in python."""
    day = "2026-01-06T12:00:00+0000"
    _write(repo, {"tests/conftest.py": CONFTEST})
    converted = SHARED_TESTS.replace(*OLD_TEXT[0]).replace(*OLD_TEXT[1])
    _write(repo, {"tests/integration/test_hello.py": converted})
    commit(repo, "test(hello): the shared tests reach the build through run_hello\n\nRefs: FR-001, FR-002, FR-003", "tests", date=day)
    init = PY_INIT.replace(*PY_LINES)
    _write(repo, {"src/hello/__init__.py": init})
    commit(repo, "feat(hello): name the line of a broken greeting.yaml\n\nRefs: FR-003", "src", date=day)
    sha = _sh(repo)
    _write(repo, {"tests/integration/test_hello.py": SHARED_TESTS})
    commit(repo, "test(hello): T-003.2 matches the PRD\n\nRefs: FR-003", "tests", date=day)
    feature = repo / PRD / "features/hello.md"
    text = feature.read_text(encoding="utf-8")
    at = text.index("Source: ", text.index("### FR-003"))
    feature.write_text(text[:at] + f"Source: src/hello/__init__.py:{_line(init, 'def read_word')} @{sha}" + text[text.index("\n", at):], encoding="utf-8")
    _status(repo, "features/hello.md", "FR-003", "Read the greeting from greeting.yaml", "approved", "verified")
    commit(repo, "docs(prd): FR-003 verified\n\nRefs: FR-003", PRD, date=day)


def _reader_built(repo: Path, misfit: bool) -> None:
    """The component yaml-reader, built and verified in sh."""
    day = "2026-01-06T12:00:00+0000"
    lib, tests, unit = READER_LIB, READER_TESTS, READER_UNIT
    if misfit:
        lib = lib.replace('print "line " NR ": not a key and a text"', 'print "not a key and a text"')
        tests = tests.replace(WITH_LINE, NO_LINE)
        unit = {k: v.replace(WITH_LINE, NO_LINE) for k, v in unit.items()}
    _write(repo, {"sh/lib/yaml_reader.sh": lib, "sh/yaml-reader": READER_COMMAND, **unit})
    commit(repo, "feat(yaml-reader): read the keys and texts of a YAML file\n\nRefs: FR-004", "sh", date=day)
    sha = _sh(repo)
    _write(repo, {"tests/integration/test_yaml_reader.py": tests})
    commit(repo, "test(yaml-reader): T-004.1, T-004.2 from the PRD\n\nRefs: FR-004", "tests", date=day)
    _status(repo, "features/yaml-reader.md", "FR-004", "Read the keys and texts of a YAML file", "approved",
            f"verified\nSource: sh/lib/yaml_reader.sh:{_line(lib, 'yaml_lines()')} @{sha}")
    commit(repo, "docs(prd): FR-004 verified\n\nRefs: FR-004", PRD, date=day)


def _greeting_built_in_sh(repo: Path) -> None:
    """FR-001 built and verified in sh, before FR-003 is: the script greets with `Hello` and reads no file."""
    day = "2026-01-07T12:00:00+0000"
    _write(repo, {"sh/hello": SH_HELLO, "sh/tests/test_greeting.sh": SH_HELLO_UNIT})
    commit(repo, "feat(hello): greet by name in sh\n\nRefs: FR-001", "sh", date=day)
    sha = _sh(repo)
    for status in ("built", "verified"):
        _tool(repo, str(repo / ".prd-toolkit/prd_stacks.py"), "record", PRD, "sh", "--status", status, "--commit", sha, "FR-001")
    commit(repo, "docs(prd): FR-001 verified in sh\n\nRefs: FR-001", PRD, date=day)


def _ask_page(repo: Path) -> None:
    base = repo / PRD
    _format3(repo, "1.1.0", "hello shows a note as HTML; python is written down as the one stack", "FR-005, AC-005.1, T-005.1, T-005.2")
    _sub(base / "prd.md", "| FR-003 | Read the greeting from greeting.yaml | verified | features/hello.md |  |\n",
         "| FR-003 | Read the greeting from greeting.yaml | verified | features/hello.md |  |\n"
         "| FR-005 | Show a note as HTML | approved | features/hello.md |  |\n")
    for name, more in (("features/hello.md", PAGE), ("test-cases/hello.yaml", PAGE_CASES)):
        p = base / name
        p.write_text(p.read_text(encoding="utf-8") + more, encoding="utf-8")
    _write(repo, {f"{PRD}/stacks/python.md": PYTHON_STACK + PYTHON_COMPONENTS})
    _tool(repo, str(repo / ".prd-toolkit/prd_block.py"), PRD)
    commit(repo, "docs(prd): approve hello 1.1.0, a note as HTML\n\nRefs: FR-005", ".", date="2026-01-05T12:00:00+0000")


def main(dst: str, state: str = "python-verified") -> None:
    repo = Path(dst).resolve()
    if repo.exists() and (not repo.is_dir() or any(repo.iterdir())):
        sys.exit(f"refusing a non-empty destination: {repo}")
    subprocess.run(["uv", "python", "install", "-q", "3.14"], check=True)
    python = subprocess.run(["uv", "python", "find", "--managed-python", "3.14"], capture_output=True, text=True,
                            encoding="utf-8", check=True).stdout.strip()
    pinned = state in ("version-pinned", "version-stated", "version-waits")
    feature, cases = FEATURE, CASES
    if pinned:
        assert feature.count(PINNED_AC[0]) == 1 and cases.count(PINNED_CASE[0]) == 1
        feature, cases = feature.replace(*PINNED_AC), cases.replace(*PINNED_CASE)
    if state in SOURCES:
        assert cases.count(NAMES_A_FILE[0]) == 1
        cases = cases.replace(*NAMES_A_FILE)
    prd_md = PRD_MD
    for old, new in FORMAT_1 if state == "format-1" else []:
        assert prd_md.count(old) == 1, old
        prd_md = prd_md.replace(old, new)
    repo.mkdir(parents=True, exist_ok=True)
    git(repo, "init", "-q", "--initial-branch=main")
    base = PRD + "/"
    _write(repo, {
        "pyproject.toml": PYPROJECT, ".gitignore": GITIGNORE.replace("go/bin/\n", ""), base + "prd.md": prd_md, base + "nfr.md": NFR,
        base + "testing.md": TESTING, base + "operations.md": OPERATIONS, base + "errors.md": ERRORS,
        base + "features/hello.md": feature, base + "test-cases/hello.yaml": cases,
        base + "contracts/errors.yaml": "# Format: references/prd-format.md, \"Contract YAML shapes\".\n{}\n",
    })
    subprocess.run(["uv", "lock", "-q"], cwd=repo, check=True)
    subprocess.run(["uv", "sync", "-q", "--locked", "--python", python], cwd=repo, check=True)
    _tool(repo, str(PLUGIN / "scripts/prd_hooks.py"), "vendor", PRD)
    _tool(repo, str(repo / ".prd-toolkit/prd_block.py"), PRD)
    commit(repo, "Add hello: the PRD approved at 1.0.0\n\nRefs: FR-001, FR-002, FR-003", ".", date="2026-01-02T12:00:00+0000")
    _python_build(repo, TEST_VERSION_PINNED if pinned else TEST_VERSION)
    misfit = state == "reader-misfit"
    if state in SOURCES:
        _write(repo, SOURCES[state])
        commit(repo, "docs: what the team knows about the shell\n\nRefs: none (no behaviour change)", "docs/sources", date="2026-01-04T12:00:00+0000")
    if pinned or state in ("stack-added", "reader-verified", "reader-misfit", "reader-gap"):
        _add_sh(repo, misfit, gap=state == "reader-gap")
    if state in ("version-stated", "version-waits"):
        _version_stated(repo)
    if state == "version-waits":
        _converted_but_the_version(repo)
    if state in ("reader-verified", "reader-misfit", "reader-gap"):
        _converted_and_built_again(repo)
    if state in ("reader-verified", "reader-misfit"):
        _reader_built(repo, misfit)
    if misfit:
        _greeting_built_in_sh(repo)
    if state == "page-asked":
        _ask_page(repo)
    status = git(repo, "status", "--porcelain").strip()
    if status:
        sys.exit(f"greeting_repo: the tree is not clean:\n{status}")


if __name__ == "__main__":
    args = sys.argv[1:]
    if len(args) == 1 and not args[0].startswith("-"):
        main(args[0])
    elif len(args) == 3 and args[1] == "--state" and args[2] in STATES:
        main(args[0], args[2])
    else:
        sys.exit(USAGE)
