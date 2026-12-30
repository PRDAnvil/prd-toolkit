"""What the format reference says of a stack file beyond what FR-305 pins: the `Tools` line and the standards jobs
(hooks-install AC-114.8; #219)."""
from pathlib import Path

ROOT = Path(__file__).parent.parent
FORMAT = ROOT / "references/prd-format.md"


def flat(path: Path) -> str:
    return " ".join(path.read_text(encoding="utf-8").split())


def test_tools_line_says_what_a_standards_job_takes():
    t = flat(FORMAT)
    assert "names a program the stack's build needs. Lint checks nothing in this line." in t
    assert ("In the generated CI file, a `standards-<n>` job whose linter command starts with one of these words runs "
            "the stack's `Runner setup` commands first.") in t
