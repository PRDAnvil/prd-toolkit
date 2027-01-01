"""The Stack column of the Practices table (test-cases/practices.yaml; FR-048 to FR-051 and FR-055)."""
from __future__ import annotations

import pytest

from practices_support import (
    CONTEXT, LINT, ORDERS_REL, P0, PG, PGL, PRACTICES, PS, PSB, PSH, PSL, PSN, PSR, PSU, check, one_json_line, run,
    same, setup,
)

SOURCES = [
    {"id": "S-01", "title": "Python style guide", "location": "https://example.com/python-style",
     "covers": "Python", "read": "2026-11-01", "decision": "approved", "line": 7},
    {"id": "S-02", "title": "Team notes — imports", "location": "docs/notes/imports.md",
     "covers": "the importer", "read": "2026-11-02", "decision": "declined", "line": 8},
]

# The seven rows of texts.stacked as the --json document gives them, without the key `stack`.
ROWS = [
    {"id": "P-01", "source": "S-01", "glob": "src/**/*.py", "applies_to": "code",
     "practice": "Each public function has a docstring.", "line": 14},
    {"id": "P-02", "source": "S-01", "glob": "tests/*.py", "applies_to": "code",
     "practice": "Each test names the case it proves in its docstring.", "line": 15},
    {"id": "P-03", "source": "S-01", "glob": "-", "applies_to": "prd",
     "practice": "Each acceptance criterion names one observable result.", "line": 16},
    {"id": "P-04", "source": "S-01", "glob": "go/orders/*.go", "applies_to": "code",
     "practice": "Each exported function of the importer has a comment.", "line": 17},
    {"id": "P-05", "source": "S-01", "glob": "go/tests/*.go", "applies_to": "code",
     "practice": "Each generated Go test names its generator.", "line": 18},
    {"id": "P-06", "source": "S-01", "glob": "go/go.mod", "applies_to": "code",
     "practice": "The module path is example/orders.", "line": 19},
    {"id": "P-07", "source": "S-01", "glob": "go/*.md", "applies_to": "code",
     "practice": "Each note is dated.", "line": 20},
]

KEYS = ["id", "source", "glob", "applies_to", "practice", "line"]


def document(practices: list) -> dict:
    return {"interface": 1, "kind": "practices", "sources": SOURCES, "practices": practices}


def with_stacks(*stacks) -> list:
    assert len(stacks) == len(ROWS)
    return [{**row, "stack": stack} for row, stack in zip(ROWS, stacks)]


@pytest.fixture
def state(tmp_path, request):
    """Run the case's setup steps, so a step that cannot be done ends the test as an error."""
    setup(tmp_path, *request.param)
    return tmp_path


def steps(*names):
    return pytest.mark.parametrize("state", [names], indirect=True, ids=["state"])


def implement(tmp, *args):
    return run(tmp, CONTEXT, ORDERS_REL, *args, "--for", "implement")


def check_practices_part(r, lines: list[str]) -> None:
    check(r, exit=0, stderr="", pack_part_lines={"Practices": lines})


@steps(P0, PG, PS)
def test_stack_cells_are_read(state):
    """@prd T-048.4"""
    r = run(state, PRACTICES, "--json", ORDERS_REL)
    check(r, exit=0, stderr="",
          stdout_json_keys_at={"practices.0": [*KEYS, "stack"], "practices.1": [*KEYS, "stack"]},
          stdout_json=document(with_stacks(None, "python", "go", None, "python", "go", None)))


@steps(P0, PG, PS, PSH)
def test_sixth_column_with_another_header_names_no_stack(state):
    """@prd T-048.5"""
    r = run(state, PRACTICES, "--json", ORDERS_REL)
    check(r, exit=0, stderr="",
          stdout_json=document(with_stacks(None, None, None, None, None, None, None)))


@steps(P0, PG, PGL, PS, PSR)
def test_lint_reports_an_unknown_stack(state):
    """@prd T-049.15"""
    r = run(state, LINT, ORDERS_REL)
    check(r, exit=1, stderr="", stdout_exact_lines=[
        "docs/prd/orders/practices.md:17: practices: practice P-04: Stack 'rust' is not a stack of this PRD",
    ])


