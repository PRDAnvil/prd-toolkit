#!/usr/bin/env python3
"""PreToolUse hook: confine the prd-tester agent to the PRD folder, the scratchpad and the test roots.

Reads the hook JSON on stdin. Exit 0 allows the call; exit 2 blocks it with one stderr line.
Acts only when agent_type is `prd-tester` or ends with `:prd-tester`; every other session exits 0
before any filesystem or git work. For the tester it never fails open: any error blocks.
Standard library only; it parses testing.md and the stack files itself and does not import prdlint.
"""
from __future__ import annotations

import json
import os
import re
import shlex
import subprocess
import sys
from pathlib import Path

READ_TOOLS = {"Read", "Glob", "Grep"}
WRITE_TOOLS = {"Write", "Edit", "NotebookEdit"}
KNOWN_TOOLS = READ_TOOLS | WRITE_TOOLS | {"Bash"}
SHELLS = {"cd", "env", "sh", "bash", "zsh", "eval", "exec"}
EXPANSIONS = ("$(", "`", "<(", ">(")
PY_COMPILE = ["uv", "run", "python", "-m", "py_compile"]

_FENCE = re.compile(r"^\s*(```|~~~)")
_HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*$")
_SLOT = re.compile(r"^- \*\*([^*]+?)\.\*\*")
_MARKER = re.compile(r"\[NEEDS CLARIFICATION:[^\]]*\]")
_BACKTICKED = re.compile(r"`([^`]+)`")
_ITEM_LIST = re.compile(r"\s*(`[^`]+`(?:\s*,\s*`[^`]+`)*)")
_OP_CHARS = set("();<>|&")
_TASK_OUTPUT = re.compile(r"^[A-Za-z0-9_-]+\.output$")
_SESSION_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]*$")
# A glob character the shell would expand (outside quotes, unescaped; `^` and `#` are zsh's) is lexed as its mask, so
# a check can tell `grep 'T-0*' tests` from `grep s* tests`; the other checks read the token with its glob characters back.
_GLOB_MASK = {"*": "\x01", "?": "\x02", "[": "\x03", "^": "\x04", "#": "\x05"}
_UNMASK = str.maketrans({v: k for k, v in _GLOB_MASK.items()})
# grep (0.8.4): the only options the tester may give it; `-R` and `--dereference-recursive` follow symbolic links.
GREP_FLAGS = set("rnlLciwxvoqsHhEF")
GREP_VALUE_FLAGS = set("efmABC")
GREP_GLOB_OPTS = ("--include=", "--exclude=")


class Block(Exception):
    """The call is not allowed; the message is the stderr line."""


# ---- testing.md (must agree with prdlint.model on the same input) ----

def _sections(text: str) -> list[tuple[str, list[str]]]:
    """(title, body lines) for each level-2 section; headings in code fences are ignored."""
    out: list[tuple[str, list[str]]] = []
    in_fence = False
    for line in text.split("\n"):
        if _FENCE.match(line):
            in_fence = not in_fence
            if out:
                out[-1][1].append(line)
            continue
        m = None if in_fence else _HEADING.match(line)
        if m and len(m.group(1)) <= 2:
            out.append((m.group(2) if len(m.group(1)) == 2 else "\0closer", []))
            continue
        if out:
            out[-1][1].append(line)
    return out


def _section(text: str, title: str) -> list[str] | None:
    for t, body in _sections(text):
        if t.strip().lower() == title:
            return body
    return None


def parse_test_roots(text: str) -> list[str] | None:
    """The backticked list after `Test roots:` in the Harness Layout bullet; None when absent."""
    body = _section(text, "harness")
    roots: list[str] | None = None
    in_fence = False
    for line in body or []:
        if _FENCE.match(line):
            in_fence = not in_fence
            continue
        m = _SLOT.match(line)
        if in_fence or not m or m.group(1) != "Layout" or "Test roots:" not in line:
            continue
        tail = _MARKER.sub("", line.split("Test roots:", 1)[1])
        lst = _ITEM_LIST.match(tail)
        roots = _BACKTICKED.findall(lst.group(1)) if lst else []
    return roots


