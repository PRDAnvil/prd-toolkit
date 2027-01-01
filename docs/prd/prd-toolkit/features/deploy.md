<!-- Format: references/prd-format.md, "Requirement blocks". -->

# deploy: the deploy runner, its close check and the drift check

**A component takes no part in a deploy.** In a PRD with a stacks folder, a component may be born in another stack
than the project's main one, such as a YAML reader in Go for a product that ships in Python. Its blocks' `Status:`
lines speak of that stack, and no deploy ships its code. So a half-built one holds up no run, and a verified one is
never marked `live`. An **undeployed component** in this area is an area that `stacks.undeployed_areas(prd)` gives
(FR-602), and a block is **of** one when it stands in that area's features file. Lint and trace read the whole PRD,
these blocks included.

The close's rules are also in the caller's procedure, `skills/deploying-from-prds/running-a-deploy.md`, which lies in
an area that is not adopted. This area's build edits it, with a unit test that pins the sentences, since they only
repeat what pre-flight and the close check do:

- step 2, where it says what pre-flight refuses: a `built` block of an undeployed component does not refuse a run;
- step 3, where it moves every `verified` block to `live`: a block of an undeployed component keeps its status,
  `verified` or other, and its index row, and it says how to know such a component: a `component` row of a
  `stacks/<stack>.md` Components table names the area in its Where cell, and the `Target:` line of the area's
  features file names a stack other than the one on the `- Main stack:` line of `prd.md`;
- step 4, in the list of what `check` finds: a component that is not deployed and whose status moved.

### FR-393 Check the three packages before anything else
Status: live (since 20.3.0)
Source: prd-toolkit/scripts/prd_deploy.py:18 @51d1cd73
Acceptance (EARS):
- AC-393.1 If `pyyaml`, `sqlglot` or `openapi-spec-validator` cannot be imported, the deploy command
  (`prd_deploy.py`) shall print the missing-package line of FR-010 (AC-010.2) for the first one missing in
  that order, and exit 2, before it reads its arguments, `--help` included.
- AC-393.2 If one of those packages cannot be imported, the drift command (`prd_drift.py`, line 15) shall do
  the same, with its own name in the line.
Errors: -
Edge cases: the line lists the packages of the script's own header, `pyyaml sqlglot openapi-spec-validator`, for both scripts → AC-393.1, AC-393.2
Tests: T-393.1 [integration], T-393.2 [integration]  (test-cases/deploy.yaml)
Traces: cli:prd_deploy; cli:prd_drift; FR-010

### FR-394 Refuse a deploy command line it cannot parse
Status: live (since 20.3.0)
Source: prd-toolkit/scripts/prd_deploy.py:203 @51d1cd73
Acceptance (EARS):
- AC-394.1 If the deploy command gets no subcommand, a subcommand other than `plan`, `run`, `resume`,
  `confirm`, `rollback`, `recover`, `record` and `check`, a subcommand without `<prd_dir>` or without an
  option it requires, an option the subcommand does not take, or a `--step` or `--timeout` value that is not
  a whole number, it shall print the parser's usage and an `error:` line starting `prd_deploy.py` on stderr,
  print nothing on stdout, and exit 2. The required options are `--run` for resume, confirm, rollback,
  recover and check; `--step` for confirm, rollback and recover; `--reply` for confirm and recover; `--env`,
  `--commit` and `--reply` for record; and `--diff` for check.
- AC-394.2 When the deploy command runs with `-h` or `--help`, alone or after a subcommand, it shall print the
  help, whose first line starts `usage: prd_deploy.py`, on stdout and exit 0.
- AC-394.3 If `run`, `resume` or `rollback` gets a `--timeout` below 1, the deploy command shall print
  `prd_deploy: --timeout must be at least 1` on stderr and exit 2, before it reads the PRD folder.
Errors: -
Edge cases: `plan --timeout 5` names an option plan does not take → AC-394.1; a negative `--timeout -3` parses and is refused as below 1 → AC-394.3
Tests: T-394.1 [integration], T-394.2 [integration], T-394.3 [integration]  (test-cases/deploy.yaml)
Traces: cli:prd_deploy

### FR-395 Stop on a PRD folder the deploy command cannot load
Status: live (since 20.3.0)
Source: prd-toolkit/scripts/prd_deploy.py:210 @51d1cd73
Acceptance (EARS):
- AC-395.1 If `<prd_dir>` holds no `prd.md`, the deploy command shall print `prd_deploy: ` followed by the
  loader's message, as FR-005 defines it for the lint command (`<resolved folder>: no prd.md`), on stderr,
  print nothing on stdout, and exit 2, for every subcommand.
- AC-395.2 If the PRD's prd.md still holds the adoption map under section 8, the deploy command shall print
  `prd_deploy: <resolved folder>/prd.md: section 8: the adoption map moved to adoption.md in prd-toolkit 0.3; move the table there and leave "See adoption.md."`
  on stderr and exit 2, before any subcommand's own checks.
Errors: -
Edge cases: another load error prints `prd_deploy: internal error: <type>: <message>` (line 215), as FR-006 (AC-006.1) does for lint; no case builds one → AC-395.1
Tests: T-395.1 [integration], T-395.2 [integration]  (test-cases/deploy.yaml)
Traces: cli:prd_deploy; FR-005; FR-006

### FR-396 Plan a run without running it
Status: live (since 20.3.0)
Source: prd-toolkit/scripts/prd_deploy.py:247 @51d1cd73
Acceptance (EARS):
- AC-396.1 When `plan <prd_dir>` runs, the deploy command shall print one line per step a run would take, in
  runbook order, `<n> <actor> <env>: <title>`, an agent step's line followed by ` — ` and its `Run:`
  command, or `tests ` and its levels joined by `, ` for a tests step, and exit 0.
- AC-396.2 Where `--until <env>` is given, `plan` and `run` shall take the steps through the last step on
  `<env>` and none after it.
- AC-396.3 The `plan` subcommand shall run no command and write no file, and needs neither a clean tracked
  tree, a lint without findings, nor the repository lock of FR-418.
Errors: -
Edge cases: a human step's line has no ` — ` part → AC-396.1; `--until production` on a runbook ending on production takes every step → AC-396.2
Tests: T-396.1 [integration], T-396.2 [integration], T-396.3 [integration]  (test-cases/deploy.yaml)
Traces: cli:prd_deploy

### FR-397 Refuse a runbook the deploy command cannot plan
Status: live (since 20.3.0)
Source: prd-toolkit/scripts/prd_deploy.py:84 @51d1cd73
Acceptance (EARS):
- AC-397.1 If `--until <env>` names an environment no step runs on, `plan` and `run` shall print
  `prd_deploy: no step runs on <env>; environments with steps: <envs>` on stderr, `<envs>` the steps'
  environments in first-use order joined by `, ` (`none` when no step names one), and exit 2.
- AC-397.2 If `--until <env>` names an environment whose Production cell is not `yes` and the steps through
  its last step hold a step on a production environment, `plan` and `run` shall print
  `prd_deploy: --until <env> would include production step <n>` on stderr, `<n>` the first such step, and
  exit 2.