@steps(P0, PS, PSR)
def test_lint_ignores_the_column_with_no_stacks_folder(state):
    """@prd T-049.16"""
    r = run(state, LINT, ORDERS_REL)
    check(r, exit=0, stderr="", stdout="")


@steps(P0, PG, PGL, PS, PSR, PSH)
def test_lint_ignores_a_sixth_column_with_another_header(state):
    """@prd T-049.17"""
    r = run(state, LINT, ORDERS_REL)
    check(r, exit=0, stderr="", stdout="")


@steps(P0, PG, PGL, PS, PSR, PSL)
def test_lint_reports_the_heading_in_lower_case(state):
    """@prd T-049.18"""
    r = run(state, LINT, ORDERS_REL)
    check(r, exit=1, stderr="", stdout_exact_lines=[
        "docs/prd/orders/practices.md:12: practices: the sixth heading of the Practices table is 'stack'; "
        "write Stack, or no practice names a stack",
    ])


@steps(P0, PG, PGL, PS, PSU)
def test_lint_reports_the_heading_in_capitals(state):
    """@prd T-049.19"""
    r = run(state, LINT, ORDERS_REL)
    check(r, exit=1, stderr="", stdout_exact_lines=[
        "docs/prd/orders/practices.md:12: practices: the sixth heading of the Practices table is 'STACK'; "
        "write Stack, or no practice names a stack",
    ])


@steps(P0, PG, PGL, PS, PSB)
def test_lint_reports_the_heading_in_backticks(state):
    """@prd T-049.20"""
    r = run(state, LINT, ORDERS_REL)
    check(r, exit=1, stderr="", stdout_exact_lines=[
        "docs/prd/orders/practices.md:12: practices: the sixth heading of the Practices table is '`Stack`'; "
        "write Stack, or no practice names a stack",
    ])


@steps(P0, PS, PSL)
def test_lint_ignores_the_heading_with_no_stacks_folder(state):
    """@prd T-049.21"""
    r = run(state, LINT, ORDERS_REL)
    check(r, exit=0, stderr="", stdout="")


@steps(P0, PG, PS)
def test_list_prints_the_stack(state):
    """@prd T-050.4"""
    r1 = run(state, PRACTICES, ORDERS_REL)
    check(r1, exit=0, stderr="", stdout_exact_lines=[
        "S-01 (approved, read 2026-11-01): Python style guide, https://example.com/python-style; covers Python",
        "S-02 (declined, read 2026-11-02): Team notes — imports, docs/notes/imports.md; covers the importer",
        "P-01 (S-01, code, src/**/*.py): Each public function has a docstring.",
        "P-02 (S-01, code, tests/*.py, python): Each test names the case it proves in its docstring.",
        "P-03 (S-01, prd, -, go): Each acceptance criterion names one observable result.",
        "P-04 (S-01, code, go/orders/*.go): Each exported function of the importer has a comment.",
        "P-05 (S-01, code, go/tests/*.go, python): Each generated Go test names its generator.",
        "P-06 (S-01, code, go/go.mod, go): The module path is example/orders.",
        "P-07 (S-01, code, go/*.md): Each note is dated.",
    ])
    r2 = run(state, PRACTICES, ORDERS_REL, "--paths", "go/tests/import_test.go", "go/go.mod", "go/NOTES.md")
    check(r2, exit=0, stderr="", stdout_exact_lines=[
        "P-05 (S-01, code, go/tests/*.go, python): Each generated Go test names its generator.",
        "P-06 (S-01, code, go/go.mod, go): The module path is example/orders.",
        "P-07 (S-01, code, go/*.md): Each note is dated.",
    ])


