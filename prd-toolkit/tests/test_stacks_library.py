"""The stacks library (prdlint/stacks.py): the project's main stack, an area's main stack, and what a stack file holds."""
from pathlib import Path

import yaml

from prdlint import model, stacks

FIXTURES = Path(__file__).resolve().parents[2] / "docs/prd/prd-toolkit/contracts/fixtures"

MAIN_STACK_LINE = "- Main stack: python\n"
PRD_MD = f"""---
prd: orders
version: 1.0.0
status: Approved
owner: Sample Owner
updated: 2026-12-27
---

# Orders service

## 1. Metadata & stack

- Language: Python 3.12
{MAIN_STACK_LINE}
## 2. Summary & goals

The orders service imports order files.
"""


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="")


def _feature(title: str, target: str, fr: str) -> str:
    """A features file: its level-1 heading, an optional Target: line, then its first requirement."""
    return f"# {title}\n\n{target}### {fr} A requirement\nStatus: approved\n"


def _main_stacks(folder: Path) -> list:
    prd = model.load(folder)
    return [stacks.project_main(prd)] + [stacks.main_stack(prd, area) for area in ("api", "import", "reports", "nfr")]


def test_an_areas_main_stack_is_its_target_lines_stack_else_the_projects(tmp_path):
    """@prd T-570.1"""
    folder = tmp_path / "docs/prd/orders"
    _write(folder / "prd.md", PRD_MD)
    _write(folder / "features/api.md", _feature("API", "Target: stack go\n\n", "FR-001"))
    _write(folder / "features/import.md", _feature("Import", "", "FR-002"))
    _write(folder / "features/reports.md", _feature("Reports", "Target: stack Go\n\n", "FR-003"))

    assert _main_stacks(folder) == ["python", "go", "python", "python", "python"]
    prd = model.load(folder)
    # reports' Target: line is malformed, since Go is no stack name: the area takes the project's main stack
    assert sorted(prd.targets) == ["api"]
    assert prd.profile_problems == [("features/reports.md", 3, model.TARGET_GRAMMAR)]

    assert PRD_MD.count(MAIN_STACK_LINE) == 1
    _write(folder / "prd.md", PRD_MD.replace(MAIN_STACK_LINE, ""))
    assert _main_stacks(folder) == [None, "go", None, None, None]


def _orders(folder: Path) -> Path:
    """Fixture lint-cli/orders, each key's text written to folder/<key>."""
    for rel, text in yaml.safe_load((FIXTURES / "lint-cli/orders.yaml").read_text(encoding="utf-8")).items():
        _write(folder / rel, text)
    return folder


def _edit(path: Path, old: str, new: str) -> None:
    text = path.read_text(encoding="utf-8")
    assert text.count(old) == 1, f"{path.name}: expected exactly one {old!r}"
    _write(path, text.replace(old, new))


def test_load_gives_each_configured_stack_and_no_stack_without_a_stacks_folder(tmp_path):
    """@prd T-572.8"""
    texts = yaml.safe_load((FIXTURES / "stacks/texts.yaml").read_text(encoding="utf-8"))
    first = _orders(tmp_path / "first/docs/prd/orders")
    _edit(first / "prd.md", "---\nprd: orders\n", "---\nformat: 3\nprd: orders\n")
    _edit(first / "prd.md", "- Language: Python 3.12\n", "- Language: Python 3.12\n- Main stack: python\n")
    _write(first / "stacks/python.md", texts["python"])
    _write(first / "stacks/go.md", texts["go"])

    found, findings = stacks.load(model.load(first))
    assert findings == []
    assert sorted(found) == ["go", "python"]
    python, go = found["python"], found["go"]
    assert (python.name, go.name) == ("python", "go")

    assert list(python.deliverables) == ["code"]
    assert (python.deliverables["code"].name, python.deliverables["code"].step) == ("code", None)
    assert list(go.deliverables) == ["binary-linux-amd64"]
    binary = go.deliverables["binary-linux-amd64"]
    assert (binary.name, binary.step, binary.output, binary.runs_on) == (
        "binary-linux-amd64", "GOOS=linux GOARCH=amd64 go build -o dist/orders ./cmd/orders", "go/dist/orders", "Linux on Intel")

    assert go.profile["Language"] == "Go 1.27 or later"
    assert go.areas == {"import": ["go/cmd/orders/**", "go/internal/**"]}
    assert list(go.built) == ["FR-001"]
    row = go.built["FR-001"]
    assert (row.status, row.digest, row.commit) == ("verified", "9c1e04a77b2f", "4b57c73b")
    assert python.areas == {} and python.built == {}

    second = _orders(tmp_path / "second/docs/prd/orders")
    assert stacks.load(model.load(second)) == ({}, [])
