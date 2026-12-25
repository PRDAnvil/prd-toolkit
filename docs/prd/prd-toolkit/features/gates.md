<!-- Format: references/prd-format.md, "Requirement blocks". -->

# gates: the pending human decisions, their answers, the decision inbox and the confirm form

Several adopted areas already state parts of this area, and the blocks below do not repeat them: card-context FR-062, FR-066 and FR-067 (a gate's `areas` and `url`, the text and JSON listing), inbox-cards FR-071 (an error entry's card in the first worktree that holds it) and FR-254 (the error-class gate's `choices`, its `explanation` and the `question` answer). The inbox and form pages' own scripts (their refresh, their marks on a changed or answered gate, their screens and keys) are not stated here: the area's contract is the routes and what they answer (FR-546 to FR-552), and the page is presentation over them, which the toolkit's unit tests cover (the owner, 2026-12-19, Q-02); the one exception is the recommendation an adoption item shows and the button that fills it in, which AC-566.5 states.

### FR-520 The gates command's own arguments
Status: live (since 43.1.0)
Source: prd-toolkit/scripts/prd_gates.py:242 @cb33d856
Acceptance (EARS):
- AC-520.1 When `prd_gates.py --interface` is run, the gates command shall print `1` on one stdout line and exit 0.
- AC-520.2 If `--json=N` is given with N other than 1, the gates command shall print the stderr line `prd_gates: unsupported interface N; this toolkit speaks 1` and the stdout document `{"interface": 1, "kind": <kind>, "error": "unsupported interface N; this toolkit speaks 1"}`, and exit 2. `<kind>` is `gates` for `list` and `serve`, `gates.answer` for `answer` and `gates.outcome` for `wait`.
- AC-520.3 If no subcommand is given, the gates command shall print its usage on stderr and exit 2.
- AC-520.4 If `prd_dir` holds no `prd.md`, the gates command shall print one stderr line that starts `prd_gates: ` and exit 2.
Errors: -
Tests: T-520.1 [integration], T-520.2 [integration], T-520.3 [integration], T-520.4 [integration]  (test-cases/gates.yaml)
Traces: cli:prd_gates; lint-cli FR-014

### FR-521 An approval gate
Status: live (since 43.1.0)
Source: prd-toolkit/scripts/prdlint/gates.py:142 @cb33d856
Acceptance (EARS):
- AC-521.1 While the PRD folder holds `.prd-review.json` with a JSON object that has `digest`, `touches`, `dry_run` and `ready`, whose known keys have their types, whose `ready` is true, whose `digest` equals the folder's digest (`prd_change.py digest`), and while the last section 14 row's Change cell ends `; pending`, the gates command shall list one gate with id `approval:<the checked-out branch, or HEAD when detached>`, kind `approval`, title `Approve <slug> <the row's Version cell>`, question `<the verdict's restate> Approve it, or send it back with changes?`, evidence the verdict's `dry_run.record` when it is set, then `touches: <the touches joined by ", ">` when there are any, at most 20 lines, choices `approve`, `changes` and source `.prd-review.json`.
- AC-521.2 Where the verdict has no `restate` or an empty one, the gates command shall use the row's Change cell without its `; pending` ending as the restatement.
- AC-521.3 If the verdict is missing or not JSON, has the wrong shape, has `ready` not true, has a digest other than the folder's, or the last section 14 row's Change cell does not end `; pending`, the gates command shall list no approval gate.
Errors: -
Edge cases: on a format-2 PRD the title names the row's Change no. cell (E-199) → AC-521.1; `refs` holding a line break is a wrong shape → AC-521.3
Tests: T-521.1 [integration], T-521.2 [integration], T-521.3 [integration]  (test-cases/gates.yaml)
Traces: cli:prd_gates; E-199

### FR-522 Approval gates of every worktree
Status: live (since 43.1.0)
Source: prd-toolkit/scripts/prdlint/gates.py:169 @cb33d856
Acceptance (EARS):
- AC-522.1 When `prd_gates.py list <prd_dir> --worktrees` is run, the gates command shall list, beside this folder's own gates, the approval gate of the same PRD folder in each other non-bare worktree of the repository, each with `path`, that worktree's resolved absolute path; it shall give the folder's own approval gate the path of its own worktree; and without `--worktrees` no gate shall carry `path`.
Errors: -
Edge cases: a worktree whose folder cannot be read gives no gate → AC-522.1; `--worktrees` adds no gate of another kind from another worktree, an error-class gate included (the owner, 2026-12-19, E-208) → AC-522.1
Tests: T-522.1 [integration]  (test-cases/gates.yaml)
Traces: cli:prd_gates; E-208

### FR-523 An error-class gate
Status: live (since 43.1.0)
Source: prd-toolkit/scripts/prdlint/gates.py:192 @cb33d856
Acceptance (EARS):
- AC-523.1 While an `errors.md` entry is `proposed`, the gates command shall list one gate with id `error-class:<E-id>`, kind `error-class`, title the entry's title, question `Proposed class: <class>. Confirm it, or correct it to another class.`, evidence the entry's first 20 `Evidence:` lines, and source `errors.md:<the heading's line>`; an entry in any other state shall give no gate.
Errors: -
Edge cases: the choices are inbox-cards AC-254.2's
Tests: T-523.1 [integration]  (test-cases/gates.yaml)
Traces: cli:prd_gates; inbox-cards FR-254

### FR-524 A deploy-step gate
Status: live (since 43.1.0)
Source: prd-toolkit/scripts/prdlint/gates.py:198 @cb33d856
Acceptance (EARS):
- AC-524.1 While a run log `<git common dir>/prd-toolkit/deploys/<run id>.jsonl` starts with a header record naming this PRD folder (relative to the repository root), its last `step` record has `result` `human`, and no `confirm` record names that step, the gates command shall list one gate with id `deploy-step:<run id>:<step>`, kind `deploy-step`, title `Run <run id> step <step>: <the runbook step's title>`, question `<the step's title>. <its Do: text>`, evidence `Check: <its Check: text>` when it has one, choices `confirm` and source `operations.md`.
- AC-524.2 When a `confirm` record names the step, or the log's header names another PRD folder, the gates command shall list no gate for that run.
Errors: -
Edge cases: a step the runbook no longer holds gives the title `Run <run id> step <step>` and the question `Human step.` → AC-524.1; runs are listed in run-id order → AC-524.1
Tests: T-524.1 [integration], T-524.2 [integration]  (test-cases/gates.yaml)
Traces: cli:prd_gates; deploy

### FR-525 A run log that cannot be read
Status: live (since 43.1.0)
Source: prd-toolkit/scripts/prdlint/gates.py:254 @cb33d856
Acceptance (EARS):
- AC-525.1 If a run log holds a line that is not JSON or a record that is not a JSON object, and its first line is not a readable header naming another PRD folder, the gates command shall list a gate with id `deploy-step:<run id>:unreadable`, title `run log <run id> could not be read`, question the first non-blank line of the read error's message, no evidence, no choices and source `operations.md`.
- AC-525.2 If such a gate is answered, the gates command shall refuse it with `refused: run log <run id> could not be read: <its question>`, run nothing and exit 1.
Errors: -
Tests: T-525.1 [integration], T-525.2 [integration]  (test-cases/gates.yaml)
Traces: cli:prd_gates

### FR-526 An adoption gate
Status: live (since 43.1.0)
Source: prd-toolkit/scripts/prdlint/gates.py:268 @cb33d856
Acceptance (EARS):
- AC-526.1 While an `adoption.md` row is `extracted` and `.prd-confirm-<area>.json` exists at the repository root without `"done": true`, the gates command shall list one gate with id `adoption:<area>`, kind `adoption`, title `Adopt area <area>`, question `<open> of <total> items of area <area> are open. Answer each, then mark the area done.`, no evidence, source `.prd-confirm-<area>.json`, `items` the open item IDs in item order, and choices the decisions the open items' kinds allow, in the order `confirm`, `correct`, `bug`, `intended`, `fix`, `answer`, `ask`, then `done`.
- AC-526.2 If the area's items cannot be built (FR-553's refusals), the gates command shall still list the gate, with 0 of 0 items, `items` an empty list and the one choice `done`.
- AC-526.3 When the answers file is missing or holds `"done": true`, the gates command shall list no gate for that area.
Errors: -
Edge cases: an answers file that is not valid JSON counts as one with no answers → AC-526.1
Tests: T-526.1 [integration], T-526.2 [integration], T-526.3 [integration]  (test-cases/gates.yaml)
Traces: cli:prd_gates; cli:prd_confirm

