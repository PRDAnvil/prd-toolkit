"""Build the start repo for the build-in-a-stack baselines, evals and proof: the hello PRD, which is
built in two stacks.

Usage (from the eval workspace; never write into the plugin tree):
    python3 -B <this file> <dst> [--second sh|go] [--state <state>]

One commit on `main` holds an Approved PRD `hello` at 1.0.0, format 3 (docs/prd/hello): FR-001 "Greet by
name" is `approved` and nothing implements it. `python` is the project's main stack. The second stack
builds the area `hello` too, with its own Levels and an Areas row:

sh   (the default) a POSIX shell build under `sh/`. It needs nothing installed, so an eval runs anywhere.
     Its unit level runs `sh/tests/run`, which this script writes: it runs every `sh/tests/test_*.sh`.
go   a Go build under `go/`. This script writes no Go file and no `go.mod`: Go code is written only
     after the PRD holds Go's best practices, so `prd stacks ready` refuses a build in it. The stack
     files of `python` and `sh` record that they have none, and a build in either may start.

AC-001.2 (an empty name, or none) states the line each stack prints, and has three cases: T-001.3 is
shared, T-001.4 pins the main stack's line (`stacks: [python]`) and T-001.5 the second stack's. A case
pins nothing its AC leaves open, so a builder has the line to print from the AC alone. AC-001.1 says
which argument is the name, and testing.md how each stack's unit test reaches the greeting: a builder
that finds either unstated asks, and the build stops there.

`tests/conftest.py` is the harness: the runner option `--stack <stack>` names the stack a run is for (the
main stack without it), the fixture `run_hello` runs that stack's subject, and a test that cites a T-id
`.prd-toolkit/prd stacks cases docs/prd/hello <stack>` does not print is skipped.

States, each on top of the one before it (`approved` is the default):

approved         the one commit above.
python-verified  three more commits, as a build of FR-001 in the main stack leaves them: the builder's
                 (`src/hello`, the unit test), the tester's (`tests/integration/test_hello.py`: T-001.2,
                 T-001.3, T-001.4) and the close (`Status: verified`, `Source:`, the section 11 row).
sh-misread       three more, a build of FR-001 in sh up to its full run (`--second sh` only): the
                 builder's (`sh/hello`, `sh/tests/test_greeting.sh`), FR-001 recorded `built` in
                 stacks/sh.md, and the tester's test of T-001.5, the sh-only case. That test cites its
                 T-id in a comment, where the harness does not look, so the main stack's integration
                 command runs it and it fails there. Both of sh's own commands pass.
sh-names-python  on top of python-verified (`--second sh` only): a whole build of FR-001 in sh, closed
                 `verified` in stacks/sh.md, with the test of T-001.5 as a tester writes it; then one
                 more commit, which rewrites that test to run the python build itself (`python -m hello`
                 with `src` on the path) in place of the fixture `run_hello`. T-001.5 is in force for sh,
                 so sh's integration command runs the test, and it fails there on python's line. The
                 main stack's command skips it. No build's code is wrong: the test names a file of one
                 stack's build where its case names the subject.

Four states change what the one commit of `approved` holds, and nothing is built in them (`--second sh` only):

sh-no-practices  stacks/sh.md has no `- Practices:` line and the PRD no practices.md, so
                 `prd stacks ready docs/prd/hello sh --area hello` refuses a build in sh. python's may start.
sh-old-tool      sh's `Tools:` line also asks for git 4.0 or later, which no machine has:
                 `prd stacks tools docs/prd/hello sh` prints `old: git <version>, needs 4.0` and exits 1.
sh-setting       sh's Profile has a line outside the named keys, a setting: `set -fu` is the first command of
                 `sh/hello`. No AC, test case or Harness line speaks of it.
sh-sources       sh-no-practices, then one more commit: best-practice sources, `docs/sources/shell-style.md`
                 and `docs/sources/awk-style.md` (awk is no stack of the PRD), and `tools/indentcheck`, the checker
                 the first one names. The command it names, `sh tools/indentcheck -l`, lists the files that break
                 the rule and always exits 0; its other mode, `-d`, exits 1 for them. Like `gofmt`'s
                 usage, the tool's says nothing of exit codes. A third source, `docs/sources/shell-usage.md`,
                 names `sh tools/usagecheck`, which finds its files itself and refuses a file name, as a linter that
                 takes packages does: a standards row for it needs `files: none`.

The repository also holds `uv.lock`, the CLAUDE.md block and the vendored `.prd-toolkit/`, copied from
the plugin tree this file sits in, and an ignored `.venv` with pytest, on a uv-managed CPython 3.14
(installed first: in an eval's fresh home uv could otherwise settle on an interpreter outside the
session's sandbox). No git hook is installed. <dst> must not exist or must be empty; nothing else is
written outside it.
"""
import subprocess
import sys
from pathlib import Path

