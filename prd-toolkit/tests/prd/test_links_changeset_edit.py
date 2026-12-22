"""links: loading, setting, approving, stopping, logging, abandoning and closing a change-set record
(test-cases/links.yaml, FR-452 to FR-458)."""
import datetime

from links_support import (CS0, CS1, REC_HEADER, REC_SEP, TODAY, KnownFailure, cells, expect, file_lines, given,
                           log_lines, ws)  # noqa: F401  (ws is the fixture)

STATE_WHY = ("must be proposed, approved, built, verified or live in <env>, the environment a name of letters, "
             "digits, `_`, `.` or `-`\n")


def _links(command):
    def step(w):
        w.step_links(command)
    step.__name__ = "links_step"
    return step


def _rec_unchanged(ws, before):
    assert ws.rec.read_bytes() == before


# -- FR-452 --

@given("LU", "LD", "LS", "LL", "LC")
def test_record_path_shape(ws):
    """@prd T-452.1"""
    before = ws.rec.read_bytes()
    expect(ws, ws.run("LINKS changeset log DASH/CS-001.md x", ws.down), exit=2, stdout="",
           stderr="prd_links: <tmp>/down/docs/prd/dash/CS-001.md: a record is <PRD>/changes/CS-nnn.md\n")
    expect(ws, ws.run("LINKS changeset log DASH/changes/cs-001.md x", ws.down), exit=2, stdout="",
           stderr="prd_links: <tmp>/down/docs/prd/dash/changes/cs-001.md: a record is <PRD>/changes/CS-nnn.md\n")
    _rec_unchanged(ws, before)


@given("LU", "LD", "LS", "LL", "LC")
def test_record_missing(ws):
    """@prd T-452.2"""
    expect(ws, ws.run("LINKS changeset log DASH/changes/CS-009.md x", ws.down), exit=1, stdout="",
           stderr="refused: no record <tmp>/down/docs/prd/dash/changes/CS-009.md\n")
    assert not (ws.dash / "changes" / "CS-009.md").exists()


E147_SYMPTOM = "this script wrote: line 1: status 'paused'"


@given("LU", "LD", "LS", "LL", "LC", lambda w: w.set_line(w.rec, 4, "Status: paused"))
def test_record_not_clean(ws):
    """@prd T-452.3"""
    before = ws.rec.read_bytes()
    r = ws.run("LINKS changeset log REC x", ws.down)
    if any(E147_SYMPTOM in line for line in r.stderr.splitlines()):
        raise KnownFailure(f"E-147: a stderr line contains {E147_SYMPTOM!r}: {r.stderr!r}")
    expect(ws, r, exit=1, stdout="",
           stderr="refused: REC is not a record this script wrote: line 4: status 'paused' is outside the grammar\n")
    _rec_unchanged(ws, before)


@given("LU", "LD", "LS", "LL", "LC", _links("LINKS changeset abandon REC gone"))
def test_record_abandoned_refuses_all_but_log(ws):
    """@prd T-452.4"""
    for command in ("LINKS changeset set REC orders ids=FR-001", "LINKS changeset approve REC --reply yes",
                    "LINKS changeset stop REC dash x", "LINKS changeset close REC",
                    "LINKS changeset abandon REC again"):
        expect(ws, ws.run(command, ws.down), exit=1, stdout="", stderr="refused: CS-001 is abandoned\n")
    expect(ws, ws.run("LINKS changeset log REC after", ws.down), exit=0, stdout="REC\n")
    assert log_lines(ws.rec) == [f"- {TODAY} abandoned: gone", f"- {TODAY} after"]
    assert file_lines(ws.rec)[3] == "Status: abandoned"


@given("LU", "LD", "LS", "LL", "LC", lambda w: w.rec.chmod(0o640))
def test_record_written_whole_keeping_mode(ws):
    """@prd T-452.5"""
    expect(ws, ws.run("LINKS changeset log REC kept", ws.down), exit=0, stdout="REC\n")
    assert ws.rec.stat().st_mode & 0o7777 == 0o640, oct(ws.rec.stat().st_mode)
    assert sorted(p.name for p in (ws.dash / "changes").iterdir()) == ["CS-001.md"]
    assert file_lines(ws.rec) == CS0 + ["", f"- {TODAY} kept"]


# -- FR-453 --

