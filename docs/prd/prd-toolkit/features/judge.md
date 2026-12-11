<!-- Format: references/prd-format.md, "Requirement blocks". -->

# Judge

`prd judge <prd_dir> <T-id> <output file>` grades the built output of one judged test case (a case whose `expect` has `rubric:`). It gets the grades from a model grader: headless `claude -p`, or the `grader:` command of the area's pack. It checks every quote the grader gives against the output, scores each run, compares the median score with the case's threshold, and records every run. The test that calls it asserts its exit code and grades nothing itself. Its modules are `prd-toolkit/scripts/prd_judge.py` and `prd-toolkit/scripts/prdlint/judge.py`. The launcher runs it as `prd judge`, and install vendors it into `.prd-toolkit/`.

### FR-373 Print a judged case's verdict
Status: live (since 20.2.0)
Source: prd-toolkit/scripts/prd_judge.py:68 @51d1cd73
Flow: 1. read the arguments → 2. load the PRD folder → 3. judge the case (FR-374 to FR-383) → 4. print the verdict line and, on a fail, the failed items → 5. exit 0 or 1
Acceptance (EARS):
- AC-373.1 When `prd_judge.py <prd_dir> <T-id> <output file>` judges a case whose median score is at least its threshold, the judge command shall print the one line `pass <T-id> median <median> threshold <threshold>` to stdout, print nothing to stderr, and exit 0.
- AC-373.2 When the median score is below the threshold, the judge command shall print the line `fail <T-id> median <median> threshold <threshold>`, then one line `failed: <item>` for each rubric item that does not count (AC-374.1) in the median run, in the rubric's order and with the rubric's wording, and exit 1.
- AC-373.3 The judge command shall take as the median run the run at position `(N - 1) // 2`, counted from 0, of the N runs sorted by score, runs of equal score kept in the order they ran; with an even N that is the lower of the two middle runs, while the median printed is the mean of their two scores.
- AC-373.4 The judge command shall write each number of the verdict line in Python's `.4g` format, so `1.0` prints as `1`, `0.75` as `0.75` and `0.66667` as `0.6667`.
- AC-373.5 The judge command shall write stdout and stderr in UTF-8, whatever encoding its environment names.
- AC-373.6 When `-h` or `--help` is given, the judge command shall print its usage, which contains `usage: prd_judge.py`, to stdout, call no grader, and exit 0.
- AC-373.7 If the arguments are not one PRD folder, one T-id and one output file, with only the options `--runs N`, `--model M` and `--record-dir D`, or if `--runs` is not a whole number of at least 1, the judge command shall print argparse's usage and its error line `prd_judge.py: error: <message>` to stderr, call no grader, and exit 2. For `--runs 0` the error line is `prd_judge.py: error: argument --runs: must be at least 1`.
Errors: -
Tests: T-373.1 [integration], T-373.2 [integration], T-373.3 [integration], T-373.4 [integration], T-373.5 [integration], T-373.6 [integration], T-373.7 [integration]  (test-cases/judge.yaml)
Traces: cli:prd_judge

### FR-374 Score each run with the quote check
Status: live (since 20.2.0)
Source: prd-toolkit/scripts/prdlint/judge.py:103 @51d1cd73
Flow: 1. one grading gives each rubric item pass or fail and a quote → 2. a pass counts only when its quote is in the output → 3. score = counted ÷ items → 4. median of the run scores against the threshold
Acceptance (EARS):
- AC-374.1 The judge command shall count a rubric item in a run when the grader marks it passed and its quote is found in the output file's text (AC-374.2), and shall score the run as the number of counted items divided by the number of rubric items.
- AC-374.2 The judge command shall find a quote when the quote is a non-empty substring of the output text after three changes: every run of white space in the quote and in the output becomes one space, and the quote's leading and trailing space is removed. Letter case, punctuation and quote marks compare exactly.
- AC-374.3 If the grader marks an item passed with a quote that the output does not hold, or with an empty or blank quote, the judge command shall not count the item, and shall keep the quote in the record with `quote_found` false.
- AC-374.4 The judge command shall pass the case when the median of the run scores, as Python's `statistics.median` computes it, is at least the case's `threshold:`, and shall fail it otherwise.
Errors: -
Edge cases: a quote that a grader re-wraps across a line break and its indentation is found → AC-374.2; a one-word change is not → AC-374.3
Tests: T-374.1 [integration], T-374.2 [integration], T-374.3 [integration], T-374.4 [integration], T-374.5 [integration]  (test-cases/judge.yaml)
Traces: cli:prd_judge

