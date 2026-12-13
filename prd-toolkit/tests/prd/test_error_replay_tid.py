"""error-replay, FR-076: replay an entry resolved with a T-id (test-cases/error-replay.yaml)."""
from __future__ import annotations

from error_replay_support import REPLAY, assert_left_as_it_was, case, given  # noqa: F401

FIX = "T-006.1 [integration], PRD 1.0.0, fixed in <fix>"
HOLDS = "E-001: T-006.1 fails on <fix>^ and passes on <fix>\n"


@given("R0", "RT", "RF", "RL", "RE", resolution=FIX)
def test_only_cited_files_run(case):
    """@prd T-076.1"""
    res = case.run(REPLAY)
    case.expect(res, exit=0, stdout=HOLDS, stderr="")
    assert_left_as_it_was(res)


@given("R0", "RF", "RT", "RL", "RE", resolution=FIX)
def test_test_committed_after_its_fix(case):
    """@prd T-076.2"""
    res = case.run(REPLAY)
    case.expect(res, exit=0, stdout=HOLDS, stderr="")
    assert_left_as_it_was(res)


@given("R0", "RTS", "RF", "RE", resolution=FIX)
def test_path_with_a_space_is_one_argument(case):
    """@prd T-076.3"""
    run_1 = case.run(REPLAY)
    case.expect(run_1, exit=0, stdout=HOLDS, stderr="")
    assert_left_as_it_was(run_1)
    run_2 = case.run(REPLAY + " --json")
    case.expect(run_2, exit=0, stderr="")
    case.expect_json_at(run_2, {
        "outcome": "holds",
        "runs.0.argument": "tests/test total.py",
        "runs.1.argument": "tests/test total.py",
    })
    assert_left_as_it_was(run_2)


@given("R0", "RT", "RM", "RE", resolution="T-006.1 [integration], PRD 1.0.0, fixed in <merge>")
def test_merge_fix_uses_first_parent(case):
    """@prd T-076.4"""
    run_1 = case.run(REPLAY)
    case.expect(run_1, exit=0, stdout="E-001: T-006.1 fails on <merge>^ and passes on <merge>\n", stderr="")
    assert_left_as_it_was(run_1)
    run_2 = case.run(REPLAY + " --json")
    case.expect(run_2, exit=0, stderr="")
    case.expect_json_at(run_2, {
        "runs.0.commit": "FULL(merge^)",
        "runs.0.when": "before",
        "runs.1.commit": "FULL(merge)",
        "runs.1.when": "after",
    })
    assert_left_as_it_was(run_2)


@given("R0", "RTP", "RF", "RE", resolution=FIX)
def test_passes_on_the_bug(case):
    """@prd T-076.5"""
    res = case.run(REPLAY)
    case.expect(res, exit=1, stdout="E-001: T-006.1 passes on <fix>^; <fix> did not turn it green\n", stderr="")
    assert_left_as_it_was(res)


@given("R0", "RT", "RS", "RE", resolution=FIX)
def test_fails_on_the_fix(case):
    """@prd T-076.6"""
    res = case.run(REPLAY)
    case.expect(res, exit=1, stdout="E-001: T-006.1 fails on <fix>: tests/test_total.py\n", stderr="")
    assert_left_as_it_was(res)


@given("R0", "RT", "RF", "RL", "RE", "RN", resolution=FIX)
def test_harness_that_needs_the_checkout(case):
    """@prd T-076.7"""
    # run_1: the One test command RN names passes in the repository's own checkout, which holds .ready.
    run_1 = case.run("python3 tools/needs.py tests/test_total.py")
    case.expect(run_1, exit=0)
    # run_2: in a fresh clone .ready is absent, so the command exits 3 on both trees and the proof does not hold.
    run_2 = case.run(REPLAY)
    case.expect(run_2, exit=1, stdout="E-001: T-006.1 fails on <fix>: tests/test_total.py\n", stderr="")
    assert_left_as_it_was(run_2)


@given("R0", "RT", "RF", "RE", resolution="T-007.1 [integration], PRD 1.0.0, fixed in <fix>")
def test_cited_by_no_test(case):
    """@prd T-076.8"""
    run_1 = case.run(REPLAY)
    case.expect(run_1, exit=1, stdout="E-001: T-007.1 is cited by no test in HEAD7\n", stderr="")
    assert_left_as_it_was(run_1)
    run_2 = case.run(REPLAY + " --json")
    case.expect(run_2, exit=1, stderr="")
    case.expect_json(run_2, {
        "interface": 1,
        "kind": "error-replay",
        "entry": "E-001",
        "outcome": "findings",
        "subject": "T-007.1",
        "reason": None,
        "findings": ["E-001: T-007.1 is cited by no test in HEAD7"],
        "runs": [],
    })
    assert_left_as_it_was(run_2)


