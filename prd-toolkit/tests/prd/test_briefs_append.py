"""Characterization tests of `prd brief collect --append` (features/briefs.md FR-364; test-cases/briefs.yaml)."""
from briefs_support import (  # noqa: F401
    R, SetupError, assert_refused, case_tmp, expected_stdout, file_lines, files, given, run, write_text,
)

# T-364.1's effect: the four lines appended, in order (\" is a backslash and a quote, as json.dumps writes them).
APPENDED = [
    r'- Q1, Dana, 2026-12-08 (doc comment): "Start in \"February\"; older rows are noise." → CS-008 changes AC-005.1',
    '- claim (FR-006), Dana, 2026-12-08 (doc comment): "Keep the total." → confirmed, no change',
    '- unanchored, Lee, 2026-12-09 (email): "Looks right to me — thanks." → follow-up',
    '- claim, Dana, 2026-12-08 (doc comment): "Fine." → confirmed, no change',
]


def _append(tmp):
    res = run(tmp, "BRIEF collect R --append <tmp>/wl.json")
    assert res.exit == 0, res.stdout + res.stderr
    assert res.err == b"", res.stderr
    assert res.out == expected_stdout("appended 4 answers to R\n"), res.stdout


@given("B0", "BA")
def test_append_to_answers(case_tmp):
    """@prd T-364.1"""
    tmp = case_tmp
    old = file_lines(tmp / R)
    _append(tmp)
    new = file_lines(tmp / R)
    assert len(new) == 75, len(new)
    assert new[:71] == old[:71]
    assert new[71:75] == APPENDED


@given("B0", "BA", "D 68-71")
def test_append_adds_answers_section(case_tmp):
    """@prd T-364.2"""
    tmp = case_tmp
    old = file_lines(tmp / R)
    _append(tmp)
    new = file_lines(tmp / R)
    assert len(new) == 74, len(new)
    assert new[:67] == old[:67]
    assert new[67:70] == ["", "## Answers", ""]
    assert new[70:74] == APPENDED


def _worklists(tmp):
    text = files("worklist")
    old_brief, new_brief = '"brief": "reports"', '"brief": "monthly"'
    outcome = ', "outcome": "confirmed, no change"'
    if old_brief not in text or outcome not in text:
        raise SetupError("files.worklist lacks a text the setup names")
    write_text(tmp / "w1.json", text.replace(old_brief, new_brief, 1))
    write_text(tmp / "w2.json", text.replace(outcome, "", 1))
    write_text(tmp / "w3.json", "[]")


@given("B0", "BA", _worklists)
def test_bad_worklists(case_tmp):
    """@prd T-364.3"""
    tmp = case_tmp
    r_before = (tmp / R).read_bytes()
    for name, reason in (("w1.json", "the worklist is for monthly, not reports"),
                         ("w2.json", "item 2 has no outcome"),
                         ("w3.json", "not a worklist"),
                         ("none.json", "cannot read")):
        assert_refused(run(tmp, f"BRIEF collect R --append <tmp>/{name}"), 2,
                       f"prd_brief: collect: {tmp}/{name}: {reason}\n")
    assert (tmp / R).read_bytes() == r_before


@given("B0", "BA")
def test_exactly_one_mode(case_tmp):
    """@prd T-364.4"""
    tmp = case_tmp
    r_before = (tmp / R).read_bytes()
    for command in ("BRIEF collect R", "BRIEF collect R --answers <tmp>/answers.json --append <tmp>/wl.json"):
        assert_refused(run(tmp, command), 2, "prd_brief: collect needs exactly one of --answers or --append\n")
    assert (tmp / R).read_bytes() == r_before