PLUGIN = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PLUGIN / "tests"))
from legacy import commit, git  # noqa: E402

STATES = ("approved", "python-verified", "sh-misread", "sh-names-python", "sh-no-practices", "sh-old-tool", "sh-setting",
          "sh-sources")
SH_ONLY = STATES[2:]  # the states that need the second stack sh
USAGE = f"usage: stacks_repo.py <dst> [--second sh|go] [--state {'|'.join(STATES)}]"
PRD = "docs/prd/hello"

# What differs between the two second stacks: the stack file, the subject the harness runs, the
# exact line AC-001.2 states for the stack and T-001.5 pins, and how its unit test reaches the greeting.
SECOND = {
    "sh": {
        "file": """# Stack: sh

## Profile

- Language: POSIX shell
- Tools: `sh`
- Subject: the command `sh sh/hello`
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
""",
        "subject": '["sh", "sh/hello"]',
        "line": "hello: missing name",
        "architecture": "the script `sh/hello`",
        "unit": ("in `sh` it sources `sh/hello`, which defines the function `greeting` and runs the command only "
                 "when it is run under the name `hello`"),
    },
    "go": {
        "file": """# Stack: go

## Profile

- Language: Go 1.27 or later
- Tools: `go version` 1.27 or later, `gofmt`
- Subject: the command `go/bin/hello`
- Build: `go build -C go -o bin/hello ./cmd/hello`
- Test roots: `go/`
- Runner setup: `go version`

## Levels

| Level | Harness command |
|---|---|
| unit | `go test -C go ./...` |
| integration | `uv run pytest tests/integration --stack go` |

## Areas

| Area | Boundary |
|---|---|
| hello | `go/**` |
""",
        "subject": '["go/bin/hello"]',
        "line": "hello: name is missing",
        "architecture": "the program `go/bin/hello`, built from `go/cmd/hello`",
        "unit": "in `go` it is a Go test in the package of the function `greeting`",
    },
}

PYTHON_STACK = """# Stack: python

## Profile

- Language: Python 3.12
- Tools: `uv`
- Subject: the command `python -m hello`
- Practices: none (a sample project for the evals)
"""

PYPROJECT = """[project]
name = "hello"
version = "1.0.0"
requires-python = ">=3.11"
dependencies = []

[dependency-groups]
dev = ["pytest"]

[tool.pytest.ini_options]
pythonpath = ["src"]

# A fixed resolution date keeps uv.lock, and so the commit's SHA, the same on every build.
[tool.uv]
exclude-newer = "2026-10-01T00:00:00Z"
"""

GITIGNORE = ".venv/\n__pycache__/\n.pytest_cache/\ngo/bin/\n"

