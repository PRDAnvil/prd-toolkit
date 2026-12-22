"""Characterization tests: a deploy run judged by the runbook it ran, and a by-hand record that resolves no entry.

Cases T-347.8 and T-351.10 to T-351.14 of docs/prd/prd-toolkit/test-cases/errors.yaml (AC-347.6, AC-351.5,
AC-351.6), on the terms of the errors cases paragraph of testing.md (Setup steps) and the errors.yaml header.
"""
from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Callable

from errors_support import (  # noqa: F401  (scratch is a fixture)
    SetupError,
    commit,
    errors_md,
    expect,
    given,
    orders,
    replace_line,
    replace_numbered,
    rev,
    run,
    scratch,
    snapshot,
    steps,
)

# Values a "take what `<command>` prints as <X>" step makes, by the scratch repository's root.
TAKEN: dict[Path, dict[str, str]] = {}

CHECK = "python ERROR check docs/prd/orders start..HEAD"


def take(name: str, revision: str) -> Callable[[Path], None]:
    """"take what `git rev-parse <revision>` prints as <name>"."""
    def step(tmp: Path) -> None:
        TAKEN.setdefault(tmp, {})[name] = rev(tmp, revision)
    return step


def runbook_digest(tmp: Path) -> str:
    """The runbook digest AC-401.3 (and AC-351.5) defines, of operations.md and then testing.md of ORDERS."""
    data = b""
    for name in ("operations.md", "testing.md"):
        path = orders(tmp) / name
        body = path.read_bytes() if path.is_file() else b""
        data += name.encode("utf-8") + b"\0" + str(len(body)).encode("ascii") + b"\0" + body
    return hashlib.sha256(data).hexdigest()


def take_digest(name: str) -> Callable[[Path], None]:
    """"take as <name> the runbook digest AC-401.3 defines, of operations.md and then testing.md as they stand now"."""
    def step(tmp: Path) -> None:
        TAKEN.setdefault(tmp, {})[name] = runbook_digest(tmp)
    return step


def write_log(name: str, lines: list[str]) -> Callable[[Path], None]:
    """Write <tmp>/.git/prd-toolkit/deploys/<name> with these lines, each taken name written as its value."""
    def step(tmp: Path) -> None:
        values = TAKEN.get(tmp, {})
        out = []
        for line in lines:
            for key, value in values.items():
                line = line.replace(f"<{key}>", value)
            if "<S>" in line or "<M>" in line or "<D>" in line:
                raise SetupError(f"a name in {line!r} was never taken")
            out.append(line)
        path = tmp / ".git" / "prd-toolkit" / "deploys" / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes("".join(line + "\n" for line in out).encode("utf-8"))
    return step


def resolve_with(run_id: str) -> Callable[[Path], None]:
    """"in errors.md line 8, `Resolution: -`, becomes `Resolution: -, PRD 1.0.0, run <run id>`; commit `resolve`"."""
    return steps(
        replace_numbered("errors.md", 8, "Resolution: -", f"Resolution: -, PRD 1.0.0, run {run_id}"),
        commit("resolve"),
    )


def becomes_lines(spec: str, old: str, new: list[str]) -> Callable[[Path], None]:
    """The one line equal to `old` becomes the lines `new`."""
    return replace_line(spec, old, "\n".join(new))


APPROVE = "2. Approve production (actor: human) (env: production)"
DEPLOY = "3. Deploy to production (actor: agent) (env: production)"

ADD_A_STAGING_STEP = steps(
    becomes_lines("operations.md", APPROVE, [
        "2. Check staging (actor: agent) (env: staging)",
        "   Run: `./deploy.sh staging --check`",
        "   Check: `./deploy.sh staging --status` prints `ok`",
        "3. Approve production (actor: human) (env: production)",
    ]),
    replace_line("operations.md", DEPLOY, "4. Deploy to production (actor: agent) (env: production)"),
    commit("add a staging step"),
)

HAND_HEADER = ('{"kind": "header", "by": "hand", "run": "20261111T100000Z-staging", "head": "<S>", "commit": "<S>", '
               '"prd": "docs/prd/orders", "version": "1.0.0", "until": "staging", "started": "2026-11-11T10:00:00Z"}')
HAND_RECORD = ('{"kind": "hand", "env": "staging", "commit": "<S>", "reply": "promoted by hand", '
               '"at": "2026-11-11T10:00:00Z"}')
STAGING_STEP_1 = '{"kind": "step", "step": 1, "env": "staging", "actor": "agent", "result": "pass"}'


@given("X0", "XVA", "NR3", "XK", take("S", "start"),
       write_log("20261111T100000Z-staging.jsonl", [HAND_HEADER, HAND_RECORD]))
def test_resolve_refuses_a_by_hand_record(scratch):
    """@prd T-347.8"""
    tmp = scratch
    before = snapshot(errors_md(tmp))
    r1 = run(tmp, "python ERROR resolve docs/prd/orders E-001 --run 20261111T100000Z-staging --version 1.0.0")
    expect(r1, 1, stdout="",
           stderr="refused: run 20261111T100000Z-staging is a by-hand record, which resolves no entry\n")
    assert snapshot(errors_md(tmp)) == before, "errors.md changed after run_1"
    r2 = run(tmp, "python ERROR resolve docs/prd/orders E-001 --run 20261111T090000Z-all --version 1.0.0")
    expect(r2, 0, stdout="E-001 resolved environment\n", stderr="")
    lines = errors_md(tmp).read_text(encoding="utf-8").splitlines()
    assert len(lines) >= 8, lines
    assert lines[7] == "Resolution: -, PRD 1.0.0, run 20261111T090000Z-all", lines


