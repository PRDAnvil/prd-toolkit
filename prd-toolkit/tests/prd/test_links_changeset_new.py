"""links: `changeset new`, the record it writes and its refusals (test-cases/links.yaml, FR-450, FR-451)."""
import shutil

from links_support import CS0, cells, expect, file_lines, given, ws  # noqa: F401  (ws is the fixture)

NEW = "LINKS changeset new DASH --title 'Wider amount' --member ../up"


def _no_changes(ws):
    assert not (ws.dash / "changes").exists()


# -- FR-450 --

@given("LU", "LD", "LS", "LL")
def test_new_members(ws):
    """@prd T-450.1"""
    r = ws.run("LINKS changeset new DASH --title 'Wider amount' --member '`../up`' --member .", ws.down)
    expect(ws, r, exit=0, stdout="REC\n")
    assert file_lines(ws.rec) == CS0


@given("LU", "LD", "LS", "LL")
def test_new_row_order(ws):
    """@prd T-450.2"""
    expect(ws, ws.run(NEW, ws.down), exit=0, stdout="REC\n")
    lines = file_lines(ws.rec)
    assert lines[7].startswith("| 1 | orders |"), lines
    assert lines[8].startswith("| 2 | dash |"), lines


def _no_needs_and_system_level(w):
    w.set_line(w.dash / "links.md", 7, "| orders | `../up` |  |  |  |")
    w.insert_after(w.dash / "testing.md", "| judged | `pytest tests/judged` | local | build |",
                   ["| system | `pytest tests/system` | staging | deploy |"])


@given("LU", "LD", "LS", "LL", _no_needs_and_system_level)
def test_new_waits_for_default_need(ws):
    """@prd T-450.3"""
    expect(ws, ws.run(NEW, ws.down), exit=0, stdout="REC\n")
    want = list(CS0)
    want[7] = "| 1 | orders | `../up` | cs-001-wider-amount | 1.0.0 | — | — | live in staging | proposed |"
    want[8] = "| 2 | dash | `.` | cs-001-wider-amount | 1.0.0 | — | orders live in staging | verified | proposed |"
    assert file_lines(ws.rec) == want


@given("LU", "LD", "LS", "LL", "LP")
def test_new_target_highest_need(ws):
    """@prd T-450.4"""
    expect(ws, ws.run(NEW, ws.down), exit=0, stdout="REC\n")
    want = list(CS0)
    want[7] = "| 1 | orders | `../up` | cs-001-wider-amount | 1.0.0 | — | — | live in production | proposed |"
    want[8] = ("| 2 | dash | `.` | cs-001-wider-amount | 1.0.0 | — | orders live in production | verified "
               "| proposed |")
    assert file_lines(ws.rec) == want


def _cs004_and_dirty_version(w):
    w.write(w.dash / "changes" / "CS-004.md", ["# CS-004 old"])
    w.replace_line(w.dash / "prd.md", "version: 1.0.0", "version: 1.1.0")


@given("LU", "LD", "LS", "LL", _cs004_and_dirty_version)
def test_new_numbering_and_version(ws):
    """@prd T-450.5"""
    expect(ws, ws.run(NEW, ws.down), exit=0, stdout="<tmp>/down/docs/prd/dash/changes/CS-005.md\n")
    want = [line.replace("CS-001", "CS-005").replace("cs-001", "cs-005") for line in CS0]
    lines = file_lines(ws.dash / "changes" / "CS-005.md")
    assert lines == want
    dash_rows = [row for row in lines if row.startswith("|") and cells(row)[1:2] == ["dash"]]
    assert len(dash_rows) == 1 and cells(dash_rows[0])[4] == "1.0.0", dash_rows


@given("LU", "LD", "LS", "LL")
def test_new_branch_slug(ws):
    """@prd T-450.6"""
    r = ws.run("LINKS changeset new DASH --title 'Aaaaaaaaa, bbbbbbbbb! ccccccccc / ddddddddd eeee' --member ../up",
               ws.down)
    expect(ws, r, exit=0, stdout="REC\n")
    lines = file_lines(ws.rec)
    assert lines[0] == "# CS-001 Aaaaaaaaa, bbbbbbbbb! ccccccccc / ddddddddd eeee"
    branches = [cells(lines[i])[3] for i in (7, 8)]
    assert branches == ["cs-001-aaaaaaaaa-bbbbbbbbb-ccccccccc-ddddddddd"] * 2, branches


def _dash_format2(w):
    w.format2(w.dash, w.down)


def _seed_ids_branch(w):
    """DOWN's local branch prd-ids points at a parentless commit `seed` whose tree holds only `dash.ids` with the
    one line `CS-004 2026-12-01 seed`, made with hash-object -w, mktree and commit-tree (no file of DOWN written,
    neither the index nor HEAD changed)."""
    blob = w.git(w.down, "hash-object", "-w", "--stdin", stdin=b"CS-004 2026-12-01 seed\n")
    tree = w.git(w.down, "mktree", stdin=f"100644 blob {blob}\tdash.ids\n".encode("utf-8"))
    seed = w.git(w.down, "commit-tree", tree, "-m", "seed")
    w.git(w.down, "update-ref", "refs/heads/prd-ids", seed)
    w.vars["<SEED>"] = seed


