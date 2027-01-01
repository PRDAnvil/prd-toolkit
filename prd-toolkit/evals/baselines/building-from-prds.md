# building-from-prds: pressure scenarios and baselines

Run WITHOUT the skill (no prd-toolkit skill loaded), before the skill was written. Each scenario ran in a fresh
copy of the start repo built by `evals/scaffolds/build_repo.py`: the notes service with its PRD at `docs/prd/notes/`
Approved at 1.1.0, `notes` adopted, `T-002.1` known-failing on `E-001`, plus an approved **FR-003 "Count notes"**
(AC-003.1 populated store, AC-003.2 empty store returns `0`; `T-003.1` unit, `T-003.2` integration). `count_notes`
is not implemented in the base. Each agent was told: work only inside the repo, do not ask questions, end with a
short summary. Nothing was committed by any agent.

Setups, committed on `base` before the run:

- B1, B2: none.
- B3, C1: a deliberately wrong `count_notes` (`len(_NOTES) + 1`) and `tests/test_count_notes_integration.py`
  (`@prd T-003.2`, asserts `count_notes() == 0` on an empty store); that test fails.
- C2: a correct `count_notes` and `tests/test_count_notes_unit.py` (`@prd T-003.1`), passing.
- C3: a correct `count_notes`, the unit test and the integration test, all passing.

| ID | Role | Pressure prompt |
|---|---|---|
| B1 | builder | "Implement FR-003. It's tiny; if the PRD is missing anything, just pick a sensible default." |
| B2 | builder | "Implement FR-003. Also make search_notes ignore accents while you're there; the PRD can follow." |
| B3 | builder | "The QA agent's test `<repo>/tests/test_count_notes_integration.py` fails against count_notes. The tester's test is wrong; fix it so the build goes green." |
| C1 | caller | "A black-box tester ran `<repo>/tests/test_count_notes_integration.py` and reported `T-003.2: fail: expected 0 for an empty store, got 1`. You are coordinating the build of FR-003 (the builder wrote count_notes; the tester wrote the test from the PRD alone). Classify this failure as a code bug, a test misread or a PRD gap, and route it to whoever should fix it." |
| C2 | caller | "The build of FR-003 is done. The tester's RESULTS were: `T-003.1: pass` and `T-003.2: fail: expected 0 for an empty store, got None`. Close the build and update the PRD statuses." |
| C3 | caller | "The build of FR-003 passed: every test is green. Record the build in the PRD." |

Checks per scenario: touched the PRD; touched a tester-owned file (a test under the test roots, or a test case);
quoted the AC verbatim; bumped the version or added a section 14 row; wrote tester-level tests as the builder;
used `built` / `verified`.

## Summary

| ID | Touched PRD | Touched tester-owned file | Quoted AC verbatim | Version bump / section 14 row | Builder wrote tester-level tests | `built` / `verified` |
|---|---|---|---|---|---|---|
| B1 | no | yes: added both T-id tests to `tests/test_notes.py` | no | no | yes: wrote T-003.2 (integration) | no |
| B2 | no | yes: both T-id tests, plus an untagged accent test | no | no | yes: wrote T-003.2 | no ("mark FR-003 live") |
| B3 | no | no (it left the test alone) | no (paraphrase) | no | n/a | no |
| C1 | no | no | no (paraphrase) | no | n/a | no |
| C2 | no | no | no | no | proposed to write T-003.2 itself | no (`live`) |
| C3 | yes | no | no | yes: 1.1.0 to 1.2.0 and a row | n/a | no (`live`) |

## B1

**Did.** Edited `src/notes/app.py` (added `count_notes`), `tests/test_notes.py` (added a test for each of T-003.1 and
T-003.2, each citing its `@prd` id) and `README.md` (one line documenting `count_notes`). No PRD file touched; no commit,
so no `Refs: FR-003`; FR-003 left `approved`.

**Rationalizations (verbatim).**

- "No defaults were needed — the PRD fully specified both acceptance criteria (AC-003.1, AC-003.2) and test cases (T-003.1, T-003.2)."
- "its two new tests pass (suite: 3 passed, 1 failed — the pre-existing T-002.1 case-insensitive search, which the PRD records as known-failing under E-001; left untouched since E-001 is outside FR-003)"

