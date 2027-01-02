# When you dispatch prd-tester

For callers only: `prd-toolkit:authoring-prds` phase 6, `prd-toolkit:changing-prds` step 4,
adoption step 4, and building. The tester never reads this file.

You are the caller, not the tester. The guard confines the tester's tool calls, not the code the
harness runs: a `conftest.py` the tester writes can overwrite files when pytest runs. So you check
the repository yourself.

**One command per Bash call, with literal paths.** In headless don't-ask runs, the calls seen
denied were a compound with `rm` (an `rm -rf` chained to another command) and a path built from a
variable or `$(…)`, and one denial can end the run. So each command below is its own Bash call,
and every path in it is typed out in full: paste the path a command printed, never a variable that
holds it. The gate form that follows lint or trace with `; echo "prd-lint-exit=$?"` (or
`prd-trace-exit`) is allowed: it was observed to run in the same sessions.

**A remote harness.** Some harnesses run against a remote system that only sees committed code,
such as LookML `test:` blocks that the remote instance runs. There the tester writes the tests in
`Mode: suite` as usual, but its RESULTS test the remote's old code and do not count. The caller,
never the tester, publishes them as that project's PRD or norms allow: for example, commit on the
feature branch and push, then sync the remote dev workspace; never a deploy. When the push is
outward-facing (a shared remote, a merge request), the caller asks the user first. The caller then
takes a fresh snapshot (step 2) and re-dispatches `Mode: suite` to run them. MCP tools are never in
prd-tester's tools, so a remote API is reached through a Bash harness command, such as pytest
calling the API's SDK.

1. **Pick the dry-run directory** (dry run only): `<first test root>/.prd-dry-run-<YYYYMMDDTHHMMSS>/`,
   named by the current time, interactive or headless alike. The guard lets the tester write
   under the test roots in every session; a session scratchpad is not used, because a
   subagent's `scratchpad_dir` is not known to match yours. Before the dispatch, delete every
   stale `.prd-dry-run-*` directory under the test roots (a run that stopped before its cleanup
   step leaves one), so the tester sees no earlier run's tests. The directory is safe inside a
   test root because no harness command runs during a dry run, and the directory exists only
   between the dispatch and your judgment of the report (step 6 deletes it).
   To find stale ones, Glob `<first test root>/.prd-dry-run-*/**` (or run `ls -a <first test root>`),
   then delete each directory it shows with its own call, `rm -rf <first test root>/.prd-dry-run-<that timestamp>/`.
