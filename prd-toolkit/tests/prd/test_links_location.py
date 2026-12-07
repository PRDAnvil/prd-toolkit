"""links: reading a Location, finding its PRD, the URL cache and the default branch
(test-cases/links.yaml, FR-434 to FR-437)."""
import hashlib
import os
import shutil

import pytest

from links_support import SK, SetupError, expect, given, no_head_under, ws  # noqa: F401  (ws is the fixture)

BAD_LOCATION = ": location must be a backticked path or a backticked <git URL>#<folder>\n"


def _row7(text):
    def step(w):
        w.set_line(w.dash / "links.md", 7, w.sub(text))
    step.__name__ = "row7"
    return step


# -- FR-434 --

@given("LU", "LD", "LS")
def test_url_location_folder_trimmed(ws):
    """@prd T-434.1"""
    r = ws.run("LINKS add DASH file://<tmp>/up#/docs/prd/orders/", ws.down)
    expect(ws, r, exit=0, stdout_exact_lines=[
        "links.md: added Upstreams row orders `file://<tmp>/up#/docs/prd/orders/`",
        "orders is not on disk: add this row to the Consumers table of its links.md "
        "(file://<tmp>/up#docs/prd/orders): | dash | `<git URL of this repository>#docs/prd/dash` |",
    ])
    assert not (ws.uord / "links.md").exists()


@given("LU", "LD")
def test_malformed_locations(ws):
    """@prd T-434.2"""
    expect(ws, ws.run("LINKS add DASH ssh://127.0.0.1/x.git", ws.down), exit=2, stdout="",
           stderr="prd_links: '`ssh://127.0.0.1/x.git`'" + BAD_LOCATION)
    expect(ws, ws.run("LINKS add DASH file://<tmp>/up#/", ws.down), exit=2, stdout="",
           stderr="prd_links: '`file://<tmp>/up#/`'" + BAD_LOCATION)
    expect(ws, ws.run("LINKS add DASH '` ../up`'", ws.down), exit=2, stdout="",
           stderr="prd_links: '` ../up`'" + BAD_LOCATION)
    assert not (ws.dash / "links.md").exists()


@given("LU", "LD")
def test_backticked_location_given(ws):
    """@prd T-434.3"""
    r = ws.run("LINKS add DASH '`../up`'", ws.down)
    expect(ws, r, exit=0, stdout_contains_line="links.md: added Upstreams row orders `../up`")
    links_md = ws.dash / "links.md"
    assert links_md.is_file(), f"{links_md} does not exist"
    lines = links_md.read_text(encoding="utf-8").splitlines()
    want = ws.sub("| orders | `../up` |  |  |  |")
    assert len(lines) >= 7, f"{links_md} has no line 7: {lines!r}"
    assert lines[6] == want, f"line 7 of {links_md} is {lines[6]!r}, expected {want!r}"


# -- FR-435 --

def _worktree(w):
    w.git(w.down, "worktree", "add", "-q", "--detach", str(w.down / ".worktrees" / "b"))


def _worktree_up_link(w):
    os.symlink(w.up, w.down / ".worktrees" / "up")


@given("LU", "LD", "LS", "LL", "LY", _worktree)
def test_worktree_root(ws):
    """@prd T-435.1"""
    b = ws.down / ".worktrees" / "b"
    r = ws.run("LINKS check DOWN/.worktrees/b/docs/prd/dash", b)
    expect(ws, r, exit=3,
           stdout="upstream orders: unreachable (`../up` is unreachable: no directory <tmp>/down/.worktrees/up)\n")


@given("LU", "LD", "LS", "LL", "LY", _worktree, _worktree_up_link)
def test_worktree_root_symlink(ws):
    """@prd T-435.2"""
    b = ws.down / ".worktrees" / "b"
    r = ws.run("LINKS check DOWN/.worktrees/b/docs/prd/dash", b)
    expect(ws, r, exit=0, stdout="upstream orders table:orders: same\n")


def _outside_git(w):
    import subprocess
    from links_support import links_env
    proc = subprocess.run(["git", "-C", str(w.tmp), "rev-parse", "--show-toplevel"], env=links_env(w.tmp),
                          capture_output=True)
    if proc.returncode == 0:
        raise SetupError(f"{w.tmp} lies in a git checkout")


def _copy_loose(w):
    shutil.copytree(w.dash, w.tmp / "loose" / "docs" / "prd" / "dash", symlinks=True)


@given("LU", "LD", "LS", "LL", "LY", _outside_git, _copy_loose)
def test_no_checkout(ws):
    """@prd T-435.3"""
    r = ws.run("LINKS check <tmp>/loose/docs/prd/dash", ws.tmp)
    expect(ws, r, exit=3,
           stdout="upstream orders: unreachable (`../up` is unreachable: no directory <tmp>/loose/docs/prd/up)\n")


@given("LU", "LD", "LS", "LL")
def test_no_directory(ws):
    """@prd T-435.4"""
    before = (ws.dash / "links.md").read_bytes()
    expect(ws, ws.run("LINKS add DASH ../nowhere", ws.down), exit=1, stdout="",
           stderr="refused: `../nowhere` is unreachable: no directory <tmp>/nowhere\n")
    assert (ws.dash / "links.md").read_bytes() == before


@given("LU", "LD", "LS", "LL", _row7("| billing | `../up` |  |  | verified |"))
def test_holds_another_prd(ws):
    """@prd T-435.5"""
    expect(ws, ws.run("LINKS check DASH", ws.down), exit=1, stdout="",
           stderr="refused: `../up` holds PRD orders, not billing\n")


