"""prdlint.trace over a PRD with a second stack: the citations under one stack's own roots."""
import os
import subprocess
from pathlib import Path

import yaml

from prdlint import model, trace

FIXTURES = Path(__file__).resolve().parents[2] / "docs/prd/prd-toolkit/contracts/fixtures"
GIT_OWN = ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR")
CITE = "@" + "prd"  # built from parts: trace reads every whole citation under this repository's test roots as one


def _fixture(name: str) -> dict:
    return yaml.safe_load((FIXTURES / f"{name}.yaml").read_text(encoding="utf-8"))


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _lines(path: Path) -> list[str]:
    return path.read_text(encoding="utf-8").split("\n")


def _set_line(path: Path, number: int, old: str, new: str) -> None:
    """Line `number` of the file, which must read `old`, becomes `new`."""
    lines = _lines(path)
    assert lines[number - 1] == old, f"{path.name} line {number} is {lines[number - 1]!r}"
    lines[number - 1] = new
    path.write_text("\n".join(lines), encoding="utf-8")


def _insert_after(path: Path, old: str, new: str) -> None:
    """The line `new` goes in directly after the first line that reads `old`."""
    lines = _lines(path)
    at = lines.index(old)
    path.write_text("\n".join(lines[:at + 1] + [new] + lines[at + 1:]), encoding="utf-8")


def _two_stacks(tmp: Path) -> Path:
    """The scratch repository of steps N0E, KS, KL and KB:l_built_unit (testing.md, Setup steps): the orders PRD
    of fixture status-next/empty with python as its main stack and go as a second one whose test root is `go/`;
    T-001.1 is a unit case, which tests/test_orders.py cites on its line 2."""
    texts = _fixture("trace/texts")
    for rel, text in _fixture("status-next/empty").items():  # N0E
        _write(tmp / rel, text)
    env = {key: value for key, value in os.environ.items() if key not in GIT_OWN}
    subprocess.run(["git", "init", "-q"], cwd=tmp, env=env, check=True)
    folder = tmp / "docs/prd/orders"
    _insert_after(folder / "prd.md", "prd: orders", "format: 3")  # KS: after line 2
    _insert_after(folder / "prd.md", "- Language: Python 3.12", "- Main stack: python")
    _write(folder / "stacks/python.md", texts["python"])
    _write(folder / "stacks/go.md", texts["go"])
    _set_line(folder / "features/import.md", 8, "Tests: T-001.1 [integration]  (test-cases/import.yaml)",
              "Tests: T-001.1 [unit]  (test-cases/import.yaml)")  # KL: TL:unit
    _set_line(folder / "test-cases/import.yaml", 3, "  level: integration", "  level: unit")
    _set_line(folder / "stacks/go.md", 26, "| FR-001 | verified | 1aa52525ed0b | 4b57c73b |", texts["l_built_unit"])  # KB
    return folder


def _go_test(path: Path) -> None:
    """A test of the go stack, which cites T-001.1 on its line 2."""
    _write(path, f"package orders\n// {CITE} T-001.1\n")


def _go_roots(folder: Path, roots: str) -> None:
    """Step KR: the Test roots line of the go stack's file reads `roots`."""
    _set_line(folder / "stacks/go.md", 7, "- Test roots: `go/`", f"- Test roots: {roots}")


def test_citations_in_gives_the_citations_under_one_stacks_own_roots(tmp_path):
    """@prd T-083.10"""
    folder = _two_stacks(tmp_path)
    _go_test(tmp_path / "go/import_test.go")  # KG
    prd = model.load(folder)

    assert trace.citations_in(prd, tmp_path, "python") == {"T-001.1": [("tests/test_orders.py", 2)]}
    assert trace.citations_in(prd, tmp_path, "go") == {"T-001.1": [("go/import_test.go", 2)]}
    assert trace.citations_in(prd, tmp_path, "rust") == {}  # the PRD configures no stack rust


def test_citations_in_reads_no_test_root_that_holds_the_prd_folder(tmp_path):
    """@prd T-597.9"""
    folder = _two_stacks(tmp_path / "two")  # the scratch repository of T-597.3
    assert f"{CITE} T-001.1" in (folder / "testing.md").read_text(encoding="utf-8")  # what `docs/` would give
    _go_roots(folder, "`docs/`, `go/tests/`")
    _go_test(tmp_path / "two/go/tests/import_test.go")
    assert trace.citations_in(model.load(folder), tmp_path / "two", "go") == {"T-001.1": [("go/tests/import_test.go", 2)]}

    folder = _two_stacks(tmp_path / "one")  # the scratch repository of T-597.4
    _go_roots(folder, "`docs/`")
    assert trace.citations_in(model.load(folder), tmp_path / "one", "go") == {}
