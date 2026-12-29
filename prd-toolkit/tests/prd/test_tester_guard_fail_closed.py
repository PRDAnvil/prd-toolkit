"""tester-guard, FR-332 (fail closed) and FR-337 (the plugin's hook entry)."""

from tester_guard_support import case, guard  # noqa: F401  (guard is the fixture)


@case("T-332.1")
def test_t332_1_unknown_tool(guard):
    """@prd T-332.1"""
    guard.check()


@case("T-332.2")
def test_t332_2_unhandled_error(guard):
    """@prd T-332.2"""
    guard.check()


@case("T-332.3")
def test_t332_3_python38(guard):
    """@prd T-332.3"""
    guard.check()


@case("T-332.4")
def test_t332_4_python38_other_session(guard):
    """@prd T-332.4

    AC-332.3: under CPython 3.8, another session's Read of prd-tester.md passes with no output, though its input
    text mentions prd-tester."""
    guard.check()


@case("T-337.1")
def test_t337_1_hooks_json_pretooluse(guard):
    """@prd T-337.1"""
    guard.check()
