<!-- Format: references/prd-format.md, "Requirement blocks". -->

# errors

`prd error` writes and checks a PRD's `errors.md` ledger. `new` records an entry, `list` prints the entries, `propose` and `confirm` set an entry's class, `resolve` closes it, and `check` reads every change to the ledger in a range of commits. Every write passes a lint guard, which refuses a write that adds a lint finding in `errors.md`. The area's files are `prd-toolkit/scripts/prd_error.py` (the command) and `prd-toolkit/scripts/prdlint/errors.py` (its ledger writes and the check). Other areas already state the following parts of these files, and the blocks below name them where they rely on them: the subcommands `reopen` and `replay`, the flags `--url`, `--explanation`, `--red-run`, `--ci-run`, `--trace` and `--test-correction`, the class `not a defect`, the four Resolution lines `resolve` writes for a T-id, a run, not a defect and a CI run, and `check`'s reading of a red run, a CI run, a trace fix, a test correction and a line that is none of the six forms (error-reopen, error-replay, card-context).

Words used below.

- The **error command** is `prd-toolkit/scripts/prd_error.py`, run on a PRD folder. `errors.md` is that folder's file.
- To **collapse** a text, turn each run of white space in it, line breaks included, into one space, then remove the white space around it. A collapsed text **opens a code fence** when it starts with three backticks or three tildes. An Evidence line opens one when, after any white space at its start, it starts with three backticks or three tildes.
- **Today** is the date the command runs, as `YYYY-MM-DD` in the local time zone.
- An **entry**, its **state** (`unclassified`, `proposed`, `confirmed` or `resolved`), whether it is **open**, and its **Classification** (the text after its last `Classification:` line) are as the loader reads them (format reference, "errors.md"). An entry's **title** is the text of its heading after the ID, with the white space around it removed.
- The **field order** is `Detected`, `Classification`, `Reopened`, `Confirmed`, `Touches`, `Evidence`, `Explanation`, `Diagnosis`, `Resolution`, `Recurrence of`. A line **holds the field** `Name` when it starts at column 0 with that name and a colon. An `Evidence` field's lines are its own line and the lines directly after it that start with two spaces.
- To **set** the field `Name` of an entry to a value means one of two things. When one of the entry's lines holds that field, the first such line (for `Evidence`, with the lines that follow it) is replaced with the line `Name: value`. Otherwise that line is inserted directly after the last line, in file order, of the entry's fields that come before `Name` in the field order, or directly after the entry's heading when no field does. Every other line of `errors.md` stays as it was.
- The **summary line** of an entry is its ID, a space and its state, followed by a space and its Classification when that is neither empty nor the state: `E-001 proposed code bug`, `E-002 unclassified` (AC-064.2).
- A **refusal** prints each of its reasons on stderr as its own line, `refused: ` followed by the reason. It prints nothing on stdout, leaves `errors.md` byte for byte as it was, and exits 1. A **usage error** prints one stderr line, `prd_error: ` followed by its message. It prints nothing on stdout, leaves `errors.md` byte for byte as it was, and exits 2.
- A **defined ID** is the ID of a requirement block of the PRD.
- The **range** of `check <base>..<head>` is the commits that `git rev-list <base>..<head>` lists. **errors.md at** a commit is the PRD folder's `errors.md` in that commit's tree. A tree that holds no such file reads as a ledger with no entry. A path is **outside the PRD folder** when, read from the repository root, it neither equals the PRD folder's path nor starts with that path and `/`.
- An entry's **checked lines** at a commit are four things, as errors.md at that commit holds them: the text after its `Detected:`, its Classification, the text after its `Confirmed:` (or that it has no such line) and its `Reopened:` lines, in order. They are what AC-349.3, AC-349.4 and FR-252 compare. An entry that errors.md at a commit does not hold has no checked lines there, and they equal none. A **merge base** of two commits is a commit that `git merge-base --all` prints for them.
- A **test root**, a file that **cites** a T-id, and a line that **tags** a T-id known-failing on an E-id are as error-replay defines them (features/error-replay.md, Words used below).

## Requirements

### FR-343 Record a new entry
Status: verified
Source: prd-toolkit/scripts/prdlint/errors.py:98 @f9cd8dcc
  prd-toolkit/scripts/prd_error.py:92 @b0283aee
Flow: 1. read the flags → 2. check the Touches, the title, the source, the URL and the Evidence → 3. number the
      entry one above the highest → 4. write it after the ledger's text, in place of the template's placeholder
      line, or as a new file → 5. print its ID
Acceptance (EARS):
- AC-343.1 When `prd_error.py new <prd_dir> --title <title> --source <source>` is run, the error command shall
  write a new entry whose ID is the one AC-343.9 gives. The entry's lines, in this order, shall be:
  `### <E-id> <title>`, `Detected: <today>, <source>`, `Classification: unclassified`, `Touches: <items>` when
  `--touches` gives any (AC-343.3), `URL: <address>` when `--url` is given (AC-064.1), the Evidence lines when
  `--evidence-file` gives any (AC-343.4), `Diagnosis: -`, `Resolution: -` and `Recurrence of: -`, where
  `<title>` and `<source>` are collapsed. The command shall place the entry as AC-343.2 says, print its ID as the
  one stdout line, and exit 0.