### FR-375 Grade the number of runs asked for
Status: live (since 20.2.0)
Source: prd-toolkit/scripts/prdlint/judge.py:285 @51d1cd73
Acceptance (EARS):
- AC-375.1 When `--runs N` is given, the judge command shall grade the output N times, whatever the case's `runs:` says.
- AC-375.2 When `--runs` is not given, the judge command shall grade the output as many times as the case's `expect.runs:` gives, or 3 times when the case has no `runs:`, making one grader call for each run whose first answer is good (FR-377).
- AC-375.3 If the case's `runs:` is malformed (AC-379.6), the judge command shall refuse the case as AC-379.6 says, whatever `--runs` says: `--runs` replaces only a well-formed `runs:`, and the case must be fixed.
Errors: -
Tests: T-375.1 [integration], T-375.2 [integration], T-375.3 [integration], T-375.4 [integration]  (test-cases/judge.yaml)
Traces: cli:prd_judge

### FR-376 Call the default grader
Status: verified
Source: prd-toolkit/scripts/prdlint/judge.py:114 @a035b24d
Flow: 1. the program is `PRD_JUDGE_CLAUDE`, else `claude` → 2. it must be on PATH → 3. each call runs in a new empty temporary folder, with the prompt on stdin → 4. the folder is removed
Acceptance (EARS):
- AC-376.1 When the area's pack has no `grader:` (FR-382), the judge command shall make each grader call by running the program that `PRD_JUDGE_CLAUDE` names, or `claude` when that variable is unset or empty. The arguments are `-p`, `--output-format`, `json`, `--json-schema`, SCHEMA, `--tools`, an empty argument, `--strict-mcp-config`, `--setting-sources`, an empty argument, `--disable-slash-commands` and `--no-session-persistence`, in that order. SCHEMA is the compact JSON text `{"type":"object","properties":{"items":{"type":"array","items":{"type":"object","properties":{"item":{"type":"string"},"pass":{"type":"boolean"},"quote":{"type":"string"}},"required":["item","pass","quote"],"additionalProperties":false}}},"required":["items"],"additionalProperties":false}`.
- AC-376.2 When `--model M` is given, the judge command shall append the two arguments `--model` and M to each default-grader call. `--model` reaches only the default grader: a pack's `grader:` command never gets it (AC-382.2), and the record of a case a pack grader graded names no model (AC-383.1).
- AC-376.3 The judge command shall run each default-grader call in a new empty folder under the system temporary folder, whose name starts with `prd-judge-`. Each call gets a folder of its own, removed when the call ends.
- AC-376.4 The judge command shall write to each default-grader call's stdin the grader prompt template, in one pass: each `{{RUBRIC}}` becomes the rubric as a JSON list, indented by 2, with characters outside ASCII written as themselves, and each `{{OUTPUT}}` becomes the output file's text. Text in the rubric or the output that looks like a placeholder is kept as written.
- AC-376.5 The judge command shall read the template from `templates/judge/grader.md` of the plugin when it runs from the plugin, and from `judge/grader.md` beside its scripts when it runs from the vendored copy `.prd-toolkit/`.
- AC-376.6 If the template cannot be read, the judge command shall call no grader. It shall print `prd_judge: cannot judge <T-id>: cannot read the grader prompt <template path>: <reason>` and `prd_judge: hint: reinstall prd-toolkit` to stderr, and exit 2.
- AC-376.7 If the default grader's program is not found on PATH, as Python's `shutil.which` looks, the judge command shall call no grader. It shall print `prd_judge: cannot judge <T-id>: <program>: not on PATH` and `prd_judge: hint: install Claude Code or set a pack grader` to stderr, and exit 2.
- AC-376.8 The judge command shall write each grader call's stdin as UTF-8, for the default grader and a pack's `grader:` command alike, and read its stdout and stderr as UTF-8, each byte that is not UTF-8 read as U+FFFD, and shall run each call with the judge command's own environment, unchanged.
Errors: -
Tests: T-376.1 [integration], T-376.2 [integration], T-376.3 [integration], T-376.4 [integration], T-376.5 [integration], T-376.6 [integration], T-376.7 [integration], T-376.8 [integration], T-376.9 [integration]  (test-cases/judge.yaml)
Traces: cli:prd_judge; setting PRD_JUDGE_CLAUDE (contracts/config.yaml); E-129