@given("LU", "LD", "LS", "LL", "LC")
def test_set_branch(ws):
    """@prd T-453.1"""
    expect(ws, ws.run("LINKS changeset set REC orders Branch=cs-001-orders", ws.down), exit=0, stdout="REC\n")
    want = list(CS0)
    want[7] = "| 1 | orders | `../up` | cs-001-orders | 1.0.0 | — | — | verified | proposed |"
    assert file_lines(ws.rec) == want
    assert file_lines(ws.rec)[3] == "Status: proposed"


@given("LU", "LD", "LS", "LL", "LC", _links("LINKS changeset set REC orders version=1.1.0"))
def test_set_version_keeps_base(ws):
    """@prd T-453.2"""
    expect(ws, ws.run("LINKS changeset set REC orders version=1.2.0", ws.down), exit=0, stdout="REC\n")
    assert cells(file_lines(ws.rec)[7])[4] == "1.0.0 → 1.2.0"


@given("LU", "LD", "LS", "LL", "LC", _links("LINKS changeset set REC orders version=1.1.0"))
def test_set_version_back_to_base(ws):
    """@prd T-453.3"""
    expect(ws, ws.run("LINKS changeset set REC orders version=1.0.0", ws.down), exit=0, stdout="REC\n")
    assert file_lines(ws.rec) == CS0


@given("LU", "LD", "LS", "LL", "LC")
def test_set_ids(ws):
    """@prd T-453.4"""
    for command in ("LINKS changeset set REC orders ids=FR-001,NFR-002",
                    "LINKS changeset set REC dash 'ids=UJ-01 , FR-003'",
                    "LINKS changeset set REC dash ids=-"):
        expect(ws, ws.run(command, ws.down), exit=0, stdout="REC\n")
    lines = file_lines(ws.rec)
    assert cells(lines[7])[5] == "FR-001, NFR-002"
    assert cells(lines[8])[5] == "—"


@given("LU", "LD", "LS", "LL", "LC")
def test_set_malformed_fields(ws):
    """@prd T-453.5"""
    cases = [
        ("LINKS changeset set REC orders color=red", 2,
         "prd_links: 'color=red': give branch=<value>, version=<value>, ids=<value>, state=<value>\n"),
        ("LINKS changeset set REC orders 'branch=a b'", 2,
         "prd_links: branch 'a b': must be a branch name without spaces\n"),
        ("LINKS changeset set REC orders branch=a..b", 2,
         "prd_links: branch 'a..b': must be a branch name without spaces\n"),
        ("LINKS changeset set REC orders version=1.1", 2, "prd_links: version '1.1': must be X.Y.Z\n"),
        ("LINKS changeset set REC orders ids=X-1", 2,
         "prd_links: ids 'X-1': must be comma-separated UJ-, FR- or NFR- IDs, or —\n"),
        ("LINKS changeset set REC nobody ids=FR-001", 1, "refused: CS-001 has no row nobody\n"),
    ]
    for command, code, err in cases:
        expect(ws, ws.run(command, ws.down), exit=code, stdout="", stderr=err)
    assert file_lines(ws.rec) == CS0


@given("LU", lambda w: w.format2(w.uord, w.up), "LD", "LS", "LL", "LC")
def test_set_version_change_number(ws):
    """@prd T-453.6"""
    expect(ws, ws.run("LINKS changeset set REC orders version=CH-007", ws.down), exit=0, stdout="REC\n")
    expect(ws, ws.run("LINKS changeset set REC dash version=CH-007", ws.down), exit=2, stdout="",
           stderr="prd_links: version 'CH-007': must be X.Y.Z\n")
    want = list(CS0)
    want[7] = "| 1 | orders | `../up` | cs-001-wider-amount | 1.0.0 → CH-007 | — | — | verified | proposed |"
    assert file_lines(ws.rec) == want


# -- FR-454 --

@given("LU", "LD", "LS", "LL", "LC", "LA")
def test_state_malformed(ws):
    """@prd T-454.1"""
    expect(ws, ws.run("LINKS changeset set REC orders state=done", ws.down), exit=2, stdout="",
           stderr="prd_links: state 'done': " + STATE_WHY)
    expect(ws, ws.run("LINKS changeset set REC orders 'state=live in a|b'", ws.down), exit=2, stdout="",
           stderr="prd_links: state 'live in a|b': " + STATE_WHY)
    assert file_lines(ws.rec) == CS1


