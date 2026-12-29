"""stacks: record what a stack has built, and print a requirement's digest in a stack (FR-592, FR-593).

Every input and expected value comes from docs/prd/prd-toolkit/test-cases/stacks.yaml (T-592.1 to
T-593.2) and the steps its header defines.
"""
from stacks_support import (  # noqa: F401  (stacks_case: fixture)
    BUILT_MIX_LINES,
    CG,
    GB_built_mix,
    ORDERS,
    SC,
    T,
    T5,
    check,
    check_files_unchanged,
    check_only_go_file_changed,
    given,
    replace_with,
    stacks_case,
    status_line,
    texts,
)

GO_FILE = f"{ORDERS}/stacks/go.md"


def go_lines(before: dict[str, bytes], count: int) -> list[bytes]:
    """The lines of stacks/go.md as the setup wrote it, each with its newline; it held `count`."""
    lines = before[GO_FILE].splitlines(keepends=True)
    assert len(lines) == count, f"the setup wrote {len(lines)} lines, not {count}"
    return lines


# -- FR-592 --


@given(SC)
def test_record_adds_the_built_section(stacks_case):
    """@prd T-592.1"""
    before = stacks_case.snapshot()
    r1 = stacks_case.stacks(
        "python STACKS record docs/prd/orders go --status verified --commit 4b57c73b FR-001 FR-002"
    )
    check(
        r1,
        exit=0,
        stdout="recorded FR-001 verified 2f0f47ea780c\nrecorded FR-002 verified 2a91efdc1115\n",
        stderr="",
    )
    # effect, after run 1: the setup's 24 lines and directly after them texts.built_new, 31 lines in all
    expected = b"".join(go_lines(before, 24)) + texts()["built_new"].encode("utf-8")
    assert len(expected.splitlines()) == 31
    check_only_go_file_changed(stacks_case, before, expected)

    r2 = stacks_case.stacks("python STACKS digest docs/prd/orders go FR-001")
    check(r2, exit=0, stdout="2f0f47ea780c\n", stderr="")
    r3 = stacks_case.stacks("python STACKS digest docs/prd/orders go FR-002")
    check(r3, exit=0, stdout="2a91efdc1115\n", stderr="")
    r4 = stacks_case.run()
    check(r4, exit=0, stdout="", stderr="")


@given(SC, GB_built_mix)
def test_record_replaces_a_row_in_its_place(stacks_case):
    """@prd T-592.2"""
    before = stacks_case.snapshot()
    r = stacks_case.stacks("python STACKS record docs/prd/orders go --status built --commit 0a1b2c3d4e5f FR-002")
    check(r, exit=0, stdout="recorded FR-002 built 2a91efdc1115\n", stderr="")
    lines = go_lines(before, 32)
    lines[30] = b"| FR-002 | built | 2a91efdc1115 | 0a1b2c3d4e5f |\n"
    check_only_go_file_changed(stacks_case, before, b"".join(lines))


@given(SC, GB_built_mix)
def test_record_adds_a_row_after_the_last(stacks_case):
    """@prd T-592.3"""
    before = stacks_case.snapshot()
    r = stacks_case.stacks("python STACKS record docs/prd/orders go --status verified --commit 0a1b2c3d UJ-01 FR-003")
    check(
        r,
        exit=0,
        stdout="recorded UJ-01 verified 9ffd424dcfd0\nrecorded FR-003 verified 088a758b78c4\n",
        stderr="",
    )
    lines = go_lines(before, 32)
    lines[31:] = [
        b"| FR-003 | verified | 088a758b78c4 | 0a1b2c3d |\n",
        b"| UJ-01 | verified | 9ffd424dcfd0 | 0a1b2c3d |\n",
    ]
    check_only_go_file_changed(stacks_case, before, b"".join(lines))


