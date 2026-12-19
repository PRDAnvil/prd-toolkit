"""Answering a gate from the command line (features/gates.md FR-529 to FR-538; test-cases/gates.yaml)."""
import datetime
import json
import os
import re

from gates_support import DRY, case, entry_lines, git, given, one_json_line, replace_line, today_window, write  # noqa: F401

E001 = "error-class:E-001 The importer stops at row 1000"


def _refused(r, line: str) -> None:
    assert r.exit == 1, (r.out, r.err)
    assert r.stderr == (line + "\n").encode("utf-8")


@given("IC0")
def test_empty_reply(case):
    """@prd T-529.1"""
    r = case.run("python GATES answer PRD error-class:E-001 '--reply=   '")
    assert r.stdout == b""
    _refused(r, "refused: the reply is empty")


@given("IC0")
def test_gate_changed(case):
    """@prd T-529.2"""
    for text in ("python GATES answer PRD error-class:E-999 --reply yes",
                 "python GATES answer PRD error-class:E-001 --reply yes --question 'Another question'"):
        r = case.run(text)
        assert r.stdout == b"", text
        _refused(r, "refused: the gate changed; list again")


@given("IC0")
def test_flag_does_not_apply(case):
    """@prd T-529.3"""
    _refused(case.run("python GATES answer PRD error-class:E-001 --reply yes --result pass"),
             "refused: --result does not apply to error-class")
    _refused(case.run("python GATES answer PRD error-class:E-001 --reply yes --item FR-001"),
             "refused: --item does not apply to error-class")


@given("IC0")
def test_choice_refusals(case):
    """@prd T-529.4"""
    _refused(case.run("python GATES answer PRD error-class:E-001 --reply yes --choice approve"),
             "refused: error-class:E-001 offers confirm, correct, question, not approve")
    _refused(case.run("python GATES answer PRD error-class:E-001 --reply yes --choice correct"),
             "refused: --choice correct needs --class")
    _refused(case.run("python GATES answer PRD error-class:E-001 --reply yes --class 'spec gap'"),
             "refused: --class goes with --choice correct")


@given("IC0")
def test_refusal_writes_nothing(case):
    """@prd T-529.5"""
    errors = (case.PRD / "errors.md").read_bytes()
    head = case.head()
    r = case.run("python GATES answer PRD error-class:E-001 --reply yes --choice approve")
    assert r.exit == 1, r.err
    assert r.stdout == b""
    assert (case.PRD / "errors.md").read_bytes() == errors
    assert case.head() == head
    status = git(case.main, "status", "--porcelain")
    assert status.exit == 0 and status.stdout == b"", status.out
    assert not case.LOG.exists()


def _twice(c):
    for name in ("a", "b"):
        c.IC0(c.tmp / name)
        c.GV(c.tmp / name / "main" / "docs" / "prd" / "orders")


@given(_twice)
def test_approve_is_change_approve(case):
    """@prd T-530.1"""
    r1 = case.run("python GATES answer <tmp>/a/main/docs/prd/orders approval:main --reply 'Approved.'",
                  cwd=case.tmp / "a" / "main")
    r2 = case.run("python CHANGE approve <tmp>/b/main/docs/prd/orders --reply=Approved. "
                  "'--dry-run=dry run T-001.1, 0 open questions'", cwd=case.tmp / "b" / "main")
    assert r1.exit == r2.exit, (r1.exit, r1.err, r2.exit, r2.err)

    def less_last_word(text: str) -> list[str]:
        return [" ".join(line.split(" ")[:-1]) for line in text.splitlines()]

    assert less_last_word(r1.out) == less_last_word(r2.out), (r1.out, r2.out)


@given("IC0", lambda c: c.GV(c.PRD, None))
def test_approve_without_dry_run(case):
    """@prd T-530.2"""
    r = case.run("python GATES answer PRD approval:main --reply 'Approved.'")
    assert r.stdout == b""
    _refused(r, "refused: the verdict holds no dry-run record")
    assert not case.LOG.exists()


def _utc_iso(text) -> bool:
    """A time in UTC that Python's datetime.fromisoformat reads, with a `+00:00` or `Z` offset (T-531.1)."""
    if not isinstance(text, str) or not (text.endswith("+00:00") or text.endswith("Z")):
        return False
    try:
        parsed = datetime.datetime.fromisoformat(text)
    except ValueError:
        return False
    return parsed.utcoffset() == datetime.timedelta(0)


