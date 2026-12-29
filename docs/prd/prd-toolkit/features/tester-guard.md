<!-- Format: references/prd-format.md, "Requirement blocks". -->

# tester-guard: the prd-tester's tool calls, confined to the PRD, the scratchpad and the test roots

The prd-tester agent writes black-box tests from the PRD alone. This area is the Claude Code PreToolUse hook that
holds it to that: `prd-toolkit/scripts/prd_tester_guard.py`, run by the plugin before every Read, Glob, Grep, Write,
Edit, NotebookEdit and Bash call (FR-337). It is not vendored and is not a command of the `prd` dispatcher. It reads
the hook input, one JSON object, on stdin, and either allows the call (exit 0, nothing printed) or refuses it (exit 2,
one stderr line). It uses the standard library only, and it parses `testing.md` and the stack files (FR-596) itself rather than importing prdlint.
The `PostToolUse` and `Stop` entries of `prd-toolkit/hooks/hooks.json` are area edit-hook's (FR-280).

Words used below. "The guard" is `python3 prd-toolkit/scripts/prd_tester_guard.py` with a hook input on stdin. "A
tester's call" is a hook input whose `agent_type` is `prd-tester` or ends with `:prd-tester`. "The root" is the
repository root of FR-324, "a PRD folder" one FR-324 accepts, "the test roots" those of FR-325, "the scratchpad" FR-329's
and "the packs folder" FR-330's. The read roots are the PRD folders, the scratchpad, the test roots and the packs
folder, in that order. The write roots are the scratchpad, then the test roots. A path "lies in" a root when, resolved
from the hook input's `cwd` (an absolute path stays as it is) with symbolic links followed and `..` collapsed, it
equals the root or lies inside it. A sibling whose name only starts with the root's (`tests-old` beside `tests`) does
not. "Refuse with read" (or write, or run) means printing FR-327's line for that verb and exiting 2. Degraded mode is
FR-326's.

### FR-323 Check only the prd-tester's calls
Status: verified
Source: prd-toolkit/scripts/prd_tester_guard.py:749 @1d27feaa
  prd-toolkit/scripts/prd_tester_guard.py:753 @1d27feaa
Acceptance (EARS):
- AC-323.1 When the guard reads on stdin a JSON object whose `agent_type` is absent, is not a string, or is a string
  that neither equals `prd-tester` nor ends with `:prd-tester` (`Explore`, `prd-tester-extra`, `xprd-tester`), it
  shall print nothing on stdout or stderr and exit 0, whatever the object's other keys hold, a missing `cwd` or an
  unknown tool included.
- AC-323.2 When the object's `agent_type` is `prd-tester`, or a string that ends with `:prd-tester`
  (`prd-toolkit:prd-tester`), the guard shall check the call as FR-324 to FR-336 state, and for a call they allow it
  shall print nothing and exit 0.
- AC-323.3 If stdin is not one JSON document and its text holds `prd-tester`, the guard shall print the one stderr
  line `prd-tester guard error: unreadable hook input (blocked)` and exit 2, since its agent type cannot be read. If
  it is not one JSON document and its text does not hold `prd-tester` (an empty stdin included), the guard shall
  print nothing and exit 0.
- AC-323.4 If stdin is one JSON document that is not an object (`[1]`, `"text"`), the guard shall print nothing and
  exit 0.
- AC-323.5 When stdin holds bytes that are not UTF-8, the guard shall read each such byte as U+FFFD and check the call
  it then reads, so a tester's Read of `src/` followed by the byte 0xff is refused with read.
Errors: -
Edge cases: the agent type is matched as written, so `prd-tester-extra` and `xprd-tester` are not the tester → AC-323.1;
  a call from another session costs no git or file read, and no cwd is needed → AC-323.1; a stdin that is not JSON and
  mentions prd-tester is blocked whatever session sent it, since its agent type cannot be read → AC-323.3
Tests: T-323.1 [integration], T-323.2 [integration], T-323.3 [integration], T-323.4 [integration], T-323.5 [integration]  (test-cases/tester-guard.yaml)
Traces: cli:prd_tester_guard; E-119

### FR-324 Find the repository and its PRD folders from the session's working directory
Status: verified
Source: prd-toolkit/scripts/prd_tester_guard.py:171 @1d27feaa
  prd-toolkit/scripts/prd_tester_guard.py:200 @1d27feaa
  prd-toolkit/scripts/prd_tester_guard.py:208 @1d27feaa
Acceptance (EARS):
- AC-324.1 If a tester's hook input has no `cwd`, or its `cwd` is not a non-empty string, the guard shall print the
  one stderr line `prd-tester: hook input has no cwd` and exit 2.
- AC-324.2 The guard shall take as the root the folder that `git rev-parse --show-toplevel` prints when run with the
  hook input's `cwd` as its working directory, or the `cwd` itself when that command exits other than 0 or prints
  nothing. It shall resolve every relative path a call names from the `cwd`, never from the root.
