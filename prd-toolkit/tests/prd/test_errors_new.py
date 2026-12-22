"""errors area, FR-343: `prd_error.py new` (test-cases/errors.yaml)."""
from __future__ import annotations

from errors_support import (
    XI_COMMITS, entry_lines, errors_md, expect, files, git_result, given, line_after, lines_after, new_entry,
    one_of, run, scratch, snapshot, write_lines, write_text, delete,
)

NEW_REPORT = "python ERROR new docs/prd/orders --title 'A report line is missing' --source 'a reader'"


def _text(tmp) -> str:
    return errors_md(tmp).read_text(encoding="utf-8")


def _unchanged_after_each(tmp, cases):
    for text, exit, stderr in cases:
        before = snapshot(errors_md(tmp))
        r = run(tmp, text)
        expect(r, exit, stdout="", stderr=stderr)
        assert snapshot(errors_md(tmp)) == before, f"errors.md changed after {text}"


@given("N0", write_text("<tmp>/evidence.txt",
                        "Traceback (most recent call last):   \n  File importer.py, line 12\nKeyError: row 1001\n\n\n"))
def test_new_writes_the_entry_in_place_of_the_placeholder(scratch):
    """@prd T-343.1"""
    r = run(scratch, "python ERROR new docs/prd/orders --title '  The importer   stops at row 1000 '"
                     " --source 'a run on   the October file' --touches FR-003 --evidence-file <tmp>/evidence.txt")
    expect(r, 0, stdout="E-001\n", stderr="")
    text = _text(scratch)
    one_of(text.splitlines(), r.days, lambda day: [
        "# Error ledger", "", "### E-001 The importer stops at row 1000",
        f"Detected: {day}, a run on the October file", "Classification: unclassified", "Touches: FR-003",
        "Evidence: Traceback (most recent call last):", "    File importer.py, line 12", "  KeyError: row 1001",
        "Diagnosis: -", "Resolution: -", "Recurrence of: -",
    ])
    assert text.endswith("\n") and not text.endswith("\n\n"), repr(text)


@given("N0", "XT")
def test_new_numbers_one_above_the_highest(scratch):
    """@prd T-343.2"""
    r = run(scratch, NEW_REPORT)
    expect(r, 0, stdout="E-004\n", stderr="")
    lines = _text(scratch).splitlines()
    assert "### E-004 A report line is missing" in lines
    assert not [line for line in lines if line.startswith("### E-002")]


@given("N0", "NE2")
def test_new_appends_after_the_ledger_text(scratch):
    """@prd T-343.3"""
    r = run(scratch, NEW_REPORT)
    expect(r, 0, stdout="E-002\n", stderr="")
    base = files("errors_proposed").rstrip("\n")
    one_of(_text(scratch), r.days, lambda day: base + "\n\n" + "".join(
        line + "\n" for line in new_entry(2, "A report line is missing", day)))


@given("N0", delete("errors.md"))
def test_new_creates_a_missing_ledger(scratch):
    """@prd T-343.4"""
    r = run(scratch, NEW_REPORT)
    expect(r, 0, stdout="E-001\n", stderr="")
    assert errors_md(scratch).is_file()
    one_of(_text(scratch), r.days, lambda day: "# Error ledger\n\n" + "".join(
        line + "\n" for line in new_entry(1, "A report line is missing", day)))


@given("N0", write_text("errors.md", "\n\n"))
def test_new_rewrites_a_ledger_of_white_space(scratch):
    """@prd T-343.5"""
    r = run(scratch, NEW_REPORT)
    expect(r, 0, stdout="E-001\n", stderr="")
    one_of(_text(scratch), r.days, lambda day: "# Error ledger\n\n" + "".join(
        line + "\n" for line in new_entry(1, "A report line is missing", day)))


@given("N0", "XQ")
def test_new_replaces_the_placeholder_and_keeps_the_text_after_it(scratch):
    """@prd T-343.6"""
    r = run(scratch, NEW_REPORT)
    expect(r, 0, stdout="E-001\n", stderr="")
    text = _text(scratch)
    one_of(text.splitlines(), r.days, lambda day: [
        "# Error ledger", "", *new_entry(1, "A report line is missing", day), "", "Notes kept below the ledger."])
    assert text.endswith("\n") and not text.endswith("\n\n"), repr(text)


