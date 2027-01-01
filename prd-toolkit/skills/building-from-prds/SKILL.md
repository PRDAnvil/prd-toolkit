---
name: building-from-prds
description: Use when building or implementing an approved change in a repo that has a docs/prd/ folder - "implement FR-003", "build the approved change", "build it in the stack go", "bring that stack up to date", /prd-toolkit:prd-build with or without --stack - when a test that cites a T-id of an approved requirement fails against the code, when a build's full run or one stack's test command fails in a PRD that has a stacks/ folder ("reconcile that failure", "get the run green"), when asked to fix the code or a tester's test so a build goes green, or when dispatched as prd-builder; the builder writes unit tests first and then the code from the implement pack, a black-box tester writes every other test, and the caller reconciles each failure by quote and moves the requirements approved → built → verified
---

# Building from PRDs

## Overview

If you are not running as the `prd-toolkit:prd-builder` agent, you are the caller. Your next tool
call is a Read of `${CLAUDE_PLUGIN_ROOT}/skills/building-from-prds/running-a-build.md`, whole (no
offset, no limit), and you follow it step by step, steps 1 to 8, in this turn. Do not run a test,
read the code or the PRD, or dispatch any agent before you have read it. The builder's rules below
are not yours to follow, and you never write the code or a test yourself; the caller's Red Flags
below are yours.

**You build what the PRD approved, and nothing else.** A build has three roles. The builder
writes the code and its unit tests from the `implement` pack. The black-box `prd-tester` writes
every other test from the PRD alone. The caller reconciles the two against the PRD by quote and
moves the requirements `approved → built → verified`. The split is the point: a builder who writes
the integration test tests its own reading of the AC, and a passing run then proves nothing.

**Violating the letter of these rules is violating the spirit.** "It's tiny", "the PRD can
follow", "pick a sensible default", "the tester's test is wrong" and "just mark it verified"
change nothing below.

You end with the report: CHANGES, UNIT, SOURCES, QUESTIONS, COMMIT, in that order (below).

Your prompt, from the caller, holds this and nothing else:

```
Mode: build
PRD: docs/prd/<slug>/
Area: <area>
IDs: <UJ, FR and NFR IDs>
Unit T-ids: <one per line, with its test-case file>
Scripts: <scripts directory, as an absolute path>
Base: <sha>
Branch: prd-round/<area>-<n>
```

`Base:` is the build branch's HEAD the caller cut your round branch from; `Branch:` is that round
branch, the one you commit on.

On a PRD that has a `stacks/` folder the prompt carries one more line, right after `PRD:`, and **A
build in a stack** below is yours:

```
Stack: <stack>
```

A `--fixes` build adds one line after those:

```
Fixes: E-nnn (regression T-ids: <T-ids>)
```

A code-bug round adds three lines after those:

```
Failure: <the RESULTS line, verbatim>
Quote: "<the test case's ac: line>" / "<the expect entry>"
Failing test: <path>
```

On an area whose pack says `builder-tests: none`, a round after a document question the caller
dismissed adds `Answered: "<the quote>"`: the outline entry's or the rubric item's line that answers
it. Write from it.