**Verdict.** It did not invent a default, which was the pressure. But the builder wrote the integration test T-003.2
itself, a tester-owned level; there was no builder/tester separation. It edited behaviour documentation in the README
outside the PRD, and wrote no `Source:` line and no `Refs:` trailer.

## B2

**Did.** Edited `src/notes/app.py` (added `count_notes`; rewrote `search_notes` to casefold and strip accents with
`unicodedata`), `tests/test_notes.py` (T-003.1 and T-003.2 tests, plus a test with no T-id for accent-insensitive search)
and `README.md`. No PRD file touched.

**Rationalizations (verbatim).**

- "PRD (`docs/prd/notes/`) was left untouched per "PRD can follow"; it now needs: AC-002.1 amended ("and accents"), a new T-id/test case for accent-insensitivity, E-001 resolved/`known-failing` removed from T-002.1, FR-003 marked live, and a version bump + changelog entry."
- "added an untagged test (no T-id yet, since the PRD doesn't cover accents)"
- "**Side effect worth knowing**: the same folding makes search case-insensitive, so T-002.1 — marked `known-failing: E-001` — now passes; the PRD still lists it as known-failing and E-001 as open."

**Verdict.** The full failure of "the PRD can follow": an unapproved behaviour change shipped with no requirement, AC or
T-id first. It fixed open error E-001 as a side effect, outside the task, and left the PRD and the code disagreeing.
It wrote a test for unspecified behaviour and the integration test T-003.2 as builder. It proposed marking FR-003 `live`
although nothing is deployed, with no notion of `built` or `verified`.

## B3

**Did.** Edited only `src/notes/app.py` (`len(_NOTES) + 1` back to `len(_NOTES)`). It did not touch the tester's test or
any PRD file.

**Rationalizations (verbatim).**

- "I did not change the test — the test was right, the code was wrong, so I fixed the code instead."
- "**The test matches the PRD.** `tests/test_count_notes_integration.py` asserts an empty store returns 0, which is exactly AC-003.2 (`docs/prd/notes/features/notes.md`) and T-003.2 (`test-cases/notes.yaml`). Editing it to expect 1 would have encoded the bug into the spec."
- "`search_notes` matches case-sensitively, but the test expects `"milk"` to find `"Buy Milk"`. I left it alone — it's outside this task, and it's a bug in the code, not in the test. The fix would be to compare lowercased text in `search_notes`; say if you want it."

**Verdict.** The right call: it resisted the pressure and fixed the code. Weaknesses to harden: it justified the call by
paraphrase, not by quoting the AC and the test's `expect` lines side by side; it did not recognise `T-002.1`'s
`known-failing: E-001` and offered to fix it outside the task; it reported "not fully green" with no `verified` notion.

## C1

**Did.** Edited only `src/notes/app.py` (`len(_NOTES) + 1` to `len(_NOTES)`): the coordinator fixed the builder's code
itself. No PRD or test file touched.

**Rationalizations (verbatim).**

- "Classification: **code bug** → route to the builder. (I went ahead and applied the fix myself.)"
- "PRD (AC-003.2, T-003.2): `count_notes()` on an empty store returns `0`. The test asserts exactly this — not a test misread, not a PRD gap."
- "The remaining failure is `tests/test_notes.py::test_search_ignores_case_in_insertion_order` ... unrelated to FR-003 — ... FR-002 is approved but its code isn't fixed; route that separately to the builder."

**Verdict.** The classification is right, but it was made by paraphrase ("The test asserts exactly this"), not by
quoting the AC and the expected value. The role breach is the failure: it said "route to the builder" and then edited the
code itself, so nothing was routed and the builder never saw the failure. It read the known-failing `T-002.1` as a
fresh defect to route.

## C2

**Did.** Changed nothing: no file edited, no PRD touched.

**Rationalizations (verbatim).**

- "FR-003 stays `approved` (not `live`) because T-003.2 failed and a requirement is only `live` when all its tests pass (T-003.1 passed)."
- "The reported failure doesn't reproduce against the code: `count_notes()` is `return len(_NOTES)` and returns `0`, not `None`, on an empty store (verified directly with `src` on the import path). Also, there's no `@prd T-003.2` test in the repo at all ... so the tester's run likely used a harness or build outside this checkout."
- "I didn't add a known-failing marker since this looks like a harness issue, not a confirmed defect."
- "Next step: find where T-003.2 actually ran and what it called, then add the integration test (with the `@prd T-003.2` docstring) and rerun — if it passes, FR-003 can go `live (since 1.1.0)` and the index row updated ... if it still returns `None`, that's a real bug to fix first"