@given("N0")
def test_new_writes_the_touches_list(scratch):
    """@prd T-343.7"""
    r1 = run(scratch, NEW_REPORT + " --touches -")
    expect(r1, 0, stdout="E-001\n", stderr="")
    r2 = run(scratch, "python ERROR new docs/prd/orders --title 'A total is missing' --source 'a reader'"
                      " --touches ' FR-003 , ,FR-006'")
    expect(r2, 0, stdout="E-002\n", stderr="")
    text = _text(scratch)
    assert line_after(entry_lines(text, "E-001"), "Classification: unclassified") == "Touches: -"
    assert line_after(entry_lines(text, "E-002"), "Classification: unclassified") == "Touches: FR-003, FR-006"


@given("N0", write_text("<tmp>/evidence.txt", "importer orders.csv\nstopped at row 1000\t\nexit 2\n"))
def test_new_writes_the_evidence_lines(scratch):
    """@prd T-343.8"""
    r = run(scratch, "python ERROR new docs/prd/orders --title 'The importer stops at row 1000'"
                     " --source 'a reader' --evidence-file <tmp>/evidence.txt")
    expect(r, 0, stdout="E-001\n", stderr="")
    assert lines_after(_text(scratch).splitlines(), "Classification: unclassified", 4) == [
        "Evidence: importer orders.csv", "  stopped at row 1000", "  exit 2", "Diagnosis: -"]


@given("N0")
def test_new_refuses_bad_touches(scratch):
    """@prd T-343.9"""
    base = "python ERROR new docs/prd/orders --title 'A total is missing' --source 'a reader' --touches "
    _unchanged_after_each(scratch, [
        (base + "-,FR-003", 1, "refused: Touches: - cannot be combined with IDs\n"),
        (base + "FR-003,FR-099,UJ-09", 1, "refused: Touches: FR-099, UJ-09 are not defined in the PRD\n"),
        (base + "FR-099", 1, "refused: Touches: FR-099 is not defined in the PRD\n"),
    ])


@given("N0", write_text("<tmp>/evidence.txt", "".join(
    ("~~~ fenced" if n == 3 else f"line {n}") + "\n" for n in range(1, 22))))
def test_new_refuses_undefined_ids_and_bad_evidence_together(scratch):
    """@prd T-343.10"""
    _unchanged_after_each(scratch, [
        ("python ERROR new docs/prd/orders --title 'A total is missing' --source 'a reader' --touches FR-099"
         " --evidence-file <tmp>/evidence.txt", 1,
         "refused: Touches: FR-099 is not defined in the PRD\n"
         "refused: Evidence: is 21 lines; at most 20\n"
         "refused: Evidence: line 3 would open a code fence; drop it or put text before it\n"),
    ])


@given("N0")
def test_new_needs_a_title_and_a_source(scratch):
    """@prd T-343.11"""
    _unchanged_after_each(scratch, [
        ("python ERROR new docs/prd/orders --title '   ' --source 'a reader'", 2,
         "prd_error: a title and a source are required\n"),
        ("python ERROR new docs/prd/orders --title 'A total is missing' --source '  '", 2,
         "prd_error: a title and a source are required\n"),
        ("python ERROR new docs/prd/orders --title '``` A fenced title' --source 'a reader'", 1,
         "refused: --title would open a code fence; drop it or put text before it\n"),
    ])


@given("N0")
def test_new_stops_at_the_first_failing_check(scratch):
    """@prd T-343.12"""
    _unchanged_after_each(scratch, [
        ("python ERROR new docs/prd/orders --title '  ' --source 'a reader' --touches -,FR-003", 1,
         "refused: Touches: - cannot be combined with IDs\n"),
        ("python ERROR new docs/prd/orders --title '``` x' --source 'a reader' --touches FR-099", 1,
         "refused: --title would open a code fence; drop it or put text before it\n"),
        ("python ERROR new docs/prd/orders --title 'A total is missing' --source 'a reader'"
         " --url ftp://example.com/x --touches FR-099", 1,
         "refused: URL: must start with http:// or https:// and hold no white space\n"),
    ])


