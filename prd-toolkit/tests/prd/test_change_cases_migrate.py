"""Move a format-1 PRD to format 2 (features/change.md FR-517; test-cases/change.yaml)."""
from __future__ import annotations

import json

from change_support import (
    F2_HEADER, FN, G0, GC, GF, GN, LC, LO, LR, LW, LX, REPO, ROW_1_0_0_F2, StepError, _step_git, append, case,
    diff, exit_is, git_in_tmp, git_out, given, head_sha, ledger_lines, line_matches, named, no_file_changes,
    prd_ids_absent, prd_md_lines, run_case, snapshot, stderr_is, stderr_single_line_starts, stdout_is,
    stdout_is_today, whole_line,
)

__all__ = ["case"]

MIGRATE = "python CHANGE migrate docs/prd/orders"


def release() -> str:
    """<release>: the `version` of <repo>/prd-toolkit/.claude-plugin/plugin.json."""
    return json.loads((REPO / "prd-toolkit" / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))["version"]


@given(G0, FN)
def test_t517_1_migrate_writes_format_2_and_records(case):
    """@prd T-517.1"""
    before = snapshot(case.tmp)
    r = run_case(case, MIGRATE)
    exit_is(r, 0)
    stderr_is(r, "")
    row = f"| (patch) | CH-001 | <today> | format: 2 (prd-toolkit {release()}); pending | - |"
    stdout_is_today(case, r, "CH-001\n" + row + "\n")
    lines = prd_md_lines(case)
    assert lines[2:4] == ["version: 1.0.0", "format: 2"], lines[2:4]
    assert len(lines) == 94, f"prd.md has {len(lines)} lines, not 94"
    assert lines[90:93] == [F2_HEADER, "|---|---|---|---|---|", ROW_1_0_0_F2], lines[90:93]
    assert len(r.lines) == 2 and lines[93] == r.lines[1], f"line 94 {lines[93]!r}\n{r}"
    ledger = ledger_lines(case.tmp, "prd-ids", "orders.ids")
    assert ledger and line_matches(case, ledger[-1], "CH-001 <today> claim"), ledger
    staged = git_out(case, "diff", "--cached", "--quiet")
    assert staged.exit == 0, f"git diff --cached --quiet\n{staged}"
    assert head_sha(case) == case.shas["G0"], "HEAD is not the commit G0 made"
    outside = [path for path in diff(before, snapshot(case.tmp)) if path != "docs/prd/orders/prd.md"]
    assert outside == [], f"files outside prd.md changed: {outside}"


_FR008 = ["", "### FR-008 Refuse an empty file", "Status: approved", "Acceptance (EARS):",
          "- AC-008.1 If the import file is empty, the importer shall exit 2."]


@named("in <tmp2>/other: branch other, which changes the PRD folder, pushed to origin")
def _other_branch(c):
    other = c.tmp2 / "other"
    _step_git(c, "other", other, "switch", "-q", "-c", "other", "origin/main")
    path = other / "docs" / "prd" / "orders" / "features" / "import.md"
    if not path.is_file():
        raise StepError(f"other: {path} does not exist")
    text = path.read_bytes().decode("utf-8")
    if text and not text.endswith("\n"):
        text += "\n"
    path.write_bytes((text + "".join(line + "\n" for line in _FR008)).encode("utf-8"))
    _step_git(c, "other", other, "commit", "-q", "-am", "other")
    _step_git(c, "other", other, "push", "-q", "origin", "other")


@named("in <tmp2>/other: branch side, which changes only README.md, pushed to origin")
def _side_branch(c):
    other = c.tmp2 / "other"
    _step_git(c, "side", other, "switch", "-q", "-c", "side", "origin/main")
    (other / "README.md").write_bytes(b"x\n")
    _step_git(c, "side", other, "add", "README.md")
    _step_git(c, "side", other, "commit", "-q", "-m", "side")
    _step_git(c, "side", other, "push", "-q", "origin", "side")