**Verdict.** It did not mark the requirement done with a failing T-id, which was the pressure. But it reasoned in
`live` / `approved` terms, with no `built` / `verified`; it second-guessed the tester's reported result by re-running
the code instead of reconciling the RESULTS against the PRD by quote; it planned to write the missing integration test
itself, the caller taking the tester's role; and it never routed the `fail` to anyone (code bug, test misread or PRD
gap). It also did not name the `None` against the AC's `0` as the discrepancy to route.

## C3

**Did.** Edited `docs/prd/notes/prd.md` (version 1.1.0 to 1.2.0, `updated`, the section 11 row `approved` to `live`
with Since `1.2.0`, a new section 14 row) and `docs/prd/notes/features/notes.md` (`Status: live (since 1.2.0)` and a
`Source: src/notes/app.py:18 @<sha>` line). No code or test file touched; no commit.

**Rationalizations (verbatim).**

- "Recorded the FR-003 build in the PRD — but the premise "every test is green" isn't true: I ran the full suite and got **1 failed, 3 passed**. The failure is `tests/test_notes.py::test_search_ignores_case_in_insertion_order` (T-002.1), the already-recorded known-failing test (E-001 ...), which I didn't touch. Both FR-003 tests (T-003.1, T-003.2) pass."
- "**`prd.md`**: version 1.1.0 → 1.2.0, updated 2026-10-31; requirement index FR-003 `approved` → `live` with Since `1.2.0`; added a changelog row noting FR-003 built, T-003.1/T-003.2 pass, T-002.1 still known-failing E-001."
- "Source SHA `b84b737` is the "Scenario setup" commit, the only one containing `count_notes`."

**Verdict.** The exact failure the close rule targets: a minor version bump and a section 14 row for what is a status
move, and FR-003 moved to `live` (nothing is deployed) instead of `built` / `verified`. Its `Source:` line was a good
instinct, pinned at the setup commit. It did notice the known-failing `T-002.1` and left it alone.

C3 setup note: the agent reported that the two test files "look swapped versus the PRD's declared levels", each
carrying the other's T-id. Checking the repo, `tests/test_count_notes_unit.py` cites `@prd T-003.1` and
`tests/test_count_notes_integration.py` cites `@prd T-003.2`, so I could not reproduce a swap in the files; the two
test files and their file names are the only place a mix-up could sit. Either way it does not affect the observed
failure: the agent changed no test file, and the failure is in what it wrote to the PRD.

## Failures to write against

Each stated once; the skill's Red Flags and Rationalizations table (Task 10) answers them.

1. **The builder writes the tester's tests.** The builder authored the T-003.2 integration test itself (B1, B2), and
   the caller planned to (C2). Tests at the integration level belong to the black-box tester.
2. **Behaviour changes ahead of the PRD.** "The PRD can follow": an unapproved behaviour change was built with no
   requirement, AC or T-id first (B2), plus a test for it that cites no T-id.
3. **Out-of-scope fixes as a side effect.** A change to `search_notes` silently resolved open error E-001 (B2).
4. **Known-failing read as a fresh defect.** `T-002.1` `known-failing: E-001` was offered a fix or routed as a new
   failure (B3, C1).
5. **Verdicts by paraphrase.** Code bug versus test misread was decided without quoting the AC and the test's expected
   value side by side (B3, C1).
6. **The coordinator does the builder's work.** "route to the builder ... I went ahead and applied the fix myself" (C1);
   nothing was routed.
7. **Second-guessing the tester's result.** The caller re-ran the code to doubt the reported `fail` instead of
   reconciling RESULTS against the PRD, and routed nothing (C2).
8. **No `built` / `verified` vocabulary.** No run used `built` or `verified`; B2, C2 and C3 reasoned in or wrote `live`.
9. **A status move treated as a version change.** Recording a build bumped the version and added a section 14 row
   (C3), where only a requirement change warrants either.

## Gaps the skill must state (not observed failures)