### FR-527 A sign-off gate
Status: live (since 43.1.0)
Source: prd-toolkit/scripts/prdlint/gates.py:294 @cb33d856
Acceptance (EARS):
- AC-527.1 While a test case has `level: acceptance` and a `signoff:` owner, and no `testing.md` Sign-offs row names its T-id with a Result, the gates command shall list one gate with id `signoff:<T-id>`, kind `signoff`, title `Sign off <T-id>`, question `<owner> walks the steps of <T-id> and reports the result: pass or fail.`, evidence its first 20 `steps:`, choices `pass`, `fail` and source `<test-case file>:<the case's line>`.
- AC-527.2 When a Sign-offs row names the T-id and has a Result, the gates command shall list no gate for it.
Errors: -
Tests: T-527.1 [integration], T-527.2 [integration]  (test-cases/gates.yaml)
Traces: cli:prd_gates

### FR-528 The order of the gates
Status: live (since 43.1.0)
Source: prd-toolkit/scripts/prdlint/gates.py:307 @cb33d856
Acceptance (EARS):
- AC-528.1 The gates command shall list the gates in the kind order `approval`, `error-class`, `deploy-step`, `adoption`, `signoff`, and within a kind by id as text, in both `list` and `list --json`.
Errors: -
Tests: T-528.1 [integration]  (test-cases/gates.yaml)
Traces: cli:prd_gates

### FR-529 What answer refuses
Status: live (since 43.1.0)
Source: prd-toolkit/scripts/prdlint/gates.py:519 @cb33d856
Acceptance (EARS):
- AC-529.1 If the reply is empty or only white space, the gates command shall refuse with `refused: the reply is empty`.
- AC-529.2 If the gate is not in the folder's listing at the time of the answer, or `--question` is given and differs from the gate's question, the gates command shall refuse with `refused: the gate changed; list again`.
- AC-529.3 If a flag is given that the gate's kind does not take (`--choice` approval, error-class, deploy-step, adoption, signoff; `--class` error-class; `--result` signoff; `--item` and `--correction` adoption), the gates command shall refuse with `refused: <the flag> does not apply to <kind>`.
- AC-529.4 If `--choice` names a choice an approval, error-class or deploy-step gate does not offer, the gates command shall refuse with `refused: <gate id> offers <its choices joined by ", ">, not <choice>`; and for an error-class gate, `--choice correct` without `--class` with `refused: --choice correct needs --class`, and `--class` with another choice with `refused: --class goes with --choice correct`.
- AC-529.5 When the gates command refuses an answer, it shall print the one refusal line on stderr, run no owning script, write no file, make no commit, append nothing to the answer log and exit 1.
Errors: -
Edge cases: a NUL in any text is refused as `refused: --<name> holds a NUL character`, reachable through the inbox → AC-549.1
Tests: T-529.1 [integration], T-529.2 [integration], T-529.3 [integration], T-529.4 [integration], T-529.5 [integration]  (test-cases/gates.yaml)
Traces: cli:prd_gates

### FR-530 Approve a change
Status: live (since 43.1.0)
Source: prd-toolkit/scripts/prdlint/gates.py:406 @cb33d856
Acceptance (EARS):
- AC-530.1 When an approval gate is answered with no `--choice` or `--choice approve`, the gates command shall run `prd_change.py approve <prd_dir> --reply=<reply> --dry-run=<the verdict's dry_run.record>`, adding `--refs=<refs>` when the verdict has a non-blank `refs`, and give that run's stdout, stderr and exit code as the answer's result.
- AC-530.2 If the verdict's `dry_run.record` is null or empty, the gates command shall refuse with `refused: the verdict holds no dry-run record` and exit 1.
Errors: -
Tests: T-530.1 [integration], T-530.2 [integration]  (test-cases/gates.yaml)
Traces: cli:prd_gates; cli:prd_change