### FR-377 Read each grader answer
Status: live (since 20.2.0)
Source: prd-toolkit/scripts/prdlint/judge.py:153 @51d1cd73
Flow: 1. parse stdout as JSON → 2. find the answer (a bare object, structured_output, or result) → 3. match each entry to a rubric item → 4. a bad answer gets one more call → 5. a second bad answer ends the case
Acceptance (EARS):
- AC-377.1 The judge command shall parse a grader call's stdout as JSON and take the answer from it in this order: the object itself, when it is an object that holds `items`; else, for an object whose `is_error` is not true, its `structured_output` when that is an object; else its `result` decoded as JSON, when that is a string.
- AC-377.2 The judge command shall accept an answer whose `items` is a list that grades each rubric item exactly once. Each entry is an object with `item` (a string), `pass` (a boolean) and `quote` (a string), and it names the rubric item whose text equals its `item` once every run of white space in both is one space and the leading and trailing space is removed. The judge command shall keep the items in the rubric's order and with the rubric's wording, whatever order the answer gives.
- AC-377.3 If an answer is bad, the judge command shall call the grader once more for the same run, and shall use that second answer when it is good. An answer is bad when it is not JSON, is not an object, is an object whose `is_error` is true, holds no answer AC-377.1 can take, or fails AC-377.2.
- AC-377.4 If the second answer of a run is bad too, the judge command shall make no other call. It shall print nothing to stdout, print `prd_judge: cannot judge <T-id>: the grader gave two bad answers; the last: <reason>` and `prd_judge: hint: rerun; if it repeats, check the grader` to stderr, and exit 2. `<reason>`, for the second answer, is one of:
  - `not JSON: <the first non-blank line of stdout, cut to 120 characters, in Python's repr>`
  - `not a JSON object`
  - `the grader reported an error: <the first non-blank line of its result, else of its subtype>`
  - `result is not JSON: <the first non-blank line of result, cut to 120 characters, in repr>`
  - `no structured_output or result in the envelope`
  - `items is not a list`
  - `an item is not {item: string, pass: boolean, quote: string}`
  - `item not in the rubric: <the entry's item, cut to 120 characters, in repr>`
  - `item graded twice: <the entry's item, cut to 120 characters, in repr>`
  - `rubric item not graded: <the first rubric item not graded, cut to 120 characters, in repr>`
Errors: -
Tests: T-377.1 [integration], T-377.2 [integration], T-377.3 [integration], T-377.4 [integration]  (test-cases/judge.yaml)
Traces: cli:prd_judge

