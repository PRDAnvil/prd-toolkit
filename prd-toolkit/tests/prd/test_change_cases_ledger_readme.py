"""The ledger README cases of the change area: a claim's commit gives the ID ledger's tree a `README.md` holding the
ledger README template (FR-562, test-cases/change.yaml). Steps and helpers come from change_support.py (testing.md,
the change paragraph)."""
from __future__ import annotations

import shutil

from change_support import (
    G0, GF, LEDGER_IDENTITY, LL, LO, LR, REPO, SCRIPTS_DIR, Case, _lines_text, _step_git, assert_lines, case, exit_is, git_at, given,
    ledger_lines, line_matches, named, run_case, stderr_is, stdout_is,
)

__all__ = ["case"]  # the fixture, imported so pytest finds it

L7 = ["FR-007 2026-12-01 seed"]
TEMPLATE = REPO / "prd-toolkit" / "templates" / "ledger-readme.md"
OLD = ["old text"]
LOOKALIKE = ["FR-999 2026-12-01 claim", "FR-998 2026-12-01 seed"]


def ok_run(r, stdout: str) -> None:
    exit_is(r, 0)
    stderr_is(r, "")
    stdout_is(r, stdout)


def git_ok(cwd, *args: str):
    r = git_at(cwd, *args)
    assert r.exit == 0, f"git {' '.join(args)} in {cwd}\n{r}"
    return r


def readme_bytes(cwd) -> bytes:
    """The bytes `git show prd-ids:README.md` prints in `cwd`."""
    return git_ok(cwd, "show", "prd-ids:README.md").out


def tree_names(cwd) -> list[str]:
    return git_ok(cwd, "ls-tree", "--name-only", "prd-ids").stdout.splitlines()


@named("LL, with README.md holding the template's bytes")
def _ll_with_template(c: Case) -> None:
    """LL, with the ledger commit's tree also holding `README.md` whose bytes are those of the template: a ledger
    commit made as the header says (hash-object -w, mktree, commit-tree, no parent, message `seed`, author and
    committer Sample), the README blob written from the template's bytes as they are."""
    name = "LL+README(template)"
    blobs = {
        "README.md": _step_git(c, name, c.tmp, "hash-object", "-w", "--stdin", input=TEMPLATE.read_bytes()).strip(),
        "orders.ids": _step_git(c, name, c.tmp, "hash-object", "-w", "--stdin", input=_lines_text(L7)).strip(),
    }
    entries = "".join(f"100644 blob {blobs[f]}\t{f}\n" for f in sorted(blobs))
    tree = _step_git(c, name, c.tmp, "mktree", input=entries.encode("utf-8")).strip()
    sha = _step_git(c, name, c.tmp, "commit-tree", tree, "-m", "seed", env_extra=LEDGER_IDENTITY).strip()
    _step_git(c, name, c.tmp, "update-ref", "refs/heads/prd-ids", sha)
    c.shas["LL"] = sha


@named("copy <repo>/prd-toolkit/scripts to <tmp>/kit")
def _kit(c: Case) -> None:
    """Copy the folder <repo>/prd-toolkit/scripts to <tmp>/kit with shutil.copytree, leaving out every __pycache__."""
    shutil.copytree(SCRIPTS_DIR, c.tmp / "kit", ignore=shutil.ignore_patterns("__pycache__"))


@named("write <tmp>/kit/templates/ledger-readme.md as the template and the line `vendored copy`")
def _kit_template(c: Case) -> None:
    data = TEMPLATE.read_bytes()
    if data and not data.endswith(b"\n"):
        data += b"\n"
    path = c.tmp / "kit" / "templates" / "ledger-readme.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data + "vendored copy\n".encode("utf-8"))


@given(G0, GF, LL(L7))
def test_claim_writes_the_readme_beside_the_ids_file(case: Case):
    """@prd T-562.1"""
    r = run_case(case, "python CHANGE ids claim docs/prd/orders FR")
    ok_run(r, "FR-008\n")
    names = tree_names(case.tmp)
    assert sorted(names) == sorted(["README.md", "orders.ids"]), names
    assert readme_bytes(case.tmp) == TEMPLATE.read_bytes()
    assert_lines(case, ledger_lines(case.tmp, "prd-ids", "orders.ids"),
                 ["FR-007 2026-12-01 seed", "FR-008 <today> claim"])