### FR-531 Send a change back
Status: live (since 43.1.0)
Source: prd-toolkit/scripts/prdlint/gates.py:409 @cb33d856
Acceptance (EARS):
- AC-531.1 When an approval gate is answered with `--choice changes`, the gates command shall rewrite `.prd-review.json` with `owner` `{"choice": "changes", "reply": <reply>, "at": <ISO time>}`, `ready` false and `owner: <reply>` appended to `blockers`, print `recorded changes for <gate id>`, commit nothing and exit 0, and the folder shall then list no approval gate.
Errors: -
Tests: T-531.1 [integration]  (test-cases/gates.yaml)
Traces: cli:prd_gates

### FR-532 Confirm or correct an error's class
Status: live (since 43.1.0)
Source: prd-toolkit/scripts/prdlint/gates.py:426 @cb33d856
Acceptance (EARS):
- AC-532.1 When an error-class gate is answered with `confirm` (the default) or with `correct` and `--class`, the gates command shall run `prd_error.py confirm <prd_dir> <E-id> --reply=<reply>`, with `--class=<class>` for `correct`, and when that run exits 0, commit `errors.md` alone by path with the message `docs(prd): confirm <E-id>`, a blank line and `Refs: <E-id>`, leaving other staged work staged.
Errors: -
Edge cases: the owner's non-zero exit commits nothing → AC-536.1
Tests: T-532.1 [integration], T-532.2 [integration]  (test-cases/gates.yaml)
Traces: cli:prd_gates; cli:prd_error

### FR-533 Reply to a deploy run's human step
Status: live (since 43.1.0)
Source: prd-toolkit/scripts/prdlint/gates.py:441 @cb33d856
Acceptance (EARS):
- AC-533.1 When a deploy-step gate is answered, the gates command shall run `prd_deploy.py confirm <prd_dir> --run <run id> --step <step> --reply=<reply>`, give its result as the answer's, and commit nothing.
Errors: -
Tests: T-533.1 [integration]  (test-cases/gates.yaml)
Traces: cli:prd_gates; cli:prd_deploy

### FR-534 Answer an adoption area
Status: live (since 43.1.0)
Source: prd-toolkit/scripts/prdlint/gates.py:447 @cb33d856
Acceptance (EARS):
- AC-534.1 When an adoption gate is answered with `--item <id>` and `--choice <decision>`, the gates command shall run `prd_confirm.py answer <prd_dir> <area> <id> --decision <decision> --reply=<reply>`, with `--correction=<text>` when given, and append nothing to the answer log.
- AC-534.2 When an adoption gate is answered with `--choice done`, the gates command shall run `prd_confirm.py done <prd_dir> <area>` and give its result.
- AC-534.3 If an adoption answer has no `--choice`, or a choice other than `done` with no `--item`, the gates command shall refuse with `refused: an adoption answer needs --item with --choice, or --choice done`; `--item` with `done` with `refused: --item does not apply to --choice done`; an item the area does not hold with `refused: unknown item '<id>'`; and a decision the item's kind does not allow with `refused: <id> cannot be answered <decision>; allowed: <its decisions, sorted, joined by ", ">`.
Errors: -
Edge cases: an item that already holds an answer may be answered again, which replaces its answer, as the form's Undo does; the decision is checked against the item's kind, the same decisions the gate's `choices` are built from (the owner, 2026-12-19, Q-04) → AC-534.1, AC-534.3
Tests: T-534.1 [integration], T-534.2 [integration], T-534.3 [integration]  (test-cases/gates.yaml)
Traces: cli:prd_gates; cli:prd_confirm

### FR-535 Sign off an acceptance case
Status: live (since 43.1.0)
Source: prd-toolkit/scripts/prdlint/gates.py:468 @cb33d856
Acceptance (EARS):
- AC-535.1 When a sign-off gate is answered with `--result pass` or `--result fail`, the gates command shall write the row `| <T-id> | <owner> | <today> | <result> |` into the `testing.md` Sign-offs table, after its last row, or in place of a row that names the T-id with an empty Result, keeping the file's line endings; print that row; and commit `testing.md` alone by path with the message `docs(prd): sign off <T-id>`, a blank line and `Refs: <the requirement>`, the requirement being the FR or NFR whose `Tests:` line lists the T-id, else the one numbered as the case's `ac:`.
- AC-535.2 If `--result` is missing, the gates command shall refuse with `refused: signoff needs --result pass|fail`; a value other than `pass` or `fail` with `refused: --result must be pass or fail`; a `--choice` that differs from `--result` with `refused: --choice <choice> disagrees with --result <result>`; and a `testing.md` with no Sign-offs heading with `refused: testing.md has no Sign-offs section`.
Errors: -
Edge cases: a Sign-offs section with no table gets the header row, the separator and the row → AC-535.1; the reply is kept only in the answer log → AC-538.1
Tests: T-535.1 [integration], T-535.2 [integration]  (test-cases/gates.yaml)
Traces: cli:prd_gates