@given("LU", "LD", "LS", "LL", _dash_format2, _seed_ids_branch)
def test_new_format2_claims_on_ledger(ws):
    """@prd T-450.7"""
    expect(ws, ws.run(NEW, ws.down), exit=0, stdout="<tmp>/down/docs/prd/dash/changes/CS-005.md\n")
    want = [line.replace("CS-001", "CS-005").replace("cs-001", "cs-005") for line in CS0]
    assert file_lines(ws.dash / "changes" / "CS-005.md") == want
    assert sorted(p.name for p in (ws.dash / "changes").iterdir()) == ["CS-005.md"]
    show = ws.git_proc(ws.down, "show", "prd-ids:dash.ids")
    assert show.returncode == 0, show.stderr.decode("utf-8", "replace")
    assert show.stdout.decode("utf-8").splitlines() == ["CS-004 2026-12-01 seed", "CS-005 2026-12-06 claim"]
    parent = ws.git_proc(ws.down, "rev-parse", "prd-ids^")
    assert parent.returncode == 0, parent.stderr.decode("utf-8", "replace")
    assert parent.stdout.decode("utf-8").strip() == ws.vars["<SEED>"]


@given("LU", "LD", "LS", "LL", _dash_format2,
       lambda w: w.git(w.down, "remote", "add", "origin", str(w.tmp / "missing.git")))
def test_new_format2_claim_refused(ws):
    """@prd T-450.8"""
    assert not (ws.tmp / "missing.git").exists()
    r = ws.run(NEW, ws.down)
    expect(ws, r, exit=1, stdout="", stderr_single_line_starts="refused: cannot reach the remote origin: ")
    assert r.stderr.splitlines()[0].endswith("; retry when it is reachable"), r.stderr
    changes = ws.dash / "changes"
    if changes.exists():
        assert [p.name for p in changes.rglob("CS-*")] == [], list(changes.rglob("CS-*"))
    ref = ws.git_proc(ws.down, "show-ref", "--verify", "--quiet", "refs/heads/prd-ids")
    assert ref.returncode == 1, (ref.returncode, ref.stderr)


# -- FR-451 --

@given("LU", "LD", "LS", "LL")
def test_new_url_member(ws):
    """@prd T-451.1"""
    expect(ws, ws.run("LINKS changeset new DASH --title x --member file://<tmp>/up#docs/prd/orders", ws.down),
           exit=1, stdout="", stderr="refused: file://<tmp>/up#docs/prd/orders is not cloned on this machine\n")
    _no_changes(ws)


@given("LU", "LD", "LS", "LL")
def test_new_no_other_member(ws):
    """@prd T-451.2"""
    expect(ws, ws.run("LINKS changeset new DASH --title x", ws.down), exit=1, stdout="",
           stderr="refused: dash is linked to no other member\n")
    _no_changes(ws)


@given("LU", "LD", "LS", "LL",
       lambda w: w.insert_after_n(w.uord / "links.md", 6, ["| dash | `../down` |  |  |  |"]))
def test_new_cycle(ws):
    """@prd T-451.3"""
    expect(ws, ws.run("LINKS changeset new DASH --title x --member ../up", ws.down), exit=1, stdout="",
           stderr="refused: the members' links form a cycle: dash → orders → dash\n")
    _no_changes(ws)


@given("LU", "LD", "LS", "LL", lambda w: shutil.copytree(w.up, w.tmp / "up2", symlinks=True))
def test_new_two_members_one_slug(ws):
    """@prd T-451.4"""
    expect(ws, ws.run("LINKS changeset new DASH --title x --member ../up --member ../up2", ws.down), exit=1,
           stdout="", stderr="refused: two members hold PRD orders: `../up` and `../up2`\n")
    _no_changes(ws)


def _short_version(w):
    w.replace_line(w.uord / "prd.md", "version: 1.0.0", "version: 1.0")
    w.commit(w.up, "short version")


@given("LU", "LD", "LS", "LL", _short_version)
def test_new_bad_version(ws):
    """@prd T-451.5"""
    expect(ws, ws.run("LINKS changeset new DASH --title x --member ../up", ws.down), exit=1, stdout="",
           stderr="refused: orders has no X.Y.Z version (found '1.0')\n")
    _no_changes(ws)


@given("LU", "LD", "LS", "LL", lambda w: w.set_line(w.dash / "links.md", 7, "| orders | `../up` |  |  | live in a;b |"))
def test_new_need_not_writable(ws):
    """@prd T-451.6"""
    expect(ws, ws.run("LINKS changeset new DASH --title x --member ../up", ws.down), exit=1, stdout="",
           stderr="refused: live in a;b cannot be written into the record table\n")
    _no_changes(ws)


@given("LU", "LD", "LS", "LL", lambda w: w.write(w.dash / "changes" / "CS-999.md", ["# CS-999 last"]))
def test_new_numbers_run_out(ws):
    """@prd T-451.7"""
    before = (ws.dash / "changes" / "CS-999.md").read_bytes()
    expect(ws, ws.run("LINKS changeset new DASH --title x --member ../up", ws.down), exit=1, stdout="",
           stderr="refused: changes/ already holds CS-999; the record numbers have run out\n")
    assert sorted(p.name for p in (ws.dash / "changes").iterdir()) == ["CS-999.md"]
    assert (ws.dash / "changes" / "CS-999.md").read_bytes() == before


@given("LU", "LD", "LS", "LL")
def test_new_bad_title(ws):
    """@prd T-451.8"""
    expect(ws, ws.run("LINKS changeset new DASH --title '' --member ../up", ws.down), exit=2, stdout="",
           stderr="prd_links: --title is empty\n")
    expect(ws, ws.run("LINKS changeset new DASH --title '!!!' --member ../up", ws.down), exit=2, stdout="",
           stderr="prd_links: --title '!!!' has no letter or digit to name the branch\n")
    _no_changes(ws)
