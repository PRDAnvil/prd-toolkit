"""Finding and running a project's own programs (FR-589, FR-599): in the environment the command runs in, less what the
toolkit's own Python environment adds to it, so that a program only the toolkit holds is not taken for the project's."""
import os
import shutil
import signal
import subprocess
import sys
from pathlib import Path

LIMIT = 10  # seconds a program may run (AC-589.4)
_REAP = 5  # seconds to wait for a killed program to be gone


def environment() -> dict[str, str]:
    """The project's environment: os.environ, less each PATH entry that names the `bin` directory of the toolkit's own
    Python environment and less a VIRTUAL_ENV that names that environment; os.environ as it is when the interpreter
    runs in no virtual environment. Paths are compared with their symbolic links followed."""
    env = dict(os.environ)
    if sys.prefix == sys.base_prefix:
        return env
    own = os.path.realpath(sys.prefix)
    own_bin = os.path.realpath(os.path.join(sys.prefix, "bin"))
    if "PATH" in env:
        env["PATH"] = os.pathsep.join(p for p in env["PATH"].split(os.pathsep) if os.path.realpath(p) != own_bin)
    if env.get("VIRTUAL_ENV") and os.path.realpath(env["VIRTUAL_ENV"]) == own:
        del env["VIRTUAL_ENV"]
    return env


def find(program: str, env: dict[str, str]) -> str | None:
    """The file `shutil.which` finds for a program on the PATH of `env`; None when it is not there."""
    return shutil.which(program, path=env.get("PATH"))


def output(words: list[str], cwd: Path, env: dict[str, str]) -> tuple[bytes, bytes] | None:
    """The standard output and standard error of a command, run with no shell and an empty standard input; None when
    it cannot start, exits other than 0, or does not end, its output closed, within LIMIT seconds. It then goes with
    every process of its process group."""
    found = find(words[0], env)
    if found is None:
        return None
    file = os.path.abspath(found)  # found from this process's directory, and run from `cwd`
    argv = [file if os.path.dirname(words[0]) else words[0], *words[1:]]
    try:
        proc = subprocess.Popen(argv, executable=file, cwd=cwd, env=env, stdin=subprocess.DEVNULL,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True)
    except (OSError, ValueError):  # ValueError: a word no program can be given, such as one with a NUL
        return None
    try:
        out, err = proc.communicate(timeout=LIMIT)
    except subprocess.TimeoutExpired:
        _end(proc)
        return None
    except BaseException:
        _end(proc)
        raise
    return (out, err) if proc.returncode == 0 else None


def run(words: list[str], repo_root: Path) -> int | None:
    """The exit code of a command run with no shell from the repository root, in the project's environment and with
    this process's own standard input, output and error; 128 plus the signal's number when a signal ended it, None
    when it cannot start (AC-599.9). A program written with a `/` is looked for from the repository root."""
    env = environment()
    root = os.path.abspath(repo_root)
    found = find(os.path.join(root, words[0]) if os.path.dirname(words[0]) else words[0], env)
    if found is None:
        return None
    try:
        code = subprocess.call(words, executable=os.path.abspath(found), cwd=root, env=env)
    except (OSError, ValueError):  # ValueError: a word no program can be given, such as one with a NUL
        return None
    return 128 - code if code < 0 else code


def _end(proc: subprocess.Popen) -> None:
    """Kill a command and its process group, then close its pipes unread: a process that left the group may hold them
    open for as long as it likes."""
    try:
        os.killpg(proc.pid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError):
        pass
    proc.kill()  # a no-op once reaped
    try:
        proc.wait(timeout=_REAP)
    except subprocess.TimeoutExpired:
        pass
    for pipe in (proc.stdout, proc.stderr):
        pipe.close()