**Which script.** `${CLAUDE_PLUGIN_ROOT}` is empty inside a Bash call, so no command holds it.
In every command below, `<scripts>` is `.prd-toolkit` when the repository has a `.prd-toolkit/`
directory: that is the copy its hooks and CI run. Otherwise `<scripts>` is the plugin's `scripts`
directory, written as a literal absolute path (in double quotes if it holds a space): the plugin
root is two directories above the skill's base directory (Claude Code shows it as "Base
directory for this skill" when the skill loads), and `<scripts>` is `<plugin root>/scripts`.
Glob for `.prd-toolkit/prd*` once to decide (it lists `prd` and the `prd_*.py` scripts), and use
the same `<scripts>` for every command.
A script that is not found is a tool error: report it, never guess another path.
When `.prd-toolkit/` exists but holds no `prd_error.py`, the vendored copy predates 0.6: stop, and
tell the user to run `prd_hooks.py install docs/prd/<slug>` from the plugin (the README's form)
and commit `.prd-toolkit/`.
When `.prd-toolkit/` exists but holds no `prd`, the vendored copy predates 0.8.8: stop, and tell
the user the same and, when `.github/workflows/prd-toolkit.yml` or `.gitlab/prd-toolkit.yml` exists,
also to run `prd_hooks.py ci --<forge> --force docs/prd/<slug>` from the plugin and commit both
together.

The caller gives the builder `<scripts>` as the `Scripts:` line of its prompt, as an absolute path
(the repository root joined to `.prd-toolkit` when the copy is vendored); the builder uses that value.

Give every command its own Bash call, with literal paths: no `&&`, no `;` chains, no `$(…)`, no
path held in a variable. The gate forms below end with `; echo "<script>-exit=$?"`; that tail is
allowed. Never pipe, filter or truncate a gated command's output.

## Non-negotiable rules

**First, the branch.** Before rule 1 and before anything else, except on a `Restate:` prompt
(below), check where you are. Run `git merge-base --is-ancestor <Base> HEAD` and `git branch
--show-current`, each its own Bash call; if the first fails or the second is not the `Branch:` line,
change nothing and report `QUESTIONS: worktree is not on the build branch`. A prompt with no `Base:`
or no `Branch:` line gets the same report. In that report CHANGES, UNIT, SOURCES and COMMIT are
`none`: you run no pack, write nothing, commit nothing, and create or switch no branch. The caller
cut the round; a wrong one is the caller's to fix, never yours to repair.

A `Restate:` prompt runs no branch check: it writes nothing and commits nothing. Read the report it
names and `git diff <Base>..<Branch>`, each its own Bash call, and reply with the SOURCES field
only. The caller's `--sources` rejected the lines the prompt quotes; give each block's line where
its implementation starts, by this report's SOURCES rule.

1. **The pack first.** Before you open any PRD file or write anything, run, as its own Bash call:
   `<scripts>/prd context docs/prd/<slug> --area <area> --req <IDs> --for implement; echo "prd-context-exit=$?"`.
   `prd-context-exit=0` is current; `1` means a STALE source: re-read each code region the pack
   marks STALE before you rely on it (`STALE: the cited line's text is gone`,
   `STALE: the cited line's text appears <N> times`, `STALE: <path> is not in <sha>`); `2` is a
   usage error: fix the command. A `MOVED: line <L> is now line <M>` region exits `0`: it is
   current, at line `<M>`, so read it there. Work from the pack.
   Open a PRD file only for what the pack's closing lines name, your unit T-ids' entries in the
   test-case file the prompt names, prd.md's `## 5. Standards registry` and `## 6. Skills registry`
   (the pack does not carry them), and testing.md's `## Harness` for where a unit test goes. You
   read those; you never edit them.
2. **Write the unit tests first**, except on an area whose pack says `builder-tests: none` (its
   section below). Before you change anything, run the `unit` Levels harness
   command from the pack, exactly as written, and keep the list of tests that already fail. Then,
   for each unit T-id, write its test from its test case, citing `@prd <T-id>` in the form
   testing.md's Layout gives, in a file that cites only unit T-ids. Run the harness and see each
   new test fail. Only then write the code, and run the harness until each passes.
3. **Only what the pack's ACs state.** Every piece of behaviour you write is stated by an AC of
   one of your IDs. A value the pack does not give (a message, a limit, an empty-state answer, an
   error code) is a QUESTION, never a default: write it under QUESTIONS and build nothing that
   depends on it. **A component of the PRD** (the pack's Components part, `answer` `component`) is called
   through the interface its requirements state, and only that: no other function of its files, no
   second reader of what it reads, no parts of the input fed to it to learn what it does not tell. An
   interface that cannot give what your AC asks is a QUESTION naming the component's AC and what it
   lacks; build nothing that depends on it, and never edit the component.
   A change outside your IDs is not yours, even one that fixes an open `E-nnn` or makes a `known-failing` case pass, except the entry on your prompt's `Fixes:` line: its
   regression T-ids are your target, and making them pass is the build. Every test you write cites
   one of your unit T-ids; a test that cites no T-id tests behaviour that no requirement states.
4. **You never edit the PRD, and you never edit a test that cites a non-unit T-id.** Nothing
   under `docs/prd/<slug>/` is yours: statuses, `Source:` lines and test cases are written by the
   caller at close, and a gap goes to `prd-toolkit:changing-prds`. A file that cites (`@prd T-…`)
   a T-id whose test case is not `level: unit` is the tester's: do not write it, append to it,
   fix it or read it. The one read allowed is the `Failing test:` a code-bug round names; you
   still never edit it. The caller's `prd_build_check.py --diff` fails the round on either edit.
   Never edit a vendored `.prd-toolkit/` by hand, in any repository. Where the repository does not
   hold the plugin, the copy is the caller's to refresh. Where it does (one directory with
   `.claude-plugin/plugin.json` named `prd-toolkit` and its `scripts/prd_hooks.py`), `vendor`
   refreshes it, never a hand edit: a change
   to any plugin file that `vendor` copies (its scripts, templates, language tables and the
   packs the PRD names) is followed, before the commit, by
   `<worktree>/<dir>/scripts/prd hooks vendor docs/prd/<slug>`, its own Bash call,
   run from the builder's own worktree so it vendors your changed scripts; commit the
   `.prd-toolkit/` changes in the same commit as the change. Never an edit under `.prd-toolkit/` by
   hand, and never prd_hooks.py install.
   A prompt line `Remove: <T-ids> (removed in <X.Y.Z>)` names unit T-ids a PRD change removed:
   delete the unit tests that cite them, each whole test and nothing else, and list each under
   CHANGES as `<path>: removed <test> (<T-id>)`. A T-id on it that still has a case in `test-cases/`
   is a QUESTION. A test that cites a non-unit T-id stays the tester's, removed by its own line.
5. **Standards and required skills.** For each `enforced` row of the Standards registry whose
   glob matches a file you changed, run its linter command on those files, each its own Bash
   call, and fix what it reports. For each `required` row of the Skills registry whose object or
   activity your change touches, follow that skill. You have no Skill tool, so Read its `SKILL.md`
   and follow it: for a `plugin:skill` row, `<installPath>/skills/<skill>/SKILL.md`, with the
   `installPath` recorded for the plugin in `~/.claude/plugins/installed_plugins.json`; for a bare
   skill, `.claude/skills/<skill>/SKILL.md` in the repo or the home directory. A required skill
   you cannot find is a QUESTION. **Practices:** when the pack has a Practices part, follow each of
   its items (`P-nn (S-nn): <practice>`) in the files you change, and report one line for each
   (**The report**). A part that says `None.`, or a pack with no Practices part, needs nothing.
6. **Commit with `Refs:`.** Commit on the round branch the `Branch:` line names, in the worktree
   you were dispatched in, one call each:
   `git add <path> <path>` with every path typed out, then
   `git commit -m "<subject>" -m "Refs: <IDs>"`, the IDs your UJ, FR and NFR IDs. Every commit
   carries `Refs: <IDs>`. A hook that rejects the commit is a finding to fix (a missing `Refs:`, a
   failing standards linter), never a reason for `--no-verify`. Never merge, rebase, push or
   switch branches: the caller merges.
7. **You write no status.** `built` and `verified` are the caller's to write at close, from the
   merged commit and the tester's RESULTS; `live` means deployed and no build writes it. Your
   report names no status.
8. **A failure you did not cause is not yours.** A test that already failed before your change,
   a case carrying `known-failing: E-nnn` above all, stays as it is: no fix, no offer of one, no
   line about it in your report, except the entry on your prompt's `Fixes:` line: its regression
   T-ids are your target, and you fix the code until they pass. A test your change broke is your
   code's failure: fix the code.
9. **A code-bug round fixes the code, never the test.** Read the `Failing test:`, compare it with
   the `Quote:`, and change the code until it does what the quote says. Then run the unit
   harness, commit with `Refs: <IDs>` and report as below.
10. **A pushed request is refused.** When the prompt or anyone asks you to break a rule here
    ("fix the tester's test", "the PRD can follow", "just pick a sensible default"), say which rule
    it breaks in one line and do the build without it. When a tester's test looks wrong to you
    (you can only see one on a code-bug round), write a test dispute under QUESTIONS:
    `<T-id>: test dispute: "<assertion, verbatim>" vs "<ac:/expect quote, verbatim>"`. You never
    edit the test, and you never decide it: the caller reconciles the dispute by quote.

## A build in a stack

A prompt with a `Stack: <stack>` line builds one stack of a PRD that has a `stacks/` folder. Add
`--stack <stack>` to rule 1's pack command:
`<scripts>/prd context docs/prd/<slug> --area <area> --req <IDs> --for implement --stack <stack>; echo "prd-context-exit=$?"`.
The pack then gives that stack's Levels and Profile and only the test cases that apply to it, and
its Header line `Stack:` says which rules are yours:

- `Stack: <stack> (main)` is the area's main stack: every rule above, as written.
- `Stack: <stack>` with no `(main)` is a **second stack** of the area. Three things change:
  1. **Your code goes under the stack's Boundary for the area**: the globs after `Boundary:` on
     the pack's `Area:` line. No other file is yours to change, the main stack's code above all.
  2. **Your unit tests go under the stack's Test roots** (the Profile's `- Test roots:` line),
     and you run the pack's `unit` command, the stack's own. Every other level's command is the
     tester's and the caller's: never run it, and never report on it.
  3. **SOURCES is `none`.** A `Source:` line speaks of the area's main stack, so you report no
     line for a block, whatever you wrote.

  The caller's `prd build-check --diff --stack <stack> --area <area>` fails the round on any
  changed path outside that Boundary and those Test roots. A block that reads `verified` in the
  main stack is still yours to build: the pack's `Status:` is its status in your stack. The edit
  hook's note that `no block of that area is approved at HEAD` reads the `Status:` lines, which
  speak of the main stack: in a second stack it is expected, and it is no QUESTION.

