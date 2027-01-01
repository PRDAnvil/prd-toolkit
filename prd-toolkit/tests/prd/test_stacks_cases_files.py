"""stacks FR-571: a stack file's name, heading, sections and Profile (test-cases/stacks.yaml)."""
from stacks_support import (  # noqa: F401  (stacks_case: fixture)
    F3, MS, PY, S0, SC, ST, GB_co, append, check, given, replace, stacks_case, write_bytes, write_lines, write_text,
)

S = "docs/prd/orders/stacks"
GO = f"{S}/go.md"
NOT_A_STACK_FILE = (
    "is not a stack file; a stack file is stacks/<stack>.md, <stack> a lowercase letter, then lowercase letters, "
    "digits or hyphens"
)


@given(ST, write_lines("stacks/README.md", "# Stacks"), write_lines("stacks/rust/notes.md", "# Notes"))
def test_entries_that_are_not_stack_files(stacks_case):
    """@prd T-571.1"""
    check(
        stacks_case.run(),
        exit=1,
        any_order_exact=[
            f"{S}/README.md:0: stacks: 'README.md' {NOT_A_STACK_FILE}",
            f"{S}/rust:0: stacks: 'rust' {NOT_A_STACK_FILE}",
        ],
        stderr="",
    )


@given(S0, F3, MS(16), PY, write_text("stacks/Go.md", "go"))
def test_capital_letter_in_a_file_name(stacks_case):
    """@prd T-571.2"""
    check(
        stacks_case.run(),
        exit=1,
        exact_lines=[f"{S}/Go.md:0: stacks: 'Go.md' {NOT_A_STACK_FILE}"],
        stderr="",
    )


@given(ST, write_bytes("stacks/.DS_Store", b"\x00\x01"))
def test_hidden_entry_gets_no_finding(stacks_case):
    """@prd T-571.3"""
    check(stacks_case.run(), exit=0, stdout="", stderr="")


@given(S0, write_bytes("stacks/.DS_Store", b"\x00\x01"))
def test_hidden_entry_alone_makes_no_stacks_folder(stacks_case):
    """@prd T-571.4"""
    check(stacks_case.run(), exit=0, stdout="", stderr="")


@given(ST, replace("stacks/go.md", 1, "# Stack: golang"))
def test_heading_names_another_stack(stacks_case):
    """@prd T-571.5"""
    check(stacks_case.run(), exit=1, exact_lines=[f"{GO}:1: stacks: heading must be '# Stack: go'"], stderr="")


@given(ST, replace("stacks/go.md", 1, "Stack: go"))
def test_no_level_1_heading(stacks_case):
    """@prd T-571.6"""
    check(stacks_case.run(), exit=1, exact_lines=[f"{GO}:1: stacks: heading must be '# Stack: go'"], stderr="")


@given(ST, append("stacks/go.md", "", "## Notes", "", "Built by hand.", so=("## Notes", 27)))
def test_unexpected_section(stacks_case):
    """@prd T-571.7"""
    check(stacks_case.run(), exit=1, exact_lines=[f"{GO}:27: stacks: unexpected section '## Notes'"], stderr="")


@given(ST, append("stacks/go.md", "", "## Profile", "", "- Language: Go", so=("## Profile", 27)))
def test_section_held_a_second_time(stacks_case):
    """@prd T-571.8"""
    check(stacks_case.run(), exit=1, exact_lines=[f"{GO}:27: stacks: unexpected section '## Profile'"], stderr="")


@given(S0, F3, MS(16), PY, write_text("stacks/go.md", "go_no_profile"))
def test_no_profile_section(stacks_case):
    """@prd T-571.9"""
    check(
        stacks_case.run(),
        exit=1,
        exact_lines=[f"{GO}:1: stacks: Profile needs a '- Language: <text>' line"],
        stderr="",
    )


@given(ST, replace("stacks/go.md", 5, "- Version: Go 1.27 or later"))
def test_profile_with_no_language_line(stacks_case):
    """@prd T-571.10"""
    check(
        stacks_case.run(),
        exit=1,
        exact_lines=[f"{GO}:3: stacks: Profile needs a '- Language: <text>' line"],
        stderr="",
    )


@given(ST, replace("stacks/go.md", 6, "- Tools"))
def test_profile_line_not_key_and_text(stacks_case):
    """@prd T-571.11"""
    check(
        stacks_case.run(),
        exit=1,
        exact_lines=[f"{GO}:6: stacks: Profile line must be '- <Key>: <text>'"],
        stderr="",
    )


@given(ST, replace("stacks/go.md", 7, "- Tools: gofmt"))
def test_profile_key_repeated(stacks_case):
    """@prd T-571.12"""
    check(
        stacks_case.run(),
        exit=1,
        exact_lines=[f"{GO}:7: stacks: Profile: Tools: repeated (first at line 6)"],
        stderr="",
    )


@given(SC, GB_co("co_clean"), GB_co("co_component", heading=34))
def test_components_section_held_a_second_time(stacks_case):
    """@prd T-571.13"""
    check(stacks_case.run(), exit=1, exact_lines=[f"{GO}:34: stacks: unexpected section '## Components'"], stderr="")