def _empty_and_extra(w):
    (w.tmp / "empty").mkdir()
    extra = w.up / "docs" / "prd" / "extra"
    shutil.copytree(w.uord, extra)
    w.replace_line(extra / "prd.md", "prd: orders", "prd: extra")


@given("LU", "LD", _empty_and_extra)
def test_no_prd_or_several(ws):
    """@prd T-435.6"""
    expect(ws, ws.run("LINKS add DASH ../empty", ws.down), exit=1, stdout="",
           stderr="refused: `../empty` holds no PRD\n")
    expect(ws, ws.run("LINKS add DASH ../up", ws.down), exit=1, stdout="",
           stderr="refused: `../up` holds PRDs extra, orders; a path location names a repository with one PRD\n")
    assert not (ws.dash / "links.md").exists()


# -- FR-436 --

URL_ROW = "| orders | `file://<tmp>/up#docs/prd/orders` |  |  | verified |"


def _sync_first(w):
    w.step_links("LINKS sync DASH orders", w.down)


def _bump(w):
    w.replace_line(w.uord / "prd.md", "version: 1.0.0", "version: 1.1.0")
    w.commit(w.up, "bump")


@given("LU", "LD", "LS", "LL", _row7(URL_ROW))
def test_url_read_from_bare_clone(ws):
    """@prd T-436.1"""
    r = ws.run("LINKS sync DASH orders", ws.down)
    expect(ws, r, exit=0,
           stdout="wrote contracts/upstream/orders/schema.sql\nlinks.md: locked orders 1.0.0 at <HU> (main)\n")
    key = hashlib.sha256(ws.sub("file://<tmp>/up").encode("utf-8")).hexdigest()[:16]
    clone = ws.cache / key
    assert (clone / "HEAD").is_file(), f"{clone}/HEAD is not a file"
    assert ws.git(clone, "rev-parse", "--is-bare-repository") == "true"
    assert ws.git(ws.up, "status", "--porcelain") == ""


@given("LU", "LD", "LS", "LL", _row7(URL_ROW), _sync_first, _bump)
def test_url_fetched_on_later_use(ws):
    """@prd T-436.2"""
    r = ws.run("LINKS sync DASH orders", ws.down)
    expect(ws, r, exit=0, stdout_contains_line="links.md: locked orders 1.1.0 at <HU> (main)")
    assert ws.cache.is_dir(), f"{ws.cache} is not a folder"
    entries = sorted(ws.cache.iterdir())
    folders = [p for p in entries if p.is_dir()]  # a file there is not counted
    assert len(folders) == 1, f"{ws.cache} holds {len(folders)} folders: {folders!r} (all entries: {entries!r})"


@given("LU", "LD", "LS", "LL", _row7("| orders | `file://<tmp>/nothere#docs/prd/orders` |  |  | verified |"))
def test_url_clone_fails(ws):
    """@prd T-436.3"""
    r = ws.run("LINKS check DASH", ws.down)
    expect(ws, r, exit=3,
           stdout_first_line_starts="upstream orders: unreachable "
                                    "(`file://<tmp>/nothere#docs/prd/orders` is unreachable: git clone: ",
           stdout_count_of_line=("", 0))
    assert len(r.stdout.splitlines()) == 1, r.stdout
    assert no_head_under(ws.cache), f"a folder under {ws.cache} holds a file named HEAD"


@given("LU", "LD", "LS", "LL", _row7("| billing | `file://<tmp>/up#docs/prd/orders` |  |  | verified |"))
def test_url_prd_refusals(ws):
    """@prd T-436.4"""
    before = (ws.dash / "links.md").read_bytes()
    expect(ws, ws.run("LINKS check DASH", ws.down), exit=1, stdout="",
           stderr="refused: `file://<tmp>/up#docs/prd/orders` holds PRD orders, not billing\n")
    expect(ws, ws.run("LINKS add DASH file://<tmp>/up#docs/prd/nope", ws.down), exit=1, stdout="",
           stderr="refused: `file://<tmp>/up#docs/prd/nope` holds no PRD\n")
    assert (ws.dash / "links.md").read_bytes() == before


# -- FR-437 --

def _origin_head(w):
    w.git(w.up, "update-ref", "refs/remotes/origin/trunk", "HEAD")
    w.git(w.up, "symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/trunk")


@given("LU", "LD", "LS", "LL", _origin_head)
def test_default_branch_origin_head(ws):
    """@prd T-437.1"""
    r = ws.run("LINKS sync DASH orders", ws.down)
    expect(ws, r, exit=0, stdout_contains_line="links.md: locked orders 1.0.0 at <HU> (origin/trunk)")


@given("LU", "LD", "LS", "LL", lambda w: w.git(w.up, "branch", "-m", "trunk"))
def test_no_default_branch(ws):
    """@prd T-437.2"""
    before = (ws.dash / "links.md").read_bytes()
    expect(ws, ws.run("LINKS sync DASH orders", ws.down), exit=1, stdout="",
           stderr="refused: `../up` has no ref main; pass --ref <branch>\n")
    expect(ws, ws.run("LINKS sync DASH orders --ref nope", ws.down), exit=1, stdout="",
           stderr="refused: `../up` has no ref nope\n")
    expect(ws, ws.run("LINKS check DASH", ws.down), exit=3,
           stdout="upstream orders: unreachable (`../up` has no ref main; pass --ref <branch>)\n")
    assert (ws.dash / "links.md").read_bytes() == before
    assert not (ws.dash / "contracts" / "upstream").exists()
