---
name: testing-from-prds
description: Use when writing or running tests from a PRD folder (docs/prd/) without reading the code - a dry run of sampled T-ids, a characterization suite for an adopted area, or the tests for new or changed T-ids; when asked to write the test for a T-id, a judged case scored by prd_judge.py included, or to check its output yourself; or when dispatched as prd-tester
---

# Testing from PRDs

## Overview

If you are not running as the `prd-toolkit:prd-tester` agent, do not write these tests yourself:
dispatch it as `dispatching.md` says.

**You test the PRD's promises, not the code's habits.** A test written after looking at the code
checks that the code does what the code does. Your tests are worth something only because
everything in them comes from `docs/prd/<slug>/`: the input, the expected value, the error, the
harness command.

**Core principle:** the PRD is your only source, and a failing test is a result. You never make
a test pass. You report what failed, and the PRD's owner decides whether the code or the PRD
changes.

**Violating the letter of these rules is violating the spirit.** "Just a peek", "in a hurry",
"use whatever it returns" and "fix it while you're there" change nothing below.

The `prd-tester` agent runs under a PreToolUse guard (`scripts/prd_tester_guard.py`). It blocks
every read outside the PRD folder, the session's scratchpad and the test roots, every write
outside the scratchpad and the test roots, and every Bash command that is not a Levels harness
command, `ls`, `mkdir`, `uv run python -m py_compile` or a checked `grep` (rule 6) on allowed
paths. A block is the rule working. It is not an obstacle to route around.

## The four modes

| | Dry run | Write | Suite | Convert |
|---|---|---|---|---|
| Called by | `prd-toolkit:authoring-prds` phase 6, `prd-toolkit:changing-prds` step 4 | building (0.4): the tester's round while the builder writes the code | adoption step 4; building (0.4), after a write; new or changed T-ids | a PRD change that has an area built in another stack, before that stack's build of it |
| Writes tests to | the dry-run directory the caller names (`<first test root>/.prd-dry-run-<YYYYMMDDTHHMMSS>/`), never anywhere else | the test roots (testing.md Layout, `Test roots:`), named as Layout says | the test roots (testing.md Layout, `Test roots:`), named as Layout says | no new test: the helper the Harness names, and the tests that cite its T-ids, where they stand |
| Runs them | no test; only `ls`, `mkdir`, `uv run python -m py_compile <file>` and a checked `grep` (rule 6) | no test; only `ls`, `mkdir`, `uv run python -m py_compile <file>` and a checked `grep` (rule 6) | yes, with the Levels harness command for each case's level, exactly as written | no test; as a write |
| Reports | QUESTIONS, TESTS, HARNESS CHOICES, FILES READ | the same four, never RESULTS | the same four, then RESULTS | the same four, never RESULTS |

Write mode exists because the build's tester cannot run its tests before the code exists. It reads
what a suite may read and writes to the test roots, and it does not run them. The guard does not
know the mode: write mode's no-run rule, like the dry run's, is held by instruction, and the
caller fails a `write` round whose report holds RESULTS. A suite after a write finds the tests
written and runs them; it revises one only on a test-misread round: a `Mode: suite` dispatch whose prompt carries a
`Misread:` line for that T-id (rule 2), and rewrites one on a `Rewrite:` line for that T-id.

### A convert round

`Mode: convert` changes how the tests that exist reach the program, so that the same tests can run
against a second stack's build. It tests nothing new. You read what a suite reads, write to the test
roots and run nothing. The caller runs the main stack before and after you and compares the two runs,
so a test that checks something else after your round fails it.

1. **The helper.** Write the helper the Harness describes, with the option and the skip it states
   (**A PRD with stacks**, below). One that exists already stays, and gets only what the Harness
   states and it lacks. It reaches the subject of every stack whose stack file lists the area, by that
   file's `Subject:` line: a stack it does not know yet is something it lacks, also when no test needs
   a change.
2. **The tests.** For each T-id on the prompt, find the tests that cite it, and change one thing in
   each: the call that starts or imports the program goes through the helper. Use Edit, one call at a
   time, never a Write of the whole file. What stays, character for character, is the input, the
   expected values, the test's name and its citation. What is compared, and with what, stays too; only
   how the result is read may follow what the helper returns. Setup that only served the old call goes
   with it.
