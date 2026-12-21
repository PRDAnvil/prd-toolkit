"""errors area, FR-349 and FR-350: `prd_error.py check` on the writes to errors.md and the code commits
(test-cases/errors.yaml)."""
from __future__ import annotations

from errors_support import (
    XM_LINES, commit, delete, expect, fixture_text, given, git_step, replace_line, replace_numbered,
    rev, run, run_step, scratch, steps, symptom_lines_on_stdout, symptom_stdout_is, write_lines, write_text,
)

CHECK = "python ERROR check docs/prd/orders start..HEAD"
OCTOBER = "Detected: 2026-11-05, a reader of the October report"
REPORT = "Detected: 2026-11-05, a reader of the report"


def _xm(*numbers: int) -> list[str]:
    return [XM_LINES[n - 1] for n in numbers]


@given("X0", "XM", "XK", steps(
    write_lines("errors.md", _xm(1, 2) + ["### E-005 A monthly report printed no total"] + _xm(*range(11, 32))),
    commit("renumber")))
def test_check_finds_a_deleted_and_a_renumbered_entry(scratch):
    """@prd T-349.1"""
    r = run(scratch, CHECK)
    expect(r, 1, stdout="errors.md: E-001: deleted\nerrors.md: E-002: renumbered to E-005\n", stderr="")


@given("X0", "XM", "XK", steps(
    write_lines("errors.md", _xm(*range(1, 10), *range(17, 25), *range(10, 17), *range(25, 32))),
    commit("move")))
def test_check_finds_a_moved_entry(scratch):
    """@prd T-349.2"""
    r = run(scratch, CHECK)
    expect(r, 1, stdout="errors.md: E-003: moved before E-002\n", stderr="")


@given("X0", "XM", "XK", steps(replace_line("errors.md", OCTOBER, REPORT), commit("edit")))
def test_check_finds_a_changed_detected(scratch):
    """@prd T-349.3"""
    r = run(scratch, CHECK)
    expect(r, 1, stdout="errors.md: E-002: Detected: changed\n", stderr="")


@given("X0", "XM", "XK", steps(
    replace_line("errors.md", "Classification: environment", "Classification: standard"),
    replace_line("errors.md", 'Confirmed: 2026-11-09, "Yes, the runner."', 'Confirmed: 2026-11-09, "Yes."'),
    commit("edit")))
def test_check_finds_a_changed_class_and_confirmed(scratch):
    """@prd T-349.4"""
    r = run(scratch, CHECK)
    expect(r, 1, stderr="", stdout=(
        "errors.md: E-004: Classification: changed after Confirmed:\nerrors.md: E-004: Confirmed: changed\n"))


@given("X0", "XM", commit("base"),
       steps(git_step("switch", "-q", "-c", "side"), write_lines("<tmp>/notes.txt", ["notes"]), commit("side"),
             git_step("switch", "-q", "-")),
       steps(replace_line("errors.md", OCTOBER, REPORT), commit("main"), git_step("tag", "start")),
       git_step("merge", "-q", "--no-ff", "-m", "merge", "side"))
def test_check_compares_a_merge_with_each_parent(scratch):
    """@prd T-349.5"""
    symptom = symptom_stdout_is("errors.md: E-002: Detected: changed", 1)
    r = run(scratch, CHECK, symptom=symptom)
    expect(r, 0, stdout="", stderr="")


@given("X0", "NE2", "XK", "XW", "XN")
def test_check_passes_a_confirmed_line_and_a_new_entry(scratch):
    """@prd T-349.6"""
    r = run(scratch, CHECK)
    expect(r, 0, stdout="", stderr="")