def _cells(line: str) -> list[str]:
    s = line.strip()
    s = s[1:] if s.startswith("|") else s
    s = s[:-1] if s.endswith("|") and not s.endswith("\\|") else s
    cells, cur, in_code, i = [], [], False, 0
    while i < len(s):
        c = s[i]
        if c == "\\" and i + 1 < len(s) and s[i + 1] == "|":
            cur.append("|")
            i += 2
            continue
        if c == "`":
            in_code = not in_code
        if c == "|" and not in_code:
            cells.append("".join(cur).strip())
            cur = []
        else:
            cur.append(c)
        i += 1
    cells.append("".join(cur).strip())
    return cells


def _cell_word(cell: str) -> str:
    """A header or cell with the white space around it and its backticks removed, in lowercase (AC-353.1)."""
    return cell.strip().strip("`").strip().lower()


def parse_harness_levels(text: str) -> list[tuple[list[str], str]]:
    """(token list, argument form) for each backticked Harness command cell of the Levels table. The form is the
    level's One test argument cell when that is `name` or `path`, else `path`, as AC-353.1 reads the table."""
    body = _section(text, "levels") or []
    levels: list[tuple[list[str], str]] = []
    in_table, arg_col = False, -1
    for line in body:
        if not line.lstrip().startswith("|"):
            if in_table:
                break
            continue
        cells = _cells(line)
        if not in_table:
            # FR-335 (AC-335.7): the optional One test argument column, found by its header name
            arg_col = next((n for n, h in enumerate(cells) if _cell_word(h) == "one test argument"), -1)
        in_table = True
        if len(cells) < 2:
            continue
        m = _BACKTICKED.search(cells[1])
        if m:
            try:
                toks = shlex.split(m.group(1))
            except ValueError:
                continue
            if toks:
                form = _cell_word(cells[arg_col]) if 0 <= arg_col < len(cells) else ""
                levels.append((toks, "name" if form == "name" else "path"))
    return levels


def parse_harness_commands(text: str) -> list[list[str]]:
    """Token lists of the backticked Harness command cells of the Levels table."""
    return [toks for toks, _form in parse_harness_levels(text)]


def file_name(part: str) -> str:
    """A file's name (AC-353.2): the last part of its path without the last `.` and the text after it, when that `.`
    is not the part's first character."""
    dot = part.rfind(".")
    return part[:dot] if dot > 0 else part


# ---- roots ----