- AC-343.2 When the error command writes a new entry, it shall place it as follows. When `errors.md` holds no
  entry and holds the placeholder line of the template errors.md (FR-301), the entry goes in place of that line.
  Otherwise, when `errors.md` holds text other than white space, the entry goes after that text with the
  newlines at its end removed, with one empty line between them and a newline after the entry's last line.
  Otherwise (`errors.md` is missing or holds only white space), the whole file becomes `# Error ledger`, an
  empty line, then the entry, ending in a newline. Every other line of `errors.md` shall stay as it was.
- AC-343.3 Where `--touches <list>` is given, the error command shall split the list on commas, remove the
  white space around each item, drop the empty items, and write the rest joined by `, `. `--touches -` writes
  `Touches: -`.
- AC-343.4 Where `--evidence-file <file>` is given, the error command shall read the file as UTF-8, remove the
  white space at the end of each line, and drop the empty lines at the file's start and at its end. It shall
  write the first line left as `Evidence: <line>` and each later line on its own line after two spaces. A file
  that holds only white space gives no `Evidence:` line.
- AC-343.5 If the `--touches` value mixes the item `-` with other items, the error command shall refuse with
  the reason `Touches: - cannot be combined with IDs`. It reads that value from the word after `--touches`
  even when the word starts with `-`, as in `--touches -,FR-001`. Otherwise it shall refuse, in one refusal and
  in this order, with each of these reasons that holds:
  `Touches: <items> is not defined in the PRD` for one item, or `Touches: <items> are not defined in the PRD`
  for several, when items other than `-` are not defined IDs (those items in the given order, joined by `, `);
  `Evidence: is <n> lines; at most 20` when the Evidence AC-343.4 reads holds `<n>` lines and `<n>` is more
  than 20; and `Evidence: line <n> would open a code fence; drop it or put text before it` for each Evidence
  line `<n>` that opens a code fence.
- AC-343.6 If the title or the source, collapsed, is empty, the error command shall make the usage error
  `prd_error: a title and a source are required`. If the title, collapsed, opens a code fence, it shall refuse
  with the reason `--title would open a code fence; drop it or put text before it`.
- AC-343.7 The error command shall make the checks of `new` in this order and stop at the first that fails:
  the Evidence file's read (AC-343.8), `-` mixed with IDs (AC-343.5), an empty title or source (AC-343.6),
  the title's code fence (AC-343.6), the URL (AC-064.4), and last the undefined IDs and the Evidence together
  (AC-343.5).
- AC-343.8 If the `--evidence-file` file cannot be read as UTF-8 text (it is missing, is a folder, cannot be
  opened or is not UTF-8), the error command shall make the usage error
  `prd_error: --evidence-file <file>: cannot be read`, `<file>` being the value given, before any other check
  of `new`.
- AC-343.9 The error command shall give a new entry, on a format-1 PRD, the ID `E-` and the number one above the
  highest entry number in `errors.md` (1 when it holds no entry), written with at least three digits; and, on a
  format-2 PRD, the ID that `prd change ids claim <prd_dir> E` claims (FR-509), with no title or other note,
  claimed only once every check of AC-343.7 has passed.
- AC-343.10 If the claim of AC-343.9 refuses, the error command shall refuse with the claim's reason, write nothing
  to `errors.md` and exit 1.
Errors: -
Edge cases: on a format-1 PRD the new ID counts from the highest number, not from the number of entries, so a
ledger that holds E-001 and E-003 gets E-004 → AC-343.9; on a format-2 PRD it comes from the ID ledger, so it may
skip a number another branch claimed, and the entry's title stays in errors.md, out of the ID ledger → AC-343.9; a refused claim leaves errors.md as it was → AC-343.10; a heading inside a code fence is no entry → AC-343.1; the source is
never checked for a code fence, because it never starts a line → AC-343.6; empty lines at the Evidence file's
start are dropped, so `new` counts the lines the error-entries rule counts (E-123) → AC-343.4; an Evidence file
that cannot be read is a usage error, not an internal error (E-124) → AC-343.8; one placeholder line is the only
case supported, and a ledger that holds the template's placeholder line more than once is outside what `new`
promises → AC-343.2; the write passes the lint guard → FR-348
Tests: T-343.1 [integration], T-343.2 [integration], T-343.3 [integration], T-343.4 [integration], T-343.5 [integration], T-343.6 [integration], T-343.7 [integration], T-343.8 [integration], T-343.9 [integration], T-343.10 [integration], T-343.11 [integration], T-343.12 [integration], T-343.13 [integration], T-343.14 [integration], T-343.15 [integration], T-343.16 [integration]  (test-cases/errors.yaml)
Traces: cli:prd_error; FR-064; FR-301; FR-348; FR-509; E-123; E-124

