"""tester-guard, FR-335 (a Levels harness command and its added arguments), FR-336 (a checked grep) and FR-596 (the
harness commands of a PRD folder's stack files)."""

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


@case("T-335.9")
def test_t335_9_longest_command_of_two_files(guard):
    """@prd T-335.9"""
    guard.check()


@case("T-335.10")
def test_t335_10_longest_command_of_testing_md(guard):
    """@prd T-335.10"""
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


@case("T-596.1")
def test_t596_1_stack_file_commands(guard):
    """@prd T-596.1"""
    guard.check()


@case("T-596.2")
def test_t596_2_no_stacks_folder(guard):
    """@prd T-596.2"""
    guard.check()


@case("T-596.3")
def test_t596_3_stack_file_of_a_folder_without_test_roots(guard):
    """@prd T-596.3"""
    guard.check()


@case("T-596.4")
def test_t596_4_no_root_from_a_stack_file(guard):
    """@prd T-596.4"""
    guard.check()


@case("T-596.5")
def test_t596_5_argument_form_from_testing_md_alone(guard):
    """@prd T-596.5"""
    guard.check()


@case("T-596.6")
def test_t596_6_unreadable_stack_files(guard):
    """@prd T-596.6"""
    guard.check()