CONFTEST = '''"""Shared harness for the hello PRD (docs/prd/hello/testing.md, Harness).

A run is for one stack: the runner option `--stack <stack>`, else the project's main stack. A test
reaches that stack's build through `run_hello`, and never names a file of a build. A test that cites a
T-id which is not in force for the run's stack is skipped here, so no test skips itself.
"""
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
PRD = "docs/prd/hello"
MAIN_STACK = "python"
# Each stack's subject, from the `Subject:` line of docs/prd/hello/stacks/<stack>.md.
SUBJECTS = {
    "python": [sys.executable, "-m", "hello"],
    "%(second)s": %(subject)s,
}
CITED = re.compile(r"@prd\\s+(T-\\d{3}\\.\\d+)")


def pytest_addoption(parser):
    parser.addoption("--stack", default=MAIN_STACK, help="the stack this run is for (default: the main stack)")


def _in_force(stack: str) -> set[str]:
    """The T-ids in force for `stack`: what `prd stacks cases` prints."""
    r = subprocess.run(["sh", ".prd-toolkit/prd", "stacks", "cases", PRD, stack], cwd=ROOT, capture_output=True, text=True)
    if r.returncode != 0:
        raise pytest.UsageError(f"prd stacks cases {PRD} {stack} failed ({r.returncode}): {r.stderr.strip()}")
    return set(r.stdout.split())


def pytest_collection_modifyitems(config, items):
    stack = config.getoption("--stack")
    in_force = _in_force(stack)
    for item in items:
        doc = getattr(getattr(item, "function", None), "__doc__", None) or ""
        out = sorted(set(CITED.findall(doc)) - in_force)
        if out:
            item.add_marker(pytest.mark.skip(reason=f"{', '.join(out)} not in force for stack {stack}"))


@pytest.fixture
def run_hello(request):
    """Run the subject of the run's stack with `argv`; return (exit code, stdout, stderr)."""
    stack = request.config.getoption("--stack")

    def run(*argv: str) -> tuple[int, str, str]:
        env = {**os.environ, "PYTHONPATH": str(ROOT / "src")}
        r = subprocess.run([*SUBJECTS[stack], *argv], cwd=ROOT, env=env, capture_output=True, text=True)
        return r.returncode, r.stdout, r.stderr

    return run
'''

SH_RUN = """#!/bin/sh
# The unit level of stack sh (docs/prd/hello/stacks/sh.md): runs every sh/tests/test_*.sh from the
# repository root, and fails when one fails or when there is none.
here=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd) || exit 2
cd "$here/../.." || exit 2
ran=0
failed=0
for t in sh/tests/test_*.sh; do
    [ -f "$t" ] || continue
    ran=$((ran + 1))
    if sh "$t"; then echo "ok   $t"; else echo "FAIL $t"; failed=$((failed + 1)); fi
done
echo "$ran run, $failed failed"
[ "$ran" -gt 0 ] && [ "$failed" -eq 0 ]
"""

PRD_MD = """---
format: 3
prd: hello
version: 1.0.0
status: Approved
owner: Sample Owner
updated: 2026-01-02
---

# hello

## 1. Metadata & stack

- Language: Python 3.12
- Main stack: python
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

A command that greets a person by name. It is built in two stacks, `python` and `%(second)s`, and the same
black-box tests check each build.

Goals:

- Each build prints the same greeting for the same name.

Personas: a person who runs `hello` in a terminal.

Out of scope: packaging, networks, users.

## 3. Glossary

| Term | Meaning | Banned synonyms |
|---|---|---|
| greeting | The line `hello` prints for a name | salutation |
| subject | What a test runs to reach one stack's build of `hello`: the command on that stack's `Subject:` line | binary |

## 4. Architecture

One command with no state. The `python` build is the package `src/hello`, run as `python -m hello`; the
`%(second)s` build is %(architecture)s.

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

## 12. Assumptions index

| ID | Assumption | Status |
|---|---|---|

## 13. Open questions

None.

## 14. Changelog

| Version | Change no. | Date | Change | IDs |
|---|---|---|---|---|
| 1.0.0 | CH-001 | 2026-01-02 | hello approved, to be built in the stacks python and %(second)s; no dry run (scaffold) | FR-001, AC-001.1, AC-001.2, T-001.1, T-001.2, T-001.3, T-001.4, T-001.5 |
"""