### FR-344 List the entries
Status: live (since 20.1.0)
Source: prd-toolkit/scripts/prdlint/errors.py:298 @51d1cd73
Acceptance (EARS):
- AC-344.1 When `prd_error.py list <prd_dir>` is run, the error command shall print one stdout line per entry
  of `errors.md`, in file order, and exit 0. Each line is the entry's summary line, a space, the `UJ-`, `FR-`
  and `NFR-` IDs on its `Touches:` lines joined by `, ` (or `-` when there are none), a space and its title,
  with the white space at the line's end removed.
- AC-344.2 Where `--open` is given, the error command shall print the lines of the open entries only.
- AC-344.3 If `errors.md` holds no entry or does not exist, the error command shall print nothing on stdout or
  stderr and exit 0.
Errors: -
Edge cases: `Touches: -` names no ID, so it prints `-` → AC-344.1; a resolved entry prints `resolved` and its
class → AC-344.1; `list` passes no lint guard, because it writes nothing → AC-344.1
Tests: T-344.1 [integration], T-344.2 [integration], T-344.3 [integration], T-344.4 [integration]  (test-cases/errors.yaml)
Traces: cli:prd_error; FR-063

### FR-345 Propose a class
Status: live (since 20.1.0)
Source: prd-toolkit/scripts/prdlint/errors.py:161 @51d1cd73
  prd-toolkit/scripts/prdlint/errors.py:56 @51d1cd73
Flow: 1. read the flags → 2. check the class, the diagnosis and the entry → 3. set the Classification, the
      Touches, the Diagnosis and the Recurrence of → 4. print the summary line
Acceptance (EARS):
- AC-345.1 When `prd_error.py propose <prd_dir> <E-id> --class <class> --diagnosis <d>` is run on an entry
  whose state is `unclassified` or `proposed`, with a class that is one of `code bug`, `spec gap`,
  `invalid requirement`, `environment`, `standard` and `not a defect`, the error command shall set the entry's
  `Classification` to `<class>`, then its `Touches` (AC-345.2), then its `Diagnosis` to `<d>` collapsed, then
  its `Recurrence of` (AC-345.3). It shall print the entry's summary line, `<E-id> proposed <class>`, and exit 0.
- AC-345.2 Where `--touches <list>` gives one or more items, read as AC-343.3 reads them, the error command
  shall set the entry's `Touches` to them. Without `--touches`, or with a list that gives no item, it shall
  leave the entry's `Touches:` lines as they were.
- AC-345.3 Where `--recurrence <E-id2>` names an entry of `errors.md`, the error command shall set the entry's
  `Recurrence of` to `<E-id2>`.
- AC-345.4 If the class is none of the six classes of AC-345.1 and is not `unclassified` (AC-253.4), the error
  command shall make the usage error
  `prd_error: class must be one of code bug, spec gap, invalid requirement, environment, standard, not a defect; got '<class>'`
  (for a class that holds no `'`).
- AC-345.5 If the diagnosis, collapsed, is empty, the error command shall make the usage error
  `prd_error: a diagnosis is required`. If it opens a code fence, the command shall refuse with the reason
  `--diagnosis would open a code fence; drop it or put text before it`.
- AC-345.6 If `<E-id>` names no entry, the error command shall refuse with the reason `<E-id> is not an entry`.
  If the entry is `confirmed`, the reason is `<E-id> is confirmed; its class is settled`. If the entry is
  resolved, the reason is `<E-id> is resolved`.
- AC-345.7 If `--recurrence` names no entry, the error command shall refuse with the reason
  `Recurrence of: <value> is not an entry`. If `--touches` mixes `-` with IDs, or names items that are not
  defined IDs, it shall refuse with AC-343.5's reason for that.
- AC-345.8 The error command shall make the checks of `propose` in this order and stop at the first that
  fails: `-` mixed with IDs, the class (AC-345.4), an empty diagnosis, the diagnosis's code fence, the
  explanation (AC-253.3), the entry and its state (AC-345.6), the recurrence, and last the undefined IDs.
Errors: -
Edge cases: `--touches -` sets `Touches: -` → AC-345.2; on an entry with no `Touches:` line, the line goes
after its `Classification:` (or its `Confirmed:` or `Reopened:`) line, and so before a `URL:` line, because
`URL` is not in the field order → AC-345.2; an entry may name itself in `--recurrence` → AC-345.3; the
explanation, the class `unclassified` and the class `not a defect` are FR-253's → AC-345.1; the write passes
the lint guard → FR-348
Tests: T-345.1 [integration], T-345.2 [integration], T-345.3 [integration], T-345.4 [integration], T-345.5 [integration], T-345.6 [integration], T-345.7 [integration], T-345.8 [integration]  (test-cases/errors.yaml)
Traces: cli:prd_error; FR-251; FR-253; FR-348

### FR-346 Confirm a class
Status: live (since 20.1.0)
Source: prd-toolkit/scripts/prdlint/errors.py:208 @51d1cd73
Acceptance (EARS):
- AC-346.1 When `prd_error.py confirm <prd_dir> <E-id> --reply <r>` is run on a `proposed` entry that holds no
  line starting with `Confirmed:` or `Reopened:`, the error command shall set the entry's `Confirmed` to
  `<today>, "<r>"`, `<r>` being the reply collapsed. It shall print the entry's summary line,
  `<E-id> confirmed <class>`, and exit 0.