@given("X0", "XVB", "NR1", "XK", take("S", "start"),
       write_log("20261111T090000Z-staging.jsonl", [
           '{"kind": "header", "run": "20261111T090000Z-staging", "head": "<S>", "prd": "docs/prd/orders", '
           '"version": "1.0.0", "until": "staging"}',
           STAGING_STEP_1,
       ]),
       resolve_with("20261111T090000Z-staging"),
       ADD_A_STAGING_STEP)
def test_check_judges_a_run_by_the_runbook_at_its_head(scratch):
    """@prd T-351.10"""
    expect(run(scratch, CHECK), 0, stdout="", stderr="")


@given("X0", "XVA",
       replace_numbered("errors.md", 4, "Detected: 2026-11-11, a deploy to production",
                        "Detected: 2026-11-10, deploy run 20261110T090000Z-all, step 3"),
       "XK", take("S", "start"),
       write_log("20261110T090000Z-all.jsonl", [
           '{"kind": "header", "run": "20261110T090000Z-all", "head": "<S>", "prd": "docs/prd/orders", '
           '"version": "1.0.0", "until": null}',
           STAGING_STEP_1,
           '{"kind": "step", "step": 3, "env": "production", "actor": "agent", "result": "fail"}',
       ]),
       steps(
           becomes_lines("operations.md", APPROVE, [
               "2. Check staging (actor: agent) (env: staging)",
               "   Run: `./deploy.sh staging --check`",
               "   Check: `./deploy.sh staging --status` prints `ok`",
               "3. Smoke staging (actor: agent) (env: staging)",
               "   Run: `./deploy.sh staging --smoke`",
               "   Check: `./deploy.sh staging --status` prints `ok`",
               "4. Approve production (actor: human) (env: production)",
           ]),
           replace_line("operations.md", DEPLOY, "5. Deploy to production (actor: agent) (env: production)"),
           commit("add two staging steps"),
       ),
       take("M", "HEAD"),
       write_log("20261112T090000Z-staging.jsonl", [
           '{"kind": "header", "run": "20261112T090000Z-staging", "head": "<M>", "prd": "docs/prd/orders", '
           '"version": "1.0.0", "until": "staging"}',
           STAGING_STEP_1,
           '{"kind": "step", "step": 2, "env": "staging", "actor": "agent", "result": "pass"}',
           '{"kind": "step", "step": 3, "env": "staging", "actor": "agent", "result": "pass"}',
       ]),
       resolve_with("20261112T090000Z-staging"))
def test_check_reads_the_failed_runs_step_from_its_own_runbook(scratch):
    """@prd T-351.11"""
    expect(run(scratch, CHECK), 1,
           stdout="errors.md: E-001: run 20261112T090000Z-staging did not finish production\n", stderr="")


@given("X0", "XVB", "NR1", "XK", take_digest("D"),
       write_log("20261111T090000Z-staging.jsonl", [
           '{"kind": "header", "run": "20261111T090000Z-staging", '
           '"head": "1111111111111111111111111111111111111111", "prd": "docs/prd/orders", "runbook": "<D>", '
           '"version": "1.0.0", "until": "staging"}',
           STAGING_STEP_1,
       ]),
       resolve_with("20261111T090000Z-staging"),
       ADD_A_STAGING_STEP)
def test_check_finds_the_runbook_by_its_digest(scratch):
    """@prd T-351.12"""
    expect(run(scratch, CHECK), 0, stdout="", stderr="")


@given("X0", "XVB", "NR1", "XK",
       write_log("20261111T090000Z-staging.jsonl", [
           '{"kind": "header", "run": "20261111T090000Z-staging", '
           '"head": "1111111111111111111111111111111111111111", "prd": "docs/prd/orders", '
           '"runbook": "0000000000000000000000000000000000000000000000000000000000000000", '
           '"version": "1.0.0", "until": "staging"}',
           STAGING_STEP_1,
       ]),
       resolve_with("20261111T090000Z-staging"))
def test_check_reports_a_runbook_no_commit_holds(scratch):
    """@prd T-351.13"""
    expect(run(scratch, CHECK), 1,
           stdout="errors.md: E-001: no commit in the history of HEAD holds the runbook run "
                  "20261111T090000Z-staging ran\n",
           stderr="")


@given("X0", "XVB", "NR1", "XK", take("S", "start"),
       write_log("20261111T100000Z-staging.jsonl", [HAND_HEADER, HAND_RECORD]),
       resolve_with("20261111T100000Z-staging"))
def test_check_reports_a_by_hand_record(scratch):
    """@prd T-351.14"""
    expect(run(scratch, CHECK), 1,
           stdout="errors.md: E-001: run 20261111T100000Z-staging is a by-hand record, which resolves no entry\n",
           stderr="")