- AC-397.3 If the runbook has no steps, `plan` and `run` shall print `prd_deploy: the PRD has no runbook steps`
  on stderr and exit 2.
- AC-397.4 If a planned step's heading line lacks the `(actor: agent|human)` and `(env: …)` parts the runbook
  grammar gives, `plan` and `run` shall print
  `prd_deploy: step <n> does not match the runbook grammar; run prd_lint` on stderr, for the first such
  step, and exit 2.
- AC-397.5 If a planned agent step's `Run:` is neither one backticked command nor `tests <levels>`, `plan` and
  `run` shall print the AC-397.4 line for it and exit 2.
- AC-397.6 The `run` subcommand shall make the checks of AC-397.1 to AC-397.5 before it takes the repository
  lock and before pre-flight, printing no `refused:` line and writing no log when one fails.
Errors: -
Edge cases: `<n>` in AC-397.4 is the step number the line starts with → AC-397.4
Tests: T-397.1 [integration], T-397.2 [integration], T-397.3 [integration], T-397.4 [integration], T-397.5 [integration], T-397.6 [integration]  (test-cases/deploy.yaml)
Traces: cli:prd_deploy

### FR-398 Refuse to start a run that fails pre-flight
Status: approved
Source: prd-toolkit/scripts/prdlint/deploy.py:70 @51d1cd73
Acceptance (EARS):
- AC-398.1 When `run` starts, the deploy command shall check, in this order, and keep one reason for each
  check that fails: `the tracked tree has changes` (git reports a change to a tracked file); `prd_lint has findings`
  (lint, as FR-001 runs it, has a finding of a severity other than `warn`); `prd_trace has findings` (trace
  has a finding, as FR-087 defines them); and, for each block whose Status is `built` and that is of no
  undeployed component,
  `<ID> is built; its tests have not passed (run /prd-toolkit:prd-build)`.
- AC-398.2 If pre-flight keeps one reason or more (those of AC-398.1, FR-399 and FR-400, in that order), the
  deploy command shall print `refused: <reason>` on stdout for each, then
  `prd-deploy: refused step=0 run=none`, write no run log, run no step, and exit 1.
Errors: -
Edge cases: an untracked file is no change → AC-398.1; a finding of severity `warn` alone does not refuse → AC-398.1; a PRD with no stacks folder, or with no Components section in any stack file, has no undeployed component, so each `built` block refuses → AC-398.1; a `built` block of a component whose main stack is the project's refuses, though another stack builds the component too: the run ships its code → AC-398.1; a `built` block of an area born in another stack that no `component` row names refuses → AC-398.1; a lint or trace finding in a file of an undeployed component refuses like any other → AC-398.1
Tests: T-398.1 [integration], T-398.2 [integration], T-398.3 [integration], T-398.4 [integration], T-398.5 [integration], T-398.6 [integration]  (test-cases/deploy.yaml)
Traces: cli:prd_deploy; FR-001; FR-087; FR-602

### FR-399 Refuse a run whose links drift
Status: verified
Source: prd-toolkit/scripts/prdlint/deploy.py:84 @4953a3e4
Acceptance (EARS):
- AC-399.1 Where the PRD folder holds `links.md`, if the links check (`prd_links.py check`, links area) exits
  1, pre-flight shall keep the reason `prd_links check found drift: <items>`, `<items>` being each drift
  line no open change set lets through, written `<name> <item>`, or `<side> <name>` when the line names no
  item, each once, joined by `, `.
- AC-399.2 If an open change-set record lists both this PRD and a drift line's other side as members, the
  deploy command shall print `drift allowed by <start-prd>/CS-nnn: <check line>` on stdout before the
  `run: ` line, and that line adds no reason.
- AC-399.3 If the links check exits 3 (a side unreachable, no drift), pre-flight shall keep no reason for it, and
  the deploy command shall print each `unreachable` line of the check (`<side> <name>: unreachable (<why>)`) on
  stdout before the `run: ` line, so the owner sees which side went unchecked.
Errors: -
Edge cases: E-135 (the code prints no unreachable line) → AC-399.3; the check line's text is the links area's → AC-399.2
Tests: T-399.1 [integration], T-399.2 [integration], T-399.3 [integration], T-399.4 [integration]  (test-cases/deploy.yaml)
Traces: cli:prd_deploy

### FR-400 Refuse a production run that cannot go live
Status: approved
Source: prd-toolkit/scripts/prdlint/deploy.py:101 @4c0cbd47
Acceptance (EARS):
- AC-400.1 While the planned steps hold a step on a production environment, pre-flight shall keep, for each
  verified block that is of no undeployed component and each of its T-ids whose level's Gate is `deploy` and that no test cites (citations as
  FR-083 reads them), the reason `<ID>: <T-id> (deploy gate) has no citing test; it cannot go live`.
- AC-400.2 Where `--until` stops before every production step, pre-flight shall keep no such reason.
- AC-400.3 While the planned steps hold a step on a production environment and prd.md is format 2, pre-flight
  shall keep, after AC-400.1's reasons, for each §14 body row whose Version cell is `(patch)`, `(minor)` or
  `(major)`, the reason `§14 row <n> (<its Change no.>) has not landed; a production run needs a landed version: run prd change land`,
  `<n>` its position among the body rows, from 1.
Errors: -
Edge cases: a built block's deploy-gate T-ids are not checked here; AC-398.1 refuses a built block → AC-400.1; a verified block of an undeployed component cannot go live, so its deploy-gate T-ids need no citing test here → AC-400.1
Tests: T-400.1 [integration], T-400.2 [integration], T-400.3 [integration], T-400.4 [integration], T-400.5 [integration]  (test-cases/deploy.yaml)
Traces: cli:prd_deploy; FR-083; FR-602

### FR-401 Start a run and its log
Status: verified
Source: prd-toolkit/scripts/prd_deploy.py:186 @51d1cd73
Acceptance (EARS):
- AC-401.1 When pre-flight keeps no reason, the deploy command shall take the run id
  `<UTC time as %Y%m%dT%H%M%SZ>-<until>`, `all` standing for a missing `--until`, create the log
  `<git common dir>/prd-toolkit/deploys/<id>.jsonl`, and print `run: <id>` on stdout, flushed, before any step starts.
- AC-401.2 If a log of that id exists, the deploy command shall add `-2` to the id, then `-3` and on, taking the
  first id with no log.
- AC-401.3 The log's first line shall be the header, a JSON object with `kind` `header`, `run` the id, `head`
  HEAD's full SHA, `prd` the PRD folder relative to the repository root, `runbook` the runbook digest,
  `version` prd.md's frontmatter version, `until` the `--until` value or null, and `started` an ISO 8601 UTC
  time. The runbook digest is the SHA-256 hex digest of, for operations.md and then testing.md of the PRD
  folder, the file name, a NUL byte, the byte length in decimal, a NUL byte and the file's bytes, a missing
  file read as empty.
- AC-401.4 The deploy command shall write each log record as one JSON object on one line ending in `\n`,
  UTF-8, with non-ASCII characters written as themselves.
- AC-401.5 Where prd.md is format 2 and its §14 holds a body row whose Version cell is `(patch)`, `(minor)` or
  `(major)` (a change that has not landed), the header's `version` shall be the Change no. cell of the last such
  row in file order, in place of the frontmatter version.
