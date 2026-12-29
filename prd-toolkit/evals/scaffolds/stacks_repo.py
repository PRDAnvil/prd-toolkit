"""Build the start repo for the build-in-a-stack baselines, evals and proof: the hello PRD, which is
built in two stacks.

Usage (from the eval workspace; never write into the plugin tree):
    python3 -B <this file> <dst> [--second sh|go]

One commit on `main` holds an Approved PRD `hello` at 1.0.0, format 3 (docs/prd/hello): FR-001 "Greet by
name" is `approved` and nothing implements it. `python` is the project's main stack. The second stack
builds the area `hello` too, with its own Levels and an Areas row:

sh   (the default) a POSIX shell build under `sh/`. It needs nothing installed, so an eval runs anywhere.
     Its unit level runs `sh/tests/run`, which this script writes: it runs every `sh/tests/test_*.sh`.
go   a Go build under `go/`. This script writes no Go file and no `go.mod`: Go code is written only
     after the PRD holds Go's best practices.

AC-001.2 (an empty name) has three cases: T-001.3 is shared, T-001.4 pins the main stack's exact line
(`stacks: [python]`) and T-001.5 the second stack's.

`tests/conftest.py` is the harness: the runner option `--stack <stack>` names the stack a run is for (the
main stack without it), the fixture `run_hello` runs that stack's subject, and a test that cites a T-id
`.prd-toolkit/prd stacks cases docs/prd/hello <stack>` does not print is skipped.

The repository also holds `uv.lock`, the CLAUDE.md block and the vendored `.prd-toolkit/`, copied from
the plugin tree this file sits in. No git hook is installed. <dst> must not exist or must be empty;
nothing is written outside it.
"""
import subprocess
import sys
from pathlib import Path

PLUGIN = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PLUGIN / "tests"))
from legacy import commit, git  # noqa: E402

USAGE = "usage: stacks_repo.py <dst> [--second sh|go]"
PRD = "docs/prd/hello"

# What differs between the two second stacks: the stack file, the subject the harness runs, and the
# exact line T-001.5 pins.
SECOND = {
    "sh": {
        "file": """# Stack: sh

## Profile

- Language: POSIX shell
- Tools: `sh`
- Subject: the command `sh sh/hello`
- Test roots: `sh/tests/`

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
    },
    "go": {
        "file": """# Stack: go

## Profile

- Language: Go 1.27 or later
- Tools: `go` 1.27 or later, `gofmt`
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
    },
}

PYTHON_STACK = """# Stack: python

## Profile

- Language: Python 3.12
- Tools: `uv`
- Subject: the command `python -m hello`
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
- AC-001.1 When `hello` is run with one name that is not empty, it shall print the line `Hello, <name>!` to
  standard output, print nothing to standard error, and exit with code 0.
- AC-001.2 If `hello` is run with an empty name, it shall print nothing to standard output, print one line
  that holds the word `name` to standard error, and exit with code 2.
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

- **Lifecycle.** A test of the target `code:hello` runs the subject of the stack the run is for, with the case's `argv`, through the fixture `run_hello(*argv)` of `tests/conftest.py`, which returns the exit code, standard output and standard error. A test names the subject and never a file of one stack's build. A unit test calls its own stack's unit that makes the greeting for a name (the target `code:greeting`), directly.
- **Environment switch.** The runner option `--stack <stack>` names the stack a run is for; without it the run is for the project's main stack. `tests/conftest.py` skips every test that cites a T-id which `.prd-toolkit/prd stacks cases docs/prd/hello <stack>` does not print for that stack, so a test never skips itself.
- **Database access.** Not applicable: no database.
- **Tools on the runner.** `uv` on PATH, and the tools on the `Tools:` line of each stack file.
- **Clean state.** Not applicable: the command keeps no state.
- **Persistent environments.** Not applicable: no persistent environment.
- **Layout.** `tests/unit/test_*.py` holds the main stack's unit tests and `tests/integration/test_*.py` the shared tests, which run against every stack's build; another stack's unit tests live under its own `Test roots:`. Each test cites its T-id, in its docstring or in a comment, e.g. `@prd T-001.2`. Test roots: `tests/`.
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


def _write(repo: Path, files: dict[str, str]) -> None:
    for rel, text in files.items():
        p = repo / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")


def _tool(repo: Path, script: str, *args: str) -> None:
    r = subprocess.run(["uv", "run", "--script", script, *args], cwd=repo, capture_output=True, text=True, encoding="utf-8")
    if r.returncode != 0:
        sys.exit(f"stacks_repo: {Path(script).name} {' '.join(args)} failed:\n{r.stdout}{r.stderr}")


def main(dst: str, second: str = "sh") -> None:
    repo = Path(dst).resolve()
    if repo.exists() and (not repo.is_dir() or any(repo.iterdir())):
        sys.exit(f"refusing a non-empty destination: {repo}")
    its = SECOND[second]
    values = {"second": second, "subject": its["subject"], "line": its["line"], "architecture": its["architecture"]}
    repo.mkdir(parents=True, exist_ok=True)
    git(repo, "init", "-q", "--initial-branch=main")
    base = PRD + "/"
    _write(repo, {
        "pyproject.toml": PYPROJECT,
        ".gitignore": GITIGNORE,
        "tests/conftest.py": CONFTEST % values,
        base + "prd.md": PRD_MD % values,
        base + "nfr.md": NFR,
        base + "testing.md": TESTING,
        base + "operations.md": OPERATIONS,
        base + "errors.md": ERRORS,
        base + "features/hello.md": FEATURE,
        base + "test-cases/hello.yaml": CASES % values,
        base + "contracts/errors.yaml": "# Format: references/prd-format.md, \"Contract YAML shapes\".\n{}\n",
        base + "stacks/python.md": PYTHON_STACK,
        base + f"stacks/{second}.md": its["file"],
    })
    if second == "sh":
        _write(repo, {"sh/tests/run": SH_RUN})
        (repo / "sh/tests/run").chmod(0o755)
    subprocess.run(["uv", "lock", "-q"], cwd=repo, check=True)
    _tool(repo, str(PLUGIN / "scripts/prd_hooks.py"), "vendor", PRD)
    _tool(repo, str(repo / ".prd-toolkit/prd_block.py"), PRD)
    if not (repo / "CLAUDE.md").is_file():
        sys.exit("stacks_repo: prd_block wrote no CLAUDE.md")
    commit(repo, f"Add hello: the PRD approved at 1.0.0, to be built in python and {second}\n\nRefs: FR-001", ".",
           date="2026-01-02T12:00:00+0000")
    status = git(repo, "status", "--porcelain").strip()
    if status:
        sys.exit(f"stacks_repo: the tree is not clean:\n{status}")


if __name__ == "__main__":
    args = sys.argv[1:]
    if len(args) == 1:
        main(args[0])
    elif len(args) == 3 and args[1] == "--second" and args[2] in SECOND:
        main(args[0], args[2])
    else:
        sys.exit(USAGE)
