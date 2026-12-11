"""links: every git call bounded and kept from prompting (test-cases/links.yaml, FR-433)."""
import sys

from links_support import (  # noqa: F401  (ws is the fixture)
    KnownFailure, expect, git_binary, given, no_head_under, ws,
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


@given("LU", "LD", "LS", "LL", lambda w: (w.tmp / "nobin").mkdir())
def test_git_cannot_run(ws):
    """@prd T-433.4"""
    r = ws.run("LINKS check DASH", ws.down, env={"PATH": "<tmp>/nobin"})
    expect(ws, r, exit=2, stdout="", stderr_single_line_starts="prd_links: git cannot run: ")


# The case's symptom: "a stdout line contains `timed out after 0 s` or `timed out after -5 s`".
SYMPTOM_E145 = ("timed out after 0 s", "timed out after -5 s")


def _shows_e145(r):
    return [text for text in SYMPTOM_E145 if any(text in line for line in r.stdout.splitlines())]


@given("LU", "LD", "LS", "LL", "LG", _url_row)
def test_timeout_zero_or_below(ws):
    """@prd T-433.5"""
    for value in ("0", "-5"):
        r = ws.run("LINKS check DASH", ws.down,
                   env={"PATH": "<tmp>/slow:<the runner's PATH>", "PRD_LINKS_TIMEOUT": value}, timeout=120)
        shown = _shows_e145(r)
        if shown:
            raise KnownFailure(f"PRD_LINKS_TIMEOUT={value}: a stdout line contains `{shown[0]}`")
        expect(ws, r, exit=3, stdout=TIMED_OUT.format(n="60"))
        assert r.seconds >= 55, f"PRD_LINKS_TIMEOUT={value}: the run took {r.seconds:.1f} s"
    if seen:
        raise KnownFailure("; ".join(seen))


def _orphaning_git(w):
    """T-433.7's step in words: write <tmp>/slow/git, mode 755, a git whose clone hangs and leaves a helper, in a
    session of its own, holding the clone's stdout and stderr open for 180 seconds, so the kill of the git call's
    process group does not reach it. <PY> is the interpreter running the tests, <GIT> the runner's git."""
    path = w.tmp / "slow" / "git"
    w.write(path, [
        "#!/bin/sh",
        f"if [ \"$1\" = clone ]; then {sys.executable} -c 'import os, time; os.setsid(); time.sleep(180)' "
        "& sleep 300; fi",
        f'exec {git_binary()} "$@"',
    ])
    path.chmod(0o755)


@given("LU", "LD", "LS", "LL", _orphaning_git, _url_row)
def test_timeout_with_orphaned_pipes(ws):
    """@prd T-433.7"""
    # testing.md, Harness: Waits: the run is waited for up to 120 seconds to end, its process exited and its
    # stdout and stderr at end of file (ws.run's communicate waits for both); a wait that runs out fails the test.
    r = ws.run("LINKS check DASH", ws.down,
               env={"PATH": "<tmp>/slow:<the runner's PATH>", "PRD_LINKS_TIMEOUT": "2"}, timeout=120)
    expect(ws, r, exit=3, stdout=TIMED_OUT.format(n="2"))
    assert r.seconds < 20, f"the run took {r.seconds:.1f} s, not within 20 seconds"
