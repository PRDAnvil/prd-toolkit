"""links: every git call bounded and kept from prompting (test-cases/links.yaml, FR-433)."""
import os
import signal
import subprocess
import sys
import time

import pytest

from links_support import (  # noqa: F401  (ws is the fixture)
    KnownFailure, Result, expect, git_binary, given, links_env, no_head_under, runner_path, ws,
)

URL_ROW = "| orders | `file://<tmp>/up#docs/prd/orders` |  |  | verified |"
TIMED_OUT = ("upstream orders: unreachable (`file://<tmp>/up#docs/prd/orders` is unreachable: "
             "git clone timed out after {n} s)\n")


def _logging_git(w):
    path = w.tmp / "bin" / "git"
    w.write(path, [
        "#!/bin/sh",
        'echo "$1 prompt=$GIT_TERMINAL_PROMPT locks=$GIT_OPTIONAL_LOCKS ssh=$GIT_SSH_COMMAND" >> "$GIT_LOG"',
        f'exec {git_binary()} "$@"',
    ])
    path.chmod(0o755)


def _url_row(w):
    w.set_line(w.dash / "links.md", 7, w.sub(URL_ROW))


@given("LU", "LD", "LS", "LL", "LY", _logging_git)
def test_git_environment(ws):
    """@prd T-433.1"""
    r1 = ws.run("LINKS check DASH", ws.down,
                env={"PATH": "<tmp>/bin:<the runner's PATH>", "GIT_LOG": "<tmp>/git1.log"})
    expect(ws, r1, exit=0, stdout="upstream orders table:orders: same\n")
    r2 = ws.run("LINKS check DASH", ws.down,
                env={"PATH": "<tmp>/bin:<the runner's PATH>", "GIT_LOG": "<tmp>/git2.log",
                     "GIT_SSH_COMMAND": "ssh -v"})
    expect(ws, r2, exit=0, stdout="upstream orders table:orders: same\n")
    for name, tail in (("git1.log", " prompt=0 locks=0 ssh=ssh -o BatchMode=yes"),
                       ("git2.log", " prompt=0 locks=0 ssh=ssh -v")):
        log = ws.tmp / name
        assert log.is_file(), f"{log} was not written"
        lines = log.read_text(encoding="utf-8").splitlines()
        assert lines, f"{log} is empty"
        bad = [line for line in lines if not line.endswith(tail)]
        assert not bad, f"{name} lines not ending {tail!r}: {bad!r}"


@given("LU", "LD", "LS", "LL", "LG", _url_row)
def test_timeout_kills_the_call(ws):
    """@prd T-433.2"""
    r = ws.run("LINKS check DASH", ws.down,
               env={"PATH": "<tmp>/slow:<the runner's PATH>", "PRD_LINKS_TIMEOUT": "2"}, timeout=60)
    expect(ws, r, exit=3, stdout=TIMED_OUT.format(n="2"))
    assert r.seconds < 20, f"the run took {r.seconds:.1f} s"
    assert no_head_under(ws.cache), f"a folder under {ws.cache} holds a file named HEAD"


@given("LU", "LD", "LS", "LL", "LG", _url_row)
def test_timeout_not_a_number(ws):
    """@prd T-433.3"""
    r = ws.run("LINKS check DASH", ws.down,
               env={"PATH": "<tmp>/slow:<the runner's PATH>", "PRD_LINKS_TIMEOUT": "soon"}, timeout=120)
    expect(ws, r, exit=3, stdout=TIMED_OUT.format(n="60"))
    assert r.seconds >= 55, f"the run took {r.seconds:.1f} s"


@given("LU", "LD", "LS", "LL", lambda w: (w.tmp / "nobin").mkdir())
def test_git_cannot_run(ws):
    """@prd T-433.4"""
    r = ws.run("LINKS check DASH", ws.down, env={"PATH": "<tmp>/nobin"})
    expect(ws, r, exit=2, stdout="", stderr_single_line_starts="prd_links: git cannot run: ")


# The case's symptom: "a stdout line contains `timed out after 0 s` or `timed out after -5 s`".
SYMPTOM_E145 = ("timed out after 0 s", "timed out after -5 s")


def _shows_e145(r):
    return [text for text in SYMPTOM_E145 if any(text in line for line in r.stdout.splitlines())]


@pytest.mark.xfail(strict=True, raises=KnownFailure, reason="E-145")
@given("LU", "LD", "LS", "LL", "LG", _url_row)
def test_timeout_zero_or_below(ws):
    """@prd T-433.5 known-failing E-145"""
    seen = []
    for value in ("0", "-5"):
        r = ws.run("LINKS check DASH", ws.down,
                   env={"PATH": "<tmp>/slow:<the runner's PATH>", "PRD_LINKS_TIMEOUT": value}, timeout=120)
        shown = _shows_e145(r)
        if shown:
            seen.append(f"PRD_LINKS_TIMEOUT={value}: a stdout line contains `{shown[0]}`")
            continue
        expect(ws, r, exit=3, stdout=TIMED_OUT.format(n="60"))
        assert r.seconds >= 55, f"PRD_LINKS_TIMEOUT={value}: the run took {r.seconds:.1f} s"
    if seen:
        raise KnownFailure("; ".join(seen))


def _orphaning_git(w):
    """T-433.6's step in words: a git whose clone hangs and leaves a helper, in a session of its own, holding the
    clone's stdout and stderr open for 180 seconds."""
    path = w.tmp / "slow" / "git"
    w.write(path, [
        "#!/bin/sh",
        f"if [ \"$1\" = clone ]; then {sys.executable} -c 'import os, time; os.setsid(); time.sleep(180)' "
        "& sleep 300; fi",
        f'exec {git_binary()} "$@"',
    ])
    path.chmod(0o755)


def _run_bounded(ws, command, cwd, env, wait):
    """Run `command` and wait up to `wait` seconds for it to end: its process exited and its stdout and stderr at
    end of file (testing.md, Harness: Waits). Returns (Result, None), or (None, seconds waited) when the wait ran
    out; then the run's process group is killed and the pipes are closed without waiting for their end of file."""
    extra = {k: ws.sub(v).replace("<the runner's PATH>", runner_path()) for k, v in env.items()}
    start = time.monotonic()
    proc = subprocess.Popen(ws.argv(command), cwd=cwd, env=links_env(ws.tmp, extra),
                            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            start_new_session=True)
    try:
        out, err = proc.communicate(timeout=wait)
    except subprocess.TimeoutExpired:
        waited = time.monotonic() - start
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            pass
        for pipe in (proc.stdout, proc.stderr):
            pipe.close()
        return None, waited
    return Result(proc.returncode, out, err, time.monotonic() - start), None


@pytest.mark.xfail(strict=True, raises=KnownFailure, reason="E-146")
@given("LU", "LD", "LS", "LL", _orphaning_git, _url_row)
def test_timeout_with_orphaned_pipes(ws):
    """@prd T-433.6 known-failing E-146"""
    r, waited = _run_bounded(ws, "LINKS check DASH", ws.down,
                             {"PATH": "<tmp>/slow:<the runner's PATH>", "PRD_LINKS_TIMEOUT": "2"}, wait=120)
    if r is None:  # the case's symptom: "the run does not end within 120 seconds"
        raise KnownFailure(f"'LINKS check DASH' did not end within 120 s (waited {waited:.1f} s)")
    expect(ws, r, exit=3, stdout=TIMED_OUT.format(n="2"))
    assert r.seconds < 20, f"the run took {r.seconds:.1f} s"