@given("IC0", "GV")
def test_send_back(case):
    """@prd T-531.1"""
    verdict = case.verdict()  # the verdict GV wrote
    head = case.head()
    r1 = case.run("python GATES answer PRD approval:main --choice changes --reply 'Split it in two.'",
                  cwd=case.main)
    assert r1.exit == 0, (r1.out, r1.err)
    assert r1.stdout == b"recorded changes for approval:main\n"
    r2 = case.run("python GATES list PRD", cwd=case.main)
    assert r2.exit == 0, (r2.out, r2.err)
    assert r2.out.splitlines() == [E001]
    got = json.loads((case.PRD / ".prd-review.json").read_text(encoding="utf-8"))
    assert isinstance(got, dict), got
    owner = got.get("owner")
    assert isinstance(owner, dict), got
    assert set(owner) == {"choice", "reply", "at"}, owner  # owner holds those three keys alone
    assert (owner["choice"], owner["reply"]) == ("changes", "Split it in two."), owner
    assert _utc_iso(owner["at"]), owner
    expected = dict(verdict, ready=False, blockers=["owner: Split it in two."],
                    owner={"choice": "changes", "reply": "Split it in two.", "at": owner["at"]})
    assert got == expected
    assert case.head() == head


def _stage(c):
    write(c.main / "staged.txt", "x\n")
    r = git(c.main, "add", "staged.txt")
    assert r.exit == 0, r.err


@given("IC0", _stage)
def test_confirm_commits_errors_md(case):
    """@prd T-532.1"""
    r = case.run("python GATES answer PRD error-class:E-001 --reply 'Yes, a code bug.'")
    assert r.exit == 0, r.err
    assert git(case.main, "log", "-1", "--format=%s").out == "docs(prd): confirm E-001\n"
    assert "Refs: E-001" in git(case.main, "log", "-1", "--format=%B").out.splitlines()
    shown = [line for line in git(case.main, "show", "--name-only", "--format=", "HEAD").out.splitlines() if line]
    assert shown == ["docs/prd/orders/errors.md"]
    entry = entry_lines(case.PRD / "errors.md", "E-001")
    assert any(line.startswith("Confirmed:") and "Yes, a code bug." in line for line in entry), entry
    assert git(case.main, "diff", "--cached", "--name-only").out.splitlines() == ["staged.txt"]


@given("IC0")
def test_correct_class(case):
    """@prd T-532.2"""
    r = case.run("python GATES answer PRD error-class:E-001 --choice correct --class 'spec gap' "
                 "--reply 'The PRD says nothing about it.'")
    assert r.exit == 0, r.err
    assert git(case.main, "log", "-1", "--format=%s").out == "docs(prd): confirm E-001\n"
    entry = entry_lines(case.PRD / "errors.md", "E-001")
    assert "Classification: spec gap" in entry, entry
    assert any(line.startswith("Confirmed:") for line in entry), entry


@given("IC0", "NR3")
def test_deploy_step_reply(case):
    """@prd T-533.1"""
    head = case.head()
    r1 = case.run("python GATES answer PRD deploy-step:20261111T090000Z-all:2 --reply 'deploy production'")
    assert r1.exit == 0, r1.err
    r2 = case.run("python GATES list PRD")
    assert r2.exit == 0, r2.err
    assert r2.out.splitlines() == [E001]
    assert case.head() == head
    last = json.loads(case.log_lines()[-1])
    assert (last["gate"], last["choice"], last["reply"], last["by"]) == (
        "deploy-step:20261111T090000Z-all:2", "confirm", "deploy production", "cli")


@given("IC0", "GB1")
def test_adoption_item(case):
    """@prd T-534.1"""
    r = case.run("python GATES answer PRD adoption:billing --item FR-008 --choice confirm --reply 'Right.'")
    assert r.exit == 0, r.err
    assert r.stdout == b"answered FR-008\n"
    answer = json.loads(case.answers_file.read_text(encoding="utf-8"))["answers"]["FR-008"]
    assert answer["decision"] == "confirm" and answer["reply"] == "Right.", answer
    assert not case.LOG.exists()


@given("IC0", "GB1")
def test_adoption_done(case):
    """@prd T-534.2"""
    r1 = case.run("python GATES answer PRD adoption:billing --choice done --reply Done")
    _refused(r1, "refused: 1 item(s) still open: FR-008")
    case.run("python GATES answer PRD adoption:billing --item FR-008 --choice confirm --reply Right.")
    r3 = case.run("python GATES answer PRD adoption:billing --choice done --reply Done")
    assert r3.exit == 0, r3.err
    assert r3.stdout == b"done billing\n"
    lines = case.log_lines()
    assert len(lines) == 1, lines
    one = json.loads(lines[0])
    assert (one["gate"], one["choice"], one["reply"], one["by"]) == ("adoption:billing", "done", "Done", "cli")
    assert json.loads(case.answers_file.read_text(encoding="utf-8")).get("done") is True


@given("IC0", "GB1")
def test_adoption_refusals(case):
    """@prd T-534.3"""
    before = case.answers_file.read_bytes()
    _refused(case.run("python GATES answer PRD adoption:billing --item FR-008 --reply x"),
             "refused: an adoption answer needs --item with --choice, or --choice done")
    _refused(case.run("python GATES answer PRD adoption:billing --item FR-008 --choice done --reply x"),
             "refused: --item does not apply to --choice done")
    _refused(case.run("python GATES answer PRD adoption:billing --item FR-999 --choice confirm --reply x"),
             "refused: unknown item 'FR-999'")
    _refused(case.run("python GATES answer PRD adoption:billing --item FR-008 --choice intended --reply x"),
             "refused: FR-008 cannot be answered intended; allowed: ask, bug, confirm, correct")
    assert case.answers_file.read_bytes() == before


