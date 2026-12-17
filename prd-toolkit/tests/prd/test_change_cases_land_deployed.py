"""The change cases of FR-515's Deployed rows (test-cases/change.yaml, AC-515.9): `prd change land` writes the
landed version into the `## Deployed` rows of operations.md that name the branch's own change number."""
from __future__ import annotations

from change_support import (
    F2, FB, G0, GC, GF, append, case, exit_is, given, git_in_tmp, git_out, named, run_case, status_clean,
    stderr_is, stdout_is,
)

_ = case  # the `case` fixture, used by name

_DEPLOYED_LINES = (
    "",
    "## Deployed",
    "",
    "| Environment | PRD version | Commit | Date | Run |",
    "|---|---|---|---|---|",
    "| staging | CH-001 | 1234567 | 2026-12-01 | 20261201T090000Z-staging |",
    "| production | CH-002 | 1234567 | 2026-11-02 | 20261102T103000Z-production |",
)
_ON_FEAT_IDS = git_in_tmp("on feat/ids", ["switch", "-q", "feat/ids"])
_APPEND_DEPLOYED = append("operations.md", *_DEPLOYED_LINES, name="append the Deployed table to operations.md")


@named("on feat/ids: append the Deployed table to operations.md; then GC")
def _DEPLOYED(c) -> None:
    _ON_FEAT_IDS(c)
    _APPEND_DEPLOYED(c)
    GC(c)


@given(G0, GF, F2, FB, _DEPLOYED)
def test_land_writes_the_own_change_version_into_its_deployed_rows(case):
    """@prd T-515.13"""
    c = case
    ops = c.path("operations.md")
    before = ops.read_bytes().decode("utf-8").splitlines()

    r = run_case(c, "python CHANGE land docs/prd/orders")

    exit_is(r, 0)
    stderr_is(r, "")
    stdout_is(r, "landed CH-001 as 1.1.0\n")

    after = ops.read_bytes().decode("utf-8").splitlines()
    assert after[-2:] == [
        "| staging | 1.1.0 | 1234567 | 2026-12-01 | 20261201T090000Z-staging |",
        "| production | CH-002 | 1234567 | 2026-11-02 | 20261102T103000Z-production |",
    ], f"operations.md ends {after[-2:]!r}"
    assert len(after) == len(before) and after[:-2] == before[:-2], \
        f"operations.md's other lines changed\nbefore {before!r}\nafter {after!r}"

    shown = git_out(c, "show", "--name-only", "--format=", "HEAD")
    assert shown.exit == 0, str(shown)
    paths = [line for line in shown.stdout.splitlines() if line]
    assert sorted(paths) == ["docs/prd/orders/operations.md", "docs/prd/orders/prd.md"], \
        f"HEAD's paths {paths!r}"
    status_clean(c)