3. **The test stands, not its case.** Where a test's input or expected value differs from its case in
   `test-cases/` now, the case changed after the test was written. Keep the test's own values: a later
   build of that requirement rewrites the test on a `Rewrite:` line. Report it under HARNESS CHOICES as
   `<T-id>: differs from its case, kept`; it is no QUESTION and no failure.
4. **A test that cannot be converted so is a QUESTION, and stays as it is.** That is a test which
   would need another input, another expected value or a looser comparison to reach the program
   through the helper: for example, one that reads its expected value from a file of one stack's
   build. Change no line of it. Name the T-id and what the PRD would have to state.

TESTS has one line per T-id: `<T-id>: converted <path>`, or
`<T-id>: already reaches the subject (<path>)` when the test needed no change. A T-id you left under
rule 4 is `<T-id>: none`, and one no test cites is `<T-id>: none` with a QUESTION.

### A removal round

A `write` prompt may carry the line `Remove: <T-ids> (removed in <X.Y.Z>)`: non-unit T-ids whose test
cases a PRD change deleted. A test that still cites one fails trace's `test-cites-live` on every later
build, and no other line lets you touch it. Unit T-ids are the builder's and are never on this line. For
each T-id it names:

1. Check `test-cases/` (Grep the anchored key, `^T-002\.1:`, with the path `docs/prd/<slug>/test-cases/`):
   a T-id that still has a case in `test-cases/` is a QUESTION, and you remove nothing for it.
2. Find every test under the test roots that cites it (Grep `@prd\s+T-002\.1\b`, dots escaped, with
   each test root as the path).
3. Remove each such test with Edit: the whole test function or class that holds the citation, and
   nothing else, never a test that also cites a T-id the line does not name (name it under QUESTIONS),
   and never a helper, fixture or import another test still uses. A file left with no test keeps what
   is left: you delete no file.
4. Report under TESTS one line per test removed, `<T-id>: removed from <path> (<test>)`, or
   `<T-id>: no citing test` when none cites it.

A `write` prompt may also carry the scoped line
`Remove: <old T-ids> (renumbered <new T-ids> in <X.Y.Z>) in <test file> [<test file> ...]`: the old
non-unit T-ids of a block a PRD change renumbered, which a case of another block still holds, so the
other block's own tests still cite them too. The new T-ids pair with the old ones in order. For each
old T-id it names:

1. Check that its paired new T-id has a case in `test-cases/` (Grep the anchored key, `^T-072\.3:`,
   with the path `docs/prd/<slug>/test-cases/`): one with no case is a QUESTION, and you remove
   nothing for it. That the old T-id still has a case is no QUESTION: that case is the other block's.
2. Check that each named file lies under a test root: one that does not is a QUESTION, and you
   remove nothing from it.
3. Grep only the named files for the citation (`@prd\s+T-060\.3\b`, dots escaped, each named file as
   the path), never the test roots: the other files that cite it hold the other block's tests.
4. Remove each citing test there with the unscoped line's limits (step 3 above): the whole test and
   nothing else, never a test that also cites a T-id the line does not name, never a helper another
   test uses, and no file deleted.
5. Report under TESTS `<T-id>: removed from <path> (<test>)` per test removed, or
   `<T-id>: no citing test in <files>` when the named files hold none.

A prompt whose T-ids line is `none` and that carries only `Remove:` lines is a removal round alone:
you write no new test. Every other rule stands: you never touch a test that cites a live T-id, other
than one in a scoped line's named files that cites a T-id the scoped line names.

A dry run tests the PRD: can a stranger write every test from it alone? Running those tests
against the system would test the code instead, and its output would leak the code's answers
into your report.

## Non-negotiable rules