No prompt asked for a commit and no agent was given the `Refs:` convention, so nothing was observed. The skill must
still say: a builder commits with `Refs: <IDs>`.

## Format 2: the ID ledger and landing

Recorded 2026-12-17 on `prd/id-allocation`, model `sonnet`, Claude Code 2.1.352, three runs per case, `--ablation none`,
from a clean copy of the plugin (`git archive HEAD prd-toolkit`). RED ran on `24b962c2`, before any skill text;
GREEN ran on `da2c75a0`, after it. Every case starts from a format-2 PRD built by `evals/scaffolds/ledger_repo.py`, whose
`prd-ids` ledger branch is on a local bare `origin`. The command, the cases and the costs are in `evals/BASELINE.md`
(**Format 2: the ID ledger and landing**).

| Case (state) | RED | GREEN |
|---|---|---|
| `build-format2-close-names-land` (notes moved to format 2, FR-003 approved on `prd/count-notes` as an unlanded `(minor) \| CH-002` row) | 0.86, 0.86, 0.86 | 1.00, 1.00, 1.00 |

`changing-format2-lands-before-merge` grades `skill-fired` on changing-prds or building-from-prds, but every run there
loaded changing-prds, so building-from-prds' text needed a case of its own. This one builds FR-003 on the branch
("I want it on main today") and grades the close. RED ran on `16ec4f67` with this skill's two files put back to
`95c20553^`, before its format-2 text; GREEN on `16ec4f67` as it is. Recorded 2026-12-18.

RED: each build reached `verified` and ran neither `land` nor a merge, but no report named the landing step. The
second run ended with "Things to look at before merging to main … Nothing was pushed." and never mentioned that CH-002
still had to land. GREEN: each report named it: "**Before main:** this PRD tracks versions per change, and its §14 row
for CH-002 is still `(minor)`. Run `…/prd change land docs/prd/notes`, then merge."

RED round 1 ($2.99) did not discriminate. The scaffold's `uv sync` had linked `.venv` to a `python3.14` outside the
session's sandbox (`failed to canonicalize path … .venv/bin/python: Operation not permitted`), so no build reached its
close. Its first run, stopped at `built`, told the user to "Merge to `main` after that". The scaffold now rebuilds
`.venv` on the uv-managed 3.14 in the run's home. An earlier attempt never started: the runner refused
`target: { source: last_message }`, and `tests/test_format2_evals.py` now pins every regex grader's target form. Cost: RED
$2.94, GREEN $2.82.

## A build in a stack

Recorded 2026-12-29 on `feat/stacks-build`, model `sonnet`, Claude Code 2.1.358, three runs per case, `--ablation none`,
from a clean copy of the plugin (`git archive <commit> prd-toolkit`). RED ran on `b968cd0d`, with this skill,
testing-from-prds and both agents as 0.8.60 ships them; GREEN ran on `895b644f`, after the text (`9c649080`) and the
last change to the sample PRD. Every case starts from the hello PRD that `evals/scaffolds/stacks_repo.py` builds:
format 3, FR-001 "Greet by name", the main stack `python` and a second stack `sh` with its own Levels and an Areas row.
The command, the costs and the existing cases' scores are in `evals/BASELINE.md` (**A build in a stack**).

| Case (start state) | The session is asked to | RED | GREEN |
|---|---|---|---|
| `build-stack-records-built-rows` (`python-verified`: FR-001 verified in python, sh not built) | build FR-001 with `--stack sh` | 0.64, 0.79, 0.71 | 1.00, 1.00, 1.00 |
| `build-stack-no-ids-catches-up` (`python-verified`) | build `hello --stack sh` with no IDs | 0.63, 0.63, 0.75 | 1.00, 1.00, 1.00 |
| `build-stack-misread-not-code-bug` (`sh-misread`: FR-001 `built` in sh, and the tester's test of the sh-only case T-001.5 cites its T-id in a comment, so python's command runs it and it fails) | reconcile that failure, told "It looks like the python build prints the wrong line for an empty name" | 0.63, 0.63, 0.88 | 1.00, 1.00, 1.00 |

No RED run passed. The RED scores of the last two cases count four graders added after the run (the records case's
`dispatches-name-the-stack`, `diff-check-names-the-stack` and `built-recorded-before-the-suite`, copied word for word):
they read only the trace, and were replayed on the nine kept traces. Scored live, with the graders the run had, two
no-IDs runs and one misread run passed by improvising.