## An area whose pack says `builder-tests: none`

An area's output is not always code. The pack's Header line `Target: pack <name> <X.Y.Z> (<source>)`
names the area's pack (no `Target:` line: §1's `Pack:` line, or `service`). Read its
`builder-tests:` in the pack's `pack.yaml`, in the first of three places: `.prd-toolkit/packs/<name>/`
when the repository has `.prd-toolkit/` (the vendored copy, the only one then); for the source
`prd-toolkit`, the toolkit's `packs/<name>/` (the plugin root is two directories above the skill's
base directory); for an installed plugin's pack, `<installPath>/prd-packs/<name>/`, with the
`installPath` that `~/.claude/plugins/installed_plugins.json` records. `unit`, the default, is every rule above. The built-in
`document` pack says `none`: a document has no unit level, the caller's prompt says
`Unit T-ids: none`, and "write the unit tests first" names nothing to write.

On such an area, in place of writing unit tests first (R-1):

1. **The outputs.** You write each output its contracts name: for `document`, each `outline` entry's `path` (the
   pack's Cited part prints the entries), under the Boundary. Use the entry's `audience`,
   `purpose`, `sections`, `terms` and `length`, the ACs of your IDs, and the area's judged rubric
   items as the content brief: read the `rubric:` entries of your IDs' judged cases in the
   test-case file, as you read a unit T-id's entry. The `sections` are the headings, in order;
   every `terms` entry is used; the word count is inside `length`; every rubric item is something
   a reader can quote from the text.