### FR-378 Stop when a grader call fails
Status: verified
Source: prd-toolkit/scripts/prdlint/judge.py:228 @a035b24d
Acceptance (EARS):
- AC-378.1 If a grader call exits with a code other than 0, the judge command shall make no other call. It shall print nothing to stdout, print `prd_judge: cannot judge <T-id>: the grader exited <code>: <line>` and a hint line to stderr, and exit 2. The hint line is `prd_judge: hint: sign in to Claude Code (claude /login) or fix the grader, then rerun` for the default grader, and `prd_judge: hint: check the pack's grader: command` for a pack's `grader:` command. `<line>` is the first non-blank line of the call's stderr, with the white space around it removed.
- AC-378.2 If that call's stderr has no non-blank line, the judge command shall take as `<line>` the first non-blank line of the `result` of the JSON object on the call's stdout, else the first non-blank line of its stdout. When neither yields a line, the message is `the grader exited <code>`.
- AC-378.3 If a pack grader's program (its first word after `${PACK}` is replaced) does not exist, or exists but is not executable, the judge command shall print `prd_judge: cannot judge <T-id>: <program>: not found` or `prd_judge: cannot judge <T-id>: <program>: not executable`, then `prd_judge: hint: check the pack's grader: command`, to stderr, and exit 2.
- AC-378.4 If a grader call has not ended after the grader timeout, the judge command shall end the call. It shall print `prd_judge: cannot judge <T-id>: the grader did not answer in <seconds> s` and `prd_judge: hint: run it again, or check the grader by hand` to stderr, and exit 2. `<seconds>` is the timeout used.
- AC-378.5 The judge command shall take the grader timeout, in seconds, from the setting `PRD_JUDGE_TIMEOUT`, and shall use 600 when the setting is unset, empty, or not a whole number of at least 1.
Errors: -
Tests: T-378.1 [integration], T-378.2 [integration], T-378.3 [integration], T-378.4 [integration], T-378.5 [integration], T-378.6 [integration], T-378.7 [integration]  (test-cases/judge.yaml)
Traces: cli:prd_judge; setting PRD_JUDGE_TIMEOUT (contracts/config.yaml); E-128; E-130

### FR-379 Refuse a case that cannot be judged
Status: live (since 20.2.0)
Source: prd-toolkit/scripts/prdlint/judge.py:234 @51d1cd73
Acceptance (EARS):
- AC-379.1 If no test case of the PRD folder has the T-id, the judge command shall refuse it with the message `no test case <T-id> in <PRD folder>/test-cases/` and the hint `check the T-id`.
- AC-379.2 If the case's `expect` is not a mapping holding `rubric`, the judge command shall refuse it with the message `<T-id> is not a judged case (its expect has no rubric:)` and the hint `judge only a case with rubric:`.
- AC-379.3 If `rubric:` is not a non-empty list of strings, each holding a character other than white space, the judge command shall refuse the case with the message `<T-id>: rubric must be a non-empty list of non-empty strings` and the hint `run prd_lint.py on <PRD folder>`.
- AC-379.4 If two rubric items are equal once every run of white space is one space and the ends are trimmed, the judge command shall refuse the case with the message `<T-id>: rubric repeats an item, so an answer cannot name each one` and the hint `make each item distinct`.
- AC-379.5 If `threshold:` is missing, is a boolean, or is not a number greater than 0 and at most 1, the judge command shall refuse the case with the message `<T-id>: threshold must be a number in (0, 1]` and the hint `run prd_lint.py on <PRD folder>`.
- AC-379.6 If the case has a `runs:` that is a boolean, is not an integer, or is less than 1, the judge command shall refuse the case with the message `<T-id>: runs must be an integer of at least 1` and the hint `run prd_lint.py on <PRD folder>`.
- AC-379.7 When the judge command refuses a case, it shall do so before it reads the output file and before any grader call. It shall print nothing to stdout, print `prd_judge: cannot judge <T-id>: <message>` and `prd_judge: hint: <hint>` to stderr, and exit 2. `<PRD folder>` is the folder's absolute path, written with `/`.
Errors: -
Tests: T-379.1 [integration], T-379.2 [integration], T-379.3 [integration], T-379.4 [integration], T-379.5 [integration], T-379.6 [integration], T-379.7 [integration], T-379.8 [integration]  (test-cases/judge.yaml)
Traces: cli:prd_judge; lint-testcases FR-157 (the same checks, at lint)

### FR-380 Refuse an output file it cannot read
Status: live (since 20.2.0)
Source: prd-toolkit/scripts/prdlint/judge.py:289 @51d1cd73
Acceptance (EARS):
- AC-380.1 If the output file cannot be read, the judge command shall print `prd_judge: cannot judge <T-id>: output file <path>: <reason>` and `prd_judge: hint: build the output first, then judge it` to stderr, call no grader, and exit 2. `<path>` is the path as the argument gives it, and `<reason>` is the operating system's message, such as `No such file or directory` or `Is a directory`.
- AC-380.2 If the output file's bytes are not UTF-8, the judge command shall print `prd_judge: cannot judge <T-id>: output file <path> is not UTF-8 text` and `prd_judge: hint: judge a text output` to stderr, call no grader, and exit 2.
Errors: -
Tests: T-380.1 [integration], T-380.2 [integration]  (test-cases/judge.yaml)
Traces: cli:prd_judge

### FR-381 Refuse a folder it cannot load
Status: live (since 20.2.0)
Source: prd-toolkit/scripts/prd_judge.py:47 @51d1cd73
Acceptance (EARS):
- AC-381.1 If the folder argument holds no file named exactly `prd.md`, the judge command shall print `prd_judge: <the folder's absolute path>: no prd.md` to stderr, call no grader, and exit 2.
- AC-381.2 If the PRD's section 8 still holds the adoption table and the folder has no `adoption.md`, the judge command shall print `prd_judge: <PRD folder>/prd.md: section 8: the adoption map moved to adoption.md in prd-toolkit 0.3; move the table there and leave "See adoption.md."` to stderr, call no grader, and exit 2.
- AC-381.3 If any other error ends the command, the judge command shall print nothing to stdout, print the one line `prd_judge: internal error: <exception type>: <message>` to stderr, and exit 2.
Errors: -
Tests: T-381.1 [integration], T-381.2 [integration], T-381.3 [integration]  (test-cases/judge.yaml)
Traces: cli:prd_judge