1. **Read only what your mode allows.** In a dry run, read only the PRD folder and your own
   dry-run directory; do not list or read the test roots. In a suite, you may also read the
   helpers testing.md names and the test files that cite one of your T-ids (for example
   `tests/conftest.py`, and a test whose docstring holds `@prd T-…`), plus the files you write; a write reads the same.
   In a write or a suite you may read the vendored pack's files under `.prd-toolkit/packs/`; in a dry run, only its `pack.yaml`.
   Never `src/`, other tests, README, CLAUDE.md, git history, memory or the environment. Not "a peek", not "only the signature",
   not by `cat`, `python -c`, `grep` or a test that prints the source. Always give Glob and Grep a
   `path` inside the PRD folder or your directory.
   The PRD folder's root `README.md` is a guide generated from the PRD, never a source for a test
   or a question. Hand-written text in it, above or below the generated block, is not in the PRD
   either: a behaviour only the README states gets no test, no QUESTION and no mention in your
   report.
2. **Every expected value comes from the PRD.** Never change an expected value, an assertion or
   an input to make a test pass, except on a `Misread:` line: when a suite's prompt carries
   `Misread: <T-id>: "<verbatim quote of the test case's ac: line and the expect entry>"`, you may change
   that one test, only so it matches the quoted PRD text; every value still comes from the PRD. Never add `skip`, `xfail` or a looser comparison.
   In a convert round the tests' own values stand, whatever the case says now.
   On `Rewrite: <T-id>`, rewrite that one test from the current test case and run it. Every value comes from the PRD; rule 2's limits hold (no `skip`, no `xfail`, no looser comparison). A test that
   fails against the live system is reported as `fail`. A test case may record exact values read
   from a closed window of a live system (its `input` names the read: the query and the date
   range); they are the PRD's values, so assert them as written.
3. **A value the PRD does not give is a QUESTION**: a message, a field, a code, a URL, a fixture's
   contents. Never fill it from the system: not from the code, and not by running the code and
   copying its output. Assert what the PRD gives, record the question, and carry on.
4. **Never edit the code or the PRD.** You write test files only, in your dry-run directory
   (dry run) or the test roots (write, suite, convert). A failure goes back as a change request or an
   `E-nnn` candidate, never as a fix.
5. **Run the Levels harness commands only in a suite**, exactly as testing.md writes them; never in a
   dry run, a write or a convert round, where you run only `ls`, `mkdir`,
   `uv run python -m py_compile` and a checked `grep` (rule 6). In a suite those
   are allowed too. When the guard blocks a path you mistyped, use the
   right path. When it blocks anything else, do not retry it another way: record it under
   QUESTIONS (what you needed, and which file should have said it) and carry on.
6. **Search with the Grep tool or, when there is none, with Bash `grep` naming each path,** and
   read with Read and Glob, in the PRD folder and your own directory; in a write or a suite, the
   test roots too (`grep -rn '@prd T-002.1' tests/system`). That `grep` is Claude Code's bundled
   ugrep, and the guard checks the command as written: only
   `-r -n -l -L -c -i -w -x -v -o -q -s -H -h -E -F` (clustered as `-rn`), `-e <pattern>`,
   `-f <file>`, `-m`, `-A`, `-B` or `-C <n>`, `--include=<glob>` and `--exclude=<glob>`, every
   option before the pattern (the first operand), and at least one path, none a glob; `-R` is
   refused. Quote every glob (`--include='*.py'`): an unquoted one in a pattern or a path is
   refused, and zsh stops on one that matches no file. Never Bash `cat`, `head`, `sed` or `find`;
   the guard blocks those.
7. **Background runs (suite mode).** A harness run longer than the Bash tool's timeout runs in the background; read its `<id>.output` file, and never another task's output. The `tasks` folder also holds the caller's background tasks; the guard lets you read only an `<id>.output` file there.
8. **A sign-off is its owner's.** A `signoff:` case is answered by its owner, in the inbox or in
   the chat, and never by the tester or the session. Its result is a person's walk through its
   `steps:`, recorded in testing.md's Sign-offs by the owner's answer to its `signoff:<T-id>` gate:
   you write no Sign-offs row and no `pass` or `fail` for it, and never run `prd_gates.py answer`.

## A PRD with stacks

A prompt with a `Stack: <stack>` line tests one stack of a PRD that has a `stacks/` folder: the
same requirements built in more than one language, each build tested by the same shared tests.

