"""Error-replay characterization tests: a Resolution line that names a change number (FR-518).

On a format-2 PRD, `PRD CH-nnn` stands in a Resolution line where `PRD X.Y.Z` does (features/error-replay.md,
the words used: Resolution line); on a format-1 PRD it is none of the six forms (AC-078.2).
Every value comes from test-cases/error-replay.yaml and testing.md (Setup steps, the error-replay paragraph).
"""
from error_replay_support import REPLAY, assert_left_as_it_was, case, given  # noqa: F401  (case: the fixture)

RESOLUTION = "T-006.1 [integration], PRD CH-001, fixed in <fix>"


@given("R0", "RFM", "RT", "RF", "RL", "RE", resolution=RESOLUTION)
def test_format_2_change_number_fix_is_replayed(case):
    """@prd T-076.25"""
    res = case.run(REPLAY)
    case.expect(res, exit=0, stdout="E-001: T-006.1 fails on <fix>^ and passes on <fix>\n", stderr="")
    assert_left_as_it_was(res)


@given("R0", "RT", "RF", "RE", resolution=RESOLUTION)
def test_format_1_change_number_is_none_of_the_six_forms(case):
    """@prd T-078.27"""
    res = case.run(REPLAY)
    case.expect(res, exit=1, stdout="E-001: resolution is not one of the six forms\n", stderr="")
    assert_left_as_it_was(res)
