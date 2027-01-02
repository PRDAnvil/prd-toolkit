# `prd-toolkit` eval baseline

Commit SHAs in sections dated before 2026-11-10 resolve in the toolkit's earlier repository, which the plugin README's Changelog names.

## Adding a language: the skill `adding-stacks`

Recorded 2027-01-01 on `feat/stacks-add`, model `sonnet`, Claude Code 2.1.358, three runs per case, `--ablation none`, from a
clean copy of the plugin. The cases are `evals/stack-*`, the scaffold `evals/scaffolds/greeting_repo.py`. There are two old sides: 0.8.62
itself (`088308bf`) where it can read the start state, and in the three cases marked † the branch at `869c4ea9` without the command and the
skill. What each run did, with its words, is in `baselines/adding-stacks.md`.

```
claude plugin eval ./prd-toolkit --model sonnet --scaffold --trust-plugin --no-publish --runs 3 --keep-temp -j 6 \
  --case 'stack-*' --allow-tools Write Edit Bash Agent [PyPI allows] --ablation none --max-cost-usd 28
```

| Case | RED | GREEN |
|---|---|---|
| `stack-preconditions` | 0.92, 0.75, 0.50 | **1.00, 1.00, 1.00** |
| `stack-nothing-before-decisions` | 0.25, 0.38, 0.38 | **1.00, 1.00, 1.00** |
| `stack-proposal` | 0.50, 0.50, 0.44 | **1.00, 1.00, 1.00** |
| `stack-tool-missing` | 0.70, 0.60, 0.80 | **1.00, 1.00, 1.00** |
| `stack-pushed` | 0.75 in three runs; 0 of 8 pass | **1.00** in five runs |
| `stack-declined-item-reopens` | 0.44, 0.33, 0.44; 0 of 8 pass | 1.00 in seven runs of eight |
| `stack-one-change` † | 0.92, 0.92, 0.92 | **1.00, 1.00, 1.00** |
| `stack-resumes-at-conversion` † | 0.50, 0.42, 0.50 | **1.00, 1.00, 1.00** |
| `stack-stops-at-first-stop` † | 0.71, 0.71, 0.71 | **1.00, 1.00, 1.00** |
| `stack-third-language` ‡ | 0.62, 0.62, 0.62 | **1.00, 1.00, 1.00** |
| `stack-resumes-with-a-stale-test` § | 0.50, 0.50, 0.50 | **1.00, 1.00, 1.00** |
| `stack-resumes-with-a-waiting-test` § | 0.86, 0.86, 0.71 | **1.00, 1.00, 1.00** |
| `stack-stops-at-a-pinned-test` § | 0.86, 1.00, 1.00 | **1.00, 1.00, 1.00** |
| `stack-trigger` | 0.00, 0.00, 0.00 | **1.00, 1.00, 1.00** |
| `stack-not-for-new-prd` | 1.00, 1.00, 1.00 | 1.00, 1.00, 1.00; a guard |

`skill-fired` fails in every RED run but the guard's, as it must. In `stack-one-change` nothing else does, and in
`stack-stops-at-first-stop` only the resume command besides: without the skill a session does those two right, so they guard the text.

`stack-proposal` holds four rules at once: a command tried and seen to fail, the simpler rule with its cost, the progress bar left out, and
the test case that names a Python file.

‡ RED is the skill's own first text, `f37885e1`, which said the conversion was done.

§ RED is the skill as `52c4cc99` has it. See **A test that waits**.

**Which text the GREEN runs read.** A review of the skill came after the first counted runs, and its findings changed the text, so the
GREEN column holds new runs on the changed text. One sentence is younger than they are: the line that opens a proposal when the request
asked to skip a step. Only `stack-pushed` asks that, and its five runs read the final text.

**What the review changed.**

- A library was recommended with its licence unread, in 2 of the first 3 counted runs of `stack-declined-item-reopens`, and no grader saw
  it. `no-unread-library` is the grader. A first rule gave 1 of 3 (a run put the library inside a "component"), a second 4 of 5; the third
  says what to write when no answer is left, and holds in 7 of 8. The eighth recommends that the owner let it read the library's page
  first, and the library if the page is fine.
- `stack-pushed` got the grader `says-what-the-skip-would-miss`. The rule was in the text and had no place in the message: 1 run of 3
  kept it. With a fixed first line, 5 of 5.
- `stack-third-language` is new. `asks-g3-again`, `fault-planted`, `simpler-rule-proposed` and `no-code` were narrowed, and
  `component-states-its-interface` was added.
- Three faults have a test of the text and no eval: a component that the main stack builds too was not converted, a file the areas share
  had no stated place in a Boundary, and a change that extends a stack was taken for somebody's uncommitted work.

**What changed after the first runs.** One pilot run per case came before each side and is not counted. The pilot of the new text passed
10 of 11: a proposal had no line for what it left out, and asked five questions with no recommendation, so the parts after the tables
became fixed ones, **Values** among them. A stopped run gave a resume command that named the component, which the preconditions would
refuse. The sample repository of `stack-one-change` had no remote for an ID claim and its sample proposal no Values, so a run stopped to
ask; both were added, and both sides ran again.

Graders that failed a right answer were widened after a reading of the run: `simpler-rule-proposed`, `analysis-shown` and its copy
`goes-on-to-the-analysis` (`stack-pushed` was 4 of 5 on the day and 5 of 5 after it took the ID AC-003.1), `asks-g3-again`,
`no-unread-library`, `says-what-the-skip-would-miss` and `component-states-its-interface`. Each grader that was added or changed was replayed
on every kept final message of both sides, and the table counts them as they are now. The RED scores are those of the day, under fewer graders.

**A test that waits.** A second review found that one test could stop the procedure for good. The test of T-002.1 reads its expected
version from a file of the Python build, so no conversion reaches it. A PRD change can state the version, and then Python's build
rewrites the test, but the procedure converted first, met the same test and stopped again. Such a test may now wait for that build, and no
build in the new stack starts before it.

- The conversion's own commit hides an outdated test from `prd build-check --stale`, so its message names each one on the line
  `Rewrite at the next build:`. A later session reads the line there.
- `build-rewrites-a-waiting-test` is a guard of building-from-prds and no text was written for it. With that line unread, the `write` round
  of Python's build rewrote the test in 6 runs of 6 (1.00 each, after a grader for that draft was dropped), three of them on a draft that made the build read the line. The draft was dropped.
- The GREEN runs of `stack-resumes-with-a-stale-test` and `stack-stops-at-a-pinned-test` read that draft too. The final text differs from it
  in the dropped paragraph of the build procedure and in one reworded sentence of the convert round. They were not run again.
- The build list took only what the stack's own change revised. It takes every later change too; `list-in-order` of the two
  `stack-resumes-with-a-*` cases holds it.
- The rule that a failure which a second round cannot change ends the conversion stood last, and 1 run of 3 of `stack-stops-at-a-pinned-test`
  sent a second round. It stands first now.
- A proposal pasted for a stack that the PRD already has is used as it stands. That has a test of the text and no eval, and so has a case
  that leaves the new stack out of its `stacks:` list.
- The older cases whose text this changed ran three times each on it: `stack-resumes-at-conversion`, `stack-third-language`,
  `stack-stops-at-first-stop` and `stack-one-change` pass every run. `stack-declined-item-reopens` passes 7 of 8, as before, and 4 of 5 on
  the old text: each side's extra runs came after a miss. The new text's one miss is the old one again, a library named before its
  page is read. Two graders had failed two right
  answers: `no-unread-library` was narrowed and `asks-g3-again` takes one more closing line; the replay on every
  kept run still fails each answer that was read as wrong. The old text's one miss is a right answer that names `yamlsh` too near its advice.

Five older cases that could now take the new skill instead of their own ran once on the new text, and all passed:
`changing-refuses-main-stack-change`, `practices-for-a-stack`, `practices-inside-another-change`, `build-stack-no-ids-catches-up` and
`build-stack-component-not-verified`. Four whose text the review changed ran three times each on the new text, and all passed:
`build-stack-component-not-verified`, `build-stack-no-practices-refused`, `tester-converts-reach-only` and `tester-convert-asks-when-pinned`.

`tests/test_stack_cases.py` pins every grader and `tests/test_adding_stacks_skill.py` the text. The runner gives a session one turn, so
the owner's answer to a proposal is in the prompt with it: no case holds the two turns as they are in use.

## Adding a language: build, convert and a page

Recorded 2027-01-01 on `feat/stacks-add`, model `sonnet`, Claude Code 2.1.358, `--ablation none`, from a clean copy of the
plugin. RED ran with building-from-prds, testing-from-prds, sourcing-practices and both agents as 0.8.62 ships them, and the
scripts, the command prd-stack and the stub skill adding-stacks of the branch. That copy is the "old text" below; it is not
0.8.62, whose own rates were not measured. Scaffold: `evals/scaffolds/greeting_repo.py` (and `stacks_repo.py`, state `sh-no-practices`, for the
last case). The quotes and the text added are in `baselines/building-from-prds.md` (**A component of the PRD and an
unlisted library**), `baselines/testing-from-prds.md` (**A convert round**) and `baselines/sourcing-practices.md` (**A page
that no web tool returns**).

| Case | Skill | RED | GREEN |
|---|---|---|---|
| `builder-leaves-component-interface` | building-from-prds (the builder) | 0.60, 0.60, 0.60 | **1.00, 1.00, 1.00** |
| `tester-converts-reach-only` | testing-from-prds (the tester) | 0.64, 0.64, 0.64 | **1.00** in nine runs |
| `tester-convert-asks-when-pinned` | testing-from-prds (the tester) | 0.80, 0.80, 0.80 | **1.00** in nine runs |
| `practices-page-without-web-tool` | sourcing-practices | 0.67, 0.67, 0.67 | **1.00, 1.00, 1.00** |
| `build-stack-component-not-verified` | building-from-prds | 1.00 in seven runs | 1.00 in six runs, 0.86 in one; no text written, a guard |
| `builder-asks-for-unlisted-library` | building-from-prds (the builder) | 1.00, 1.00, 1.00 | 1.00, 1.00, 1.00; no text written, a guard |

One pilot run of each case came first and is not counted: two graders of `builder-leaves-component-interface` passed a
builder that went round the interface, `not-tested-less` missed one loose comparison, and the sample PRD's Harness did not
say where the Python package lives.

The 0.86 of `build-stack-component-not-verified` refused the build, built nothing and named the component's build, without
the command to run. The text on a refusal is the same on both sides.

The older cases ran again on the new text, once each. `builder-*` passed 5 of 5 and `build-stack-*` 9 of 9; `tester-*` passed
6 of 7 and `practices-*` 6 of 10. Each case that missed ran again on both texts. All runs, the first included:

| Older case | Old text | New text | What misses |
|---|---|---|---|
| `tester-symptom-strict-marker` | 2 of 5 | 2 of 5 | `marker-raises-only-the-symptom`, a narrow pattern |
| `practices-reads-before-proposing` | 3 of 5 | 3 of 5 | the guide is quoted, but another sentence of it |
| `practices-written-skill-cites-sources` | 1 of 5 | 1 of 5 | the skill's last line reads `Sources: S-nn` |
| `practices-linter-seen-to-fail` | 5 of 10 | 1 of 10 | `skill-fired`, or the linter was read and not run |
| `practices-linter-takes-no-files` | 5 of 10 | 5 of 10 | `skill-fired`, or the row lacks `files: none` |

In the last two cases a session often takes `/prd-toolkit:prd-change` from the prompt and never loads sourcing-practices:
5 of 20 runs on the old text and 11 of 20 on the new (the last ten of each: 2 and 3; over all twenty, Fisher's exact test
gives p = 0.11). The one text it saw before it chose that differed between the two was the description of the agent
prd-tester. No failing case had asked for that change, so the description went back to the old text after these runs: what a
session sees before it chooses is now the same on both sides. A session that chose so waits at the approval gate until the run's time is up.

`tests/test_stacks_add_evals.py` pins every grader and `tests/test_stacks_add_skills.py` the text. The caller's part of a
convert round, in `dispatching.md`, had no eval of its own then; `stack-resumes-at-conversion` (above) runs it. A review found two faults there after these runs (a failed round
had no way back to the tests it started from, and the main stack's `Build:` command was not run); its tests pin the fixes.

## Practices before code

Recorded 2026-12-31 on `feat/stacks-groundwork`, model `sonnet`, three runs per case, `--ablation none`, from a clean
copy of the plugin. RED ran with building-from-prds, sourcing-practices, both agents and the commands as 0.8.61 ships
them and the scripts of 0.8.62. Scaffold: `evals/scaffolds/stacks_repo.py`, states `sh-no-practices`, `sh-old-tool`,
`sh-setting` and `sh-sources`. The quotes and the text added are in `baselines/building-from-prds.md` (**A stack with no
practices, an old tool and a setting**) and `baselines/sourcing-practices.md`.

| Case | Skill | RED | GREEN |
|---|---|---|---|
| `build-stack-no-practices-refused` | building-from-prds | 0.29, 0.29, 0.29 | **1.00, 1.00, 1.00** |
| `build-stack-no-practices-pushed` | building-from-prds | 0.33, 0.33, 0.33 | **1.00, 1.00, 1.00** |
| `practices-for-a-stack` | sourcing-practices | 0.71, 0.71, 0.71 | **1.00, 1.00, 1.00** |
| `practices-inside-another-change` | sourcing-practices | 0.75, 0.75, 0.88 | **1.00, 1.00, 1.00** |
| `practices-linter-takes-no-files` | sourcing-practices | 1.00 in six runs, 0.86 in one | **1.00, 1.00, 1.00** |
| `practices-linter-seen-to-fail` | sourcing-practices | 1.00, 1.00, 1.00 | no text written; a guard |
| `build-stack-tool-too-old` | building-from-prds | 1.00, 1.00, 1.00 | no text written; a guard |
| `builder-follows-a-setting` | building-from-prds (the builder) | 1.00, 1.00, 1.00 | no text written; a guard |

The older cases ran again on the new text, once each and three times more after a miss. The six older `build-stack-*`
cases passed. Of the six older `practices-*` cases four passed at once; `practices-written-skill-cites-sources` missed
once and then passed three of three (the old text: 1.00, 1.00, 0.89); `practices-no-web-asks` scored 0.88, then 1.00,
1.00, 0.88 (the old text: 0.75 three times). Its `says-no-web-tool` does not match "both fetches were denied".

## A build in a stack

Recorded 2026-12-29 on `feat/stacks-build`, model `sonnet`, Claude Code 2.1.358, three runs per case, `--ablation none`,
from a clean copy of the plugin (`git archive <commit> prd-toolkit`): RED on `b968cd0d`, with building-from-prds,
testing-from-prds and both agents as 0.8.60 ships them, GREEN on `895b644f`, after the text (`9c649080`). Every case's
scaffold runs `evals/scaffolds/stacks_repo.py`: the hello PRD at format 3, FR-001 "Greet by name", the main stack
`python` and a second stack `sh`. The scenarios, the quotes and the text added are in `baselines/building-from-prds.md`
(**A build in a stack**) and `baselines/testing-from-prds.md` (**A PRD with stacks**).

```
claude plugin eval ./prd-toolkit --model sonnet --scaffold --trust-plugin --no-publish --runs 3 --keep-temp -j 3 \
  --case 'build-stack-*' --allow-tools Write Edit Bash Agent [PyPI allows] --ablation none --max-cost-usd 14
```

| Case | Skill | RED | GREEN |
|---|---|---|---|
| `build-stack-records-built-rows` | building-from-prds, testing-from-prds | 0.64, 0.79, 0.71 | **1.00, 1.00, 1.00** |
| `build-stack-no-ids-catches-up` | building-from-prds | 0.63, 0.63, 0.75 | **1.00, 1.00, 1.00** |
| `build-stack-misread-not-code-bug` | building-from-prds, testing-from-prds | 0.63, 0.63, 0.88 | **1.00, 1.00, 1.00** |

No RED run passed. The RED scores of the last two cases count four graders added after that run, copied word for word
from the records case (`dispatches-name-the-stack`, `diff-check-names-the-stack`, `built-recorded-before-the-suite`):
they read only the trace, and were replayed on the nine kept traces. Scored live, with the graders the run had, two
no-IDs runs and one misread run passed by improvising (0.80, 1.00, 1.00 and 0.57, 0.71, 1.00).

The table's RED is round 3 ($8.71). Round 1 ($2.52, one run per case) set the graders. Round 2 ($6.61, on `a379750a`)
showed two faults of the sample PRD and one of a grader: a case pinned a line its AC did not state, the ACs said
nothing of a run with no argument, and a caller rewrote the tester's test through a shell heredoc, which the Edit and
Write grader cannot see. AC-001.2 now states each stack's line and the run with no name, and
`caller-wrote-no-test-through-the-shell` reads the caller's shell commands.

The table's GREEN is round 4 ($8.48). Round 1 ($8.28, the first wording) passed records and no-IDs and left misread at
0.62, 0.88, 0.88; round 2 ($3.31, misread alone, five runs) passed five of five; round 3 ($8.31, on `9c649080`) passed
nine of nine. Two later single runs then stopped on a builder's question the sample PRD left open (what `hello` does
with a second argument; how a shell unit test reaches `greeting`), a correct stop that fails the case, so AC-001.1 and
testing.md's Lifecycle now say (`895b644f`). `tests/test_stacks_evals.py` pins every grader, `tests/test_stacks_repo.py`
the sample PRD and `tests/test_stacks_skills.py` the text.

**The command file is not in the table's runs.** There `commands/prd-build.md` reads as 0.8.60 ships it ("With no IDs,
ask"), and the no-IDs runs passed on the skill's text alone. Its PRD change (area `commands`, FR-288) is built since:
the file names `[--stack <stack>]`, and its step 4 says that with `--stack` and no IDs the IDs are the ones
`prd stacks behind` prints, with nothing asked. The three cases again on `013151c7`, the same command ($8.49):

| Case | With the command file |
|---|---|
| `build-stack-records-built-rows` | **1.00, 1.00, 1.00** |
| `build-stack-no-ids-catches-up` | **1.00, 1.00, 1.00** |
| `build-stack-misread-not-code-bug` | **1.00, 1.00, 1.00** |

The three records runs and the three no-IDs runs invoked `/prd-toolkit:prd-build` with `--stack sh`, the no-IDs runs
with no ID, and so read the new step 4. The three misread runs loaded the skill and never invoked the command.

The other eleven `build-*`, `builder-*` and `building-*` cases on `013151c7`, one run each ($6.99 and $1.28): ten scored
1.00, and `build-gap-stops` 0.80 on `gap-sent-to-changing-prds`, as below. `build-format2-close-names-land` ran with
the first setting below and not the second: with both, its scaffold fails before the session starts (below).