class Context:
    """Read roots are PRD + scratch + test roots + the vendored packs (outside degraded mode); write roots are scratch + test roots only, so the
    tester can never edit the PRD (and with it its own policy)."""

    def __init__(self, data: dict):
        cwd = data.get("cwd")
        if not isinstance(cwd, str) or not cwd:
            raise Block("prd-tester: hook input has no cwd")
        self.cwd = Path(cwd).resolve()
        self.top = self._toplevel()
        self.prd_roots: list[Path] = []
        self.test_roots: list[Path] = []
        self.harness: list[tuple[list[str], str]] = []  # (command words, its level's argument form)
        self.scratch: Path | None = None
        self.problems: list[str] = []
        self._load_prds()
        sp = data.get("scratchpad_dir")
        if isinstance(sp, str) and sp:
            p = (self.cwd / sp).resolve()
            if len(p.parts) > 1:
                self.scratch = p
        # Claude Code writes a background task's output in the `tasks` folder beside the scratchpad; a symlink is no tasks folder.
        tasks = self.scratch.parent / "tasks" if self.scratch else None
        self.tasks_dir: Path | None = tasks if tasks and tasks.is_dir() and not tasks.is_symlink() else None
        # The session's own `<session id>/tasks` folder holds background output too, with or without a scratchpad:
        # Claude Code may keep the scratchpad apart from it.
        sid = data.get("session_id")
        self.session_id: str | None = sid if isinstance(sid, str) and _SESSION_ID.match(sid) else None
        # The vendored packs are part of the PRD's harness; a symlinked `.prd-toolkit` or `packs` is no pack folder,
        # even one that points inside the repository.
        packs = self.top / ".prd-toolkit" / "packs"
        self.packs_root: Path | None = packs if packs.is_dir() and packs.resolve() == packs else None

    def _toplevel(self) -> Path:
        try:
            out = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=self.cwd, capture_output=True,
                                 text=True, encoding="utf-8", errors="replace", timeout=10, check=True).stdout.strip()
            return Path(out).resolve() if out else self.cwd
        except (OSError, subprocess.SubprocessError):
            return self.cwd

    def _load_prds(self) -> None:
        base = (self.top / "docs" / "prd").resolve()
        prds: list[Path] = []
        if base.is_dir():
            for d in sorted(base.iterdir()):
                r = d.resolve()
                # the exact name: a PRD.md folder is not a PRD, even where the filesystem ignores case
                if d.is_dir() and r.parent == base and any(p.name == "prd.md" and p.is_file() for p in r.iterdir()):
                    prds.append(r)
        if not prds:
            self.problems.append("no docs/prd/*/ folder")
            return
        self.prd_roots = prds
        stack_harness: list[tuple[list[str], str]] = []
        for r in prds:
            name = r.name
            try:
                text = (r / "testing.md").read_text(encoding="utf-8")
            except OSError:
                self.problems.append(f"{name}/testing.md is missing")
                continue
            except UnicodeDecodeError:
                self.problems.append(f"{name}/testing.md is not UTF-8")
                continue
            roots = parse_test_roots(text)
            if not roots:
                self.problems.append(f"{name}/testing.md has no `Test roots:` entries")
                continue
            valid = False
            for entry in roots:
                p = (self.top / entry).resolve()
                if p == self.top or not p.is_relative_to(self.top):
                    self.problems.append(f"{name}/testing.md test root {entry!r} is not inside the repo")
                elif any(p.is_relative_to(q) or q.is_relative_to(p) for q in prds):
                    self.problems.append(f"{name}/testing.md test root {entry!r} overlaps a PRD folder")
                else:
                    self.test_roots.append(p)
                    valid = True
            if valid:
                self.harness += parse_harness_levels(text)
                # FR-596: the Levels commands of each stack file, and nothing else of the file. A level's argument
                # form is testing.md's alone (AC-596.2), so a stack file's command takes `path`.
                stack_harness += [(toks, "path") for toks in self._stack_commands(r)]
        # After every testing.md command: a command testing.md also gives keeps the form testing.md gives it.
        self.harness += stack_harness

    @staticmethod
    def _stack_commands(prd: Path) -> list[list[str]]:
        """AC-596.1: the harness commands of each file directly in the PRD folder's `stacks` folder whose name ends
        in `.md`. A file that cannot be read, or is not UTF-8 text, gives none and is no problem (AC-596.3)."""
        commands: list[list[str]] = []
        # the exact name, as for prd.md: a Stacks folder is no stacks folder, even where the filesystem ignores case
        for folder in (p for p in prd.iterdir() if p.name == "stacks" and p.is_dir()):
            for f in sorted(folder.iterdir()):
                if not f.name.endswith(".md"):
                    continue
                try:
                    commands += parse_harness_commands(f.read_text(encoding="utf-8"))
                except (OSError, UnicodeDecodeError):
                    continue
        return commands

    @property
    def degraded(self) -> bool:
        """No PRD yields a valid test root: the tester may only read the PRD folders."""
        return not self.test_roots

    def read_roots(self) -> list[Path]:
        if self.degraded:
            return self.prd_roots
        return (self.prd_roots + ([self.scratch] if self.scratch else []) + self.test_roots
                + ([self.packs_root] if self.packs_root else []))

    def write_roots(self) -> list[Path]:
        if self.degraded:
            return []
        return ([self.scratch] if self.scratch else []) + self.test_roots

    def inside(self, raw: str, roots: list[Path], base: Path | None = None) -> bool:
        p = ((base or self.cwd) / raw).resolve()
        return any(p.is_relative_to(r) for r in roots)

    def can_read(self, raw: str) -> bool:
        return self.inside(raw, self.read_roots())

    def can_read_task_output(self, raw: str) -> bool:
        """Read (and only Read) of `<id>.output` directly in the tasks folder: a symlink or `..` that leaves
        the folder resolves to another parent and fails."""
        if self.degraded:
            return False
        p = (self.cwd / raw).resolve()
        if not _TASK_OUTPUT.match(p.name):
            return False
        if self.tasks_dir is not None and p.parent == self.tasks_dir:
            return True
        if self.session_id is None:
            return False
        # the folder `tasks` of this session's own folder, scratchpad or none, and no symlink to one
        named = Path(os.path.normpath(self.cwd / raw)).parent
        return (p.parent.name == "tasks" and p.parent.parent.name == self.session_id
                and named.name == "tasks" and not named.is_symlink())

    def can_write(self, raw: str, base: Path | None = None) -> bool:
        """`raw` resolved from `base` (default: cwd) is inside a write root."""
        return self.inside(raw, self.write_roots(), base)

    def names_test_file(self, word: str) -> bool:
        """AC-335.7: `word` does not start with `-`, holds no `/` and no `::`, and is the name (AC-353.2) of a file
        below a test root whose path, its symbolic links resolved, is a regular file in a test root."""
        if not word or word.startswith("-") or "/" in word or "::" in word:
            return False
        for root in self.test_roots:
            for folder, _dirs, files in os.walk(root):
                for f in files:
                    if file_name(f) != word:
                        continue
                    p = Path(folder, f).resolve()
                    if p.is_file() and any(p.is_relative_to(r) for r in self.test_roots):
                        return True
        return False

    def deny(self, verb: str, reason: str | None = None) -> Block:
        roots = self.read_roots() if verb == "read" else self.write_roots()
        msg = f"prd-tester may only {verb} under: {', '.join(str(r) for r in roots) or '(none)'}"
        if self.problems:
            msg += f" (testing.md is missing or has no Test roots: {'; '.join(self.problems)})"
        if reason:
            msg += f" (prd_tester_guard: {reason})"
        return Block(" ".join(msg.split("\n")))


