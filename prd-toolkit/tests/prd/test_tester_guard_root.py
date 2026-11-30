"""tester-guard, FR-324: the repository and its PRD folders, found from the session's working directory."""

from tester_guard_support import case, guard  # noqa: F401  (guard is the fixture)


@case("T-324.1")
def test_t324_1_no_cwd(guard):
    """@prd T-324.1"""
    guard.check()


@case("T-324.2")
def test_t324_2_subfolder_cwd(guard):
    """@prd T-324.2"""
    guard.check()


@case("T-324.3")
def test_t324_3_no_git_checkout(guard):
    """@prd T-324.3"""
    guard.check()


@case("T-324.4")
def test_t324_4_upper_case_prd_md(guard):
    """@prd T-324.4"""
    guard.check()


@case("T-324.5")
def test_t324_5_symlinked_prd_folder(guard):
    """@prd T-324.5"""
    guard.check()


@case("T-324.6")
def test_t324_6_two_prd_folders(guard):
    """@prd T-324.6"""
    guard.check()


@case("T-324.7")
def test_t324_7_outside_the_repository(guard):
    """@prd T-324.7"""
    guard.check()
