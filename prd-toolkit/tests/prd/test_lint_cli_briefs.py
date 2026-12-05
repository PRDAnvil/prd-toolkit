"""lint-cli FR-365: lint runs the brief rules on briefs/<name>.md only (test-cases/lint-cli.yaml).

The cases run on the briefs cases' terms (testing.md, the briefs paragraph): <tmp> is tmp_path resolved,
<tmp>/plugins.json is written before the first step, and B0 and the edits are imported from briefs_support.py.
"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))

from briefs_support import B0, brief_edit  # noqa: E402
from lint_cli_support import BRIEFS_UNSET, briefs_terms, run  # noqa: E402


@pytest.fixture
def briefs_tmp(request, tmp_path, monkeypatch) -> Path:
    """<tmp> after the case's setup: B0, then each edit in order. A step that cannot be done raises here, in
    pytest's setup phase, so the test ends as an error, not a failure."""
    tmp = briefs_terms(tmp_path, monkeypatch)
    B0(tmp)
    for step in request.param:
        brief_edit(tmp, step)
    return tmp


def edits(*steps: str):
    return pytest.mark.parametrize("briefs_tmp", [steps], indirect=True, ids=["edits"])


def lint(tmp: Path):
    return run(["docs/prd/orders"], cwd=tmp, unset=BRIEFS_UNSET)


@edits("L 32: One line per order of the month you ask for.")
def test_t365_1_brief_rules_run(briefs_tmp):
    """@prd T-365.1"""
    r = lint(briefs_tmp)
    assert r.exit == 1, (r.stdout, r.stderr)
    assert r.stderr == ""
    want = ("docs/prd/orders/briefs/reports.md:32: brief-claim-unmarked: "
            "a paragraph in '## What you'll see' has no ids marker\n")
    assert want in r.stdout, r.stdout


@edits(
    "L 34: - The report ends with the month's total. <!-- ids: FR-099 -->",
    "L 28: Dana wants <x> each month.",
    'I 63: ["%AS% A-09: Reports run monthly]", "%NC%: which month comes first?]"]',
)
def test_t365_2_no_other_rule_on_a_brief(briefs_tmp):
    """@prd T-365.2"""
    r = lint(briefs_tmp)
    assert r.exit == 1, (r.stdout, r.stderr)
    assert r.stderr == ""
    lines = r.stdout.splitlines()
    assert [line for line in lines if "briefs/" in line] == [
        "docs/prd/orders/briefs/reports.md:34: brief-id-unknown: FR-099 is in no member PRD"
    ], r.stdout
    for text in ("A-09", "which month comes first", "<x>"):
        assert not [line for line in lines if text in line], (text, r.stdout)


@edits(
    "W briefs/old/reports.md: brief_reports",
    "W briefs/notes.txt: brief_reports",
    "E briefs/old/reports.md 32: One line per order.",
    "E briefs/notes.txt 32: One line per order.",
)
def test_t365_3_only_direct_md_files(briefs_tmp):
    """@prd T-365.3"""
    r = lint(briefs_tmp)
    assert r.stderr == ""
    assert "briefs/" not in r.stdout, r.stdout
