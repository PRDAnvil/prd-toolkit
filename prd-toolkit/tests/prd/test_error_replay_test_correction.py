"""error-replay, FR-508: resolve, replay and check a test correction proven by one run on <corr>
(test-cases/error-replay.yaml, T-508.1 to T-508.23).

Every input and expected value comes from the case it cites; the steps and names (<corr>, FULL(corr), files.<key>)
from testing.md (Setup steps, the error-replay paragraph and its table) through error_replay_support.py.
"""
from __future__ import annotations

from error_replay_support import (  # noqa: F401  (case is the fixture)
    CHECK,
    REPLAY,
    assert_left_as_it_was,
    assert_worktrees_same_and_scratch_empty,
    case,
    files,
    given,
    json_at,
    ledger_with,
)

RESOLVE = "python ERROR resolve docs/prd/orders"
CORRECTED = "T-006.1 [integration], PRD 1.0.0, test corrected in <corr>"
TC_USAGE = ("prd_error: --test-correction takes --t, --commit and --version, and no --run, --red-run, --level, "
            "--ci-run, --trace or --not-a-defect\n")


def _runs_leave_ledger(case, runs, key):
    """Each (command, exit, stderr) run prints no stdout; after each, errors.md is byte for byte files.<key>."""
    want = files(key).encode("utf-8")
    for command, exit, stderr in runs:
        res = case.run(command)
        case.expect(res, exit=exit, stdout="", stderr=stderr)
        assert case.errors_md() == want, f"errors.md is not files.{key} after: {command}"


# -- resolve --test-correction (AC-508.1 to AC-508.7) ---------------------------------------------------------------

@given("R0", "RF", "RUW", "RTC", "RIO")
def test_resolve_writes_the_test_correction(case):
    """@prd T-508.1"""
    res = case.run(f"{RESOLVE} E-001 --test-correction --t T-006.1 --version 1.0.0 --commit <corr>")
    case.expect(res, exit=0, stdout="E-001 resolved invalid requirement\n", stderr="")
    case.expect_errors_md(ledger_with("ledger_invalid_open", f"Resolution: {CORRECTED}"))
    assert_worktrees_same_and_scratch_empty(res)


@given("R0", "RF", "RUW", "RTC", "RIO")
def test_resolve_test_correction_usage_line(case):
    """@prd T-508.2"""
    base = f"{RESOLVE} E-001 --test-correction"
    _runs_leave_ledger(case, [
        (f"{base} --t T-006.1 --version 1.0.0", 2, TC_USAGE),
        (f"{base} --commit <corr> --version 1.0.0", 2, TC_USAGE),
        (f"{base} --t T-006.1 --commit <corr>", 2, TC_USAGE),
        (f"{base} --t T-006.1 --version 1.0.0 --commit <corr> --run 20261120T000000Z-a", 2, TC_USAGE),
        (f"{base} --not-a-defect gone", 2, TC_USAGE),
    ], "ledger_invalid_open")


@given("R0", "RF", "RUW", "RTC", "RIO")
def test_resolve_test_correction_other_usage_lines_come_first(case):
    """@prd T-508.3"""
    base = f"{RESOLVE} E-001 --test-correction"
    _runs_leave_ledger(case, [
        (f"{base} --t T-006.1 --version 1.0.0 --commit <corr> --level integration", 2,
         "prd_error: --red-run takes --commit and --level, and no --t, --version, --run or --not-a-defect\n"),
        (f"{base} --ci-run https://ci.example.com/orders/runs/42 --t T-006.1 --version 1.0.0", 2,
         "prd_error: --ci-run takes --version, and no --t, --commit, --run, --red-run, --level or "
         "--not-a-defect\n"),
        (f"{base} --trace --t T-006.1 --commit <corr> --version 1.0.0", 2,
         "prd_error: --trace takes --commit and --version, and no --t, --run, --red-run, --level, --ci-run or "
         "--not-a-defect\n"),
    ], "ledger_invalid_open")


@given("R0", "RF", "RUW", "RTC", "RIO")
def test_resolve_test_correction_value_checks(case):
    """@prd T-508.4"""
    base = f"{RESOLVE} E-001 --test-correction"
    _runs_leave_ledger(case, [
        (f"{base} --t X-006.1 --version 1.0.0 --commit <corr>", 2, "prd_error: not a T-id: 'X-006.1'\n"),
        (f"{base} --t T-006.1 --version 1.0.0 --commit ABCDEF1", 2,
         "prd_error: commit must be 7 to 40 lowercase hex digits; got 'ABCDEF1'\n"),
        (f"{base} --t T-006.1 --version 1.0 --commit <corr>", 2, "prd_error: version must be X.Y.Z; got '1.0'\n"),
    ], "ledger_invalid_open")