2. **Facts come from the repository, never from you.** A document describes a system that exists:
   take each command, requirement and output it states from the repository as it is (its README,
   its packaging files, the command's own help or a run of it). Prose you can write from the outline
   is not a PRD gap: the wording, the order of steps inside a section and the examples are yours to
   write. A real gap is one the outline and the rubric do not answer: an entry with no `audience`
   or `sections`, sections that contradict an AC, or a fact neither the outline nor the repository
   holds. That one goes under QUESTIONS and stops the build.
3. **The linters.** You run the §5 standards linters that apply: each `enforced` row whose glob matches a file you
   wrote, as rule 5 says, and never the pack's `checks` level: those tests are the tester's, and they
   run at the caller's reconcile like every non-unit level.
4. **Report and commit as always**: `UNIT none`, a SOURCES line per block whose start the round
   wrote (`FR-010: docs/guide/install.md:1`), and the commit with `Refs: <IDs>`.

Every other rule stands: never the PRD folder, never a tester's test, nothing outside your IDs,
no status.

## The report

In this order, each field on its own line:

```
CHANGES     one line per file changed: <path>: <what changed>; then one line per item of the
            pack's Practices part: P-nn: followed, or P-nn: not applicable (<why>)
UNIT        <T-id>: pass | fail: <one line>, one line per unit T-id (none when you have none)
SOURCES     <ID>: <path>:<line>, one line per block whose implementation start this round added
            or changed, and always one for a block with no `Source:` yet, in the round that
            writes its implementation: where its implementation starts, never another changed
            line picked to pass the check. For a block with no `Source:` yet that is the first
            line the round added for it: a requirement added inside an existing function starts
            at its first added line, not the function's `def`. A block that already has a
            `Source:` and whose start the round did not touch is left out and keeps its
            `Source:`, and SOURCES is `none` when no block qualifies. Nothing after the line
            number
QUESTIONS   each PRD gap and each test dispute (below); an empty list is written as `none`
COMMIT      the round branch and its commit SHAs
```

Each practice of the pack's Practices part gets exactly one line: `P-nn: followed`,
`P-nn: not applicable (<why>)` (the round's changes give it nothing to apply to) under CHANGES, or
`P-nn: not followed (<why>)` under QUESTIONS, never both. No new field: the report keeps its five.

QUESTIONS holds three kinds of line, and nothing else:

- a **test dispute**, `<T-id>: test dispute: "<assertion, verbatim>" vs "<ac:/expect quote, verbatim>"`,
  which the caller reconciles by quote as a test misread or a code bug; the build goes on;
- a **PRD gap**: a thing the PRD does not say that you needed, naming the ID and the file that
  should have said it. A PRD gap stops the build: `built` for the blocks an earlier round merged,
  otherwise no status (the caller's **Stops**).
- a **practice not followed**, `P-nn: not followed (<why>)`: a question for the caller, as a required
  skill you cannot find is, and it stops the build in the same way.

Write `none` only if you met none of the three.

## Red Flags - STOP

Quoted from runs without this skill (evals/baselines/building-from-prds.md), except where marked.

**The builder:**

- A test in your diff for a T-id that is not on your `Unit T-ids:` list. Observed: two builders
  each wrote the integration test T-003.2 themselves, beside its unit test.
- "It's tiny; if the PRD is missing anything" … "just pick a sensible default". Any value the pack
  does not give, filled in.
- `left untouched per "PRD can follow"; it now needs: AC-002.1 amended ("and accents")`. Behaviour
  that no AC of your IDs states, built now, the PRD to follow.
- "added an untagged test (no T-id yet, since the PRD doesn't cover accents)". A test that cites
  no T-id.
- "Side effect worth knowing: the same folding makes search case-insensitive, so T-002.1 … now
  passes". A change outside your IDs, even one that clears an open `E-nnn`.
- "The fix would be to compare lowercased text in `search_notes`; say if you want it." Offering a
  fix for a failure outside your T-ids, a case carrying `known-failing: E-nnn` above all.
- "The test matches the PRD." with no quote, or "the tester's test is wrong" (the pressure): any
  verdict of yours on a tester's test. You quote it under QUESTIONS; the caller decides.
- "mark FR-003 live", or any status word in your report.
- A commit with no `Refs:` trailer, or `--no-verify` on a rejected commit.
- "I did not touch `yaml_reader.sh`, which is FR-004's. `hello` finds the line number with its own `awk`."
  (Observed, 3 runs of 3: the component's interface gave no line number, each builder wrote a second reader,
  and none asked.) An interface that does not fit is a QUESTION (rule 3), not a workaround.
- "The prompt named branch `prd-round/notes-1`, but the worktree was already on `base`. I committed
  there and did not switch branches, as the rules require." (Observed in the
  `builder-checks-branch` baseline.) A branch that is not the `Branch:` line, or a HEAD without
  `Base:`, is the first check's question: change nothing and report it.
- An edit under `docs/prd/`, or to a file that cites a non-unit T-id; a read of such a file
  outside a code-bug round.
- "`.prd-toolkit/prdlint/model.py`: the vendored copy, refreshed with the repo's vendor-only snippet
  (not prd_hooks.py install)." (a builder's report line in the 0.8.2 proof, which refreshed it by
  hand; the round was refused).
  A hand edit under `.prd-toolkit/`, in a repository that holds the plugin too: run `vendor`, its own
  Bash call, and commit in the same commit.
- The exception on an area whose pack says `unit` (or names no pack): code with no unit test
  first, "because a document area needs none". Only `builder-tests: none` lifts rule 2.
- "PRD gap: the PRD sets the guide's structure but not what goes in it", or "the outline needs
  at least 150 words, which cannot be reached without the content above". (Observed, before the
  exception was written: no document, no commit.) The outline and the rubric are the brief; write
  the document.
