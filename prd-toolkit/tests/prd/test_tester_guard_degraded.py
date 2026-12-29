"""tester-guard, FR-326 (degraded mode) and FR-327 (the refusal line)."""

from tester_guard_support import case, guard  # noqa: F401  (guard is the fixture)


@case("T-326.1")
def test_t326_1_degraded_reads(guard):
    """@prd T-326.1"""
    guard.check()


@case("T-326.2")
def test_t326_2_degraded_writes_and_runs(guard):
    """@prd T-326.2"""
    guard.check()


@case("T-327.1")
def test_t327_1_refusal_lines(guard):
    """@prd T-327.1

    AC-327.1: a refused Read, Write and Bash call each print one stderr line naming their verb and folders; the
    read line ends with the packs folder, and only the Bash line gives a reason."""
    guard.check()


@case("T-327.2")
def test_t327_2_newline_in_a_folder(guard):
    """@prd T-327.2"""
    guard.check()