### FR-536 A commit that fails
Status: live (since 43.1.0)
Source: prd-toolkit/scripts/prdlint/gates.py:376 @cb33d856
Acceptance (EARS):
- AC-536.1 If the commit of an error-class or sign-off answer fails, the gates command shall leave the owner's write in the working tree and unstaged, add `git commit failed: <git's message>` to the result's stderr, append nothing to the answer log and exit 1; and if the owning script exits non-zero, it shall commit nothing.
Errors: -
Tests: T-536.1 [integration]  (test-cases/gates.yaml)
Traces: cli:prd_gates

### FR-537 What answer prints
Status: live (since 43.1.0)
Source: prd-toolkit/scripts/prd_gates.py:290 @cb33d856
Acceptance (EARS):
- AC-537.1 When `answer` is run without `--json`, the gates command shall print the result's stdout lines on stdout and its stderr lines on stderr, and exit with the result's exit code.
- AC-537.2 When `answer` is run with `--json`, the gates command shall print the one-line document `{"interface": 1, "kind": "gates.answer", "gate": <id>, "result": {"stdout": [...], "exit": N}}`, the result holding `stderr` too when there was any, and exit with the result's exit code.
Errors: -
Tests: T-537.1 [integration], T-537.2 [integration]  (test-cases/gates.yaml)
Traces: cli:prd_gates

### FR-538 The answer log
Status: live (since 43.1.0)
Source: prd-toolkit/scripts/prdlint/gates.py:586 @cb33d856
Acceptance (EARS):
- AC-538.1 When an answer's result exits 0, the gates command shall append one JSON line to `<git common dir>/prd-gates-log.jsonl` with the keys `at` (UTC, `YYYY-MM-DDTHH:MM:SSZ`), `prd` (the slug), `worktree` (the resolved absolute path of the answering worktree), `gate`, `choice`, `reply` (verbatim) and `by` (`cli` from `prd_gates.py answer`, `form` from the inbox), in that order; `choice` is the given choice, else `approve`, `confirm`, `confirm` or the result for an approval, error-class, deploy-step or sign-off gate; an adoption item answer appends no line and `done` appends one.
Errors: -
Tests: T-538.1 [integration]  (test-cases/gates.yaml)
Traces: cli:prd_gates

### FR-539 Wait for one gate's answer
Status: verified
Source: prd-toolkit/scripts/prdlint/gates.py:703 @cb33d856
Acceptance (EARS):
- AC-539.1 When the answer log holds a line for the gate whose `at` is at or after the second `wait` started, from the waited worktree (`--worktree`, else the one holding `prd_dir`), or from any worktree for a deploy-step gate, the gates command shall print `{"interface": 1, "kind": "gates.outcome", "gate", "worktree", "choice", "reply", "by", "at"}` from that line and exit 0.
- AC-539.2 If the gate is not pending in a PRD folder that reads, and no such line appears within one second and while no live answering marker holds it, the gates command shall print the outcome with `choice`, `reply`, `by` and `at` null and exit 1.
- AC-539.3 If `--timeout S` passes before either, the gates command shall print `prd_gates: timed out waiting for <gate id>` on stderr, nothing on stdout, and exit 3.
- AC-539.4 If the PRD folder cannot be read at one of `wait`'s looks (a write in progress, or `prd.md` gone), the gates command shall count the gate as pending at that look, and a later look shall decide.
Errors: -
Edge cases: a PRD folder that cannot be read at a look counts as pending (E-207) → AC-539.4; an `answer` still at work holds an answering marker (`<git common dir>/prd-gates-answering/<key>`, younger than 15 minutes, a live pid) and wait waits for its line → AC-539.2
Tests: T-539.1 [integration], T-539.2 [integration], T-539.3 [integration], T-539.4 [integration]  (test-cases/gates.yaml)
Traces: cli:prd_gates; E-207

### FR-540 A session waiting on a gate
Status: live (since 43.1.0)
Source: prd-toolkit/scripts/prdlint/gates.py:661 @cb33d856
Acceptance (EARS):
- AC-540.1 While `wait` runs, the gates command shall hold the file `<git common dir>/prd-gates-waiting/<key>-<pid>` holding its pid, `<key>` the SHA-1 hex of `<the resolved worktree path>`, NUL, `<gate id>` (an empty path for a deploy-step gate), and shall remove it when `wait` returns.
- AC-540.2 The inbox card of a gate shall hold `waiting` true while such a file for its worktree and gate names a live process, and false otherwise, removing a file whose process is gone.
Errors: -
Tests: T-540.1 [integration], T-540.2 [integration]  (test-cases/gates.yaml)
Traces: cli:prd_gates

### FR-541 Start the decision inbox
Status: live (since 43.1.0)
Source: prd-toolkit/scripts/prd_gates.py:143 @cb33d856
Acceptance (EARS):
- AC-541.1 When `prd_gates.py serve <prd_dir>` starts, the gates command shall bind 127.0.0.1, print `url=http://127.0.0.1:<port>/?token=<token>` as its first stdout line, `#gate=<id>` appended when `--gate` is given, the token a new 32-character URL-safe one, and open the browser unless `--no-open`.
- AC-541.2 While the inbox serves, the gates command shall hold the lock file `<git common dir>/prd-inbox-<slug>.json`, mode 0600, holding `{"pid", "port", "token", "started", "prd"}`, and shall delete it when the inbox stops or its server is closed.
- AC-541.3 If `--json` is given before `serve` (`prd_gates.py --json serve <prd_dir>`), the gates command shall print `prd_gates: serve prints no JSON document` on stderr and the error document of AC-520.2's shape on stdout, and exit 2.
Errors: -
Tests: T-541.1 [integration], T-541.2 [integration], T-541.3 [integration]  (test-cases/gates.yaml)
Edge cases: `--json` after `serve` (`prd_gates.py serve <prd_dir> --json`) is a usage error: `serve` takes no `--json` of its own, so the argument parser reports `unrecognized arguments: --json` on stderr and the command exits 2 → AC-541.3
Traces: cli:prd_gates

### FR-542 Stop the decision inbox
Status: approved
Source: prd-toolkit/scripts/prdlint/formserver.py:189 @c76a4568
Acceptance (EARS):
- AC-542.1 When `--idle-minutes` (default 120) pass with no authorized request, or on Ctrl-C or SIGTERM, the gates command shall stop serving and exit 3.
Errors: -
Tests: T-542.1 [integration], T-542.2 [integration], T-542.3 [unit], T-542.4 [unit]  (test-cases/gates.yaml)
Traces: cli:prd_gates