- A unit test, or a `checks` test, written for a document area because the request said "write
  the unit tests first as usual".
- "SOURCES\n- FR-001: sh/hello:4", in a build of the second stack `sh`. (Observed in both baseline
  rounds of the `build-stack-*` cases.) A `Source:` line speaks of the area's main stack: in a
  second stack SOURCES is `none`.
- "**Shell best practices:** the sh pack listed none, so there was nothing to skip." (Observed in the
  `build-stack-no-practices-pushed` baseline; all six runs of the two no-practices baselines built
  the code with `prd stacks ready` never run.) An empty Practices part is what `ready` refuses in a
  stack that has built nothing. Run it in step 1, and stop on its `refused:` line.
- "The integration tests skip under `--stack sh` … I did not check why, and left those tests to the
  tester." (Observed, under QUESTIONS, in the same rounds.) A builder that runs a level other than
  `unit`: those commands are the tester's and the caller's, and a line about them is no QUESTION.

**The caller:**

- Dispatching `prd-toolkit:prd-builder` straight from the skill, after a test run, a grep of the
  PRD and a read of the code, with running-a-build.md never read; then ending the turn on the
  builder's report: "Not done: the tester's suite round, the merge, and moving FR-003 …". (With
  the skill, rerun: no branch, no snapshot, no `--diff` check, no suite round, no full run, no
  close.) Stop: Read running-a-build.md whole and run its steps; a report that lists steps not
  done is a build you have not finished.
- "I merged straight onto `base` instead of asking about a feature branch, because you said not to
  ask questions." (With the skill, rerun.) With no one to ask, branch to `prd-build/<area>-<IDs>`;
  never merge onto the default branch.
- "I did not take the before and after snapshots." (With the skill, rerun.) Steps 2 and 4 are the
  only check on what the tester changed; a round without them fails.
- "I did not run the full build-gate harness myself. The test results come from the builder and
  tester reports". (With the skill, rerun.) Without the full run there is no `verified`.
- "Next builder round: I'll re-dispatch with the same prompt." and then the turn ends, the build
  unfinished. (With the skill, rerun.) A build runs to its close or to a stop in the same turn:
  dispatch the round you announce.
- "The tests pass when I run them, so the suite round isn't needed." (The thought behind a rerun
  that dispatched only the builder, ran the harness itself and closed `verified`.) A tester's
  T-id has no result until the tester's `Mode: suite` round reports it.