@given("R0", "RF", "RUW", "RTC", "RO")
def test_resolve_test_correction_refuses_no_entry_and_a_code_bug(case):
    """@prd T-508.5"""
    _runs_leave_ledger(case, [
        (f"{RESOLVE} E-009 --test-correction --t T-006.1 --version 1.0.0 --commit <corr>", 1,
         "refused: E-009 is not an entry\n"),
        (f"{RESOLVE} E-001 --test-correction --t T-006.1 --version 1.0.0 --commit <corr>", 1,
         "refused: E-001 is classed code bug; a test correction resolves an invalid requirement only\n"),
    ], "ledger_open")


@given("R0", "RF", "RUW", "RTC", "RP")
def test_resolve_test_correction_refuses_an_unconfirmed_entry(case):
    """@prd T-508.6"""
    _runs_leave_ledger(case, [
        (f"{RESOLVE} E-001 --test-correction --t T-006.1 --version 1.0.0 --commit <corr>", 1,
         "refused: E-001 is not confirmed\n"),
    ], "ledger_proposed")


@given("R0", "RF", "RUW", "RTC", "REI", resolution=CORRECTED)
def test_resolve_test_correction_refuses_a_resolved_entry(case):
    """@prd T-508.7"""
    before = case.errors_md()
    res = case.run(f"{RESOLVE} E-001 --test-correction --t T-006.1 --version 1.0.0 --commit <corr>")
    case.expect(res, exit=1, stdout="", stderr="refused: E-001 is already resolved\n")
    assert case.errors_md() == before, "errors.md changed"


@given("R0", "RF", "RUW", "RTC", "RIO")
def test_resolve_test_correction_refuses_by_the_test_case(case):
    """@prd T-508.8"""
    _runs_leave_ledger(case, [
        (f"{RESOLVE} E-001 --test-correction --t T-006.9 --version 1.0.0 --commit <corr>", 1,
         "refused: T-006.9 has no test case\n"),
        (f"{RESOLVE} E-001 --test-correction --t T-005.2 --version 1.0.0 --commit <corr>", 1,
         "refused: judged has no One test command; add the One test column to testing.md Levels through "
         "/prd-toolkit:prd-change\n"),
    ], "ledger_invalid_open")


@given("R0", "RF", "RUW", "RTCX", "RIO")
def test_resolve_test_correction_refuses_a_path_under_no_test_root(case):
    """@prd T-508.9"""
    _runs_leave_ledger(case, [
        (f"{RESOLVE} E-001 --test-correction --t T-006.1 --version 1.0.0 --commit <corr>", 1,
         "refused: <corr> changes src/calc.py, which lies under no test root; a test correction changes tests "
         "only\n"),
    ], "ledger_invalid_open")


@given("R0", "RF", "RUW", "RTCF", "RIO")
def test_resolve_test_correction_refuses_a_replay_that_does_not_hold(case):
    """@prd T-508.10"""
    res = case.run(f"{RESOLVE} E-001 --test-correction --t T-006.1 --version 1.0.0 --commit <corr>")
    case.expect(res, exit=1, stdout="", stderr="refused: E-001: T-006.1 fails on <corr>: tests/test_total.py\n")
    assert case.errors_md() == files("ledger_invalid_open").encode("utf-8"), "errors.md changed"
    assert_worktrees_same_and_scratch_empty(res)


@given("R0", "RF", "RUW", "RTCX", "RG")
def test_resolve_test_correction_class_refused_before_case_and_paths(case):
    """@prd T-508.11"""
    stderr = "refused: E-001 is classed spec gap; a test correction resolves an invalid requirement only\n"
    _runs_leave_ledger(case, [
        (f"{RESOLVE} E-001 --test-correction --t T-006.1 --version 1.0.0 --commit <corr>", 1, stderr),
        (f"{RESOLVE} E-001 --test-correction --t T-006.9 --version 1.0.0 --commit <corr>", 1, stderr),
    ], "ledger_spec")


@given("R0", "RF", "RUW", "RTCX", "RIO")
def test_resolve_test_correction_case_refused_before_paths(case):
    """@prd T-508.12"""
    _runs_leave_ledger(case, [
        (f"{RESOLVE} E-001 --test-correction --t T-006.9 --version 1.0.0 --commit <corr>", 1,
         "refused: T-006.9 has no test case\n"),
    ], "ledger_invalid_open")


# -- replay of a test correction (AC-508.8 to AC-508.12) -------------------------------------------------------------

@given("R0", "RF", "RUW", "RTCF", "REI", "RW", resolution=CORRECTED)
def test_replay_takes_the_tree_of_corr_as_committed(case):
    """@prd T-508.13"""
    res = case.run(REPLAY)
    case.expect(res, exit=1, stdout="E-001: T-006.1 fails on <corr>: tests/test_total.py\n", stderr="")
    assert_left_as_it_was(res)