@given("X0", "NE1", "XK",
       steps(replace_line("errors.md", OCTOBER, REPORT), commit("edit 1")),
       steps(replace_line("errors.md", REPORT, "Detected: 2026-11-06, a reader of the report"), commit("edit 2")),
       steps(write_lines("<tmp>/src/importer.py", ["x = 1"]), commit("Fix the importer", "Refs: E-002"),
             git_step("tag", "code")),
       steps(replace_numbered("errors.md", 8, "Resolution: -",
                              "Resolution: T-003.1 [integration], PRD 1.1.0, fixed in <start7>"),
             commit("resolve")))
def test_check_prints_each_finding_once_in_order(scratch):
    """@prd T-349.7"""
    code8 = rev(scratch, "code")[:8]
    r = run(scratch, CHECK)
    expect(r, 1, stderr="", stdout=(
        "errors.md: E-002: Detected: changed\n"
        f"errors.md: E-002: commit {code8} changes code and cites E-002, which was not confirmed at that commit\n"
        "errors.md: E-001: PRD 1.1.0 is above the PRD version 1.0.0\n"))


@given("X0", "NE1", "XK")
def test_check_refuses_a_bad_range(scratch):
    """@prd T-349.8"""
    r1 = run(scratch, "python ERROR check docs/prd/orders start")
    expect(r1, 2, stdout="", stderr="prd_error: bad range start: expected <base>..<head>\n")
    r2 = run(scratch, "python ERROR check docs/prd/orders start...HEAD")
    expect(r2, 2, stdout="", stderr="prd_error: bad range start...HEAD: expected <base>..<head>\n")
    r3 = run(scratch, "python ERROR check docs/prd/orders start..nosuch")
    expect(r3, 2, stdout="", stderr="prd_error: bad range start..nosuch: nosuch is not a commit\n")


@given("X0", "NE1", "XK",
       steps(replace_numbered("errors.md", 8, "Resolution: -",
                              "Resolution: not a defect: the row limit is documented"),
             delete("prd.md"), commit("resolve")),
       write_text("prd.md", fixture_text("base", "docs/prd/orders/prd.md")))
def test_check_cannot_load_the_prd_at_head(scratch):
    """@prd T-349.9"""
    head7 = rev(scratch, "HEAD")[:7]
    r = run(scratch, CHECK)
    expect(r, 2, stdout="")
    lines = r.err.splitlines()
    assert len(lines) == 1 and lines[0].startswith(f"prd_error: cannot load the PRD at {head7}: "), r.err


@given("X0", "XM", "XK",
       git_step("switch", "-q", "-c", "loop"),
       steps(run_step("python ERROR propose docs/prd/orders E-002 --class environment "
                      "--diagnosis 'the report job ran out of time'"), commit("propose")),
       steps(run_step("python ERROR confirm docs/prd/orders E-002 --reply 'Yes.'"), commit("confirm")),
       steps(run_step("python ERROR reopen docs/prd/orders E-002 --reason 'a second look'"), commit("reopen")),
       steps(run_step("python ERROR confirm docs/prd/orders E-002 --reply 'Yes, still.'"),
             commit("confirm again"), git_step("switch", "-q", "-")),
       steps(write_lines("<tmp>/notes.txt", ["notes"]), commit("main")),
       git_step("merge", "-q", "--no-ff", "-m", "merge", "loop"))
def test_check_merge_of_a_reconfirmed_entry(scratch):
    """@prd T-349.10"""
    symptom = symptom_stdout_is("errors.md: E-002: Reopened: added without its Confirmed:", 1)
    for text in ("python ERROR check docs/prd/orders start..loop",
                 "python ERROR check docs/prd/orders loop..HEAD",
                 "python ERROR check docs/prd/orders start..HEAD"):
        r = run(scratch, text, symptom=symptom)
        expect(r, 0, stdout="", stderr="")