### FR-382 Use the area's pack grader
Status: live (since 20.2.0)
Source: prd-toolkit/scripts/prdlint/judge.py:268 @51d1cd73
Flow: 1. the area is the test-cases file's name → 2. its pack: Target:, else §1 Pack:, else the service pack → 3. with `grader:`, that command grades each run; without one, the default grader does
Acceptance (EARS):
- AC-382.1 The judge command shall take the pack of the case's area, which is the test-cases file's name without `.yaml`. The pack is the one the area's `Target:` line names, else the one §1's `Pack:` line names, else the built-in `service` pack. The judge command shall call the default grader (FR-376) when that pack has no `grader:`.
- AC-382.2 When the pack has a `grader:`, the judge command shall make each grader call as follows:
  - The command is split into words as a POSIX shell splits them (Python's `shlex`), with `${PACK}` in each word replaced by the pack's folder.
  - The words `--rubric`, `<rubric file>`, `--output` and the output file's absolute path, with symbolic links resolved, follow them.
  - `<rubric file>` is `rubric.json` in a new folder under the system temporary folder, whose name starts with `prd-judge-`. It holds the rubric as one line of JSON, as Python's `json.dumps` writes a list with its default separators (`["a", "b"]`, no indent), characters outside ASCII written as themselves and no newline after it, and the folder is removed when the command ends.
  - The call runs in the judge command's working directory with an empty stdin, and the default grader is never called.
- AC-382.3 The judge command shall read a pack grader's answers, score its runs, take the median and write the record as it does for the default grader (FR-374, FR-377, FR-383). The record's `grader` is the `grader:` command as the pack writes it.
- AC-382.4 If the area's pack is named by a `Target:` or `Pack:` line and does not resolve, the judge command shall call no grader. It shall print `prd_judge: cannot judge <T-id>: <the resolver's message>` (for a missing pack, `pack <name> <X.Y.Z> (<source>) not found; looked in: <places>`) and `prd_judge: hint: run prd_lint.py, then prd_hooks.py install` to stderr, and exit 2.
- AC-382.5 If no line names a pack for the area and the `service` pack does not resolve, the judge command shall call the default grader.
Errors: -
Tests: T-382.1 [integration], T-382.2 [integration], T-382.3 [integration], T-382.4 [integration], T-382.5 [integration]  (test-cases/judge.yaml)
Traces: cli:prd_judge

### FR-383 Record every judged case
Status: verified
Source: prd-toolkit/scripts/prdlint/judge.py:332 @a035b24d
Acceptance (EARS):
- AC-383.1 When every run is graded, the judge command shall write `<record dir>/<T-id>.json` for a pass and for a fail alike, creating the folder and its parents and replacing an existing file. The file is one JSON object, indented by two spaces, characters outside ASCII written as themselves, followed by a newline. Its keys, in this order:
  - `tid`
  - `output`: the output file's absolute path, symbolic links resolved, written with `/`
  - `sha256`: the hex SHA-256 of the file's bytes
  - `threshold`: a float
  - `model`: the `--model` value when the default grader graded the case; null when `--model` is not given, and null whenever a pack's `grader:` command graded the case, whatever `--model` says
  - `grader`: `default`, or the pack's `grader:` command
  - `runs`: one object per run, in the order the runs went, each holding `items` (a list in rubric order of `{item, pass, quote, quote_found}`) and `score`
  - `median`
  - `verdict`: `pass` or `fail`
- AC-383.2 The judge command shall take as the record dir the `--record-dir` value, relative to the working directory. Without `--record-dir` it shall take `<repository root>/<first test root>/.prd-judge`, the first test root being the first entry of testing.md's `Test roots:`, or `<repository root>/.prd-judge` when testing.md names no test root.
- AC-383.3 The judge command shall take as the repository root the folder three levels above the PRD folder when the PRD folder is `docs/prd/<name>`. Otherwise it shall take what `git rev-parse --show-toplevel` prints from the PRD folder, or, outside a git work tree, the PRD folder itself.
- AC-383.4 If the case ends with exit 2, the judge command shall write no record.
Errors: -
Tests: T-383.1 [integration], T-383.2 [integration], T-383.3 [integration], T-383.4 [integration], T-383.5 [integration], T-383.6 [integration], T-383.7 [integration]  (test-cases/judge.yaml)
Traces: cli:prd_judge; hooks-install FR-100 (`.prd-judge/` in .gitignore); E-129
