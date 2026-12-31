"""The build check's rule for another area's Boundary in the same stack (test-cases/build-check.yaml, AC-595.6)."""
from build_check_support import given_steps, lines_of, run, scratch  # noqa: F401  (scratch is a fixture)

FOR_IMPORT = "python CHECK docs/prd/orders --diff base..HEAD --stack go --area import"
FOR_REPORTS = "python CHECK docs/prd/orders --diff base..HEAD --stack go --area reports"


@given_steps("TP0", "BK", "BKT", "BKB", "BG6")
def test_born_areas_boundary_inside_the_test_root(scratch):  # noqa: F811
    """@prd T-595.14"""
    r = run(scratch, FOR_IMPORT)
    assert r.exit == 1, r
    assert lines_of(r.stdout) == [
        "go/reports/print.go: a build in stack go for area import may not edit the Boundary of area reports",
        "src/app.py: a build in stack go may edit only its Boundary for area import and its test roots",
    ], r
    assert r.stderr == "", r

    r = run(scratch, FOR_REPORTS)
    assert r.exit == 1, r
    assert lines_of(r.stdout) == [
        "src/app.py: a build in stack go may edit only its Boundary for area reports and its test roots",
    ], r
    assert r.stderr == "", r


@given_steps("TP0", "BK", "BKT", "BKB", "BG1")
def test_listed_areas_boundary_inside_the_test_root(scratch):  # noqa: F811
    """@prd T-595.17"""
    r = run(scratch, FOR_REPORTS)
    assert r.exit == 1, r
    assert lines_of(r.stdout) == [
        "go/cmd/orders/main.go: a build in stack go for area reports may not edit the Boundary of area import",
        "go/internal/x_test.go: a build in stack go for area reports may not edit the Boundary of area import",
    ], r
    assert r.stderr == "", r

    r = run(scratch, FOR_IMPORT)
    assert r.exit == 0, r
    assert r.stdout == "", r
    assert r.stderr == "", r


@given_steps("TP0", "BK", "BKT", "BKR", "BKB", "BG6")
def test_other_areas_boundary_outside_the_test_root(scratch):  # noqa: F811
    """@prd T-595.18"""
    r = run(scratch, FOR_IMPORT)
    assert r.exit == 1, r
    assert lines_of(r.stdout) == [
        "go/reports/print.go: a build in stack go for area import may not edit the Boundary of area reports",
        "src/app.py: a build in stack go may edit only its Boundary for area import and its test roots",
    ], r
    assert r.stderr == "", r
