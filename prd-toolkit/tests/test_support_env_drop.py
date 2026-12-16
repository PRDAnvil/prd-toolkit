"""E-197: every helper of the black-box tests drops the variables testing.md's Subprocess environment names.

testing.md, Harness, Subprocess environment: a script runs with the runner's environment minus PYTHONIOENCODING,
PYTHONPATH, PYTHONHOME, PRD_LINT_CI, PRD_HELP_DIR and PRD_IDS_IDENTITY. PRD_HELP_DIR replaced PRD_HELP_FILE
(contracts/config.yaml), so a drop list that names PRD_HELP_FILE is stale. A drop list is a literal tuple, list or set
of strings in a `tests/prd/*_support.py` that names PRD_LINT_CI."""
import ast
from pathlib import Path

SUPPORT = Path(__file__).resolve().parent / "prd"
REQUIRED = ("PYTHONIOENCODING", "PYTHONPATH", "PYTHONHOME", "PRD_LINT_CI", "PRD_HELP_DIR", "PRD_IDS_IDENTITY")
STALE = "PRD_HELP_FILE"


def _drop_lists(path: Path):
    """(line, names) of each literal tuple, list or set of strings in the file that names PRD_LINT_CI."""
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"), filename=str(path))):
        if isinstance(node, (ast.Tuple, ast.List, ast.Set)) and node.elts and all(
                isinstance(e, ast.Constant) and isinstance(e.value, str) for e in node.elts):
            names = [e.value for e in node.elts]
            if "PRD_LINT_CI" in names:
                yield node.lineno, names


def test_support_files_have_drop_lists():
    assert any(True for p in sorted(SUPPORT.glob("*_support.py")) for _ in _drop_lists(p))


def test_every_drop_list_matches_the_subprocess_environment():
    wrong = []
    for path in sorted(SUPPORT.glob("*_support.py")):
        for line, names in _drop_lists(path):
            missing = [n for n in REQUIRED if n not in names]
            if missing or STALE in names:
                wrong.append(f"{path.name}:{line}: missing {missing}" + (f", names {STALE}" if STALE in names else ""))
    assert wrong == []