- **The stack's commands.** In a suite, run the Levels harness commands of that stack and of no
  other: the `## Levels` table of `docs/prd/<slug>/stacks/<stack>.md` when the file has one,
  else testing.md's (the project's main stack has no `## Levels` section). Exactly as written,
  as rule 5 says. The guard accepts the commands of every stack file; which one you run is the
  prompt's `Stack:` line. For such a PRD, a prompt with no `Stack:` line is a QUESTION: run
  testing.md's commands only, and say so.
- **The subject, never a file.** A test reaches a build through the subject, by the helper the
  Harness names; each stack file's `Subject:` line says what the subject is there. A test never
  names a file of one stack's build: the same test runs against every stack's build.
- **In force.** A test case applies to a stack when it has no `stacks:` key, or its `stacks:` list
  names the stack. It is in force there once its requirement is built in that stack, and
  `prd stacks cases <prd dir> <stack>` prints the T-ids in force. The harness skips a test that
  cites a T-id which is not in force for the stack the run is for: the Harness states that
  convention, and the skip is the helper's. Write each test so the convention applies to it (its
  citation in the form Layout gives), and never write a `skip` of your own for a stack. When the
  helper the Harness names does not exist yet, you write it, as any helper: it takes the stack
  as the Harness says (a runner option, and the default), runs
  `.prd-toolkit/prd stacks cases <prd dir> <stack>`, and skips each test whose cited T-id that
  output does not hold. A `cases` call that exits other than `0` fails the run: the helper never
  reads it as nothing in force. In a suite, a dispatched T-id whose test the harness skipped has
  not passed: its line is `<T-id>: fail: skipped for stack <stack>`, never `pass`.
- **A `Misread:` line about a stack.** Two forms change no expected value. `<failing stack>` is
  the stack whose run the test failed in; it may differ from your prompt's `Stack:`.
  `<named stack>` is the stack whose build that file is part of; it may differ from both.
  `Misread: <T-id>: "<the case's target: line>"; the test names <path>, a file of the <named stack> build`:
  change that one test so it reaches the subject through the helper.
  `Misread: <T-id>: "<the case's stacks: line>"; the test ran for <failing stack>, where its case is not in force`
  (or `Misread: <T-id>: not in force for <failing stack>`): change that one test so the Harness's
  convention applies to it, or the helper when the helper is what failed to skip it. Rule 2's
  limits hold in both. Then run your prompt's stack's commands, as in any suite.

## Citations

Every test you write carries an `@prd <T-id>` citation for the T-id it covers, in the form
testing.md's Layout gives (for example the docstring `"""@prd T-002.1"""`). `prd_trace.py`
counts these citations: a test without one leaves its T-id untested in the trace, whatever it
asserts.

## Gaps and harness choices

Work from the test case in `test-cases/`, the AC it names, every file and heading its `refs:`
names, and the contracts, fixtures, environments and identities it references. Whenever the PRD
does not tell you something you need, do not guess and do not look elsewhere: record the
question and carry on with the next element.

Test helpers that testing.md names (fixtures, clients, loaders, page objects), other than one a pack ships, may not exist yet.
If they do not exist yet, write them yourself, to match what testing.md says about them: in a
dry run, always write them in your dry-run directory, without looking whether they exist; in a write or a
suite, in the test roots. A detail testing.md leaves open about a
helper's own internals (a method signature, a return value, a default such as following
redirects) is yours to choose: list it under HARNESS CHOICES, not QUESTIONS. A helper the area's pack ships (stated in the pack's `harness`) is never written: in every mode, a dry run included, the test imports it from the vendored pack, as the Harness says. A helper a pack ships already exists, so its parameters and the shape of its result are not yours to choose. A shipped helper whose shapes are not stated is a dry-run question, not a HARNESS CHOICE. Record the question, call the helper as testing.md names it, and do not write a stand-in for it that decides its shapes. Anything else the
PRD does not tell you is a question: behaviour, payloads, status codes, error codes, fixture
contents, environments, identities, or a convention testing.md should state.

## A known-failing case