@given("X0", "XM", "XK",
       git_step("switch", "-q", "-c", "loop"),
       steps(run_step("python ERROR reopen docs/prd/orders E-004 --reason 'the run points elsewhere'"),
             commit("reopen")),
       steps(run_step("python ERROR propose docs/prd/orders E-004 --class standard "
                      "--diagnosis 'the runner image is older than the standard allows'"), commit("propose")),
       steps(run_step("python ERROR confirm docs/prd/orders E-004 --reply 'Yes, a standard.'"),
             commit("confirm"), git_step("switch", "-q", "-")),
       git_step("merge", "-q", "--no-ff", "-m", "merge", "loop"))
def test_check_merge_of_a_reclassified_entry(scratch):
    """@prd T-349.11"""
    symptom = symptom_stdout_is("errors.md: E-004: Classification: changed after Confirmed:", 1)
    for text in ("python ERROR check docs/prd/orders start..loop",
                 "python ERROR check docs/prd/orders start..HEAD"):
        r = run(scratch, text, symptom=symptom)
        expect(r, 0, stdout="", stderr="")


@given("X0", "XM", "XK",
       git_step("switch", "-q", "-c", "loop"),
       steps(run_step("python ERROR reopen docs/prd/orders E-004 --reason 'a first doubt'"), commit("reopen")),
       steps(run_step("python ERROR confirm docs/prd/orders E-004 --reply 'Yes, once.'"), commit("confirm")),
       steps(run_step("python ERROR reopen docs/prd/orders E-004 --reason 'a second doubt'"),
             commit("reopen again")),
       steps(run_step("python ERROR confirm docs/prd/orders E-004 --reply 'Yes, twice.'"),
             commit("confirm again"), git_step("switch", "-q", "-")),
       git_step("merge", "-q", "--no-ff", "-m", "merge", "loop"))
def test_check_merge_of_a_twice_reopened_entry(scratch):
    """@prd T-349.12"""
    symptom = symptom_lines_on_stdout(["errors.md: E-004: Confirmed: changed",
                                       "errors.md: E-004: Reopened: added without its Confirmed:"], 1)
    for text in ("python ERROR check docs/prd/orders start..loop",
                 "python ERROR check docs/prd/orders start..HEAD"):
        r = run(scratch, text, symptom=symptom)
        expect(r, 0, stdout="", stderr="")


@given("X0", "XM", "XK", "XW",
       git_step("tag", "kept"),
       steps(git_step("switch", "-q", "-c", "side", "start"),
             run_step("python ERROR propose docs/prd/orders E-001 --class 'spec gap' "
                      "--diagnosis 'no requirement names a row limit'"), commit("side")),
       git_step("merge", "-q", "--no-ff", "-s", "ours", "-m", "merge", "kept"))
def test_check_merge_that_drops_a_confirmed_line(scratch):
    """@prd T-349.13"""
    r = run(scratch, CHECK)
    expect(r, 1, stderr="", stdout=(
        "errors.md: E-001: Classification: changed after Confirmed:\nerrors.md: E-001: Confirmed: changed\n"))


@given("X0", "NE1", "XK",
       steps(write_lines("<tmp>/src/importer.py", ["x = 1"]),
             commit("Fix the importer", "Refs: FR-003, E-001, E-002, E-009")))
def test_check_finds_a_code_commit_that_cites_an_unconfirmed_entry(scratch):
    """@prd T-350.1"""
    head8 = rev(scratch, "HEAD")[:8]
    r = run(scratch, CHECK)
    expect(r, 1, stderr="", stdout=(
        f"errors.md: E-002: commit {head8} changes code and cites E-002, which was not confirmed at that commit\n"
        f"errors.md: E-009: commit {head8} changes code and cites E-009, which was not confirmed at that commit\n"))


@given("X0", "NE1", "XK",
       steps(replace_line("errors.md", "Touches: FR-006", "Touches: FR-006, FR-007"),
             commit("touch E-002", "Refs: E-002")))
def test_check_passes_a_commit_inside_the_prd_folder(scratch):
    """@prd T-350.2"""
    r = run(scratch, CHECK)
    expect(r, 0, stdout="", stderr="")
