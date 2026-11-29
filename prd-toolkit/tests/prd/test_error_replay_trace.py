"""error-replay, FR-322: resolve, replay and check a fix proven by trace (test-cases/error-replay.yaml)."""
from __future__ import annotations

from error_replay_support import (  # noqa: F401
    CHECK, REPLAY, assert_left_as_it_was, assert_worktrees_same_and_scratch_empty, case, files, given,
    ledger_with,
)

RESOLVE = "python ERROR resolve docs/prd/orders"
TRACE_FIX = "trace, PRD 1.0.0, fixed in <removal>"
TRACE_FLAGS = ("prd_error: --trace takes --commit and --version, and no --t, --run, --red-run, --level, "
               "--ci-run or --not-a-defect\n")


def _errors_md_is(case, key: str) -> None:
    """docs/prd/orders/errors.md is byte for byte files.<key>."""
    got, want = case.errors_md(), files(key).encode("utf-8")
    assert got == want, f"--- errors.md\n{got.decode('utf-8', 'replace')}--- want files.{key}\n{files(key)}"


# -- resolve --trace ---------------------------------------------------------------------------------------------

@given("R0", "RT", "RF", "RRS", "RRM", "RO")
def test_resolve_trace_writes_the_line(case):
    """@prd T-322.1"""
    res = case.run(f"{RESOLVE} E-001 --trace --commit <removal> --version 1.0.0")
    case.expect(res, exit=0, stdout="E-001 resolved code bug\n", stderr="")
    case.expect_errors_md(ledger_with("ledger_open", "Resolution: trace, PRD 1.0.0, fixed in <removal>"))
    assert_worktrees_same_and_scratch_empty(res)


@given("R0", "RT", "RF", "RRS", "RRM", "RO")
def test_resolve_trace_flags_refused(case):
    """@prd T-322.2"""
    for flags in (
        "--trace --commit <removal> --version 1.0.0 --t T-006.1",
        "--trace --commit <removal> --version 1.0.0 --not-a-defect gone",
        "--trace --commit <removal>",
        "--trace --version 1.0.0",
        "--trace --red-run tests/test_stale.py --commit <removal> --level integration",
    ):
        res = case.run(f"{RESOLVE} E-001 {flags}")
        case.expect(res, exit=2, stdout="", stderr=TRACE_FLAGS)
        _errors_md_is(case, "ledger_open")


@given("R0", "RT", "RF", "RRS", "RRM", "RO")
def test_resolve_trace_other_flag_rules_come_first(case):
    """@prd T-322.3"""
    run_1 = case.run(f"{RESOLVE} E-001 --trace --level integration --commit <removal> --version 1.0.0")
    case.expect(run_1, exit=2, stdout="",
                stderr="prd_error: --red-run takes --commit and --level, and no --t, --version, --run or "
                       "--not-a-defect\n")
    _errors_md_is(case, "ledger_open")
    run_2 = case.run(f"{RESOLVE} E-001 --trace --ci-run https://ci.example.com/orders/runs/42 "
                     "--commit <removal> --version 1.0.0")
    case.expect(run_2, exit=2, stdout="",
                stderr="prd_error: --ci-run takes --version, and no --t, --commit, --run, --red-run, --level or "
                       "--not-a-defect\n")
    _errors_md_is(case, "ledger_open")


@given("R0", "RT", "RF", "RRS", "RRM", "RO")
def test_resolve_trace_bad_commit_and_version(case):
    """@prd T-322.4"""
    run_1 = case.run(f"{RESOLVE} E-001 --trace --commit ABCDEF1 --version 1.0.0")
    case.expect(run_1, exit=2, stdout="",
                stderr="prd_error: commit must be 7 to 40 lowercase hex digits; got 'ABCDEF1'\n")
    _errors_md_is(case, "ledger_open")
    run_2 = case.run(f"{RESOLVE} E-001 --trace --commit <removal> --version 1.0")
    case.expect(run_2, exit=2, stdout="", stderr="prd_error: version must be X.Y.Z; got '1.0'\n")
    _errors_md_is(case, "ledger_open")