@given("LU", "LD", "LS", "LL", "LC", _links("LINKS changeset stop REC dash 'a human step'"))
def test_state_not_approved(ws):
    """@prd T-454.2"""
    before = ws.rec.read_bytes()
    expect(ws, ws.run("LINKS changeset set REC orders state=built", ws.down), exit=1, stdout="",
           stderr="refused: CS-001 is not approved yet\n")
    _rec_unchanged(ws, before)


@given("LU", "LD", "LS", "LL", "LC", "LA", _links("LINKS changeset set REC orders state=built state=verified"))
def test_state_cannot_go_back(ws):
    """@prd T-454.3"""
    before = ws.rec.read_bytes()
    expect(ws, ws.run("LINKS changeset set REC orders state=approved", ws.down), exit=1, stdout="",
           stderr="refused: orders cannot go back from verified to approved\n")
    _rec_unchanged(ws, before)


@given("LU", "LD", "LS", "LL", "LP", "LC", "LA",
       _links("LINKS changeset set REC orders state=verified 'state=live in production'"))
def test_state_earlier_environment(ws):
    """@prd T-454.4"""
    before = ws.rec.read_bytes()
    expect(ws, ws.run("LINKS changeset set REC orders 'state=live in staging'", ws.down), exit=1, stdout="",
           stderr="refused: orders: live in staging is before live in production\n")
    _rec_unchanged(ws, before)


@given("LU", "LD", "LS", "LL", "LC", "LA")
def test_state_past_target(ws):
    """@prd T-454.5"""
    expect(ws, ws.run("LINKS changeset set REC orders 'state=live in staging'", ws.down), exit=1, stdout="",
           stderr="refused: orders: live in staging is past its Target verified\n")
    assert file_lines(ws.rec) == CS1


@given("LU", "LD", "LS", "LL", "LC", "LA")
def test_state_waits_for_verified(ws):
    """@prd T-454.6"""
    expect(ws, ws.run("LINKS changeset set REC dash state=built", ws.down), exit=1, stdout="",
           stderr="refused: dash waits for orders verified; orders is approved\n")
    assert file_lines(ws.rec) == CS1


@given("LU", "LD", "LS", "LL", "LP", "LC", "LA",
       _links("LINKS changeset set REC orders state=verified 'state=live in staging'"))
def test_state_waits_for_later_environment(ws):
    """@prd T-454.7"""
    before = ws.rec.read_bytes()
    expect(ws, ws.run("LINKS changeset set REC dash state=built", ws.down), exit=1, stdout="",
           stderr="refused: dash waits for orders live in production; orders is live in staging\n")
    _rec_unchanged(ws, before)


@given("LU", "LD", "LS", "LL", "LP", "LC", "LA",
       _links("LINKS changeset set REC orders state=verified 'state=live in production'"))
def test_state_wait_holds(ws):
    """@prd T-454.8"""
    expect(ws, ws.run("LINKS changeset set REC dash state=built", ws.down), exit=0, stdout="REC\n")
    lines = file_lines(ws.rec)
    assert lines[9].endswith("| verified | built |"), lines[9]
    assert lines[3] == "Status: running"


@given("LU", "LD", "LS", "LL", "LP", "LC", "LA")
def test_state_unknown_environment(ws):
    """@prd T-454.9"""
    before = ws.rec.read_bytes()
    expect(ws, ws.run("LINKS changeset set REC orders 'state=live in qa'", ws.down), exit=1, stdout="",
           stderr="refused: orders's operations.md Environments has no qa\n")
    _rec_unchanged(ws, before)


@given("LU", "LD", "LS", "LL", "LC", "LA")
def test_state_accepted(ws):
    """@prd T-454.10"""
    expect(ws, ws.run("LINKS changeset set REC orders state=built state=verified", ws.down), exit=0, stdout="REC\n")
    want = list(CS1)
    want[3] = "Status: running"
    want[8] = want[8][: -len("| verified | approved |")] + "| verified | verified |"
    assert file_lines(ws.rec) == want


# -- FR-455 --