# ---- tools ----

def check_path(ctx: Context, raw: object, verb: str) -> None:
    ok = ctx.can_read if verb == "read" else ctx.can_write
    if not isinstance(raw, str) or not raw or not ok(raw):
        raise ctx.deny(verb)


def has_glob(s: str) -> bool:
    return any(c in s for c in "*?[")


def check_bash(ctx: Context, cmd: object) -> None:
    if ctx.degraded:
        raise ctx.deny("run")
    if not isinstance(cmd, str) or not cmd.strip():
        raise ctx.deny("run", "no command to check")
    found = [(cmd.find(x), x) for x in EXPANSIONS if x in cmd]
    if found:
        raise ctx.deny("run", f"{min(found)[1]} is refused anywhere in a command")
    # Every line is split first, so a refusal knows whether the command holds more than one segment; a line that
    # cannot be split holds at least one, and its refusal still comes in its turn.
    lines: list[list[list[str]] | Block] = []
    for line in cmd.split("\n"):
        try:
            lines.append(_segments(ctx, line))
        except Block as e:
            lines.append(e)
    count = sum(1 if isinstance(segs, Block) else len(segs) for segs in lines)
    hint = "; run each command as its own call" if count > 1 else ""
    for segs in lines:
        if isinstance(segs, Block):
            raise segs
        for seg in segs:
            _check_segment(ctx, seg, hint)


def _mask_globs(line: str) -> str:
    """`line` with each glob character the shell would expand replaced by its mask; quotes and escapes are kept as
    they are, so the lexer splits the masked line exactly as the original one. The line holds no mask character."""
    out, quote, i = [], None, 0
    while i < len(line):
        c = line[i]
        if quote == "'":
            quote = None if c == "'" else quote
        elif c == "\\" and i + 1 < len(line):
            out.append(line[i:i + 2])
            i += 2
            continue
        elif quote == '"':
            quote = None if c == '"' else quote
        elif c in "'\"":
            quote = c
        elif c in _GLOB_MASK:
            c = _GLOB_MASK[c]
        out.append(c)
        i += 1
    return "".join(out)


class _Fd(str):
    """A token that is a redirection's file descriptor: unquoted digits written against `<` or `>`, as in 2>&1."""