- AC-346.2 Where `--class <class>` gives one of the six classes of AC-345.1, the error command shall set the
  entry's `Classification` to `<class>` before it writes the `Confirmed:` line, and print the summary line with
  that class. A `--class` that is not one of the six, `unclassified` included, gets AC-345.4's usage error.
- AC-346.3 If the reply, collapsed, is empty, the error command shall make the usage error
  `prd_error: the reply is empty`. If it opens a code fence, the command shall refuse with the reason
  `--reply would open a code fence; drop it or put text before it`.
- AC-346.4 If `<E-id>` names no entry, the error command shall refuse with the reason `<E-id> is not an entry`.
  If the entry is resolved, the reason is `<E-id> is resolved`. If it is `unclassified`, the reason is
  `<E-id> is unclassified; propose a class first`. If it is `confirmed`, the reason is
  `<E-id> is already confirmed`.
- AC-346.5 The error command shall make the checks of `confirm` in this order and stop at the first that
  fails: an empty reply, the reply's code fence, the class, and last the entry and its state.
Errors: -
Edge cases: the reply is written as given, double quotes included → AC-346.1; a confirm after a reopen is
AC-251.6's → AC-346.1; the inbox runs this command for a Confirm or a Correct answer (FR-071, FR-254) →
AC-346.1, AC-346.2; the write passes the lint guard, and the prose rules blank a `Confirmed:` line (FR-026) →
FR-348
Tests: T-346.1 [integration], T-346.2 [integration], T-346.3 [integration], T-346.4 [integration], T-346.5 [integration], T-346.6 [integration]  (test-cases/errors.yaml)
Traces: cli:prd_error; FR-251; FR-253; FR-254; FR-348

### FR-347 Resolve with a T-id, a run or not a defect: the flags and the refusals
Status: approved
Source: prd-toolkit/scripts/prdlint/errors.py:237 @dc7be744
  prd-toolkit/scripts/prd_error.py:82 @0eabcb27
Acceptance (EARS):
- AC-347.1 When `prd_error.py resolve <prd_dir> <E-id> --run <run id> --version <X.Y.Z>` is run with no `--t`
  on a `confirmed` entry, the error command shall set the entry's `Resolution` to
  `-, PRD <X.Y.Z>, run <run id>`. It shall print `<E-id> resolved <class>`, `<class>` being the entry's
  Classification, make no run, and exit 0, alongside the forms AC-081.4 writes.
- AC-347.2 If `--not-a-defect <why>` is given with `--t`, `--commit`, `--run` or `--version`, the error command
  shall make the usage error `prd_error: --not-a-defect stands alone`. If `<why>`, collapsed, is empty, it
  shall make the usage error `prd_error: say why it is not a defect`. If `<why>`, collapsed, opens a code
  fence, it shall refuse with the reason `--not-a-defect would open a code fence; drop it or put text before it`.
- AC-347.3 If `resolve` is given none of `--not-a-defect`, `--red-run`, `--level`, `--ci-run`, `--trace` and
  `--test-correction`,
  the error command shall make the first of these usage errors that applies, before it looks up the T-id's
  test case:
  `prd_error: version must be X.Y.Z; got '<value>'` when `--version` is absent (`<value>` empty) or is not
  three whole numbers joined by `.`;
  with `--run`, `prd_error: not a T-id: '<t>'` when `--t` is given and is not `T-`, three digits, `.` and
  digits;
  `prd_error: --run takes a run id and no commit` when `--run` is given with `--commit`;
  `prd_error: --run takes one run id with no white space and no comma; got '<value>'` when `--run` is given
  without `--commit` and its value holds white space or a comma;
  without `--run`, `prd_error: a fix needs a T-id, its level and a commit` when `--t` or `--commit` is
  missing;
  and `prd_error: commit must be 7 to 40 lowercase hex digits; got '<value>'` when the commit is any other text.
- AC-347.4 If `--t <T-id>` is given without `--run` and `--not-a-defect`, and `--version`, `--commit` and the
  form of `<T-id>` are well formed (AC-347.3), the error command shall refuse with the reason
  `<T-id> has no test case` when no test case of the PRD has that ID, and with `<T-id> has no level in its test case`
  when its test case has no `level:`.
- AC-347.5 If the flags pass AC-347.2 to AC-347.4, the error command shall refuse with the reason
  `<E-id> is not an entry` when `<E-id>` names no entry, `<E-id> is already resolved` when the entry is
  resolved, and `<E-id> is not confirmed` when its state is `unclassified` or `proposed`.
- AC-347.6 If the flags pass AC-347.2 to AC-347.4, the entry passes AC-347.5, and `--run <run id>` names a run
  whose deploy log in the folder AC-081.3 gives is a by-hand record (the log's header has `by` `hand`,
  AC-420.1), the error command shall refuse with the reason
  `run <run id> is a by-hand record, which resolves no entry`.
