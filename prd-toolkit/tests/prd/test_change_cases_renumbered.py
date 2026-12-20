"""The change cases of FR-561: `prd change record --renumbered <old>=<new>` notes a renumbered block in the §14 row.

Every input and expected value comes from test-cases/change.yaml (T-561.1 to T-561.5), features/change.md
(AC-561.1 to AC-561.3) and testing.md (Harness, Setup steps, the change paragraph).
"""
from __future__ import annotations

from change_support import (
    F2, G0, GA, GF, Case, assert_lines, exit_is, given, git_out, ledger_lines, prd_md_lines, stderr_is,
    stdout_is, stdout_is_today,
)
from change_support import case  # noqa: F401  (the `case` fixture @given parametrizes)

RECORD = "python CHANGE record docs/prd/orders --base HEAD --bump minor --change 'Refuse an empty file'"
ROW_IDS = "FR-008, AC-008.1, T-008.1, renumbered FR-002 -> FR-008"


def _prd_md(c: Case) -> bytes:
    return c.path("prd.md").read_bytes()


def _run_unchanged(c: Case, command: str):
    """One run; prd.md is byte-identical after it to what it was just before it."""
    before = _prd_md(c)
    r = c.run(command)
    assert _prd_md(c) == before, f"prd.md changed by `{command}`\n{r}"
    return r


@given(G0, GA)
def test_renumbered_pair_given_twice_written_once_format_1(case):
    """@prd T-561.1"""
    r = case.run(f"{RECORD} --renumbered FR-002=FR-008 --renumbered FR-002=FR-008")
    exit_is(r, 0)
    stderr_is(r, "")
    assert_lines(case, r.lines, ["1.1.0", f"| 1.1.0 | <today> | Refuse an empty file; pending | {ROW_IDS} |"])
    # prd.md's last line is the row the run printed.
    assert prd_md_lines(case)[-1] == r.lines[1], f"prd.md's last line is {prd_md_lines(case)[-1]!r}\n{r}"
    # git diff --cached --name-only prints nothing.
    staged = git_out(case, "diff", "--cached", "--name-only")
    assert staged.exit == 0 and staged.out == b"", f"git diff --cached --name-only\n{staged}"


@given(G0, GF, F2, GA)
def test_renumbered_pair_format_2(case):
    """@prd T-561.2"""
    r = case.run(f"{RECORD} --renumbered FR-002=FR-008")
    exit_is(r, 0)
    stderr_is(r, "")
    stdout_is_today(case, r,
                    f"CH-001\n| (minor) | CH-001 | <today> | Refuse an empty file; pending | {ROW_IDS} |\n")
    lines = prd_md_lines(case)
    assert lines[2] == "version: 1.0.0", f"prd.md line 3 is {lines[2]!r}"
    assert lines[-1] == r.lines[1], f"prd.md's last line is {lines[-1]!r}\n{r}"


@given(G0, GA)
def test_renumbered_refusals(case):
    """@prd T-561.3"""
    runs = [
        (f"{RECORD} --renumbered FR-099=FR-008", "refused: renumbered FR-099: no block at the base\n"),
        (f"{RECORD} --renumbered FR-002=FR-001", "refused: renumbered FR-001: not a block this change adds\n"),
        (f"{RECORD} --renumbered FR-099=FR-001", "refused: renumbered FR-099: no block at the base\n"),
    ]
    for command, stderr in runs:
        r = _run_unchanged(case, command)
        exit_is(r, 1)
        stdout_is(r, "")
        stderr_is(r, stderr)


@given(G0, GA)
def test_renumbered_malformed_values(case):
    """@prd T-561.4"""
    runs = [
        (f"{RECORD} --renumbered FR-002",
         "record: --renumbered FR-002 is not <old>=<new> with two different FR or NFR IDs"),
        (f"{RECORD} --renumbered FR-008=FR-008",
         "record: --renumbered FR-008=FR-008 is not <old>=<new> with two different FR or NFR IDs"),
        (f"{RECORD} --renumbered UJ-01=FR-008",
         "record: --renumbered UJ-01=FR-008 is not <old>=<new> with two different FR or NFR IDs"),
    ]
    for command, line in runs:
        r = _run_unchanged(case, command)
        exit_is(r, 2)
        stdout_is(r, "")
        assert line in r.err_lines, f"no stderr line {line!r}\n{r}"


@given(G0, GF, F2, GA)
def test_renumbered_refusal_claims_no_change_number(case):
    """@prd T-561.5"""
    r1 = _run_unchanged(case, f"{RECORD} --renumbered FR-099=FR-008")
    exit_is(r1, 1)
    stdout_is(r1, "")
    stderr_is(r1, "refused: renumbered FR-099: no block at the base\n")

    r2 = case.run(f"{RECORD} --renumbered FR-002=FR-008")
    exit_is(r2, 0)
    assert r2.lines and r2.lines[0] == "CH-001", f"stdout's first line is not 'CH-001'\n{r2}"

    ch = [line for line in ledger_lines(case.tmp, "prd-ids", "orders.ids") if line.startswith("CH-")]
    assert len(ch) == 1 and ch[0].startswith("CH-001 "), f"CH- lines of prd-ids:orders.ids: {ch!r}"