@given("LU", "LD", "LS", "LL", "LC")
def test_approve(ws):
    """@prd T-455.1"""
    expect(ws, ws.run("LINKS changeset approve REC --reply yes", ws.down), exit=0, stdout="REC\n")
    assert file_lines(ws.rec) == CS1


@given("LU", "LD", "LS", "LL", "LC", "LA", _links("LINKS changeset set REC orders state=built"))
def test_approve_amendment(ws):
    """@prd T-455.2"""
    expect(ws, ws.run("LINKS changeset approve REC --reply 'scope grew' --amendment", ws.down), exit=0,
           stdout="REC\n")
    lines = file_lines(ws.rec)
    assert lines[3] == "Status: approved"
    assert lines[4] == f'Approval: {TODAY}, "yes"'
    assert lines[5] == f'Approval: {TODAY}, "scope grew" (amendment)'
    orders = [row for row in lines if row.startswith("|") and row not in (REC_HEADER, REC_SEP)
              and cells(row)[1] == "orders"]
    assert len(orders) == 1 and cells(orders[0])[-1] == "built", orders


@given("LU", "LD", "LS", "LL", "LC")
def test_amendment_without_approval(ws):
    """@prd T-455.3"""
    expect(ws, ws.run("LINKS changeset approve REC --reply yes --amendment", ws.down), exit=1, stdout="",
           stderr="refused: CS-001 has no approval to amend\n")
    assert file_lines(ws.rec) == CS0


@given("LU", "LD", "LS", "LL", "LC", "LA")
def test_approve_twice(ws):
    """@prd T-455.4"""
    expect(ws, ws.run("LINKS changeset approve REC --reply again", ws.down), exit=1, stdout="",
           stderr="refused: CS-001 is approved, not proposed; a later approval is an --amendment\n")
    assert file_lines(ws.rec) == CS1


@given("LU", "LD", "LS", "LL", "LC", _links("LINKS changeset stop REC dash 'a human step'"))
def test_approve_clears_stop(ws):
    """@prd T-455.5"""
    expect(ws, ws.run("LINKS changeset approve REC --reply yes", ws.down), exit=0, stdout="REC\n")
    assert file_lines(ws.rec) == CS1 + ["", f"- {TODAY} dash stopped: a human step",
                                        f"- {TODAY} dash stop cleared by the first approval"]


@given("LU", "LD", "LS", "LL", "LC", _links("LINKS changeset stop REC dash 'a human step'"),
       lambda w: w.line_ends(w.rec, 8, "| verified | built |", "| verified | proposed |"))
def test_approve_stopped_with_progress(ws):
    """@prd T-455.6"""
    before = ws.rec.read_bytes()
    expect(ws, ws.run("LINKS changeset approve REC --reply yes", ws.down), exit=1, stdout="",
           stderr="refused: CS-001 is stopped: dash: a human step with no approval, and orders is built; "
                  "abandon it and start a new change set\n")
    _rec_unchanged(ws, before)


@given("LU", "LD", "LS", "LL", "LC")
def test_approve_empty_reply(ws):
    """@prd T-455.7"""
    expect(ws, ws.run("LINKS changeset approve REC --reply '  '", ws.down), exit=2, stdout="",
           stderr="prd_links: --reply is empty\n")
    assert file_lines(ws.rec) == CS0


# -- FR-456 --

@given("LU", "LD", "LS", "LL", "LC", "LA", _links("LINKS changeset set REC orders state=built"))
def test_stop(ws):
    """@prd T-456.1"""
    expect(ws, ws.run("LINKS changeset stop REC orders 'a human step'", ws.down), exit=0, stdout="REC\n")
    lines = file_lines(ws.rec)
    assert lines[3] == "Status: stopped: orders: a human step"
    assert lines[8].endswith("| verified | built |"), lines[8]
    assert log_lines(ws.rec) == [f"- {TODAY} orders stopped: a human step"]


@given("LU", "LD", "LS", "LL", "LC")
def test_stop_no_row(ws):
    """@prd T-456.2"""
    expect(ws, ws.run("LINKS changeset stop REC nobody x", ws.down), exit=1, stdout="",
           stderr="refused: CS-001 has no row nobody\n")
    assert file_lines(ws.rec) == CS0