@given("R0", "RF", "RUW", "RTC", "REI", resolution=CORRECTED)
def test_replay_holds_when_the_test_passes_on_corr(case):
    """@prd T-508.14"""
    res = case.run(REPLAY)
    case.expect(res, exit=0, stdout="E-001: T-006.1 passes on <corr>, which changes tests only\n", stderr="")
    assert_left_as_it_was(res)


@given("R0", "RF", "RUW", "RTCX", "REI", resolution=CORRECTED)
def test_replay_finds_a_path_under_no_test_root(case):
    """@prd T-508.15"""
    res = case.run(REPLAY)
    case.expect(res, exit=1, stdout="E-001: <corr> changes src/calc.py, which lies under no test root\n", stderr="")
    assert_left_as_it_was(res)


@given("R0", "RF", "RUW", "RTCN", "REI", resolution=CORRECTED)
def test_replay_finds_no_citing_test_in_corr(case):
    """@prd T-508.16"""
    res = case.run(REPLAY)
    case.expect(res, exit=1, stdout="E-001: T-006.1 is cited by no test in <corr>\n", stderr="")
    assert_left_as_it_was(res)


@given("R0", "RF", "RUW", "RTCK", "REI", resolution=CORRECTED)
def test_replay_finds_a_known_failing_tag_in_corr(case):
    """@prd T-508.17"""
    res = case.run(REPLAY)
    case.expect(res, exit=1, stdout="E-001: T-006.1 is tagged known-failing on E-001 in <corr>\n", stderr="")
    assert_left_as_it_was(res)


@given("R0", "RF", "RUW", "RTCF", "REI", resolution=CORRECTED)
def test_replay_reports_a_file_that_fails_on_corr(case):
    """@prd T-508.18"""
    res = case.run(REPLAY)
    case.expect(res, exit=1, stdout="E-001: T-006.1 fails on <corr>: tests/test_total.py\n", stderr="")
    assert_left_as_it_was(res)


@given("R0", "RF", "RUW", "RTC", "REI", resolution=CORRECTED)
def test_replay_json_makes_one_run_after(case):
    """@prd T-508.19"""
    res = case.run(REPLAY + " --json")
    case.expect(res, exit=0, stderr="")
    doc = case.expect_json_at(res, {
        "outcome": "holds",
        "subject": "T-006.1",
        "reason": None,
        "findings": [],
        "runs.0.commit": "FULL(corr)",
        "runs.0.when": "after",
        "runs.0.argument": "tests/test_total.py",
        "runs.0.exit": 0,
        "runs.0.timed_out": False,
    })
    # relations: the list at the key `runs` holds exactly one entry: no run is made on <corr>^.
    runs = json_at(doc, "runs")
    assert isinstance(runs, list) and len(runs) == 1, doc
    assert_left_as_it_was(res)


# -- check of a test correction (AC-508.13) --------------------------------------------------------------------------

@given("R0", "RF", "RUW", "RTC", "RK", "REI", resolution=CORRECTED)
def test_check_passes_a_test_correction(case):
    """@prd T-508.20"""
    res = case.run(CHECK)
    case.expect(res, exit=0, stdout="", stderr="")
    assert_left_as_it_was(res)


@given("R0", "RF", "RUW", "RTCX", "RK", "RE", resolution="T-006.9 [integration], PRD 2.0.0, test corrected in <corr>")
def test_check_prints_every_finding_in_order(case):
    """@prd T-508.21"""
    res = case.run(CHECK)
    case.expect(res, exit=1,
                stdout="errors.md: E-001: a test correction resolves an invalid requirement only\n"
                       "errors.md: E-001: T-006.9 has no test case\n"
                       "errors.md: E-001: PRD 2.0.0 is above the PRD version 1.0.0\n"
                       "errors.md: E-001: commit <corr> changes src/calc.py, which lies under no test root\n",
                stderr="")
    assert_left_as_it_was(res)


@given("R0", "RK", "REI", resolution="T-006.1 [integration], PRD 0.9.0, test corrected in 0000000")
def test_check_commit_names_nothing_and_no_changelog_row(case):
    """@prd T-508.22"""
    res = case.run(CHECK)
    case.expect(res, exit=1,
                stdout="errors.md: E-001: commit 0000000 is not an ancestor of HEAD\n"
                       "errors.md: E-001: PRD 0.9.0 has no changelog row\n",
                stderr="")
    assert_left_as_it_was(res)


# -- the shipped help catalogue (AC-508.14) ---------------------------------------------------------------------------

@given()
def test_help_kind_e_names_the_test_correction(case):
    """@prd T-508.23"""
    res = case.run("python HELP --key kind.E", cwd=case.tmp)
    case.expect(res, exit=0, stderr="")
    for text in ("`<T-id> [<level>], PRD <X.Y.Z>, test corrected in <commit>` (invalid requirement)",
                 "`trace, PRD <X.Y.Z>, fixed in <commit>` (code bug)"):
        assert text in res.stdout, f"stdout does not hold {text!r}:\n{res.stdout}"