@given(G0, GF, LL(L7, files={"orders.ids": L7, "README.md": OLD}, label_text="LL+README(old)"))
def test_claim_replaces_an_out_of_date_readme(case: Case):
    """@prd T-562.2"""
    r = run_case(case, "python CHANGE ids claim docs/prd/orders FR")
    ok_run(r, "FR-008\n")
    assert readme_bytes(case.tmp) == TEMPLATE.read_bytes()
    parents = git_at(case.tmp, "log", "-1", "--format=%P", "prd-ids")
    assert parents.exit == 0 and parents.stdout == case.shas["LL"] + "\n", str(parents)


@given(G0, GF, _ll_with_template)
def test_claim_keeps_a_readme_that_holds_the_template(case: Case):
    """@prd T-562.3"""
    r = run_case(case, "python CHANGE ids claim docs/prd/orders FR")
    ok_run(r, "FR-008\n")
    now = git_ok(case.tmp, "rev-parse", "prd-ids:README.md").stdout
    before = git_ok(case.tmp, "rev-parse", f"{case.shas['LL']}:README.md").stdout
    assert now == before, (now, before)
    changed = git_ok(case.tmp, "diff-tree", "--no-commit-id", "--name-only", "-r", case.shas["LL"], "prd-ids")
    assert changed.stdout.splitlines() == ["orders.ids"], str(changed)


@given(G0, GF, LO, LR(L7))
def test_claim_on_the_remote_writes_the_readme(case: Case):
    """@prd T-562.4"""
    r = run_case(case, "python CHANGE ids claim docs/prd/orders FR")
    ok_run(r, "FR-008\n")
    origin = case.tmp2 / "origin.git"
    names = tree_names(origin)
    assert sorted(names) == sorted(["README.md", "orders.ids"]), names
    assert readme_bytes(origin) == TEMPLATE.read_bytes()


@given(G0, GF, LO)
def test_seed_on_the_remote_writes_the_readme(case: Case):
    """@prd T-562.5"""
    r = run_case(case, "python CHANGE ids claim docs/prd/orders FR")
    ok_run(r, "FR-008\n")
    origin = case.tmp2 / "origin.git"
    assert git_ok(origin, "rev-list", "--count", "prd-ids").stdout.splitlines() == ["1"]
    assert readme_bytes(origin) == TEMPLATE.read_bytes()
    lines = ledger_lines(origin, "prd-ids", "orders.ids")
    assert lines and line_matches(case, lines[0], "FR-007 <today> seed"), lines
    assert line_matches(case, lines[-1], "FR-008 <today> claim"), lines


@given(G0, GF, LL(L7), _kit, _kit_template)
def test_claim_reads_the_template_beside_the_running_script(case: Case):
    """@prd T-562.6"""
    r = run_case(case, "python <tmp>/kit/prd_change.py ids claim docs/prd/orders FR")
    ok_run(r, "FR-008\n")
    assert readme_bytes(case.tmp) == (case.tmp / "kit" / "templates" / "ledger-readme.md").read_bytes()


@given(G0, GF, LL(L7, files={"orders.ids": L7, "README.md": OLD}, label_text="LL+README(old)"), _kit)
def test_claim_with_no_template_leaves_the_readme(case: Case):
    """@prd T-562.7"""
    r = run_case(case, "python <tmp>/kit/prd_change.py ids claim docs/prd/orders FR")
    ok_run(r, "FR-008\n")
    assert ledger_lines(case.tmp, "prd-ids", "README.md") == OLD
    assert_lines(case, ledger_lines(case.tmp, "prd-ids", "orders.ids"),
                 ["FR-007 2026-12-01 seed", "FR-008 <today> claim"])


@given(G0, GF, LL(L7, files={"orders.ids": L7, "README.md": LOOKALIKE}, label_text="LL+README(lookalike)"))
def test_claim_counts_no_line_of_the_readme(case: Case):
    """@prd T-562.8"""
    r = run_case(case, "python CHANGE ids claim docs/prd/orders FR")
    ok_run(r, "FR-008\n")
    lines = ledger_lines(case.tmp, "prd-ids", "orders.ids")
    assert lines and line_matches(case, lines[-1], "FR-008 <today> claim"), lines
