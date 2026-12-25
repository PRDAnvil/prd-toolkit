"""`prd change check`: `version-ahead` and the change-set records and upstream snapshots of a linked PRD (AC-516.5)."""
from __future__ import annotations

from change_support import (  # noqa: F401  (case is a fixture)
    F2, FB, FL, G0, GC, GF, case, exit_is, given, line_becomes, no_file_changes, run_case, snapshot, stderr_is,
    stdout_is, write,
)

CHECK = "python CHANGE check docs/prd/orders main..feat/ids"

LINKS = write(
    "links.md",
    "# Links",
    "",
    "## Upstreams",
    "",
    "| Upstream | Location | Version | Commit | Needs |",
    "|---|---|---|---|---|",
    "| greet | `../greet` | | | verified |",
)
CHANGE_SET = write(
    "changes/CS-001.md",
    "# CS-001 Two repositories",
    "",
    "## Log",
    "",
    "- 2026-12-01 greet landed (PRD 2.0.0)",
)
SNAPSHOT = write("contracts/upstream/greet/notes.yaml", "old_flag: gone (removed in 3.0.0)")
OWN_BLOCK_AHEAD = line_becomes("features/import.md", 25, "Status: live (since 1.0.0)", "Status: live (since 1.1.0)")


@given(G0, GF, F2, FB, FL, LINKS, CHANGE_SET, SNAPSHOT, OWN_BLOCK_AHEAD, GC)
def test_a_linked_prds_records_and_snapshots_are_not_read(case):  # noqa: F811
    """@prd T-516.13"""
    before = snapshot(case.tmp)
    r = run_case(case, CHECK)
    exit_is(r, 1)
    stderr_is(r, "")
    stdout_is(r, "features/import.md:25: version-ahead: names PRD version 1.1.0, above main's 1.0.0; "
                 "name the change number until it lands\n")
    no_file_changes(before, case)


@given(G0, GF, F2, FB, FL, CHANGE_SET, SNAPSHOT, GC)
def test_with_no_links_md_both_folders_are_read_as_any_other(case):  # noqa: F811
    """@prd T-516.14"""
    before = snapshot(case.tmp)
    r = run_case(case, CHECK)
    exit_is(r, 1)
    stderr_is(r, "")
    assert r.lines == [
        "changes/CS-001.md:5: version-ahead: names PRD version 2.0.0, above main's 1.0.0; "
        "name the change number until it lands",
        "contracts/upstream/greet/notes.yaml:1: version-ahead: names PRD version 3.0.0, above main's 1.0.0; "
        "name the change number until it lands",
    ], str(r)
    no_file_changes(before, case)