Errors: -
Edge cases: `--run` takes any run id with no white space and no comma, and only `check` asks whether it has a
deploy log; `resolve` reads a run's log only to refuse a by-hand record, so a run with no log, or a log whose
header it cannot read, is not refused (E-213) → AC-347.1, AC-347.6, AC-081.3; a usage error comes before any look at the entry, so `resolve` on an ID that
names no entry, with no `--version`, gets the usage error → AC-347.3; which of these checks runs first when
`--t` names a T-id with no test case, or a malformed one, is AC-347.3's usage errors first, then AC-347.4 (E-122)
→ AC-347.3, AC-347.4; a malformed run id is named as such (E-125) → AC-347.3; the flags of `--red-run`, `--ci-run`,
`--trace` and `--test-correction` are AC-080.2, AC-081.7, AC-322.2 and AC-508.2's; the write passes the lint guard → FR-348
Tests: T-347.1 [integration], T-347.2 [integration], T-347.3 [integration], T-347.4 [integration], T-347.5 [integration], T-347.6 [integration], T-347.7 [integration], T-347.8 [integration]  (test-cases/errors.yaml)
Traces: cli:prd_error; FR-080; FR-081; FR-322; FR-348; FR-420; FR-508; E-122; E-125; E-213

### FR-348 A ledger write never adds a lint finding to errors.md
Status: live (since 20.1.0)
Source: prd-toolkit/scripts/prd_error.py:136 @51d1cd73
Flow: 1. lint the PRD and keep the findings located in errors.md → 2. make the write → 3. lint again → 4. a
      finding that was not there before: put errors.md back and refuse
Acceptance (EARS):
- AC-348.1 When `new`, `propose`, `confirm`, `reopen`, `resolve` or `url` writes `errors.md` and the lint rules
  then report in `errors.md` a finding they did not report before the write, the error command shall put
  `errors.md` back byte for byte as it was before the command ran, or delete it when it did not exist. It shall
  then print one stderr line per such finding, in line order,
  `refused: the entry would fail lint: errors.md:<line>: <rule>: <message>`, followed by the stderr line
  `hint: put quoted output in backticks`. It shall print nothing on stdout and exit 1.
- AC-348.2 The error command shall count a finding as reported before the write when, before the write, a
  finding of the same rule and message was reported on a line of the same text, wherever that line stood,
  matched one for one. So a write that only moves a line that holds a finding is written.
Errors: -
Edge cases: a refusal made before anything is written (FR-343 to FR-347) prints no hint → AC-348.1; the
prose rules blank `Evidence:`, `Confirmed:` and `Reopened:` lines (FR-026), so quoted output belongs there,
and quoted output in a title, a source or a diagnosis goes in backticks → AC-348.1; the lint runs with
`PRD_LINT_CI` set to `1` unless it is already set (FR-008); `list` and `check` write nothing and pass no
guard → AC-348.1
Tests: T-348.1 [integration], T-348.2 [integration], T-348.3 [integration]  (test-cases/errors.yaml)
Traces: cli:prd_error; FR-008; FR-026; FR-064; FR-080; FR-081; FR-251; FR-253; FR-322

### FR-349 Check each write to errors.md in a range
Status: verified
Source: prd-toolkit/scripts/prdlint/errors.py:362 @8885dd63
  prd-toolkit/scripts/prdlint/errors.py:522 @8885dd63
Flow: 1. read the range → 2. for each commit, oldest first, compare errors.md with errors.md at each parent,
      a merge leaving out the entries it takes from another parent (AC-349.5) →
      3. then the code commits (FR-350) → 4. then the resolutions added (FR-351) → 5. print each finding once
Acceptance (EARS):
- AC-349.1 When `prd_error.py check <prd_dir> <base>..<head>` compares errors.md at a commit of the range with
  errors.md at one of its parents, and an entry of the parent's is not in the commit's, the check command shall
  print `errors.md: <E-id>: renumbered to <E-id2>` when an entry that the commit's errors.md adds has the same
  title (`<E-id2>` being the first such entry), and `errors.md: <E-id>: deleted` otherwise.
- AC-349.2 When an entry that both versions hold stands, in the commit's errors.md, before an entry that it
  followed in the parent's, the check command shall print `errors.md: <E-id>: moved before <E-id2>`, where
  `<E-id2>` is the first entry after it in the commit's order that stood before it in the parent's.
- AC-349.3 When the text after `Detected:` of an entry that both versions hold differs between them, the
  check command shall print `errors.md: <E-id>: Detected: changed`.
- AC-349.4 When an entry holds a `Confirmed:` line in the parent's version and its Classification differs in
  the commit's version, the check command shall print `errors.md: <E-id>: Classification: changed after Confirmed:`.
  When its `Confirmed:` value differs, or the line is gone, and no reopen accounts for the change (AC-252.1),
  it shall print `errors.md: <E-id>: Confirmed: changed`.
- AC-349.5 When a commit of the range has more than one parent, the check command shall compare its errors.md
  with errors.md at each of its parents. From the comparison with one parent it shall print no finding of
  AC-349.3, AC-349.4, AC-252.2 or AC-252.3 for an entry whose checked lines at the commit equal its checked
  lines at another parent of the commit, when the two parents have a merge base and the entry's checked lines
  at the one parent equal its checked lines at every merge base of the two. It shall print every other finding
  of that comparison.