def _raw_words(line: str, whitespace: str) -> list[tuple[int, int]]:
    """The (start, end) of each token the POSIX lexer gives for `line`, as written: a run of operator characters,
    or a word whose quotes and escapes are kept."""
    spans, i, n = [], 0, len(line)
    while i < n:
        if line[i] in whitespace:
            i += 1
            continue
        start = i
        if line[i] in _OP_CHARS:
            while i < n and line[i] in _OP_CHARS:
                i += 1
        else:
            quote = None
            while i < n:
                c = line[i]
                if quote == "'":
                    quote = None if c == "'" else quote
                elif c == "\\" and i + 1 < n:
                    i += 2
                    continue
                elif quote == '"':
                    quote = None if c == '"' else quote
                elif c in "'\"":
                    quote = c
                elif c in whitespace or c in _OP_CHARS:
                    break
                i += 1
        spans.append((start, i))
    return spans


def _segments(ctx: Context, line: str) -> list[list[str]]:
    """The line's command segments, each a token list in which an unquoted glob character is still masked, and a
    file descriptor written against its redirection operator is an `_Fd`."""
    if any(m in line for m in _GLOB_MASK.values()):
        raise ctx.deny("run", "a character U+0001 to U+0005")
    line = _mask_globs(line)
    try:
        lex = shlex.shlex(line, posix=True, punctuation_chars=True)
        lex.whitespace_split = True
        lex.commenters = ""
        toks = list(lex)
    except ValueError as e:
        raise ctx.deny("run", "unterminated quote" if "No closing quotation" in str(e) else None)
    spans = _raw_words(line, lex.whitespace)
    if len(spans) != len(toks):
        raise ctx.deny("run")
    toks = [
        _Fd(t) if re.fullmatch(r"[0-9]+", line[s:e]) and e < len(line) and line[e] in "<>" else t
        for t, (s, e) in zip(toks, spans)
    ]
    segs: list[list[str]] = [[]]
    for t in toks:
        if set(t) <= _OP_CHARS and t in ("&&", "||", ";", "|", "&", "|&", ";;"):
            segs.append([])
        else:
            segs[-1].append(t)
    return [s for s in segs if s]


def _check_segment(ctx: Context, masked: list[str], hint: str) -> None:
    """`hint` follows a not-an-allowed-command reason: `; run each command as its own call` when the command holds
    more than one segment, else empty."""
    toks = [t.translate(_UNMASK) for t in masked]
    args: list[str] = []
    margs: list[str] = []  # args as lexed, an unquoted glob character still masked
    i = 0
    while i < len(toks):
        t = toks[i]
        if set(t) <= _OP_CHARS:
            if t not in (">", ">>", "<", ">&", ">|"):
                raise ctx.deny("run", f"operator {t} is refused")
            if i + 1 >= len(toks):
                raise ctx.deny("run", f"{t} has no target")
            target = toks[i + 1]
            if "$" in target or "{" in target or "~" in target:
                # the shell expands the target before it writes, so the checked path is not the written one
                raise ctx.deny("run", f"{target} holds $, {{ or ~")
            if margs and isinstance(masked[i - 1], _Fd) and margs[-1] is masked[i - 1]:
                args.pop()  # a file descriptor written against the operator, as in 2>&1; `2026 >` keeps its argument
                margs.pop()
            if not (t == ">&" and (target.isdigit() or target == "-")) and target != "/dev/null":
                verb = "read" if t == "<" else "write"
                if has_glob(target):
                    raise ctx.deny(verb, f"{target} holds *, ? or [")
                if not (ctx.can_read(target) if t == "<" else ctx.can_write(target)):
                    raise ctx.deny(verb)
            i += 2
            continue
        if "$" in t or "{" in t or "~" in t:
            raise ctx.deny("run", f"{t} holds $, {{ or ~")
        args.append(t)
        margs.append(masked[i])
        i += 1
    if args and args[0] in SHELLS:
        raise ctx.deny("run", f"{args[0]} is not an allowed command{hint}")
    # AC-335.8: of the harness commands the segment starts with, the one with the most words decides, and no other
    started = [(h, form) for h, form in ctx.harness if args[: len(h)] == h]
    if started:
        h, form = max(started, key=lambda c: len(c[0]))
        denied = _check_harness_args(ctx, margs[len(h):], _harness_base(ctx, h), form == "name")
        if denied:
            raise Block(denied)
        return
    if args and args[0] == "grep":
        _check_grep(ctx, margs[1:])
        return
    if args[: len(PY_COMPILE)] == PY_COMPILE:
        paths, verb = _non_flags(args[len(PY_COMPILE):]), "write"
    elif args and args[0] == "mkdir":
        paths, verb = _non_flags(args[1:]), "write"
    elif args and args[0] == "ls":
        paths, verb = _non_flags(args[1:]), "read"
    else:
        raise ctx.deny("run", f"{' '.join(args)} is not an allowed command{hint}")
    ok = ctx.can_read if verb == "read" else ctx.can_write
    if not paths or not all(not has_glob(p) and ok(p) for p in paths):
        raise ctx.deny(verb)