- AC-324.3 The guard shall take as PRD folders, sorted by name, the folders directly in `<root>/docs/prd/` that hold a
  regular file named exactly `prd.md`, in that case, and whose resolved path still lies directly in `<root>/docs/prd/`.
  A folder that holds only `PRD.md` is no PRD folder, and neither is a symbolic link to a folder elsewhere.
- AC-324.4 If no folder in `<root>/docs/prd/` is a PRD folder, as when the session started outside the repository
  of the PRD the tester is dispatched for, the guard shall record the problem `no docs/prd/*/ folder` and refuse every
  call, a Read of the other repository's PRD folder included. A Read, Glob or Grep gets
  `prd-tester may only read under: (none) (testing.md is missing or has no Test roots: no docs/prd/*/ folder)`, and a
  Write, Edit, NotebookEdit or Bash call gets the same line with the verb write or run.
Errors: -
Edge cases: a session started in a sub-folder of the repository finds the PRD at the root, and its relative paths
  start from that sub-folder → AC-324.2; a folder in no git checkout is its own root, and so is each of its
  sub-folders → AC-324.2; the tester is bound to the session's own repository (E-064, closed as not a defect) →
  AC-324.4
Tests: T-324.1 [integration], T-324.2 [integration], T-324.3 [integration], T-324.4 [integration], T-324.5 [integration], T-324.6 [integration], T-324.7 [integration]  (test-cases/tester-guard.yaml)
Traces: cli:prd_tester_guard; E-064

### FR-325 Read each PRD folder's test roots from its testing.md
Status: verified
Source: prd-toolkit/scripts/prd_tester_guard.py:77 @e5de196c
  prd-toolkit/scripts/prd_tester_guard.py:222 @1d27feaa
Acceptance (EARS):
- AC-325.1 The guard shall read a PRD folder's test roots from its `testing.md`, as follows. It reads the first level-2
  section whose title, less surrounding white space and in any case, is `Harness`, and it skips code fences. In that
  section it takes the bullet line that starts with `- **Layout.**` and holds `Test roots:`, or the last such line
  when there are several. From the text after that line's first `Test roots:`, with every
  `[NEEDS CLARIFICATION: …]` marker removed, it takes the comma-separated backticked items at the start. It resolves
  each item from the root. An item that lies inside the root, is not the root itself, and neither holds a PRD folder
  nor lies in one is a test root.
- AC-325.2 If an item resolves to the root or outside it, the guard shall drop the item and record the problem
  `<name>/testing.md test root '<item>' is not inside the repo`. If an item holds a PRD folder or lies in one, the
  guard shall drop it and record `<name>/testing.md test root '<item>' overlaps a PRD folder`. `<name>` is the PRD
  folder's name, and `'<item>'` is the item as written, between single quotes. The items that remain are still test
  roots.
- AC-325.3 If a PRD folder's `testing.md` cannot be read, the guard shall record the problem
  `<name>/testing.md is missing`. If the file yields no item, it shall record
  ``<name>/testing.md has no `Test roots:` entries``.
- AC-325.4 When one PRD folder records a problem and another yields a test root, the guard shall keep the second
  folder's test roots and harness commands, keep every PRD folder as a read root, and name the first folder's problem
  in every refusal.
- AC-325.5 Where a `Test roots:` item is `.prd-toolkit/`, lies in it or holds it, the guard shall take it as a test
  root as AC-325.1 takes any other item: testing.md is the owner's file and the tester cannot write it (AC-328.5), so
  a `Test roots:` item naming `.prd-toolkit/` is the owner's choice.
- AC-325.6 If a PRD folder's `testing.md` cannot be read as UTF-8, the guard shall record the problem
  `<name>/testing.md is not UTF-8`, as AC-325.3 records a missing one: that PRD folder stays a read root, and the other
  PRD folders keep their test roots and harness commands (AC-325.4).
Errors: -
Edge cases: `.` and `../outside` → AC-325.2; `docs/`, which holds the PRD folder, and `docs/prd/orders/tests/`,
  which lies in it → AC-325.2; text after `Test roots:` that starts with no backticked item → AC-325.3; a testing.md
  that is not UTF-8 → AC-325.6; an item naming the vendored copy → AC-325.5
Tests: T-325.1 [integration], T-325.2 [integration], T-325.3 [integration], T-325.4 [integration], T-325.5 [integration], T-325.6 [integration], T-325.7 [integration], T-325.8 [integration], T-325.9 [integration]  (test-cases/tester-guard.yaml)
Traces: cli:prd_tester_guard; FR-025 (lint reads the same Layout line); FR-074 (tester-paths reads the same list); E-118

### FR-326 Allow only reads of the PRD folders when no PRD folder yields a test root
Status: verified
Source: prd-toolkit/scripts/prd_tester_guard.py:248 @b300e4e0
  prd-toolkit/scripts/prd_tester_guard.py:706 @b300e4e0
