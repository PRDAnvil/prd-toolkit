"""`prd_stacks.py ready`: what it refuses (FR-588) and whether a build in a stack may start (FR-598)."""
from __future__ import annotations

from stacks_support import (  # noqa: F401
    GB,
    PL,
    PW,
    S0,
    SC,
    SR,
    TG,
    check,
    check_files_unchanged,
    delete_file,
    given,
    now_holds,
    practices_line,
    stacks_case,
    status_line,
)

READY_GO_IMPORT = "python STACKS ready docs/prd/orders go --area import"
READY_GO_API = "python STACKS ready docs/prd/orders go --area api"
READY_PYTHON_IMPORT = "python STACKS ready docs/prd/orders python --area import"
REMOVED = "Status: removed (since 1.1.0)"

REFUSED_GO = (
    "refused: stack go has no approved practices; run /prd-toolkit:prd-practices for it, "
    "or record '- Practices: none (<reason>)' in stacks/go.md\n"
)
REFUSED_PYTHON = (
    "refused: stack python has no approved practices; run /prd-toolkit:prd-practices for it, "
    "or record '- Practices: none (<reason>)' in stacks/python.md\n"
)


@given(SC)
def test_ready_usage_errors(stacks_case):  # noqa: F811
    """@prd T-588.5"""
    before = stacks_case.snapshot()
    for command in (
        "python STACKS ready docs/prd/orders go",
        "python STACKS ready docs/prd/orders --area import",
        "python STACKS ready docs/prd/orders go --area import --status built",
    ):
        r = stacks_case.stacks(command)
        check(r, exit=2, stdout="")
        lines = r.stderr.splitlines()
        assert lines and lines[0].startswith("usage: prd_stacks.py"), f"{command}: stderr {r.stderr!r}"
    check_files_unchanged(stacks_case, before)


@given(S0, delete_file("prd.md"))
def test_ready_no_prd(stacks_case):  # noqa: F811
    """@prd T-588.6"""
    check(
        stacks_case.stacks(READY_PYTHON_IMPORT),
        exit=2, stdout="", stderr=f"prd_stacks: {stacks_case.rtmp}/docs/prd/orders: no prd.md\n",
    )


@given(S0)
def test_ready_no_stacks_folder(stacks_case):  # noqa: F811
    """@prd T-588.7"""
    check(
        stacks_case.stacks(READY_PYTHON_IMPORT),
        exit=2, stdout="", stderr=f"prd_stacks: {stacks_case.rtmp}/docs/prd/orders: no stacks/ folder\n",
    )


@given(SC)
def test_ready_unknown_stack(stacks_case):  # noqa: F811
    """@prd T-588.8"""
    check(
        stacks_case.stacks("python STACKS ready docs/prd/orders rust --area import"),
        exit=2, stdout="", stderr="prd_stacks: stack 'rust' is not a stack of this PRD\n",
    )


@given(SC)
def test_ready_refuses_with_no_practices(stacks_case):  # noqa: F811
    """@prd T-598.1"""
    before = stacks_case.snapshot()
    check(stacks_case.stacks(READY_GO_IMPORT), exit=1, stdout=REFUSED_GO, stderr="")
    check_files_unchanged(stacks_case, before)


@given(SC, PW("p_go"))
def test_ready_with_an_approved_practice(stacks_case):  # noqa: F811
    """@prd T-598.2"""
    before = stacks_case.snapshot()
    for command in (READY_GO_IMPORT, READY_GO_API):
        check(stacks_case.stacks(command), exit=0, stdout="", stderr="")
    check_files_unchanged(stacks_case, before)


@given(SC, PW("p_proposed"))
def test_ready_practice_that_approves_nothing(stacks_case):  # noqa: F811
    """@prd T-598.3"""
    check(stacks_case.stacks(READY_GO_IMPORT), exit=1, stdout=REFUSED_GO, stderr="")
    for key in ("p_declined", "p_unlisted", "p_prd"):
        PW(key)(stacks_case)
        check(stacks_case.stacks(READY_GO_IMPORT), exit=1, stdout=REFUSED_GO, stderr="")


@given(SC, PW("p_two"))
def test_ready_practices_of_other_stacks(stacks_case):  # noqa: F811
    """@prd T-598.4"""
    check(stacks_case.stacks(READY_GO_IMPORT), exit=1, stdout=REFUSED_GO, stderr="")


@given(SC, PL("l_practices_spike"))
def test_ready_with_a_reason_for_none(stacks_case):  # noqa: F811
    """@prd T-598.5"""
    check(stacks_case.stacks(READY_GO_IMPORT), exit=0, stdout="", stderr="")


@given(SC, PL("l_practices_bare"))
def test_ready_practices_line_with_no_reason(stacks_case):  # noqa: F811
    """@prd T-598.6"""
    check(stacks_case.stacks(READY_GO_IMPORT), exit=1, stdout=REFUSED_GO, stderr="")
    for key in ("l_practices_empty", "l_practices_yes"):
        practices_line(key)(stacks_case)
        check(stacks_case.stacks(READY_GO_IMPORT), exit=1, stdout=REFUSED_GO, stderr="")


@given(SC, GB("built_one"))
def test_ready_stack_that_has_built(stacks_case):  # noqa: F811
    """@prd T-598.7"""
    check(stacks_case.stacks(READY_GO_IMPORT), exit=0, stdout="", stderr="")


@given(SC, GB("built_stale"))
def test_ready_stale_then_removed_row(stacks_case):  # noqa: F811
    """@prd T-598.8"""
    check(stacks_case.stacks(READY_GO_IMPORT), exit=0, stdout="", stderr="")
    status_line("import", 4, REMOVED)(stacks_case)
    check(stacks_case.stacks(READY_GO_IMPORT), exit=1, stdout=REFUSED_GO, stderr="")


@given(SC)
def test_ready_main_stack_with_no_source_line(stacks_case):  # noqa: F811
    """@prd T-598.9"""
    check(stacks_case.stacks(READY_PYTHON_IMPORT), exit=1, stdout=REFUSED_PYTHON, stderr="")


@given(SC, TG, SR)
def test_ready_source_line_counts_for_the_main_stack_of_its_area(stacks_case):  # noqa: F811
    """@prd T-598.10"""
    check(stacks_case.stacks(READY_GO_API), exit=0, stdout="", stderr="")
    check(stacks_case.stacks(READY_PYTHON_IMPORT), exit=1, stdout=REFUSED_PYTHON, stderr="")


# Line 10 of features/api.md as S0 wrote it, the Status: line of FR-002, is line 12 after TG.
@given(SC, TG, SR, status_line("api", 10, REMOVED), now_holds("features/api.md", 12, REMOVED))
def test_ready_source_line_of_a_removed_block(stacks_case):  # noqa: F811
    """@prd T-598.11"""
    check(stacks_case.stacks(READY_GO_API), exit=1, stdout=REFUSED_GO, stderr="")


@given(SC, PW("p_go"))
def test_ready_area_the_stack_does_not_build(stacks_case):  # noqa: F811
    """@prd T-598.12"""
    for area in ("nfr", "billing"):
        check(
            stacks_case.stacks(f"python STACKS ready docs/prd/orders go --area {area}"),
            exit=2, stdout="", stderr=f"prd_stacks: stack go does not build the area {area}\n",
        )