def _non_flags(args: list[str]) -> list[str]:
    out, ended = [], False
    for a in args:
        if not ended and a == "--":
            ended = True
        elif ended or not a.startswith("-"):
            out.append(a)
    return out


# After a harness command (0.8.5): these are refused outright, whatever follows them.
REFUSED_OPTS = frozenset({"--pyargs", "--doctest-modules", "--doctest-glob", "--rootdir", "--confcutdir"})
# The options that take a value, so a value is never read as a positional: a "path" goes through the test-root check,
# a "count" is `auto` or a whole number, and "text" (an expression, a name or a number) passes. An option not here is
# a plain flag, so a value it takes is checked as a positional. `-p` and `-o` have rules of their own (PLUGIN_OPTS,
# INI_OPTS).
VALUE_OPTS: dict[str, str] = {
    **dict.fromkeys(("-c", "--config-file", "--basetemp", "--junitxml", "--junit-xml", "--log-file", "--ignore",
                     "--ignore-glob", "--deselect"), "path"),
    **dict.fromkeys(("-n", "--numprocesses", "--maxprocesses"), "count"),
    **dict.fromkeys(("-k", "-m", "-r", "--report-chars", "-W", "--pythonwarnings", "--tb", "--maxfail", "--durations",
                     "--durations-min", "--max-warnings", "--capture", "--show-capture", "--color", "--code-highlight",
                     "--import-mode", "--verbosity", "--lfnf", "--last-failed-no-failures", "--junit-prefix",
                     "--junitprefix", "--assert", "--log-level", "--log-format", "--log-date-format",
                     "--log-cli-level", "--log-cli-format", "--log-cli-date-format", "--log-file-mode",
                     "--log-file-level", "--log-file-format", "--log-file-date-format", "--log-auto-indent",
                     "--log-disable", "--dist", "--max-worker-restart"), "text"),
}
# `-p <plugin>` loads a plugin and is refused; `-p no:<name>` only turns one off.
PLUGIN_OPTS = frozenset({"-p"})
# `-o key=value`: a key holding dir, path, file or cache_dir puts its value through the test-root check; `addopts`
# would carry any option past these checks, so it is refused.
INI_OPTS = frozenset({"-o", "--override-ini"})
INI_PATH_WORDS = ("dir", "path", "file")
REFUSED_INI = frozenset({"addopts"})


def _harness_base(ctx: Context, harness: list[str]) -> Path:
    """Where the harness reads its path arguments from: uv's `--directory <d>` (or `--directory=<d>`), resolved from
    cwd, when the harness is a uv command that holds one; else cwd."""
    if harness and harness[0] == "uv":
        for n, t in enumerate(harness):
            if t == "--directory" and n + 1 < len(harness):
                return (ctx.cwd / harness[n + 1]).resolve()
            if t.startswith("--directory="):
                return (ctx.cwd / t.partition("=")[2]).resolve()
    return ctx.cwd