Acceptance (EARS):
- AC-326.1 While no PRD folder yields a test root (degraded mode), the guard shall allow a Read, Glob or Grep only in
  a PRD folder. It shall refuse with read every other one, the scratchpad, the packs folder and the tasks folder of
  FR-331 included. Its read line lists only the PRD folders.
- AC-326.2 While in degraded mode, the guard shall refuse every Write, Edit and NotebookEdit call with write and every
  Bash call with run. Each line lists `(none)` and names the problems.
Errors: -
Edge cases: a missing testing.md → AC-326.1, AC-326.2; a testing.md that is not UTF-8 → AC-325.6, AC-326.1; the
  vendored packs and a background run's output stay closed → AC-326.1; unlike tester-paths (FR-074), which takes
  `tests` when the list is empty, the guard fails closed: with no Test roots the tester can only read the PRD and
  report the gap, and tester-paths' default serves the readers of test roots, not the tester's writes → AC-326.2
Tests: T-326.1 [integration], T-326.2 [integration]  (test-cases/tester-guard.yaml)
Traces: cli:prd_tester_guard

### FR-327 Name the allowed folders in a refusal's one stderr line
Status: verified
Source: prd-toolkit/scripts/prd_tester_guard.py:329 @1d27feaa
Acceptance (EARS):
- AC-327.1 When the guard refuses a call with a verb, it shall print nothing on stdout and exit 2, and it shall print
  the one stderr line `prd-tester may only <verb> under: <folders>`. When FR-324 or FR-325 recorded a problem, the line
  continues with ` (testing.md is missing or has no Test roots: <problems>)`. When FR-333, FR-335 or FR-336 gives a
  reason, it continues with ` (prd_tester_guard: <reason>)`; a refusal they give no reason ends without one.
  `<folders>` are the read roots for `read`, and the write roots for `write` and `run`. Each is written resolved, and
  they are joined by `, `, or `(none)` stands when there is none. `<problems>` are joined by `; ` in the order they
  were recorded, PRD folders taken by name.
- AC-327.2 When the refusal line would hold a newline (a folder whose path holds one), the guard shall write each
  newline as a space, so the line stays one line.
Errors: -
Edge cases: `run` names the write roots → AC-327.1; the packs folder ends the read roots → AC-327.1; an FR-333 or
  FR-336 refusal of a path outside the roots names no reason, so there a reason marks a refusal that is not about where
  a path lies → AC-327.1
Tests: T-327.1 [integration], T-327.2 [integration]  (test-cases/tester-guard.yaml)
Traces: cli:prd_tester_guard

### FR-328 Confine the file tools to the read and write roots
Status: verified
Source: prd-toolkit/scripts/prd_tester_guard.py:725 @1d27feaa
  prd-toolkit/scripts/prd_tester_guard.py:341 @1d27feaa
Acceptance (EARS):
- AC-328.1 When a tester's Read names a `file_path`, or a Glob or Grep names a `path`, that lies in a read root, the
  guard shall allow the call.
- AC-328.2 If a tester's Read, Glob or Grep names no such path, gives a value that is not a non-empty string, or names
  a path in no read root (a prefix sibling, a `..` that climbs out, or a symbolic link to a file or folder outside),
  the guard shall refuse with read.
- AC-328.3 If a tester's Glob has a `pattern` that starts with `/` or `~`, or holds `..` as a part between slashes,
  the guard shall refuse with read, whatever its `path`.
- AC-328.4 When a tester's Write or Edit names a `file_path`, or a NotebookEdit names a `notebook_path`, that lies in
  a write root, the guard shall allow the call.
- AC-328.5 If a tester's Write, Edit or NotebookEdit names no such path, or a path in no write root (a PRD folder and
  the packs folder included), the guard shall refuse with write.
Errors: -
Edge cases: the tester can never write its own policy, testing.md → AC-328.5; `tests-old/` beside `tests/` →
  AC-328.2, AC-328.5; a Glob or Grep with no path → AC-328.2
Tests: T-328.1 [integration], T-328.2 [integration], T-328.3 [integration], T-328.4 [integration], T-328.5 [integration]  (test-cases/tester-guard.yaml)
Traces: cli:prd_tester_guard

### FR-329 Take the scratchpad from the hook input
Status: verified
Source: prd-toolkit/scripts/prd_tester_guard.py:183 @1d27feaa
Acceptance (EARS):
- AC-329.1 Where a tester's hook input has a `scratchpad_dir` that is a non-empty string, the guard shall take that
  path, resolved from the `cwd`, as the scratchpad, unless it resolves to the file system's root.
- AC-329.2 If `scratchpad_dir` is absent, empty or not a string, or resolves to `/`, the guard shall take no
  scratchpad, so neither the read roots nor the write roots hold one.