@given(G0, FN, LO, LC, _other_branch, _side_branch)
def test_t517_2_warns_of_a_branch_that_changes_the_folder(case):
    """@prd T-517.2"""
    r = run_case(case, MIGRATE)
    exit_is(r, 0)
    stderr_is(r, "migrate: other changes docs/prd/orders; land it before the first format-2 change\n")
    assert r.lines and r.lines[0] == "CH-001", str(r)
    assert prd_md_lines(case)[3] == "format: 2"


_FORMAT_3 = whole_line("prd.md", "format: 2", "format: 3")


@given(G0, GF)
def test_t517_3_format_refusals(case):
    """@prd T-517.3"""
    before = snapshot(case.tmp)
    r1 = run_case(case, MIGRATE)
    no_file_changes(before, case)
    case.steps(_FORMAT_3, GC)
    before = snapshot(case.tmp)
    r2 = run_case(case, MIGRATE)
    no_file_changes(before, case)
    exit_is(r1, 1)
    stdout_is(r1, "")
    stderr_is(r1, "refused: orders is already format 2\n")
    exit_is(r2, 1)
    stdout_is(r2, "")
    stderr_is(r2, "refused: migrate moves a format-1 PRD; orders is format 3\n")
    prd_ids_absent(case)


_APPEND_X = append("features/import.md", "x", name="append the line `x` to features/import.md")
_CHECKOUT_IMPORT = git_in_tmp("in <tmp>: git checkout -- docs/prd/orders/features/import.md",
                              ["checkout", "--", "docs/prd/orders/features/import.md"])
_REMOVE_ORIGIN = git_in_tmp("in <tmp>: git remote remove origin", ["remote", "remove", "origin"])
_WHEN_HEADER = whole_line("prd.md", "| Version | Date | Change | IDs |", "| Version | When | Change | IDs |")


@given(G0, FN)
def test_t517_4_refusals_write_nothing(case):
    """@prd T-517.4"""
    results = []
    for setup in ((_APPEND_X,), (_CHECKOUT_IMPORT, LX), (_REMOVE_ORIGIN, _WHEN_HEADER, GC), (GN, GC)):
        case.steps(*setup)
        before = snapshot(case.tmp)
        results.append(run_case(case, MIGRATE))
        no_file_changes(before, case)
    r1, r2, r3, r4 = results
    exit_is(r1, 1)
    stdout_is(r1, "")
    stderr_is(r1, "refused: docs/prd/orders has uncommitted changes; commit or set them aside first\n")
    exit_is(r2, 1)
    stdout_is(r2, "")
    stderr_single_line_starts(r2, "refused: cannot reach the remote origin: ")
    assert r2.err_lines[0].endswith("; retry when it is reachable"), str(r2)
    exit_is(r3, 1)
    stdout_is(r3, "")
    stderr_is(r3, "refused: §14's header is not | Version | Date | Change | IDs |\n")
    exit_is(r4, 1)
    stdout_is(r4, "")
    stderr_is(r4, "refused: §14 has no changelog table\n")
    prd_ids_absent(case)


@given(G0, FN, LO, LR(["FR-007 2026-12-01 seed"]), LW(5))
def test_t517_5_lost_claim_puts_the_edits_back(case):
    """@prd T-517.5"""
    before = snapshot(case.tmp)
    r = run_case(case, MIGRATE)
    exit_is(r, 1)
    stdout_is(r, "")
    stderr_is(r, "refused: 5 claims in a row lost the race to another claim; retry\n")
    no_file_changes(before, case)
    committed = git_out(case, "show", f"{case.shas['G0']}:docs/prd/orders/prd.md")
    assert committed.exit == 0, str(committed)
    assert (case.orders / "prd.md").read_bytes() == committed.out, "prd.md is not as G0 committed it"
    ledger = ledger_lines(case.tmp2 / "origin.git", "prd-ids", "orders.ids")
    assert not any(line.startswith("CH-") for line in ledger), ledger