@given("R0", "RT", "RF", "RRS", "RRM", "RO")
def test_resolve_trace_no_such_entry(case):
    """@prd T-322.5"""
    res = case.run(f"{RESOLVE} E-009 --trace --commit <removal> --version 1.0.0")
    case.expect(res, exit=1, stdout="", stderr="refused: E-009 is not an entry\n")
    _errors_md_is(case, "ledger_open")


@given("R0", "RT", "RF", "RRS", "RRM", "RP")
def test_resolve_trace_entry_not_confirmed(case):
    """@prd T-322.6"""
    res = case.run(f"{RESOLVE} E-001 --trace --commit <removal> --version 1.0.0")
    case.expect(res, exit=1, stdout="", stderr="refused: E-001 is not confirmed\n")
    _errors_md_is(case, "ledger_proposed")


@given("R0", "RT", "RF", "RRS", "RRM", "RE", resolution=TRACE_FIX)
def test_resolve_trace_already_resolved(case):
    """@prd T-322.7"""
    before = case.errors_md()
    res = case.run(f"{RESOLVE} E-001 --trace --commit <removal> --version 1.0.0")
    case.expect(res, exit=1, stdout="", stderr="refused: E-001 is already resolved\n")
    assert case.errors_md() == before, "errors.md changed"


@given("R0", "RT", "RF", "RRS", "RRM", "RG")
def test_resolve_trace_spec_gap_refused(case):
    """@prd T-322.8"""
    res = case.run(f"{RESOLVE} E-001 --trace --commit <removal> --version 1.0.0")
    case.expect(res, exit=1, stdout="",
                stderr="refused: E-001 is classed spec gap; a trace fix resolves a code bug only\n")
    _errors_md_is(case, "ledger_spec")


@given("R0", "RT", "RF", "RRS", "RRX", "RO")
def test_resolve_trace_commit_changes_code(case):
    """@prd T-322.9"""
    res = case.run(f"{RESOLVE} E-001 --trace --commit <removal> --version 1.0.0")
    case.expect(res, exit=1, stdout="",
                stderr="refused: <removal> changes src/calc.py, which lies under no test root; "
                       "a trace fix changes tests only\n")
    _errors_md_is(case, "ledger_open")


@given("R0", "RT", "RF", "RRT", "RRM", "RO")
def test_resolve_trace_replay_fails_after(case):
    """@prd T-322.10"""
    res = case.run(f"{RESOLVE} E-001 --trace --commit <removal> --version 1.0.0")
    case.expect(res, exit=1, stdout="",
                stderr="refused: E-001: trace fails on <removal>: tests/test_old.py:1: test-cites-live: "
                       "cites T-006.9, which does not exist in the PRD\n")
    _errors_md_is(case, "ledger_open")
    assert_worktrees_same_and_scratch_empty(res)


@given("R0", "RT", "RF", "RL", "RRL", "RO")
def test_resolve_trace_no_stale_citation_before(case):
    """@prd T-322.11"""
    res = case.run(f"{RESOLVE} E-001 --trace --commit <removal> --version 1.0.0")
    case.expect(res, exit=1, stdout="",
                stderr="refused: E-001: trace finds no stale citation on <removal>^; "
                       "<removal> did not turn it green\n")
    _errors_md_is(case, "ledger_open")


@given("R0", "RT", "RF", "RRS", "RRX", "RG")
def test_resolve_trace_class_before_paths(case):
    """@prd T-322.12"""
    res = case.run(f"{RESOLVE} E-001 --trace --commit <removal> --version 1.0.0")
    case.expect(res, exit=1, stdout="",
                stderr="refused: E-001 is classed spec gap; a trace fix resolves a code bug only\n")
    _errors_md_is(case, "ledger_spec")


# -- replay of a trace fix ---------------------------------------------------------------------------------------

@given("R0", "RT", "RF", "RRS", "RRM", "RE", resolution=TRACE_FIX)
def test_replay_trace_holds(case):
    """@prd T-322.13"""
    res = case.run(REPLAY)
    case.expect(res, exit=0, stdout="E-001: trace fails on <removal>^ and passes on <removal>\n", stderr="")
    assert_left_as_it_was(res)