def _check_harness_args(ctx: Context, rest: list[str], base: Path, by_name: bool = False) -> str | None:
    """The deny message for the first argument after a harness command that is refused, or None when every one passes.
    `rest` holds the arguments as lexed, an unquoted glob character still masked; a path is resolved from `base` and
    must lie under a scratch or test root. `by_name` (a level whose argument form is `name`) also lets a path word
    pass that names a test file (AC-335.7)."""
    def refused(option: str) -> str:
        return str(ctx.deny("run", f"{option} is refused after a harness command"))

    def path(v: str) -> str | None:
        if ctx.can_write(v.split("::", 1)[0], base):
            return None
        if by_name and ctx.names_test_file(v):
            return None
        return str(ctx.deny("write", f"{v} is not under a test root"))

    def value(opt: str, val: str) -> str | None:
        if opt in PLUGIN_OPTS:
            return None if val.startswith("no:") else refused(f"{opt} {val}")
        if opt in INI_OPTS:
            key, _, v = val.partition("=")
            key = key.strip().lower()
            if key in REFUSED_INI:
                return refused(f"{opt} {key}")
            return path(v) if any(w in key for w in INI_PATH_WORDS) else None  # cache_dir included
        kind = VALUE_OPTS[opt]
        if kind == "path":
            return path(val)
        if kind == "count" and not (val == "auto" or (val.isascii() and val.isdigit())):
            return refused(f"{opt} {val}")
        return None

    def takes_value(opt: str) -> bool:
        return opt in VALUE_OPTS or opt in PLUGIN_OPTS or opt in INI_OPTS

    def positional(a: str) -> bool:
        """argparse's order: a `-`-led token that holds a space and whose option part (`--x` before any `=`, or a short
        token's first two characters) names no option these tables know is a positional, which pytest collects."""
        if not a.startswith("-") or a == "-":
            return True
        part = a.partition("=")[0] if a.startswith("--") else a[:2]
        return " " in a and not (part in REFUSED_OPTS or takes_value(part))

    for m in rest:
        if m != m.translate(_UNMASK):
            return str(ctx.deny("run", f"unquoted glob in {m.translate(_UNMASK)}"))
    rest = [m.translate(_UNMASK) for m in rest]
    i, ended = 0, False
    while i < len(rest):
        a = rest[i]
        i += 1
        if ended or positional(a):
            denied = path(a)
        elif a == "--":
            ended, denied = True, None
        elif a.startswith("--"):
            opt, eq, val = a.partition("=")
            if opt in REFUSED_OPTS:
                return refused(opt)
            if not takes_value(opt):
                denied = path(val) if eq else None  # a plain flag: a value given to it is a positional
            elif eq:
                denied = value(opt, val)
            elif i >= len(rest):
                return refused(opt)
            else:
                denied, i = value(opt, rest[i]), i + 1
        else:
            # A cluster of short flags: the first option that takes a value swallows the rest of the token, or the
            # next token when nothing follows it.
            j = next((n for n in range(1, len(a)) if takes_value("-" + a[n])), 0)
            if not j:
                continue
            opt, val = "-" + a[j], a[j + 1:]
            if val:
                # argparse may read `-o=addopts=-v` as `-o addopts=-v`: an attached value is checked with and without
                # its leading `=`
                denied = value(opt, val) or (value(opt, val[1:]) if val.startswith("=") else None)
            elif i >= len(rest):
                return refused(opt)
            else:
                denied, i = value(opt, rest[i]), i + 1
        if denied:
            return denied
    return None


