"""errors area, FR-352: what every run of the error command prints when it cannot start (test-cases/errors.yaml)."""
from __future__ import annotations

from errors_support import errors_md, expect, given, mkdir, run, scratch, snapshot


@given(mkdir("<tmp>/empty"))
def test_a_folder_with_no_prd_md(scratch):
    """@prd T-352.1"""
    r = run(scratch, "python ERROR list <tmp>/empty")
    expect(r, 2, stdout="", stderr=f"prd_error: {scratch}/empty: no prd.md\n")
    assert list((scratch / "empty").iterdir()) == []


@given("N0")
def test_arguments_that_cannot_be_parsed_and_help(scratch):
    """@prd T-352.2"""
    before = snapshot(errors_md(scratch))
    r1 = run(scratch, "python ERROR new docs/prd/orders")
    expect(r1, 2, stdout="")
    assert r1.err.splitlines()[-1:] == [
        "prd_error.py new: error: the following arguments are required: --title, --source"], r1.err
    assert snapshot(errors_md(scratch)) == before
    r2 = run(scratch, "python ERROR frob docs/prd/orders")
    expect(r2, 2, stdout="")
    assert "invalid choice: 'frob'" in r2.err, r2.err
    assert snapshot(errors_md(scratch)) == before
    r3 = run(scratch, "python ERROR --help")
    expect(r3, 0)
    assert "usage: prd_error.py" in r3.out, r3.out
    assert snapshot(errors_md(scratch)) == before


@given("N0", "XU")
def test_output_is_utf8_whatever_the_locale(scratch):
    """@prd T-352.3"""
    r = run(scratch, "python ERROR list docs/prd/orders",
            env={"LC_ALL": "C", "LANG": "C", "PYTHONUTF8": "0", "PYTHONCOERCECLOCALE": "0"})
    expect(r, 0, stdout="E-001 unclassified - Le total du café manque\n", stderr="")
