"""The build check's stack rule for a born area (test-cases/build-check.yaml, FR-595)."""
from build_check_support import given_steps, lines_of, run, scratch  # noqa: F401  (scratch is a fixture)

COMMAND = "python CHECK docs/prd/orders --diff base..HEAD --stack go --area reports"


@given_steps("TP0", "BK", "BKT", "BKR", "BKB", "BG6")
def test_born_area_is_held_to_its_row(scratch):  # noqa: F811
    """@prd T-595.12"""
    r = run(scratch, COMMAND)
    assert r.exit == 1, r
    assert lines_of(r.stdout) == [
        "src/app.py: a build in stack go may edit only its Boundary for area reports and its test roots",
    ], r
    assert r.stderr == "", r


@given_steps("TP0", "BK", "BKT", "BKR", "BKB", "BKA", "BG6")
def test_adoption_map_makes_it_no_born_area(scratch):  # noqa: F811
    """@prd T-595.13"""
    r = run(scratch, COMMAND)
    assert r.exit == 0, r
    assert r.stdout == "", r
    assert r.stderr == "", r