@given("R0", "RT", "RF", "RL", "REU", "RW", resolution=FIX)
def test_uncommitted_resolution_takes_head_tests(case):
    """@prd T-076.9"""
    res = case.run(REPLAY)
    case.expect(res, exit=0, stdout=HOLDS, stderr="")
    assert_left_as_it_was(res)


@given("R0", "R2T", "R2F", "R2U", "R2G", "RE", resolution=FIX)
def test_proof_commit_skips_a_tagged_fix(case):
    """@prd T-076.10"""
    # The fix commit tags T-006.1 known-failing, so the proof commit is the commit un-mark; the resolving
    # commit's tests (fix 2) would fail on <fix>, whose mean is still wrong.
    run_1 = case.run(REPLAY)
    case.expect(run_1, exit=0, stdout=HOLDS, stderr="")
    assert_left_as_it_was(run_1)
    run_2 = case.run(REPLAY + " --json")
    case.expect(run_2, exit=0, stderr="")
    case.expect_json_at(run_2, {
        "outcome": "holds",
        "runs.0.argument": "tests/test_two.py",
        "runs.0.when": "before",
        "runs.0.exit": 1,
        "runs.1.argument": "tests/test_two.py",
        "runs.1.when": "after",
        "runs.1.exit": 0,
    })
    assert_left_as_it_was(run_2)


@given("R0", "RKM", "RF", "RUW", "RCC", "RTW", "RE", resolution=FIX)
def test_case_correction_moves_proof_to_the_rewrite(case):
    """@prd T-076.11"""
    # E-112: the commit correct cites E-001 and changes T-006.1's test case, so the proof commit is the commit
    # rewrite, the first test rewrite after it, and not the commit un-mark, whose test fails on every tree.
    run_1 = case.run(REPLAY)
    case.expect(run_1, exit=0, stdout=HOLDS, stderr="")
    assert_left_as_it_was(run_1)
    run_2 = case.run(REPLAY + " --json")
    case.expect(run_2, exit=0, stderr="")
    case.expect_json_at(run_2, {
        "outcome": "holds",
        "runs.0.argument": "tests/test_total.py",
        "runs.0.when": "before",
        "runs.0.exit": 1,
        "runs.1.argument": "tests/test_total.py",
        "runs.1.when": "after",
        "runs.1.exit": 0,
    })
    assert_left_as_it_was(run_2)


@given("R0", "RKM", "RF", "RUW", "RCX", "RTW", "RE", resolution=FIX)
def test_case_change_not_citing_the_entry_is_no_correction(case):
    """@prd T-076.12"""
    # The commit correct's Refs line does not cite E-001, so the proof commit stays the commit un-mark.
    res = case.run(REPLAY)
    case.expect(res, exit=1, stdout="E-001: T-006.1 fails on <fix>: tests/test_total.py\n", stderr="")
    assert_left_as_it_was(res)


@given("R0", "RKM", "RF", "RUW", "RCC", "RTW", "RKD", "RE", resolution=FIX)
def test_known_failing_removal_is_no_correction(case):
    """@prd T-076.13"""
    # The commit RKD makes cites E-001 and removes only the known-failing line, so the proof commit stays rewrite.
    res = case.run(REPLAY)
    case.expect(res, exit=0, stdout=HOLDS, stderr="")
    assert_left_as_it_was(res)


@given("R0", "RKM", "RF", "RUW", "RCC", "RE", resolution=FIX)
def test_case_correction_with_no_rewrite_after_it(case):
    """@prd T-076.14"""
    # No commit after the correction changes a test file that cites T-006.1: the proof commit is the commit un-mark.
    res = case.run(REPLAY)
    case.expect(res, exit=1, stdout="E-001: T-006.1 fails on <fix>: tests/test_total.py\n", stderr="")
    assert_left_as_it_was(res)


