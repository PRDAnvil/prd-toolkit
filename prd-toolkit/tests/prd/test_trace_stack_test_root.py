"""FR-597: a stack's test root that meets the PRD folder or the vendored toolkit (test-cases/trace.yaml)."""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

from trace_support import (
    AT_PRD, RUN_TIMEOUT, SetupError, append_line, assert_exact_lines, cite, given_steps, go_cite, orders,
    replace_in_line, run_trace, scratch, subprocess_env, write_lines,
)

__all__ = ["scratch"]

PRD = "docs/prd/orders"
FINDING = "docs/prd/orders/stacks/go.md:7: stack-test-root: Test roots: "


# -- the steps the cases write out in words --

def go_tests_file(tmp: Path) -> None:
    write_lines(tmp / "go/tests/import_test.go", ["package orders", go_cite("T-001.1")])


def docs_tests_file(tmp: Path) -> None:
    write_lines(tmp / "docs-tests/import_test.go", ["package orders", go_cite("T-001.1")])
    if (tmp / "gotests").exists():
        raise SetupError(f"{tmp / 'gotests'} exists")


def symbolic_links(tmp: Path) -> None:
    (tmp / "gotests").symlink_to("docs", target_is_directory=True)
    (tmp / "top").symlink_to(".", target_is_directory=True)


def shared_root_docs(tmp: Path) -> None:
    replace_in_line(orders(tmp) / "testing.md", 18, "Test roots: `tests/`", "Test roots: `docs/`")


def main_stack_root_docs(tmp: Path) -> None:
    append_line(orders(tmp) / "stacks/python.md", "- Test roots: `docs/`")


def no_git(tmp: Path) -> None:
    shutil.rmtree(tmp / ".git")
    proc = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=tmp, env=subprocess_env(),
                          capture_output=True, timeout=RUN_TIMEOUT)
    if proc.returncode == 0:
        raise SetupError(f"{tmp} lies inside a git checkout")


def cite_in_prd_folder(tmp: Path) -> None:
    write_lines(orders(tmp) / "tests/test_orders.py", [cite("T-001.1")])


def assert_findings(tmp: Path, lines: list[str]) -> None:
    result = run_trace(tmp, PRD)
    assert_exact_lines(result.stdout, lines)
    assert result.stderr == ""
    assert result.exit == 1


def assert_silent(tmp: Path) -> None:
    result = run_trace(tmp, PRD)
    assert result.stdout == ""
    assert result.stderr == ""
    assert result.exit == 0


@given_steps("N0E", "KS", "KR:`docs/`")
def test_root_holds_the_prd_folder(scratch):
    """@prd T-597.1"""
    assert_findings(scratch, [FINDING + "docs/ holds the PRD folder"])


@given_steps("N0E", "KS", "KR:`docs/prd/orders`, `docs/prd/orders/test-cases/`, `docs/prd/orders/gotests/`, "
                          "`.prd-toolkit/`, `.prd-toolkit/prdlint`")
def test_roots_that_are_or_lie_inside_a_folder(scratch):
    """@prd T-597.2"""
    assert_findings(scratch, [
        FINDING + ".prd-toolkit/ is .prd-toolkit/",
        FINDING + ".prd-toolkit/prdlint is inside .prd-toolkit/",
        FINDING + "docs/prd/orders is the PRD folder",
        FINDING + "docs/prd/orders/gotests/ is inside the PRD folder",
        FINDING + "docs/prd/orders/test-cases/ is inside the PRD folder",
    ])


@given_steps("N0E", "KS", "KL", "KB:l_built_unit", "KR:`docs/`, `go/tests/`", go_tests_file)
def test_other_root_is_still_read(scratch):
    """@prd T-597.3"""
    assert_findings(scratch, [FINDING + "docs/ holds the PRD folder"])


@given_steps("N0E", "KS", "KL", "KB:l_built_unit", "KR:`docs/`")
def test_reported_root_gives_no_citation(scratch):
    """@prd T-597.4"""
    assert_findings(scratch, [
        "docs/prd/orders/features/import.md:8: status-current: FR-001 is verified in stack go but T-001.1 has no "
        "citing test",
        "docs/prd/orders/features/import.md:8: t-implemented: T-001.1 (FR-001) is cited by no test under the test "
        "roots of stack go; add `" + AT_PRD + " T-001.1` to the test that proves it there",
        FINDING + "docs/ holds the PRD folder",
    ])


@given_steps("N0E", "KS", "KR:`gotests/`, `top/`", symbolic_links)
def test_symbolic_links_are_followed(scratch):
    """@prd T-597.5"""
    assert_findings(scratch, [
        FINDING + "gotests/ holds the PRD folder",
        FINDING + "top/ holds .prd-toolkit/",
        FINDING + "top/ holds the PRD folder",
    ])


@given_steps("N0E", "KS", "KR:`docs-tests/`, `gotests/`", docs_tests_file)
def test_roots_beside_the_folders(scratch):
    """@prd T-597.6"""
    assert_silent(scratch)


@given_steps("N0E", shared_root_docs, "KS", main_stack_root_docs)
def test_shared_and_main_stack_roots_are_not_checked(scratch):
    """@prd T-597.7"""
    assert_silent(scratch)


@given_steps("N0E", "KS", no_git, cite_in_prd_folder)
def test_no_git_checkout(scratch):
    """@prd T-597.8"""
    assert_silent(scratch)