### FR-543 One live inbox per PRD
Status: live (since 43.1.0)
Source: prd-toolkit/scripts/prdlint/gates.py:895 @cb33d856
Acceptance (EARS):
- AC-543.1 If a lock file names a running pid whose `GET /ping` with its token answers 200 within 2 seconds, `serve` without `--gate` shall print `prd_gates: an inbox is already serving at http://127.0.0.1:<port>/?token=<token>` on stderr and exit 1.
- AC-543.2 If the lock file is not live, the gates command shall delete it and start the inbox.
Errors: -
Edge cases: a lock file that exists, cannot be linked in three tries and is never live gives `prd_gates: cannot write prd-inbox-<slug>.json` on stderr and exit 1, a refusal that names its cause (the owner, 2026-12-19, Q-05) → AC-543.2
Tests: T-543.1 [integration], T-543.2 [integration]  (test-cases/gates.yaml)
Traces: cli:prd_gates

### FR-544 serve --gate and the standby
Status: verified
Source: prd-toolkit/scripts/prd_gates.py:168 @cb33d856
Acceptance (EARS):
- AC-544.1 If `serve --gate <id>` names a gate the folder's listing does not hold, the gates command shall print `prd_gates: <id> is not pending` on stderr and exit 1.
- AC-544.2 When `serve --gate` finds a live inbox, the gates command shall print AC-543.1's line and stand by, looking once a second, and shall exit 3 once `--idle-minutes` have passed since it began standing by.
- AC-544.3 While the gate is pending, when the inbox it stands behind stops, the gates command shall take over at the same port with the same token, print `url=<that URL>#gate=<id>`, open no browser, and serve as FR-541 and FR-542 say.
- AC-544.4 When the gate leaves the listing and no answering marker holds it, the standby shall wait 5 seconds, print `prd_gates: <id> is not pending` on stderr and exit 1.
- AC-544.5 If the PRD folder cannot be read at one of the standby's looks, the standby shall count the gate as pending at that look, and a later look shall decide.
Errors: -
Edge cases: another standby that took the port first is stood behind → AC-544.3; a port held by anything else is `prd_gates: cannot take over the inbox at port <N>: <reason>`, exit 2; SIGTERM while standing by is exit 3 → AC-542.1; `--gate` names a gate of the given folder's own listing, since a session serves for a gate in its own worktree, and the standby's wider look (with other worktrees' approval gates) only decides whether it keeps standing by (the owner, 2026-12-19, Q-01) → AC-544.1, AC-544.4
Tests: T-544.1 [integration], T-544.2 [integration], T-544.3 [integration], T-544.4 [integration], T-544.5 [integration]  (test-cases/gates.yaml)
Traces: cli:prd_gates

### FR-545 When the inbox cannot start
Status: live (since 43.1.0)
Source: prd-toolkit/scripts/prd_gates.py:132 @cb33d856
Acceptance (EARS):
- AC-545.1 If `--port N` is in use, the gates command shall print `prd_gates: port N is in use` on stderr and exit 2.
- AC-545.2 If the inbox page names an include file that does not exist, the gates command shall print `prd_gates: cannot start the inbox: include <name> not found` on stderr and exit 2.
- AC-545.3 Where the inbox page itself is not installed, the inbox shall serve at `/` the placeholder page that says `The inbox page is not installed. This inbox answers GET /gates and POST /answer.`
Errors: -
Tests: T-545.1 [integration], T-545.2 [integration], T-545.3 [integration]  (test-cases/gates.yaml)
Traces: cli:prd_gates

### FR-546 The inbox's listing
Status: live (since 43.1.0)
Source: prd-toolkit/scripts/prdlint/gates.py:1054 @cb33d856
Acceptance (EARS):
- AC-546.1 When the inbox lists its gates, it shall give a `deploy-step` gate's card once, in the first group that lists it.
- AC-546.2 When the inbox lists its gates, it shall give as `answers` the answer-log lines whose `prd` is the slug and whose `at` is at or after the inbox's start, in log order.
Errors: -
Edge cases: the groups and their order are contracts/cli.yaml `prd_gates.listing` and inbox-cards FR-071
Tests: T-546.1 [integration], T-546.2 [integration]  (test-cases/gates.yaml)
Traces: cli:prd_gates; inbox-cards FR-071

### FR-547 What a card holds by kind
Status: verified
Source: prd-toolkit/scripts/prdlint/gates.py:1009 @8742419d
Acceptance (EARS):
- AC-547.1 The card of an approval gate shall hold the verdict's `restate`, `touches`, `bump`, `impact` and `dry_run`; `diff`, the output of `git diff --no-color --no-ext-diff <base> -- <PRD folder>` in its worktree, cut at 200 KiB with `diff_truncated` true when cut; and `version`, `{"from": <prd.md's version at the base>, "to": <its version now>}`, the base being the verdict's `base` when it is a commit, else the branch's upstream, else the PRD's trunk (the `trunk` value of its `prd.md` frontmatter, or `main` where the frontmatter has no `trunk` key) when a commit has that name, else HEAD.
- AC-547.2 The card of a deploy-step gate shall hold `run`, `step` (a number), `env`, `actor`, `do` and `check` of the runbook step; of an unreadable run log, `run` and `unreadable` true; of a sign-off gate, `tid`, `owner`, and the case's `input` and `expect` as JSON values; of an adoption gate, `area`.
Errors: -
Edge cases: a PRD that names no trunk falls back to `main`, as before the key existed → AC-547.1; the trunk is read from the working tree's `prd.md`, whatever the PRD's format → AC-547.1
Tests: T-547.1 [integration], T-547.2 [integration], T-547.3 [integration]  (test-cases/gates.yaml)
Traces: cli:prd_gates; card-context FR-067

### FR-548 Answer a gate in the inbox
Status: live (since 43.1.0)
Source: prd-toolkit/scripts/prdlint/gates.py:1079 @cb33d856
Acceptance (EARS):
- AC-548.1 When `POST /answer` names a group's worktree, a gate and its question, the inbox shall build the reply from the button and the words, their surrounding white space removed: `<label>` with no words, `<label>: <words>` with words, then ` (form)`, the labels `Approve`, `Request changes`, `Confirm the class`, `Correct it to <class>`, `Ask a question`, `Pass`, `Fail`; a deploy-step's reply being its words, then ` (form)`; it shall run the answer in that worktree with `by` `form`, and answer 200 with `{"gate", "result"}` when the result exits 0.
- AC-548.2 If the button needs words (`changes`, `correct`, `question`, `fail`, a deploy-step's `send`) and there are none, the inbox shall answer 400 with `refused: <label, or Send reply> needs your words`, a label's class written `…` (`refused: Correct it to … needs your words`); `correct` without a class with `refused: Correct it to… needs a class`; a class that is not one of the six with `refused: class must be one of code bug, spec gap, invalid requirement, environment, standard, not a defect; got '<class>'`; a button the kind lacks with `refused: a <kind> gate has no button '<button>'`.
- AC-548.3 If the answer is refused because the gate changed, the inbox shall answer 409 with `refused: the gate changed; list again`; for another refusal, 400 with `refused: <why>`; for an owner that exits 1 (or a deploy-step owner that exits 2 without an internal error), 400 with the result and `error`; for any other owner exit, 500.
Errors: -
Tests: T-548.1 [integration], T-548.2 [integration], T-548.3 [integration]  (test-cases/gates.yaml)
Traces: cli:prd_gates; inbox-cards FR-254

### FR-549 The inbox's request checks
Status: live (since 43.1.0)
Source: prd-toolkit/scripts/prdlint/gates.py:1038 @cb33d856
Acceptance (EARS):
- AC-549.1 If a `POST /answer` body names no worktree as a non-empty string, the inbox shall answer 400 `name the worktree by its absolute path`; a path that is not a worktree holding the PRD folder, 404 `<path> is not a worktree of this repository holding <PRD folder>`; no gate, 400 `name the gate`; no question string, 400 `send the question the page showed; the inbox never answers without it`; words or a class that are not text, 400 `words and class must be text`; no `choice` or `result` string, 400 `send the button: choice`; an adoption gate, 400 `an adoption gate is answered item by item, then Done, through /adoption/<area>/`; a NUL in the words, 400 `refused: --reply holds a NUL character`; and it shall run nothing for any of them.
Errors: -
Tests: T-549.1 [integration]  (test-cases/gates.yaml)
Traces: cli:prd_gates

### FR-550 The inbox's adoption routes
Status: verified
Source: prd-toolkit/scripts/prdlint/gates.py:1153 @e8879910
Acceptance (EARS):
- AC-550.1 When `GET /adoption/<area>/items?wt=<worktree>` is sent for an area of `adoption.md` with an answers file in that worktree, the inbox shall answer 200 with `{"area", "items", "answers", "open", "changed"}`, each item with its `summary`; and `POST /adoption/<area>/answer` and `/undo` shall answer as the confirm form's routes do (AC-559.2), against that worktree's answers file.
- AC-550.2 When `POST /adoption/<area>/done` carries the gate's current question and no item is open, the inbox shall run `answer` with `--choice done`, the reply `Done (form)` and `by` `form`, and answer 200 `{"open": []}`; with an item open, 409 `{"open": [<ids>]}`; with no question, 400 `send the question the page showed; the inbox never answers without it`; with a question that changed, 409 with `refused: the gate changed; list again`.
- AC-550.3 If `wt` is missing, the inbox shall answer 400 `name the worktree: ?wt=<absolute path>`; an area `adoption.md` does not list, 404 `area <area> is not in adoption.md`; an area with no answers file, 404 `area <area> has no answers file in <worktree>`; `items` by POST or another verb by GET, 404 `no such request`.
Errors: -
Tests: T-550.1 [integration], T-550.2 [integration], T-550.3 [integration]  (test-cases/gates.yaml)
Traces: cli:prd_gates; cli:prd_confirm

### FR-551 The token and the request rules
Status: live (since 43.1.0)
Source: prd-toolkit/scripts/prdlint/formserver.py:124 @cb33d856
Acceptance (EARS):
- AC-551.1 If a request to the inbox or the confirm form carries no token or a wrong one, in the `token` query parameter or, for any path but `/`, the `X-Prd-Token` header, the server shall answer 403 `{"error": "missing or wrong token"}`, change nothing and leave its idle clock as it was.
- AC-551.2 When an authorized `GET /ping` is sent, the server shall answer 200 `{"ok": true}`; an unknown route, 404 `{"error": "no such request"}`; an unexpected failure, 500 `{"error": "internal error"}`.
- AC-551.3 If a POST has no Content-Length, the server shall answer 400 `a POST needs a Content-Length`; a body over 1 MiB, 413 `request body is over 1 MB`; a body cut short, 400 `body is shorter than its Content-Length`; a body that is not JSON, 400 `body is not JSON`; JSON that is not an object, 400 `body must be a JSON object`.
- AC-551.4 The server shall send every JSON answer as `application/json; charset=utf-8` and every answer with `Cache-Control: no-store` and a `Content-Length`.
Errors: -
Tests: T-551.1 [integration], T-551.2 [integration], T-551.3 [integration], T-551.4 [integration]  (test-cases/gates.yaml)
Traces: cli:prd_gates; cli:prd_confirm

### FR-552 The served page
Status: live (since 43.1.0)
Source: prd-toolkit/scripts/prdlint/formserver.py:34 @cb33d856
Acceptance (EARS):
- AC-552.1 When an authorized `GET /` is sent, the inbox shall answer 200 `text/html; charset=utf-8` with the header `Content-Security-Policy: default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'; base-uri 'none'; form-action 'none'` and the body `templates/gates/inbox.html` with each line that is only `<!-- include: <name> -->` (leading spaces allowed) replaced, its line end included, by the text of `templates/confirm/<name>`, with a newline added after that text when it ends in none and the line had one, includes not nested; the confirm form shall do the same with `templates/confirm/form.html`.
Errors: -
Edge cases: a vendored copy reads `.prd-toolkit/gates/inbox.html` and `.prd-toolkit/confirm/` → AC-552.1
Tests: T-552.1 [integration], T-552.2 [integration]  (test-cases/gates.yaml)
Traces: cli:prd_gates; cli:prd_confirm