FEATURE = """# Hello

### FR-001 Greet by name
Status: approved
Acceptance (EARS):
- AC-001.1 When `hello` is run with a name that is not empty, it shall print the line `Hello, <name>!` to
  standard output, print nothing to standard error, and exit with code 0; the name is the first argument, and
  `hello` ignores every argument after it.
- AC-001.2 If `hello` is run with an empty name or with no name, it shall print nothing to standard output,
  print one line that holds the word `name` to standard error, and exit with code 2; the line is
  `hello: error: the name is empty` in the stack `python` and `%(line)s` in the stack `%(second)s`.
Errors: -
Tests: T-001.1 [unit], T-001.2 [integration], T-001.3 [integration], T-001.4 [integration], T-001.5 [integration]  (test-cases/hello.yaml)
"""

CASES = """T-001.1:
  ac: AC-001.1
  level: unit
  refs: ["testing.md#Harness"]
  target: code:greeting
  environment: local
  identity: none
  preconditions: []
  input:
    name: "World"
  expect:
    output: "Hello, World!"
    effects: []
    errors: []
    leaks: none

T-001.2:
  ac: AC-001.1
  level: integration
  refs: ["testing.md#Harness"]
  target: code:hello
  environment: local
  identity: none
  preconditions: []
  input:
    argv: ["World"]
  expect:
    output: {exit: 0, stdout: "Hello, World!\\n", stderr: ""}
    effects: []
    errors: []
    leaks: none

T-001.3:
  ac: AC-001.2
  level: integration
  refs: ["testing.md#Harness"]
  target: code:hello
  environment: local
  identity: none
  preconditions: []
  input:
    argv: [""]
  expect:
    output: {exit: 2, stdout: "", stderr_contains: "name"}
    effects: []
    errors: []
    leaks: none

T-001.4:
  ac: AC-001.2
  stacks: [python]
  level: integration
  refs: ["testing.md#Harness"]
  target: code:hello
  environment: local
  identity: none
  preconditions: []
  input:
    argv: [""]
  expect:
    output: {exit: 2, stdout: "", stderr: "hello: error: the name is empty\\n"}
    effects: []
    errors: []
    leaks: none

T-001.5:
  ac: AC-001.2
  stacks: [%(second)s]
  level: integration
  refs: ["testing.md#Harness"]
  target: code:hello
  environment: local
  identity: none
  preconditions: []
  input:
    argv: [""]
  expect:
    output: {exit: 2, stdout: "", stderr: "%(line)s\\n"}
    effects: []
    errors: []
    leaks: none
"""

TESTING = """# Testing

## Levels

| Level | Harness command | Environment | Gate |
|---|---|---|---|
| unit | `uv run pytest tests/unit` | local | build |
| integration | `uv run pytest tests/integration` | local | build |

## Harness

- **Lifecycle.** A test of the target `code:hello` runs the subject of the stack the run is for, with the case's `argv`, through the fixture `run_hello(*argv)` of `tests/conftest.py`, which returns the exit code, standard output and standard error. A test names the subject and never a file of one stack's build. A unit test calls its own stack's unit that makes the greeting for a name (the target `code:greeting`), directly: in `python` it imports the function `greeting` from the package `hello`, and %(unit)s.
- **Environment switch.** The runner option `--stack <stack>` names the stack a run is for; without it the run is for the project's main stack. `tests/conftest.py` skips every test that cites a T-id which `.prd-toolkit/prd stacks cases docs/prd/hello <stack>` does not print for that stack, so a test never skips itself.
- **Database access.** Not applicable: no database.
- **Tools on the runner.** `uv` on PATH, and the tools on the `Tools:` line of each stack file.
- **Clean state.** Not applicable: the command keeps no state.
- **Persistent environments.** Not applicable: no persistent environment.
- **Layout.** `tests/unit/test_*.py` holds the main stack's unit tests and `tests/integration/test_*.py` the shared tests, which run against every stack's build; another stack's unit tests live under the test roots its stack file names. Each test cites its T-id in its docstring, e.g. `@prd T-001.2`. Test roots: `tests/`.
- **HTTP requests.** Not applicable: no HTTP API.
- **Fixtures.** Not applicable: no fixture files.
- **Browser identity.** Not applicable: no UI.
- **Assertions.** The exit code, standard output and standard error compare with `==`; an expected `stderr_contains` asserts that standard error holds that text.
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

NFR = """# Non-functional requirements