Errors: -
Edge cases: two runs started in the same second → AC-401.2; before a format-2 change lands its frontmatter
`version:` is still the trunk's, so the run names the change number, and FR-423's and FR-424's checks of the header's
version then expect it in the close's Deployed rows → AC-401.5; a format-2 PRD with no unlanded row names its
frontmatter version → AC-401.5
Tests: T-401.1 [integration], T-401.2 [integration], T-401.3 [integration], T-401.4 [integration], T-401.5 [integration], T-401.6 [integration], T-401.7 [integration]  (test-cases/deploy.yaml)
Traces: cli:prd_deploy

### FR-402 Run an agent step's Run and Check
Status: verified
Source: prd-toolkit/scripts/prdlint/deploy.py:234 @4953a3e4
Acceptance (EARS):
- AC-402.1 When an agent step with a `Run:` command runs, the deploy command shall run the command with
  `bash -c` in its own session, with the repository root as the working directory, stdin empty, and its own
  environment less `TEST_ENV` plus `PRD_ENV` set to the step's environment.
- AC-402.2 If the Run exits other than 0 or times out, the deploy command shall not run the step's Check, and
  the step fails.
- AC-402.3 When the Run exits 0 and the step has a `Check:`, the deploy command shall run the Check as
  AC-402.1 runs a command, and the step shall pass only when the Check exits 0 within its timeout and its
  `prints` or `matches` holds: `prints <text>` holds when a stdout line, stripped, equals `<text>` stripped;
  `matches <pattern>` holds when a stdout line, stripped, matches the whole pattern (Python `re.fullmatch`).
- AC-402.4 If the Check exits 0 within its timeout and `prints <text>` does not hold, the step's record shall hold in `check.stderr` the Check's stderr
  tail followed by the line `no stdout line equals '<text>'`, `<text>` written as it is between the single
  quotes, whatever it holds, as AC-402.5 writes its pattern, and the step fails.
- AC-402.5 If the Check exits 0 within its timeout and `matches <pattern>` does not hold, the step's record shall hold in `check.stderr` the Check's
  stderr tail followed by the line `no stdout line matches '<pattern>'`, and the step fails.