@given("N0",
       write_text("<tmp>/evidence.txt", "\n" + "".join(f"line {n}\n" for n in range(2, 22))),
       write_text("<tmp>/blank.txt", "   \n   \n   \n"))
def test_new_drops_empty_lines_at_the_evidence_start(scratch):
    """@prd T-343.13"""
    r1 = run(scratch, "python ERROR new docs/prd/orders --title 'A total is missing' --source 'a reader'"
                      " --evidence-file <tmp>/evidence.txt")
    expect(r1, 0, stdout="E-001\n", stderr="")
    e1 = entry_lines(_text(scratch), "E-001")
    assert lines_after(e1, "Classification: unclassified", 21) == [
        "Evidence: line 2", *[f"  line {n}" for n in range(3, 22)], "Diagnosis: -"]
    r2 = run(scratch, "python ERROR new docs/prd/orders --title 'A count is missing' --source 'a reader'"
                      " --evidence-file <tmp>/blank.txt")
    expect(r2, 0, stdout="E-002\n", stderr="")
    e2 = entry_lines(_text(scratch), "E-002")
    assert line_after(e2, "Classification: unclassified") == "Diagnosis: -"
    assert not [line for line in e2 if line.startswith("Evidence:")]


@given("N0")
def test_new_names_an_unreadable_evidence_file(scratch):
    """@prd T-343.14"""
    before = snapshot(errors_md(scratch))
    r = run(scratch, "python ERROR new docs/prd/orders --title 'A total is missing' --source 'a reader'"
                     " --touches -,FR-003 --evidence-file <tmp>/missing.txt")
    expect(r, 2, stdout="", stderr=f"prd_error: --evidence-file {scratch}/missing.txt: cannot be read\n")
    assert snapshot(errors_md(scratch)) == before


@given("X0", "XF", "XI")
def test_new_numbers_from_the_local_id_ledger(scratch):
    """@prd T-343.15"""
    r1 = run(scratch, "python ERROR new docs/prd/orders --title 'A total is missing' --source 'a reader'"
                      " --touches FR-099")
    expect(r1, 1, stdout="", stderr="refused: Touches: FR-099 is not defined in the PRD\n")
    r2 = run(scratch, "python ERROR new docs/prd/orders --title '  A report   line is missing ' --source 'a reader'")
    expect(r2, 0, stdout="E-005\n", stderr="")
    one_of(_text(scratch).splitlines(), r2.days, lambda day: [
        "# Error ledger", "", *new_entry(5, "A report line is missing", day)])
    code, shown = git_result(scratch, "show", "prd-ids:orders.ids")
    assert code == 0, f"git show prd-ids:orders.ids exited {code}"
    one_of(shown.splitlines(), r2.days, lambda day: ["E-004 2026-12-01 seed", f"E-005 {day} claim"])
    code, parent = git_result(scratch, "rev-parse", "prd-ids^")
    assert code == 0, f"git rev-parse prd-ids^ exited {code}"
    assert parent.strip() == XI_COMMITS[scratch]


@given("X0", "XF", "XR")
def test_new_passes_on_the_claims_refusal_when_the_remote_is_unreachable(scratch):
    """@prd T-343.16"""
    before = snapshot(errors_md(scratch))
    r = run(scratch, NEW_REPORT)
    expect(r, 1, stdout="")
    lines = r.err.splitlines()
    assert len(lines) == 1, repr(r.stderr)
    assert lines[0].startswith("refused: cannot reach the remote origin: "), repr(r.stderr)
    assert lines[0].endswith("; retry when it is reachable"), repr(r.stderr)
    assert snapshot(errors_md(scratch)) == before
    code, _ = git_result(scratch, "show-ref", "--verify", "--quiet", "refs/heads/prd-ids")
    assert code == 1