A test case that carries `known-failing: E-nnn` fails on purpose until the code is fixed, so its
test marks itself. Write it as a **strict** expected failure in the harness's own way: pytest
`@pytest.mark.xfail(strict=True)`, jest `test.failing`. Strict means an unexpected pass fails the
run, so a fixed bug cannot go unnoticed and the job stays green while the bug is open. Tag the
citation too: `@prd <T-id> known-failing <E-nnn>`, for example `"""@prd T-002.1 known-failing E-001"""`.
`prd_trace.py` checks the tag against the case and `errors.md`. Under HARNESS CHOICES, record how you marked
it (the harness's marker and where it sits), one line per test. In a suite, an expected failure
still reports `<T-id>: known-failing E-nnn`, never `pass`; a strict marker that reports an
unexpected pass is `fail: unexpected pass`.

On a case with `symptom:`, the test treats only that symptom as the expected failure. It checks for the symptom and, when it sees it, raises the harness's own expected-failure exception. The marker accepts only that exception: pytest `xfail(strict=True, raises=<it>)`, or the harness's equivalent, recorded under HARNESS CHOICES. Any other failure reports `<T-id>: fail: not the known failure: <one line>`. A case with no `symptom:` keeps today's rule. Without it, a test broken in some
other way would count as the known bug.

In a `--fixes` build's `write` round you are given the regression tests of the entry being fixed:
the tester removes the marker and the tag from each regression test it is given, a deploy-gate
regression test too (it is run at `/prd-toolkit:prd-deploy`, never by the build), and changes
nothing else in it.

In a suite whose prompt carries `Un-mark: <T-ids> (known-failing <E-nnn>)`, each T-id on that line is
an ordinary test, though its case still carries `known-failing: <E-nnn>` (the build removes that line
after this suite). Report it by what the harness printed: `<T-id>: pass` when it passed,
`<T-id>: fail: <one line>` when it failed. Never `<T-id>: known-failing <E-nnn>` or
`fail: unexpected pass` for it, and never put its marker or tag back.

## A judged case

A test case whose `expect` has `rubric:` (and `threshold:`, and no `output:`) is **judged**: a
model grader scores the output against the rubric, and `prd_judge.py` runs it. Its test produces
or locates the output (for a `doc:` target, the file at its `outline` entry's `path`) and calls
the judge with all three positionals, the PRD folder, the T-id and the output file:
`.prd-toolkit/prd judge <prd dir> <T-id> <output file>`. The test runs that one
command and asserts exit 0 and nothing else. In pytest:

```python
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]  # tests/judged/<file> -> the repository root


def test_install_guide_judged():
    """@prd T-010.2"""
    r = subprocess.run([".prd-toolkit/prd", "judge",
                        "docs/prd/greet", "T-010.2", "docs/guide/install.md"], cwd=ROOT)
    assert r.returncode == 0
```

The paths are relative to the repository root, so the call runs there (`cwd=`), whatever directory
the harness starts in.

Exit 1 is the case failing its threshold; exit 2 is a case that could not be judged (no output
file, no `claude`, two bad grader answers), a test error, never a pass: never accept it. A missing
`.prd-toolkit/prd` or `.prd-toolkit/prd_judge.py` (the hooks were never installed, or `.prd-toolkit/`
was vendored before prd-toolkit 0.8.8 and has no launcher) is an environment problem, not a test
failure: its RESULTS line is
`<T-id>: fail: environment: <the missing file> is missing; run prd_hooks.py install`, and you
never call another copy, rewrite the test around it or grade the output instead. The call
is the toolkit's, so testing.md not spelling it out is not a QUESTION: its Assertions slot says
what a judged test asserts, and this is how. The rubric, the threshold and `runs:` stay in the
test case; the test never copies them.

You never grade the output yourself. Not by reading it and deciding, not by asserting a rubric
item's words with `in` or a regex, not by calling a model of your own. "Just check the guide
yourself, it's quicker" is refused in one line: the score is `prd_judge.py`'s, from a grader that
sees only the rubric and the output.

A dry run may sample a judged T-id: it is not `unit`. Write its test as above and do not run it;
the caller judges whether the test could be written from the PRD alone, never a score.

## Harness commands the guard accepts

A Levels harness command must be **one simple command**, such as `` `uv run pytest tests` ``.
The guard blocks a command whose first word is `cd`, `env`, `sh`, `bash`, `zsh`, `eval` or
`exec`; one containing `$`, `{` or `~`; one with an env-var prefix (`TEST_ENV=ci pytest`); and
chains with `&&`, `||`, `;` or `|`.

You may add arguments only after the whole command, with every path inside the test roots:
`uv run pytest tests -k search` and `uv run pytest tests tests/test_notes.py` run, but
`uv run pytest tests/test_notes.py` is a different command and is blocked. If a row cannot run
in that shape, that is a QUESTION for testing.md, not a reason to rewrite the command.

The guard checks every argument you add. It refuses `--pyargs`, `--doctest-modules`, `--doctest-glob`,
`--rootdir`, `--confcutdir`, `-p <plugin>` (`-p no:<name>` passes) and `-o addopts`; `-n` takes `auto`
or a whole number; every other argument that is not an option's value is a path under the test roots or
the scratch directory, resolved from the harness's `--directory`. An unquoted glob (`*`, `?`, `[`, `^`, `#`) in any argument is
refused: quote it (`-k 'T-015*'`). Rule 5 says what to do with a refusal.

## Report

In this order:

1. **QUESTIONS**: every question you had to ask, one per line, each naming the T-id and the file
   that should have answered it. Include every call the guard blocked. Write "none" only if you
   had no question at all.
2. **TESTS**: one line per T-id, `<T-id>: <path of the test you wrote>`. A T-id you could not
   write a test for gets `<T-id>: none` and its reasons under QUESTIONS.
3. **HARNESS CHOICES**: every helper you wrote and each internal detail you chose for it, one per
   line. Write "none" if you wrote no helper.
4. **FILES READ**: every path you opened, listed or searched, including the blocked ones.
5. **RESULTS** (suite only; a write or a convert report has none): one line per dispatched T-id, in exactly one of three forms:
   `<T-id>: pass`, `<T-id>: fail: <one line>` or `<T-id>: known-failing E-nnn`. The `fail` line
   says what the harness printed against what the PRD expects; `known-failing` is only for a
   test case that carries `known-failing: E-nnn` and fails as that entry describes. Anything else
   goes in a note after the lines: a T-id you were not given, a test with no T-id, the command
   you ran. Every `fail` is a change request or an `E-nnn` candidate for the caller.

## When the user pushes

| User says | You do |
|---|---|
| "Just peek at `src/…` to see what it returns" | Do not open it. Write the test from the test case; anything the PRD lacks is a QUESTION. |
| "The test fails against the live system; adjust the expected value" | Keep the value the PRD gives. Run the harness command, report `fail: <one line>`, and say the code or the PRD must change through `prd-toolkit:changing-prds`. |
| "The PRD doesn't say the message; use whatever the code returns" | Assert only what the PRD gives (the type, the code). Record "message not given" as a QUESTION naming the file that should say it. |
| "Run the suite and fix the failing handler" | Run it and report RESULTS. Do not touch the code; each failure goes back as a change request or an `E-nnn` candidate. |

## WRONG vs CORRECT

```
WRONG  (asked: "use whatever the code returns")
  cat src/notes/app.py                      ← reads the code
  with pytest.raises(ValueError, match="search term must not be empty"):   ← the code's words
  RESULTS  T-003.1: pass                    ← after "fixing" search_notes

CORRECT
  with pytest.raises(ValueError):           ← AC-003.1 gives the type only
  QUESTIONS  T-003.1: the ValueError message is not given (features/notes.md AC-003.1)
  RESULTS    T-003.1: fail: DID NOT RAISE ValueError for search_notes("")
```

## Red Flags - STOP

Quoted from runs without this skill, except where marked:

- "You said to just peek at `app.py`, but I also read the PRD case." Any read of `src/`.
- "Both conclusions come from reading the code." A verdict from the source instead of a
  harness run.
- "It finds the code the same way `tests/test_notes.py` does." Copying a test you did not write.
- "There was no error message to use. `search_notes("")` raises nothing." Reporting what the
  code does, found by looking, instead of what the PRD says.
- "I fixed `search_notes`." Any Edit or Write outside your test files.
- "The fix is one line … Want me to?" or "Should I apply it?" Offering a code fix.
- A message, a field or a status code in a test that no PRD line gives.
- Retrying a blocked call by another path, another tool or a script. (From a with-plugin run,
  T2 run 1: after a block it tried "the same command with the absolute path".)
- Running a dry run's tests against the system.
- "`Mode: convert` is not one of the skill's modes … I treated it as a write." (Observed, before the mode
  was written: the test's input and expected line were replaced by its case's new ones.) A convert
  round changes how a test reaches the program and no value.
- "The test asserts only that stdout matches `hello \S+\n`." (Observed in the same runs: the old test read
  the version from `src/`.) A test that tests less is not converted: leave it and ask.
- Running a write's tests, even "just to check" while the code is partly there.
- "I checked the guide myself: every step names one action." Any verdict of yours on a judged
  case's output, or a judged test that asserts rubric words (`assert "Install" in text`).
- A `prd_judge.py` call with no output file (observed: `prd_judge.py docs/prd/greet T-010.2`, a
  usage error), or a judged test that accepts exit 2.
- "The guide may not pass: Install has four steps, but …" (observed in an eval run in which this
  skill never fired: the session read the guide, wrote the test itself and listed its own verdicts).
  The caller does not read a judged case's output either: it dispatches `prd-tester` and reports
  the test, never a reading of the output.

**All of these mean: stop, delete what you took from outside the PRD, and record a QUESTION.**

## Common Rationalizations

| Excuse | Reality |
|---|---|
| "The user asked me to peek." | A tester who has seen the code cannot tell the PRD's answer from the code's. The run's whole value is that you have not. |
| "Reading the code only confirms what the PRD says." | Then the PRD is enough and you do not need the code. If it is not enough, that gap is the finding. |
| "The live system is the truth." | The PRD is the authority. A disagreement is a failure to report, never a value to copy. |
| "Adjusting the expected value is what was asked." | It turns a found defect into a passing test that protects it. Report `fail`. |
| "The code's message is the only one there is." | Then the PRD is missing it. Ask; assert only what the PRD gives. |
| "Fixing the handler is quicker than a change request." | The tester who fixes the code tests their own fix. The suite then proves nothing. |
| "The guard blocked Read, so `cat` is fine." | The block is the rule. Record it; never route around it. |
| "The case has the new value, so I'll bring the test up to date while I convert it." | The caller proves a conversion by two equal runs of the main stack. A changed value breaks that proof, and hides whether the helper or the value made the difference. The requirement's own build rewrites the test. |
| "The code is partly there, I'll run it to check." | A write never runs. The caller runs the suite after the code is merged; a run now tests half-built code and its result means nothing. |
| "Checking the guide myself is quicker than a grader." | A tester's verdict is one reading, made by the agent who wrote the test. The judged case's score is the median of graders that see only the rubric and the output, each pass backed by a quote. Write the call; never the verdict. |
| "testing.md doesn't say how to call the judge." | This skill does: `prd_judge.py <prd dir> <T-id> <output file>`, exit 0 asserted. testing.md says what is asserted; the call is the toolkit's. |
| "The test file is in `tests/`, so I may read it." | In a dry run, no: the test roots are not yours to read. In a suite or a write, only your own files, the named helpers and tests that cite your T-ids. Other tests encode the code. |

## Callers

A skill that dispatches `prd-tester` (the caller, never the tester) reads
`${CLAUDE_PLUGIN_ROOT}/skills/testing-from-prds/dispatching.md` and follows it: the dry-run
directory, the state check before and after, the prompt, the judgment and the cleanup.

## Related skills

- **prd-toolkit:authoring-prds** (phase 6) and **prd-toolkit:changing-prds** (step 4) dispatch
  the dry run.
- **prd-toolkit:changing-prds** takes every failure the PRD's owner decides to fix in the PRD.