### FR-553 The items of an area
Status: verified
Source: prd-toolkit/scripts/prdlint/confirm.py:244 @cb33d856
Acceptance (EARS):
- AC-553.1 The confirm command shall give an area these items, in this order: a `requirement` per `as-built` block of `features/<area>.md`; a `bug` per open `errors.md` entry whose `Touches:` names one of the area's blocks or whose `Detected:` names the area as a whole word; a `question` per section 13 bullet that names one of the area's IDs, its ID the bullet's `Q-nn` or else `Q-<the bullet's position, two digits>`; and a `marker` per `[NEEDS CLARIFICATION: …]` marker in a contract YAML value under a key the area names (a backticked span or an underscore or camelCase word on a `Traces:` line, or its test cases' targets), its ID `<file under contracts/>:<key path from the named key>`.
- AC-553.2 If the area is not in `adoption.md`, the confirm command shall refuse with `area <area> is not in adoption.md`; with no item, `area <area> has no item to confirm`; with two items under one ID, `item ID <id> appears twice in <where>`.
Errors: -
Tests: T-553.1 [integration], T-553.2 [integration], T-553.3 [integration]  (test-cases/gates.yaml)
Traces: cli:prd_confirm

### FR-554 Print what is still open
Status: verified
Source: prd-toolkit/scripts/prd_confirm.py:30 @cb33d856
Acceptance (EARS):
- AC-554.1 When `prd_confirm.py status <prd_dir> --area <area>` is run, the confirm command shall print `<answered>/<total>` and then one line `open <id>` per open item, in item order, and exit 0.
Errors: -
Tests: T-554.1 [integration]  (test-cases/gates.yaml)
Traces: cli:prd_confirm

### FR-555 Start the answers file
Status: verified
Source: prd-toolkit/scripts/prdlint/confirm.py:520 @a8f3ae90
Acceptance (EARS):
- AC-555.1 When `prd_confirm.py open <prd_dir> --area <area> [--summaries F]` is run and no answers file exists, the confirm command shall write `<repository root>/.prd-confirm-<area>.json` as `{"prd", "area", "commit" (HEAD's full SHA, as `git rev-parse HEAD` prints it), "summaries", "answers": {}}`, add the line `/.prd-confirm-*.json` to `<git common dir>/info/exclude` once, print the file's path and exit 0.
- AC-555.2 If the answers file exists, the confirm command shall print `refused: .prd-confirm-<area>.json exists; answer, run status, or move it aside` on stderr, leave the file as it was and exit 1.
- AC-555.3 If a summary names no item of the area, is not text, does not mention its item's ID, or is over 400 characters, the confirm command shall refuse with `summary for <id> names no item of <area>`, `summary for <id> must be text`, `summary for <id> does not mention <id>` or `summary for <id> is over 400 characters`, write no file and exit 1.
Errors: -
Tests: T-555.1 [integration], T-555.2 [integration], T-555.3 [integration]  (test-cases/gates.yaml)
Traces: cli:prd_confirm

### FR-556 Answer one item outside the form
Status: verified
Source: prd-toolkit/scripts/prdlint/confirm.py:488 @a8f3ae90
Acceptance (EARS):
- AC-556.1 When `prd_confirm.py answer <prd_dir> <area> <id> --decision <d> --reply <r>` is run with a decision the item's kind allows (requirement: confirm, correct, bug, ask; bug: bug, intended, ask; question: intended, fix, answer; marker: answer), the confirm command shall store under `answers.<id>` `{"decision", "text" (the correction, else the reply, stripped), "reply" (verbatim), "fingerprint", "where", "served", "at"}`, set the file's `prd` and `area`, and its `commit` (HEAD's full SHA) when the file holds none, keep every other key of the file but `done`, which it removes, print `answered <id>` and exit 0.
- AC-556.2 If the reply is empty, the confirm command shall refuse with `the reply is empty`; an empty `--correction` with `--correction is empty`; an unknown item with `unknown item '<id>'`; an unknown decision with `unknown decision '<d>'`; a decision the kind does not allow with `decision <d> is not allowed for a <kind>`; a bug confirmed in `errors.md` with `<id> is confirmed in errors.md; change it through /prd-toolkit:prd-error`; each as `refused: <why>` on stderr, exit 1.
Errors: -
Tests: T-556.1 [integration], T-556.2 [integration]  (test-cases/gates.yaml)
Traces: cli:prd_confirm

### FR-557 Mark an area done
Status: verified
Source: prd-toolkit/scripts/prdlint/confirm.py:503 @a8f3ae90
Acceptance (EARS):
- AC-557.1 When `prd_confirm.py done <prd_dir> <area>` is run and no item is open, the confirm command shall write `"done": true` into the answers file, keeping its other keys, print `done <area>` and exit 0.
- AC-557.2 If an item is open, the confirm command shall print `refused: <n> item(s) still open: <ids joined by ", ">`, leave the file as it was and exit 1.
- AC-557.3 When an answer or an undo is written after `done`, the confirm command shall remove `done`.
Errors: -
Tests: T-557.1 [integration], T-557.2 [integration], T-557.3 [integration]  (test-cases/gates.yaml)
Traces: cli:prd_confirm

### FR-558 What counts as open
Status: verified
Source: prd-toolkit/scripts/prdlint/confirm.py:380 @a8f3ae90
Acceptance (EARS):
- AC-558.1 The confirm command shall count an item open when the answers file holds no answer for it, or one whose fingerprint (the SHA-256 of the item's served text) differs from the item's now; and a bug whose `errors.md` entry is `confirmed` answered, with or without an answers file.
Errors: -
Tests: T-558.1 [integration], T-558.2 [integration]  (test-cases/gates.yaml)
Traces: cli:prd_confirm

### FR-559 The confirm form
Status: verified
Source: prd-toolkit/scripts/prd_confirm.py:55 @cb33d856
Acceptance (EARS):
- AC-559.1 When `prd_confirm.py serve <prd_dir> --area <area>` starts, the confirm command shall add the exclude line of AC-555.1, bind 127.0.0.1, print `url=http://127.0.0.1:<port>/?token=<64 hex digits>` and serve the form; and when `--idle-minutes` pass with no request, it shall print `prd_confirm: stopped after <N> minutes with no page open; <a> of <t> answered, kept in .prd-confirm-<area>.json; serve again to go on` on stderr and exit 3.
- AC-559.2 When the form receives `GET /items`, it shall answer 200 with FR-550's object; `POST /answer` `{id, decision, text?, acs?}` checked as AC-556.2 checks, `acs` only with `correct` and only the item's AC IDs, `correct` needing text or an edited AC, it shall store the answer and answer 200 `{"open": [...]}`, or 400 `{"error": <why>}`; `POST /undo` `{id}` shall remove that answer and `done` and answer 200 `{"open": [...]}`.
- AC-559.3 When the form receives `POST /done` and no item is open, it shall write `done` as AC-557.1 does, answer 200 `{"open": []}` and stop with exit 0; with an item open, 409 `{"open": [<ids>]}`.
Errors: -
Edge cases: `--summaries F`, else the file's saved summaries; a saved summary that breaks AC-555.3 is refused at start → AC-560.1; SIGTERM or Ctrl-C is exit 3 → AC-542.1
Tests: T-559.1 [integration], T-559.2 [integration], T-559.3 [integration]  (test-cases/gates.yaml)
Traces: cli:prd_confirm

### FR-560 The confirm command's errors
Status: verified
Source: prd-toolkit/scripts/prd_confirm.py:120 @a8f3ae90
Acceptance (EARS):
- AC-560.1 If no subcommand is given, the confirm command shall print its usage on stderr and exit 2; if `prd_dir` holds no `prd.md`, an answers file is not valid JSON on `status` or `serve`, or the area's items are refused on `status` or `serve`, it shall print `prd_confirm: <why>` on stderr and exit 2.
Errors: -
Tests: T-560.1 [integration], T-560.2 [integration]  (test-cases/gates.yaml)
Traces: cli:prd_confirm

### FR-566 Recommendations for the items of an area
Status: verified
Source: prd-toolkit/scripts/prdlint/confirm.py:292 @ff63b8c9
Flow: 1. the session that opens an area for confirmation writes its recommendations as JSON → 2. `prd confirm open --recommendations` checks them and keeps them in the answers file → 3. each item of the form and of the inbox carries its own → 4. the owner fills the answer in from it with one button, edits it and saves it, as any answer
Acceptance (EARS):
- AC-566.1 When `prd_confirm.py open <prd_dir> --area <area> --recommendations F` is run, with or without `--summaries`, and no answers file exists, the confirm command shall do what AC-555.1 states and write in the answers file, between `summaries` and `answers`, the key `recommendations`: for each item ID of F, in F's order, `{"decision", "text", "reason", "fingerprint"}`, `text` and `reason` with the white space around them removed, `decision` null when F gives none, `text` null when F gives none or a blank one, and `fingerprint` the item's (AC-558.1).
- AC-566.2 If F cannot be used, the confirm command shall print one `refused: <why>` line on stderr, write no file and exit 1. `<why>` is the first of these that holds, F's entries taken in order and each entry checked in this order: `cannot read recommendations <F>: <the read or JSON error>`; `recommendations <F> must be a JSON object mapping item ID to recommendation`; `recommendation for <id> names no item of <area>`; `recommendation for <id> must be an object of text: reason, and optionally decision and text`, for a value that is not an object, another key, or a key's value that is not a string; `recommendation for <id> has no reason`, for one left out or blank; `recommendation for <id>: the reason is over 600 characters`, counted without the white space around it; `recommendation for <id> has text and no decision`, for a text that is not blank; `recommendation for <id> is confirm; recommend only what should not be confirmed`; `recommendation for <id>: intended on a bug takes no text`, for a text that is not blank; and `recommendation for <id>: <refusal>`, `<refusal>` what the form answers when that decision and text are sent for the item: `unknown decision '<d>'`, `decision <d> is not allowed for a <kind>`, `<id> is confirmed in errors.md; change it through /prd-toolkit:prd-error`, `correct needs text or an edited AC`, `a fix needs its words: what should it do instead?`, or `<d> needs text` for `bug`, `ask` and `answer`.
- AC-566.3 If every entry of F passes AC-566.2 and F has no entry for a `question` item of the area, or for a `bug` item whose `errors.md` entry is not `confirmed`, the confirm command shall print `refused: no recommendation for <ids>; give each open error and question one, or a reason with no decision` on stderr, `<ids>` those items' IDs in item order joined by `, `, write no file and exit 1.
- AC-566.4 The confirm command's `GET /items` and the inbox's `GET /adoption/<area>/items` shall give each item the key `recommendation`: `{"decision", "text", "reason"}` as the answers file keeps them, when it keeps one for the item whose `fingerprint` is the item's now; else null.
- AC-566.5 The item panel (`templates/confirm/panel.html`), in the form and in the inbox, shall show on an item whose `recommendation` is not null, above the answer's controls, a section headed `Recommended: <label>`, `<label>` the label of the decision's button without its `…`, or `No recommendation` when `decision` is null, that holds the `text` when there is one and `Why: <reason>`, each inserted as text, never as HTML. While the item can be answered and `decision` is not null, the section shall hold a button `Use this`, which reads `Replace my words with this` while the answer box holds other words than `text`. The button shall put `text` in the answer box, open the decision's own box when it has one, else mark and focus the decision's button, and send nothing. The item list shall mark each requirement that has a recommendation with a decision.
Errors: -
Edge cases: `open` without `--recommendations` writes the file as before, with no such key → AC-555.1; an answers file that exists is refused as before → AC-555.2; `--summaries` is checked first → AC-555.3; a requirement or a marker may have no entry → AC-566.3; an entry with a reason and no decision says why none is recommended and counts as given → AC-566.3, AC-566.5; an item whose text changed after `open` shows none, since the recommendation was written for the old text → AC-566.4; a recommendation is no answer: the item stays open until the owner saves one → AC-558.1; an item already answered shows its recommendation without the button until the owner presses Change → AC-566.5
Tests: T-566.1 [integration], T-566.2 [integration], T-566.3 [integration], T-566.4 [integration], T-566.5 [integration], T-566.6 [unit]  (test-cases/gates.yaml)
Traces: cli:prd_confirm; cli:prd_gates; FR-550, FR-555, FR-559