def _commit_case(c):
    for args in (("add", "-A"), ("commit", "-q", "-m", "signoff-case")):
        r = git(c.main, *args)
        assert r.exit == 0, r.err


@given("IC0", "GS", _commit_case)
def test_signoff(case):
    """@prd T-535.1"""
    day0 = datetime.date.today()
    r = case.run("python GATES answer PRD signoff:T-001.9 --result pass --reply 'It refused the file.'")
    day1 = datetime.date.today()
    assert r.exit == 0, r.err
    rows = [f"| T-001.9 | Sample Owner | {d} | pass |" for d in today_window(day0, day1)]
    assert r.out in [row + "\n" for row in rows], r.out
    lines = (case.PRD / "testing.md").read_text(encoding="utf-8").splitlines()
    i = lines.index("## Sign-offs")
    sep = next(j for j in range(i + 1, len(lines)) if lines[j] == "|---|---|---|---|")
    assert lines[sep + 1] in rows, lines[sep + 1:]
    assert git(case.main, "log", "-1", "--format=%s").out == "docs(prd): sign off T-001.9\n"
    assert "Refs: FR-001" in git(case.main, "log", "-1", "--format=%B").out.splitlines()
    shown = [line for line in git(case.main, "show", "--name-only", "--format=", "HEAD").out.splitlines() if line]
    assert shown == ["docs/prd/orders/testing.md"]


@given("IC0", "GS")
def test_signoff_refusals(case):
    """@prd T-535.2"""
    _refused(case.run("python GATES answer PRD signoff:T-001.9 --reply x"),
             "refused: signoff needs --result pass|fail")
    _refused(case.run("python GATES answer PRD signoff:T-001.9 --reply x --result maybe"),
             "refused: --result must be pass or fail")
    _refused(case.run("python GATES answer PRD signoff:T-001.9 --reply x --result pass --choice fail"),
             "refused: --choice fail disagrees with --result pass")
    replace_line(case.PRD / "testing.md", "## Sign-offs", ["## Signatures"])
    _refused(case.run("python GATES answer PRD signoff:T-001.9 --reply x --result pass"),
             "refused: testing.md has no Sign-offs section")
    assert not case.LOG.exists()


def _blocking_hook(c):
    hook = c.main / "hooks" / "pre-commit"
    write(hook, "#!/bin/sh\necho blocked by hook >&2\nexit 1\n")
    os.chmod(hook, 0o755)
    r = git(c.main, "config", "core.hooksPath", str(c.main / "hooks"))
    assert r.exit == 0, r.err


@given("IC0", _blocking_hook)
def test_commit_fails(case):
    """@prd T-536.1"""
    errors = (case.PRD / "errors.md").read_bytes()
    head = case.head()
    r = case.run("python GATES answer PRD error-class:E-001 --reply 'Yes.'")
    assert r.exit == 1, (r.out, r.err)
    assert "git commit failed: blocked by hook" in r.err.splitlines(), r.err
    assert (case.PRD / "errors.md").read_bytes() != errors
    status = git(case.main, "status", "--porcelain").out.splitlines()
    assert sorted(status) == sorted([" M docs/prd/orders/errors.md", "?? hooks/"]), status
    assert case.head() == head
    assert not case.LOG.exists()


@given("IC0", "GV")
def test_answer_prints(case):
    """@prd T-537.1"""
    r = case.run("python GATES answer PRD approval:main --choice changes --reply 'Split it.'")
    assert r.exit == 0, r.err
    assert r.stdout == b"recorded changes for approval:main\n"
    assert r.stderr == b""


@given("IC0", "GV")
def test_answer_json(case):
    """@prd T-537.2"""
    r = case.run("python GATES answer PRD approval:main --choice changes --reply 'Split it.' --json")
    assert r.exit == 0, r.err
    assert one_json_line(r.stdout) == {"interface": 1, "kind": "gates.answer", "gate": "approval:main",
                                       "result": {"stdout": ["recorded changes for approval:main"], "exit": 0}}


@given("IC0")
def test_answer_log(case):
    """@prd T-538.1"""
    r = case.run("python GATES answer PRD error-class:E-001 --reply ' Yes, verbatim. '")
    assert r.exit == 0, r.err
    lines = case.log_lines()
    assert len(lines) == 1, lines
    line = json.loads(lines[0])
    assert list(line) == ["at", "prd", "worktree", "gate", "choice", "reply", "by"], line
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z", line["at"]), line
    assert (line["prd"], line["worktree"], line["gate"], line["choice"], line["reply"], line["by"]) == (
        "orders", case.MAIN, "error-class:E-001", "confirm", " Yes, verbatim. ", "cli")