Errors: -
Edge cases: a relative `scratchpad_dir` → AC-329.1
Tests: T-329.1 [integration], T-329.2 [integration]  (test-cases/tester-guard.yaml)
Traces: cli:prd_tester_guard

### FR-330 Let the tester read the vendored packs, and nothing else of .prd-toolkit
Status: verified
Source: prd-toolkit/scripts/prd_tester_guard.py:195 @1d27feaa
Acceptance (EARS):
- AC-330.1 Where `<root>/.prd-toolkit/packs` is a folder whose resolved path is the path itself (neither
  `.prd-toolkit` nor `packs` is a symbolic link), and the guard is not in degraded mode, the guard shall take it as the
  packs folder, the last read root. Read, Glob, Grep, `ls` and a checked `grep` are then allowed in it.
- AC-330.2 If a tester's call reads another path in `.prd-toolkit/`, or writes in the packs folder (a Write, Edit or
  NotebookEdit, `mkdir`, `py_compile` or a redirection), the guard shall refuse it with read or with write, unless a
  test root holds that path (AC-325.5).
- AC-330.3 If `.prd-toolkit` or `.prd-toolkit/packs` is a symbolic link, the guard shall take no packs folder.
Errors: -
Edge cases: in degraded mode the packs stay closed → AC-326.1
Tests: T-330.1 [integration], T-330.2 [integration], T-330.3 [integration]  (test-cases/tester-guard.yaml)
Traces: cli:prd_tester_guard

### FR-331 Let the tester Read its own background run's output
Status: verified
Source: prd-toolkit/scripts/prd_tester_guard.py:293 @1d27feaa
  prd-toolkit/scripts/prd_tester_guard.py:188 @1d27feaa