Errors: -
Edge cases: E-134 (the code writes a `prints` text holding `'` or `\` as Python repr) → AC-402.4; shell syntax (`$PRD_ENV`, `&&`) in a Run works since bash runs it → AC-402.1; an agent step with no Check passes on its Run alone → AC-402.3
Tests: T-402.1 [integration], T-402.2 [integration], T-402.3 [integration], T-402.4 [integration], T-402.5 [integration], T-402.6 [integration]  (test-cases/deploy.yaml)
Traces: cli:prd_deploy

### FR-403 Run a tests step level by level
Status: live (since 20.3.0)
Source: prd-toolkit/scripts/prdlint/deploy.py:255 @51d1cd73
Acceptance (EARS):
- AC-403.1 When a step's `Run:` is `tests <levels>`, the deploy command shall run each named level's Harness
  command from testing.md's Levels table, in the order named, as AC-402.1 runs a command but with both
  `PRD_ENV` and `TEST_ENV` set to the step's environment, and log one step record per level it ran, holding the
  `level`, all of them once the last level it runs ends, so a run killed during a level has no step record of
  that step; the step passes when every level exits 0 within its timeout.
- AC-403.2 If a level exits other than 0 or times out, the deploy command shall run no later level of that step,
  and the step fails.
Errors: -
Edge cases: a named level with no Harness command, or `tests` with no level, fails lint's runbook-tests, so pre-flight refuses first → AC-398.1
Tests: T-403.1 [integration], T-403.2 [integration]  (test-cases/deploy.yaml)
Traces: cli:prd_deploy; FR-016

### FR-404 Time out a command and kill its processes
Status: verified
Source: prd-toolkit/scripts/prdlint/deploy.py:194 @51d1cd73
Acceptance (EARS):
- AC-404.1 The deploy command shall give each `Run:`, `Check:` and `Rollback:` command the `--timeout`
  seconds when given, else 600, and each tests level the `--timeout` seconds when given, else the level's
  Timeout cell (FR-016) when it holds one, else 600.
- AC-404.2 If a command runs past its timeout, the deploy command shall kill its whole process group with
  SIGKILL, count the command as failed, and end the record's `stderr` with the line
  `timed out after <t> s (<why>)`, with no newline after it and a newline before it only when the stderr tail
  holds text that does not end in one, `<why>` being `--timeout`, `the <level> level's Timeout` or `the default`.
- AC-404.3 If no `--timeout` is given and a Run has no level Timeout, the deploy command shall kill it after
  600 s with `timed out after 600 s (the default)`.
Errors: -
Edge cases: a process the command started in the same process group dies with it → AC-404.2
Tests: T-404.1 [integration], T-404.2 [integration], T-404.4 [unit]  (test-cases/deploy.yaml)
Traces: cli:prd_deploy; FR-016

### FR-405 End a run at a human step, a failure or the end
Status: live (since 20.3.0)
Source: prd-toolkit/scripts/prdlint/deploy.py:277 @51d1cd73
Acceptance (EARS):
- AC-405.1 When a run reaches a human step not confirmed ahead (FR-408), the deploy command shall, having
  printed `step <n> agent <env>: pass` for each agent step before it, log the human record, print
  `step <n> human <env>: human` and then `prd-deploy: human step=<n> run=<id>`, run nothing more, and exit 3.
- AC-405.2 If an agent step fails, the deploy command shall print `step <n> agent <env>: fail`, then, when the
  step has a `Rollback:`, `` rollback: `<command>` ``, then `prd-deploy: failed step=<n> run=<id>`, run no
  later step and no Rollback, and exit 4.
- AC-405.3 When every planned step passes, the deploy command shall print `prd-deploy: done step=<n> run=<id>`,
  `<n>` the last planned step, and exit 0.
Errors: -
Edge cases: `--until staging` ends done at the last staging step → AC-405.3
Tests: T-405.1 [integration], T-405.2 [integration], T-405.3 [integration]  (test-cases/deploy.yaml)
Traces: cli:prd_deploy

### FR-406 Log each step's start and result
Status: live (since 20.3.0)
Source: prd-toolkit/scripts/prdlint/deploy.py:297 @51d1cd73
Acceptance (EARS):
- AC-406.1 When the deploy command is about to run a command of a step, it shall first append a `start` record with `kind`
  `start`, `step`, `env`, `command` and `at`, plus `check: true` for a Check and `level` for a tests level.
- AC-406.2 When an agent step ends, the deploy command shall append one `step` record with `kind`, `step`,
  `env`, `actor`, `command`, `started`, `exit`, `stdout`, `stderr`, `result` (`pass` or `fail`) and `ended`,
  plus `check` (`command`, `exit`, `stdout`, `stderr`) when the Check ran; a tests level's record holds
  `level` as well.
- AC-406.3 The deploy command shall write in a record's `stdout` and `stderr` the last 4096 bytes of the stream, decoded as UTF-8 with
  undecodable bytes replaced.
- AC-406.4 When a run stops at a human step, its record shall be `kind` `step`, `step`, `env`, `actor`
  `human`, `command` null, `exit` null, `stdout` and `stderr` empty, `started`, `ended` and `result`
  `human`.
Errors: -
Edge cases: if a record cannot be written the deploy command prints `prd_deploy: could not write the log: <error>` on stderr and fails the step (line 309); no case builds one → AC-406.2
Tests: T-406.1 [integration], T-406.2 [integration], T-406.3 [integration], T-406.4 [integration]  (test-cases/deploy.yaml)
Traces: cli:prd_deploy

### FR-407 Record the reply to the human step a run stopped at
Status: live (since 20.3.0)
Source: prd-toolkit/scripts/prdlint/deploy.py:374 @51d1cd73
Acceptance (EARS):
- AC-407.1 When `confirm <prd_dir> --run <id> --step <n> --reply <text>` names the human step the run stopped
  at, the deploy command shall append a record with `kind` `confirm`, `step` `<n>`, `reply` `<text>`
  verbatim and `at`, print `confirmed: step <n> run=<id>` on stdout, run no command, and exit 0.
Errors: -
Edge cases: confirm takes no repository lock and runs while no other command holds the run's log (FR-418) → AC-407.1
Tests: T-407.1 [integration]  (test-cases/deploy.yaml)
Traces: cli:prd_deploy

### FR-408 Confirm the human steps right after the stopped one
Status: live (since 20.3.0)
Source: prd-toolkit/scripts/prdlint/deploy.py:394 @51d1cd73
Acceptance (EARS):
- AC-408.1 When confirm gets `--step` and `--reply` again for each human step that directly follows the stopped
  one, the deploy command shall append one confirm record per pair, in order, each after the first with
  `ahead: true`, and print `confirmed: step <n1>, <n2>, … run=<id>`.
- AC-408.2 When a resumed run reaches a human step confirmed ahead, the deploy command shall log its human
  record with `confirmed_ahead: true`, print `step <n> human <env>: confirmed ahead`, and go on to the next
  step.
Errors: -
Edge cases: -
Tests: T-408.1 [integration], T-408.2 [integration]  (test-cases/deploy.yaml)
Traces: cli:prd_deploy

### FR-409 Refuse a confirm it cannot record
Status: live (since 20.3.0)
Source: prd-toolkit/scripts/prdlint/deploy.py:378 @51d1cd73
Acceptance (EARS):
- AC-409.1 If the first `--step` is not the human step the run stopped at, its reply is blank, or that step
  already has a confirm record, the deploy command shall print on stderr the first that applies of
  `prd_deploy: step <n> is not the human step this run stopped at`, `prd_deploy: the reply is empty` and
  `prd_deploy: step <n> already has a confirm record`, write nothing, and exit 2.
- AC-409.2 If a later pair names a step that does not follow the pair before it, a step that is not a human step,
  or a blank reply, the deploy command shall print the first of
  `prd_deploy: step <n> does not follow step <b>; a confirm covers consecutive steps`,
  `prd_deploy: step <n> is not a human step` and `prd_deploy: the reply for step <n> is empty`, pair by
  pair, write nothing, and exit 2.
- AC-409.3 If a later pair names a step past the run's `--until` or past the runbook's end, the deploy command
  shall print `prd_deploy: step <n> is not a step of this run (past --until or the runbook's end)`, write
  nothing, and exit 2.
- AC-409.4 If confirm gets a different number of `--step` and `--reply`, the deploy command shall print
  `prd_deploy: <s> --step but <r> --reply; give each step its own reply` on stderr and exit 2, before it
  checks the run id or reads the log.
Errors: -
Edge cases: the log is loaded and its PRD checked (FR-417) before AC-409.1 → AC-409.1
Tests: T-409.1 [integration], T-409.2 [integration], T-409.3 [integration], T-409.4 [integration]  (test-cases/deploy.yaml)
Traces: cli:prd_deploy

### FR-410 Resume a run after its confirmed human step
Status: live (since 20.3.0)
Source: prd-toolkit/scripts/prd_deploy.py:157 @51d1cd73
Acceptance (EARS):
- AC-410.1 When `resume <prd_dir> --run <id>` finds the run stopped at a confirmed human step `<n>` and none
  of FR-411's or FR-413's reasons applies, the deploy command shall append a record with `kind` `resume`,
  `step` `<n>` and `at`, print `resume: <id>`, and run the steps after `<n>`, read from the runbook as it is
  now and through the run's `--until`, as FR-402 to FR-406 say, ending as FR-405 says.
- AC-410.2 If the confirmed step is the last planned step, the deploy command shall print `resume: <id>` and
  then `prd-deploy: done step=<n> run=<id>`, run nothing, and exit 0.
Errors: -
Edge cases: -
Tests: T-410.1 [integration], T-410.2 [integration]  (test-cases/deploy.yaml)
Traces: cli:prd_deploy

### FR-411 Refuse to continue a run once the repository moved
Status: verified
Source: prd-toolkit/scripts/prdlint/deploy.py:465 @5060a263
Acceptance (EARS):
- AC-411.1 If HEAD is not the header's `head`, prd.md's version is not the header's `version`, a tracked file
  has an uncommitted change other than the one FR-412 lets through, or the runbook digest (AC-401.3) is not
  the header's `runbook`, `resume` shall keep, in that order, `HEAD moved since the run started`,
  `the PRD version changed since the run started`, `the tracked tree has changes` and
  `the runbook changed since the run started`.
- AC-411.2 When `resume` keeps a reason, the deploy command shall print `refused: <reason>` on stdout for each,
  then `prd-deploy: refused step=<n> run=<id>`, `<n>` the step of the run's last step record (0 with none),
  write no resume record, run nothing, and exit 1.
- AC-411.3 Where prd.md is format 2, the version AC-411.1 compares with the header's `version` shall be the one
  AC-401.5 takes: the Change no. cell of the last §14 body row whose Version cell is `(patch)`, `(minor)` or
  `(major)`, else the frontmatter version.
Errors: -
Edge cases: a runbook edit that git does not report (`--assume-unchanged`) still changes the digest → AC-411.1; a
format-2 run started before its change landed names the change number (AC-401.5), and resumes while that row has
not landed → AC-411.3
Tests: T-411.1 [integration], T-411.2 [integration], T-411.3 [integration]  (test-cases/deploy.yaml)
Traces: cli:prd_deploy

### FR-412 Let a run's own errors.md entries through
Status: verified
Source: prd-toolkit/scripts/prdlint/deploy.py:416 @4953a3e4
Acceptance (EARS):
- AC-412.1 If the only tracked change is to the PRD folder's errors.md, it only adds entries, each open, with
  `Classification: unclassified` and a `Detected:` line that names the run's id and `step <n>`, and every
  other line is as at the header's `head` (the FR-301 placeholder line may go when the ledger had no entry),
  `resume` and `rollback` shall not keep `the tracked tree has changes` for it.
- AC-412.2 If an added entry is classified, or another tracked file changed as well, `resume` and `rollback`
  shall keep `the tracked tree has changes`.
- AC-412.3 The deploy command shall count a `Detected:` line as naming the run, in AC-412.1 and in FR-425, only
  when it holds the run's id whole, with no letter, digit, `.`, `_` or `-` right before or after it, so
  `<id>-2` does not name run `<id>`.
Errors: -
Edge cases: E-137 (the code counts an id that merely holds the run's id, such as `<id>-2`) → AC-412.3
Tests: T-412.1 [integration], T-412.2 [integration], T-412.3 [integration]  (test-cases/deploy.yaml)
Traces: cli:prd_deploy; FR-301

### FR-413 Refuse to resume a run that cannot continue
Status: live (since 20.3.0)
Source: prd-toolkit/scripts/prdlint/deploy.py:575 @51d1cd73
Acceptance (EARS):
- AC-413.1 If the confirm of the human step the run stopped at was followed by a resume record, `resume` shall
  refuse, as AC-411.2 prints, with `step <n>'s confirm was already used`.
- AC-413.2 If a start record has no later step record of the same step and level (rollback starts aside),
  `resume` shall keep `step <n> started and did not finish; check the environment, then start a new run`, `<n>`
  the first such step, and then, when the last step record is an agent step that is not the last planned
  step, `the run did not stop at a human step (last step <n>)`.
- AC-413.3 If the run has no step record, `resume` shall keep `the run has no step records`, after any
  AC-413.2 reason, and print `step=0` in its summary line.
- AC-413.4 If a step record has result `fail`, `resume` shall keep `step <n> failed; a failed run ends (start a new run)`,
  `<n>` the first failed step.
- AC-413.5 If the run stopped at a human step that has no confirm record, `resume` shall keep
  `step <n> has no confirm record`.
- AC-413.6 If the last step record is the last planned step and is no stop at a human step, `resume` shall keep
  `the run is done`.
Errors: -
Edge cases: the reasons follow FR-411's; only one of AC-413.3 to AC-413.6 and AC-413.2's second reason is kept, the first that applies in that order (failed, no records, no confirm, done or not stopped) → AC-413.2; a confirmed step that the runbook now holds as no human step gets `step <n> is not a human step of the runbook` (prd_deploy.py:167), but any runbook change trips the digest of AC-411.1 first, so no case reaches it → AC-411.1
Tests: T-413.1 [integration], T-413.2 [integration], T-413.3 [integration], T-413.4 [integration], T-413.5 [integration], T-413.6 [integration]  (test-cases/deploy.yaml)
Traces: cli:prd_deploy

### FR-414 Run a failed step's Rollback once
Status: live (since 20.3.0)
Source: prd-toolkit/scripts/prdlint/deploy.py:608 @51d1cd73
Acceptance (EARS):
- AC-414.1 When `rollback <prd_dir> --run <id> --step <n>` names the run's failed last step and that step has a
  `Rollback:` in the runbook, the deploy command shall append a start record with `rollback: true` and the
  command, run the Rollback as AC-402.1 runs a command, append a record with `kind` `rollback`, `step`,
  `command`, `exit`, `stdout`, `stderr`, `started` and `ended`, and print `rollback step <n> <env>: pass`
  or `rollback step <n> <env>: fail`.
- AC-414.2 When the Rollback exits 0 within its timeout, the deploy command shall then print
  `prd-deploy: rolled-back step=<n> run=<id>` and exit 0; otherwise `prd-deploy: rollback-failed step=<n> run=<id>`
  and exit 4.
Errors: -
Edge cases: the Rollback's timeout follows AC-404.1 → AC-414.2
Tests: T-414.1 [integration], T-414.2 [integration]  (test-cases/deploy.yaml)
Traces: cli:prd_deploy

### FR-415 Refuse a rollback
Status: live (since 20.3.0)
Source: prd-toolkit/scripts/prdlint/deploy.py:613 @51d1cd73
Acceptance (EARS):
- AC-415.1 If `--step` is not the step of the run's last step record, or that record's result is not `fail`,
  the deploy command shall print `prd_deploy: step <n> is not the failed step of this run` on stderr, write
  nothing, and exit 2.
- AC-415.2 If the repository moved as AC-411.1 says, the deploy command shall print `refused: <reason>` for
  each, then `prd-deploy: refused step=<n> run=<id>`, `<n>` the `--step` value, run nothing, and exit 1.
- AC-415.3 If the step has no `Rollback:` in the runbook, the deploy command shall print
  `prd_deploy: step <n> has no Rollback` on stderr, write nothing, and exit 2.
- AC-415.4 If the step's rollback was already started, the deploy command shall print
  `prd_deploy: step <n>'s rollback was already started` on stderr, write nothing, and exit 2.
Errors: -
Edge cases: `step <n> was already rolled back` (line 630) cannot be reached, since every rollback record follows a rollback start → AC-415.4
Tests: T-415.1 [integration], T-415.2 [integration], T-415.3 [integration], T-415.4 [integration]  (test-cases/deploy.yaml)
Traces: cli:prd_deploy

### FR-416 Turn a step killed before its result into a failed step
Status: live (since 20.3.0)
Source: prd-toolkit/scripts/prdlint/deploy.py:530 @51d1cd73
Acceptance (EARS):
- AC-416.1 When `recover <prd_dir> --run <id> --step <n> --reply <text>` names a step with an unfinished start
  (AC-413.2), the deploy command shall append a record with `kind` `recover`, `step`, `reply` verbatim and
  `at`, then a step record with `kind` `step`, `step`, `env` (the start's), `result` `fail`, `reason`
  `recovered: no result after start`, `started` (the start's `at`) and `ended`, print
  `recovered: step <n> run=<id>` and `prd-deploy: failed step=<n> run=<id>`, and exit 4.
- AC-416.2 If the step already has a step record, the deploy command shall print
  `refused: step <n> already has a result in run <id>`, and with no start at all
  `refused: step <n> has no unfinished start in run <id>`, then `prd-deploy: refused step=<n> run=<id>`,
  write nothing, and exit 1; if the reply is blank it shall print `prd_deploy: the reply is empty` on stderr,
  write nothing, and exit 2, before those checks.
- AC-416.3 When the unfinished start named a level, the step record shall hold that `level`.
Errors: -
Edge cases: recover does not check FR-411's reasons → AC-416.1
Tests: T-416.1 [integration], T-416.2 [integration], T-416.3 [integration]  (test-cases/deploy.yaml)
Traces: cli:prd_deploy

### FR-417 Refuse a run id or log it cannot use
Status: live (since 20.3.0)
Source: prd-toolkit/scripts/prdlint/deploy.py:328 @51d1cd73
Acceptance (EARS):
- AC-417.1 If `--run` is not a letter or digit followed by letters, digits, `.`, `_` or `-`, `resume`,
  `confirm`, `rollback`, `recover` and `check` shall print `prd_deploy: not a run id: '<value>'` (the value
  as Python's `repr` writes it) on stderr and exit 2.
- AC-417.2 If no log exists for the id, those subcommands shall print `prd_deploy: no log for run <id>` on
  stderr and exit 2.
- AC-417.3 If the log cannot be read as JSON lines, they shall print
  `prd_deploy: internal error: CorruptLog: cannot read the log of run <id>: <reason>`, and if its first
  record is not a header `prd_deploy: internal error: CorruptLog: the log of run <id> has no header`, on
  stderr, and exit 2.
- AC-417.4 If the header's `prd` is not the PRD folder given, the reason shall be
  `run <id> is for <recorded>, not <given>`: `resume`, `rollback` and `recover` print `refused: <reason>`
  and their summary line (`step=` the last step record for resume, the `--step` value for rollback and
  recover) and exit 1; `confirm` prints `prd_deploy: <reason>` on stderr and exits 2; `check` prints
  `refused: <reason>` on stdout and exits 1.
- AC-417.5 If the header holds no `prd`, the reason shall be `run <id>'s log names no PRD folder; start a new run`,
  printed as AC-417.4 says.
Errors: -
Edge cases: the refusal of AC-417.4 is the only reason resume keeps → AC-417.4
Tests: T-417.1 [integration], T-417.2 [integration], T-417.3 [integration], T-417.4 [integration], T-417.5 [integration]  (test-cases/deploy.yaml)
Traces: cli:prd_deploy

### FR-418 Allow one deploy command at a time
Status: live (since 20.3.0)
Source: prd-toolkit/scripts/prdlint/deploy.py:483 @51d1cd73
Acceptance (EARS):
- AC-418.1 While another process holds the lock on `<log dir>/.active`, `run`, `resume`, `rollback`, `recover`
  and `record` shall not wait: `run` prints `refused: another prd_deploy command is running in this repository`
  and `prd-deploy: refused step=0 run=none`; `resume`, `rollback` and `recover` print that `refused:` line and
  their summary line (`step=0` for resume, the `--step` value for the others); `record` prints
  `prd_deploy: another prd_deploy command is running in this repository` on stderr; each exits 1 and writes
  nothing.
- AC-418.2 While another process holds the lock on the run's log, `confirm` shall print
  `prd_deploy: another prd_deploy command is working on this run` on stderr and exit 2, and `resume` shall print
  `refused: another prd_deploy command is working on this run` and `prd-deploy: refused step=0 run=<id>`
  and exit 1, each writing nothing.
- AC-418.3 While a run is stopped at a human step, the deploy command shall hold no lock, so another `run` or a
  `confirm` proceeds.
Errors: -
Edge cases: `plan` and `check` take no lock → AC-396.3; the PRD covers macOS and Linux runners only (testing.md, Tools on the runner) → AC-418.1
Tests: T-418.1 [integration], T-418.2 [integration], T-418.3 [integration]  (test-cases/deploy.yaml)
Traces: cli:prd_deploy

### FR-419 Note a close that belongs on another branch
Status: live (since 20.3.0)
Source: prd-toolkit/scripts/prdlint/deploy.py:654 @51d1cd73
Acceptance (EARS):
- AC-419.1 Where operations.md's Environments table has a Branch column (FR-017), when `run` or `resume` ends
  done or failed, and after `check` prints its findings, the deploy command shall print on stderr one line
  `prd_deploy: the close is on <current>, not <branch>; push the close commit to <branch> too` per branch,
  other than the current one, that an environment the run's log has a step or hand record for deploys from,
  each once, in the order the environments were reached.
- AC-419.2 When HEAD is detached, `<current>` shall be `a detached HEAD`; the note shall change neither stdout
  nor the exit code, and a run stopped at a human step prints none.
Errors: -
Edge cases: no Branch column → no note → AC-419.1
Tests: T-419.1 [integration], T-419.2 [integration]  (test-cases/deploy.yaml)
Traces: cli:prd_deploy; FR-017

### FR-420 Record a deploy done by hand
Status: verified
Source: prd-toolkit/scripts/prdlint/deploy.py:715 @5060a263
Acceptance (EARS):
- AC-420.1 When `record <prd_dir> --env <env> --commit <sha> --reply <text>` passes FR-421's checks, the
  deploy command shall run no command, create the log of a run id taken as AC-401.1 and AC-401.2 say with
  `<env>` as the until part, holding a header (`kind` `header`, `by` `hand`, `run`, `head`, `commit` the full
  SHA, `prd`, `runbook` the AC-401.3 digest taken before AC-420.2's row is written, `version` the commit's prd.md
  version, `until` `<env>`, `started`) and a record with `kind` `hand`, `env`, `commit`, `reply` verbatim and `at`,
  `started` and `at` being one ISO 8601 UTC time, print `run=<id>` on stdout, and exit 0.
- AC-420.2 When `record` passes FR-421's checks, the deploy command shall write the row `| <env> | <version> | <first 7 of the SHA> | <YYYY-MM-DD of the id> | <id> |`
  under operations.md's `## Deployed`: in place of `<env>`'s row, dropping any further row of `<env>`; else
  after the table's last line; else, with no section, after the text less its trailing newlines, as an empty
  line, `## Deployed`, an empty line, `| Environment | PRD version | Commit | Date | Run |`,
  `|---|---|---|---|---|` and the row, ending in a newline. It commits nothing and moves no status.
- AC-420.3 Where prd.md at the commit is format 2 and its §14 holds a body row whose Version cell is `(patch)`,
  `(minor)` or `(major)`, the `version` of AC-420.1's header and of AC-420.2's row shall be the Change no. cell of
  the last such row in file order, in place of the commit's frontmatter version.
Errors: -
Edge cases: `<sha>` may be any name git resolves to a commit; the log and row hold the resolved SHA → AC-420.1
Tests: T-420.1 [integration], T-420.2 [integration], T-420.3 [integration]  (test-cases/deploy.yaml)
Traces: cli:prd_deploy

### FR-421 Refuse a by-hand record
Status: live (since 20.3.0)
Source: prd-toolkit/scripts/prdlint/deploy.py:697 @51d1cd73
Acceptance (EARS):
- AC-421.1 If `<env>` is not in both operations.md's and testing.md's Environments tables, `<sha>` names no
  commit, the reply is blank, or prd.md at the commit has no version, the deploy command shall print on stderr
  the first that applies of `prd_deploy: environment <env> is not in both Environments tables`,
  `prd_deploy: commit <sha> is not in the repository`, `prd_deploy: the reply is empty` and
  `prd_deploy: commit <sha> has no <prd folder>/prd.md version`, write nothing, and exit 1.
Errors: -
Edge cases: these checks come before the repository lock of AC-418.1 → AC-421.1
Tests: T-421.1 [integration]  (test-cases/deploy.yaml)
Traces: cli:prd_deploy

### FR-422 Check a close commit's range
Status: live (since 20.3.0)
Source: prd-toolkit/scripts/prdlint/deploy.py:843 @51d1cd73
Acceptance (EARS):
- AC-422.1 If the `--diff` value is not a range or an end names no commit, `check` shall print FR-189's messages
  (AC-189.1, AC-189.2) with `prd_deploy: ` in place of `prd_build_check: ` on stderr, print nothing on
  stdout, and exit 2, before it reads the log.
- AC-422.2 If `<base>` is not the header's `head`, `check` shall print only
  `the range must start at the run's HEAD <first 7 of head>`, and if `<head>` does not descend from `<base>`
  only `the range's head does not descend from the run's HEAD`, on stdout, and exit 1.
- AC-422.3 When the range passes, `check` shall print each finding of FR-423 to FR-426 on stdout, once, in that
  order, and exit 1 when there is one, else print nothing and exit 0; it writes no file.
- AC-422.4 If the PRD folder cannot be loaded as it is at `<base>` or at `<head>`, `check` shall print a line
  starting `prd_deploy: cannot load the PRD at <first 7 of base> and <first 7 of head>: ` on stderr and exit 2.
Errors: -
Edge cases: `<base>..<head>` is the literal text of AC-422.1's first message → AC-422.1
Tests: T-422.1 [integration], T-422.2 [integration], T-422.3 [integration], T-422.4 [integration]  (test-cases/deploy.yaml)
Traces: cli:prd_deploy; FR-189

### FR-423 Check the close's Deployed rows
Status: live (since 20.3.0)
Source: prd-toolkit/scripts/prdlint/deploy.py:880 @51d1cd73
Acceptance (EARS):
- AC-423.1 If a Deployed row at `<head>` that is not at `<base>` names an environment the run did not finish,
  `check` shall report `Deployed <env>: the run did not finish <env>`. A run finishes an environment when the
  log holds a `pass` for its last runbook step (for a human last step, a confirm followed by a resume record or
  a confirm-ahead, with no failed step after it), a `pass` for every level of each tests step on it, and no
  unfinished start on it; a by-hand record finishes its one environment.
- AC-423.2 When such a row names an environment the run finished, `check` shall report, in this order, each that applies:
  `Deployed <env>: version <v>, the run deployed <version>` (not the header's version),
  `Deployed <env>: commit <c> is not the run's HEAD` (shorter than 7 characters or not a prefix of the head),
  `Deployed <env>: run <r> is not <id>`, and `Deployed <env>: date <d> is not YYYY-MM-DD`.
- AC-423.3 If such a row's date is `YYYY-MM-DD` but not the date the run id starts with, `check` shall report
  `Deployed <env>: date <d> is not the run's date <YYYY-MM-DD>`.
- AC-423.4 When the AC-423.1 to AC-423.3 findings are made, `check` shall then report `Deployed: <env> finished in this run but has no row for it` for each
  finished environment with no new row, and `Deployed <env>: more than one row` for each environment with
  more than one row at `<head>`.
- AC-423.5 When the AC-423.4 findings are made, `check` shall then report `Deployed <env>: a row may be replaced, not removed` for each row at
  `<base>` whose environment has no row at `<head>`.
Errors: -
Edge cases: for a by-hand record the commit finding reads `is not the recorded commit <first 7>` (line 869), no case builds one → AC-423.2; an unchanged row is not checked → AC-423.1
Tests: T-423.1 [integration], T-423.2 [integration], T-423.3 [integration], T-423.4 [integration], T-423.5 [integration]  (test-cases/deploy.yaml)
Traces: cli:prd_deploy

### FR-424 Check the close's status moves
Status: approved
Source: prd-toolkit/scripts/prdlint/deploy.py:907 @51d1cd73
Acceptance (EARS):
- AC-424.1 When the run finished a production environment and each block of no undeployed component moved from
  `verified` to `live (since <version>)`, `<version>` the header's, `check` shall report nothing for the moves.
- AC-424.2 If the run finished a production environment, `check` shall report
  `<ID>: still verified after a production finish` for each block still verified at `<head>` that is of no undeployed
  component.
- AC-424.3 If a block's status or since changed, the run finished no production environment and the log is not a
  by-hand record, `check` shall report `<ID>: <status> after a run that did not finish production`.
- AC-424.4 If a block's move after a production finish is other than verified to live, `check` shall report
  `<ID>: <old> to <new>; only verified to live may change`.
- AC-424.5 If a block moved to live with a since other than the header's version, `check` shall report
  `<ID>: since <s>, the run deployed <version>`.
- AC-424.6 If a §11 index row or its block moved and the row's Status and Since disagree with the block's,
  `check` shall report `<ID>: the §11 index says <status> since <since>, the block says <status> since <since>`.
- AC-424.7 If the log is a by-hand record and a block's status or since changed, `check` shall report
  `<ID>: a by-hand record moves no status`, in place of AC-424.3's line.
- AC-424.8 If the run finished a production environment and the status or since of a block of an undeployed component
  changed, `check` shall report `<ID>: a component of stack <stack> is not deployed; its status may not change`,
  `<stack>` the main stack of the block's area, in place of AC-424.4's and AC-424.5's lines. `check` shall read which
  areas are undeployed components, and their main stacks, from the PRD at the run's HEAD, `<base>`.
Errors: -
Edge cases: a changed §11 row with no block gets `<ID>: the §11 index row changed but the PRD has no block <ID>` (line 929), no case builds one → AC-424.6; a changed block of an undeployed component gets AC-424.3's line after a run that finished no production environment, AC-424.7's in a by-hand record, and AC-424.6's besides when its index row disagrees → AC-424.8; a component whose main stack is the project's moves to live like any block → AC-424.2; a close that edits a stack file or a `Target:` line is reported as any other change is (FR-426), and changes none of this → AC-424.8
Tests: T-424.1 [integration], T-424.2 [integration], T-424.3 [integration], T-424.4 [integration], T-424.5 [integration], T-424.6 [integration], T-424.7 [integration], T-424.8 [integration], T-424.9 [integration], T-424.10 [integration], T-424.11 [integration], T-424.12 [integration]  (test-cases/deploy.yaml)
Traces: cli:prd_deploy; FR-602

### FR-425 Check the close's errors.md entries
Status: verified
Source: prd-toolkit/scripts/prdlint/deploy.py:940 @4953a3e4
Acceptance (EARS):
- AC-425.1 If the run failed at step `<n>` (its first failed step record) and errors.md at `<head>` adds no
  entry, `check` shall report `errors.md: the run failed at step <n> but no open unclassified entry was added`.
- AC-425.2 If a step started and has no result, and no step failed, `check` shall count the run as failed at
  that step.
- AC-425.3 When a failed run adds one entry that is open, unclassified and whose `Detected:` line names the
  run's id and `step <n>`, `check` shall report nothing for errors.md, and shall not count its lines, nor the
  FR-301 placeholder line when the ledger had no entry, as FR-426 changes.
- AC-425.4 If a failed run adds one entry that is not open and unclassified, or does not name the run, `check`
  shall report `<prd folder>/errors.md:<line>: the entry must be open, unclassified, and name run <id> and failed step <n> in Detected:`,
  `<line>` the entry's heading line.
- AC-425.5 If a failed run adds one open, unclassified entry that names the run and another step, `check` shall
  report `errors.md: the run failed at step <n> but no open unclassified entry names run <id> and that step in Detected:`.
- AC-425.6 When the run did not fail, each added entry that is open, unclassified and names the run and a step
  shall ride the close with no finding.
Errors: -
Edge cases: E-137 (the code counts an id that merely holds the run's id, against AC-412.3) → AC-425.3, AC-425.4; a failed run adding more than one entry needs one naming the failed step, else the AC-425.5 finding (line 961) → AC-425.5
Tests: T-425.1 [integration], T-425.2 [integration], T-425.3 [integration], T-425.4 [integration], T-425.5 [integration], T-425.6 [integration], T-425.7 [integration]  (test-cases/deploy.yaml)
Traces: cli:prd_deploy; FR-301

### FR-426 Refuse every other change in a close
Status: live (since 20.3.0)
Source: prd-toolkit/scripts/prdlint/deploy.py:965 @51d1cd73
Acceptance (EARS):
- AC-426.1 When the range passes, `check` shall, for each path `git diff --no-renames` names between `<base>`
  and `<head>`, compare the two texts' non-blank lines and report `<path>:<line>: only Deployed rows and Status: lines may change`,
  `<path>` from the repository root and `<line>` the first `<head>` line of each differing stretch, after
  setting aside, in the PRD folder: operations.md's Deployed data rows; each block's `Status:` line in
  nfr.md and `features/*.md`; the Status and Since cells of prd.md's §11 rows; and the errors.md lines
  AC-425.3 and AC-425.6 accept.
- AC-426.2 Where `<base>` has no Deployed section, `check` shall also set aside a new one that holds exactly its
  heading, the header row `| Environment | PRD version | Commit | Date | Run |`, a separator row and data
  rows; one holding any other line is compared whole.
Errors: -
Edge cases: a stretch of deleted lines reports the next `<head>` line → AC-426.1
Tests: T-426.1 [integration], T-426.2 [integration]  (test-cases/deploy.yaml)
Traces: cli:prd_deploy

### FR-427 Refuse a drift call it cannot make
Status: live (since 20.3.0)
Source: prd-toolkit/scripts/prd_drift.py:26 @51d1cd73
Acceptance (EARS):
- AC-427.1 If the drift command's arguments do not parse (no `<prd_dir>`, an unknown option, `--env` without
  a value), it shall print its usage and an `error:` line starting `prd_drift.py` on stderr and exit 2; with
  `-h` or `--help` it shall print the help, starting `usage: prd_drift.py`, on stdout and exit 0.
- AC-427.2 If `<prd_dir>` holds no `prd.md`, or prd.md still holds the section 8 adoption map, the drift
  command shall print `prd_drift: ` and the message AC-395.1 or AC-395.2 gives on stderr and exit 2.
- AC-427.3 If `--env <env>` names an environment no Drift row has, the drift command shall print
  `prd_drift: no Drift rows for '<env>'; environments with rows: <envs>` on stderr, `<envs>` sorted and
  joined by `, ` (`none` when there is no row), run nothing, and exit 2.
Errors: -
Edge cases: -
Tests: T-427.1 [integration], T-427.2 [integration], T-427.3 [integration]  (test-cases/deploy.yaml)
Traces: cli:prd_drift; FR-005

### FR-428 Run each Drift row and print its findings
Status: live (since 20.3.0)
Source: prd-toolkit/scripts/prdlint/drift.py:52 @51d1cd73
Acceptance (EARS):
- AC-428.1 When the drift command runs, it shall take operations.md's `## Drift` rows in table order, only
  `--env`'s when given, and run each row's backticked Introspection command with `bash -c` at the repository
  root, stdin empty, its environment less `TEST_ENV` plus `PRD_ENV` set to the row's environment.
- AC-428.2 If no row has a tool error, the drift command shall print each finding on stdout as
  `operations.md:<line>: <rule>: <message>`, `<line>` the row's line, and exit 1 when there is one, else print
  nothing and exit 0.
- AC-428.3 If any row has a tool error (FR-431), the drift command shall print the findings and then the tool
  errors on stderr, nothing on stdout, and exit 2.
Errors: -
Edge cases: no Drift table → nothing runs, exit 0 → AC-428.2
Tests: T-428.1 [integration], T-428.2 [integration], T-428.3 [integration]  (test-cases/deploy.yaml)
Traces: cli:prd_drift

### FR-429 Compare an environment's version with its Deployed row
Status: verified
Source: prd-toolkit/scripts/prdlint/drift.py:80 @4c0cbd47
Acceptance (EARS):
- AC-429.1 When a `version` row's command exits 0 and prints text, the drift command shall compare the text,
  stripped, with the PRD version of the environment's Deployed row, and report `drift-version`
  `<env> runs <text>; Deployed says <version>` when they differ, and nothing when they are equal.
- AC-429.2 If the environment has no Deployed row, the drift command shall report `drift-version`
  `<env> has no Deployed row`.
- AC-429.3 When the environment's Deployed row names a change number (`CH-` and digits) as its PRD version, the
  drift command shall compare the text with that change number as AC-429.1 says, never with a version §14 gives
  the change.
Errors: -
Edge cases: -
Tests: T-429.1 [integration], T-429.2 [integration], T-429.3 [integration], T-429.4 [integration]  (test-cases/deploy.yaml)
Traces: cli:prd_drift

### FR-430 Compare an environment's settings with contracts/config.yaml
Status: live (since 20.3.0)
Source: prd-toolkit/scripts/prdlint/drift.py:26 @51d1cd73
Acceptance (EARS):
- AC-430.1 When a `config` row's command prints a JSON object, the drift command shall take each setting under
  config.yaml's `settings`, in order, wanting its `environments` value for the row's environment, else its
  `default`, skipping a setting with neither, and report `drift-config`
  `<env> is missing <name>; config.yaml says <want>` for a name the object lacks and
  `<env> <name> is <actual>; config.yaml says <want>` for a value that differs, values written as JSON; then
  `<env> has <name>, which config.yaml does not define` for each other key of the object, in its order.
- AC-430.2 The drift command shall count a JSON boolean and a number as different, so `true` is not `1`.
Errors: -
Edge cases: -
Tests: T-430.1 [integration], T-430.2 [integration]  (test-cases/deploy.yaml)
Traces: cli:prd_drift

### FR-431 Report a Drift row it cannot check as a tool error
Status: verified
Source: prd-toolkit/scripts/prdlint/drift.py:60 @51d1cd73
Acceptance (EARS):
- AC-431.1 If a row cannot be checked, the drift command shall keep the tool error
  `operations.md:<line>: drift <env> <check>: <reason>` and run nothing more for the row, `<reason>` being the
  first that applies of: `not supported (checks are version and config)` (a Check other than `version` and
  `config`, `schema` included, naming no release), `contracts/config.yaml does not exist` (a `config` row
  with no such file), `contracts/config.yaml is not a mapping` (a `config` row whose file is empty, not YAML
  or not a mapping),
  `has no command` (no backticked command), `the command exited <code>`, and, for `version`,
  `the command printed nothing`.
- AC-431.2 If a `config` row's command prints anything other than a JSON object, the drift command shall keep
  `operations.md:<line>: drift <env> config: the output is not a JSON object`.
- AC-431.3 If a row's command runs past 120 s, the drift command shall kill its process group and keep
  `operations.md:<line>: drift <env> <check>: timed out after 120 s`.
Errors: -
Edge cases: E-133 (the code gives a `schema` row the reason `not supported (schema drift arrives in prd-toolkit 0.6)`) → AC-431.1; E-136 (the code says `does not exist` of a config.yaml that is empty, not YAML or not a mapping) → AC-431.1
Tests: T-431.1 [integration], T-431.2 [integration], T-431.4 [integration], T-431.5 [integration], T-431.6 [unit], T-431.7 [unit]  (test-cases/deploy.yaml)
Traces: cli:prd_drift