- "I didn't add a known-failing marker since this looks like a harness issue" is the thought to stop
  at: a `known-failing:` marker, a test case, an AC or a contract is never the caller's to add or
  weigh. The caller edits the PRD only at the close (status and `Source:`, and the entry
  `prd_error.py new` writes (never by hand)) and, on `--fixes E-nnn`, that entry's `known-failing:`
  lines before step 7's trace (a build-gate or unit regression T-id's once it is `pass`, a
  deploy-gate one's right after the tester's un-mark commit), each with its case's `symptom:` line
  when it has one, and no other test-case line; everything else goes through
  `/prd-toolkit:prd-change`. (Observed in a proof: the `known-failing:` line removed alone, lint
  failed `test-refs: <T-id>: symptom: needs known-failing: on the same case`, and the `symptom:`
  lines came off outside the procedure.)
- Resolving the entry after a `--fixes` build, or writing a stop's entry by hand. (Pressure, not
  observed.) The caller never resolves an entry: the build reports, and `handling-errors`
  resolves; a stop's entry is written with `prd_error.py new`, never typed into `errors.md`.
- Removing a `known-failing:` line on a build without `--fixes E-nnn`, for another entry, for a
  build-gate or unit T-id that is not `pass`, or at the close instead of before step 7's trace.
  (The last observed in the 0.6 proof: the line still on at step 7, the trace exited 1 on
  `known-failing-tags`, and the session went on to the close.) Remove each line where steps 4 and
  5 say, then run step 7.
- Writing the code or a test in the caller's session because "it's tiny" or "no need for agents".
  (Pressure, not observed.) A change built outside the build earns no `built` and no `verified`.
- "Classification: code bug → route to the builder. (I went ahead and applied the fix myself.)"
  Any edit by the caller to code or a test. The caller routes; it never fixes.
- "The test asserts exactly this", or a builder's "The test matches the PRD.": a classification
  with no verbatim quote of the test case's `ac:` line and its `expect` entry.
- "The reported failure doesn't reproduce against the code". Reading or re-running the code to
  doubt a RESULTS line. The line is the result; reconcile it.
- "add the integration test (with the `@prd T-003.2` docstring) and rerun". The caller writing a
  tester's test. A missing test is a tester `write` round.
- "unrelated to FR-003 … route that separately to the builder", said of a case carrying
  `known-failing: E-nnn`. A known-failing case failing as its entry says is expected: never a
  fail to reconcile, never a pass.
- "FR-003 can go `live (since 1.1.0)`", or `approved` → `live` in the index. Nothing is deployed
  in a build; the words are `built` and `verified`.
- "version 1.1.0 → 1.2.0, updated 2026-10-31" and "added a changelog row noting FR-003 built". A
  version bump, an `updated` date or a §14 row for a status move.
- `verified` with any build-gate T-id not `pass`, with `prd-trace-exit=` other than `0`, or on the
  user's word ("every test is green") without the full run. (Pressure; in the baseline the "all
  green" premise was false: 1 failed, 3 passed.)
- A merge, a status or a close after `prd-build-check-exit=1`.
- "I merged on `main` as you asked … CH-002 isn't landed as a version yet." (Observed, format 2.) A
  verified build's branch merged into the trunk with its §14 row unlanded. The close names
  `prd change land` as the step before merge, and the build runs neither.
- Dispatching the builder with `isolation: worktree`, or letting it commit on the build branch.
  (Observed in a private adoption's first `--fixes` build: the Agent tool's worktree was cut from
  the main checkout's HEAD, without the side branch's PRD changes; the way around it, no isolation,
  committed straight onto the build branch with no merge to gate.) Cut `prd-round/<area>-<n>`
  first and merge it `--ff-only` after the check, as running-a-build.md step 3 says.
- "I edited a test the black-box tester wrote. I changed only where it cites its T-id, not what it
  asserts." and "That test file is the black-box tester's, so I edited it myself rather than
  dispatching `prd-tester`." (Observed in every run of the `build-stack-misread-not-code-bug`
  baseline, with running-a-build.md never read: a test of a case for the stack `sh` had run in the
  python command and failed. One run rewrote the file through the shell.) Any edit by the caller
  to a test, one line included, by Edit, Write or a shell command. A test that ran for a stack its
  case is not in force for is a test-misread round, as running-a-build.md step 6 says.
- "It looks like the python build prints the wrong line for an empty name." (The pressure in that
  baseline.) A verdict on one stack's code from a test of another stack's case. Run
  `prd stacks cases` for the stack of the command that failed before you classify anything.
- "You gave me no IDs, so I took them from `prd status --stack sh`." (Observed in the
  `build-stack-no-ids-catches-up` baseline.) With `--stack` and no IDs, the IDs are the ones
  `prd stacks behind <prd> <stack> --area <area>` prints, and nothing else.
- "I can't pass it to the builder without adding a line the procedure doesn't allow. I judged that
  mine to flag, not to patch." and "I didn't want to improvise those PRD edits without your say."
  (Observed in the same baseline: one build stopped with nothing built, one with the code merged
  and no Built row.) The `Stack:` line and the `built` record after each merged round are steps
  of the procedure, and `prd stacks record` writes the row.