- AC-349.6 The check command shall print each finding as a stdout line `errors.md: <E-id>: <finding>`,
  whatever the PRD folder's path. The findings of AC-349.1 to AC-349.4 and FR-252 come first, commit by commit
  from the oldest, then FR-350's, then those of the resolutions added in the range (FR-351, FR-081, FR-322).
  Each line is printed once, at its first place. The command shall exit 1 when it prints a line, and exit 0
  with nothing on stdout or stderr when it prints none. An entry that a commit adds, and a line that a commit
  adds to an entry or changes in it other than the lines AC-349.3 and AC-349.4 name, is no finding.
- AC-349.7 If the range is not two revisions joined by `..`, each one or more characters with no white space
  and the first not `.`, or if it holds `...`, the check command shall make the usage error
  `prd_error: bad range <range>: expected <base>..<head>`. If one side names no commit, it shall make the usage
  error `prd_error: bad range <range>: <rev> is not a commit`, `<rev>` being that side and `<base>` checked
  first. If it reads a resolution added in the range and cannot load the PRD folder as `<head>` holds it, it
  shall make the usage error `prd_error: cannot load the PRD at <head7>: <reason>`, `<head7>` being the first
  7 hex digits of `<head>`'s SHA.
Errors: -
Edge cases: a commit whose errors.md text equals its parent's gives no finding → AC-349.6; a commit that
deletes errors.md deletes every entry → AC-349.1; an entry ID reused for another entry after a merge (a
renumbering) differs in `Detected:` → AC-349.3; a range that starts before a merge of another branch reads
that branch's commits too, so their findings are printed (E-113) → AC-349.5; a merge that takes an entry as
one parent holds it, where the other parent's side left the entry as their merge base holds it, prints no
finding for it: each commit that changed it is compared with its own parent, so a branch that confirms,
reopens and confirms an entry again is clean across its merge (E-212) → AC-349.5; a change made to an entry
before the range starts is not reported at a later merge that takes it → AC-349.5; a merge that takes one
parent's entry where the other parent's side changed the entry too is compared with that other parent as one
write, so a `Confirmed:` line it drops is reported → AC-349.5; the
findings of a reopen are FR-252's → AC-349.4
Tests: T-349.1 [integration], T-349.2 [integration], T-349.3 [integration], T-349.4 [integration], T-349.5 [integration], T-349.6 [integration], T-349.7 [integration], T-349.8 [integration], T-349.9 [integration], T-349.10 [integration], T-349.11 [integration], T-349.12 [integration], T-349.13 [integration]  (test-cases/errors.yaml)
Traces: cli:prd_error; FR-252; E-018; E-113; E-212

### FR-350 Check that a commit that changes code cites only a confirmed entry
Status: live (since 20.1.0)
Source: prd-toolkit/scripts/prdlint/errors.py:478 @51d1cd73
Acceptance (EARS):
- AC-350.1 If a commit of the range changes a path outside the PRD folder (against any of its parents, or, for
  a commit with no parent, any path it adds), and a line of its message that starts with `Refs:` has among its
  comma-separated items, each with its white space removed, an E-id (`E-` and digits) that errors.md at that
  commit does not hold or holds with no `Confirmed:` line, the check command shall print
  `errors.md: <E-id>: commit <sha8> changes code and cites <E-id>, which was not confirmed at that commit`,
  `<sha8>` being the first 8 hex digits of the commit's SHA. It prints the line once per E-id and commit, in
  the order of the E-ids' first mention, and exits 1.
- AC-350.2 When every path a commit changes lies inside the PRD folder, the check command shall print no
  AC-350.1 line for that commit, whatever its `Refs:` lines name.
Errors: -
Edge cases: `.prd-toolkit/` and the test roots lie outside the PRD folder, so a commit that changes only tests
counts as code (E-113) → AC-350.1; an entry confirmed in the same commit that changes code counts as
confirmed → AC-350.1; a reopened entry is AC-252.4's; the commit-msg hook refuses the same commit at commit
time (FR-093) → AC-350.1
Tests: T-350.1 [integration], T-350.2 [integration]  (test-cases/errors.yaml)
Traces: cli:prd_error; FR-093; FR-252; E-113

### FR-351 Check a resolution added in the range: the fix with a T-id and the environment run
Status: approved
Source: prd-toolkit/scripts/prdlint/errors.py:519 @dc7be744
  prd-toolkit/scripts/prdlint/errors.py:361 @dc7be744
  prd-toolkit/scripts/prdlint/errors.py:425 @dc7be744
Acceptance (EARS):
- AC-351.1 The check command shall read a Resolution line only for an entry that is resolved in errors.md at
  `<head>` and that either is not in errors.md at `<base>` or has another `Resolution:` value there. An entry
  resolved with the same value at both ends gets no finding on its resolution.
- AC-351.2 If an entry whose Resolution line it reads holds no `Confirmed:` line at `<head>`, the check command
  shall print `errors.md: <E-id>: resolved without Confirmed:` before the findings of the resolution itself,
  and exit 1.
