"""`prd_stacks.py ready`: a build waits for the components its area relies on in the stack (FR-598)."""
from __future__ import annotations

from stacks_support import (
    A3,
    GB,
    GB_co,
    GP,
    LIVE,
    PW,
    RD,
    SC,
    SI,
    SL,
    TG,
    check,
    given,
    replace_now,
    replace_with,
    stacks_case,  # noqa: F401  (the fixture `given` parametrizes)
    status_line,
    write_lines,
)

NO_PRACTICES_GO = (
    "refused: stack go has no approved practices; run /prd-toolkit:prd-practices for it, "
    "or record '- Practices: none (<reason>)' in stacks/go.md\n"
)


def ready(case, stack: str, area: str):
    return case.stacks(f"python STACKS ready docs/prd/orders {stack} --area {area}")


def check_ready(case, stack: str, area: str) -> None:
    check(ready(case, stack, area), exit=0, stdout="", stderr="")


def check_refused(case, stack: str, area: str, stdout: str) -> None:
    check(ready(case, stack, area), exit=1, stdout=stdout, stderr="")


def needs(area: str, component: str, stack: str, ids: str) -> str:
    return f"refused: area {area} needs component {component} in {stack}, not verified: {ids}\n"


IMPORT_NEEDS_API = needs("import", "api", "go", "UJ-01, FR-002, FR-003")


@given(SC, TG, GB_co("co_clean"), PW("p_go"))
def test_ready_component_by_its_status_lines(stacks_case):  # noqa: F811
    """@prd T-598.14"""
    check_ready(stacks_case, "go", "import")

    A3("verified")(stacks_case)
    check_ready(stacks_case, "go", "import")

    for word in ("built", "approved"):
        A3(word)(stacks_case)
        check_refused(stacks_case, "go", "import", IMPORT_NEEDS_API)

    replace_now("features/api.md", 6, "Status: live (since 1.0.0)", was="Status: approved")(stacks_case)
    replace_now("features/api.md", 12, "Status: verified", was="Status: approved")(stacks_case)
    replace_now("features/api.md", 24, "Status: as-built", was="Status: approved")(stacks_case)
    check_refused(stacks_case, "go", "import", needs("import", "api", "go", "FR-003"))


@given(SC, GB_co("co_clean"), GB("built_one", heading=34))
def test_ready_component_live_in_its_main_stack_alone(stacks_case):  # noqa: F811
    """@prd T-598.15"""
    check_refused(stacks_case, "go", "import", IMPORT_NEEDS_API)
    check_ready(stacks_case, "go", "api")


@given(SC, GB_co("co_clean"), GB("built_api", heading=34))
def test_ready_component_by_its_built_rows(stacks_case):  # noqa: F811
    """@prd T-598.16"""
    check_ready(stacks_case, "go", "import")

    replace_with(
        "stacks/go.md", 40, "| FR-003 | built | 088a758b78c4 | 4b57c73b |",
        was="| FR-003 | live | 088a758b78c4 | 4b57c73b |",
    )(stacks_case)
    check_refused(stacks_case, "go", "import", needs("import", "api", "go", "FR-003"))

    replace_with(
        "features/api.md", 15, "  return the order with its status and its total.",
        was="  return the order with its status.",
    )(stacks_case)
    check_refused(stacks_case, "go", "import", needs("import", "api", "go", "FR-002, FR-003"))


@given(SC, TG, GB_co("co_clean"), PW("p_go"))
def test_ready_component_with_no_requirement(stacks_case):  # noqa: F811
    """@prd T-598.17"""
    refused = needs("import", "api", "go", "it has no requirement yet")

    A3("removed (since 1.1.0)")(stacks_case)
    check_refused(stacks_case, "go", "import", refused)

    write_lines("features/api.md", "# API", "", "Target: stack go")(stacks_case)
    check_refused(stacks_case, "go", "import", refused)


@given(SC, TG, GB_co("co_clean"), replace_now("features/api.md", 24, "Status: built", was=LIVE))
def test_ready_practices_come_before_the_components(stacks_case):  # noqa: F811
    """@prd T-598.18"""
    check_refused(
        stacks_case, "go", "import", NO_PRACTICES_GO + needs("import", "api", "go", "FR-003")
    )


@given(RD, GB_co("co_chain", heading=28))
def test_ready_components_of_each_area_alone(stacks_case):  # noqa: F811
    """@prd T-598.19"""
    check_refused(
        stacks_case, "go", "import", needs("import", "reader", "go", "FR-010") + IMPORT_NEEDS_API
    )
    check_refused(
        stacks_case, "go", "reader",
        needs("reader", "api", "go", "UJ-01, FR-002, FR-003") + needs("reader", "lines", "go", "FR-012"),
    )
    check_ready(stacks_case, "go", "lines")


@given(SC, GB("built_one"), GB_co("co_component", heading=32))
def test_ready_reported_row_is_not_read(stacks_case):  # noqa: F811
    """@prd T-598.20"""
    check_refused(stacks_case, "go", "import", IMPORT_NEEDS_API)
    check_ready(stacks_case, "go", "api")


@given(SL, GP("co_main"), SI)
def test_ready_components_of_the_projects_main_stack(stacks_case):  # noqa: F811
    """@prd T-598.21"""
    check_ready(stacks_case, "python", "import")

    status_line("api", 10, "Status: built")(stacks_case)
    check_refused(stacks_case, "python", "import", needs("import", "api", "python", "FR-002"))
    check_refused(stacks_case, "go", "import", NO_PRACTICES_GO)


@given(SC, GB("built_one"), GB_co("co_fifth", heading=32))
def test_ready_reported_section_is_not_read(stacks_case):  # noqa: F811
    """@prd T-598.22"""
    check_ready(stacks_case, "go", "import")