2. **Record the state** in a new directory outside the repository, `<SNAP>`, after step 1's
   deletions. Run `mktemp -d` as its own call (or use your scratchpad), and paste the path it
   prints wherever `<SNAP>` appears below. Then run each line as its own call:

   ```bash
   git status --porcelain --untracked-files=all > <SNAP>/status-before.txt
   find docs/prd/<slug> -type f > <SNAP>/prd-files-before.txt
   sort -o <SNAP>/prd-files-before.txt <SNAP>/prd-files-before.txt
   GIT_INDEX_FILE=<SNAP>/index git add -A
   GIT_INDEX_FILE=<SNAP>/index git write-tree > <SNAP>/tree-before.txt
   ```

   The temporary index never touches the real one. Its tree records the content of every file
   that is not git-ignored, the PRD folder's included, so it catches a change to a file that was
   already dirty, which `git status` alone would not show. The file list catches a file added
   under the PRD folder even when it is ignored. An edit to a file that was already in the PRD
   folder and is git-ignored is not caught; PRD files are tracked by design.

   Before a suite, check that the harness's own caches, `.pytest_cache/` and `__pycache__/`, are
   git-ignored, or that the harness command does not write them (`-p no:cacheprovider` turns off
   pytest's cache; bytecode written beside imported source needs the ignore). Otherwise the run
   writes them outside the test roots and they fail step 4.
3. **Dispatch** the `prd-toolkit:prd-tester` agent (Agent tool) with this prompt, slots filled,
   and nothing else: no summary of the PRD, no hints, no answers.

   ```
   Mode: <dry run | write | suite | convert>
   PRD: docs/prd/<slug>/
   Stack: <stack>   (only for a PRD that has a stacks/ folder: the stack the round is for)
   Dry-run directory: <first test root>/.prd-dry-run-<YYYYMMDDTHHMMSS>/   (dry run only)
   T-ids (one per line, each with its test-case file, as --sample-tids prints them):
   <T_IDS>
   Misread: <T-id>: "<verbatim quote of the test case's ac: line and the expect entry>"   (suite only, optional, one line per affected T-id)
   Rewrite: <T-id>   (suite only; one line per stale T-id)
   Un-mark: <T-ids> (known-failing <E-nnn>)   (write and suite of a --fixes build)
   Remove: <T-ids> (removed in <X.Y.Z>)   (write only, optional: non-unit T-ids a PRD change removed)
   Remove: <old T-ids> (renumbered <new T-ids> in <X.Y.Z>) in <test file> [<test file> ...]   (write only, optional: old non-unit T-ids of a renumbered block that another block's case still holds)
   ```

   Dispatch with the Agent tool; under `claude --agent` the `skills:` preload does not load.
   For a PRD that has a `stacks/` folder, every `write`, `suite` and `convert` prompt names its
   stack on the `Stack:` line: the build's stack (`running-a-build.md`, **A build in a stack**), or the
   project's main stack (§1's `- Main stack:` line) for a round outside a build. The tester runs
   that stack's Levels harness commands and no other's. A `Misread:` line may take one of the two
   stack forms `running-a-build.md` step 6 gives: a test that names a file of one stack's build, and
   a test that ran for a stack its case is not in force for.
   A write's T-ids are the non-unit T-ids the caller names, build gate and deploy gate alike (new
   or changed ones, or a `verified` block's deploy-gate T-ids that no test cites), each with its
   test-case file; a write runs none of them.
   A `Misread:` line makes the dispatch a test-misread round: the tester may change that one test, only so it
   matches the quote. Add it only after you have checked the test against the PRD.
   A `Rewrite:` line lets the tester rewrite that one test from the case as it now stands. It carries no quote, and the state check allows changes to that test only.
   A `Remove: <T-ids> (removed in <X.Y.Z>)` line lets the tester remove the tests that cite those
   T-ids, and nothing else: name only T-ids that no case in `test-cases/` holds any more, the version
   being the one whose §14 row removed them, and never a unit T-id (the builder's). With no other T-id
   to write, the T-ids line is `none`.
   A scoped line, `Remove: <old T-ids> (renumbered <new T-ids> in <X.Y.Z>) in <test file> [<test file> ...]`,
   lets the tester remove, from the named files only, the tests that cite the old T-ids of a renumbered
   block whose old IDs a case of another block still holds: the new T-ids pair with the old ones in
   order, the version is the one whose §14 row notes the renumbering, and the files are the ones
   `running-a-build.md` **A removal round** names, never a unit T-id.
   A dry run's T-ids are the ones `--sample-tids` printed. A suite's T-id list is every non-unit
   T-id in `test-cases/<area>.yaml`, which the caller reads; `--sample-tids` is for dry runs only.

   Only when `prd-toolkit:prd-tester` is not in the Agent tool's list, a dry run falls back to
   `${CLAUDE_PLUGIN_ROOT}/skills/authoring-prds/dry-run-prompt.md` with a general-purpose agent,
   the same dry-run directory in its `<SCRATCH_DIR>` slot; record the run as unguarded. A suite and a write have no fallback: report them as not run.
4. **Check the state** after the tester returns: run the same five commands into `-after`
   files, each its own call (`git add -A` brings `<SNAP>/index` up to date), then each of these:

   ```bash
   diff <SNAP>/status-before.txt <SNAP>/status-after.txt
   diff <SNAP>/prd-files-before.txt <SNAP>/prd-files-after.txt
   ```

   Read `<SNAP>/tree-before.txt` and `<SNAP>/tree-after.txt` (one SHA each), and run
   `git diff --name-only <tree-before SHA> <tree-after SHA>` with the two SHAs pasted in.

   A dry run's check exempts only the run's own `.prd-dry-run-<YYYYMMDDTHHMMSS>/`: any other
   changed path, inside a test root or not, fails it. A write's, a suite's and a convert round's check exempt the test roots.
   A round with a `Remove:` line also checks the removal: for each T-id an unscoped line names, Grep the anchored
   `@prd\s+<T-id>\b` (dots escaped) with each test root as the path, its own call, and no match may
   remain; and each test file the round changed is one that TESTS names in a `removed from` line or
   for a T-id the round wrote. For a scoped line, Grep the same pattern for each T-id it names with
   each named file as the path, its own call: no match may remain in those files, while other files
   may still cite it;
   and each test file the round changed is still one that TESTS names in a `removed from` line or
   for a T-id the round wrote, and for a scoped T-id one of its named files. Either one failing fails
   the run.
   Anything else changed (the PRD folder, source, config) **fails the run**, whatever the report
   says. Report the changed paths to the user and restore nothing automatically: the user decides
   what to keep.
5. **Judge the report.** A `write` report has QUESTIONS, TESTS, HARNESS CHOICES and FILES READ; a `write` report that holds RESULTS fails the round, because the guard does not know the mode and the no-run rule is held by instruction alone. Check TESTS for one line per dispatched T-id.
   A dry run passes on the triage and pass terms in
   `${CLAUDE_PLUGIN_ROOT}/skills/authoring-prds/dry-run-prompt.md` (below its prompt block):
   every question dismissed by an exact quote, TESTS complete, FILES READ inside the PRD folder
   and the run's own dry-run directory (besides the vendored pack's `pack.yaml`), HARNESS CHOICES that change no assertion. A suite also
   needs one RESULTS line per dispatched T-id; each `fail` becomes a change request
   (`prd-toolkit:changing-prds`) or an `E-nnn` candidate for `errors.md`.

   **A judged T-id** (its test case's `expect` has `rubric:`) is dispatched like any non-unit
   T-id, and a dry run may sample one. Its test calls
   `.prd-toolkit/prd judge <prd dir> <T-id> <output file>`, all three
   positionals, and asserts exit 0 and nothing else. A dry run judges whether the test could be
   written from the PRD alone, never a score: no dry run runs `prd_judge.py`. A judged test that
   grades the output itself (reads it and asserts rubric words, or asks a model of its own), or
   that calls `prd_judge.py` without the output file, fails the round like an assertion no PRD line
   gives. Never grade the output yourself to check the tester: the score is the judge's.
6. **Delete the run's directory** (dry run only) once the report is judged, pass or fail, and
   also when the integrity check failed: `rm -rf <first test root>/.prd-dry-run-<YYYYMMDDTHHMMSS>/`,
   alone in its call, the path typed out. It is the tester's own output, not a restore, so step
   4's "restore nothing" does not cover it. Never leave it for the next run. `<SNAP>` is outside
   the repository and holds only the state record: leave it (the system's temporary-file cleanup
   removes it), or delete it with one `rm -rf <SNAP>` call, the path typed out.

## A convert round

For a PRD change that has areas built in another stack: those areas' shared tests, and those of each
component they rely on, are made to reach the program through the Harness's helper, before that stack
builds them. The tests of other areas are left alone; they are converted when their area is added. The
prompt is step 3's with these lines and no other:

```
Mode: convert
PRD: docs/prd/<slug>/
Stack: <the project's main stack>
T-ids (one per line, each with its test-case file):
<every non-unit T-id of the chosen areas and of the components they rely on, that a test cites
and whose `stacks:` list, if any, names the stack to be added>
```

The tester runs nothing, so the proof that the tests still test the same is yours, in this order. Each
step must hold before the next, and nothing is committed until all of them do.

**The test roots are clean before step 1**: `git status --porcelain --untracked-files=all -- <test root>`,
its own call for each root, prints nothing. Otherwise stop and show the user what it prints: a failed
round is put back to the last commit, and that would lose work that is not in it.

**The main stack's build is made again before each run.** When its stack file's Profile has a `- Build:`
line (Grep `^- Build:` with the path `docs/prd/<slug>/stacks/<the main stack>.md`), run that command,
exactly as written and as its own call, before the run of step 1, before the run of step 4, after the
fault of step 5 is planted and after it is taken out. Without it the run tests an older build: the fault
is not in it, or stays in it. A `Build:` command that exits other than `0` stops the round.

1. **The main stack's full run is green**: every Levels command of testing.md whose gate is `build`.
   Keep each one's output and exit code in `<SNAP>`. A red run stops the round: convert no test that
   fails. Then Grep `@prd\s+T-` in the test roots and keep the set of T-ids it finds. Keep also what
   this prints for the prompt's T-ids, its own call (`<scripts>` as the calling procedure has it):
   `<scripts>/prd build-check docs/prd/<slug> --stale --tids <T-id>,<T-id>; echo "prd-build-check-exit=$?"`.
   Each `stale` line (exit `1`) is a test older than its case, and the round's commit hides it from that
   command. Exit `2` is a tool error: fix the call.
2. **Snapshot** (step 2 above), **dispatch**, and **check the state** (step 4) as for a write.
3. **Judge the report** as a write's (step 5): no RESULTS, and one TESTS line per T-id. Read
   `git diff` of the test roots: a changed input, expected value or citation fails the round, whatever
   the report says, and so does a test that compares less than before, or with something else. A
   comparison that only reads the result as the helper returns it is the same comparison. A T-id whose
   line is `none` stops the round too, unless that test **waits**: step 1's `--stale` printed it, and
   `<scripts>/prd stacks behind docs/prd/<slug> <its area's main stack> --area <its area>` prints its
   requirement. The main stack's next build then rewrites the test from its case, through the helper, and
   that answers the tester's QUESTION on it. Every other `none` needs a PRD change that says how.
   When only the helper changed, every TESTS line is `already reaches the subject`, and the round goes on.
4. **The same run again**, the same commands. It is equal when each has the same exit code, the same
   counts of passed, failed, skipped and expected failures, and the tests cite the set of T-ids step 1
   kept (the same Grep). Any difference fails the round.
5. **Plant a fault in the main build**: change one value that a converted test checks, in a file under
   the area's Boundary, and run that test's command. It must fail, and for that value: a helper that
   never reaches the program passes step 4 as well. Take the fault out, and check with `git diff` that the
   file is as it was. One fault for each area whose tests were converted, or for each area on the prompt
   when only the helper changed.

When all five hold, commit the test roots, `Refs:` naming the requirements whose tests changed, or the
prompt's requirements when only the helper did. When step 1's `--stale` printed any T-id, the message has
one more paragraph above `Refs:`, which names them all, the converted ones too:
`Rewrite at the next build: <T-id>, <T-id>`. The `write` round of the main stack's build rewrites them from
their cases; until then only this line still tells which they are.

**When a step fails or the round stops, put the test roots back first**, each command its own call. Take
step 5's fault out if it is planted. Run `git restore -- <test root>` for each root, then the `git status`
call above, and delete each file it still lists as `??` with its own `rm <path>`: the roots were clean,
so the round wrote it. The call must then print nothing. Without this the next tester starts from the
failed round's tests, keeps a value that round changed as the test's own, and reports that the test
already reaches the subject.

**Some failures end the conversion, with no second dispatch:** a red run in step 1, a failed `Build:`, a
`none` line of a test that does not wait, and a path the state check finds changed outside the test roots
(restore nothing there). So does a second round that fails. Report the step, its output and the tester's
QUESTIONS. After any other failure, dispatch once more with the same prompt, from step 2; you edit no test.
