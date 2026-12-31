#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml>=6.0", "sqlglot>=25", "openapi-spec-validator>=0.7"]
# ///
"""The books of a build in a stack: tools, behind, cases, record, digest, ready, and a run of its tests at one level: test. Exit 0 done, 1 a tool that is missing, old or unknown, a build that may not start, or a refusal, 2 usage, no prd.md, no stacks/ folder, an unknown stack, a --commit that is no SHA, from ready an area the stack does not build or, from test, a level the stack has no simple command for; test exits with the code of the command that failed, 127 when one cannot start."""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from prdlint import deps  # noqa: E402

for _module, _package in (("yaml", "pyyaml"), ("sqlglot", "sqlglot"), ("openapi_spec_validator", "openapi-spec-validator")):
    deps.require(_module, _package)

from prdlint import model, projectrun, stacks  # noqa: E402

COMMIT = re.compile(r"[0-9a-f]{7,40}")  # AC-592.7: 7 to 40 characters, each a digit or a letter of a to f


def _parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="prd_stacks.py", allow_abbrev=False,
                                description="Keep the books of a build in a stack of a PRD.")
    sub = p.add_subparsers(dest="cmd", metavar="{tools,behind,cases,record,digest,ready,test}", required=True)

    def cmd(name: str, text: str) -> argparse.ArgumentParser:
        c = sub.add_parser(name, allow_abbrev=False, help=text, description=text)
        c.add_argument("prd_dir", help="the PRD folder, one that has a stacks/ folder")
        c.add_argument("stack", help="a stack the PRD configures")
        return c

    cmd("tools", "print a line for each tool of the stack's Tools line that is missing:, old: or unknown: (its version cannot be read)")
    c = cmd("behind", "print <ID> <area> <state> for each requirement the stack has still to build")
    c.add_argument("--area", metavar="AREA", help="the requirements of that area alone, an area the stack builds")
    cmd("cases", "print the T-id of each test case in force for the stack")
    c = cmd("record", "write a Built row into the stack's file for each ID")
    c.add_argument("--status", choices=stacks.RECORDED, required=True, help="the Status cell of the rows it writes")
    c.add_argument("--commit", metavar="SHA", required=True,
                   help="the Commit cell of the rows it writes, 7 to 40 hexadecimal digits")
    c.add_argument("ids", nargs="+", metavar="ID", help="one or more UJ, FR or NFR IDs")
    c = cmd("digest", "print a requirement's digest in the stack")
    c.add_argument("id", metavar="ID", help="one UJ, FR or NFR ID")
    c = cmd("ready", "print a refused: line for each reason why a build of an area in the stack may not start")
    c.add_argument("--area", metavar="AREA", required=True, help="the area the build is to start in, one the stack builds")
    c = cmd("test", "run the stack's Build command, then its Harness command for a level; nothing while it has built nothing")
    c.add_argument("level", help="a level the stack has a Harness command for")
    return p


def _refuse(message: str, code: int) -> int:
    """One refusal line on stderr; the exit code it ends the run with."""
    print(f"prd_stacks: {message}", file=sys.stderr)
    return code


def _tools(prd: model.Prd, args: argparse.Namespace) -> int:
    problems = stacks.tool_problems(prd, args.stack, model.repo_root(Path(prd.root)))  # AC-589.1
    sys.stdout.write("".join(f"{line}\n" for line in problems))
    return 1 if problems else 0


def _behind(prd: model.Prd, args: argparse.Namespace) -> int:
    if args.area is not None and not stacks.builds(prd, args.stack, args.area):  # AC-590.5
        return _refuse(f"stack {args.stack} does not build the area {args.area}", 1)
    rows = stacks.to_build(prd, args.stack, args.area)  # AC-590.4
    sys.stdout.write("".join(f"{ident} {area} {state}\n" for ident, area, state in rows))
    return 0


def _cases(prd: model.Prd, args: argparse.Namespace) -> int:
    sys.stdout.write("".join(f"{tid}\n" for tid in stacks.in_force(prd, args.stack)))  # AC-591.3
    return 0


def _record(prd: model.Prd, args: argparse.Namespace) -> int:
    if not COMMIT.fullmatch(args.commit):  # AC-592.7
        return _refuse(f"--commit '{args.commit}' must be 7 to 40 hexadecimal digits", 2)
    refusals = stacks.record(Path(prd.root), prd, args.stack, args.status, args.commit, args.ids)  # AC-592.6
    if refusals:
        for refusal in refusals:
            _refuse(refusal, 1)
        return 1
    done = [f"recorded {ident} {args.status} {stacks.digest(prd, ident, args.stack)}\n"
            for ident in dict.fromkeys(args.ids)]
    sys.stdout.write("".join(done))
    return 0


def _digest(prd: model.Prd, args: argparse.Namespace) -> int:
    try:
        print(stacks.digest(prd, args.id, args.stack))  # AC-593.1
    except KeyError:
        return _refuse(f"{args.id} is not a requirement of this PRD", 1)  # AC-593.2
    return 0


def _ready(prd: model.Prd, args: argparse.Namespace) -> int:
    if not stacks.builds(prd, args.stack, args.area):  # AC-598.4
        return _refuse(f"stack {args.stack} does not build the area {args.area}", 2)
    reasons = stacks.not_ready(prd, args.stack, args.area)  # AC-598.3
    sys.stdout.write("".join(f"refused: {reason}\n" for reason in reasons))
    return 1 if reasons else 0


def _test(prd: model.Prd, args: argparse.Namespace) -> int:
    harness = stacks.commands(prd, args.stack).get(args.level)
    if harness is None:  # AC-599.7
        return _refuse(f"stack {args.stack} has no Harness command for the level {args.level}", 2)
    if stacks.simple_command(f"`{harness}`") is None:  # AC-599.8
        return _refuse(f"the Harness command of the level {args.level} is not one simple command: {harness}", 2)
    if not stacks.has_built(prd, args.stack):  # AC-599.1
        print(f"{args.stack} has built nothing yet; no test to run")
        return 0
    build = stacks.load(prd)[0][args.stack].build
    root = model.repo_root(Path(prd.root))
    for command in (build, harness) if build is not None else (harness,):  # AC-599.2
        print(f"$ {command}", flush=True)  # AC-599.4: ahead of what the command itself prints
        code = projectrun.run(stacks.simple_command(f"`{command}`"), root)
        if code is None:  # AC-599.6
            return _refuse(f"cannot start {command}", 127)
        if code != 0:  # AC-599.5
            return code
    return 0


COMMANDS = {"tools": _tools, "behind": _behind, "cases": _cases, "record": _record, "digest": _digest,
            "ready": _ready, "test": _test}


def main(argv: list[str]) -> int:
    try:
        args = _parser().parse_args(argv)  # AC-588.1
    except SystemExit as e:
        return 0 if e.code in (0, None) else 2
    folder = Path(args.prd_dir).resolve()
    try:
        prd = model.load(folder)
    except model.NotAPrd:
        return _refuse(f"{folder}: no prd.md", 2)  # AC-588.2
    if not stacks.has_folder(prd):
        return _refuse(f"{folder}: no stacks/ folder", 2)  # AC-588.3
    if args.stack not in stacks.configured(prd):
        return _refuse(f"stack '{args.stack}' is not a stack of this PRD", 2)  # AC-588.4
    return COMMANDS[args.cmd](prd, args)


if __name__ == "__main__":
    for _stream in (sys.stdout, sys.stderr):  # an area's name may hold text outside ASCII; never crash in a C locale
        _stream.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