- AC-351.3 When the line it reads is a fix with a T-id, `<T-id> [<level>], PRD <X.Y.Z>, fixed in <sha>`, whose
  T-id has a test case in the PRD at `<head>`, the check command shall print these lines, in this order, and
  exit 1:
  `errors.md: <E-id>: <T-id> is cited by no test` when no file under a test root in the tree of `<head>` cites
  the T-id;
  `errors.md: <E-id>: <T-id> is still known-failing on <E-id>` when its test case at `<head>` has
  `known-failing: <E-id>`, or a file under a test root in the tree of `<head>` tags it known-failing on the
  entry; the working tree is never read for either line, so a range whose head is not checked out is judged as
  one whose head is;
  then `errors.md: <E-id>: PRD <X.Y.Z> is above the PRD version <version>` when `<X.Y.Z>` is above
  `<version>`, the PRD's version at `<head>`, or else `errors.md: <E-id>: PRD <X.Y.Z> has no changelog row`
  when no row of the section 14 table at `<head>` has `<X.Y.Z>` in its Version cell;
  then `errors.md: <E-id>: commit <sha> is not an ancestor of HEAD` when `<sha>` is not an ancestor of `<head>`.
- AC-351.4 When the line it reads is an environment run, `<T-id or ->, PRD <X.Y.Z>, run <run id>`, whose run
  id has a deploy run log, the check command shall print AC-351.3's T-id lines when it names a T-id, then
  AC-351.3's version line, and then one of the following, and exit 1 when it prints a line.
  When the entry's `Detected:` value holds a run id (a word of eight digits, `T`, six digits, `Z-` and one or
  more letters, digits, `.`, `_` or `-`, any trailing `.` left out): the line
  `errors.md: <E-id>: the failed run <id> named in Detected: has no log in <folder>` when that run has no log;
  otherwise `errors.md: <E-id>: run <run id> did not finish <env>` when the run `<run id>` did not finish the
  environment of the failed run's step (the step `Detected:` names as `step <n>`, else the failed run's first
  failing step, else its first step that started and did not finish).
  When `Detected:` holds no run id: the line `errors.md: <E-id>: run <run id> did not finish <env>` for each
  environment of the run's plan, in plan order, that the run did not finish. The plan is the runbook steps
  through the last step on the environment its log header names, or every step when the header names none.
  A run finished an environment when its log records a pass on the last runbook step on that environment (on
  a human step, a confirmation and a resume, with no later step failing), a pass for every level of each of
  that environment's `tests` steps, and no step on that environment that started without finishing.
  `<folder>` is as AC-081.3 gives it.
- AC-351.5 The check command shall read AC-351.4's runbook steps for each run from the runbook that run ran:
  for the failed run named in `Detected:`, the environment of its step; for the run `<run id>`, its plan and
  the environments it finished. The runbook a run ran is operations.md and testing.md of the PRD folder in the
  tree of the commit its log header names as `head`, when that commit is in the repository and either the
  header has no `runbook` or those two files there give the header's `runbook` digest. Two files give a digest
  when it is the lowercase SHA-256 hex digest of one byte string: for `operations.md` and then `testing.md`,
  in that tree, the file's bare name in UTF-8, a NUL byte, the file's length in bytes written as decimal ASCII
  digits, a NUL byte and the file's bytes, a missing file read as empty, the two files' parts joined with
  nothing between them (the digest AC-401.3 describes). Else, when
  the header has a `runbook`, it is those two files in the tree of the first commit that
  `git log --format=%H <head> -- <PRD folder>/operations.md <PRD folder>/testing.md` lists, `<head>` being the
  range's, whose two files give that digest. A header that holds neither `head` nor `runbook` takes the runbook
  at `<head>`. When a run's header names a runbook that none of these finds, the check command shall print
  `errors.md: <E-id>: no commit in the history of HEAD holds the runbook run <id> ran`, `<id>` being that run's
  id, in place of AC-351.4's lines that need that run's runbook, and exit 1.
- AC-351.6 If the log of the run `<run id>` is a by-hand record (its header has `by` `hand`, AC-420.1), the
  check command shall print `errors.md: <E-id>: run <run id> is a by-hand record, which resolves no entry` in
  place of AC-351.4's lines after the version line, read no runbook for it, and exit 1.
Errors: -
Edge cases: the forms that are not a fix with a T-id or an environment run, a T-id with no test case, and a
run with no log are AC-081.1 to AC-081.3, AC-081.9 and AC-322.11's; the version line accepts any version that
has a section 14 row and is not above the PRD's, the version of another change included (E-080) → AC-351.3;
`HEAD` in the ancestor line is literal, whatever `<head>` is → AC-351.3; the citations and the tags are read
from `<head>`'s tree, never from the working tree (E-121) → AC-351.3; a run is judged against the runbook it
ran, so a later change that adds, removes or renumbers runbook steps moves no finding on an older run (E-213)
→ AC-351.5; a log written before the header held `head` and `runbook` is judged against `<head>`'s runbook →
AC-351.5; a by-hand record resolves no entry, and `resolve` refuses one (E-213) → AC-351.6, AC-347.6
Tests: T-351.1 [integration], T-351.2 [integration], T-351.3 [integration], T-351.4 [integration], T-351.5 [integration], T-351.6 [integration], T-351.7 [integration], T-351.8 [integration], T-351.9 [integration], T-351.10 [integration], T-351.11 [integration], T-351.12 [integration], T-351.13 [integration], T-351.14 [integration]  (test-cases/errors.yaml)
Traces: cli:prd_error; FR-081; FR-322; FR-401; FR-420; E-080; E-121; E-213