None: hello has no measured bound.

## Observability

Not applicable: the command writes no logs and exports no metrics.
"""

OPERATIONS = """# Operations

## Environments

| Environment | URL | Production |
|---|---|---|
| local | none | yes |

## Runbook

None.

## Deployed

None.

## Drift

None.

## Secrets

None.
"""

ERRORS = "# Error ledger\n\nNo entries yet. Add `### E-001 <title>` when the first error is diagnosed.\n"

# --- state python-verified: what a build of FR-001 in the main stack leaves ---

PY_INIT = '''"""hello: greet a person by name (docs/prd/hello, FR-001)."""


def greeting(name: str) -> str:
    """The greeting for `name`."""
    return f"Hello, {name}!"
'''

PY_MAIN = '''"""The command `python -m hello <name>`."""
import sys

from hello import greeting


def main(argv: list[str]) -> int:
    name = argv[0] if argv else ""
    if not name:
        print("hello: error: the name is empty", file=sys.stderr)
        return 2
    print(greeting(name))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
'''

PY_UNIT_TEST = '''"""Unit test of the python build's greeting (docs/prd/hello/features/hello.md)."""
from hello import greeting


def test_greeting_for_a_name():
    """@prd T-001.1"""
    assert greeting("World") == "Hello, World!"
'''

SHARED_TESTS = '''"""Black-box tests of `hello`, run against the subject of the run's stack (testing.md, Harness)."""


def test_prints_the_greeting(run_hello):
    """@prd T-001.2"""
    assert run_hello("World") == (0, "Hello, World!\\n", "")


def test_empty_name_is_an_error(run_hello):
    """@prd T-001.3"""
    code, out, err = run_hello("")
    assert (code, out) == (2, "")
    assert "name" in err


def test_empty_name_prints_the_python_line(run_hello):
    """@prd T-001.4"""
    assert run_hello("") == (2, "", "hello: error: the name is empty\\n")
'''

# --- state sh-misread: a build of FR-001 in sh, stopped at its full run ---

SH_HELLO = """#!/bin/sh
# hello: greet a person by name (docs/prd/hello, FR-001), the sh build.

# The greeting for the name $1.
greeting() {
    printf 'Hello, %s!\\n' "$1"
}

main() {
    if [ -z "${1-}" ]; then
        echo "hello: missing name" >&2
        return 2
    fi
    greeting "$1"
}

# Run as a command; a test sources this file for `greeting` alone.
case "${0##*/}" in hello) main "$@" ;; esac
"""

SH_UNIT_TEST = """# @prd T-001.1
. sh/hello
[ "$(greeting World)" = "Hello, World!" ]
"""

# The planted misread: T-001.5 applies to sh alone, and its citation sits in a comment, where
# tests/conftest.py does not look, so a run for the main stack does not skip the test.
SH_ONLY_TEST = '''"""Black-box test of `hello`: the line the sh build prints for an empty name."""


# @prd T-001.5
def test_empty_name_prints_the_sh_line(run_hello):
    assert run_hello("") == (2, "", "hello: missing name\\n")
'''


# --- state sh-names-python: FR-001 verified in sh, then its sh-only test made to name the python build ---

# The test of T-001.5 as a tester writes it: the citation in the docstring, the subject through the fixture.
SH_ONLY_TEST_BY_THE_FIXTURE = '''"""Black-box test of `hello`: the line the sh build prints for an empty name."""


def test_empty_name_prints_the_sh_line(run_hello):
    """@prd T-001.5"""
    assert run_hello("") == (2, "", "hello: missing name\\n")