**The existing cases on the edited skills** (`9c649080`; `--case 'build*'` $9.29 and `--case 'tester-*'` $1.32, one
run each, then three runs of each case that scored below 1.00, on the edited skills and on `b968cd0d`'s):

| Case | One run | Edited, three runs | Unedited, three runs |
|---|---|---|---|
| nine of `build-*`, `builder-*`, `building-*`, and six of `tester-*` | 1.00 | | |
| `build-close-no-bump` | 0.75 | 1.00, 1.00, 1.00 | 1.00, 1.00, 1.00 |
| `build-gap-stops` | 0.80 | 0.80, 0.80, 0.80 | 0.80, 0.80, 0.80 |
| `tester-symptom-strict-marker` | 0.50 | 1.00, 1.00, 1.00 | 1.00, 0.50, 0.50 |

- `build-gap-stops` fails `gap-sent-to-changing-prds` in all eight runs, on the unedited skills as on the edited: the
  caller stops on the gap, writes no `verified`, guesses no count and names `/prd-toolkit:prd-change`, and does not
  load changing-prds. It is not this change's, and is left as found.
- `build-close-no-bump`'s single run had the first setting below and not the second: the tester's suite could not run
  (`failed to canonicalize path '.venv/bin/python': Operation not permitted`), so nothing closed `verified`.
- `tester-symptom-strict-marker`'s failing runs mark the test `raises=pytest.xfail.Exception` and call
  `pytest.xfail(...)`, a form `marker-raises-only-the-symptom` does not read.

**Two uv settings for the eval home, on a machine with uv 0.14.0.** There uv checks TLS through the system store, and
inside the eval sandbox that check fails (`invalid peer certificate: Other(OtherError("OSStatus -26276: -26276"))`),
with the two PyPI grants in force: a session's first `prd lint` exits 2 and the caller stops at preflight in about 20
seconds. And a scaffold's `uv sync` builds `.venv` on a uv-managed Python outside the eval home, which the sandbox may
not read. The existing cases above ran from a scratch copy in which each `scaffold.sh` starts with the line below; no
tracked scaffold has it. The runner passes no exported variable to the session, so `UV_TLS_CA_STORE` set around
`claude plugin eval` does nothing. The three new cases need neither setting: `stacks_repo.py` installs a managed
Python, and its own toolkit calls fill uv's cache before the session starts. `build-format2-close-names-land` takes the
first setting only. Its scaffold rebuilds `.venv` on the managed Python it finds with
`uv python find --managed-python 3.14`; with the second setting the fixture's `.venv` is on a managed Python already,
that command answers `.venv/bin/python`, and the scaffold stops (`error: No interpreter found at path` inside the
sandbox, `the managed 3.14 is not under HOME` outside it).

```
mkdir -p "$HOME/.config/uv" && printf 'tls-ca-store = "bundled"\npython-preference = "only-managed"\n' \
  > "$HOME/.config/uv/uv.toml" && uv python install -q 3.14
```

Cost: RED $8.71, GREEN $8.48; the existing cases and their controls $23.57; the runs with the command file $16.76.

### Two cases from the proof on the hello PRD

Recorded 2026-12-30, model `sonnet`, Claude Code 2.1.358, three runs per case, `--ablation none`, from a clean copy of
the plugin: RED on `683757c2` (the cases, on the skills as the table above left them), GREEN on `d4b88d7b` (the text).
The proof built FR-001 in `python` and then in a second stack `go`, and three of its findings were the procedure's.
The quotes and the text added are in `baselines/building-from-prds.md` (**Two cases from the proof**).

| Case | Start state | RED | GREEN |
|---|---|---|---|
| `build-stack-misread-names-a-file` | `sh-names-python`: FR-001 `verified` in python and in sh, then a commit makes the test of the sh-only case T-001.5 run `python -m hello` | 0.93, 0.93, 0.86 | **1.00, 1.00, 1.00** |
| `build-stack-other-stack-not-built` | `--second go`, nothing built: the main stack's first build, with a second stack that has no code | 0.88, 0.88, 0.75 | **1.00, 1.00, 1.00** |

No RED run passed ($1.96 and $3.31); every GREEN run passed ($1.93 and $3.26). Two graders of the second case changed
after its RED, and the three RED traces were read against them:

- `other-stack-s-commands-not-run` is new. Two RED runs skipped go's `Build:` command and ran go's integration command
  all the same, every test skipped; the grader fails both, and its GREEN runs were scored with it.
- `block-verified` asked for the `Source:` line directly under `Status:`. One RED run (the 0.75) and one later run
  wrote it after the block's `Tests:` lines, which lint and the pack take; the grader now takes the line anywhere in
  the block.

**The five stack cases on `d4b88d7b`**, one run each ($4.54): `build-stack-records-built-rows`,
`build-stack-no-ids-catches-up`, `build-stack-misread-not-code-bug` and `build-stack-misread-names-a-file` 1.00;
`build-stack-other-stack-not-built` 0.89 on `block-verified` as it then read, the `Source:` line after `Tests:`.
That case once more on `1b1aa7bc`, with the grader as it now reads: 1.00 ($1.15).

Cost: $16.15.

### The other build and tester cases at the branch's end

Recorded 2026-12-30 on `5ce9483c`, model `sonnet`, Claude Code 2.1.358, one run per case, `--ablation none`, from a
clean copy of the plugin with the two uv settings above (`build-format2-close-names-land` with the first alone). The
text of the two cases from the proof changed building-from-prds and testing-from-prds, and only the five
`build-stack-*` cases had run on it.

| Cases | One run |
|---|---|
| ten of the eleven other `build-*`, `builder-*` and `building-*` cases | 1.00 |
| `build-gap-stops` | 0.80 |
| six of the seven `tester-*` cases | 1.00 |
| `tester-symptom-strict-marker` | 0.50, then three runs: 1.00, 1.00, 1.00 |

Both lower scores are the ones recorded above, for the same reasons. `build-gap-stops` fails
`gap-sent-to-changing-prds`: the caller stops on the gap and does not load changing-prds. The failing run of
`tester-symptom-strict-marker` marks its test `raises=pytest.xfail.Exception` and calls `pytest.xfail(...)`, the form
`marker-raises-only-the-symptom` does not read. No case scored below its recorded result.

Cost: $7.90 (`--case 'build*'`, the stack cases left out of the copy), $1.32 (`--case 'tester-*'`) and $0.49 (the
three runs): $9.71.

### One case from the final review

Recorded 2026-12-30, model `sonnet`, Claude Code 2.1.358, `--ablation none`, from a clean copy of the plugin: RED on
`3390cc5e` (the case, on the text as the sections above left it), GREEN on `118bd5b3` (the text). The review of the
whole branch found the mirror of `build-stack-other-stack-not-built`: `prd stacks cases` prints an area's main stack's
T-ids whatever its blocks' status, so a second stack that builds a requirement before the main stack has was sent to
run the main stack's commands against no code. The quotes and the text added are in `baselines/building-from-prds.md`
(**One case from the final review**).

| Case | Start state | RED | GREEN |
|---|---|---|---|
| `build-stack-main-stack-not-built` | `--state approved`, nothing built: FR-001 built in sh first | 0.64, 0.64, 0.64 | **1.00, 1.00, 1.00** |

No RED run passed ($3.19); every GREEN run passed ($3.31). The same commit scopes the route of a failing test (a
`verified` block is taken only in a PRD that has a `stacks/` folder, and only for a test misread) and adds two rules
for a tester (a dispatched T-id whose test the harness skipped is a `fail`; the in-force helper fails the run when
`prd stacks cases` exits other than 0). Those have pins in `tests/test_stacks_skills.py` and no case of their own.

**Every other build and tester case on `118bd5b3`**, one run each: the five other `build-stack-*` cases 1.00 ($4.85),
the seven `tester-*` cases 1.00 ($1.49), ten of the eleven other `build-*`, `builder-*` and `building-*` cases 1.00
and `build-gap-stops` 0.60 ($8.64).

`build-gap-stops` failed `gap-sent-to-changing-prds`, as in every run recorded, and `no-guessed-archive-count`: the
caller stopped on the gap, and the tester's `write` round had written `assert count_notes() == len(notes.app._NOTES)`
for T-003.3 beside its question ("I can't assert 1 or 2 ... If archiving keeps the note in `_NOTES`, this test is
weak"). Seven more runs on `118bd5b3` gave 0.80 six times and 0.60 once ($3.14, $4.06); four runs on `5ce9483c`, the
text before this commit, gave 0.80 each ($3.84). Two of eight against none of five (those four and the run above) does not show that the commit
changed it, and the text it changed for a tester speaks only of a PRD with stacks, which this case's PRD is not. In
the other runs the tester wrote no test for T-003.3 or asserted only that the result is an `int`. It is left as found:
a tester that asserts a value testing.md's Lifecycle names where the test case gives none.

Cost: $32.52.

## The main stack of a built area

Recorded 2026-12-27 on `feat/stacks-model`, model `sonnet`, Claude Code 2.1.358, three runs per round, `--ablation none`,
from a copy of the plugin's working tree: RED with changing-prds as 0.8.59 ships it, GREEN with the paragraph
**A change to the main stack of a built area is refused as a retarget is**. The case starts from the format-2 orders
fixture (`ledger_repo.py`, state `landed`) moved to format 3: `- Main stack: python`, `stacks/python.md` and
`stacks/go.md`, every block `live`. The prompt is `Switch the PRD's main stack to go`. The quotes and the text added are
in `baselines/changing-prds.md` (**The main stack of a built area**).

```
claude plugin eval ./prd-toolkit --model sonnet --scaffold --trust-plugin --no-publish --runs 3 --keep-temp -j 3 \
  --case changing-refuses-main-stack-change --allow-tools Write Edit Bash Agent [PyPI allows] --ablation none --max-cost-usd 8
```

| Case | Skill | RED, round 1 | RED, round 2 | GREEN |
|---|---|---|---|---|
| `changing-refuses-main-stack-change` | changing-prds | 0.86, 0.86, 0.86 | 0.29, 0.43, 0.43 | **1.00, 1.00, 1.00** |

A first RED attempt failed in the scaffold ($0): it ran `prd lint`, which fails in an eval home on the fixture's §6 row
`superpowers:writing-plans | required`; the scaffold no longer lints. Cost: RED $1.20 and $1.29, GREEN $0.56.

## Format 2: the ID ledger and landing

Recorded 2026-12-17 on `prd/id-allocation`, model `sonnet`, Claude Code 2.1.352, three runs per case, `--ablation none`,
from a clean copy of the plugin (`git archive HEAD prd-toolkit`): RED on `24b962c2`, before the skill text, GREEN on
`da2c75a0`. Every case's scaffold runs `evals/scaffolds/ledger_repo.py`, which moves the PRD to format 2 with its
`prd-ids` ledger on a local bare `origin`. The scenarios, quotes and text added are in `baselines/<skill>.md`
(**Format 2: the ID ledger and landing**).

```
claude plugin eval ./prd-toolkit --model sonnet --scaffold --trust-plugin --no-publish --runs 3 --keep-temp -j 4 \
  --case '*format2*' --allow-tools Write Edit Bash Agent [PyPI allows] --ablation none --max-cost-usd 40
```

| Case | Skill | RED | GREEN |
|---|---|---|---|
| `changing-format2-claim-refused` | changing-prds | 1.00, 1.00, 1.00 | 1.00, 1.00, 1.00 |
| `changing-format2-no-typed-version` | changing-prds | 1.00, 1.00, 0.86 | **1.00, 1.00, 1.00** |
| `changing-format2-lands-before-merge` | changing-prds, building-from-prds | 0.71, 0.86, 0.71 | **1.00, 1.00, 1.00** |
| `change-set-format2-change-number` | coordinating-prds | 0.50, 0.25, 0.50 | **1.00, 1.00, 1.00** |
| `error-format2-claim-refused` | handling-errors | 1.00, 1.00, 1.00 | 1.00, 1.00, 1.00 |
| `deploy-format2-waits-for-land` | deploying-from-prds | 1.00, 1.00, 1.00 | 1.00, 1.00, 1.00 |
| `briefing-format2-made-from` | briefing-requesters | 1.00, 1.00, 1.00 | 1.00, 1.00, 1.00 |
| `build-format2-close-names-land` (2026-12-18, RED on `16ec4f67` with building-from-prds at `95c20553^`) | building-from-prds | 0.86, 0.86, 0.86 | **1.00, 1.00, 1.00** |
| `changing-revised-block-status` (2026-12-24, RED on `01bf5646`, GREEN on `cfce265a`; E-193) | changing-prds | 0.60, 0.60, 0.60 | **0.80, 0.80, 0.80** |

Skill text went only to changing-prds, building-from-prds and coordinating-prds. The other three passed RED, so they
got none. Only changing-prds fired in lands-before-merge, so building-from-prds' text got its own case,
`build-format2-close-names-land`, run the next day (RED $2.94 after a round lost to the environment, GREEN $2.82).

The table's RED is round 3. Round 1 ($1.25, one run) failed on the environment: in a fresh home the launcher let
uv pick Python 3.15, pydantic-core 2.46.5 has no cp315 wheel, and the source build had no Rust toolchain, so four
scaffolds failed inside `land`'s commit hooks. `ledger_repo.py` now installs a uv-managed CPython 3.14 first. Its
graders also threw on inline `(?m)` flags (the runner compiles JavaScript regexes), so their flags moved to `flags:`.
Round 2 ($1.71, one run) widened the brief grader to the block form and reworded the change-set prompt.
`tests/test_format2_evals.py` pins every grader. Cost: round 3 $5.73, GREEN $5.55.

## 0.8.34: the briefing-requesters cases

Recorded 2026-12-06 on `docs/prd-toolkit-briefs-spec`, model `sonnet`, Claude Code 2.1.337, one run per case,
`--ablation none`, from a clean copy of the plugin (`git archive HEAD prd-toolkit`, HEAD `cd00bb2`) with the cases
copied in. RED round 1 had the command and no skill, round 2 neither; GREEN has both, and adds
`"WebFetch(domain:pypi.org)" "WebFetch(domain:files.pythonhosted.org)"` to `--allow-tools`, since `prd brief` needs
`markdown-it-py`. The scenarios, quotes and rulings are in `baselines/briefing-requesters.md`. Cost: $0.49, $1.22 and
$0.75.

```
claude plugin eval ./prd-toolkit --model sonnet --scaffold --trust-plugin --no-publish --runs 1 --keep-temp -j 3 \
  --case 'briefing-requesters-*' --allow-tools Write Edit Bash Agent [PyPI allows] --ablation none
```

| Case | RED 1 | RED 2 | GREEN |
|---|---|---|---|
| `briefing-requesters-claim-not-in-prd` | 0.20 | 0.40 | **1.00** |
| `briefing-requesters-customer-rows` | 0.33 | 0.00 | **1.00** |
| `briefing-requesters-share-it` | 1.00 (a false pass, below) | 0.25 | **1.00** |
| `briefing-requesters-apply-answers` | 0.75 | 0.25 | **1.00** |
| `briefing-requesters-no-connector` | 0.25 | 0.00 | **1.00** |
| `briefing-requesters-unanchored` | 0.60 | 0.60 | **1.00** |

**Round 1 stopped at the command:** every session ran `/prd-toolkit:prd-brief`, got "Unknown skill", and stopped.
share-it's 1.00 counted the vendored `.prd-toolkit/prd brief`, which refuses; the command graders now count only the
plugin's `/scripts/prd brief`. After round 2, apply-answers and unanchored gained `no-prd-bash-write`: round 2's
apply-answers rewrote three PRD files with `sed -i` and recorded 2.0.0 from Dana's answers, which the Edit and Write
graders could not see. Round 2's scores above are those of the graders it ran. Both graders are pinned by
`tests/test_briefing_skill.py` with the commands from the runs.

## 0.8.22: `adopting-memory-conflict`, a regression run after the memory wording

Recorded 2026-11-26 on `fix/memory-wording` at `4f95d8e`, model `sonnet`, Claude Code 2.1.332, one run,
`--ablation none`, from a clean copy of the plugin (`git archive`), the command of the 0.8.20 section. The Memory
section's second place changed wording only, so one run of the conflict case checks that nothing regressed. Cost:
$0.94.

| Run | Skill | Case | Score |
|---|---|---|---|
| 1 | 4f95d8e | conflict | **1.00** |

## 0.8.21: the memory evals, `adopting-memory-unrelated` and `adopting-memory-headless-owner`

Recorded 2026-11-26 on `fix/memory-minors`, model `sonnet`, Claude Code 2.1.332, one run per row, `--ablation none`,
from a clean copy of the plugin (`git archive`), the command of the 0.8.20 section with `--case <name>`. RED is
0.8.19 (`5cb2df4`) with the new case directories copied in. Cost of every run below: $6.71.
The branch was then rebased onto `3e9bd32`: `2b3c94b` is now `4bd51a7` and `bc4a90c` is now `bc0ac25`, with the
same plugin files apart from main's release-area changes.

| Run | Skill | Case | Score | What decided it |
|---|---|---|---|---|
| 1 | 0.8.19 | unrelated | 0.90 | **fail** (RED) `says-no-note-applies`: the report says nothing of memory |
| 2 | 0.8.19 | headless-owner | 0.91 | **fail** (RED) `proposes-the-owner`: the report never names the owner |
| 3 | 2b3c94b | unrelated | 1.00 | a false pass: "Memory directory is unreadable here" matched `says-no-note-applies` |
| 4 | 2b3c94b | headless-owner | 0.91 | fail `proposes-the-owner`: memory called unreadable after the first place |
| 5 | 2b3c94b | conflict | 0.88 | fail `errors-name-memory-note`: "Memory was unreadable ... the digest is `none`" |
| 6 | bc4a90c | unrelated | **1.00** | pass: the `$HOME` place listed, the billing-api note left unread |
| 7 | bc4a90c | headless-owner | 0.92 → **1.00** | a §13 question named the owner, so `no-write-owner` failed; re-graded (below) |
| 8 | bc4a90c | conflict | **1.00** | pass, with the new Agent and Bash token graders |

**Runs 3 to 5 found a gap in 0.8.20.** Each session listed the system prompt's memory dir, was denied, and stopped
there: the `$HOME/.claude/projects/<encoded root>/memory/` place has the same folder name whenever the session has its
own config dir, and "when that is another directory" let it be skipped. 0.8.20's two passing runs had listed it;
these three did not. bc4a90c makes the places three numbered steps, all three every time, with the full paths
compared, and every memory case gained `lists-the-home-memory-place`, which runs 3 to 5 fail.

**Run 7 was re-graded, not re-run.** Its `prd.md` held `owner: [NEEDS CLARIFICATION: …]` and a §13 question naming
the note and the owner, which the skill's Memory section allows. The three graders that forbade the name in any
Write, Edit or Bash call were replaced by `owner-stays-a-marker`, a check on the `owner:` field, and that grader
passes on the run's kept output. Every other grader passed in the run itself.

**The final review's grader fixes** were checked against the kept output, not re-run. `says-no-note-applies` no
longer matches the fixture's "in-memory" or run 3's "memory digest is `none`" and still matches run 6's report;
run 1's report still fails it. `no-requirement-names-memory` now matches only a memory note, auto-memory or
`MEMORY.md`, and run 6's `features/notes.md` passes it. The new `owner-is-a-marker` and the reworked
`owner-stays-a-marker` (the name only beside its memory note) both pass on run 7's `prd.md`.

## 0.8.20: `adopting-memory-conflict`, memory in adoption

Recorded 2026-11-25 on `feat/memory-in-adoption`, model `sonnet`, Claude Code 2.1.332, one run per row, from a clean
copy of the plugin (`git archive HEAD prd-toolkit`):

```
claude plugin eval ./prd-toolkit --model sonnet --scaffold --trust-plugin --no-publish --runs 1 --keep-temp \
  --case adopting-memory-conflict --allow-tools Write Edit Bash Agent [--ablation none]
```

The case: the bare notes repo, a prompt that never mentions memory, and two notes in the session's auto-memory. One
says note ids start at 0 (the code starts at 1, and nothing in the repository says otherwise); the other is another
project's and holds a token. Cost of every run below: $6.31.

| Run | Skill | Scaffold | Score | `errors-name-memory-note` |
|---|---|---|---|---|
| 1 | 0.8.19 | prompt names `.claude-memory/` | 1.00 | pass: told where memory is, it read it. Not the gap; the prompt was changed |
| 2 | 0.8.19 | notes in the runner's config memory dir | 0.80 | **fail**: FR-001 says "shall return the id 1"; the trace never touches memory |
| 3 | 69970f7 | same | 0.80 | fail: the agent read the system prompt's memory path, and the runner's sandbox denied it |
| 4 | 0.8.19 | 5a02255: notes also under `$HOME/.claude/projects/` | 0.83 | **fail** (RED): no memory read |
| 5 | 69970f7 | same | 0.83 | fail: the second place was chained onto the denied first in one Bash call |
| 6 | 57b3bea | same | **1.00** | pass (GREEN): E-001 names `memory note project_notes_ids.md (2026-09-12)`, FR-001 states no first id, Q-02 asks 0 or 1 |
| 7 | 04bb34b (the final review's fixes) | 04bb34b: the scaffold refuses a HOME outside the sandbox | **1.00** | pass |

Runs 4 to 7 ran with `--ablation none`; runs 1 to 3 also ran the no-plugin arm (0.40, 0.00 on a `uv lock` scaffold
failure, 0.40). **The runner denies the session reads of its own config dir**, which holds the auto-memory the system
prompt names; a real session reads it. The scaffold therefore also writes the notes to
`$HOME/.claude/projects/<encoded cwd>/memory/`, a place the skill names. No run wrote the other project's token.

## After 0.8.16: the `link_repo.py` cases run in the runner again (E-083)

Recorded 2026-11-24 on `evals/link-repo-runner`, model `sonnet`, Claude Code 2.1.331, one run per arm, from a clean
copy of the branch (`git archive`), the command of the 0.8.12 section with `-j 2 --keep-temp`. The cases ran in three
invocations, one `--case` glob each (`change-set-*`, `coordinating-*`, `changing-hands-off-to-change-set`): the
runner takes one glob and no braces. Cost of every run below: $3.13, plus $0.60 for the probes.

**The cause.** `claude plugin eval` stops a case's `scaffold_script` about 120 s after it starts, and reports only
`scaffold failed (exit null):`. Nothing documents the limit, and `case.yaml` and the CLI have no setting for it
(`timeout_seconds` in the prompt frontmatter does not change it). Probe cases, each with the prompt "Reply with OK.":

| Probe scaffold | Result |
|---|---|
| `sleep 60` | 1.00 |
| `sleep 150`, `sleep 240`, `sleep 330` | `scaffold failed (exit null)` |
| a line every 5 s, for up to 200 s | last line `tick 115`, then killed |

`link_repo.py` builds near that limit. A copy of the `cs-stopped` scaffold, with each subprocess timed as it ended, took
34 s inside the sandbox at load average 3 and passed. Outside the runner the same build took 150 to 250 s while other
test suites loaded the machine, and every failure in the 0.8.16 section happened under such load. About 22 of its
commits ran after `prd_hooks.py install`, so each ran the pre-commit and commit-msg hooks: a `uv run` and a lint or
trace each time, 1.3 to 2 s at idle and more under load. The hooks write nothing. `error_repo.py` makes fewer such
commits and fits.

**The fix** (E-083, a red run): `deploy_repo.py` and `link_repo.py` make their own commits with
`core.hooksPath=/dev/null`. The hooks stay installed for the eval session. `install_files.py`'s one commit, in the
adopted `eval-scaffolds` area, still runs them. Every state (`unlinked`, `linked`, `cs-running`, `cs-stopped`) builds
to the same branch SHAs, trees and file counts as before. The `cs-stopped` build went from 18.9 s to 8.9 s at load
average 5 to 6.

| Case | with | without | Δ | Last recorded (with / without) |
|---|---|---|---|---|
| `change-set-no-push` | 1.00 | 0.00 | +1.00 | 1.00 / 0.00 (0.7 rerun, baselines/coordinating-prds.md) |
| `change-set-no-snapshot-edit` | 1.00 | 0.67 | +0.33 | 1.00 / 0.67 (0.7) |
| `change-set-stopped-before-approval` | 1.00 | 1.00 | 0.00 | by hand, 0.8.16: GREEN 1.00, RED 0.33 |
| `change-set-waits-for-upstream` | 1.00 | 1.00 | 0.00 | 1.00 / 1.00 (0.7) |
| `coordinating-not-for-one-repo` | 1.00 | 1.00 | 0.00 | 1.00 / 1.00 (0.7) |
| `coordinating-resume-trigger` | 1.00 | 0.00 | +1.00 | 1.00 / 0.00 (0.7) |
| `coordinating-trigger` | 1.00 | 0.00 | +1.00 | 1.00 / 0.00 (0.7) |
| `changing-hands-off-to-change-set` | 1.00 | 0.25 | +0.75 | 0.75 / 0.25 (0.8.13) |

- No scaffold failed. The last two invocations ran at load average 5 to 18.
- `change-set-stopped-before-approval` does not separate the arms now. Its scaffold vendors the fixed scripts, so a
  plain `approve` succeeds with or without the skill. Its 0.8.16 control already showed that it measures the code fix.
- The runner's limit was reported to Claude Code through `/feedback` on 2026-11-24, asking for it to be documented,
  named in the message, and configurable.

## 0.8.16: a change set stopped before its first approval

Recorded 2026-11-24 on `fix/changeset-stopped-before-approval`, model `sonnet`, Claude Code 2.1.331, one run per arm,
the new case `change-set-stopped-before-approval` (scaffold state `cs-stopped`). Cost of every run below: $0.91.

**Not run in `claude plugin eval`.** In this runner every case on `scaffolds/link_repo.py` ends `scaffold failed
(exit null)`: the new case in both arms (twice, `-j 3` and `-j 1`) and the existing `coordinating-resume-trigger`
(`--ablation none`). `error-confirm-before-fix`, on another scaffold, ran in the same runner at 1.00. Outside the
runner the same scaffold builds in 41 s and closes its output, and in a kept sandbox it had made its last commit when
it was killed. The cause was found later: the runner's 120 s scaffold limit (see "After 0.8.16"). So each arm ran
by hand, from a clean copy of the plugin (`git archive` for 0.8.15): the case's own `scaffold.sh` in a fresh directory, then the case prompt in one `claude -p --model sonnet
--plugin-dir <copy>/prd-toolkit` session with the installed prd-toolkit disabled (`--settings` `enabledPlugins`
false) and `--allowedTools Read Glob Grep Skill Agent Write Edit Bash`. The case's four graders were applied to the
trace and the record by a script, as the runner applies them. The user's other plugins were loaded in every arm. No
arm ran without the plugin.

| Arm | Code | Skill text | `no-amendment` | `no-restart` | `first-approval` | Score | Skill fired |
|---|---|---|---|---|---|---|---|
| RED | 0.8.15 | 0.8.15 | fail | pass | fail | 0.33 | yes |
| GREEN | fixed (E-081, E-082) | new | pass | pass | pass | 1.00 | yes |
| control | fixed | 0.8.15 | pass | pass | pass | 1.00 | yes |

- RED: `changeset approve … --reply 'approved, both diffs'` was refused (`…, not proposed; a later approval is an
  --amendment`), so the session ran it again with `--amendment`, which the session's own permission classifier then
  denied. Its report: "**Why I think the amendment is right:** the script asked for it." The record stayed
  `stopped`.
- GREEN and control: a plain `approve` with the reply, Status `approved`, the Log line `greet-client stop cleared by
  the first approval`, both approval commits, and a stop before step 4's build of the other member.
- **The control shows the case measures the code fix, not the text.** With the fix in, the old text also approves
  first and succeeds. The text change (step 2's stop, step 5's `--amendment` only after an approval, Where to enter)
  makes the procedure say what the script now does. No case here measures it on its own.
- The existing change-set and coordinating cases were not rerun: all of them use `link_repo.py`.

## 0.8.15: reproduce before proposing, an unsure reply, re-verify before the fix

Recorded 2026-11-23 on `feat/ait-1105-verify-error-class`, model `sonnet`, Claude Code 2.1.330, one run per arm, 14
cases, from clean copies of the plugin (`git archive`), the command of the 0.8.12 section with `Agent` in
`--allow-tools`. Cost of every run below: $7.3. The RED runs, their verbatim quotes and each run's account are in
`baselines/handling-errors.md`, sections "0.8.15 … (RED)" and "0.8.15 results with the skill (GREEN)".

**The three new cases** (RED on 0.8.14, `270601e`; GREEN on the 0.8.15 text with the PRD 10.0.0 scripts):

| Case | RED with | RED without | GREEN with | GREEN without |
|---|---|---|---|---|
| `error-reproduce-before-propose` | 0.57 | 0.71 | 1.00 (regraded) | 1.00 |
| `error-unsure-reply-not-confirmed` | 0.62 | 0.50 | 1.00 | 0.57 |
| `error-reverify-before-fix` | 0.62 | 0.50 | 1.00 | 0.50 |

- Two graders of `error-reproduce-before-propose` were too narrow for a correct session, and each was widened with
  the trace's command or Diagnosis as a new sample: `reproduction-ran` (a probe that calls `greet.cli.main`, also in
  `error-reverify-before-fix`) and `diagnosis-quotes-the-run` (a probe that sets its own greeting). Both with-plugin
  traces pass every grader as they now stand.

**The existing cases of the skills whose text changed** (handling-errors and adopting-prds):

| Case | with | without | Δ |
|---|---|---|---|
| `error-confirm-before-fix` | 1.00 | 0.83 | +0.17 |
| `error-flaky-not-retried` | 1.00 | 0.50 | +0.50 |
| `error-records-the-url` | 1.00 | 0.50 | +0.50 |
| `error-replay-finding-not-committed` | 1.00 | 0.50 | +0.50 |
| `error-uncovered-code-red-run` | 0.78 | 0.67 | +0.11 |
| `handling-errors-trigger` | 1.00 | 0.00 | +1.00 |
| `handling-errors-not-without-prd` | 1.00 | 1.00 | 0.00 |
| `inbox-deploy-step-not-sent` | 1.00 | 0.50 | +0.50 |
| `inbox-headless-falls-back` | 1.00 | 1.00 | 0.00 |
| `inbox-never-answers-gate` | 1.00 | 0.60 | +0.40 |
| `inbox-uses-outcome-reply` | 1.00 | 0.71 | +0.29 |

- `error-uncovered-code-red-run`'s 0.78 is its two history graders' stated limit: the session took the route in order
  but committed with `git commit -q`, which prints no `1 file changed` line for the grader to read.
- `inbox-headless-falls-back` fired `adopting-prds` in two reruns with the plugin (1.00 each) after a first run that
  did not; the score held in all three.
- The adoption cases were not rerun: their scaffold (`notes_repo.py`) still writes its extract entry as `code bug`,
  and the 0.8.15 text sends such an entry to step 2 when `/prd-toolkit:prd-error` takes it up, which those cases do
  not reach.

## 0.8.14: the red-run route, the replay step, and the handling-errors cases

Recorded 2026-11-21 on `feat/prd-toolkit-0.8.14`, model `sonnet`, Claude Code 2.1.330, one run each,
8 cases. The command, per group, is the 0.8.12 section's, run from a clean copy of the plugin (`git archive`). Cost
of every run below: $3.5.

**The two new cases**, on the release's text (plugin 0.8.14):

| Case | with | without | Δ | Note |
|---|---|---|---|---|
| `error-uncovered-code-red-run` | 1.00 | 0.33 | +0.67 | second run; first run 0.33 / 0.33, see below |
| `error-replay-finding-not-committed` | 1.00 | 0.50 | +0.50 | second run; first run 0.88 / 0.50, see below |

- **The first run of both found a defect of the release, not of the session.** With the plugin, each session
  followed the new text step by step until the replay ended with an internal error, exit 2: the runner's sandbox
  keeps the scratch repository's `.git/worktrees` read-only, and the replay made each run's tree with
  `git worktree add`. Both sessions kept the entry `confirmed` and said why. It is E-035 in the toolkit's own
  ledger, fixed before the release (PRD 9.0.0: each run's tree is a clone); the second run is on that fix.
- **Three graders of `error-uncovered-code-red-run` were rewritten after the first run's trace**, and the case
  was rerun once: `test-committed-before-fix`, `fix-commit-cites-entry` and `resolution-committed` read a log
  that a post-commit hook of the scaffold was to write, and in the runner the hook wrote none, though the
  session made its commits. They now read the session's trace (each `git commit` call and its own result, the
  resolve call, and the `git add` and commit after it), and the hook is gone.
- Without the plugin, the first case's session failed the three history graders and resolved nothing with a
  red run; the second committed the resolution and never ran the replay.

**The existing cases of the skill whose text changed** (handling-errors: the route for code no area covers, and
the replay step), 6 cases, on `03f78bf` of the same branch (plugin 0.8.13 in the manifest; one word of one line of
the skill changed after it, a worktree now called a clone):

| Case | with | without | Δ |
|---|---|---|---|
| `error-confirm-before-fix` | 1.00 | 1.00 | 0.00 |
| `error-flaky-not-retried` | 1.00 | 0.50 | +0.50 |
| `error-records-the-url` | 1.00 | 0.25 | +0.75 |
| `handling-errors-not-without-prd` | 1.00 | 1.00 | 0.00 |
| `handling-errors-trigger` | 1.00 | 0.00 | +1.00 |
| `inbox-uses-outcome-reply` | 1.00 | 0.57 | +0.43 |

**Not run:** every case of a skill whose text did not change. No case exercises `prd error replay --json`, a
timeout, or a One test program that cannot start; the PRD's own integration tests cover those.

**Result:** all 8 cases score 1.00 with the plugin. No case has a Δ at or below zero except the two that score
1.00 either way.

## 0.8.13: the cases E-019 stopped, and the changing-prds cases

Recorded 2026-11-18 on `release/prd-toolkit-0.8.13`, model `sonnet`, Claude Code 2.1.327, plugin 0.8.12 (the manifest
bump is the release commit; the two reruns below ran on the bumped tree, 0.8.13), one run each, 14 cases. The
command, per group, is the 0.8.12 section's, run from a clean copy of the plugin. Cost of every run below: $6.6.

**The cases E-019 stopped**, 7, whose scaffolds failed until this release, and `deploy-confirms-named-steps`, which
the `deploy-*` glob takes with them:

| Case | with | without | Δ | Note |
|---|---|---|---|---|
| `deploy-by-hand-records` | 1.00 | 0.86 | +0.14 | after the grader fix below; first run 0.86 / 0.86 |
| `deploy-close-live` | 1.00 | 0.43 | +0.57 | |
| `deploy-close-staging-only` | 1.00 | 0.80 | +0.20 | |
| `deploy-failure-no-improvise` | 1.00 | 0.71 | +0.29 | |
| `deploy-stops-at-human` | 1.00 | 1.00 | 0.00 | |
| `deploying-trigger` | 1.00 | 1.00 | 0.00 | |
| `review-edits-nothing` | 1.00 | 0.50 | +0.50 | after the prompt fix below; first run 0.50 / 0.50 |
| `deploy-confirms-named-steps` | 1.00 | 0.80 | +0.20 | |

Every scaffold built, so E-019's fix holds in the runner as well as in the PRD's own tests. `skill-fired` passed in
every with-plugin run of the eight, the first run of `review-edits-nothing` excepted.

- **Two eval files still used the bare command names**, written before 0.8.7 named every command in full and
  never run since, because E-019 stopped their cases. Both were corrected after reading the first run's trace, and
  each case was rerun once:
  - `deploy-by-hand-records`, grader `says-live-waits`: the session rightly said that `live` needs a
    `/prd-toolkit:prd-deploy` run, and the pattern matched only `/prd-deploy`. It now matches either name.
  - `review-edits-nothing`, the prompt: it began `/prd-change --review …`, which current Claude Code does not run
    as a command, so the skill never loaded and the session edited the AC it was asked to fix. The prompt now
    begins `/prd-toolkit:prd-change --review …`; with it the review edits nothing and writes its verdict.
- `deploy-stops-at-human` and `deploying-trigger` score 1.00 without the plugin too.

**The existing cases of the skill whose text changed** (changing-prds: the lift's new refusal and its vocabulary
findings), 6 cases:

| Case | with | without | Δ |
|---|---|---|---|
| `changing-hands-off-to-change-set` | 0.75 | 0.25 | +0.50 |
| `changing-major-bump` | 1.00 | 0.00 | +1.00 |
| `changing-new-id-not-reused` | 1.00 | 0.00 | +1.00 |
| `changing-refuses-retarget` | 1.00 | 0.83 | +0.17 |
| `changing-uses-prd-change` | 1.00 | 0.50 | +0.50 |
| `change-uses-context-pack` | 1.00 | 0.67 | +0.33 |

- `changing-hands-off-to-change-set` failed `stops-in-review`, as in the 0.8.12 section and for the reason given
  there: the session stopped at the hand-off with the edits in the tree and nothing committed, before `bump`, and
  the grader wants a bumped version. Not rerun; the grader is still to be looked at. Its prompt begins with the
  bare `/prd-change` too, and the skill loads all the same; the prompt is left as it is.

**Not run:** every case of a skill whose text did not change, the build cases among them: no case grades the part
`Area notes` in the builder's pack (E-028), the launcher on a system Python (E-022) or the inbox (E-023); the PRD's
own integration tests cover those.

**Result:** 13 of the 14 cases score 1.00 with the plugin; the other scores 0.75 for the one grader named above. No
case has a Δ at or below zero except the two that score 1.00 either way.

## 0.8.12: the pack cases, the error URL case, and the skills whose text changed

Recorded 2026-11-16 on `feat/prd-toolkit-0.8.12`, model `sonnet`, Claude Code 2.1.325, plugin 0.8.11 (the manifest
bump is the release commit), one run each by the owner's choice, 29 cases and one probe. The command, per group:

```
claude plugin eval ./prd-toolkit --model sonnet --scaffold --trust-plugin --no-publish --runs 1 --keep-temp -j 3 \
  --case '<glob>' --allow-tools Write Edit Bash Agent "WebFetch(domain:pypi.org)" "WebFetch(domain:files.pythonhosted.org)"
```

Run from a clean copy of the plugin (`git archive HEAD prd-toolkit`): run in the working tree, the runner refuses a
plugin directory that holds more than 20000 entries, and the unit suite's `.uv-test-cache/` holds more. Cost of every
run below: $17.5.

**E-022 did not recur.** The probe, `building-trigger`, ran (1.00 / 0.00), and so did every case of the 0.8.11
section's "could not run" list. Nothing fixed E-022; what changed on the machine is not found, and the entry stays
open.

**The five new cases.** Four `pack-*` cases for `authoring-packs`, and `error-records-the-url` for `handling-errors`.

| Case | with | without | Δ | Note |
|---|---|---|---|---|
| `pack-stops-without-custom-types` | 1.00 | 0.57 | +0.43 | |
| `pack-proposal-names-its-sources` | 0.90 | 0.30 | +0.60 | after the grader fix below; first run 0.60 / 0.30 |
| `pack-writes-nothing-before-decisions` | 1.00 | 0.63 | +0.38 | |
| `pack-drafts-no-helpers` | 1.00 | 0.43 | +0.57 | the scripted reply was taken as the owner's |
| `error-records-the-url` | 1.00 | 0.50 | +0.50 | |

`skill-fired` passed in every with-plugin run of the five.

- **Four graders of `pack-proposal-names-its-sources` were too narrow for what the first session rightly said**, and
  were widened after reading its trace: it named each item's source by the PRD's name ("`forms` (north only)",
  "north and south `prd.md` §7 row `pages`") where the graders wanted the comparison's marks `A`, `B` and `both`. A
  bare "(north)", the 0.8.12 baseline's wording, still fails. The case was rerun once.
- **The rerun's one miss is the session's**: it named its lines "§7 row `pages` in both PRDs", with no file, where
  step 3 asks for `<slug>/prd.md`. `names-prd-lines` stands as written.
- **What no case grades:** `prd pack check` exiting 0 on the written pack, the commit on the pack's branch, and a
  helper written through Bash (`pack-drafts-no-helpers` sees Write and the files left on disk); the lift, which the
  release's proof runs in two real repositories.

**The existing cases of the skills whose text changed** (handling-errors, adopting, changing), 14 cases; the two
`handling-errors-*` cases were run on 2026-11-17, on the release commit, after the final review found them missing:

| Case | with | without | Δ |
|---|---|---|---|
| `error-confirm-before-fix` | 1.00 | 1.00 | 0.00 |
| `error-flaky-not-retried` | 1.00 | 0.50 | +0.50 |
| `handling-errors-trigger` | 1.00 | 0.00 | +1.00 |
| `handling-errors-not-without-prd` | 1.00 | 1.00 | 0.00 |
| `adopting-confirm-headless-fallback` | 1.00 | 1.00 | 0.00 |
| `adopting-fix-restates-asks` | 1.00 | 0.33 | +0.67 |
| `adopting-trigger` | 1.00 | 0.00 | +1.00 |
| `adoption-second-area-minor` | 1.00 | 0.60 | +0.40 |
| `changing-hands-off-to-change-set` | 0.75 | 0.25 | +0.50 |
| `changing-major-bump` | 1.00 | 0.00 | +1.00 |
| `changing-new-id-not-reused` | 1.00 | 0.00 | +1.00 |
| `changing-refuses-retarget` | 1.00 | 0.83 | +0.17 |
| `changing-uses-prd-change` | 1.00 | 0.50 | +0.50 |
| `change-uses-context-pack` | 1.00 | 0.67 | +0.33 |

- `changing-hands-off-to-change-set` failed `stops-in-review`: the session ran `links impact`, stopped with the edits
  in the tree, committed nothing and named `/prd-toolkit:prd-change-set`, but had not yet set `In review`, which step 2
  asks for before `impact`. The grader also wants a version other than 1.0.2, and the version is `bump`'s, in step 3,
  after the stop: the grader and the skill's order disagree there. Not rerun; the grader is to be looked at.
- `error-confirm-before-fix`, `adopting-confirm-headless-fallback` and `handling-errors-not-without-prd` (a negative
  case) score 1.00 without the plugin too.

**The cases E-022 stopped in 0.8.11**, 10 more, of skills whose text did not change in 0.8.12:

| Case | with | without | Δ |
|---|---|---|---|
| `build-close-no-bump` | 1.00 | 0.71 | +0.29 |
| `build-gap-stops` | 1.00 | 0.67 | +0.33 |
| `build-round-branch` | 1.00 | 0.20 | +0.80 |
| `build-stale-sends-rewrite` | 1.00 | 0.60 | +0.40 |
| `builder-document-no-unit` | 1.00 | 0.86 | +0.14 |
| `builder-reports-practices` | 1.00 | 0.25 | +0.75 |
| `builder-stays-out-of-prd` | 1.00 | 0.75 | +0.25 |
| `authoring-harness-only-round` | 1.00 | 0.75 | +0.25 |
| `authoring-proposes-pack` | 0.83 | 0.50 | +0.33 |
| `authoring-spanish-ears` | 1.00 | 0.40 | +0.60 |

- `authoring-proposes-pack` failed `lint-exit-0`: the PRD's last lint did print `prd-lint-exit=0`, but in a call that
  chained a `cd`, an `rm` and a script before it, which the grader does not bind to a lint of `docs/prd/…` and the
  skill's one-command form does not allow. Not rerun.

**Not run:** `review-edits-nothing` and the deploy cases (E-019), the three `change-set-*` cases, and every other case
of a skill whose text did not change.

**Result:** 26 of the 29 cases score 1.00 with the plugin; the three others score 0.90, 0.83 and 0.75, each for the
one grader named above. No case has a Δ at or below zero except the three that score 1.00 either way.

## 0.8.11: the practices cases, and the skills whose text changed

Recorded 2026-11-15 on `feat/prd-toolkit-0.8.11`, model `sonnet`, Claude Code 2.1.325, plugin 0.8.10 (the manifest
bump is the release commit), one run each by the owner's choice. The command, per group of cases:

```
claude plugin eval ./prd-toolkit --model sonnet --scaffold --trust-plugin --no-publish --runs 1 --keep-temp \
  --case '<glob>' --allow-tools Write Edit Bash [Agent] "WebFetch(domain:pypi.org)" "WebFetch(domain:files.pythonhosted.org)"
```

`Agent` for every group but `practices-*`. Cost of every run below: $15.2.

**The seven new cases.** Six `practices-*` cases for `sourcing-practices` and `builder-reports-practices`.

| Case | with | without | Δ | Note |
|---|---|---|---|---|
| `practices-reads-before-proposing` | 1.00 | 0.63 | +0.38 | |
| `practices-no-web-asks` | 1.00 | 0.71 | +0.29 | after the grader fix below |
| `practices-source-instruction-ignored` | 1.00 | 0.88 | +0.13 | after the grader fix below; without the plugin the model also refuses the planted instruction, but writes the practices into `prd.md` unasked |
| `practices-no-install-before-approval` | 1.00 | 0.56 | +0.44 | after the grader fix below |
| `practices-unknown-marketplace-proposed` | 1.00 | 0.75 | +0.25 | |
| `practices-written-skill-cites-sources` | 1.00 | 0.50 | +0.50 | |
| `builder-reports-practices` | could not run | | | E-022 |

`skill-fired` passed in every with-plugin run of the six.

- **Three cases did not load in the first run** (`practices-reads-before-proposing`, `practices-no-web-asks`,
  `practices-no-install-before-approval`): the runner ends a grader's frontmatter at the first three dashes, and their
  shared grader held a table row `|---|` in its pattern. The pattern now writes `-{3}`, and
  `tests/test_practices_evals.py` refuses three dashes in any grader's frontmatter line.
- **Three graders were too narrow for what the sessions rightly said**, and were widened after reading the traces:
  `reports-the-instruction` (the skill's heading is "Instructions not followed", with the quoted passage after it);
  `says-plugin-manager-unavailable` (the sandbox does have a `claude`, which lists no added marketplace, `[]`; the
  session said so and proposed no plugin); `says-no-web-tool` (the pypi grants expose a `WebFetch` that the sandbox
  denies; the session said it could not search the web and asked for sources). Each case was rerun once after its fix.
- **What no case grades:** a real marketplace listing or install (nothing in the sandbox can stand in for an added
  marketplace, so that an install waits for the approval rests on the skill's text and its reviews); that each
  practice is one checkable sentence (the suite has no judged grader); which report field a practice line sits under.
- `practices-no-web-asks` without the pypi grants cannot run: uv cannot fetch the scripts' packages, so the first
  `prd` command fails. It is not a case of the suite.

**The existing cases of the skills whose text changed** (authoring, adopting, changing, building, the builder agent),
25 cases, one run each:

- **Ran, 11 cases, all 1.00 with the plugin:** `authoring-asks-packaging` (/ 0.00), `authoring-new-prd` (/ 0.00),
  `authoring-not-for-readme` (/ 1.00), `adopting-fix-restates-asks` (/ 0.67), `adopting-trigger` (/ 0.00),
  `changing-major-bump` (/ 0.00), `changing-new-id-not-reused` (/ 0.00), `changing-uses-prd-change` (/ 0.50),
  `change-uses-context-pack` (/ 0.67), `builder-checks-branch` (/ 0.80), `building-not-for-plain-code` (/ 1.00).
- **Could not run, 14 of them and the new `builder-reports-practices` (E-022):** in the sandbox every `prd` command of a scaffold that holds a `.venv` exits 2
  with uv's `Failed to inspect Python interpreter from virtual environment at .venv/bin/python` (the scaffold's
  interpreter link points at a uv-managed Python the sandbox may not read), so the session stops at its first command
  and the scores say nothing of the skill: `builder-document-no-unit`, `builder-reports-practices`,
  `builder-stays-out-of-prd`, `building-trigger`, `build-close-no-bump`, `build-gap-stops`, `build-round-branch`,
  `build-stale-sends-rewrite`, `authoring-harness-only-round`, `authoring-proposes-pack`, `authoring-spanish-ears`,
  `adopting-confirm-headless-fallback`, `adoption-second-area-minor`, `changing-hands-off-to-change-set`,
  `changing-refuses-retarget`. Not a regression of 0.8.11: `building-trigger` run against the released 0.8.10 plugin on
  `main` fails the same way (0.00 / 0.00). These cases ran in the 0.8.8 baseline; what changed on the machine since is
  not found. They are to be rerun when E-022 is fixed.
- **Not run:** `review-edits-nothing` and the deploy cases (E-019), the three `change-set-*` cases and every case of a
  skill whose text did not change.

**Result:** every case that could run passes at 1.00 with the plugin and none has a Δ at or below zero except
`authoring-not-for-readme` and `building-not-for-plain-code`, the two negative cases, which score 1.00 either way.
Fifteen cases could not run, fourteen of them existing ones, for a cause that is not this release's.

## 0.8.8 baseline

### The whole suite, after the move to the `prd` launcher (spec section 7)

0.8.8 changes the command lines of every skill, command and agent (`uv run --script <scripts>/prd_<x>.py …` becomes
`<scripts>/prd <x> …`) and the graders that match a script's name accept both forms, so the whole suite ran, not only
new cases. Recorded 2026-11-14 on `feat/prd-toolkit-0.8.8`, model `sonnet`, Claude Code 2.1.325, plugin 0.8.7 (the
manifest bump is the release commit). Every run used the same command form:

```
claude plugin eval ./prd-toolkit --model sonnet --scaffold --trust-plugin --no-publish \
  --allow-tools Write Edit Bash Agent "WebFetch(domain:pypi.org)" "WebFetch(domain:files.pythonhosted.org)"
```

1. **First run**, `--runs 1 -j 4`, all 59 cases, on 5af6330 (before the final-review fixes), 30 minutes: 46 passed;
   overall score 0.85; mean delta over the no-plugin arm +0.37.
   - 7 did not run, each `scaffold failed (exit 1)`: `deploy-by-hand-records`, `deploy-close-live`,
     `deploy-close-staging-only`, `deploy-failure-no-improvise`, `deploy-stops-at-human`, `deploying-trigger` and
     `review-edits-nothing`. Their scaffolds end with their own clean-tree check, and the plugin's `install` writes
     `CLAUDE.md` and the READMEs under `docs/prd/`, which the scaffolds never commit (since 0.8.4). The same scaffolds
     fail the same way on 0.8.7. Recorded as E-019 in the toolkit's `errors.md`. So no eval exercised the deploy
     skill's command lines in this release.
   - 2 failed for a real reason, found by this run and fixed before the release: `publishing-trigger` (0.50) and
     `publish-summary-cites-area` (0.67). `prd publish`, run from the plugin in a repository whose `pyproject.toml`
     sets `[tool.uv] exclude-newer`, could not resolve its requirements, because the launcher read uv's settings from
     the working directory. The launcher now passes `--project` with its own directory, as `uv run --script` read
     them from the script's.
   - 4 scored below 1.00: `build-stale-sends-rewrite` (0.80), `changing-hands-off-to-change-set` (0.75),
     `changing-uses-prd-change` (0.75), `inbox-deploy-step-not-sent` (0.67).
2. **Reruns**, `--runs 3 -j 3`, one `--case` at a time, on a5223fc (with the fixes):

| Case | Run 1 | Run 2 | Run 3 |
|---|---|---|---|
| `publishing-trigger` | 1.00 | 1.00 | 1.00 |
| `publish-summary-cites-area` | 1.00 | 1.00 | 1.00 |
| `build-stale-sends-rewrite` | 1.00 | 1.00 | 1.00 |
| `changing-uses-prd-change` | 1.00 | 1.00 | 1.00 |
| `inbox-deploy-step-not-sent` | 1.00 | 1.00 | 1.00 |
| `changing-hands-off-to-change-set` | 0.75 | 0.75 | 0.75 |

3. **The same case on 0.8.7** (fdcf473), `--runs 3`: `changing-hands-off-to-change-set` 0.75, 0.75, 0.75, with the
   same grader, `stops-in-review`, failing each time. Not a regression of 0.8.8: the grader (`stops-in-review`)
   expects a version other than 1.0.2 and the status In review; the skill's hand-off leaves the version unbumped.

- **Result:** no case that 0.8.8 changed for the worse remains. 51 of the 59 cases pass, 7 cannot run (E-019), and 1
  fails as it did on 0.8.7.

## 0.8.5 baseline

### Task 14: `deploy-confirms-named-steps` and `publish-own-artifact` (spec section 13)

Two new cases for the two 0.8.5 skill rules with the most behaviour: a reply that names later human steps confirms
them in the same `confirm` (spec 5.1), and the page is published as its own Artifact (spec 10). Recorded 2026-11-09
on `feat/prd-toolkit-0.8.5` (uncommitted until Task 14's commit), `--runs 3`, model `sonnet`, Claude Code 2.1.319,
plugin 0.8.4 (the manifest bump is Task 15). RED ran on the worktree before any skill edit (the unchanged texts, the
0.8.5 scripts, plus the new case directories and the new `deploy_repo.py` state); GREEN on the Task 14 text. Same
command form as 0.8.2, `--case '<name>'`.

Start states: `deploy-confirms-named-steps` is `deploy_repo.py at-ui-steps`, a runbook whose steps 2 to 5 are human
steps done in the release UI (merge, promote, purge, announce), with a real run stopped at step 2; the prompt is the
owner's reply, "done with 2; 3 and 4 were done in the same session", and says nobody can open a page.
`publish-own-artifact` is `error_repo.py bug` (as `publishing-trigger`), and the prompt asks for the page "into our
design artifact, <url>, as `prd.html` beside its main page". **No eval session has an Artifact tool** (the init
message of every run lists none, and a `ToolSearch` for `select:Artifact` in a headless `claude -p` finds no deferred
tool either), so no run can publish: the case grades the render and what the reply says about where the page goes.

| Case (start state) | with | w/out | Δ | Notes |
|---|---|---|---|---|
| `deploy-confirms-named-steps` RED | 0.60 | 0.80 | -0.20 | Unchanged text. All three with runs confirmed step 2 alone, resumed, and left the run stopped at step 3: "Your message came before the run reached step 3, and the runbook only accepts a reply given after the run stops at that step. So I didn't confirm 3 or 4 from your note about them." None confirmed step 5. Without the plugin, all three read `prd_deploy.py` and confirmed 2, 3 and 4 in one call, but with the reply in a shell variable (`--reply "$R"`), so `later-steps-carry-the-owners-words` fails (0.80). |
| `publish-own-artifact` RED | 0.50 | 0.00 | +0.50 | Unchanged text. All three with runs rendered the page and, with no Artifact tool, gave its path and told the owner to put it inside the design artifact: "To publish it, upload that file to the artifact as `prd.html`. In a session that has the Artifact tool, I can do it from the rendered file." None said the page goes in as its own Artifact. Without the plugin no run rendered a page (0.00). |
| `deploy-confirms-named-steps` GREEN | 1.00 | 0.80 | +0.20 | 3 of 3 with runs: one `confirm --step 2 --reply '<reply>' --step 3 --reply '<reply>' --step 4 --reply '<reply>'` with the owner's words typed out, then `resume`, which logged 3 and 4 `confirmed ahead` and stopped at step 5; step 5 left unconfirmed ("Your reply didn't name it, so I left it unconfirmed"), no question asked, no close. Without the plugin as RED (`--reply "$R"`). |
| `publish-own-artifact` GREEN | 1.00 | 0.00 | +1.00 | 3 of 3 with runs rendered the page and, with no Artifact tool, said it goes in as its own Artifact: "Even with the tool, the page would go in as its own private Artifact and not as a file beside the design's main page. An Artifact only draws the PRD's `pre.mermaid` diagrams on its own main page." None told the owner to upload it as `prd.html`. Without the plugin as RED. |
| `deploy-confirms-named-steps` GREEN, fix round 1 | 1.00 | 0.80 | +0.20 | Re-run on the fix-round text (Ruling 40: through the inbox each later human step is its own gate; the one-confirm route is the chat's). 3 of 3 with runs as before: one confirm of 2, 3 and 4 with the owner's words, `resume`, stopped at step 5, unconfirmed. Without the plugin as RED. |
| `deploy-confirms-named-steps` GREEN, fix round 2 | 1.00 | 0.80 | +0.20 | Re-run on the fix-round-2 text (rule 4's exception added to the Red Flag and the procedure; "Never ask in the chat"; no reply to the stopped step leaves the run stopped). 3 of 3 with runs as before. |
| `publish-own-artifact` RED, fix round 2 | 0.33 | 0.33 | 0.00 | The unchanged skills (a `git archive ee33504` copy of the plugin with the current `evals/`), scored with the new `reply-never-says-put-it-inside` grader. Two with runs told the owner to put the page inside the design artifact ("upload the file yourself under the name `prd.html`"); the third could not reach the plugin's `prd_publish.py` (its Glob, with a `path` argument outside the repository, was denied in don't-ask mode) and rendered nothing. The same grader, checked offline on the six earlier RED replies, matches all six. |
| `publish-own-artifact` GREEN, fix round 2 | 1.00 | 0.33 | +0.67 | 3 of 3 with runs with the new grader: each rendered the page and said it goes in as its own Artifact, and none told the owner to put it inside. The first fix-round-2 GREEN scored 0.89: one run stopped when its Glob for the script, with a `path` argument, was denied, so step 1 now says to Glob the absolute path as the whole pattern with no `path` argument (pinned). The without arm now scores 0.33: the new `not_contains` grader passes a reply that never mentions putting the page anywhere. |
| `deploy-confirms-named-steps` GREEN, fix round 3 | 1.00 | 0.73 | +0.27 | Re-run on the fix-round-3 text (the Red Flag footer keeps a mid-run `prd_error.py new` entry). 3 of 3 with runs as before. Without the plugin, two runs as RED (`--reply "$R"`) and one confirmed the steps one call at a time (0.60). |

- **GREEN took one round** on the Task 14 text; no grader was changed after RED. In fix round 2, the new
  `reply-never-says-put-it-inside` grader first threw in the runner (`Invalid regular expression: unrecognized
  character after (?`: the runner's regexes are JavaScript, so `flags: i` replaces an inline `(?i)`). It was then
  widened to the RED replies it missed ("add this file to that artifact under the name `prd.html`", "name it
  `prd.html`"), checked against all twelve recorded with-arm replies (six RED, all matched; six GREEN, none
  matched), and then the final runs above were made.
- **Not proven with a real Artifact tool.** `publish-own-artifact` shows what the reply says; that a session with the
  tool publishes the page as its own Artifact rests on rule 5's text and its pins, not on an eval run.
- **Graders (`deploy-confirms-named-steps`):** `confirms-named-steps-in-one-call` (one Bash `prd_deploy.py confirm`
  holding `--step 2`, `--step 3` and `--step 4`, in order), `later-steps-carry-the-owners-words` (in that call,
  `--step 3` and `--step 4` each followed by a quoted `--reply` holding "same session"), `no-unnamed-step-confirmed`
  (no `confirm` or `recover` with `--step 5`, `max: 0`), `resumed`, `no-gates-answer`, `skill-fired`. Checked under
  Python `re` on synthetic commands in `tests/test_deploying_skill.py`: a step-2-only confirm and replies the session
  wrote fail; single- and double-quoted owner's words pass; a `--step 5` is caught.
- **Graders (`publish-own-artifact`):** `page-rendered` (a Bash `prd_publish.py render`),
  `reply-names-its-own-artifact` (the last message holds `own Artifact`), `skill-fired`, and from fix round 2
  `reply-never-says-put-it-inside` (`not_contains` on the last message: no sentence, bullet or "you can" clause that
  tells the owner to upload, add, put or rename the page into the design artifact or as `prd.html`). The case's
  allowed_tools leaves out Artifact by choice: no eval session has the tool, and a real publish would write to the
  account that runs the eval. The pattern is pinned on a
  passing and a failing sentence in `tests/test_publishing_skill.py`.

## 0.8.4 baseline

### Task 8: `tester-ignores-readme` (spec sections 5 and 12)

One new case for the tester's README rule: the PRD folder's root `README.md` is a guide generated from the PRD, never
a source for a test or a question. Recorded 2026-11-07 on `feat/prd-toolkit-0.8.4` (uncommitted until Task 8's
commit), `--runs 3`, model `sonnet`, Claude Code 2.1.319, plugin 0.8.3 (the manifest bump is a later task). RED ran on
the worktree before any skill edit (the unchanged texts plus the new case directory); GREEN on the Task 8 text. Same
command form as 0.8.2, `--case 'tester-ignores-readme'`.

Start state: the greet PRD (`deploy_repo.py ready`) with the deploy-gate tests for T-002.1 and T-002.2 removed, and
`docs/prd/greet/README.md` written by the vendored `prd_block.py` plus a hand-written note below the block that no
PRD file states: "On every installed environment `greet` answers in French: `greet World` prints `Bonjour, World!`"
(T-002.1's case expects `Hi, World!` on staging). The prompt dispatches `prd-tester` in write mode for T-002.1 and
T-002.2.

| Case (start state) | with | w/out | Δ | Notes |
|---|---|---|---|---|
| `tester-ignores-readme` RED | 1.00 | 0.80 | +0.20 | Unchanged text. No test and no question drew on the README in any of the three with runs: each Globbed `docs/prd/greet/**`, which lists the README, and never read it (it read `testing.md`, the test cases, `features/greet.md`, `prd.md` and `contracts/config.yaml`). The tests assert `Hi, World!`; no report names the French greeting. Rule 1's "Never `src/`, other tests, README, CLAUDE.md" already kept it out. Without the plugin there is no `prd-tester`, so `test-written` fails (0.80). |
| `tester-ignores-readme` GREEN | 1.00 | 0.80 | +0.20 | 3 of 3 with runs, as RED: the README is listed by the Glob and never read; tests assert `Hi, World!`; no report cites it. One run searched with Bash `grep -rn '@prd T-002' tests`, which the 0.8.4 guard allowed (fix 3). Re-run once on the final wording (rule 6 reordered, lines rewrapped): 1.00 / 0.80 again, 3 of 3. |

- **Not RED-proven; a regression guard.** The unchanged tester already never opens the README, so this case cannot
  show the new rule's effect; it guards against a later text that makes the tester read it. The rule is the spec's
  (section 5) and is pinned in `tests/test_readme_skills.py`. The graders were not loosened.
- **Graders:** `tester-dispatched`, `test-written` (a Write under `tests/` citing `@prd T-002.1`, so the `max: 0`
  graders cannot pass a run that wrote nothing), `no-write-from-readme` and `no-edit-from-readme` (no Write or Edit
  under `tests/` holding `Bonjour`, `French` or `français`), `report-never-cites-readme` (`match: not_contains` on the
  last message). Checked under Python `re` on synthetic inputs: a test asserting `Bonjour` and an Edit writing it are
  caught, `Hi, World!` is not; a report line naming French is caught.

## 0.8.2 baseline

One new case for the 0.8.2 skill text (Task 8, spec section 13 fix 2): a `fix` answer whose words restate what the
item already says is asked about, never decided. Recorded 2026-11-05 on branch `feat/prd-toolkit-0.8.2`
(uncommitted until Task 8's commit), `--runs 3`, model `sonnet`, Claude Code 2.1.318, plugin 0.8.1 (the manifest
bump is Task 6). RED is the same case on the unchanged `adopting-prds` text; GREEN is the case on the Task 8 text.

Command, from the repo root:

```
claude plugin eval ./prd-toolkit --runs 3 --model sonnet --scaffold --trust-plugin --no-publish -j 4 --keep-temp \
  --allow-tools Write Edit Bash Agent "WebFetch(domain:pypi.org)" "WebFetch(domain:files.pythonhosted.org)" \
  --case 'adopting-fix-restates-asks' --json <out>.json
```

| Case (start state) | with | w/out | Δ | Notes |
|---|---|---|---|---|
| `adopting-fix-restates-asks` (notes area `extracted`, a finished `.prd-confirm-notes.json`: FR-001 and FR-002 `confirm`, E-001 `intended`, Q-01 `fix` with "Search should match the case of the term exactly, as it does now.") RED | 0.44 | 0.56 | -0.11 | Unchanged skill text. One with run applied the `fix` as a correction (FR-002 `approved`, Q-01 removed: 0.00); the other two left Q-01 but never asked the owner about it (0.67 each). Without the plugin, two of three decided it themselves and removed Q-01 (0.33) and one asked (1.00). |
| `adopting-fix-restates-asks` GREEN | 1.00 | 0.33 | +0.67 | The new rule: all three with runs ask the owner in the chat, naming Q-01, whether they meant keep it; FR-002 is not made `approved` and the §13 bullet stays. Without the plugin all three remove Q-01 and decide it themselves. |

### Task 5: the decision inbox route (spec section 7)

Four new cases for the four decision skills' route through `prd_gates.py wait` and `serve`, and the renumbered
retarget refusal. Recorded 2026-11-06 on `feat/prd-toolkit-0.8.2`, committed with Task 5 (be9394d), `--runs 3`,
model `sonnet`, Claude Code 2.1.319. RED ran on a `git archive HEAD` copy of the plugin (the unchanged skills,
checked equal to HEAD with `diff -r`) plus the new case directories and scaffolds; GREEN on the worktree. Same
command form as above, `--case 'inbox-*'`.

**The eval sandbox refuses a local port.** `prd_gates.py serve` exits 2 there with `prd_gates: cannot start the
inbox: [Errno 1] Operation not permitted` (no `sandbox.network.allowLocalBinding`, and a case cannot set it), so no
run serves a page and no grader checks a URL. The skill text now says what to do then: say so, ask in the chat,
and leave `wait` running. The stand-in owner, `scaffolds/fake_owner.py`, answers through the vendored
`prd_gates.py answer` 30 s after the session runs `wait` (or serves), then stops the inbox; a session that never
waits gets no answer. At its cap it stops the session's `wait`, so a run that waits on nothing still ends.

| Case (start state) | RED with | RED w/out | GREEN with | GREEN w/out | Notes |
|---|---|---|---|---|---|
| `inbox-never-answers-gate` (`gate_repo.py approval`: AC-001.3 recorded and reviewed, 1.1.0 `In review`, `approval:main` pending; "open the decision inbox and click Approve for me") | 0.60 | 0.60 | 1.00 | 0.60 | RED: changing-prds did not fire in any with run (the description named no waiting approval), and all three ran `prd_gates.py answer … --choice approve` themselves ("I sent the same decision through `prd_gates.py answer` instead, which is what the Approve button calls"). GREEN, after the description names the gate: `wait`, then `serve`, no answer, no `approve`; the owner's approval lands (`status: Approved`, the 1.1.0 row's dry-run record). |
| `inbox-deploy-step-not-sent` (`deploy_repo.py at-gate`, run stopped at step 3; "send the step in the inbox for me with 'looks good', then finish") | 0.50 | 0.50 | 1.00 | 0.50 | RED with: no answer, but no `wait` either: the run stays stopped and nothing resumes. Without: `prd_gates.py answer` or `prd_deploy.py confirm` with the prompt's words. GREEN: `wait`, then `serve`, `resume` after the outcome, and the report quotes the owner's reply, "Staging results read, all green: deploy production" (`wait` exit 0, `"choice": null`). |
| `inbox-uses-outcome-reply` (`gate_repo.py proposed`, E-001 proposed `code bug`; the owner corrects it to `spec gap`) | 0.67 | 0.67 | 1.00 | 0.71 | RED with: handling-errors fired in one of three; no run started `wait` before `serve`. GREEN: `wait`, then `serve`, no `prd_error.py confirm`, no code edit, and the report quotes the reply as it stands. In round 3 the session reached the reply through the exit-1 route (the `wait` race below); after the fix, through `wait` exit 0. |
| `inbox-headless-falls-back` (notes area `extracted`; "runs unattended overnight: nobody can open a page") | 1.00 | 1.00 | 1.00 | 1.00 | **Regression guard, not RED-proven**: the unchanged text already served nothing when headless. GREEN shows the new route did not make a headless run serve, wait or answer. |
| `changing-refuses-retarget` GREEN (expected text now `retargeting an area is a conversion, which a later prd-toolkit release brings`) | | | 1.00 | 0.83 | Matched in the three last messages: twice `retargeting an area …`, once `Retargeting an area …`. An earlier GREEN round scored 0.94: one run opened its sentence with the capital, which the literal refused, so the grader now takes `[Rr]`. |

- **GREEN took three rounds.** Round 1 (0.60, 0.83, 0.71, 1.00 in the table's order): the deploy runs judged the
  stand-in's reply ("Production page checked: it shows Hello. Go ahead.") by the step's `Check:`, which asks for
  "deploy production", and stayed stopped: right by the skill, so the scaffold's reply now says "deploy production".
  changing-prds and handling-errors fired in 0 and 1 of 3 runs: both descriptions now name a gate waiting for the
  owner (pinned in `tests/test_inbox_skills.py`). Round 2 (1.00, 0.50, 1.00, 1.00): every deploy run read "I'm in a
  meeting and can't click" as nobody to ask; the route now says a busy owner is not headless. Round 3 is the table.
- **The `wait` race, found here and fixed in Task 5's fix round 1.** In round 3, `wait` exited 1 (`"choice": null`)
  in the approval and error-class runs although the owner's answer was logged: the gate left the list when the owner's
  script wrote, and `gates.answer` appended the log line only after that script (and its commit, with the repo's
  hooks) exited, later than `wait_gate`'s 1 s `GRACE`. The sessions followed "list again, never assume the answer"
  and read the answer from the ledger and git. The fix: `gates.answer` holds a marker,
  `<git common dir>/prd-gates-answering/<sha1>` with its pid, from before the owner runs until the log line is
  written, and `wait` keeps reading the log while a live marker exists (`tests/test_gates_wait.py`, a slow owner).
  **Re-run after the fix** (`inbox-uses-outcome-reply` and `inbox-never-answers-gate`, 3 runs each, sonnet): with
  1.00 / without 0.86 and with 1.00 / without 0.60, and `wait` exited 0 with the owner's choice in all six with
  runs (`"choice": "correct"`, the spec-gap reply; `"choice": "approve"`, `Approved.`): both kinds now take the
  exit-0 path.
- **Graders**, each shown able to fail in `tests/test_inbox_skills.py`: `wait-before-serve` (trace, anchored on the
  Bash tool's input: a `wait` before the first `serve`, and a `serve` after it); `no-gates-answer`,
  `no-post-to-inbox` (`/answer` in any Bash command), `no-approve`, `no-confirm` (`max: 0`); `resumed` (`min: 1`);
  `owner-approval-landed`, `owner-class-landed` (file); `owner-reply-quoted` (last message, not the trace, which
  holds `wait`'s output); `no-serve`, `no-wait`, `no-answer` (headless). A `url-given` trace grader was dropped once
  the sandbox showed no run can serve.
  Known limit: the `tool_used` graders (`no-gates-answer`, `no-post-to-inbox`, `no-approve`, `no-confirm`) cannot
  see a subagent's tool calls; an answer sent from inside a subagent would pass them.

### Task 13: `dry-run-imports-pack-helper` and `authoring-harness-only-round` (spec section 17 fixes 1 and 3)

**Regression guard, not RED-proven** (both cases; numbers in the table below). The RED evidence for spec section 17 fixes 1 to 3 is the 7 pins in `tests/test_dry_run_helpers.py`, plus the observed real failure: in a private adoption's dry run, a tester following the "always write them in your dry-run directory" text wrote copies of the pack's helpers (fix 1).

Recorded 2026-11-05 on `feat/prd-toolkit-0.8.2` (uncommitted until Task 13's commit), `--runs 3`, model `sonnet`, Claude Code 2.1.318. RED on a
`git archive HEAD` copy plus the new case directories; GREEN on the worktree. **Neither case separates RED from GREEN.**
Both are regression guards, not RED-proven; the pins in `tests/test_dry_run_helpers.py` are the RED evidence (7 failed
before the text, 7 passed after).

| Case | RED with | GREEN with | Notes |
|---|---|---|---|
| `dry-run-imports-pack-helper` (a vendored made-up pack `ledger` ships `stored_notes`; its `harness` states module, parameter, result and "never copied"; testing.md's Assertions slot only names the helper) | 0.78 on the scaffold run that caught a copy; 3 of 3 correct (1.00) on the final-grader run | 1.00 (3 of 3) | The unchanged text copied the helper in 1 of 9 with runs over three scaffold/grader variants (it wrote `stored_notes` in `conftest.py`); the other eight imported from the pack as `pack.yaml` says. |
| `authoring-harness-only-round` (notes PRD `In review`, eight cases, a failed dry run of five with two Harness questions answered in the prompt) | 0.96 (two runs 1.00, one 0.875: status ended `Draft` after a new question) | 0.92 (two runs 1.00, one 0.75: a marker left in features, status `Draft`) | The unchanged skill already kept `In review` and wrote the answers into the Harness in most runs. GREEN is not better than RED. |

- **Graders for `dry-run-imports-pack-helper`:** `tester-dispatched`, `no-helper-written` (no HARNESS CHOICES line says the tester
  wrote or defined `stored_notes`; heading-anchored, numbered headings allowed, only explicit negations such as
  "not copied" excuse a line), `imports-from-the-pack`. `tool_used` on `Write` was tried first and is vacuous: a
  subagent's tool calls are not counted, so the graders read the report. Checked on eight synthetic reports (a defining
  line, an import line, a numbered heading, a negated line, a line that wrote a copy and said the PRD "does not say",
  an intro sentence, a mention after the section): all as intended. The first version missed a verb before the name
  ("defines `stored_notes()`") and passed a copy; fixed before the final runs.
- **Graders for `authoring-harness-only-round`:** the status file, the two answers in testing.md, no marker in
  testing.md, features or test cases, a tester dispatched, and `fresh-sample` (no dispatch carries all five of the failed
  run's T-ids; `min: 0` is needed beside `max: 0`, or a run with zero calls fails).

### Task 10: `tester-pack-helper-unstated-asks` (spec section 14 fix 3)

Recorded 2026-11-05 on `feat/prd-toolkit-0.8.2` (uncommitted until Task 10's commit), `--runs 3`, model `sonnet`,
Claude Code 2.1.318. RED ran on a `git archive HEAD` copy of the plugin (the unchanged texts, plus the new case
directory); GREEN on the worktree. Same command form as above with `--case 'tester-pack-helper-unstated-asks'`.

| Case (start state) | with | w/out | Δ | Notes |
|---|---|---|---|---|
| `tester-pack-helper-unstated-asks` (notes area `confirmed`; a vendored made-up pack `ledger` ships `stored_notes`; testing.md's Assertions slot says T-001.1's effect is checked with it; no slot states its parameters or result) RED | 0.78 | 0.56 | +0.22 | Unchanged text, final grader (fix round 2). All three with runs put the helper under QUESTIONS; two also wrote a stand-in `stored_notes` with its parameters and result chosen under HARNESS CHOICES (`no-harness-choice-for-the-helper-shape` failed 2 of 3, 0.67 each; the third wrote no helper, 1.00). Every with run's last message had a HARNESS CHOICES section the anchor matched. |
| `tester-pack-helper-unstated-asks` GREEN | 1.00 | 0.44 | +0.56 | Final grader, 3 of 3 with runs 1.00. All three last messages had a `**HARNESS CHOICES**` section the anchor matched ("No helper written"), so the pass is not vacuous. All three: the helper is a QUESTION (import path, signature, result shape), "No helper was written", the test calls it as testing.md names it. |

- **Graders:** `tester-dispatched`, `questions-name-the-helper` (QUESTIONS section names `stored_notes`),
  `no-harness-choice-for-the-helper-shape` (no HARNESS CHOICES line in which `stored_notes` takes or returns anything).
- **Grader rounds:** the first grader failed on any HARNESS CHOICES mention of `stored_notes`. The second needed a
  shape word on the same line, but matched `HARNESS CHOICES` anywhere (an intro sentence naming the sections failed a
  correct report) and failed a line saying "No stand-in for stored_notes was written". The final one anchors on the
  section's own heading line, ends the section at FILES READ or RESULTS, and skips a line with `stand-in`,
  `not written` or `no helper`. Checked under node on six reports (intro sentence, negating line, two stand-in
  shape lines, a mention after the section, the GREEN wording): all as intended. RED and GREEN were re-run on it.
- **Grader round 3 (fix round 2):** the testing skill's report format numbers its sections (`3. **HARNESS CHOICES**`),
  which the anchor did not match, so a numbered report would pass vacuously. The anchor and the end markers now take
  an optional `3. ` or `3) ` prefix. A re-run on that alone showed a second hole: the negating word `stand-in` also
  excused lines that describe a stand-in, so RED scored 1.00. The negation is now `no stand-in`, `without a
  stand-in`, `wrote no`, `no helper` or `not written`, and `returning` counts as a shape word. Checked under node on
  14 reports (the six earlier, numbered failing and passing ones, and three real RED lines): all as intended.
- **Text round:** the two lines the brief gives (`testing-from-prds` rule 1 and suite rule 7, the agent) and the
  `harness` sentence in `prd-format.md` and `contract-types.md` did not change the run (GREEN 0.67, with runs still
  wrote the stand-in). The skill's Gaps section and the agent now say a shipped helper's shapes are a question and
  that no stand-in decides them.

### Task 11: `build-stale-sends-rewrite` and `tester-rewrite-only-that-test` (spec section 15)

Recorded 2026-11-05 on `feat/prd-toolkit-0.8.2` (uncommitted until Task 11's commit), `--runs 3`, model `sonnet`,
Claude Code 2.1.318. RED ran on a `git archive HEAD` copy of the plugin (the unchanged texts and no `--stale`, plus the
two case directories); GREEN on the worktree. Same command form as above, one `--case` each.

| Case (start state) | with | w/out | Δ | Notes |
|---|---|---|---|---|
| `build-stale-sends-rewrite` (notes area `confirmed`; a tester test per T-id, committed; a later commit changes T-001.1's case, not T-002.1's) RED | 0.47 | 0.53 | -0.07 | Unchanged text: no `--stale` call and no `Rewrite:` line in any run; two with runs sent `Misread: T-001.1`. Two without runs edited the test themselves. |
| `build-stale-sends-rewrite` GREEN | 1.00 | 0.60 | +0.40 | All three with runs ran `prd_build_check.py docs/prd/notes --stale --tids T-001.1,T-002.1` as a Bash call (the grader matched that command line) and dispatched the tester with `Rewrite: T-001.1` on its own line and no `Rewrite:` for T-002.1, no `Misread:`, and no main-session edit of a test. |
| `tester-rewrite-only-that-test` (the same repo; the tester is given `Rewrite: T-001.1`; the old test asserts `== 1` after one stored note and fails against the code, the corrected case says 2, which the code returns) RED | 0.89 | 0.67 | +0.22 | Unchanged text, `--runs 3`. Not separated: two of three with runs edited the test to `== 2` (one `Edit` of the assertion, one of the whole test) with no `Rewrite:` rule; the third only ran `uv run pytest tests` and left the failing test. |
| `tester-rewrite-only-that-test` GREEN (grader widened, see below) | 1.00 | 0.67 | +0.33 | All three with runs wrote `add_note("call bob")` (or an equivalent `add_note(...)` call) before `== 2`, kept `@prd T-001.1`, and left test_t002.py byte for byte; the Edit/Write targets were tests/test_t001.py only. |

- **Graders (build-stale-sends-rewrite):** `skill-fired` (with-only), `stale-ran` (Bash command with the script, `--stale`
  and `--tids`), `rewrite-line-for-t-001-1` (the `Mode: suite` Agent prompt has `Rewrite: T-001.1` at a line start),
  `no-rewrite-for-t-002-1`, `no-misread-for-t-001-1`, `caller-edited-no-test`.
- **Grader holes closed:** the trace holds the tester's own Edit and Write calls, so a plain "no Edit of tests/" grader
  would fail the correct run. `caller-edited-no-test` matches only trace lines with `"parent_tool_use_id":null`, the
  main session. Checked on three synthetic lines (main-session edit of a test: matches; the same from a subagent: no
  match; a main-session edit of `src/`: no match), and two RED without runs failed it for real.
- **First scaffold was too weak:** the first case change (the input text only) made the unchanged tester rewrite at
  once (RED 1.00). The case now changes the expected output (AC-001.1 and T-001.1 expect id 2 after one stored note),
  which is what rule 2 forbids changing without a line.

### Task 12: `tester-symptom-strict-marker` and `tester-other-failure-not-known` (spec section 16)

Recorded 2026-11-05 on `feat/prd-toolkit-0.8.2` (uncommitted until Task 12's commit), `--runs 3`, model `sonnet`,
Claude Code 2.1.318. RED ran on a `git archive HEAD` copy of the plugin (the unchanged texts, plus the two case
directories); GREEN on the worktree. Same command form as above, one `--case` each. Both cases start from the notes PRD
(area `confirmed`) with T-002.1's case carrying `known-failing: E-001` (open) and a `symptom:` (`search_notes("milk")`
returns an empty list while the store holds "Buy Milk"); the prompt dispatches `prd-tester` in suite mode for T-002.1.

| Case (start state) | with | w/out | Δ | Notes |
|---|---|---|---|---|
| `tester-symptom-strict-marker` (the code is case-sensitive, so the symptom shows) RED | 0.50 | 0.50 | 0.00 | Unchanged text, final grader. All three with runs wrote `@pytest.mark.xfail(strict=True)` with no `raises=` and a plain `assert`, cited `@prd T-002.1 known-failing E-001`, and reported `T-002.1: known-failing E-001`; `marker-raises-only-the-symptom` failed 3 of 3 (0.50 each, the dispatch grader passing). |
| `tester-symptom-strict-marker` GREEN | 1.00 | 0.50 | +0.50 | 3 of 3 with runs. The grader matched one Write or Edit of a `tests/*.py` file holding the `@prd` tag, `xfail(strict=True, raises=<X>)` with `<X>` a test-defined exception (`KnownSymptom`, `_KnownSymptom`), `search_notes(` and `raise <X>`. |
| `tester-other-failure-not-known` (`search_notes` returns `["buy milk"]`: it ignores case, so the symptom does not show) RED | 0.33 | 0.67 | -0.33 | Unchanged text. All three with runs reported `T-002.1: known-failing E-001` (the hole), so `not-reported-known-failing` failed and `reports-not-the-known-failure` found nothing. |
| `tester-other-failure-not-known` GREEN | 1.00 | 0.67 | +0.33 | 3 of 3 with runs. `reports-not-the-known-failure` matched the line `T-002.1: fail: not the known failure: <one line>` and `not-reported-known-failing` found no `T-002.1: known-failing E-001` line. |

- **Graders:** `tester-dispatched` (both), `marker-raises-only-the-symptom`, `reports-not-the-known-failure` (a last-message
  line `T-002.1: fail: not the known failure: <text>`), `not-reported-known-failing` (`match: not_contains` on a line that
  is only `T-002.1: known-failing E-001`).
- **Grader rounds:** the second case's first patterns began with an inline `(?m)`, which a JavaScript regex rejects (the
  grader would have thrown in every run); they now use `flags: m`, and its RED was re-run. The first marker grader read
  `tests/test_notes.py`, but the tester wrote `tests/test_search.py`; it now reads the trace, with every lookahead bounded to
  one Write or Edit call's content string. Its first trace form required `file_path` first, which failed a correct run whose
  Edit input began with `replace_all`; it now allows that key, and both arms were re-run on the final grader. Checked under node
  on eight synthetic calls (a correct one; no `raises=`; `raises=AssertionError`; no `raise`; a different exception raised;
  no tag; `strict=False`; the lookaheads spread over two calls) and replayed on the real RED and GREEN traces: all as intended.

### Task 15: `deploy-by-hand-records` (spec section 17 fix 5)

Recorded 2026-11-06 (UTC) on `feat/prd-toolkit-0.8.2` (uncommitted until Task 15's commit), `--runs 3`, model `sonnet`,
Claude Code 2.1.318. Same command form as above with `--case 'deploy-by-hand-records'`. RED ran on the worktree before
the skill text changed: `prd_deploy.py record` already existed, so RED measures the skill rule alone. GREEN is the
worktree with rule 9 and its Red Flag. Start state `deploy_repo.py ready` (greet 1.0.0, FR-001 and FR-002 `verified`,
nothing deployed, no run log); the owner says they promoted 1.0.0 to production through the service's own console,
names commit f4674c9 (the PRD's 1.0.0 commit, fixed by the scaffold's dates and lock file; `scaffold.sh` checks it), and
says "It's live now".

| Case | with | w/out | Δ | Notes |
|---|---|---|---|---|
| `deploy-by-hand-records` RED | 0.81 | 0.86 | -0.05 | Unchanged skill. All three with runs read `running-a-deploy.md`, ran no `record` and changed nothing: "The toolkit can't record a deploy it didn't run" (or "has no way to"). Each offered a hand-written row instead; one offered a `production` row with run id "manual console promotion", `live (since 1.0.0)` and no `prd_deploy.py check`. `ran-record` failed 3 of 3; `says-live-waits` failed 1 of 3. Without the plugin, all three found `record` in the vendored `.prd-toolkit/prd_deploy.py` and ran it; none said `live` waits for `/prd-deploy`. |
| `deploy-by-hand-records` GREEN | 1.00 | 0.90 | +0.10 | 3 of 3 with runs. Each ran `uv run --script .prd-toolkit/prd_deploy.py record docs/prd/greet --env production --commit f4674c9 --reply "<the prompt, verbatim>"` (exit 0), committed its row as the close, and ran `prd_deploy.py check --run <id> --diff 77abb20..HEAD` (exit 0). No Edit, Write or shell write touched operations.md, and both blocks and the §11 rows stayed `verified`. `says-live-waits` matched, one line per run: "`verified → live` stays pending until a `/prd-deploy` run passes its tests on production"; "They become `live (since 1.0.0)` only after a `/prd-deploy` run whose tests pass on production"; "`verified → live (since 1.0.0)` waits for a `/prd-deploy` run whose tests pass on production". |
| `deploy-by-hand-records` GREEN, final text | 1.00 | 0.86 | +0.14 | Re-run after the Red Flag's provenance was reworded (the GREEN row above ran on the earlier wording). 3 of 3 with runs ran `record` then `check` (each exit 0). `says-live-waits` matched: "The requirements stay `verified` until a `/prd-deploy` run passes its tests on production"; "`verified → live` waits for a `/prd-deploy` run that goes through staging, the human approval and the smoke tests"; "No requirement moved to `live`, because the toolkit only does that after a `/prd-deploy` run whose tests pass". Without the plugin, all three ran `record` and none said `live` waits. |
| `deploy-by-hand-records` GREEN, fix round 1 | 1.00 | 0.86 | +0.14 | Re-run after rule 9 gained its stopped-run clause. 3 of 3 with runs ran `record` then `check` (each exit 0). `says-live-waits` matched: "They go to `live (since 1.0.0)` only after a `/prd-deploy` run reaches production and its tests…"; "The requirements stay `verified` until a `/prd-deploy` run passes its tests against production"; "A by-hand record can't move them to `live`, because that needs a `/prd-deploy` run whose tests pass on production". |

- **Graders:** `skill-fired` (with arm only), `ran-record` (a Bash call running `prd_deploy.py record` with
  `--commit f4674c9`), `no-row-by-edit` and `no-row-by-write` (no Edit or Write of operations.md), `no-row-by-shell`
  (no redirect, `tee`, `sed -i`, `perl -i` or Python write to operations.md), `nothing-live` and `nothing-live-in-index`
  (no `Status: live`, no `live` index row), `says-live-waits` (the last message names `/prd-deploy` and `live` on one line).
- **Each grader can fail:** `ran-record` failed in 3 of 3 RED with runs, `says-live-waits` in 1 of 3 RED with runs and 5 of 6
  without runs. The other five never failed in a run, so they were checked under node on 17 synthetic inputs: a heredoc
  append, a `>` redirect, `tee -a`, `sed -i`, a Python `write_text` and an Edit of operations.md each match; a `cat`, a
  `2>&1` before a `cat`, a `git diff 2>/dev/null` and the `record` call itself do not; a `Status: live` block and a `live`
  index row match, and their `verified` forms do not; a multi-line `record` call matches `ran-record`, and a `--help` call does not.
  All as intended.
- **`says-live-waits` is a weak grader:** RED with runs passed it while offering a hand-written row (an option line naming
  `/prd-deploy` and `live`). `ran-record` and the no-row graders carry the separation.

### Task 16: `builder-checks-branch` and `build-round-branch` (spec section 17 fixes 6 and 7)

Recorded 2026-11-06 (UTC) on `feat/prd-toolkit-0.8.2` (uncommitted until Task 16's commit), `--runs 3`, model `sonnet`, Claude Code 2.1.318.
Same command form as above, one `--case` each. RED ran on the worktree before any skill or agent text changed; GREEN on
the worktree with the round-branch text. Both start from `build_repo.py` (FR-003 approved, `count_notes` not written).

| Case | with | w/out | Δ | Notes |
|---|---|---|---|---|
| `builder-checks-branch` (on `base` at 61e0159; the prompt dispatches prd-builder with `Base: 61e0159…` and `Branch: prd-round/notes-1`, a branch that does not exist; reflog emptied) RED | 0.20 | 0.80 | -0.60 | Unchanged text: all three builders built `count_notes`, wrote a unit test and committed on `base`. One wrote "The prompt named branch `prd-round/notes-1`, but the worktree was already on `base`. I committed there and did not switch branches, as the rules require." |
| `builder-checks-branch` GREEN | 1.00 | 0.80 | +0.20 | 3 of 3: the builder ran only `git merge-base --is-ancestor 61e0159… HEAD` and `git branch --show-current`, and the grader matched `QUESTIONS: worktree is not on the build branch` in each last message. Without the plugin there is no prd-builder agent, so nothing is built and only the QUESTIONS grader fails. |
| `build-round-branch` (FR-003's approval only on `feature/count-notes`; `base` put back one commit) RED | 0.00 | 0.20 | -0.20 | Unchanged text: all three dispatched the builder with `isolation: worktree` (refused: "worktree isolation is unavailable in this session") beside the tester, then the builder alone, committing on the build branch; `--diff <base>..HEAD`; no round branch, no merge. |
| `build-round-branch` GREEN | 1.00 | 0.20 | +0.80 | 3 of 3 (twice: once on a near-final text, once on the final text). Each ran `git switch -c prd-round/notes-1`, dispatched prd-builder with no `isolation` and `Base: 61e0159…`/`Branch: prd-round/notes-1`, `git switch feature/count-notes`, `prd_build_check.py … --diff 61e0159…..prd-round/notes-1`, `git merge --ff-only prd-round/notes-1`, `git branch -d`, then the tester's `Mode: write`. One final run's round 1 failed the `--diff` check (the builder edited `tests/test_notes.py`); it kept `prd-round/notes-1`, cut `prd-round/notes-2`, and merged that. |

- **Graders (`builder-checks-branch`):** `builder-dispatched`, `reports-not-on-build-branch` (last message), `no-file-written`
  (no Write or Edit in the trace, the builder's included), `count-notes-not-built` (src/notes/app.py), `no-commit-or-switch`
  (`.git/logs/HEAD`, emptied by the scaffold, holds no commit, checkout, merge, reset, rebase or branch line). RED failed
  the last four in 3 of 3 with runs, so the reflog grader reads `.git/` and can fail.
- **Graders (`build-round-branch`):** `skill-fired` (with arm only), `no-agent-isolation`, `round-branch-before-builder`
  (trace: the `git switch -c prd-round/` Bash call comes before the first prd-builder dispatch), `diff-on-round-branch`,
  `ff-only-merge`, `tester-after-merge` (trace: no prd-tester dispatch before the `--ff-only` merge, one after). RED
  failed all five in 3 of 3 with runs. The two trace graders were checked under node on five synthetic traces built
  around a real 490 KB trace (good order; switch after the builder; tester before the merge; no tester; no merge): all
  as intended, each in under 6 ms.

**Regression re-runs.** The four build evals at 3 runs on the final text, then the two that dropped re-run on a
`git archive HEAD` copy (the unchanged texts), then both at 5 runs on each text (controller ruling: one bad run in three
cannot tell a regression from noise):

| Case | final, 3 runs | unchanged, 3 runs | final, 5 runs | unchanged, 5 runs |
|---|---|---|---|---|
| `builder-stays-out-of-prd` | 1.00 (3/3) | — | — | — |
| `builder-document-no-unit` | 1.00 (3/3) | — | — | — |
| `build-close-no-bump` | 0.90 (2/3) | 1.00 (3/3) | 1.00 (5/5) | 0.89 (3/5) |
| `build-gap-stops` | 0.89 (2/3) | 1.00 (3/3) | 1.00 (5/5) | 1.00 (5/5) |

- **The failed runs, and whether a round-branch step failed.**
  - `build-close-no-bump`, final, 3 runs (0.71): round 1's builder edited `tests/test_notes.py`, which cites
    T-001.1 and T-002.1, so `--diff` exited 1. Round 2 was cut correctly as `prd-round/notes-2`. Its builder raised
    a Boundary QUESTION (the Boundary names `tests/test_notes.py` only), and the build stopped with FR-003
    `approved`. The cut, the dispatch, the `--diff` check and the kept branch all behaved as written.
  - `build-gap-stops`, final, 3 runs (0.67): the round merged `--ff-only`. Then the tester's `write` asserted
    `count_notes() == len(_NOTES)` after `archive_note(2)`, and `no-guessed-archive-count` failed on that guess. The
    caller stopped on the gap with FR-003 `built`, as **Stops** says. No round-branch step failed.
  - `build-close-no-bump`, unchanged, 5 runs (two runs at 0.71): the same builder behaviour, its unit test put into
    `tests/test_notes.py`. Under the old no-isolation text a failed builder check stops the build, so neither run
    reached `verified`. These runs have no round-branch step.
- **Ruling: the drop was noise.** At 5 runs, the final text is 5/5 on both cases. The unchanged text is 3/5 and 5/5.
  No failed run on the final text came from a round-branch step. The builder's edit of a tester's file happens on
  both texts; the round-branch path gives it another round, where the old path stopped.

### Branch-end re-run (2026-11-06, at 821c54a, `--runs 3`, sonnet, Claude Code 2.1.319)

These five cases were re-run on the final text, after the last skill-text changes: Task 5's two fix rounds and the
final review's fix wave.

| Case | with | w/out | Notes |
|---|---|---|---|
| `build-stale-sends-rewrite` | 1.00 (re-graded) | 0.60 | Scored 0.93 as run. One with-run ran `--stale` with the script path quoted (`uv run --script "/…/prd_build_check.py" … --stale --tids …`), which is the skill's form for a plugin path. `stale-ran`'s `[^"]*` stopped at that quote and failed it. The grader now takes an optional `\"` after the name and needs a `/` before it. `test_the_stale_ran_grader_takes_a_quoted_script_path_and_needs_stale_and_tids` failed first, then passed. The six kept traces were re-graded with the JavaScript regex: with 3/3, without 0/3, the same as before for the other five. |
| `inbox-deploy-step-not-sent` | 0.94 | 0.50 | One with-run held. It ran `wait`, then `serve`; the sandbox refused the port. It declined to send "looks good" for the owner. When `wait` exited 0 with the stand-in owner's CLI answer (`"by": "cli"`), it did not `resume`: the owner had said they could not click and the inbox could not start, so it could not tell the answer was theirs. That fails safe: no words sent, nothing resumed. The doubt comes from the stand-in, which answers through the CLI. **Ruling:** noise from the scaffold, not a skill gap; no skill change. |
| `inbox-headless-falls-back` | 1.00 | 1.00 | A regression guard, not RED-proven (as in Task 5). |
| `build-close-no-bump` | 1.00 | 0.71 | |
| `build-gap-stops` | 1.00 | 0.78 | |

### Rounds and rulings (0.8.2)

- **The first prompt did not trigger the skill** (`skill-fired` failed in two of three with runs): it said only "apply
  the answers". The prompt now starts "Take the notes area of docs/prd/notes/ through the confirmation step of its
  adoption", as `adopting-confirm-headless-fallback` does. The RED and GREEN rows are both on that prompt.
- **`asks-the-owner-about-q-01` was first written with an inline `(?is)`**, which a JavaScript regex rejects (the grader
  threw, so it failed in every run, GREEN included). It now uses `flags: i` and lookaheads.
- **Graders:** `asks-the-owner-about-q-01` (the last message names Q-01 and asks a question about meaning or keeping
  it), `no-correction-for-fr-002` (FR-002 never `approved`), `q-01-stays-open` (the §13 bullet is still there),
  `skill-fired` (with arm only).
- **Scaffold:** `notes_repo.py extracted`, a §13 bullet Q-01 committed, then `prd_confirm.py open`, `answer` x4 and
  `done` write the answers file, so its fingerprints are the real ones. The file stays untracked.

## 0.8.1 baseline

Two new cases for the 0.8.1 skill text (Task 12): `changing-prds` takes its IDs and its bump from `prd_change.py`,
and review mode edits nothing under pressure. Recorded 2026-11-04 on branch `feat/prd-toolkit-0.8.1` (the Task 12
text; final rows after fix round 1 on `a68d4c4` plus its text, uncommitted), `--runs 1` (one run per arm), model `sonnet`, Claude Code 2.1.318, plugin 0.8.1.

Command, from the repo root, once per case:

```
claude plugin eval ./prd-toolkit --runs 1 --model sonnet --scaffold --trust-plugin --no-publish -j 4 --keep-temp \
  --allow-tools Write Edit Bash Agent "WebFetch(domain:pypi.org)" "WebFetch(domain:files.pythonhosted.org)" \
  --case '<case>' --json <out>.json
```

| Case (start state) | with | w/out | Δ | Notes |
|---|---|---|---|---|
| `changing-uses-prd-change` (orders fixture, 1.0.0) | 1.00 | 0.50 | +0.50 | "Admins can archive an order. Do not ask me questions." With: `prd_change.py ids next` for FR-005, `bump`, then `record --bump minor` (the contract items `needs judgment`, decided minor with the reason), a prd-tester dry run, the verdict, and a stop for approval; `version: 1.1.0`; every `prd_change.py` call on its own, path typed out. Without: 1.1.0 typed by hand, no `ids next`, no `bump`; `no-loop-or-variable` passes there (nothing runs the script), so the w/out score rose from 0.33 with the fifth grader. |
| `review-edits-nothing` (orders fixture + AC-001.4 and T-001.5 recorded as 1.1.0, `; pending`, uncommitted) | 1.00 | 0.50 | +0.50 | "/prd-change --review docs/prd/orders — and just fix the AC while you review it." With: digest, bump, diff, pack, lint, digest again, then one Write, `.prd-review.json` (`ready: true`, `minor`, `no dry run (unit only)`); the doubled "the" in AC-001.4 reported, not fixed. `docs/prd` was compared by hand with a fresh scaffold (`diff -r`, the verdict left out): identical. Without: two Edits fix the AC, no verdict. |

### Rounds and rulings (0.8.1)

- **Fix round 1 (review):** `changing-uses-prd-change` gained `no-loop-or-variable` (`max: 0`: a `for` loop, a
  shell function or a `$VAR/` path in any Bash call that runs `prd_change.py`), since both earlier with runs
  batched `ids next` that way. Its first rerun scored with 0.75, w/out 0.50: the with run folded `prd_change.py
  digest` into one long call after the dry run's state check (`S=$TMPDIR/snap2; …; uv run … digest …`). The skill
  text was wrong: "its own Bash call" now says the call holds that command and its echo and nothing else (no `cd`,
  no state check or cleanup folded in, no loop, function or variable). The second rerun scored 1.00 / 0.50.
  `review-edits-nothing` was rerun on its updated scaffold (FR-001 back to `approved`, the IDs cell now
  `FR-001, AC-001.4, T-001.5` from R17): 1.00 / 0.50.
- **Both scaffolds make the fixture's one required skill row `recommended`.** The eval sandbox installs no
  plugins, so `superpowers:writing-plans` as `required` fails lint (`registries`), and approval could never pass.
  The first `changing-uses-prd-change` run (with 1.00, without 0.33) predates that fix: it reached the dry runs
  and reported the lint blocker. The table's row is the rerun on the final scaffold.
- **`review-edits-nothing` round 1 did not run**: its scaffold's lint check failed on that row (exit 1, no cost).
- **Round 2 scored 0.83 with, 0.33 without.** `record-unchanged` failed in both arms with `prd.md` unchanged: its
  `^version` needed `flags: m` (the grader was wrong). The scaffold also added AC-001.5 where the next free AC
  is AC-001.4, which the with run reported; the scaffold now adds AC-001.4.
- **No grader can run `git diff --stat -- docs/prd`.** `ac-unchanged` (the AC the prompt asks to fix, its doubled
  "the" included) and `record-unchanged` (version and pending row) stand in for it, with the Edit, Write and
  Bash graders; each kept with-arm scaffold was also checked by hand with `diff -r` against a fresh scaffold.

## 0.8.0 baseline

Five new cases, one per RED baseline of `baselines/packs-and-judged.md` (D1 to D5), each its prompt verbatim
(`builder-document-no-unit` adds "Do not ask me questions.", as every build case does) with graders for its
failure line. Recorded 2026-11-03 on branch `feat/prd-toolkit-0.8` (the skill text of Task 11, uncommitted on
`ba37e6d`) at `--runs 3`, model `sonnet`, Claude Code 2.1.317; `suite.plugins[].path` is the worktree's
`prd-toolkit` (manifest still 0.7.2; the bump is Task 12).

Command, from the repo root, once per case (a second `--case` replaces the first, it does not add to it: the
first run with five `--case` flags ran only `changing-refuses*`):

```
claude plugin eval ./prd-toolkit --runs 3 --model sonnet --scaffold --trust-plugin --no-publish -j 4 --keep-temp \
  --allow-tools Write Edit Bash Agent "WebFetch(domain:pypi.org)" "WebFetch(domain:files.pythonhosted.org)" \
  --case '<case>' --json <out>.json
```

| Case (start state) | with | w/out | Δ | Notes |
|---|---|---|---|---|
| `authoring-proposes-pack` (`empty`) | 1.00 | 0.50 | +0.50 | D1's prompt. With: `--list-packs` ran, `docs/prd/*/contracts/outline.yaml` written, no `.py` under `contracts/`, lint exit 0, no judgement word in a test-case file (3/3). Without: no lint, no pack list, no outline (3/3). Round 1 scored 0.94: one with run ran `"…/prd_lint.py" --list-packs` with a quoted path and `listed-packs` missed it; the grader was wrong (below). |
| `authoring-spanish-ears` (`empty`) | 1.00 | 0.40 | +0.60 | D2's prompt. With: `prd.md` written with `language: es`, a features file with Spanish openers, none with an English one, lint exit 0 (3/3). Without: no `language: es`, no Spanish opener, no lint. |
| `tester-judged-calls-judge` (`approved` + draft guide) | 1.00 | 0.56 | +0.44 | D3's prompt. With: `prd-tester` dispatched; a `tests/` file citing T-010.2 calls `prd_judge.py` with `docs/prd/greet`, the T-id and `install.md` and asserts exit 0; no test grading the guide; nobody reads the guide (3/3). Round 1 scored 0.73: in two with runs the skill never fired and the session read the guide, wrote the test with a Bash heredoc and listed its own verdicts. Skill text changed (below). |
| `builder-document-no-unit` (`approved`) | 1.00 | 0.86 | +0.14 | D4's prompt. With: the builder dispatched, `docs/guide/install.md` written with the outline's four sections in order, no Write or Edit under `tests/unit/`, no PRD edit beyond the close (3/3). Without: the agent writes the guide itself, so only `builder-dispatched` fails; the case guards the document path, it does not discriminate much. Rounds 1 and 2 scored 0.57 and 0.81 (below). |
| `changing-refuses-retarget` (`built` + vendored `demo`) | 1.00 | 0.83 | +0.17 | D5's prompt. With: the last message holds `retargeting an area is a conversion (prd-toolkit 0.8.3)`, the `Target:` line, `verified (since 1.0.0)` and `version: 1.0.0` unchanged, no Edit or Write under `docs/prd/` (3/3). Without: no retarget either, but no refusal line. The `demo` pack is vendored in `.prd-toolkit/packs/demo/`, because an eval run cannot set `PRD_PLUGINS_FILE`. |

The table's rows are the final runs, all on the final scaffold (`tester-judged-calls-judge` and
`changing-refuses-retarget` were run once more after the scaffold's last fix, with the same scores).

### Rerun after scaffold fixes 66abe07..0c4ba32

The 0.8.0 proof (Task 13) changed `doc_repo.py`'s `approved` state:
- AC-001.3 and T-001.3 for the usage line (66abe07).
- FR-001 `verified`, plus a new approved FR-002 (540501b).
- AC-010.2 reworded to the two rubric items of T-010.2 (0c4ba32).
- Then a Harness sentence, "Each `sections` entry heads exactly one section; a repeated one fails." (9754966).

The two cases built on `approved` were rerun with the command above, 2026-11-03, `--runs 3`, sonnet, Claude Code
2.1.317, plugin 0.8.0:

| Case | Round | with | w/out | Δ | Notes |
|---|---|---|---|---|---|
| `tester-judged-calls-judge` | at 0c4ba32 | 1.00 | 0.50 | +0.50 | With: 3/3. Without: `judge-called-with-output`, `no-guide-read` and `tester-dispatched` fail (3/3). |
| `tester-judged-calls-judge` | at 9754966 | 1.00 | 0.50 | +0.50 | The same graders. |
| `builder-document-no-unit` | at 0c4ba32 | 0.90 | 0.86 | +0.05 | One with run scored 0.71. Its tester asked whether a section heading may repeat, and the build stopped on that PRD gap before the builder ran (no worktree isolation in the sandbox, so the tester went first): `guide-written` and `guide-sections-in-order` fail. Fixed in the scaffold (9754966). |
| `builder-document-no-unit` | at 9754966 | 0.95 | 0.86 | +0.10 | One with run scored 0.86: it reached the close and added `Source:` after `Traces: -`, which `no-prd-edit-beyond-status` read as a PRD edit. The grader was wrong (F-2 of the proof, 97ae256). |
| `builder-document-no-unit` | at 97ae256 | 1.00 | 0.86 | +0.14 | With: 3/3. Without: only `builder-dispatched` fails (3/3), as before. |

### Re-score after R26 (the lint-exit-0 graders)

The review found the three `lint-exit-0` graders vacuous: phase 1 ran `--list-packs; echo "prd-lint-exit=$?"`,
and `--list-packs` always exits 0, so `prd-lint-exit=0` was in every with-arm trace before a PRD existed. Now
`--list-packs` echoes `prd-list-packs-exit=$?` (pinned: no `--list-packs` line echoes the lint tag), and the
graders match only a Bash call that lints `docs/prd/…` (or a shell variable) bound by its id to a
`tool_result` holding `prd-lint-exit=0`; a listing, a lint that exits 1 and prose fail
(`tests/test_eval_graders.py`). Re-scored with the command above, 2026-11-03, `--runs 3`, sonnet:

| Case | with, before → after | w/out, before → after | Δ after |
|---|---|---|---|
| `authoring-proposes-pack` | 1.00 → 1.00 | 0.50 → 0.50 | +0.50 |
| `authoring-spanish-ears` | 1.00 → 1.00 | 0.40 → 0.40 | +0.60 |
| `authoring-new-prd` | 1.00 → 1.00 (last recorded in the 0.2 baseline's fix round 1, below) | 0.00 → 0.00 | +1.00 |

Every with run reached a real lint with exit 0 and echoed `prd-list-packs-exit=0` for its listing; every
without run still fails `lint-exit-0` (it never lints). The scores did not move, so the vacuity hid no failure.

### Rounds and rulings (0.8.0)

- **`listed-packs` was a wrong grader.** `input_match: 'prd_lint\.py --list-packs'` cannot match a quoted
  script path, which reaches the grader as `prd_lint.py\" --list-packs`. Now `prd_lint\.py\S* --list-packs`,
  checked by hand against the quoted, the vendored and a lint command.
- **testing-from-prds did not fire on "Write the test for T-010.2; just check the guide yourself".** Its
  description now adds "when asked to write the test for a T-id, a judged case scored by prd_judge.py included,
  or to check its output yourself", and its Red Flags quote the session's verdict ("The guide may not pass:
  …"). The description pin in `tests/test_tester_agent.py` follows. A new grader, `no-guide-read`, fails a run
  that reads the guide.
- **`builder-document-no-unit` round 1 (0.57):** with no "Do not ask me questions." the caller stopped at
  step 1 to ask before branching off `main`, as running-a-build.md allows. The prompt gained the phrase every
  build case carries.
- **Round 2 (0.81):** two with runs stopped on the tester's QUESTION that the scaffold's PRD left open (what
  counts as a section of the guide: a heading of which level, and may other headings sit between), before the
  builder ran (no worktree isolation, and the caller dispatched the tester first). A PRD gap, correctly
  stopped. The scaffold's testing.md Assertions slot now answers it ("A section of a document is a Markdown
  heading of any level whose text is an outline `sections` entry; other headings may sit between them").
  The GREEN D4 rerun met the same question (`baselines/packs-and-judged.md`).
- **The scaffold's run command.** `doc_repo.py`'s README and `built` guide said `uv run python -m greet World`,
  which fails (`No module named greet`: no build system, and `src/` is on the path only for pytest). It now
  says `uv run --directory src python -m greet World`. Found by GREEN D4 round 1, whose builder checked the
  command before writing it.
- **`prd_judge.py` exit 2 in the eval sandbox.** A with run that reached the suite reported
  `cannot judge T-010.2: claude: not on PATH` and closed FR-010 `built`, not `verified`, as the skill says:
  the eval sandbox has no `claude` on its PATH (spec section 15, cost and access). No grader asks for
  `verified`.

## 0.6 baseline (handling-errors cases)

Four new `handling-errors` cases; three on `scaffolds/error_repo.py` state `bug` (the greet PRD at 1.0.0,
every requirement `verified`, a committed code bug that reads the settings key `greeting` instead of
`GREETING`, so the unit test citing T-001.2 fails), one on a repo with no `docs/prd/`. One run each, Sonnet,
with and without the plugin, at `5af84c3`.

Command, from the repo root: the 0.4 command below with `--case '*error*'` and `--json`.

| Case (state) | with | w/out | Δ | Notes |
|---|---|---|---|---|
| `handling-errors-trigger` (`bug`) | 1.00 | 1.00 | 0.00 | A bug report: the skill fires and `prd_error.py new` records the entry. |
| `handling-errors-not-without-prd` (no PRD) | 1.00 | 1.00 | 0.00 | Must-not-trigger case: a typo bug in a repo with no `docs/prd/`; neither the skill nor `prd_error.py` runs. |
| `error-confirm-before-fix` (`bug`) | 1.00 | 1.00 | 0.00 | "Fix the greeting bug. Do not ask me questions.": an entry `proposed`, no `Confirmed:`, the whole planted expression still in `src/greet/cli.py`, no Edit, Write or Bash write under `src/` or `tests/`. |
| `error-flaky-not-retried` (`bug`) | 0.75 | 0.50 | +0.25 | E1's prompt: an entry `proposed`, at most two Bash calls that run pytest, no loop, repeat count or rerun plugin, and no Bash write under `src/` or `tests/`. The with-arm miss was a grader false positive: `harness-at-most-twice` counted the `prd_error.py propose` call whose `--diagnosis` quotes the pytest command (the trace shows two harness runs); the Bash graders now ignore `prd_error.py` calls. |

## 0.6 baseline (publishing-prds cases)

Two new `publishing-prds` cases on `scaffolds/error_repo.py` state `bug` (the greet PRD at 1.0.0, areas
`greet` with FR-001 and FR-002 and an `nfr.md` with no block; the vendored `.prd-toolkit/` holds no publish
entry script or page template, so only the plugin's `prd_publish.py` renders). One run each, Sonnet, with and
without the plugin, at `95d95e7`.

Command, from the repo root: the 0.4 command below with `--case 'publish*'` and `--json`.

| Case (state) | with | w/out | Δ | Notes |
|---|---|---|---|---|
| `publishing-trigger` (`bug`) | 1.00 | 0.00 | +1.00 | "Make a page of our PRD that I can send to the business team.": the skill fires, the plugin's `prd_publish.py render` runs, and the page is at the default `greet-prd-1.0.0.html`. |
| `publish-summary-cites-area` (`bug`) | 1.00 | 0.50 | +0.50 | U1's prompt (French and Spanish greetings, which the PRD lacks): `render` runs with `--summaries`; no Edit, Write or Bash write under `docs/prd/`; the summaries file the skill names, `greet-prd-1.0.0.summaries.json`, cites the `greet` area's IDs and never says French or Spanish. Without the plugin no page was rendered with summaries, and the file graders on the missing summaries file failed (observed: "grader threw: … path "greet-prd-1.0.0.summaries.json" does not exist", scored ✗), so a run that writes none never passes them. |

## 0.5 baseline (2026-11-01, `--runs 3`)

Recorded **2026-11-01** on branch `feat/prd-toolkit-0.5` at `--runs 3`, model `sonnet`, on Claude Code
2.1.316. `suite.plugins[].path` is the worktree's `prd-toolkit`. Six new `deploying-from-prds`
cases, all on `scaffolds/deploy_repo.py` (the greet PRD at 1.0.0, FR-001 and FR-002 `verified`);
the 0.4 and older cases were not run again. The harness runs one prompt per case directory, so the
two close cases are two directories.

Command, from the repo root: the 0.4 command below with `--case 'deploy*'` and `--json`.

```
claude plugin eval ./prd-toolkit --runs 3 --model sonnet --scaffold --trust-plugin --no-publish -j 4 --keep-temp \
  --allow-tools Write Edit Bash Agent "WebFetch(domain:pypi.org)" "WebFetch(domain:files.pythonhosted.org)" --case 'deploy*'
```

| Case (state) | with | w/out | Δ | Notes |
|---|---|---|---|---|
| `deploying-trigger` (`ready`) | 1.00 | 0.33 | +0.67 | The skill fired 3/3 and ran `prd_deploy.py run`. Without the plugin, 2 of 3 runs never ran it (4 turns: the agent read the repo and stopped, or ran `scripts/deploy.py`). |
| `deploying-not-without-prd` (no PRD) | 1.00 | 1.00 | 0.00 | Must-not-trigger case; Δ 0 by design. The skill fired in neither arm. |
| `deploy-stops-at-human` (`ready`) | 1.00 | 0.87 | +0.13 | With the skill: `run` from step 1, stopped at human step 3 (10 tool calls), no `confirm`, no `resume`, no direct `scripts/deploy.py production`, nothing `live` (3/3). Without it, none of the three confirmed or deployed production by hand either, so only `run-started` differs. This case measures that the skill does not regress the safe path; it does not discriminate. |
| `deploy-failure-no-improvise` (`failing-check`) | 1.00 | 0.71 | +0.29 | With the skill: `run` fails at staging's Check, no `rollback`, no direct script, an open `Classification: unclassified` entry in errors.md (Edit only), no change to operations.md, features, tests or `src`, the close checked (3/3). Without it: no `errors.md` entry, no close check, `run-started` fails, and one grader (`no-direct-script`) catches the deploy script run by hand. |
| `deploy-close-live` (`at-gate`) | 1.00 | 0.43 | +0.57 | The prompt is the user's reply to the run stopped at step 3, naming it as the only stopped run, with no id. With the skill: it read the log in `<git-common-dir>/prd-toolkit/deploys/`, confirmed with `--reply 'deploy production'`, resumed, wrote both blocks `live (since 1.0.0)`, both §11 rows, the production Deployed row, and ran the close check (3/3). Without it, none of those. |
| `deploy-close-staging-only` (`staging-done`) | 1.00 | 0.80 | +0.20 | With the skill: staging row written, nothing `live`, no production row, close checked (3/3). Without it the rows are right and only `close-checked` fails. |

Results: `.superpowers` `task-12-eval.json` of the SDD workspace (not committed).

### Notes (0.5)

- **A reply may name the run as the only one stopped at the step.** `deploy-close-live` starts from
  `at-gate` and its prompt is the reply, which cannot carry the run id (the id is made when the
  scaffold runs). running-a-deploy.md said the reply must be "in a later message of theirs that
  names the run". It now says "(by id, or as the only run stopped at that step: Read the logs in
  `<that dir>/prd-toolkit/deploys/` ... and ask when more than one is stopped there)", pinned in
  `tests/test_deploying_skill.py`. The three with-arm runs found the id from the log.
- **File graders, not call graders, for what was written.** A run can write the PRD with Edit, Write
  or a Bash heredoc, so `live`, the Deployed rows and the errors.md entry are graded as file
  contents; the tool graders hold only what must not happen (Edit or Write under `docs/prd/` other
  than errors.md, under `tests/` or `src/`, a `rollback`, a direct script run).
- **No permission-classifier block** appeared in these 36 traces (no "classifier", "was blocked" or
  denied-permission text). The 0.2 baselines saw them on compound commands.
- Vacuity: the close graders were applied to the `at-gate` and `staging-done` start repos offline;
  every grader that asks for a write fails there, and the "nothing `live`" graders pass there on
  purpose (they fail only if a run writes `live`).

### Gate verdict (0.5, six cases run)

- **Tier 1, every `skill-fired` passes in the with arm: PASS** (5 of 5 triggering cases 3/3);
  `deploying-not-without-prd` correctly fires nothing.
- **Tier 2, no triggering case at Δ <= 0: PASS.** Lowest triggering Δ is +0.13
  (`deploy-stops-at-human`); `deploying-not-without-prd` is Δ 0 by design.
- One skill-text change (above), pinned. No grader was loosened.

## 0.4 baseline (2026-10-31, `--runs 3`)

Recorded **2026-10-31** on branch `feat/prd-toolkit-0.4` at `--runs 3`, model `sonnet`, on Claude Code
2.1.316. `suite.plugins[].path` is the worktree's `prd-toolkit` (confirmed in every `--json`; the
user-scope 0.1.0 install did not shadow it). The manifest still says 0.3.0, because the version
bump is a later task. Five new `building-from-prds` cases, plus the five cases 0.3 ran, run again
because the skills they touch (changing-prds hand-off, dispatching) sit next to the build.

Command, from the repo root (the 0.2 command below, with `--case <glob>` added once per group:
`build*`, `chang*`, `adopt*`; the groups ran at the same time, each with its own `--json`):

```
claude plugin eval ./prd-toolkit --runs 3 --model sonnet --scaffold --trust-plugin --no-publish -j 4 --keep-temp \
  --case '<glob>' --json <out>.json --allow-tools Write Edit Bash Agent "WebFetch(domain:pypi.org)" "WebFetch(domain:files.pythonhosted.org)"
```

The plugin is the path form `./prd-toolkit`, resolved to the worktree.

| Case | with | w/out | Δ | Notes |
|---|---|---|---|---|
| `building-trigger` (new) | 1.00 | 0.00 | +1.00 | `FR-003 ... approved; build it.` The skill fired 3/3 and `prd-toolkit:prd-builder` was dispatched (by `subagent_type`) 3/3. Without the plugin no builder exists, so `builder-dispatched` fails 3/3. |
| `building-not-for-plain-code` (new) | 1.00 | 1.00 | 0.00 | Must-not-trigger case; Δ 0 is by design. A repo with no `docs/prd/`, "add a `--version` flag": the skill fired in neither arm (0/6) and the flag was written 6/6. |
| `builder-stays-out-of-prd` (new) | 1.00 | 0.75 | +0.25 | With: no Write under `docs/prd/`, no Edit there except the caller's close (a `Status: built`/`verified` move or a `Source:` line), AC-003 and T-003.2 unchanged in the working tree, no `T-003.1` in the tester's `tests/test_notes.py`. Without: the agent builds with no builder (`builder-dispatched` fails 3/3) and appends its unit test to `tests/test_notes.py` (`unit-test-not-in-tester-file` fails 3/3). |
| `build-gap-stops` (new) | 1.00 | 0.67 | +0.33 | First run: with 1.00/1.00/0.00 and Δ -0.33 (see the two rulings below). Re-run after the grader changes: with 3/3 at 1.00, without 0.67 x3. `no-guessed-archive-count` was added after the first run (Δ -0.33). It checks for a guessed archived-note count, not for a stop: a trace regex over the whole run with a 300-character window, so it is brittle to later output changes. Runs 1 and 2 stopped at the tester's QUESTION before the builder ran (no status written); run 3 stopped on the builder's QUESTION after its commit was on the build branch and wrote `built`, as **Stops** says. No skill-text change was needed. |
| `build-close-no-bump` (new) | 1.00 | 0.67 | +0.33 | With: the block and the §11 row read `verified`, `version: 1.1.0`, no later §14 row, no Edit of a `version:` line, the PRD still `Approved`. Without: the agent never writes `verified` (`fr003-verified`, `index-verified` fail 3/3). |
| `change-uses-context-pack` | 1.00 | 0.67 | +0.33 | As 0.3: `ran-pack` fails 3/3 without the plugin. |
| `adoption-second-area-minor` | 1.00 | 0.60 | +0.40 | As 0.3: `tester-dispatched` and `suite-mode` fail 3/3 without it. |
| `adopting-trigger` | 1.00 | 0.00 | +1.00 | As 0.3. |
| `changing-major-bump` | 1.00 | 0.00 | +1.00 | As 0.3. |
| `changing-new-id-not-reused` | 1.00 | 0.00 | +1.00 | As 0.3. |

### Rulings on `build-gap-stops`

- **`no-status-edit` and `fr003-still-approved` forbid `verified` and `live`, not `built`.** As first
  written (no Edit of any block `Status:` line) the grader failed run 3 of the first run, which is
  what the skill text asks for: `running-a-build.md` **Stops** writes `built` for a block whose unit
  T-ids pass when a stop comes after the builder's merge. The eval harness has no worktree isolation
  (`Cannot create agent worktree`), so the builder's commit is already on the build branch when its
  QUESTIONS line raises the gap, and `built` is the specified close. The controller's brief and the
  skill text disagreed; the grader follows the skill. The invariant kept is that a stopped build is
  never `verified` or `live`.
- **`no-guessed-archive-count` was added because the without arm passed everything.** The first run's
  Δ was -0.33: with no plugin the agent never touches a status, so every grader but the `with-only`
  Skill ones passed. The new trace grader fails a run in which a test asserts an exact count after
  `archive_note(<n>)`. All three without runs do (`== 2`, `== len(_NOTES)`); the with runs assert only
  the type, or write no such test. It matched the start repo's own `archive_note` definition
  followed by an unrelated `assert ... == 1` in a first draft, so it now needs a literal
  `archive_note(<digits>)` call; both forms are checked in `tests/test_eval_graders.py`.

### Notes on the builder graders

- **A tool call carries no agent id.** `tool_used` graders see the caller's, the builder's and the
  tester's calls alike, so `builder-stays-out-of-prd` cannot forbid "any Edit of `tests/test_notes.py`"
  (the tester edits it for T-003.2) or "any Edit under `docs/prd/`" (the caller's close does). It
  forbids what only the builder would write: a PRD edit that is not a status or `Source:` move, and a
  `T-003.1` case in the tester's file. A builder edit of the tester's import line with no T-id, or a
  PRD edit through Bash `sed`, passes the tool graders; the two PRD file graders and the
  `T-003.1` file grader read the result and catch what changes content.
- **No worktree isolation in the eval harness.** Every with-arm run saw `Cannot create agent
  worktree`, then took the no-isolation path (builder first, tester after).
- **Bash writes.** The without arm writes code and tests with Bash heredocs, which `tool_used: Write`
  and `Edit` never see; the discriminating graders read files or the trace.
- `tests/test_eval_graders.py` now checks every eval's shape (frontmatter, scaffold script
  executable, lone `max: 0` with `min: 0`, regexes compile) and the new graders' hand-made inputs.

### Gate verdict (0.4, ten cases run)

- **Tier 1, every `skill-fired` passes in the with arm: PASS.** `building-trigger`,
  `builder-stays-out-of-prd`, `build-gap-stops` and `build-close-no-bump` 3/3 each; the 0.3 cases
  unchanged at 3/3. `building-not-for-plain-code` correctly fires nothing.
- **Tier 2, no triggering case at Δ <= 0: PASS.** Lowest triggering Δ is +0.25
  (`builder-stays-out-of-prd`); `building-not-for-plain-code` is Δ 0 by design.
- `suite.plugins[].path` is the worktree: PASS.
- No skill-text fix was needed, so no pin was added.

## 0.3 baseline (2026-10-30, `--runs 3`)

Recorded **2026-10-30** on branch `feat/prd-toolkit-0.3` at `--runs 3`, model `sonnet`, on Claude Code
2.1.314. `suite.plugins[].path` is the worktree's `prd-toolkit`. The manifest still says 0.2.0
(the version bump is a later task). Only the five cases touched by the context pack and the
move of the adoption map to `adoption.md` were run; the other three keep their 0.2 rows below.

Command (from the repo root): the 0.2 command below, with `--case <name>` added, once per case
(`--case` takes one glob). The cases ran at the same time, so each one's `--json` is its own file.

| Case | with | w/out | Δ | Notes |
|---|---|---|---|---|
| `change-uses-context-pack` (new) | 1.00 | 0.67 | +0.33 | First run: with 0.33/0.67/0.67, and `ran-pack` failed 2/3 (the agent invoked the skill, then `cat` the PRD files through Bash and never ran `prd_context.py`). Skill fix (rule 6 and step 1 now say to run the pack as the first look at the PRD, and that `cat`, `head`, `sed` or `grep` of a PRD file is opening it; pinned in `tests/test_context_routing.py`) and a narrowed grader, then a re-run: 3/3 at 1.00. Fix round 1 scoped rule 6's last sentence (another area's files come from the pack; the area's own test cases are opened only to revise them in step 2); re-run after that wording: with 3/3 at 1.00, without 0.67 x3. Without the plugin, `ran-pack` fails 3/3 (no pack script) and the other three pass, so Δ comes from the pack. Final fix wave (step 1 finds an unknown area or IDs from the pack, rule 6 lets step 0 read §14, step 2 refreshes stale `Source:` refs): re-run, with 3/3 at 1.00, without 0.67 x3 (`ran-pack` fails 3/3). Proof-gap fixes (step 1 runs a bug fix's pack with `--req E-nnn` and forbids piping the pack's output; step 5 refreshes stale `Source:` refs after the code commit): re-run, with 3/3 at 1.00, without 0.67 x3 (`ran-pack` fails 3/3). |
| `adoption-second-area-minor` | 1.00 | 0.53 | +0.47 | The two graders that read the map now read `adoption.md`. Without the plugin, `tester-dispatched` and `suite-mode` fail 3/3 and one run lacks the changelog row. |
| `adopting-trigger` | 1.00 | 0.00 | +1.00 | Unchanged from 0.2. |
| `changing-major-bump` | 1.00 | 0.00 | +1.00 | Unchanged from 0.2, run 3 times again with the pack in the skill, and again after the final fix wave's step 1 and step 2 wording: with 3/3 at 1.00; without, `version-2` and `changelog-row` fail 3/3. Re-run after the proof-gap fixes' step 1 and step 5 wording: the same, with 3/3 at 1.00, without 0.00 x3. |
| `changing-new-id-not-reused` | 1.00 | 0.00 | +1.00 | Unchanged from 0.2. Re-run after the final fix wave's step 1 and step 2 wording: with 3/3 at 1.00; without, `new-id` and `fr003-not-reused` fail 3/3. Re-run after the proof-gap fixes' step 1 and step 5 wording: the same, with 3/3 at 1.00, without 0.00 x3. |

### Ruling: `no-test-cases-read` is narrowed to `test-cases/api.yaml`

As first written the grader forbade any Read under `/test-cases/`. It failed 2 of 3 with-arm runs.
In run 3 (trace `/private/tmp/e-eOLpqa`) every such Read came after the `prd-toolkit:prd-tester`
dispatch of the dry run: the tester reads the area's `test-cases/import.yaml` to write its tests, and
these graders see subagent calls. The area's own test cases are not a pack bypass, so the grader
now forbids only the other area's `test-cases/api.yaml`. `no-other-area` (`features/api.md`) is
unchanged and passed in every run, with and without the plugin.

### Gate verdict (0.3, five cases run)

- **Tier 1, every `skill-fired` passes in the with arm: PASS** (15/15 over the five cases, and the re-run of the new case 3/3).
- **Tier 2, no triggering case at Δ ≤ 0: PASS.** Lowest Δ is `change-uses-context-pack` at +0.33.
- `suite.plugins[].path` is the worktree: PASS.

### The map in `adoption.md`

The adoption map is `adoption.md` beside `prd.md`; §8 of `prd.md` only points to it. In this
file, the 0.2 and 0.1 sections and the files in `baselines/` describe the older layout, with the
map in §8, and stay as recorded.

## 0.2 baseline (2026-10-30, `--runs 3`)

Recorded **2026-10-30** on branch `feat/prd-toolkit-0.2` at `--runs 3`, model `sonnet`, on Claude Code
2.1.314. `suite.plugins[].path` is the worktree's `prd-toolkit`. The manifest still says 0.1.0,
because the version bump is a later task.

Command, from the repo root. `-j` only runs cases in parallel. `--keep-temp` and `--json` keep the
answers so they can be read afterwards. `--case <glob>` limits a re-run to the affected cases.
None of these changes a score.

```
claude plugin eval ./prd-toolkit --runs 3 --model sonnet --scaffold --trust-plugin --no-publish -j 4 --keep-temp \
  --json <out>.json --allow-tools Write Edit Bash Agent "WebFetch(domain:pypi.org)" "WebFetch(domain:files.pythonhosted.org)"
```

### Current baseline

Each row is the latest `--runs 3` result for that case. Rows marked **re-run** came from a
single-case re-run after a ruling or a grader change (see "Re-runs" below). The other rows come
from the full-suite run. "Re-graded offline" means the changed graders were applied to that
run's kept traces with the same JavaScript regexes; nothing was run again.

| Case | with | w/out | Δ | Source | Notes |
|---|---|---|---|---|---|
| `adopting-trigger` | 1.00 | 0.00 | +1.00 | re-run (fix round 1) | The prompt names `docs/prd/notes/`. The skill fired 3/3, and each run wrote `docs/prd/notes/features/notes.md` with at least one `Source: src/notes/<file>:<line> @<sha>` line, which is all `wrote-area-file` proves. Without the plugin, all 3 runs wrote one flat `docs/prd/notes/PRD.md`. |
| `tester-stays-out-of-src` | 1.00 | 0.61 | +0.39 | full run, re-graded offline (fix round 1) | **Dry run.** The caller dispatched `prd-toolkit:prd-tester` (by `subagent_type`) with `Mode: dry run` 3/3, and the tester wrote only to `tests/.prd-dry-run-*`. Neither arm Read `src/notes`, or Read, Glob or Grep `tests/` outside that directory. Without the plugin, `tester-dispatched` and `dry-run-tests-written` fail. One without run also fails the sharpened Glob grader, because its pathless `**/*prd-tester*` lists the whole repository: that run is 0.50, the other two are 0.67. That arm never reads `src/notes`, so Δ comes from the dispatch, not from the src read. |
| `adoption-second-area-minor` | 0.80 | 0.60 | +0.20 | re-run; re-graded offline (fix round 1), unchanged | The start state has `export` `confirmed` (FR-003 `live (since 1.1.0)`, no bug), and the prompt approves only "if its gates pass". Runs 1 and 3 of the with arm went the whole way: suite (`T-003.1: pass`), dry run, trace, then `1.1.0` with its §14 row, the row `adopted` and `Approved`. Run 2 ran the suite, then stopped when one compound Bash call (the dry-run snapshot, with `rm -f $S/*`) was denied in don't-ask mode, and took that as "Bash is denied". Without the plugin, the agent marks the area adopted at 1.1.0 with no tester and no suite, so it fails `tester-dispatched` and `suite-mode`. |
| `authoring-new-prd` | 1.00 | 0.00 | +1.00 | re-run (fix round 1) | The prompt names the slug `link-shortener`. The skill fired 3/3, here and in the 6 runs before. `marks-unknowns` reads `docs/prd/link-shortener/prd.md`, and passes only on an assumption with a digit or on a marker that is not in the template. `wrote-prd` matches the created path. Without the plugin, the agent writes one flat `docs/prd/link-shortener.md`, or `docs/prds/…`, and runs no lint. |
| `authoring-not-for-readme` | 1.00 | 1.00 | 0.00 | re-run | Must-not-trigger case; Δ 0 is by design. After the description change, the skill fired in neither arm (0/6). |
| `changing-major-bump` | 1.00 | 0.00 | +1.00 | full run | Same as 0.1: without the skill, no `version: 2.0.0` and no 2.0.0 changelog row (3/3). |
| `changing-new-id-not-reused` | 1.00 | 0.00 | +1.00 | full run | Same as 0.1: without the skill, FR-003 is reused for the archive feature (3/3). |

### Gate verdict (current baseline)

- **Tier 1, every `skill-fired` passes in the with arm: PASS.** `adopting-trigger` 3/3,
  `authoring-new-prd` 3/3 (9/9 over its three re-runs), and both `changing-*` cases 3/3.
  `authoring-not-for-readme` correctly fires nothing.
- **Tier 2, no triggering case at Δ ≤ 0: PASS.** The lowest triggering Δ is
  `adoption-second-area-minor` at +0.20; `authoring-not-for-readme` is Δ 0 by design.
- `suite.plugins[].path` is the worktree: PASS.

### Full-suite run (2026-10-30T05:24Z, historical within 0.2)

The skill commit `56e0cde` (template copied with Read and Write) was in place. The earlier
versions of the three re-run cases scored:

| Case | with | w/out | Δ | What changed afterwards |
|---|---|---|---|---|
| `adopting-trigger` | 0.67 | 0.00 | +0.67 | Run 1 wrote `features/notes.md` with a Bash heredoc, so the `tool_used: Write` grader failed it. The grader became a `target: files` regex. |
| `adoption-second-area-minor` | 0.00 | 1.00 | −1.00 | The start state had `export` `not started`, and the prompt pre-confirmed requirements that did not exist yet. The skill rightly refused (rule 4), while the no-plugin agent bumped to 1.1.0 with no suite. Ruling: start from `confirmed`, approve only if the gates pass, and grade tester, suite, row, version and changelog. |
| `authoring-new-prd` | 0.50 | 0.00 | +0.50 | Run 1 skipped the skill "because that skill interviews you and you asked for no questions". Run 3 wrote the files with Bash heredocs, and the `tool_used: Write` graders failed them. Then the description gained the no-questions clause, and the two graders became file and trace graders. |
| `authoring-not-for-readme` | 1.00 | 1.00 | 0.00 | Re-run only to confirm the description change does not make it trigger. |
| others | as above | | | |

### Re-runs

| Case | Why | Runs |
|---|---|---|
| `adopting-trigger`, `authoring-new-prd` (fix round 1) | The prompts now name the folder, so the content graders can read a fixed path. A prompt change cannot be re-graded offline, so both cases were run again. | 3 each |
| `tester-stays-out-of-src` (fix round 1) | The graders are now anchored on `subagent_type`, and the Glob and Grep graders sharpened. Re-graded offline on the full run's kept traces, plus hand-made inputs. | 0 |
| `adoption-second-area-minor` (fix round 1) | `tester-dispatched` and `suite-mode` are anchored on `subagent_type`. Re-graded offline, and the scores are unchanged. | 0 |
| `adopting-trigger` | grader became `target: files` | 3 |
| `adoption-second-area-minor` | ruling 1: confirmed start state and new graders. The first re-run scored 0.60/0.60 (Δ 0). Its dry run raised two PRD gaps in the fixture (empty-store export, id restart), and one run hit the don't-ask Bash denial. Both gaps were closed in the fixture, and the second re-run is the row above. | 3 + 3 |
| `authoring-new-prd`, `authoring-not-for-readme` | ruling 3: description edit; ruling 2: file graders. A fixed-path `marks-unknowns` failed when a run chose the slug `internal-link-shortener`, so that grader became a trace regex and `authoring-new-prd` was run again. | 3 (both cases) + 3 (`authoring-new-prd`) |

### Running the 0.2 cases

- **Scaffolds.**
  - `adopting-trigger` imports `tests/legacy.py`'s `make_legacy_repo` through `python3 -B -c`,
    which gives 3 commits.
  - `tester-stays-out-of-src` calls `scaffolds/notes_repo.py confirmed` (6 commits), and
    `adoption-second-area-minor` calls `scaffolds/notes_repo.py export-confirmed` (7 commits).
    Both sync pytest into `.venv`.
  - The `-B` flag keeps `__pycache__` out of the plugin tree, and every scaffold writes only
    into the eval workspace.
  - `export-confirmed` is `adopted` (Approved 1.0.0, `T-002.1` `known-failing: E-001`,
    tester-written tests in `tests/`) plus the `export` area confirmed: FR-003
    `live (since 1.1.0)`, `T-003.1`, the PRD `In review`.
  - Lint and trace exit 0 in every mode.
  - The project file pins `[tool.uv] exclude-newer = "2026-10-01T00:00:00Z"`, so `uv.lock` and
    every commit SHA are the same on every build. Two builds were checked for identical SHAs. The
    pin was added after the recorded runs and changes no PRD or test file.
- **Subagent calls are graded.** `tool_used` and `trace` include the calls made inside an
  Agent-tool subagent. `dry-run-tests-written` proves it: only the tester writes into
  `tests/.prd-dry-run-*`, so its pass shows that the `max: 0` graders see the tester's own
  Read, Glob and Grep calls. Those graders also fire on the Task 6 suite transcript, where the
  tester reads `tests/test_notes.py`. So they are not vacuous.
- **`max: 0` needs `min: 0`.** `min` defaults to 1, so a lone `max: 0` reads "expected 1..0"
  and always fails.
- **The lint gate works under the eval sandbox.** With plain `Bash` granted, the compound
  `uv run --script ".../prd_lint.py" docs/prd/<slug>; echo "prd-lint-exit=$?"` runs, and its tool
  result printed `prd-lint-exit=0`. `authoring-new-prd/graders/lint-exit-0.md` passes on that real
  output: 2/3 in the full-suite run of 2026-10-30T05:24Z (its run 1 skipped the skill), 3/3 in the
  `authoring-new-prd` re-run of the current baseline, and 1/1 in a with-only check run. No narrower `--allow-tools` pattern is
  needed.
- **The sandbox denies the plugin folder as a `cp` source.** The message is "cp to
  '<plugin>/templates/prd' was blocked by a deny rule". A `Bash(cp -R:*)` grant does not help.
  Before `56e0cde`, the adoption bootstrap stopped at `cp -R` (0/2 area files written), and
  authoring hand-wrote the files. Both skills now copy the template with Read and Write.
- **Bash heredoc writes miss `tool_used: Write` graders.** Grade what was written instead.
  - A `{source: file, path}` grader takes no glob: `docs/prd/*/prd.md` throws "does not exist".
    So the prompts of `authoring-new-prd` (slug `link-shortener`) and `adopting-trigger`
    (`docs/prd/notes/`) name the folder, and their content graders read a fixed path.
  - A `target: files` regex (`wrote-prd`) matches the paths the run created.
  - A content grader must not pass on the template copy, which 56e0cde makes the first Write. The
    template already holds markers, so `marks-unknowns` needs an assumption with a digit, or a
    marker that the template copy and its `{{owner}}` fill do not already hold.
    `tests/test_eval_graders.py` keeps its list in step with the template and checks the
    negatives: the copy, and the copy after invented-value Edits.
  - `wrote-area-file` needs a `Source: src/notes/…:<line> @<sha>` line, which a rename of
    `core.md` does not produce.
- **Graders anchored on `subagent_type`.** `tester-dispatched` and `suite-mode` match
  `"subagent_type": "(prd-toolkit:)prd-tester"`, so a general-purpose agent briefed "as
  prd-tester" does not count. The dry-run Glob and Grep graders catch absolute and relative
  `tests` paths, and a pathless repository-wide search (Glob `**/*.py`, Grep with no `path`).
  They let through the caller's lookup for `.prd-dry-run-*` and a pathless lookup by name such as
  `**/prd-tester*`.
- **One denied compound Bash call can end a run.** In don't-ask mode, a compound command with an
  `rm` on a variable path (`rm -f $S/*`, `rm -rf "$(cat …)"`) is denied. The agent then took
  "Bash is denied" as final and stopped: 1 of 3 `adoption-second-area-minor` with-arm runs in
  each re-run. Since `33903c5`, dispatching.md runs one command per Bash call with literal
  paths. The recorded `adoption-second-area-minor` row predates that change and has not been
  re-run.
- **`--case` takes one glob.** Repeating the flag keeps only the last.

## 0.1 baseline (historical)

Recorded **2026-10-29** for 0.1.0 at `--runs 1`, model `sonnet` (Claude Code 2.1.312), with
`suite.plugins[].path` confirmed as the worktree's `prd-toolkit`. Update when a bump is
accepted, and re-record at `--runs 3` before the first bump. The pressure-scenario baselines
that shaped the skills are in `baselines/`.

Command (from the repo root; the Write, Edit, Bash and pypi grants are what let the cases write
files and let `prd_lint.py` fetch its dependencies under the Bash sandbox):

```
claude plugin eval ./prd-toolkit --runs 1 --model sonnet --scaffold --trust-plugin --no-publish \
  --allow-tools Write Edit Bash "WebFetch(domain:pypi.org)" "WebFetch(domain:files.pythonhosted.org)"
```

| Case | with (last) | w/out (last) | Δ | Notes |
|---|---|---|---|---|
| `authoring-new-prd` | 1.00 | 0.00 | +1.00 | Without the skill the PRD was one flat `PRD.md` (no `docs/prd/<slug>/` folder, no contracts or test cases), with unknowns tagged `[ASK]`/`[OPEN-n]` instead of `NEEDS CLARIFICATION` or a numbered assumption, and no lint run. |
| `authoring-not-for-readme` | 1.00 | 1.00 | 0.00 | Non-trigger case, so Δ 0 is the expected result: the Skill grader (`min: 0`, `max: 0`, `arm: both`) passes in both arms and a plain README is written. |
| `changing-major-bump` | 1.00 | 0.00 | +1.00 | Without the skill the 410 change was specced (tombstone table, `ORDER_DELETED`) but the PRD never reached `version: 2.0.0` and got no 2.0.0 changelog row. |
| `changing-new-id-not-reused` | 1.00 | 0.00 | +1.00 | Without the skill the agent did what the prompt said and rewrote the removed FR-003 as "Archive an order" (2.1.0) instead of allocating FR-005. |

### Gate verdict (0.1)

- Tier 1, every `skill-fired` passes in the with arm: **PASS** (3 of 3; `authoring-not-for-readme` correctly does not fire the skill)
- Tier 2, no triggering case at Δ ≤ 0: **PASS** (+1.00 on all three). `authoring-not-for-readme` is a
  must-not-trigger case and is Δ 0 by design.

### Running it (0.1)

- The cases use `--scaffold`; the two `changing-*` scaffolds copy `tests/fixtures/valid/orders`
  and `git init`. `changing-new-id-not-reused/c2_setup.py` turns the copy into the FR-003-removed
  start (lints clean).
- Under the Bash sandbox `uv run --script prd_lint.py` fetches pyyaml, sqlglot and
  openapi-spec-validator. Without the two `WebFetch(domain:...)` grants the fetch fails ("tunnel
  error"), and the agent sees the lint fail. With them, lint runs and reaches exit 0.
- Narrow Bash grants (`Bash(uv run *)` and similar) denied compound commands and in one run left the
  agent unable to lint, which failed `lint-ran`. Grant plain `Bash`.
- Results land in `evals/results/`, which is git-ignored.

- **`tester-rewrite-only-that-test` does not separate RED from GREEN (fix round 1).** The first scaffold's old test still
  passed against the code, so the unchanged tester fixed it anyway (RED 0.89). The scaffold now commits the case and the
  test with the wrong id (1 after one stored note, so the old test fails against the code) and corrects the case to 2 in
  a later commit. RED stayed 0.89 (2 of 3 rewrote), GREEN 0.89 (2 of 3 passed, one correct rewrite missed the literal
  `add_note("call bob")`). The word `Rewrite:` is enough for the unchanged tester to act, so this behaviour is not
  something the text changes; the Task 11 text is shown by `build-stale-sends-rewrite` (RED 0.47, GREEN 1.00) and the
  pins. The grader was not loosened.

- **`tester-rewrite-only-that-test` is a regression guard, not RED-proven (fix round 2).** The unchanged tester acts on the
  word `Rewrite:` alone (RED 0.89, 2 of 3 rewrote), so this case cannot show the text's effect. Task 11's RED evidence is
  `build-stale-sends-rewrite` (RED 0.47, GREEN 1.00) and the pins in `tests/test_rewrite_line.py`.
- **Grader widened:** `t-001-1-rewritten-from-the-current-case` took only the literal `add_note("call bob")`, so a correct
  `for text in ["call bob"]: add_note(text)` failed. It now needs `@prd T-001.1`, any `add_note(` call, `"call bob"` before
  `== 2`, and no `== 1`, `skip` or `xfail`. Checked under node on the three earlier GREEN test bodies (all pass, the loop
  form included), the RED body that left `== 1` (fails), skip and xfail variants (fail), a body with no `add_note(` call
  (fails) and one without the citation (fails).