@given("LU", "LD", "LS", "LL", "LC", "LW", _links("LINKS changeset close REC"))
def test_log_on_done_record(ws):
    """@prd T-456.3"""
    expect(ws, ws.run("LINKS changeset log REC 'landed orders'", ws.down), exit=0, stdout="REC\n")
    assert file_lines(ws.rec)[3] == "Status: done"
    assert log_lines(ws.rec) == [f"- {TODAY} closed: every row reached its target", f"- {TODAY} landed orders"]


@given("LU", "LD", "LS", "LL", "LC")
def test_abandon(ws):
    """@prd T-456.4"""
    expect(ws, ws.run("LINKS changeset abandon REC superseded", ws.down), exit=0, stdout="REC\n")
    want = list(CS0)
    want[3] = "Status: abandoned"
    assert file_lines(ws.rec) == want + ["", f"- {TODAY} abandoned: superseded"]


@given("LU", "LD", "LS", "LL", "LC")
def test_empty_reason_or_text(ws):
    """@prd T-456.5"""
    expect(ws, ws.run("LINKS changeset stop REC dash ''", ws.down), exit=2, stdout="",
           stderr="prd_links: the reason is empty\n")
    expect(ws, ws.run("LINKS changeset log REC '  '", ws.down), exit=2, stdout="",
           stderr="prd_links: the Log text is empty\n")
    expect(ws, ws.run("LINKS changeset abandon REC ''", ws.down), exit=2, stdout="",
           stderr="prd_links: the reason is empty\n")
    assert file_lines(ws.rec) == CS0


# -- FR-457 --

@given("LU", "LD", "LS", "LL", "LC", "LA")
def test_close_refused(ws):
    """@prd T-457.1"""
    expect(ws, ws.run("LINKS changeset close REC", ws.down), exit=1, stdout="",
           stderr="refused: CS-001: orders is approved, not its target verified\n")
    assert file_lines(ws.rec) == CS1


@given("LU", "LD", "LS", "LL", "LC", "LW")
def test_close(ws):
    """@prd T-457.2"""
    expect(ws, ws.run("LINKS changeset close REC", ws.down), exit=0, stdout="REC\n")
    assert file_lines(ws.rec) == [
        "# CS-001 Wider amount", "", f"Started: {TODAY} in dash", "Status: done", f'Approval: {TODAY}, "yes"', "",
        REC_HEADER, REC_SEP,
        "| 1 | orders | `../up` | cs-001-wider-amount | 1.0.0 | — | — | verified | verified |",
        "| 2 | dash | `.` | cs-001-wider-amount | 1.0.0 | — | orders verified | verified | verified |",
        "", "## Log", "", f"- {TODAY} closed: every row reached its target", "", "## Merge order", "",
        "1. orders (cs-001-wider-amount)", "2. dash (cs-001-wider-amount)",
    ]


# -- FR-458 --

@given("LU", "LD", "LS", "LL", "LC")
def test_free_text_on_one_line(ws):
    """@prd T-458.1"""
    expect(ws, ws.run("LINKS changeset log REC 'first line\n   second line\n\nthird  '", ws.down), exit=0,
           stdout="REC\n")
    assert file_lines(ws.rec)[-1] == f"- {TODAY} first line second line third"


@given("LU", "LD", "LS", "LL", "LC")
def test_today_settable(ws):
    """@prd T-458.2"""
    expect(ws, ws.run("LINKS changeset log REC x", ws.down, env={"PRD_LINKS_TODAY": "2026-02-30"}), exit=2,
           stdout="", stderr="prd_links: PRD_LINKS_TODAY '2026-02-30': must be YYYY-MM-DD\n")
    expect(ws, ws.run("LINKS changeset log REC y", ws.down, env={"PRD_LINKS_TODAY": "2027-01-02"}), exit=0,
           stdout="REC\n")
    lines = file_lines(ws.rec)
    assert lines[-1] == "- 2027-01-02 y"
    assert not any(line.endswith(" x") for line in lines), lines


@given("LU", "LD", "LS", "LL", "LC")
def test_today_blank_is_local_date(ws):
    """@prd T-458.3"""
    start = datetime.date.today().isoformat()
    r = ws.run("LINKS changeset log REC z", ws.down, env={"PRD_LINKS_TODAY": " "})
    end = datetime.date.today().isoformat()
    expect(ws, r, exit=0, stdout="REC\n")
    assert file_lines(ws.rec)[-1] in (f"- {start} z", f"- {end} z")