@given("R0", "RKM", "RF", "RUM", "RMR", "RKD", "RE", resolution=FIX)
def test_test_only_repair_after_the_unmark_is_the_proof(case):
    """@prd T-076.15"""
    # E-182: the commit un-mark's file also holds a misread T-007.1 check and fails on every tree; the commit
    # repair is test-only, un-marked and takes no tag away, so it is the proof commit; RKD and the commit resolve,
    # PRD-only, are passed over, and no test-only commit follows them.
    run_1 = case.run(REPLAY)
    case.expect(run_1, exit=0, stdout=HOLDS, stderr="")
    assert_left_as_it_was(run_1)
    run_2 = case.run(REPLAY + " --json")
    case.expect(run_2, exit=0, stderr="")
    case.expect_json_at(run_2, {
        "outcome": "holds",
        "runs.0.argument": "tests/test_total.py",
        "runs.0.when": "before",
        "runs.0.exit": 1,
        "runs.1.argument": "tests/test_total.py",
        "runs.1.when": "after",
        "runs.1.exit": 0,
    })
    assert_left_as_it_was(run_2)


@given("R0", "R2T", "R2F", "R2U", "R2D", "RE", resolution=FIX)
def test_move_ends_before_a_commit_taking_another_entrys_tag(case):
    """@prd T-076.16"""
    # E-099 beside E-182: the commit un-mark 2 is test-only, but it takes away T-008.1's tag on E-002, not one of
    # E-001's numbers, so the move ends before it and the proof commit stays the commit un-mark.
    run_1 = case.run(REPLAY)
    case.expect(run_1, exit=0, stdout=HOLDS, stderr="")
    assert_left_as_it_was(run_1)
    run_2 = case.run(REPLAY + " --json")
    case.expect(run_2, exit=0, stderr="")
    case.expect_json_at(run_2, {
        "outcome": "holds",
        "runs.0.argument": "tests/test_two.py",
        "runs.0.when": "before",
        "runs.0.exit": 1,
        "runs.1.argument": "tests/test_two.py",
        "runs.1.when": "after",
        "runs.1.exit": 0,
    })
    assert_left_as_it_was(run_2)


@given("R0", "RKM", "RF", "RUS", "RKD", "RPO", "ROR", "RE", resolution=FIX)
def test_prd_only_commits_are_passed_over_to_a_test_only_rewrite(case):
    """@prd T-076.19"""
    # E-185: the commit un-mark's file also holds T-007.1's stale known-failing test and fails on every tree; RKD
    # and the commit patch T-007.1 (which changes T-007.1's test case, not T-006.1's) are PRD-only and passed over;
    # the commit rewrite other, test-only, un-marked and taking no tag away, is the proof commit.
    run_1 = case.run(REPLAY)
    case.expect(run_1, exit=0, stdout=HOLDS, stderr="")
    assert_left_as_it_was(run_1)


@given("R0", "R2T", "R2F", "R2U", "R2G", "RRN", "RE", resolution="T-006.2 [integration], PRD 1.0.0, fixed in <fix>")
def test_renumbered_regression_tid_replays_under_its_earlier_tid(case):
    """@prd T-076.22"""
    # E-192: no commit before <fix> tags T-006.2; two bugs, <fix>^, tags T-006.1 known-failing on E-001, so T-006.1
    # is the earlier T-id. The proof path ends before the commit renumber T-006.1; under T-006.1 the commit un-mark
    # is the proof commit, and the marked commit is two bugs.
    run_1 = case.run(REPLAY)
    case.expect(run_1, exit=0, stdout="E-001: T-006.2 fails on <fix>^ and passes on <fix>\n", stderr="")
    assert_left_as_it_was(run_1)
    run_2 = case.run(REPLAY + " --json")
    case.expect(run_2, exit=0, stderr="")
    case.expect_json_at(run_2, {
        "outcome": "holds",
        "subject": "T-006.2",
        "runs.0.argument": "tests/test_two.py",
        "runs.0.when": "before",
        "runs.0.exit": 1,
        "runs.1.argument": "tests/test_two.py",
        "runs.1.when": "after",
        "runs.1.exit": 0,
        "runs.2.argument": "tests/test_two.py",
        "runs.2.when": "known-failing",
        "runs.2.exit": 0,
    })
    assert_left_as_it_was(run_2)


@given("R0", "RKM", "RF", "RUS", "RKD", "RPO", "RAP", "ROR", "RE", resolution=FIX)
def test_approval_commit_is_passed_over(case):
    """@prd T-076.23"""
    # E-191: as T-076.19, with RAP's approval commit (the PRD folder, CLAUDE.md, docs/prd/README.md and
    # .github/workflows/prd-toolkit.yml, all approval files) between the commit patch T-007.1 and the commit
    # rewrite other: PRD-only, so passed over; the commit rewrite other is the proof commit.
    run_1 = case.run(REPLAY)
    case.expect(run_1, exit=0, stdout=HOLDS, stderr="")
    assert_left_as_it_was(run_1)