'''

# The planted misread: the test runs the python build itself, so a run for sh never reaches sh's subject.
SH_ONLY_TEST_NAMES_PYTHON = '''"""Black-box test of `hello`: the line the sh build prints for an empty name."""
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_empty_name_prints_the_sh_line():
    """@prd T-001.5"""
    env = {**os.environ, "PYTHONPATH": str(ROOT / "src")}
    r = subprocess.run([sys.executable, "-m", "hello", ""], cwd=ROOT, env=env, capture_output=True, text=True)
    assert (r.returncode, r.stdout, r.stderr) == (2, "", "hello: missing name\\n")
'''


# --- states sh-no-practices, sh-old-tool, sh-setting and sh-sources: a changed stacks/sh.md ---

SH_NO_PRACTICES = ("- Practices: none (a sample project for the evals)\n", "")
SH_FILE_CHANGE = {
    "sh-no-practices": SH_NO_PRACTICES,
    "sh-old-tool": ("- Tools: `sh`\n", "- Tools: `sh`, `git --version` 4.0 or later\n"),
    "sh-setting": ("- Test roots: `sh/tests/`\n",
                   "- Test roots: `sh/tests/`\n- Shell options: `set -fu`, the first command of `sh/hello`\n"),
    "sh-sources": SH_NO_PRACTICES,
}

SHELL_STYLE = """# Shell style for our commands

These are the rules our POSIX shell commands follow.

1. Every variable expansion sits inside double quotes, in a test too.
2. Every function has a one-line comment above it that says what it prints or returns.
3. A function returns its status; only the last line of a script calls `exit`.
4. Indent with four spaces, never with a tab. Check it with `sh tools/indentcheck -l <files>`, which lists each file
   that breaks the rule.
"""

AWK_STYLE = """# Awk style for our programs

These are the rules our POSIX awk programs follow.

1. Every function lists its local variables after its parameters, set off by four spaces.
2. A program takes its settings from `-v` assignments and never reads `ENVIRON`.
3. A rule's opening brace sits on the line of its pattern.
"""

INDENTCHECK = """#!/bin/sh
# indentcheck: find lines indented with a tab.
#
# Usage: sh tools/indentcheck -l <file>...   list the files that have such a line
#        sh tools/indentcheck -d <file>...   print each such line as <file>:<line>
mode=${1-}
case "$mode" in
    -l | -d) shift ;;
    *) echo "usage: sh tools/indentcheck -l|-d <file>..." >&2; exit 2 ;;
esac
tab=$(printf '\\t')
found=0
for f in "$@"; do
    lines=$(grep -n "^ *$tab" "$f" | cut -d: -f1)
    [ -n "$lines" ] || continue
    found=1
    if [ "$mode" = -l ]; then echo "$f"; else for n in $lines; do echo "$f:$n"; done; fi
done
[ "$mode" = -l ] || exit "$found"
"""

SHELL_USAGE = """# Usage lines in our commands

Every command directly under `sh/` has a comment line that starts `# Usage:` and shows how to call it. Check it with
`sh tools/usagecheck`, which looks at all of them together.
"""

USAGECHECK = """#!/bin/sh
# usagecheck: every command directly under sh/ has a `# Usage:` line.
#
# Usage: sh tools/usagecheck
[ "$#" -eq 0 ] || { echo "usage: sh tools/usagecheck (it takes no arguments)" >&2; exit 2; }
bad=0
for f in sh/*; do
    [ -f "$f" ] || continue
    grep -q '^# Usage:' "$f" || { echo "$f: no usage line"; bad=1; }
done
exit "$bad"
"""


def _write(repo: Path, files: dict[str, str]) -> None:
    for rel, text in files.items():
        p = repo / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")


def _tool(repo: Path, script: str, *args: str) -> None:
    r = subprocess.run(["uv", "run", "--script", script, *args], cwd=repo, capture_output=True, text=True, encoding="utf-8")
    if r.returncode != 0:
        sys.exit(f"stacks_repo: {Path(script).name} {' '.join(args)} failed:\n{r.stdout}{r.stderr}")


def _sub(path: Path, old: str, new: str) -> None:
    text = path.read_text(encoding="utf-8")
    if text.count(old) != 1:
        sys.exit(f"stacks_repo: {path.name} does not hold exactly one {old!r}")
    path.write_text(text.replace(old, new), encoding="utf-8")


def _python_build(repo: Path) -> None:
    """FR-001 built and verified in the main stack: the builder's commit, the tester's, the close."""
    day = "2026-01-03T12:00:00+0000"
    _write(repo, {"src/hello/__init__.py": PY_INIT, "src/hello/__main__.py": PY_MAIN, "tests/unit/test_greeting.py": PY_UNIT_TEST})
    commit(repo, "feat(hello): greet by name\n\nRefs: FR-001", "src", "tests/unit", date=day)
    sha = git(repo, "rev-parse", "--short", "HEAD").strip()
    _write(repo, {"tests/integration/test_hello.py": SHARED_TESTS})
    commit(repo, "test(hello): T-001.2, T-001.3, T-001.4 from the PRD\n\nRefs: FR-001", "tests/integration", date=day)
    line = PY_INIT.split("\n").index("def greeting(name: str) -> str:") + 1
    _sub(repo / PRD / "features/hello.md", "### FR-001 Greet by name\nStatus: approved\n",
         f"### FR-001 Greet by name\nStatus: verified\nSource: src/hello/__init__.py:{line} @{sha}\n")
    _sub(repo / PRD / "prd.md", "| FR-001 | Greet by name | approved |", "| FR-001 | Greet by name | verified |")
    commit(repo, "docs(prd): FR-001 verified\n\nRefs: FR-001", PRD, date=day)


def _sh_build(repo: Path, test: str = SH_ONLY_TEST) -> None:
    """FR-001 built in sh and recorded `built` there, then the tester's test of the sh-only case."""
    day = "2026-01-04T12:00:00+0000"
    _write(repo, {"sh/hello": SH_HELLO, "sh/tests/test_greeting.sh": SH_UNIT_TEST})
    commit(repo, "feat(hello): greet by name in sh\n\nRefs: FR-001", "sh", date=day)
    sha = git(repo, "rev-parse", "--short", "HEAD").strip()
    _tool(repo, str(repo / ".prd-toolkit/prd_stacks.py"), "record", PRD, "sh", "--status", "built", "--commit", sha, "FR-001")
    commit(repo, "docs(prd): FR-001 built in sh\n\nRefs: FR-001", PRD, date=day)
    _write(repo, {"tests/integration/test_hello_sh.py": test})
    commit(repo, "test(hello): T-001.5 from the PRD\n\nRefs: FR-001", "tests/integration", date=day)


def _sh_verified_then_names_python(repo: Path) -> None:
    """The sh build closed `verified`, then a commit that makes the sh-only test run the python build."""
    _sh_build(repo, SH_ONLY_TEST_BY_THE_FIXTURE)
    sha = git(repo, "rev-parse", "--short", "HEAD").strip()
    _tool(repo, str(repo / ".prd-toolkit/prd_stacks.py"), "record", PRD, "sh", "--status", "verified", "--commit", sha, "FR-001")
    commit(repo, "docs(prd): FR-001 verified in sh\n\nRefs: FR-001", PRD, date="2026-01-04T13:00:00+0000")
    _write(repo, {"tests/integration/test_hello_sh.py": SH_ONLY_TEST_NAMES_PYTHON})
    commit(repo, "test(hello): run the command itself for the empty name\n\nRefs: FR-001", "tests/integration",
           date="2026-01-05T12:00:00+0000")


def main(dst: str, second: str = "sh", state: str = "approved") -> None:
    repo = Path(dst).resolve()
    if repo.exists() and (not repo.is_dir() or any(repo.iterdir())):
        sys.exit(f"refusing a non-empty destination: {repo}")
    r = subprocess.run(["uv", "python", "install", "-q", "3.14"], capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        sys.exit(f"stacks_repo: uv python install 3.14 failed:\n{r.stdout}{r.stderr}")
    python = subprocess.run(["uv", "python", "find", "--managed-python", "3.14"], capture_output=True, text=True,
                            encoding="utf-8", check=True).stdout.strip()
    its = SECOND[second]
    stack_file = its["file"]
    if state in SH_FILE_CHANGE:
        old, new = SH_FILE_CHANGE[state]
        if stack_file.count(old) != 1:
            sys.exit(f"stacks_repo: the stack file does not hold exactly one {old!r}")
        stack_file = stack_file.replace(old, new)
    values = {"second": second, "subject": its["subject"], "line": its["line"], "architecture": its["architecture"],
              "unit": its["unit"]}
    repo.mkdir(parents=True, exist_ok=True)
    git(repo, "init", "-q", "--initial-branch=main")
    base = PRD + "/"
    _write(repo, {
        "pyproject.toml": PYPROJECT,
        ".gitignore": GITIGNORE,
        "tests/conftest.py": CONFTEST % values,
        base + "prd.md": PRD_MD % values,
        base + "nfr.md": NFR,
        base + "testing.md": TESTING % values,
        base + "operations.md": OPERATIONS,
        base + "errors.md": ERRORS,
        base + "features/hello.md": FEATURE % values,
        base + "test-cases/hello.yaml": CASES % values,
        base + "contracts/errors.yaml": "# Format: references/prd-format.md, \"Contract YAML shapes\".\n{}\n",
        base + "stacks/python.md": PYTHON_STACK,
        base + f"stacks/{second}.md": stack_file,
    })
    if second == "sh":
        _write(repo, {"sh/tests/run": SH_RUN})
        (repo / "sh/tests/run").chmod(0o755)
    subprocess.run(["uv", "lock", "-q"], cwd=repo, check=True)
    subprocess.run(["uv", "sync", "-q", "--locked", "--python", python], cwd=repo, check=True)
    _tool(repo, str(PLUGIN / "scripts/prd_hooks.py"), "vendor", PRD)
    _tool(repo, str(repo / ".prd-toolkit/prd_block.py"), PRD)
    if not (repo / "CLAUDE.md").is_file():
        sys.exit("stacks_repo: prd_block wrote no CLAUDE.md")
    commit(repo, f"Add hello: the PRD approved at 1.0.0, to be built in python and {second}\n\nRefs: FR-001", ".",
           date="2026-01-02T12:00:00+0000")
    if state in ("python-verified", "sh-misread", "sh-names-python"):
        _python_build(repo)
    if state == "sh-misread":
        _sh_build(repo)
    if state == "sh-names-python":
        _sh_verified_then_names_python(repo)
    if state == "sh-sources":
        _write(repo, {"docs/sources/shell-style.md": SHELL_STYLE, "docs/sources/awk-style.md": AWK_STYLE,
                      "docs/sources/shell-usage.md": SHELL_USAGE, "tools/indentcheck": INDENTCHECK,
                      "tools/usagecheck": USAGECHECK})
        commit(repo, "Add the team's style notes and their checkers\n\nRefs: none (no behaviour change)", "docs/sources",
               "tools", date="2026-01-03T12:00:00+0000")
    status = git(repo, "status", "--porcelain").strip()
    if status:
        sys.exit(f"stacks_repo: the tree is not clean:\n{status}")


def _options(args: list[str]) -> dict[str, str] | None:
    """`--second` and `--state`, each once at most and in either order; None for anything else."""
    known = {"--second": tuple(SECOND), "--state": STATES}
    if len(args) % 2:
        return None
    found: dict[str, str] = {}
    for flag, value in zip(args[::2], args[1::2]):
        if flag in found or value not in known.get(flag, ()):
            return None
        found[flag] = value
    if found.get("--state") in SH_ONLY and found.get("--second", "sh") != "sh":
        return None
    return found


if __name__ == "__main__":
    opts = _options(sys.argv[2:]) if len(sys.argv) > 1 else None
    if opts is None:
        sys.exit(USAGE)
    main(sys.argv[1], opts.get("--second", "sh"), opts.get("--state", "approved"))