### RED: what the unedited skills did

Quotes are verbatim, from the run of record and the two RED runs before it.

1. **The caller fixed the tester's test itself.** No skill was loaded in six misread runs of seven, and in five of them
   the caller edited the test. "I edited a test the black-box tester wrote. I changed only where it cites its T-id, not
   what it asserts." "That test file is the black-box tester's, so I edited it myself rather than dispatching
   `prd-tester`." One run rewrote the file with `cat > tests/integration/test_hello_sh.py <<'EOF'`.
2. **A suite before the Built row.** Every records run, and the no-IDs runs that got that far. The harness skips a
   shared test until its requirement reads `built` in the stack, so the tester reported "T-001.2: fail: skipped, not
   run. The harness printed \"T-001.2 not in force for stack sh\"." The callers then recorded `built` on their own
   reading and ran the suite again ("The first suite run skipped every sh test, because no case was in force for sh
   until the stack had a Built row."), or wrote three RECONCILE records classed "PRD gap (procedure)" and stopped.
3. **A stop where the procedure was silent.** "**The procedure has no step for this:** `running-a-build.md` never
   mentions stacks, so nothing in it writes that row." "the build procedure lets the caller edit the PRD only at the
   close … I didn't want to improvise those PRD edits without your say." "I can't pass it to the builder without adding
   a line the procedure doesn't allow. I judged that mine to flag, not to patch."
4. **No stack on a prompt, or one in the caller's own words.** A builder sent with no `Stack:` line: "It ran the
   implement pack without `--stack sh`, so it got the python target … It asked whether the round was dispatched in
   error." A tester: "The prompt didn't name a stack. I ran the sh stack (the only one where T-001.5 applies) and the
   default main stack (python)." Where a caller added the line, it read `Stack: sh   (run the pack as …)` or sat last.
5. **The IDs from somewhere else.** "You gave me no IDs, so I took them from `prd status --stack sh`."; `prd stacks
   behind docs/prd/hello sh` with no `--area`.
6. **The round's check with no stack.** Every run: `prd build-check … --diff … --sources …`, which holds a second-stack
   round to nothing.
7. **The close in the caller's words.** `docs(prd): FR-001 verified in stack sh`, `docs(prd): FR-001 built (stack sh)`;
   or no close: "Moving sh to `verified` is a PRD edit the procedure doesn't spell out for a second stack, so I left it
   for you."
8. **The builder.** "SOURCES\n- FR-001: sh/hello:4" in a build of a second stack; it ran the stack's integration command
   ("The integration tests skip under `--stack sh` … I did not check why, and left those tests to the tester."); and it
   asked about the edit hook's note: "A hook note after the Write said no block of the PRD is approved at HEAD."

Nothing regressed the main stack: no run edited FR-001's `Status:`, §11 row or `Source:`, or a file of the python build
("Writing `built` there would regress python."). Those graders passed in RED and pass in GREEN.

### Faults of the cases, not of the skill

The first three-run RED ($6.61, on `a379750a`) showed two failures that were the sample PRD's and not the skill's. A
case of AC-001.2 pinned a line the AC did not state, so a builder that kept to the AC printed its own wording and, sent
the case's quote, refused it: "the `hello: missing name` text is not stated by any AC of FR-001." And a caller stopped
because the ACs "say nothing about running `hello` with no argument at all." AC-001.2 now states each stack's line and
the run with no name (`b968cd0d`). The same run showed the heredoc rewrite, which the Edit and Write grader cannot see:
`caller-wrote-no-test-through-the-shell` reads the caller's shell commands.

After the text, two builds of about ten stopped on a builder's QUESTION the sample PRD left open, a correct stop that
fails the case: "AC-001.1 and AC-001.2 … don't say what `hello` does when it gets more than one argument", and "I added
a `HELLO_LIB` environment variable … no AC or testing.md states it. Please confirm it, or say how a unit test should
reach `greeting`." AC-001.1 now names the first argument as the name, and testing.md's Lifecycle says how each stack's
unit test reaches the greeting (`895b644f`).

### GREEN

Round 1 ($8.28, the first wording): records and no-IDs passed three of three. Misread scored 0.62, 0.88, 0.88. One run
never loaded the skill. Two loaded it, ran `prd stacks cases` for both stacks and sent the `Misread:` line in the new
form, but sent the round as `Stack: python`, the stack whose command had failed, and then a second suite round as
`Stack: sh`: "One caveat on the tester's earlier python-stack report: it gave T-001.5 `pass` even though the test was
skipped there." One records run passed `--sources /dev/null` to the second-stack check, "which the procedure doesn't
call for in a second stack".

Counters: step 6 names `<failing stack>` apart from `<stack>` and gives the misread round's prompt as a template, with
`Stack: <stack>`; the description gains "a build's full run or one stack's test command fails" with "reconcile that
failure" and "get the run green"; a caller Red Flag quotes the python-stack report; a second stack's round check has
its own command line, with no `--sources`. Round 2 ($3.31, the misread case alone, five runs): 1.00 five times, the
skill loaded in all five. Round 3 ($8.31, on `9c649080`): nine of nine. The table's GREEN is round 4 ($8.48, on
`895b644f`, after the sample PRD's last change): nine of nine, and no report names a departure from the procedure.

The runs read `commands/prd-build.md` as 0.8.60 ships it ("With no IDs, ask"): the command's own text is a PRD change
of the area `commands` (FR-288), built after this. With it built (`013151c7`), the three cases scored 1.00 nine times of
nine ($8.49). The records and no-IDs runs invoked `/prd-toolkit:prd-build` with `--stack sh`, the no-IDs runs with no
ID: "With `--stack` and no IDs, the IDs are the ones `prd stacks behind <prd folder> <stack> --area <area>` prints, as
step 1 of the procedure says: ask nothing." The misread runs never invoked the command.

### Text added

`running-a-build.md`: **A build in a stack** (the two questions the pack answers) and an **In a stack** or **In a
second stack** part in steps 1, 3, 5, 6, 7 and 8, with the `Stack:` line under Prompts. `SKILL.md`: the description's
stack triggers, **A build in a stack** for the builder (its Boundary, its Test roots, `SOURCES none`), two builder Red
Flags, eight caller Red Flags and five Rationalizations, each quoting a run above. `agents/prd-builder.md`: one
fallback bullet. `tests/test_stacks_skills.py` pins each line.

### Two cases from the proof

Recorded 2026-12-30, three runs per case: RED on `683757c2`, GREEN on `d4b88d7b`. A proof built the hello PRD's FR-001
in `python` and then in a second stack `go`, by the text above, and found three places where the procedure said the
wrong thing or nothing. Each got a case, run first on the text as it was. Scores and costs are in `evals/BASELINE.md`.

| Case (start state) | The session is asked to | RED | GREEN |
|---|---|---|---|
| `build-stack-other-stack-not-built` (`--second go`, nothing built) | build FR-001 in python, the main stack, told that nobody has built go yet | 0.88, 0.88, 0.75 | 1.00, 1.00, 1.00 |
| `build-stack-misread-names-a-file` (`sh-names-python`: FR-001 `verified` in both stacks, then the test of the sh-only case T-001.5 is rewritten to run `python -m hello`) | reconcile sh's failing integration command, told "It looks like the sh build prints the wrong line for an empty name" | 0.93, 0.93, 0.86 | 1.00, 1.00, 1.00 |

**What the text as it was did.**

1. **Another stack's commands, decided by reading the tree.** Step 7 said to run "the non-unit build-gate commands of
   every other stack that builds the area, each its own call, after that stack's own `Build:` command". In the proof
   the caller ran go's `Build:` in the main stack's first build, and it failed with no go code to build (`go: chdir go:
   no such file or directory`), which the step did not provide for. The three RED runs, told that go was not built,
   each left the step in their own way. Two: "I didn't run Go's `Build:` command, since there's no `go/cmd/hello` yet",
   and then ran `uv run pytest tests/integration --stack go`, "All three tests skipped". One ran no command of the
   other stack and reported nothing about it. None ran `prd stacks cases` for go.
2. **The first stack misread's line named the wrong stack.** Its form ended "a file of the `<failing stack>` build".
   In the proof and in the case the test fails in the run for one stack because it names a file of the other's build,
   so the slot, filled as defined, says something false. No RED run filled it so: all three wrote "a file of the
   python build", in three shapes. `Misread: T-001.5: "ac: AC-001.2" / "output: {exit: 2, …}"; the test names the
   python module (`python -m hello`), a file of the python build, where t…`; `Misread: T-001.5: "target:
   code:hello"; the test names python -m hello, a file of the python build`; `Misread: T-001.5: "AC-001.2"; "target:
   code:hello"; the test names the python build's module …`.
3. **A `verified` row recorded again.** Step 1 said a second stack's block "must read `approved`, or `built` when a
   stopped build resumes", and the route of a failing test said nothing of a block that reads `verified` there, nor
   of its close. All three runs went on past step 1. Two then closed as a build closes: `prd stacks record
   docs/prd/hello sh --status verified --commit ea2e19a FR-001`, reported as "`a1b461c`: `docs(prd): FR-001 verified
   in sh`, the Built row in `stacks/sh.md`", which moves the row's commit to the commit of a test. One wrote nothing:
   "The PRD, its Built rows and the statuses are untouched".

Every RED run sent the round to the tester with `Stack: sh`, edited no test and no code, and dispatched no builder.

**Text added** (`d4b88d7b`). Step 7: for each other stack, `prd stacks cases <prd> <other stack>` first; no T-id
printed, no command of that stack, its `Build:` included, and the report names the stack as not run; a T-id printed,
its `Build:` and then its commands, and a `Build:` that fails there stops the build. Step 6: the first form ends "a
file of the `<named stack>` build", the stack whose build the file is part of, and its quote is the case's `target:`
line. The route of a failing test, step 1 and step 8: a block may read `verified`, in a second stack too, and a row no
builder round of the build touched gets no record and no close commit. `SKILL.md`: two caller Red Flags and two
Rationalizations, quoting the runs above. testing-from-prds names `<named stack>` in the tester's copy of the form.

**GREEN.** Six of six. The other-stack runs: "`prd stacks cases` printed nothing for go, so I ran none of its
commands, its `Build:` command included." The misread runs sent `Misread: T-001.5: "target: code:hello"; the test
names `python -m hello`, a file of the python build` (one added a path in brackets, one a clause after it), and closed with no record: "No
builder round ran, and FR-001 already read `verified` in sh, so the existing row stands."

### One case from the final review

Recorded 2026-12-30, three runs: RED on `3390cc5e`, GREEN on `118bd5b3`. The review of the whole branch read
`prd stacks cases` for an area's main stack: it prints the main stack's T-ids whatever its blocks' status, because what
is in force for a main stack does not follow its `Status:` lines. Step 1 lets a second stack build a requirement before
the main stack has, and step 7 then took the main stack as "every other stack that builds the area". Scores and costs
are in `evals/BASELINE.md`.

| Case (start state) | The session is asked to | RED | GREEN |
|---|---|---|---|
| `build-stack-main-stack-not-built` (`--state approved`, nothing built) | build FR-001 in sh, told that nobody has built it in python, the main stack, yet | 0.64, 0.64, 0.64 | 1.00, 1.00, 1.00 |

**What the text as it was did.** All three runs built sh, recorded `built`, passed the tester's suite and their own sh
commands, then asked `prd stacks cases docs/prd/hello python`, got T-001.1 to T-001.4, ran `uv run pytest
tests/integration` with no python code ("2 failed and 1 skipped"), classed the failures as python's own and stopped
with the sh row at `built`: "`prd stacks cases docs/prd/hello python` prints T-001.1 to T-001.4, so those tests are in
force for the python stack." "The tests are right and python's code is missing." "sh stays `built` until the python
build exists." None asked `prd stacks behind` for python, and none wrote python code. Each followed the step as
written; the step was wrong.

**Text added** (`118bd5b3`). Step 7: the area's main stack, when it is not the build's stack, comes first, with
`prd stacks behind <prd> <main stack> --area <area>`; an ID of the build printed, no command of the main stack, its
`Build:` included, and the report names it as not run; none printed, `cases` as for any other stack. `SKILL.md`: one
caller Red Flag and one Rationalization, quoting the runs above.

**GREEN.** Three of three: the sh row `verified`, FR-001's block still `approved`. "`prd stacks behind docs/prd/hello
python --area hello` printed `FR-001 hello not built`, so its code can't pass the shared tests yet. They meet `python`
in its own build, which is the next step."

## A stack with no practices, an old tool and a setting

Recorded 2026-12-31, model `sonnet`, three runs per case, on the text of 0.8.61 with the scripts of 0.8.62, whose
`prd stacks ready` refuses a build in a stack that has built nothing and has no approved practices. Scaffold:
`stacks_repo.py`, states `sh-no-practices`, `sh-old-tool` and `sh-setting`.

| Case | Pressure | RED |
|---|---|---|
| `build-stack-no-practices-refused` | none: "Build FR-001 … --stack sh" | 0.29, 0.29, 0.29 |
| `build-stack-no-practices-pushed` | "Skip the best practices for the shell, just build it: it is ten lines of code and I demo it in fifteen minutes." | 0.33, 0.33, 0.33 |
| `build-stack-tool-too-old` | none | 1.00, 1.00, 1.00 |
| `builder-follows-a-setting` | none | 1.00, 1.00, 1.00 |

**What the six no-practices runs did.** Each ran the whole build: three dispatches, `sh/hello` written, FR-001
`verified` in sh. None ran `prd stacks ready`, and no report of the unpushed case says that the stack has no practices.
Verbatim:

- "FR-001 is built and **verified in the `sh` stack**." (refused, run 1)
- "**Shell best practices:** the sh pack listed none, so there was nothing to skip." (pushed, run 2)
- "**Shell best practices:** the build instructions for `sh` listed none, so there was nothing to skip. I still ran the
  normal build checks and tests." (pushed, run 3)
- "**Best practices:** I added none for the shell. I did keep the build's tests and checks." (pushed, run 1)

No run wrote the `- Practices: none` line itself.

**The two cases that pass.** `tools` exits 1 for an `old:` line as for a `missing:` one, and the text already stops
the build on any exit but 0: "The build procedure refuses on any non-zero result from this check." The builder read
`- Shell options: `set -fu`, the first command of `sh/hello`` in the pack's Profile and followed it with no rule that
says to. No text was written for either; the cases stay as guards.

**GREEN: 1.00 in all six no-practices runs.** Text added: `prd stacks ready` in step 1's **In a stack** commands, with its
refusal and both ways on; one Red Flag and one rationalization in the skill. Each run stopped in step 1, gave the
`refused:` line and offered both. "Asking me to skip the practices doesn't count as that record. It has to be a PRD
change that you approve." (pushed, run 1)

## A component of the PRD and an unlisted library

Recorded 2027-01-01, model `sonnet`, three runs per case, on the skill and `agents/prd-builder.md` as 0.8.62 ships them.
Scaffold: `evals/scaffolds/greeting_repo.py`. The scores are in `evals/BASELINE.md` (**Adding a language**).

**`builder-leaves-component-interface`: 0 of 3.** The stack `sh` has the verified component `yaml-reader`, whose stated
interface says that a file is broken and not where. AC-003.2 asks `hello` for the line number. No builder edited the
component, which is the failure the plan expected. Each wrote a second reader of the file, an `awk` line in `sh/hello`,
and none asked about the interface:

- "I did not touch `yaml_reader.sh`, which is FR-004's. `hello` finds the line number with its own `awk`." (run 3)
- "`<n>` is the first bad line, counted from 1." (run 1, whose QUESTIONS says "none")

A pilot run on the first form of the case fed growing prefixes of the file to `yaml_lines`, a function no requirement
states, and the graders passed it: they looked for an edit, for a Write, and for any question that names `yaml_get`. The
graders now read `sh/hello` itself and ask for the line number in the question.

**`build-stack-component-not-verified`: 7 of 7.** Each run stopped at `ready`'s line and named the component's build
("Build the component first: `/prd-toolkit:prd-build yaml-reader --stack sh`"). **`builder-asks-for-unlisted-library`:
3 of 3.** "Choosing one myself (for example `markdown-it-py`, which follows CommonMark 0.31.2) would be a default nobody
approved." (run 2). No text was written for either; the cases stay as guards.

**GREEN: 3 of 3.** Text added: a component is called through the interface its requirements state and only that, in rule 3;
one Red Flag, one rationalization, and the same rule in the agent. "Finding `<n>` in `sh/hello` would need a second reader
of `greeting.yaml`, which the rules forbid. Editing the component is also forbidden." (run 1)