@steps(P0, PS)
def test_no_stacks_folder_ignores_the_column(state):
    """@prd T-051.5"""
    r1 = run(state, PRACTICES, "--json", ORDERS_REL)
    check(r1, exit=0, stderr="", stdout_json_keys_at={"practices.1": KEYS}, stdout_json=document(ROWS))
    r2 = run(state, PRACTICES, ORDERS_REL)
    check(r2, exit=0, stderr="", stdout_exact_lines=[
        "S-01 (approved, read 2026-11-01): Python style guide, https://example.com/python-style; covers Python",
        "S-02 (declined, read 2026-11-02): Team notes — imports, docs/notes/imports.md; covers the importer",
        "P-01 (S-01, code, src/**/*.py): Each public function has a docstring.",
        "P-02 (S-01, code, tests/*.py): Each test names the case it proves in its docstring.",
        "P-03 (S-01, prd, -): Each acceptance criterion names one observable result.",
        "P-04 (S-01, code, go/orders/*.go): Each exported function of the importer has a comment.",
        "P-05 (S-01, code, go/tests/*.go): Each generated Go test names its generator.",
        "P-06 (S-01, code, go/go.mod): The module path is example/orders.",
        "P-07 (S-01, code, go/*.md): Each note is dated.",
    ])


# The Practices part of a pack whose stack is python (T-055.12, and T-055.13's second run).
PYTHON_PART = [
    "## Practices", "",
    "P-01 (S-01): Each public function has a docstring.", "",
    "P-02 (S-01, `tests/*.py`): Each test names the case it proves in its docstring.", "",
    "P-05 (S-01, `go/tests/*.go`): Each generated Go test names its generator.", "",
]


@steps(P0, PG, PS)
def test_second_stack_pack_holds_its_own_practices(state):
    """@prd T-055.11"""
    r = implement(state, "--area", "import", "--stack", "go")
    check_practices_part(r, [
        "## Practices", "",
        "P-04 (S-01): Each exported function of the importer has a comment.", "",
        "P-06 (S-01, `go/go.mod`): The module path is example/orders.", "",
        "P-07 (S-01): Each note is dated.", "",
    ])


@steps(P0, PG, PS)
def test_main_stack_pack_holds_its_own_practices(state):
    """@prd T-055.12"""
    check_practices_part(implement(state, "--area", "import"), PYTHON_PART)
    check_practices_part(implement(state, "--area", "import", "--stack", "python"), PYTHON_PART)


@steps(P0, PG, PS, PSR)
def test_practice_of_an_unknown_stack_is_in_no_pack(state):
    """@prd T-055.13"""
    check_practices_part(implement(state, "--area", "import", "--stack", "go"), [
        "## Practices", "",
        "P-06 (S-01, `go/go.mod`): The module path is example/orders.", "",
        "P-07 (S-01): Each note is dated.", "",
    ])
    check_practices_part(implement(state, "--area", "import"), PYTHON_PART)


@steps(P0, PG, PS, PSN)
def test_no_practice_for_the_stack_prints_none(state):
    """@prd T-055.14"""
    r = implement(state, "--area", "import", "--stack", "go")
    check_practices_part(r, ["## Practices", "", "None.", ""])


@steps(P0, PG, PS)
def test_json_parts_hold_the_stack_practices(state):
    """@prd T-055.15"""
    r = run(state, CONTEXT, "--json", ORDERS_REL, "--area", "import", "--stack", "go", "--for", "implement")
    check(r, exit=0, stderr="")
    entries = [p for p in one_json_line(r)["parts"] if p["title"] == "Practices"]
    assert [e["id"] for e in entries] == ["P-04", "P-06", "P-07"]
    assert [e["line"] for e in entries] == [17, 19, 20]
    want = {"title": "Practices", "id": "P-06", "file": "practices.md", "line": 19,
            "text": "P-06 (S-01, `go/go.mod`): The module path is example/orders.",
            "stale": False, "counted": True, "moved": None}
    assert same(entries[1], want), f"{entries[1]!r} != {want!r}"


@steps(P0, PS)
def test_no_stacks_folder_chooses_by_glob(state):
    """@prd T-055.16"""
    check_practices_part(implement(state, "--area", "import"), [
        "## Practices", "",
        "P-01 (S-01): Each public function has a docstring.", "",
        "P-02 (S-01): Each test names the case it proves in its docstring.", "",
    ])