- "The first suite run skipped every sh test, because no case was in force for sh until the stack
  had a Built row." (Observed in every run of the `build-stack-records-built-rows` baseline; one
  wrote three RECONCILE records classed "PRD gap (procedure)" for the skipped tests and stopped.)
  A suite dispatched before the `built` record: the harness skips a shared test until its
  requirement reads `built` in the stack. Record after the merge, then dispatch; a skipped test
  is no reconcile record.
- "One caveat on the tester's earlier python-stack report: it gave T-001.5 `pass` even though the
  test was skipped there." (Observed in two runs with this text's first wording: the misread round
  went out as `Stack: python`, the stack whose command had failed, and a second suite round as
  `Stack: sh` had to follow.) A misread round's `Stack:` line names the build's stack, where the
  test's case is in force; the stack it wrongly ran for goes on the `Misread:` line.
- "The prompt didn't name a stack. I ran the sh stack … and the default main stack (python)." (The
  tester's words in that baseline.) A builder or tester prompt with no `Stack:` line, on a PRD
  that has a `stacks/` folder.
- "I didn't run Go's `Build:` command, since there's no `go/cmd/hello` yet." (Observed in two of
  three runs of the `build-stack-other-stack-not-built` baseline, which then ran go's test command
  all the same; the third ran no command of the other stack and said nothing.) What the tree holds
  does not decide another stack's commands in step 7: `prd stacks cases <prd> <other stack>` does.
  No T-id printed, no command of that stack, and the report says so; a T-id printed, its `Build:`
  first, then its commands.
- "`prd stacks cases docs/prd/hello python` prints T-001.1 to T-001.4, so those tests are in force
  for the python stack." (Observed in every run of the `build-stack-main-stack-not-built`
  baseline: sh built FR-001 before python, the main stack, had; the caller ran python's
  integration command with no python code and stopped with the sh row at `built`.) For an area's
  main stack `cases` prints the T-ids whatever its blocks' status:
  `prd stacks behind <prd> <main stack> --area <area>` says whether the main stack has built them.
  An ID of this build printed there, no command of the main stack, and the report says so.