@given("R0", "RKM", "RF", "RUS", "RKD", "RPO", "RAV", "ROR", "RE", resolution=FIX)
def test_approval_commit_that_revendors_a_pack_ends_the_move(case):
    """@prd T-076.24"""
    # E-191: RAV's approval commit also writes .prd-toolkit/packs/demo/pack.yaml, no approval file and under no
    # test root, so it ends the move; the proof commit stays the commit un-mark, whose file fails on <fix>.
    run_1 = case.run(REPLAY)
    case.expect(run_1, exit=1, stdout="E-001: T-006.1 fails on <fix>: tests/test_total.py\n", stderr="")
    assert_left_as_it_was(run_1)


@given("R0", "RBU", "RKM", "RF", "RUN", "RNR", "RR2", "RKD", "RE", resolution=FIX)
def test_tests_of_a_later_round_are_left_out_of_both_trees(case):
    """@prd T-076.20"""
    # E-186: the proof commit is the commit rename, whose tests/test_notice.py calls calc.notice, which only round 2
    # writes; neither <fix> nor <fix>^ holds that file, which cites T-007.1 only, so it is left out of both trees
    # and the bundle builds. The marked commit is the commit test, <fix>^ itself.
    run_1 = case.run(REPLAY)
    case.expect(run_1, exit=0, stdout=HOLDS, stderr="")
    assert_left_as_it_was(run_1)
    run_2 = case.run(REPLAY + " --json")
    case.expect(run_2, exit=0, stderr="")
    case.expect_json_at(run_2, {
        "outcome": "holds",
        "runs.0.when": "before",
        "runs.0.exit": 1,
        "runs.1.when": "after",
        "runs.1.exit": 0,
        "runs.2.commit": "FULL(fix^)",
        "runs.2.when": "known-failing",
        "runs.2.argument": "tests/test_total.py",
        "runs.2.exit": 0,
    })
    assert_left_as_it_was(run_2)


@given("R0", "RBU", "RKM", "RR1", "RUN", "RNR", "RR2F", "RKD", "RE", resolution=FIX)
def test_known_failing_form_runs_on_the_fix_parent(case):
    """@prd T-076.21"""
    # E-187: <fix> is builder round 2; <fix>^, the commit rename, already holds round 1's fix, and its run of the
    # cited file exits 65 (a build failure). The marked commit is the commit round 1; its tests/test_total.py, a
    # strict expected failure, run on <fix>^ with round 1's roots, finds the total right and exits 1.
    run_1 = case.run(REPLAY)
    case.expect(run_1, exit=1, stdout="E-001: T-006.1 known-failing fails on <fix>^: tests/test_total.py\n",
                stderr="")
    assert_left_as_it_was(run_1)


REPLAY_2 = "python ERROR replay docs/prd/orders E-002"
HOLDS_2 = "E-002: T-006.1 fails on <fix>^ and passes on <fix>\n"


@given("R0", "RKM", "RO", "RF", "RTW", "RER", resolution=FIX)
def test_renumbered_entry_tag_on_its_old_number(case):
    """@prd T-076.17"""
    # E-132: the entry was E-001 when its test was tagged; <fix>'s errors.md gives E-001 its title, so <fix> is not
    # un-marked and the commit rewrite is the proof commit.
    run_1 = case.run(REPLAY_2)
    case.expect(run_1, exit=0, stdout=HOLDS_2, stderr="")
    assert_left_as_it_was(run_1)
    run_2 = case.run(REPLAY_2 + " --json")
    case.expect(run_2, exit=0, stderr="")
    case.expect_json_at(run_2, {
        "entry": "E-002",
        "outcome": "holds",
        "runs.0.argument": "tests/test_total.py",
        "runs.0.when": "before",
        "runs.0.exit": 1,
        "runs.1.argument": "tests/test_total.py",
        "runs.1.when": "after",
        "runs.1.exit": 0,
    })
    assert_left_as_it_was(run_2)


@given("R0", "RO", "RF", "RUW", "RCC", "RTW", "RER", resolution=FIX)
def test_renumbered_entry_case_correction_on_its_old_number(case):
    """@prd T-076.18"""
    # E-132: the commit correct cites E-001, one of the entry's numbers, so it is a case correction and the commit
    # rewrite after it is the proof commit.
    res = case.run(REPLAY_2)
    case.expect(res, exit=0, stdout=HOLDS_2, stderr="")
    assert_left_as_it_was(res)