@given("R0", "RT", "RF", "RRS", "RRM", "RE", "RRW", resolution=TRACE_FIX)
def test_replay_trace_takes_trees_as_committed(case):
    """@prd T-322.14"""
    res = case.run(REPLAY)
    case.expect(res, exit=0, stdout="E-001: trace fails on <removal>^ and passes on <removal>\n", stderr="")
    assert_left_as_it_was(res)


@given("R0", "RT", "RF", "RRT", "RRM", "RE", resolution=TRACE_FIX)
def test_replay_trace_fails_after(case):
    """@prd T-322.15"""
    res = case.run(REPLAY)
    case.expect(res, exit=1,
                stdout="E-001: trace fails on <removal>: tests/test_old.py:1: test-cites-live: cites T-006.9, "
                       "which does not exist in the PRD\n",
                stderr="")
    assert_left_as_it_was(res)


@given("R0", "RT", "RF", "RL", "RRL", "RE", resolution=TRACE_FIX)
def test_replay_trace_no_stale_citation_before(case):
    """@prd T-322.16"""
    res = case.run(REPLAY)
    case.expect(res, exit=1,
                stdout="E-001: trace finds no stale citation on <removal>^; <removal> did not turn it green\n",
                stderr="")
    assert_left_as_it_was(res)


@given("R0", "RT", "RF", "RRS", "RRM", "RE", resolution=TRACE_FIX)
def test_replay_trace_json(case):
    """@prd T-322.17"""
    res = case.run(REPLAY + " --json")
    case.expect(res, exit=0, stderr="")
    doc = case.expect_json_at(res, {
        "outcome": "holds",
        "subject": "trace",
        "reason": None,
        "findings": [],
        "runs.0.commit": "FULL(removal^)",
        "runs.0.when": "before",
        "runs.0.argument": "docs/prd/orders",
        "runs.0.exit": 1,
        "runs.0.timed_out": False,
        "runs.1.commit": "FULL(removal)",
        "runs.1.when": "after",
        "runs.1.argument": "docs/prd/orders",
        "runs.1.exit": 0,
        "runs.1.timed_out": False,
    })
    assert isinstance(doc["runs"], list) and len(doc["runs"]) == 2, doc
    assert_left_as_it_was(res)


# -- check of a trace fix ----------------------------------------------------------------------------------------

@given("R0", "RT", "RF", "RRS", "RRM", "RK", "RE", resolution=TRACE_FIX)
def test_check_trace_fix_passes(case):
    """@prd T-322.18"""
    res = case.run(CHECK)
    case.expect(res, exit=0, stdout="", stderr="")
    assert_left_as_it_was(res)


@given("R0", "RK", "REC", resolution="trace, PRD 2.0.0, fixed in 0000000")
def test_check_trace_fix_class_ancestor_and_version(case):
    """@prd T-322.19"""
    res = case.run(CHECK)
    case.expect(res, exit=1,
                stdout="errors.md: E-001: a trace fix resolves a code bug only\n"
                       "errors.md: E-001: commit 0000000 is not an ancestor of HEAD\n"
                       "errors.md: E-001: PRD 2.0.0 is above the PRD version 1.0.0\n",
                stderr="")
    assert_left_as_it_was(res)


@given("R0", "RT", "RF", "RRS", "RRX", "RK", "RE", resolution="trace, PRD 0.9.0, fixed in <removal>")
def test_check_trace_fix_changelog_and_paths(case):
    """@prd T-322.20"""
    res = case.run(CHECK)
    case.expect(res, exit=1,
                stdout="errors.md: E-001: PRD 0.9.0 has no changelog row\n"
                       "errors.md: E-001: commit <removal> changes src/calc.py, which lies under no test root\n",
                stderr="")
    assert_left_as_it_was(res)


# -- the help catalogue ------------------------------------------------------------------------------------------

@given()
def test_help_names_the_trace_fix(case):
    """@prd T-322.21"""
    res = case.run("python HELP --key kind.E", cwd=case.tmp)
    case.expect(res, exit=0, stderr="")
    for text in (
        "`trace, PRD <X.Y.Z>, fixed in <commit>` (code bug)",
        "`-, PRD <X.Y.Z>, CI run <url>` (environment, standard)",
        "`fixed in <commit>, red run <test id> [<level>]` (code bug)",
    ):
        assert text in res.stdout, f"stdout does not hold {text!r}\n{res.detail()}"
