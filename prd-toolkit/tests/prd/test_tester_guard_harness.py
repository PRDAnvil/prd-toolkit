"""tester-guard, FR-335 (a Levels harness command and its added arguments) and FR-336 (a checked grep)."""

from tester_guard_support import case, guard  # noqa: F401  (guard is the fixture)


@case("T-335.1")
def test_t335_1_harness_commands(guard):
    """@prd T-335.1"""
    guard.check()


@case("T-335.2")
def test_t335_2_folder_without_test_roots(guard):
    """@prd T-335.2"""
    guard.check()


@case("T-335.3")
def test_t335_3_arguments_that_pass(guard):
    """@prd T-335.3"""
    guard.check()


@case("T-335.4")
def test_t335_4_unquoted_globs(guard):
    """@prd T-335.4"""
    guard.check()


@case("T-335.5")
def test_t335_5_refused_options(guard):
    """@prd T-335.5"""
    guard.check()


@case("T-335.6")
def test_t335_6_paths_outside_test_roots(guard):
    """@prd T-335.6"""
    guard.check()


@case("T-335.7")
def test_t335_7_uv_directory(guard):
    """@prd T-335.7"""
    guard.check()


@case("T-335.8")
def test_t335_8_name_level_takes_a_file_name(guard):
    """@prd T-335.8"""
    guard.check()


@case("T-336.1")
def test_t336_1_grep_allowed(guard):
    """@prd T-336.1"""
    guard.check()


@case("T-336.2")
def test_t336_2_grep_refused_with_run(guard):
    """@prd T-336.2"""
    guard.check()


@case("T-336.3")
def test_t336_3_grep_refused_with_read(guard):
    """@prd T-336.3"""
    guard.check()