### FR-352 What every run of the error command prints when it cannot start
Status: live (since 20.1.0)
Source: prd-toolkit/scripts/prd_error.py:278 @51d1cd73
  prd-toolkit/scripts/prd_error.py:330 @51d1cd73
Acceptance (EARS):
- AC-352.1 If the PRD folder holds no file named `prd.md`, the error command shall print the stderr line
  `prd_error: <folder>: no prd.md`, `<folder>` being the folder's absolute path with symbolic links resolved,
  print nothing on stdout, and exit 2.
- AC-352.2 If the arguments cannot be parsed (an unknown subcommand, or a missing required flag), the error
  command shall print the usage line and the parser's `prd_error.py <subcommand>: error: <message>` line on
  stderr, print nothing on stdout, leave `errors.md` as it was, and exit 2. With `-h` or `--help` it shall
  print the help on stdout and exit 0.
- AC-352.3 When the error command runs as a script, it shall write stdout and stderr as UTF-8, whatever the
  locale.
Errors: -
Edge cases: the `replay` subcommand's own exits are FR-078's; a missing Python package is named as lint-cli
FR-010 names it for prd_lint.py → AC-352.2
Tests: T-352.1 [integration], T-352.2 [integration], T-352.3 [integration]  (test-cases/errors.yaml)
Traces: cli:prd_error; FR-009; FR-010

### FR-518 A resolution names its change number on a format-2 PRD
Status: verified
Source: prd-toolkit/scripts/prdlint/errors.py:23 @23663844
Flow: 1. `resolve` takes `--version CH-nnn` on a format-2 PRD → 2. it writes the form's line with
      `PRD CH-nnn` → 3. `check` finds the change number in §14 at the range's head
Acceptance (EARS):
- AC-518.1 Where the PRD is format 2, when `resolve` is given a `--version` value that is `CH-` and three or more
  digits, with the other flags of a fix with a T-id or a run with a T-id (AC-081.4), a run with no `--t`
  (AC-347.1), a CI run (AC-081.6), a trace fix (AC-322.1) or a test correction (AC-508.1), the error command
  shall write that form's line with `PRD <CH-nnn>` in place of `PRD <X.Y.Z>`, `<CH-nnn>` being the value as
  given, and shall otherwise do what that AC says.
- AC-518.2 Where the PRD is format 2, the error command shall print the usage line
  `prd_error: version must be X.Y.Z or CH-nnn; got '<value>'` in place of the line
  `prd_error: version must be X.Y.Z; got '<value>'` of AC-347.3, AC-081.7, AC-322.2 and AC-508.2, and shall
  make it when `--version` is absent (`<value>` empty) or is neither three whole numbers joined by `.` nor `CH-`
  and three or more digits.
- AC-518.3 When `prd_error.py check <prd_dir> <base>..<head>` reads a Resolution line added in its range whose
  PRD version is `CH-` and three or more digits, in any of the forms AC-518.1 names, the check command shall
  read it as that form, and shall print, in place of the version line of AC-351.3, AC-351.4, AC-081.9,
  AC-322.11 and AC-508.13, the line `errors.md: <E-id>: PRD <CH-nnn> has no changelog row` when no body row of
  the section 14 table at `<head>` has `<CH-nnn>` in its Change no. cell, and no line that it is above the PRD
  version; it shall print that form's other lines as its AC gives them.
- AC-518.4 The help catalogue the toolkit ships shall say, in the `rules` of its entry `kind.E`, that on a
  format-2 PRD the PRD version of a form of resolution may be the change number `CH-nnn` of the change that
  carried the fix.
Errors: -
Edge cases: a fix that carries no PRD change names the version it was built under, as on a format-1 PRD, so
`--version` still takes `X.Y.Z` on a format-2 PRD → AC-518.1; on a format-1 PRD `--version CH-001` gets the
usage line those ACs give, unchanged → AC-518.2; a section 14 table with no Change no. column, a format-1 one,
has no row with a change number, so a `PRD CH-nnn` line read against it has no changelog row → AC-518.3; the
change number of an unlanded row and of a landed one both count, since landing keeps the row's Change no. cell
→ AC-518.3; the replay reads no PRD version, so a change number changes no run it makes → AC-518.3
Tests: T-518.1 [integration], T-518.2 [integration], T-518.3 [integration], T-518.4 [integration], T-518.5 [integration], T-518.6 [integration], T-518.7 [integration]  (test-cases/errors.yaml)
Traces: cli:prd_error; cli:prd_help; FR-081; FR-322; FR-347; FR-351; FR-508; FR-514