Acceptance (EARS):
- AC-331.1 When a tester's Read names a path whose resolved file name is `<id>.output` (`<id>` one or more ASCII
  letters, digits, `_` or `-`), and whose resolved parent is the folder `tasks` beside the scratchpad (in the
  scratchpad's parent, a folder and no symbolic link), and the guard is not in degraded mode, the guard shall allow
  the Read.
- AC-331.2 If a tester's call reaches that `tasks` folder in any other way, the guard shall refuse it with read, or
  with write for a write, as FR-328 and FR-334 say. That covers a Read of a file not named `<id>.output`, of one in a
  sub-folder, or of a link out of the folder; a Glob, Grep or `ls` of the folder; and a write. The same Read is
  refused when the scratchpad's sibling `tasks` is missing or is a symbolic link, unless AC-331.3 allows it.
- AC-331.3 Where a tester's hook input has a `session_id` that matches `^[A-Za-z0-9][A-Za-z0-9_-]*$`, whether or not it
  names a scratchpad, the guard shall allow a Read when three things hold. The path's resolved file name is
  `<id>.output`. Its resolved parent is a folder named `tasks` in a folder named that session id. The folder `tasks`,
  as the path names it, is no symbolic link.
- AC-331.4 If the session id is absent, empty or does not match, if the file is in another session id's folder, or if
  it is a file other than `<id>.output` or reached through a symbolic link named `tasks`, the guard shall refuse such
  a Read with read, unless AC-331.1 allows it.
Errors: -
Edge cases: a headless session's hook input names `session_id` and no scratchpad (E-032) → AC-331.3; Claude Code may
  keep the scratchpad apart from the session's `tasks` folder, so that the scratchpad's parent holds no `tasks` (E-127):
  with a scratchpad, its sibling `tasks` counts → AC-331.1, and so does the session's own `<session id>/tasks` →
  AC-331.3; the `<session id>/tasks` folder may lie anywhere on disk: the file must be `<id>.output` in a `tasks` folder
  under a folder named for this session's own id, which Claude Code makes, and the guard does not pin where Claude Code
  keeps it → AC-331.3
Tests: T-331.1 [integration], T-331.2 [integration], T-331.3 [integration], T-331.4 [integration], T-331.5 [integration], T-331.6 [integration], T-331.7 [integration]  (test-cases/tester-guard.yaml)
Traces: cli:prd_tester_guard; E-032; E-127

### FR-332 Fail closed for the tester
Status: verified
Source: prd-toolkit/scripts/prd_tester_guard.py:728 @1d27feaa
  prd-toolkit/scripts/prd_tester_guard.py:753 @1d27feaa
Acceptance (EARS):
- AC-332.1 If a tester's `tool_name` is none of Read, Glob, Grep, Write, Edit, NotebookEdit and Bash, or its
  `tool_input` is not an object, the guard shall print the one stderr line `prd-tester: cannot check tool <tool>` and
  exit 2. `<tool>` is the `tool_name` as Python's `repr` writes it (`'WebFetch'`, `None`).
- AC-332.2 If checking a tester's call raises an error the checks do not handle, the guard shall print the one stderr
  line `prd-tester guard error: <type>: <message> (blocked)` and exit 2. `<type>` is the error's class name, and
  `<message>` is its text with each run of white space written as one space.
- AC-332.3 If the interpreter that runs the guard is older than Python 3.9, the guard shall read the input's
  `agent_type` as FR-323 does: for a tester's hook input it shall print the one stderr line
  `prd-tester guard error: python3 is older than 3.9 (blocked)` and exit 2, and for another session's input it shall
  print nothing and exit 0, whatever its text mentions. A stdin that is not one JSON document is read as AC-323.3
  says.
Errors: -
Edge cases: a path that holds the character U+0000 → AC-332.2; another session's Read of a file named
  `prd-tester.md` passes under an older python3 → AC-332.3; a testing.md that is not UTF-8 is a recorded problem, not
  an unhandled error → AC-325.6
Tests: T-332.1 [integration], T-332.2 [integration], T-332.3 [integration], T-332.4 [integration]  (test-cases/tester-guard.yaml)
Traces: cli:prd_tester_guard; E-119

### FR-333 Check every segment of a tester's Bash command
Status: verified
Source: prd-toolkit/scripts/prd_tester_guard.py:352 @1d27feaa
  prd-toolkit/scripts/prd_tester_guard.py:464 @1d27feaa
Acceptance (EARS):
- AC-333.1 If a tester's Bash `command` is not a string, is empty or only white space, the guard shall refuse with
  run and the reason `no command to check`. If it holds `$(`, a backtick, `<(` or `>(` anywhere (inside quotes too),
  the guard shall refuse with run and the reason `<token> is refused anywhere in a command`, where `<token>` is the one
  of them that starts first in the command.
- AC-333.2 The guard shall check each line of the command, and each segment of a line between `&&`, `||`, `;`, `|`,
  `&`, `|&` and `;;`, on its own, with words split as a POSIX shell splits them and with no comments. It shall allow
  the command only when every segment passes, and the first segment it refuses gives the refusal.
- AC-333.3 If a segment holds any of the following, the guard shall refuse with run and the reason given after it: an
  unterminated quote (`unterminated quote`); one of the characters U+0001 to U+0005 (`a character U+0001 to U+0005`);
  an operator other than the redirections of AC-333.4, such as `(`, `)`, `<<`, `<<<` or `&>`
  (`operator <operator> is refused`); a word outside a redirection that holds `$`, `{` or `~`
  (`<word> holds $, { or ~`, the word as the shell splits it); or a first word that is `cd`, `env`, `sh`, `bash`,
  `zsh`, `eval` or `exec`, even when it starts a Levels harness command (`<word> is not an allowed command`). Each
  reason names the first operator or word of its kind in the segment.
- AC-333.4 When a segment holds `>`, `>>`, `>|`, `>&` or `<` followed by a target, the guard shall take the operator,
  its target and a descriptor number written against the operator (`2>&1`, `2>/dev/null`) out of the segment's words.
  It allows the redirection when the target is `/dev/null`, when the target is a number or `-` after `>&`, or when the
  target holds none of `*`, `?`, `[`, `$`, `{` and `~`, and lies in a write root (a read root for
  `<`). It refuses with write (read for `<`) and no reason a target that lies outside those roots; with write (read for
  `<`) and the reason `<target> holds *, ? or [` a target that holds `*`, `?` or `[`, quoted or not, the target as the
  shell splits it; and with run and the reason `<operator> has no target` an operator that has no target.
- AC-333.5 If a segment, once its redirections are out, is none of a harness command (FR-335), `grep` (FR-336),
  `uv run python -m py_compile`, `mkdir` and `ls` (FR-334), the guard shall refuse with run and the reason
  `<segment> is not an allowed command`, where `<segment>` is the segment's words, once its redirections are out, as
  the shell splits them, joined by single spaces. That includes `egrep`, `/usr/bin/grep` and an assignment before the
  command (`TEST_ENV=ci pytest …`).
- AC-333.6 The guard shall take a word of digits as a redirection's descriptor only when it is written against the
  operator with no space between (`2>&1`, `2>/dev/null`); a word of digits set apart by a space before the operator
  (`2026 > /dev/null`) is an argument, checked as the segment's other arguments are.
- AC-333.7 If a redirection's target holds `$`, `{` or `~`, the guard shall refuse with run and the reason
  `<target> holds $, { or ~`, the target as the shell splits it, as AC-333.3 refuses such a word outside a redirection.
- AC-333.8 When the command holds more than one segment, on one line or on several, and the segment that gives the
  refusal is refused with the reason `<word> is not an allowed command` (AC-333.3) or
  `<segment> is not an allowed command` (AC-333.5), the guard shall continue that reason with
  `; run each command as its own call`. Every other reason stays as it is.
Errors: -
Edge cases: `$(` inside single quotes is refused → AC-333.1; the Levels row `bash run.sh` is still refused →
  AC-333.3; one forbidden segment refuses the whole command → AC-333.2; `mkdir tests/a 2026 > /dev/null` makes `2026` an
  operand of `mkdir` → AC-333.6; `ls tests > tests/${HOME:+../src/app.py}` → AC-333.7; `ls tests/a~b` → AC-333.3;
  `uv run python -m py_compile <files> && echo ok`, every file in a write root, is refused for its `echo ok` segment,
  not for a path → AC-333.5, AC-333.8; `ls tests && (cat src/app.py)` names the operator and no hint → AC-333.3,
  AC-333.8
Tests: T-333.1 [integration], T-333.2 [integration], T-333.3 [integration], T-333.4 [integration], T-333.5 [integration], T-333.6 [integration], T-333.7 [integration], T-333.8 [integration], T-333.9 [integration], T-333.10 [integration], T-333.11 [integration]  (test-cases/tester-guard.yaml)
Traces: cli:prd_tester_guard; E-115; E-116; E-117

### FR-334 Allow ls, mkdir and py_compile on paths in the roots
Status: verified
Source: prd-toolkit/scripts/prd_tester_guard.py:487 @b300e4e0
  prd-toolkit/scripts/prd_tester_guard.py:500 @b300e4e0
Acceptance (EARS):
- AC-334.1 When a segment's first word is `ls`, or its words start with `mkdir` or with `uv run python -m py_compile`,
  the guard shall take as operands the words after those that do not start with `-`, plus every word after a `--`. It
  shall allow the segment when there is at least one operand and each operand holds none of `*`, `?` and `[` (quoted
  or not) and lies in a read root for `ls`, or in a write root for `mkdir` and `py_compile`.
- AC-334.2 If such a segment has no operand, or an operand holds `*`, `?` or `[`, or lies outside those roots, the
  guard shall refuse with read for `ls` and with write for `mkdir` and `py_compile`.
Errors: -
Edge cases: `ls` with only flags has no operand → AC-334.2; a word of digits set apart by a space before a
  redirection is an operand (`mkdir tests/a 2026 > /dev/null`) → AC-333.6, AC-334.2; `py_compile` of a PRD file is a write outside the write
  roots → AC-334.2
Tests: T-334.1 [integration], T-334.2 [integration]  (test-cases/tester-guard.yaml)
Traces: cli:prd_tester_guard

### FR-335 Allow a Levels harness command, with the arguments added after it checked
Status: verified
Source: prd-toolkit/scripts/prd_tester_guard.py:500 @c46c9172
  prd-toolkit/scripts/prd_tester_guard.py:153 @e85fecc4
  prd-toolkit/scripts/prd_tester_guard.py:573 @1d27feaa
Acceptance (EARS):
- AC-335.1 The guard shall take its harness commands from the `testing.md` of each PRD folder that yields at least one
  test root. In the level-2 section titled `Levels` (in any case), from the first table, it takes the first backticked
  span of each row's second cell and splits it into words as a POSIX shell splits them. A span that cannot be split
  is skipped, and a PRD folder that yields no test root gives no harness command. The guard takes more harness
  commands from that folder's stack files (FR-596).
- AC-335.2 When a segment's words start with every word of a harness command, in order, the guard shall check only
  the words after them, in order, and allow the segment when every one passes. These pass: a plain flag; the value of
  a text option (contracts/cli.yaml, `prd_tester_guard.harness_options.text`); `-p no:<name>`; `auto` or a whole
  number as a count option's value; an `-o` or `--override-ini` value `key=value` whose key holds none of `dir`,
  `path` and `file`; a path word (AC-335.5) that, less any `::` and what follows it, lies in a write root; and a path
  word that AC-335.7 lets pass. A word that starts with one `-` is a cluster of one-letter options: the first of them
  that takes a value takes the rest of the word, or the next word when nothing follows it. An attached value that
  starts with `=` is also checked without the `=`. `--<name>=<value>` gives the option its value, and a long option
  that takes a value with no `=` takes the next word.
- AC-335.3 If a word after a harness command holds an unquoted `*`, `?`, `[`, `^` or `#`, the guard shall refuse with
  run and the reason `unquoted glob in <word>`, naming the first such word, before any other check.
- AC-335.4 If a word after a harness command is one of the following, the guard shall refuse with run and the reason
  `<option> is refused after a harness command`:
  - `--pyargs`, `--doctest-modules`, `--doctest-glob`, `--rootdir` or `--confcutdir`, alone or with `=`;
  - `-p` with a value that does not start with `no:`;
  - `-o` or `--override-ini` with the key `addopts` (in any case, less surrounding white space);
  - a count option whose value is other than `auto` or ASCII digits;
  - an option that takes a value with nothing after it.
  `<option>` is the option alone for the first five and for a missing value; `<option> <value>` for `-p` and a count
  option (`-p xdist`, `-n many`, `--numprocesses many`); and `<option> addopts` for `addopts`.
- AC-335.5 If a path word does not lie in a write root and AC-335.7 does not let it pass, the guard shall refuse with
  write and the reason `<word> is not under a test root`, where `<word>` is the word as written, its `::` part
  included. A path word is one of these:
  - a word that does not start with `-`, or the word `-`;
  - a word that starts with `-`, holds a space, and whose option part (before any `=` for `--`, its first two
    characters otherwise) names no option of the tables;
  - every word after `--`;
  - the value of a plain long flag given with `=`;
  - the value of a path option (`harness_options.path`);
  - the value of an `-o` key that holds `dir`, `path` or `file`.
- AC-335.6 Where a harness command's first word is `uv` and it holds `--directory <d>` or `--directory=<d>`, the guard
  shall resolve that command's path words from `<d>`, itself resolved from the `cwd`. For any other harness command it
  resolves them from the `cwd`.
- AC-335.7 Where a harness command's level has the argument form `name`, as AC-353.1 reads the Levels table, the
  guard shall let a path word after that command pass when the word does not start with `-`, holds no `/` and no
  `::`, and is the name of a file below a test root whose path, with symbolic links resolved, is a regular file in a
  test root. A file's name is the one AC-353.2 gives it: the last part of its path, without the last `.` of that part
  and the text after it when that `.` is not the part's first character. A word after the command of a level whose
  argument form is `path` never passes by this rule.
- AC-335.8 When a segment's words start with every word of more than one harness command, the guard shall check
  the segment as AC-335.2 says against the one of them that has the most words, and against no other.
Errors: -
Edge cases: a word that only starts like a harness command (`pytest tests/unit_other`) is no harness command →
  AC-335.1; with the harness commands `pytest tests/integration` and `pytest tests/integration --stack go`, the
  segment `pytest tests/integration --stack go` is checked against the longer one, so `go` is no path word →
  AC-335.8; a quoted glob (`-k 'not slow*'`) passes → AC-335.2, AC-335.3; the first word that fails decides →
  AC-335.2 to AC-335.5; a path in the scratchpad passes though the reason names only a test root → AC-335.5;
  `prd-toolkit/tests/...`, named from the root under `uv run --directory prd-toolkit`, is refused → AC-335.6; a word of
  digits set apart by a space before a redirection is a path word → AC-333.6, AC-335.5; on a level whose argument form
  is `name`, the tester runs one test by the name the replay gives its file (AC-353.2), as `test_orders` for
  `tests/test_orders.py`, and the same word after a `path` level's command is refused (E-183) → AC-335.5, AC-335.7; a
  name no file in a test root has, the name of a file outside the test roots, and the name of a symbolic link in a test
  root to a file outside them are refused → AC-335.7; a word that names one test of a class (`Class/test`) holds a `/`
  and is checked as a path → AC-335.5, AC-335.7; a name word is given to the harness as written, so a `name` level's
  harness reads it as a name, not a path → AC-335.7
Tests: T-335.1 [integration], T-335.2 [integration], T-335.3 [integration], T-335.4 [integration], T-335.5 [integration], T-335.6 [integration], T-335.7 [integration], T-335.8 [integration], T-335.9 [integration], T-335.10 [integration]  (test-cases/tester-guard.yaml)
Traces: cli:prd_tester_guard; FR-353; E-183

### FR-336 Allow a checked grep on readable files
Status: verified
Source: prd-toolkit/scripts/prd_tester_guard.py:659 @1d27feaa
Acceptance (EARS):
- AC-336.1 When a segment's first word is `grep` and all of the following hold, the guard shall allow it when each
  file operand holds none of `*`, `?` and `[` (quoted or not) and lies in a read root:
  - every option comes before the first operand, and `--` ends the options;
  - every option is one of `-r -n -l -L -c -i -w -x -v -o -q -s -H -h -E -F` (clustered or not), `-e`, `-f`, `-m`,
    `-A`, `-B` or `-C` (each value being the rest of the word or the next word), `--include=<glob>` or
    `--exclude=<glob>`;
  - the pattern (the first operand, unless `-e` or `-f` gives it) holds no unquoted `*`, `?`, `[`, `^` or `#`, and
    neither does any option value other than an `--include=` or `--exclude=` value;
  - a `-f` file is readable;
  - the segment names at least one file operand.
- AC-336.2 If a grep segment holds any of the following, the guard shall refuse with run and the reason given after
  it, for the first of them it meets reading the words from the left: an option outside that list, such as `-R`, `-P`,
  `-D` or any long option but `--include=` and `--exclude=` (`grep option <option> is not allowed`, where `<option>`
  is `-` and the letter for a short option, clustered or not, and the word up to any `=` for a long one); an option
  after the first operand, `--` included (`grep option <word> comes after the pattern; every option goes before it`,
  the word as the shell splits it); an option that takes a value with nothing after it
  (`grep option <option> has no value`); no pattern (`grep has no pattern`); or an unquoted `*`, `?`, `[`, `^` or `#`
  in the pattern or in an option value (`unquoted glob in <word>`, naming that pattern or value).
- AC-336.3 If a grep segment names no file operand, the guard shall refuse with read and the reason
  `grep names no file`. If a file operand or `-f` file holds `*`, `?` or `[`, quoted or not, it shall refuse with read
  and the reason `<word> holds *, ? or [`, the word as the shell splits it. If one lies in no read root (the word `-`
  included), it shall refuse with read and no reason.
Errors: -
Edge cases: `-R` and `--dereference-recursive` would follow symbolic links → AC-336.2; a symbolic link in a test root
  that points out is refused → AC-336.3; an unquoted glob in an `--include=` value passes → AC-336.1; a word of digits set apart by a space before a
  redirection is a file operand (`grep -rn x tests 2026 > tests/out.txt`) → AC-333.6, AC-336.3;
  `grep -rn -B 2 -e x tests --include='*.py'` is refused for the option's place, not for a path → AC-336.2
Tests: T-336.1 [integration], T-336.2 [integration], T-336.3 [integration]  (test-cases/tester-guard.yaml)
Traces: cli:prd_tester_guard

### FR-337 The plugin runs the guard before every file and shell tool
Status: verified
Source: prd-toolkit/hooks/hooks.json:3 @e5de196c
Acceptance (EARS):
- AC-337.1 The plugin's `prd-toolkit/hooks/hooks.json` shall hold under `hooks` a `PreToolUse` list of exactly one
  entry. That entry's `matcher` is `Read|Glob|Grep|Write|Edit|NotebookEdit|Bash`, and its `hooks` list holds exactly
  one hook, `{"type": "command", "command": "python3 \"${CLAUDE_PLUGIN_ROOT}/scripts/prd_tester_guard.py\""}`, with
  no `timeout`.
Errors: -
Edge cases: the file's `PostToolUse` and `Stop` entries are FR-280's → AC-337.1
Tests: T-337.1 [integration]  (test-cases/tester-guard.yaml)
Traces: cli:prd_tester_guard; FR-280

### FR-596 Take the harness commands of a PRD folder's stack files
Status: verified
Source: prd-toolkit/scripts/prd_tester_guard.py:221 @c46c9172
Acceptance (EARS):
- AC-596.1 Where a PRD folder that yields at least one test root holds a folder `stacks`, the guard shall also take
  harness commands from each file directly in that folder whose name ends in `.md`, as AC-335.1 takes them from
  `testing.md`: in the file's level-2 section titled `Levels` (in any case), from the first table, the first
  backticked span of each row's second cell, split into words as a POSIX shell splits them, a span that cannot be
  split being skipped. A segment whose words start with such a command is allowed and checked as AC-335.2 to
  AC-335.6 and AC-335.8 say of any harness command. A PRD folder with no `stacks` folder, and a PRD folder that
  yields no test root, give no such command.
- AC-596.2 The guard shall take no root from a stack file: its `Test roots` line (FR-583) adds no read root and no
  write root, so the roots stay those the opening of this area names. It shall read a level's argument form
  (AC-335.7) from `testing.md` alone: after a harness command that only a stack file gives, no word passes by
  AC-335.7.
- AC-596.3 If a file of AC-596.1 cannot be read, or is not UTF-8 text, the guard shall take no harness command from
  it and record no problem for it: a refusal names none, and `testing.md` and the other stack files keep their
  commands.
Errors: -
Edge cases: `go test -C go ./...`, a row of `stacks/go.md`, is allowed, and `go build ./...`, a row of no file, is
  refused → AC-596.1; the words after a stack file's command pass by the tables every harness command has, so `-v`
  is a plain flag → AC-596.1; the guard checks neither the `format:` line nor the Main stack line: a file
  `stacks/<name>.md` gives its commands whatever lint says of it → AC-596.1; in a repository with no `stacks`
  folder the guard allows what it allowed before → AC-596.1; a write under `go/`, a stack's own test root, is
  refused: the tester writes the shared tests under the test roots of `testing.md`, and a stack's unit tests are
  its builder's → AC-596.2; on a level whose argument form is `name`, `test_orders` passes after
  `pytest tests/integration` and is refused after `pytest tests/integration --stack go`, where the path
  `tests/test_orders.py` passes → AC-596.2; a folder `stacks/dir.md` and a file that is one byte 0xff give no
  command → AC-596.3
Tests: T-596.1 [integration], T-596.2 [integration], T-596.3 [integration], T-596.4 [integration], T-596.5 [integration], T-596.6 [integration]  (test-cases/tester-guard.yaml)
Traces: cli:prd_tester_guard; FR-335; FR-582; FR-583