@given(SC, GB_built_mix)
def test_record_writes_every_row_or_none(stacks_case):
    """@prd T-592.4"""
    before = stacks_case.snapshot()
    r = stacks_case.stacks(
        "python STACKS record docs/prd/orders go --status verified --commit 0a1b2c3d FR-001 NFR-004 FR-999"
    )
    check(
        r,
        exit=1,
        stdout="",
        stderr="prd_stacks: NFR-004: stack go does not list the area nfr\n"
               "prd_stacks: FR-999 is not a requirement of this PRD\n",
    )
    check_files_unchanged(stacks_case, before)


@given(SC)
def test_record_refuses_the_main_stack(stacks_case):
    """@prd T-592.5"""
    before = stacks_case.snapshot()
    r = stacks_case.stacks("python STACKS record docs/prd/orders python --status verified --commit 0a1b2c3d FR-001")
    check(
        r,
        exit=1,
        stdout="",
        stderr="prd_stacks: FR-001: python is the main stack of the area import; its status is its Status: line\n",
    )
    check_files_unchanged(stacks_case, before)


@given(
    SC,
    status_line("api", 10, "Status: removed (since 1.1.0)"),
    status_line("api", 22, "Status: as-built"),
)
def test_record_refuses_a_removed_and_an_as_built_block(stacks_case):
    """@prd T-592.6"""
    before = stacks_case.snapshot()
    r = stacks_case.stacks(
        "python STACKS record docs/prd/orders go --status built --commit 0a1b2c3d UJ-01 FR-002 FR-003 FR-002"
    )
    check(
        r,
        exit=1,
        stdout="",
        stderr="prd_stacks: FR-002: a removed block is not recorded\n"
               "prd_stacks: FR-003: an as-built block is not recorded\n",
    )
    check_files_unchanged(stacks_case, before)


@given(SC, GB_built_mix, replace_with("stacks/go.md", 28, T("l_built_short"), was=BUILT_MIX_LINES[28]))
def test_record_refuses_a_malformed_built_header(stacks_case):
    """@prd T-592.7"""
    before = stacks_case.snapshot()
    r = stacks_case.stacks("python STACKS record docs/prd/orders go --status built --commit 0a1b2c3d UJ-01")
    check(
        r,
        exit=1,
        stdout="",
        stderr="prd_stacks: stacks/go.md: Built header must be '| ID | Status | Digest | Commit |'\n",
    )
    check_files_unchanged(stacks_case, before)


@given(SC)
def test_record_refuses_a_commit_that_is_no_sha(stacks_case):
    """@prd T-592.8"""
    before = stacks_case.snapshot()
    for commit in ("HEAD", "4b57c7", "4B57C73B"):
        r = stacks_case.stacks(
            f"python STACKS record docs/prd/orders go --status built --commit {commit} FR-001"
        )
        check(
            r,
            exit=2,
            stdout="",
            stderr=f"prd_stacks: --commit '{commit}' must be 7 to 40 hexadecimal digits\n",
        )
    check_files_unchanged(stacks_case, before)


# -- FR-593 --


@given(SC, T5, CG)
def test_digest_prints_the_digest_in_the_stack(stacks_case):
    """@prd T-593.1"""
    r1 = stacks_case.stacks("python STACKS digest docs/prd/orders go FR-001")
    r2 = stacks_case.stacks("python STACKS digest docs/prd/orders python FR-001")
    r3 = stacks_case.stacks("python STACKS digest docs/prd/orders go NFR-004")
    check(r1, exit=0, stdout="6e76a33774c8\n", stderr="")
    check(r2, exit=0, stdout="2f0f47ea780c\n", stderr="")
    check(r3, exit=0, stdout="3ffa1b4f19c6\n", stderr="")


@given(SC)
def test_digest_refuses_an_id_that_is_no_block(stacks_case):
    """@prd T-593.2"""
    r1 = stacks_case.stacks("python STACKS digest docs/prd/orders go FR-999")
    r2 = stacks_case.stacks("python STACKS digest docs/prd/orders go T-001.1")
    check(r1, exit=1, stdout="", stderr="prd_stacks: FR-999 is not a requirement of this PRD\n")
    check(r2, exit=1, stdout="", stderr="prd_stacks: T-001.1 is not a requirement of this PRD\n")