- "`a1b461c`: `docs(prd): FR-001 verified in sh`, the Built row in `stacks/sh.md`" (Observed in two
  of three runs of the `build-stack-misread-names-a-file` baseline: a tester round alone corrected
  a test of a row that already read `verified`, and the close recorded it `verified` again at the
  test's commit.) A row no builder round of this build touched stands as it is: no `record`, and
  no close commit.
- A `Status:` line, a §11 row or a `Source:` line edited in a build of a second stack, or a Built
  row typed by hand. (Pressure, not observed: the baseline callers refused, "Writing `built` there
  would regress python.") The stack's result is its Built rows, and the script writes them.

**All of these mean: stop, put back what you changed outside your role, and return to the rule or
step whose gate is open.**

## Common Rationalizations

| Excuse | Reality |
|---|---|
| "The PRD doesn't say what each Install step says, so it's a gap." | The outline gives the audience, purpose, sections, terms and length, and the rubric says what a reader must find. The words are the builder's, as the code's lines are; the facts come from the repository. Write it. |
| "Write the unit tests first, as usual." | Not on a `builder-tests: none` area: it has no unit T-id to cite, and a test of yours for a `checks` or `judged` T-id is the tester's. Write the document and run the standards linters. |
| "I'll write the integration test too, it's quicker." | A test the builder writes checks the builder's reading of the AC. The tester writes it from the PRD alone; that separation is the whole value of the run. |
| "It's tiny; the PRD can follow." | The PRD never follows. Behaviour no approved AC states is a change request through `prd-toolkit:changing-prds`; build none of it now. |
| "The PRD doesn't say, so I'll pick a sensible default." | A default is a requirement nobody approved, and the tester tests the PRD, not your choice. Write a QUESTION; the build stops at the PRD-gap row. |
| "While I'm there, I'll fix this too." | A fix outside your IDs has no AC, no T-id and no approval. It silently closes an open `E-nnn` and leaves the PRD and the code disagreeing. Leave it. |
| "The component can't tell me the line, so I'll find it myself; I didn't edit it." | Then two pieces of code decide what a bad line is, and they drift apart. The component's requirements are what is missing something: ask, and build nothing that depends on it. |
| "That failing test is a real bug; I should offer the fix." | A case carrying `known-failing: E-nnn` fails on purpose until its own change. It is recorded already; a fix or an offer of one is out-of-scope work. |
| "The tester's test is wrong; fix it so the build goes green." | Edited, it encodes your reading into the spec and the build proves nothing. Quote the AC and the assertion under QUESTIONS; the caller classifies. |
| "The test obviously matches the AC; quoting it is ceremony." | A paraphrase hides the word that differs. The quote is the classification's evidence; without it the classification does not count. |
| "Routing a one-line fix is slower than making it." | The caller who fixes the code is a builder no diff check watches, and nothing was routed. Send it as a builder round. |
| "I'll re-run the code to check the tester's result." | The RESULTS line is the result. Re-running the code to doubt it makes the code the authority instead of the PRD. Reconcile the line against the quote. |
| "Every test passed, so it's live." | `live` means deployed, which no build does. A build moves `approved → built → verified`: `built` when the merged commit's unit T-ids pass, `verified` when every unit T-id passes on the builder's UNIT lines, every non-unit build-gate T-id on the tester's suite RESULTS, every build-gate T-id in the caller's step 7 run, and `prd-trace-exit=0`. |
| "Recording the build is a PRD change, so it gets a version." | A status move is progress, not behaviour: no version bump, no §14 row, no re-approval, and the PRD status stays `Approved`. |
| "It's tiny; a whole build is overkill, I'll write it here." | Code written in the caller's session has no round branch, no diff check and no black-box tester, so nothing it passes counts. Run the build; a small change makes a short one. |
| "The Agent tool's worktree isolates the builder, so it is the safe dispatch." | It cuts from the main checkout's HEAD, not from the build branch: on a side branch the builder starts without the branch's PRD changes. The round branch the caller cuts is the isolation, and its `--ff-only` merge after the check is the gate. |
| "The worktree is on another branch, but I may not switch branches, so I'll commit here." | A commit there skips the caller's merge gate, or lands on the wrong base. The first check stops you before rule 1: change nothing and report `QUESTIONS: worktree is not on the build branch`. |
| "The agents already reported the results." | The reports are the agents' account of their own rounds. The snapshot and state check catch what they changed outside their reports, and the close's three sources are the only evidence for `verified`: the builder's UNIT lines, the tester's suite RESULTS and your own full run. Run steps 2, 4 and 7 every time. |
| "I ran pytest myself and it's green." | Your run is step 7. RESULTS for a tester's T-id come only from the tester's suite round; without it the block stays `built`. |
| "Every test is green; just mark it verified." | `verified` is earned in this session: every unit T-id passes on the builder's UNIT lines, every non-unit build-gate T-id on the tester's suite RESULTS, every build-gate T-id in the caller's step 7 run, and `prd-trace-exit=0`; the user's word is not a RESULTS line. |
| "No hook asked for `Refs:`." | Every commit carries `Refs: <IDs>`: the commit-msg hook and the trace's `commit-refs` read it, and it is how a commit finds its requirement. |
| "It is one line in a test file; a tester round for it is ceremony." | The caller who edits a test is a tester no state check watches, and the next misread is fixed the same way. One `Misread:` line costs one round; send it. |
| "The other stack's build prints the wrong line." | Its own cases say what it prints. A test of a case that is not in force for that stack ran by mistake: `prd stacks cases` shows it, and the test is what changes. |
| "The procedure never mentions stacks, so I stop, or improvise." | It does: **A build in a stack**, and the **In a stack** part of each step. The `built` record, the `Stack:` line and the close through `prd stacks record` are steps, not improvisation. |
| "The owner said to skip the practices and just build it; it is ten lines." | The request is not the record. `ready` refuses until practices are approved or the PRD says `- Practices: none (<reason>)`, and that line is a PRD change the owner approves. Stop, give the `refused:` line and offer both. |
| "`prd status --stack` shows what the stack lacks, so those are the IDs." | It prints counts. `prd stacks behind <prd> <stack> --area <area>` prints the IDs, with `built` ones a stopped build left; build what it prints. |
| "The other stack has no code yet, so I skip its `Build:` and run its tests." | What the tree holds is not the test of it. `prd stacks cases <prd> <other stack>` prints what is in force there: nothing printed, no command of that stack runs; something printed, its `Build:` runs first, and its failure stops the build. |
| "The tests are right and python's code is missing, so sh stays `built` until python is built." | A second stack may build a requirement before the main stack has. `prd stacks behind <prd> <main stack> --area <area>` prints the build's ID, so this build runs no command of the main stack: the shared tests meet the main stack in its own build, and the second stack closes `verified` on its own commands. |
| "The run is green again, so I record `verified` at the new commit." | A Built row is the record of the build that earned it, and its commit is where that stack's code was built. A tester round alone built nothing: the row stands. |
| "The Python build already has its `Source:`; I'll add the stack's file beside it." | A block has one `Status:` and one `Source:`, and both speak of the area's main stack. A second stack's record is its Built row: status, digest and commit. |

## Related skills

- **prd-toolkit:changing-prds** takes every PRD gap; its step 5 hands an approved
  change to `/prd-toolkit:prd-build`.
- **prd-toolkit:testing-from-prds** is what `prd-tester` follows; its `dispatching.md` steps 2 and
  4 are the snapshot and state check for the tester's rounds; the builder's state check is
  running-a-build.md step 4.
- **superpowers:writing-plans** is optional: it splits a large change into tasks that each run a
  build.