def _check_grep(ctx: Context, margs: list[str]) -> None:
    """`grep` with options from GREP_FLAGS, GREP_VALUE_FLAGS and GREP_GLOB_OPTS only (short flags may cluster, a value
    is the rest of its token or the next token), the pattern the first operand unless `-e` or `-f` gives it, `-f`'s
    file readable, and at least one file operand, none with a glob character, each readable. `margs` still holds each
    unquoted glob character masked: one in the pattern or an option value would be expanded by the shell into more
    operands, so it is refused; only an `--include=` or `--exclude=` value may hold one. Every option comes before the
    first operand, so GNU and BSD grep read the same tokens as operands."""
    def unquoted_glob(t: str) -> bool:
        return t != t.translate(_UNMASK)

    def run(reason: str) -> Block:
        return ctx.deny("run", reason)

    def readable(m: str) -> None:
        p = m.translate(_UNMASK)
        if has_glob(p):
            raise ctx.deny("read", f"{p} holds *, ? or [")
        if not p or unquoted_glob(m) or not ctx.can_read(p):
            raise ctx.deny("read")

    operands: list[str] = []
    pattern_given, ended, i = False, False, 0
    while i < len(margs):
        a = margs[i]
        i += 1
        if ended or not a.startswith("-") or a == "-":
            if not operands and not pattern_given and unquoted_glob(a):
                raise run(f"unquoted glob in {a.translate(_UNMASK)}")  # the pattern, met here reading from the left
            operands.append(a)
        elif operands:
            # GNU grep reads an option after an operand as an option, BSD grep as a file (`--` too): neither is checked
            raise run(f"grep option {a.translate(_UNMASK)} comes after the pattern; every option goes before it")
        elif a == "--":
            ended = True
        elif a.startswith(GREP_GLOB_OPTS):
            continue
        elif a.startswith("--"):
            raise run(f"grep option {a.translate(_UNMASK).partition('=')[0]} is not allowed")
        else:
            for j, ch in enumerate(a[1:], 1):
                if ch in GREP_FLAGS:
                    continue
                if ch not in GREP_VALUE_FLAGS:
                    raise run(f"grep option -{ch.translate(_UNMASK)} is not allowed")
                value = a[j + 1:]
                if not value:
                    if i >= len(margs):
                        raise run(f"grep option -{ch} has no value")
                    value, i = margs[i], i + 1
                if unquoted_glob(value):
                    raise run(f"unquoted glob in {value.translate(_UNMASK)}")
                if ch in "ef":
                    pattern_given = True
                if ch == "f":
                    readable(value)
                break
    if not pattern_given:
        if not operands:
            raise run("grep has no pattern")
        operands = operands[1:]
    if not operands:
        raise ctx.deny("read", "grep names no file")
    for m in operands:
        readable(m)


def check(data: dict) -> None:
    tool, ti = data.get("tool_name"), data.get("tool_input")
    ctx = Context(data)
    if tool not in KNOWN_TOOLS or not isinstance(ti, dict):
        raise Block(f"prd-tester: cannot check tool {tool!r}")
    if ctx.degraded and tool not in READ_TOOLS:
        raise ctx.deny("run" if tool == "Bash" else "write")
    if tool == "Bash":
        check_bash(ctx, ti.get("command"))
    elif tool == "NotebookEdit":
        check_path(ctx, ti.get("notebook_path"), "write")
    elif tool in ("Glob", "Grep"):
        check_path(ctx, ti.get("path"), "read")
        pat = ti.get("pattern") if tool == "Glob" else None
        if isinstance(pat, str) and (pat.startswith(("/", "~")) or ".." in pat.split("/")):
            raise ctx.deny("read")
    elif tool == "Read":
        fp = ti.get("file_path")
        if not (isinstance(fp, str) and fp and ctx.can_read_task_output(fp)):
            check_path(ctx, fp, "read")
    else:
        check_path(ctx, ti.get("file_path"), "write")


def is_tester(agent_type: object) -> bool:
    return isinstance(agent_type, str) and (agent_type == "prd-tester" or agent_type.endswith(":prd-tester"))


def main() -> int:
    try:
        raw = sys.stdin.buffer.read().decode("utf-8", "replace")
        try:
            data = json.loads(raw)
        except ValueError:
            # Without valid JSON we cannot read agent_type. Exit 0 unless the raw input mentions
            # prd-tester, so garbage never blocks the user's own session but a tester's never slips through.
            if "prd-tester" in raw:
                print("prd-tester guard error: unreadable hook input (blocked)", file=sys.stderr)
                return 2
            return 0
        if not isinstance(data, dict) or not is_tester(data.get("agent_type")):
            return 0
        if sys.version_info < (3, 9):
            # Path.is_relative_to and friends need 3.9: an older python3 blocks the tester, never anyone else.
            print("prd-tester guard error: python3 is older than 3.9 (blocked)", file=sys.stderr)
            return 2
        check(data)
    except Block as e:
        print(str(e), file=sys.stderr)
        return 2
    except Exception as e:  # the tester never gets a fail-open path
        msg = " ".join(f"{e}".split())
        print(f"prd-tester guard error: {type(e).__name__}: {msg} (blocked)", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
