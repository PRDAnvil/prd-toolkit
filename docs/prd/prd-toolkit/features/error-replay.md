# error-replay

An `errors.md` entry closes with a Resolution line that names the commit that fixed it, and nothing
checked that claim. This area checks it: `prd error replay <prd_dir> <E-id>` runs the entry's test on the
commit before the fix, where it must fail, and on the fix, where it must pass, each run in a git clone
of its own that it removes. It adds a fourth form of Resolution line, a fix with no T-id for code that no
adopted area covers, which `prd error resolve --red-run` writes only when that replay holds and
`prd error check` reads; and the optional `One test` column of the `testing.md` Levels table, the command
that runs one test, which the replay runs. Its one module is `prd-toolkit/scripts/prdlint/errorreplay.py`.
The same build makes the edits this area needs in `prd_error.py` and `prdlint/errors.py` (area `errors`:
they parse the new subcommand and flags and call the module), `prdlint/model.py` (area `lint-cli`: the
Levels loader reads the column), `prdlint/rules/registries.py` (area `lint-registries`: the rule
`runbook-tests` reports a malformed cell and its description names the column),
`references/prd-format.md` (area `skills`: the column, the fourth form and the clone each run is made in) and `references/help/fields.yaml`
(area `help`: its entry `kind.E` names the fourth form); what each edit does is stated here. The three
older forms of a Resolution line are written, read and checked as before.

An environment run may also be a **CI run**: an `environment` or `standard` entry whose fix builds no
T-id, such as a runner setting or a formatting change, is proven by a green run of the repository's forge
CI, not by a `/prd-toolkit:prd-deploy` run, and `prd error resolve --ci-run <url>` names that run by its
address (E-075). The same build edits `prd_error.py` and `prdlint/errors.py` (the flag, its line and the
check of it), `references/help/fields.yaml` (`kind.E` names it), `references/prd-format.md` (the CI run among the
forms) and `skills/handling-errors/running-an-error.md` (area `skills`: step 6 resolves such a fix with
`--ci-run`); what each edit does is stated here.

The tests a replay with a T-id runs come from the entry's proof commit, not its resolving commit (E-099).
The same build edits `prd-toolkit/README.md` (area `release`) and `references/prd-format.md` (area
`prd-grammar`): where each says that the replay of a fix with a T-id takes the cited files and the test
roots from the resolving commit, it says it takes them from the proof commit, the first commit from the
fix on whose tests cite the T-id without tagging it known-failing on the entry; what each edit does is
stated here.

A patch that corrects the entry's test case after the fix (an `invalid requirement` fix of the test case)
moves the proof commit to the first commit after it that rewrites a test citing the T-id (E-112). The same
build edits `references/prd-format.md` (area `prd-grammar`): where it says what the proof commit is, it
adds that a later commit citing the entry in its `Refs:` line that changes the T-id's test case, other
than its `known-failing` and `symptom` lines, moves the proof commit to the first commit after the last
such one that changes a test file citing the T-id, un-marked; what the edit does is stated here.

An entry renumbered after its fix (E-132), as a merge of another branch renumbers one whose number that
branch took first, keeps its earlier numbers: a known-failing tag or a `Refs:` value that names the entry
by a number it had in a commit from the fix to the resolve counts as naming it, the entry being known in
each commit by its title, as `prd error check` knows a renumbered entry (AC-349.1). And a later round that
puts right another test in a cited file (E-182), a commit that changes tests only, moves the proof commit
on to it, so the file is replayed as that round left it; the first commit that changes anything else, or
that takes another entry's known-failing tag away, ends that move (E-099). The same build edits
`references/prd-format.md` (area `prd-grammar`): where it says what the proof commit is, it adds that the
proof commit moves on through the commits right after it that change only paths under the test roots,
keep the T-id un-marked and take no other entry's known-failing tag away, to the last of them, and that a
tag or `Refs:` value naming the entry by an earlier number, one an entry with its title had in a commit
from the fix on, names the entry; what the edit does is stated here.

Three later faults change that rule and the runs (E-185, E-186, E-187). A commit that changes only the PRD
folder, `errors.md` among it, such as the build's removal of a `known-failing:` line or a patch to another
case, no longer ends the move unless it changes the T-id's own test case: the move passes over it to the
test-only commits after it, and a commit that changes code, or that takes another entry's known-failing
tag away, still ends it (E-185). A file the proof commit's test roots hold that cites only other T-ids,
and that the tree under test does not hold, is left out of that tree, so a test of code only a later
builder round wrote does not stop a harness that builds every test file before it runs one (E-186). And
when a commit before the fix tags the T-id known-failing on the entry, the replay also runs that tagged
form of the test on `<sha>^`: a strict expected failure passes only where the test ran and failed, so a
build or compile failure on `<sha>^` is never taken for the red test (E-187). The same build edits
`references/prd-format.md` (area `prd-grammar`): where it says what the proof commit is and how the trees
are made, it says that the move passes over a commit that changes only paths in the PRD folder and not the
T-id's test case, that a file under the test roots that cites only other T-ids and that the tree under test
does not hold is left out of it, and that the replay runs the known-failing form of the test, from the last
commit before the fix that tags it, on `<sha>^`, where it must pass; what the edit does is stated here.

A regression T-id renumbered after its fix (E-192), as a merge of another branch renumbers one whose
number that branch took first, keeps its earlier T-id: the one its test was tagged known-failing on the
entry under, before the fix. The replay then finds the proof commit, the cited files and the marked
commit under the earlier T-id, on the part of the proof path before the commit that first holds a test
case of the new T-id, so the test is replayed as it stood under its earlier number and not as a later
merge left the file, with another entry's test un-marked that the fix commit's code does not fix. The
same build edits `references/prd-format.md` (area `prd-grammar`): where it says what the proof commit is,
it adds that an entry whose T-id has no test case in the fix commit and no commit before the fix tags
known-failing on the entry, while one other T-id of the same requirement is so tagged, is replayed under
that earlier T-id, its proof path
ending before the first commit whose test cases hold the entry's T-id; what the edit does is stated here.

An approval commit no longer ends the move (E-191). `prd change approve` commits, beside the PRD folder,
`CLAUDE.md` and the PRD folder's parent `README.md` when their managed blocks change, as they do on a
version bump, and each generated CI file it rewrote. None of them is code a test runs, so a commit that
changes only the PRD folder and those files is PRD-only and is passed over like one that changes the PRD
folder alone; a commit that also changes code, or a re-vendored pack under `.prd-toolkit/`, still ends
the move. The same build edits `references/prd-format.md` (area `prd-grammar`): where it says what the
proof commit is, it adds that the move also passes over a commit that changes, beside the PRD folder,
only `CLAUDE.md`, the PRD folder's parent `README.md` and the generated CI files; what the edit does is
stated here.

A fix that changes tests only, such as one in a setup file the tests share, is no longer put on the commit
before it (E-219). The replay replaces the test roots, whole, on both trees, so such a fix was on both, the
two trees ran alike and no replay could prove it. The run on `<sha>^` now keeps each file that fix changed
as `<sha>^` holds it, except a file that cites the T-id, which comes from the proof commit as before. A fix
that changes any path under no test root is replayed as before. The same build edits
`references/prd-format.md` (area `prd-grammar`): where it says how the trees are made, it adds that, for a
fix commit that changes only paths under the test roots, the tree of `<sha>^` keeps each file that commit
changes, and that does not cite the T-id, as `<sha>^` holds it; what the edit does is stated here.

A fifth form, the **trace fix**, closes an entry that a removal round fixed (E-111): a `code bug` whose
fault is tests that cite T-ids the PRD removed, so trace's `test-cites-live` fails, fixed by a commit that
deletes those tests (`skills/building-from-prds/running-a-build.md`, **A removal round**). Such a fix leaves
no T-id to replay and no red test, so its proof is trace itself:
`prd error resolve --trace --commit <sha> --version <X.Y.Z>` runs the trace command on `<sha>^`, where it
must print a stale citation, and on `<sha>`, where it must pass, and writes the line only when that holds. The same build edits `prd_error.py`
and `prdlint/errors.py` (area `errors`: the flag, its line and the check of it), `references/help/fields.yaml`
(area `help`: `kind.E` names it), `references/prd-format.md` (area `prd-grammar`: the trace fix among the
forms, which become five), `skills/handling-errors/running-an-error.md` (area `handling-errors`: step 5
routes a `code bug` whose root cause is stale citations to a removal round in place of a `--fixes` build,
and step 6 lists `resolve --trace` among the resolve forms, for that entry, with the removal round's commit
and the PRD version it was made under, followed by `prd error check`) and
`skills/building-from-prds/running-a-build.md` (area `building-from-prds`: **A removal round** says that,
when an `errors.md` entry records the stale citations, the entry is resolved with `resolve --trace` and
the removal round's commit, then checked); what each edit does is stated here.

A sixth form, the **test correction**, closes an `invalid requirement` entry whose fix is a test case
corrected to match its own unchanged AC (E-190). Such a fix changes tests only, so the corrected test runs
the same on `<sha>^` and on `<sha>`, and the replay of a fix with a T-id can never show it failing first.
Its proof is one run per cited file on `<sha>`, each of which must pass:
`prd error resolve --test-correction --t <T-id> --version <X.Y.Z> --commit <sha>` writes the line only
when that holds and the commit changes only paths under a test root. The same build edits `prd_error.py`
and `prdlint/errors.py` (area `errors`: the flag, its line and the check of it), `references/help/fields.yaml`
(area `help`: `kind.E` names it), `references/prd-format.md` (area `prd-grammar`: the test correction
among the forms, which become six) and `skills/handling-errors/running-an-error.md` (area
`handling-errors`: step 6 lists `resolve --test-correction` among the resolve forms, for an
`invalid requirement` entry whose fix commit changes only tests, with that commit and the PRD version it
was made under, followed by `prd error check`); what each edit does is stated here.

Words used below.

- A **Resolution line** is the text after `Resolution:` in an entry, the white space around it removed. It
  has one of six forms: a **fix with a T-id**, `<T-id> [<level>], PRD <X.Y.Z>, fixed in <sha>`; an
  **environment run**, `<T-id or ->, PRD <X.Y.Z>, run <run id>`, or a **CI run**,
  `-, PRD <X.Y.Z>, CI run <url>`; **not a defect**, `not a defect: <why>`;
  a **red run**, `fixed in <sha>, red run <test id> [<level>]`; and a **trace fix**,
  `trace, PRD <X.Y.Z>, fixed in <sha>` (E-111); and a **test correction**,
  `<T-id> [<level>], PRD <X.Y.Z>, test corrected in <sha>` (E-190). In each, `<sha>` is 7 to 40 lowercase hex digits and
  `<X.Y.Z>` three whole numbers joined by `.`, or on a format-2 PRD a change number, `CH-` and three or
  more digits (FR-518); in a red run, `<test id>` is one or more characters, none of them white space and the first
  not `-`, and `<level>` is one or more characters, none of them white space or `]`; in a CI run, `<url>`
  starts with `http://` or `https://` and holds no white space, the address of a forge CI run. A CI run is
  an environment run: whatever is said below of an environment run holds for it, except where an AC names
  the CI run. An entry whose line is
  empty, `-` or starts with `open` is open, as the format reference says.
- An entry's **level** is the text between the brackets of its Resolution line, and its **subject** is the
  T-id of a fix with a T-id or of a test correction, the test id of a red run, or `trace` for a trace fix, which has no level.
- `<sha>` in any output is the text the Resolution line holds (for `resolve --red-run`, the `--commit`
  value as given), and `<sha>^` is that text followed by `^`. `<sha>` **names one commit** when git
  resolves it to exactly one commit; `<sha>^` is that commit's first parent.
- A One test cell is **one simple command in backticks** when, with the white space around it removed, it
  starts and ends with a backtick and holds no other backtick; the text between the two, split into words
  as a POSIX shell splits them (quotes group words and are removed, a backslash escapes the next
  character, nothing is expanded), gives one or more words; its first word is none of `cd`, `env`, `sh`,
  `bash`, `zsh`, `eval` and `exec` and holds no `=`; and the text holds none of `$`, `{`, `~`, `;` and `|`,
  and not `&&`. A level's **One test command** is those words.
- A **test root** is a backticked path of the `Test roots:` list in the Layout line of `testing.md` in the
  working tree, less the white space around it and every `/` at its end; with no such list the one test
  root is `tests`. A path **lies under** a root when it equals the root or starts with the root and `/`. A
  text **cites** a T-id when one of its lines holds `@prd`, white space and the T-id, as trace reads a
  citation. A line **tags** a T-id known-failing on an E-id when it holds `@prd`, white space, the T-id,
  white space, `known-failing`, an optional `:`, white space and the E-id, as trace reads a known-failing
  tag.
- The **resolving commit** of an entry is the first commit, in the order
  `git rev-list --topo-order --reverse HEAD` prints them, whose PRD folder's `errors.md` holds the entry
  with the same Resolution line as `errors.md` in the working tree; when no commit does, it is `HEAD`.
  `<resolving commit>` in an output is the first 7 hex digits of its SHA.
- The **proof path** of an entry whose Resolution line is a fix with a T-id is the commit `<sha>` names and
  then the commits `git rev-list --topo-order --reverse --ancestry-path <sha>..<resolving commit>` prints,
  in that order. A commit is **un-marked** when its tree holds a file under a test root that cites the T-id
  and no file under a test root with a line that tags the T-id known-failing on one of the entry's numbers.
- The **numbers** of an entry are its E-id and each E-id that `errors.md` of the PRD folder, in the tree
  of a commit of its proof path, gives an entry whose title (the text after `### <E-id> `) is the entry's
  title in `errors.md` in the working tree. An entry renumbered after its fix (E-132) has its earlier
  number among them, as `prd error check` knows a renumbered entry by its title (AC-349.1).
- The **earlier T-id** of an entry whose Resolution line is a fix with a T-id: when the tree of `<sha>`
  holds no test case of the T-id and no commit that
  `git rev-list --topo-order <sha>^` prints holds, in a file under a test root, a line that tags the T-id
  known-failing on one of the entry's numbers, it is the T-id of the same requirement (the same
  `T-<nnn>.`) that such lines tag on one of the entry's numbers in the first commit it prints whose tree
  holds a line that tags a T-id of that requirement so, when those lines tag one T-id only; otherwise the
  entry has none. A regression T-id renumbered after its fix (E-192), as a merge of another branch
  renumbers one whose number that branch took first, has its earlier number so.
- The **test case** of a T-id in a commit is the mapping at the key `<T-id>` of a file `test-cases/*.yaml`
  of the PRD folder in that commit's tree, read as YAML, with its keys `known-failing` and `symptom` left
  out; when no such file holds the key, the commit has none.
- A **case correction** is a commit of the proof path other than its first whose message holds a line that
  starts with `Refs:` and has, among its values split on commas and each trimmed of white space, one of
  the entry's numbers, as the commit rule reads a `Refs:` line, and whose T-id's test case differs from the one
  of its first parent (a case in one and none in the other differ). It is a patch that corrected the
  entry's test case after the fix (E-112); a commit that only adds or removes the case's `known-failing`
  or `symptom` line is none.
- A **test rewrite** after a commit is a later commit of the proof path that is un-marked and among
  whose changed paths (`git diff --no-renames --name-only <commit>^ <commit>`) is a path under a test
  root whose file in its tree cites the T-id.
- The **first proof** of an entry whose Resolution line is a fix with a T-id is the first test rewrite
  after the last case correction, when the proof path holds a case correction and a test rewrite after
  it; otherwise it is the first un-marked commit of the proof path; when no commit is un-marked, it is
  the resolving commit.
- A commit is **test-only** when each of the paths it changes, as
  `git diff --no-renames --name-only <commit>^ <commit>` prints them, lies under a test root. A commit
  **takes another entry's tag away** when its first
  parent's tree holds, in a file under a test root, a line that tags a T-id known-failing on an E-id that
  is none of the entry's numbers, and no file under a test root of its own tree holds a line that tags
  that T-id known-failing on that E-id.
- An **approval file** is a path, from the repository root, that `prd change approve` commits beside the
  PRD folder and that no test runs: `CLAUDE.md`; `README.md` in the folder that holds the PRD folder, when
  the PRD folder is not the repository root; and the generated CI files `.github/workflows/prd-toolkit.yml`
  and `.gitlab/prd-toolkit.yml` (E-191). A path under `.prd-toolkit/`, such as a re-vendored pack, is none.
- A commit is **PRD-only** when each of the paths it changes, as
  `git diff --no-renames --name-only <commit>^ <commit>` prints them, lies in the PRD folder (`errors.md`
  among them) or is an approval file (E-191), and its T-id's test case is the one of its first parent.
- The **proof commit** of such an entry is the last test-only commit of the run of commits that follow
  the first proof on the proof path, each test-only or PRD-only, un-marked and taking no other entry's tag
  away, the run ending at the first commit that is not; when that run holds no test-only commit, the proof
  commit is the first proof. A PRD-only commit of the run is passed over: it neither ends the move nor is
  the proof commit (E-185). It is the state of the tests just after the fix was proven, before a later
  entry's fix un-marked another test of the same file (E-099), after the entry's own test was rewritten
  to its corrected test case (E-112), and after a later round that changed tests only put another test of
  a cited file right (E-182), even when a commit that changed only the PRD folder came between (E-185),
  or an approval commit that also changed approval files (E-191).
- A tree **with the roots of** a commit, for the commit under test, is the tree of the commit under test
  with every test root replaced, whole, by that root of the other commit's tree, less each file of those
  roots that the tree of the commit under test does not hold and whose text cites one or more T-ids, none
  of them the entry's T-id, and with every other path as the commit under test holds it. A test of
  another T-id that only a later commit added, such as one that calls code only a later builder round
  wrote, is so left out of an earlier tree (E-186).
- The **shared test files** of a fix, for an entry whose Resolution line is a fix with a T-id: when the
  commit `<sha>` names is test-only, the paths it changes, less each whose file in the proof commit's tree
  cites the T-id; when that commit is not test-only, there are none (E-219).
- The **marked commit** of an entry whose Resolution line is a fix with a T-id is the first commit that
  `git rev-list --topo-order <sha>^` prints whose tree holds, in a file under a test root, a line that
  tags the T-id known-failing on one of the entry's numbers; when no commit does, the entry has none. Its
  **marked files** are the files under a test root of its tree that hold such a line. A known-failing test
  is a strict expected failure (the format reference: it passes while the bug stands and fails once the
  code is fixed), so a marked file that passes on `<sha>^` shows that the T-id's test ran there and
  failed, and one that fails there shows that it did not fail or did not run (E-187).
- A **known-failing run** is a run of a marked file on the tree of `<sha>^` with the roots of the marked
  commit; it is a run on `<sha>^`.
- A **run** starts the level's One test command with one more word appended, its argument, without a
  shell, from the root of a clone, with the environment the command itself has without the variables
  `git rev-parse --local-env-vars` lists, in a process group of its own, so a test that calls git finds
  its clone and never the repository the command is started in. A run that exits 0 **passes**; one that exits with any other code **fails**. A run still going
  when the timeout ends is killed with its process group; it **times out**, and neither passes nor fails.
  A run whose program the operating system cannot start **cannot start**, and neither passes nor fails.
- The **timeout** of a run is the `--timeout` value when one is given, else the level's `Timeout` cell when
  it holds a number, else 600 seconds. `<N>` in an output is that timeout in whole seconds.
- A **trace run** is a run whose command is the trace command (area trace) of the toolkit that runs the
  error command, `prd_trace.py` beside its `prd_error.py`, started with the interpreter that runs the
  error command in place of a level's One test command, and whose one argument is the PRD folder's path
  from the repository root; never a copy of the trace command that the clone's tree holds. Whatever is said
  of a run holds for it: its clone, its environment, its process group, passing, failing, and a run that
  times out or cannot start, `<program>` being `trace`. Its timeout is the `--timeout` value when one is
  given, else 600 seconds. It **prints a stale citation** when one of the lines it prints on stdout holds
  `: test-cites-live: `, the finding trace prints for a test that cites a T-id the PRD does not hold or
  holds only in a removed requirement.
- A path **lies under no test root** when it lies under none of the test roots.
- A **clone** is a git checkout of its own that the command makes for one run, in a new folder under the
  folder it makes in the system temporary folder (the folder the `TMPDIR` variable names, when it is set):
  `git clone --shared --no-checkout` of the repository, then a checkout there of the commit under test,
  `HEAD` detached at that commit, so a test that calls git in it works. A clone is not the repository: it
  has the repository's commits, and none of its local configuration, its hooks, the checkouts of its other
  refs or its worktrees. The command writes nothing in the repository's git folder and adds no worktree to
  it; removing a clone is removing its folder. Every git command the replay runs has the environment the command itself has without the
  variables `git rev-parse --local-env-vars` lists, so none of them points it at the repository the
  command is started in. The command never writes the working tree or the index of the repository it is
  started in.
- A path is **covered** by an area when a Boundary glob of that area's `adopted` row in `adoption.md`
  matches it, as the commit rule matches the globs; the area named is the first such row in the table's
  order. A path in the PRD folder or in `.prd-toolkit/` is covered by no area. The **paths a commit
  changes** are those `git diff --no-renames --name-only <sha>^ <sha>` prints, from the repository root,
  in the order it prints them.

### UJ-07 Anyone with the repository sees whether the commit an entry names fixed it
Status: verified
Source: prd-toolkit/scripts/prd_error.py:277 @0eabcb27
Flow: 1. an entry is resolved, with a T-id by `/prd-toolkit:prd-build --fixes`, or with a red run by
      `prd error resolve <prd_dir> <E-id> --commit <sha> --red-run <test id> --level <level>`
      → 2. `prd error replay <prd_dir> <E-id>` runs the entry's test on `<sha>^` and on `<sha>`
      → 3. it prints that the test fails on `<sha>^` and passes on `<sha>`, a skip and its reason, or each
      finding → 4. `prd error check <prd_dir> <base>..<head>` reads the red run, as it reads the other forms
Traces: FR-075, FR-076, FR-077, FR-078, FR-079, FR-080, FR-081, FR-322, FR-353, FR-508

### FR-075 The One test column of the Levels table
Status: verified
Source: prd-toolkit/scripts/prdlint/model.py:982 @68d53f9
Flow: 1. load testing.md → 2. find the Levels table's optional `One test` column by its header name, as
      `Timeout` is found → 3. read each level's cell as its One test command → 4. lint reports a cell that
      is not one simple command in backticks
Acceptance (EARS):
- AC-075.1 Where the Levels table of `testing.md` has a column whose header, its white space and
  backticks removed, is `One test` in any letter case, the error command shall run, for a level whose cell
  in that column is one simple command in backticks, that level's One test command; and a level whose cell
  is empty or holds only white space, or any level of a Levels table with no such column, shall have no
  One test command.
- AC-075.2 If a level's One test cell, the white space around it removed, is not empty and is not one
  simple command in backticks, the lint command shall report `runbook-tests` at that level's row in
  `testing.md` with `level '<level>': One test '<cell>' is not one simple command in backticks`, where
  `<cell>` is the cell with the white space around it removed.
- AC-075.3 While every One test cell of the Levels table is empty or one simple command in backticks, the
  lint command shall print for the PRD folder what it prints for the same folder with the One test column
  taken out of the Levels table.
- AC-075.4 The help command, run as `prd_help.py --rule runbook-tests`, shall print as its second stdout
  line the description `Checks that each level a runbook tests step names is in testing.md Levels with Gate deploy and a Harness command, that each Timeout cell is a whole number of seconds of at least 1, and that each One test cell is one simple command in backticks. Add or fix the level's row, or name a deploy-gate level.`
Errors: -
Edge cases: `cd`, a first word that holds `=`, a cell without backticks, two backticked spans, an
unbalanced quote, `~`, `;` and `|` are each reported → AC-075.2; quotes that group words are allowed →
AC-075.1, AC-075.2; nothing else reads the column: the level's Harness command still runs the level at a
build and at a deploy, and the tester guard allows what it allowed → AC-075.3; the rule count stays 41 →
AC-075.2
Tests: T-075.1 [integration], T-075.2 [integration], T-075.3 [integration], T-075.4 [integration], T-075.5 [integration]  (test-cases/error-replay.yaml)
Traces: UJ-07; cli:prd_lint; cli:prd_help; testing.md Levels

### FR-076 Replay an entry resolved with a T-id
Status: verified
Source: prd-toolkit/scripts/prdlint/errorreplay.py:215 @6d323eb9
Flow: 1. read the entry from `errors.md` in the working tree → 2. find its resolving commit, then its
      proof commit and the files under the test roots there that cite its T-id, or its earlier T-id when
      the T-id was renumbered after the fix → 3. run each file on the
      tree of `<sha>^` with the roots of the proof commit, less a fix made in shared test files → 4. run each file on the tree of `<sha>` with
      those roots → 5. when a commit before the fix tags the T-id known-failing, run each tagged file on
      the tree of `<sha>^` with the roots of that commit → 6. print what the runs show
Acceptance (EARS):
- AC-076.1 When `prd_error.py replay <prd_dir> <E-id>` is run on an entry whose Resolution line is a fix
  with a T-id, whose level is a row of the Levels table with Gate `build` and a One test command, and whose
  `<sha>` names one commit that has a parent, the error command shall take as the cited files each file
  under a test root, in the proof commit's tree, whose text cites the T-id, and shall make one run per
  cited file, in the sorted order of their paths, with the argument AC-353.2 gives the file (its path from
  the repository root, unless the level's argument form is `name`) as its one argument, on the tree of
  `<sha>^` and then on the tree of `<sha>`, each in a clone of that tree with the roots of the proof
  commit, except the shared test files on `<sha>^`, which AC-076.9 gives.
- AC-076.2 When at least one cited file fails on `<sha>^`, every cited file passes on `<sha>` and every
  known-failing run passes, the error command shall print the one stdout line
  `<E-id>: <T-id> fails on <sha>^ and passes on <sha>` and exit 0.
- AC-076.3 If every cited file passes on `<sha>^`, the error command shall print the finding
  `<E-id>: <T-id> passes on <sha>^; <sha> did not turn it green`; if a cited file fails on `<sha>`, it
  shall print the finding `<E-id>: <T-id> fails on <sha>: <file>` for that file, `<file>` its path from
  the repository root; and on either it shall exit 1.
- AC-076.4 If no file under a test root of the resolving commit's tree cites the T-id, the error command
  shall print the finding `<E-id>: <T-id> is cited by no test in <resolving commit>`, make no run and
  exit 1.
- AC-076.5 While the entry's Resolution line is in `errors.md` in the working tree and in no commit that
  `HEAD` reaches, the error command shall take `HEAD` as the resolving commit, and the cited files and the
  test roots from the proof commit's tree, never from the working tree.
- AC-076.6 When the entry has a marked commit, the error command shall make, after the runs of AC-076.1,
  one known-failing run per marked file, in the sorted order of their paths, with the argument AC-353.2
  gives the file as its one argument, in a clone of the tree of `<sha>^` with the roots of the marked
  commit; and if a known-failing run fails, it shall print the finding
  `<E-id>: <T-id> known-failing fails on <sha>^: <file>` for that file, `<file>` its path from the
  repository root, and exit 1.
- AC-076.7 When the entry has an earlier T-id, the error command shall take its proof path to end before
  the first of its commits whose tree holds a test case of the T-id, shall find the un-marked commits,
  the first proof, the proof commit, the cited files, the marked commit and its marked files of AC-076.1
  and AC-076.6 with the earlier T-id in place of the T-id, and shall name the T-id, not the earlier T-id,
  in every line it prints.
- AC-076.8 When a commit of the proof path after the first proof changes only paths in the PRD folder and
  approval files, keeps the T-id's test case and the T-id un-marked, and takes no other entry's tag away,
  the error command shall pass over it as PRD-only, so that a test-only commit after it can be the proof
  commit.
- AC-076.9 When the fix has shared test files, the error command shall make each run of a cited file on
  `<sha>^` in a clone that holds each of them as the tree of `<sha>^` holds it, and that holds none that
  the tree of `<sha>^` does not hold, and shall make the runs on `<sha>` with the roots of the proof commit
  unchanged.
Errors: -
Edge cases: a regression T-id renumbered after its fix, whose test was tagged known-failing on the entry
under its earlier number before the fix, is replayed as its tests stood under that number, before the
commit that renumbered it, so a later merge that un-marked another entry's test in the cited file, whose
fix the fix commit does not hold, does not stop the proof (E-192) → AC-076.7; the commit that renumbered it,
which may cite the entry in its `Refs:` line and change the earlier T-id's test case, is no case
correction, since the proof path ends before it → AC-076.7; a T-id that a commit before the fix tags
known-failing on the entry has no earlier T-id, nor has one whose test case the fix commit already holds,
such as a unit regression test the builder wrote failing beside another T-id tagged on the entry, nor one
never so tagged under any number of its requirement, so each is replayed under its own number →
AC-076.1; a commit before the fix that tags two T-ids of the requirement known-failing on the entry gives
no earlier T-id → AC-076.1; a regression test committed after its fix proves the fix, since the tests come from the proof
commit, which may follow `<sha>`, and, never tagged known-failing before `<sha>`, it gives no marked commit
→ AC-076.1; a commit whose tests still tag the T-id known-failing on the
entry is no proof commit, since that test is an expected failure there and would pass on `<sha>^` →
AC-076.1; only the test roots are replaced, so the run on `<sha>^` runs the old code → AC-076.1; a cited
path that holds a space is passed as one argument → AC-076.1; the fix commit is a merge: `<sha>^` is its
first parent → AC-076.1; a test file of the proof commit that does not cite the T-id is not run, though it
fails on older code → AC-076.1; a later entry's test in a cited file, still tagged known-failing in the
proof commit, is an expected failure on both trees and does not stop the proof (E-099) → AC-076.1; a later
entry's test in a cited file that was already un-marked in the proof commit, because the entry's own test
was un-marked only after the later fix, fails on `<sha>` and the proof does not hold → AC-076.3; a test
un-marked while it still holds the test case from before a later case correction for the entry is no
proof commit: the first test rewrite after that correction is, so the corrected test is the one replayed
(E-112) → AC-076.1; a change to the T-id's test case whose commit does not cite the entry in its `Refs:`
line is no case correction: the first proof is the first un-marked one, and that change, which changes the
T-id's own test case, is not PRD-only, so the proof commit moves on no further than the commit before it →
AC-076.3; the build's removal of the case's `known-failing:` and `symptom:` lines, after the rewrite, is no
case correction and, PRD-only, is passed over, so the proof stays at the rewrite → AC-076.1; a case
correction with no test rewrite after it leaves the first proof at the first un-marked one, and the
correction, which changes the T-id's own test case, is not PRD-only and stops the proof commit before it,
so the test from before the correction fails on `<sha>` → AC-076.3; an
entry renumbered after its fix, whose fix commit still tags the T-id known-failing on its earlier number,
finds no proof in that commit, and a case correction whose `Refs:` line names the earlier number is one,
since an entry with its title held that number in a commit of the proof path (E-132) → AC-076.1; a
test-only commit after the first proof that puts right another T-id's test in a cited file moves the
proof commit on to it, so the file is replayed as that round left it (E-182) → AC-076.1; a test-only
commit after the first proof that takes a later entry's known-failing tag away in a cited file ends the
move before it, so that test stays an expected failure on both trees (E-099) → AC-076.1; PRD-only commits
after the first proof, such as the build's removal of the case's `known-failing:` line and a patch that
corrected another T-id's case, are passed over, so a test-only commit after them that rewrites that other
T-id's test in a cited file is the proof commit (E-185) → AC-076.1; an approval commit after the first
proof that also commits `CLAUDE.md`, the PRD folder's parent `README.md` and a rewritten generated CI file,
as `prd change approve` does on a version bump, is PRD-only and passed over, so a test-only commit after
it that rewrites another T-id's test in a cited file is the proof commit (E-191) → AC-076.8; an approval
commit that changes the T-id's own test case is not PRD-only and ends the move → AC-076.8; a commit after
the first proof that changes a path that lies under no test root, outside the PRD folder, and is no
approval file, such as code or a pack re-vendored under `.prd-toolkit/`, ends the move, so a test written
for code later than `<sha>` is not replayed → AC-076.1, AC-076.8; a fix split over two builder rounds, whose proof
commit's roots hold a test of another T-id, added after the first round, that calls code only the second
round wrote, is proven by the first round: that test is left out of the trees of the first round and of
its parent, so a harness that builds every test file before it runs one still builds (E-186) → AC-076.1;
a cited file that itself calls code only a later round wrote fails on `<sha>`, so such a fix is resolved
with a commit that holds that code, such as the build's merge → AC-076.3; a fix commit whose parent
already holds the fix, after the test was un-marked, has as its marked commit the last commit before the
un-mark, whose test, a strict expected failure, fails on `<sha>^`, so the proof does not hold, whatever
made the cited file's run there fail (E-187) → AC-076.6; a known-failing run on a tree that a harness
cannot build fails, so a build failure on `<sha>^` is never taken for the red test → AC-076.6; with no
marked commit, as for a test never tagged known-failing before `<sha>` or a unit regression test, which
the builder writes failing with no marker, the red run is told by its exit alone → AC-076.2; a harness
that starts in a fresh clone and fails there for want of what only the repository's own checkout holds
fails on `<sha>` too, so the proof never holds → AC-076.3; a One test program that the operating system
cannot start in a fresh clone is no fail: the run cannot start, a finding of its own → AC-078.14; a fix
that changes only a setup file the tests share is absent from the run on `<sha>^`, whether it changed, added
or deleted that file, so the T-id's test fails there (E-219) → AC-076.9; a later test-only commit that
changes a shared test file again leaves it as `<sha>^` holds it in the run on `<sha>^` → AC-076.9; a fix
commit that changes a shared setup file and also a path under no test root, such as code, has no shared test
files, so the setup file on `<sha>^` is the proof commit's and only the other paths can turn the test
green → AC-076.1; a test-only fix commit that changes a file that cites the T-id leaves that file out of its
shared test files, so the same test runs on both trees and a fix made in that file alone is not proven: an
`invalid requirement` fixed so is resolved as a test correction (FR-508) → AC-076.3; a cited file that needs
what only the fix added to a shared test file fails on `<sha>^` for want of it, as a test of a new function
fails on code that lacks it, and that counts as a fail → AC-076.2
Tests: T-076.1 [integration], T-076.2 [integration], T-076.3 [integration], T-076.4 [integration], T-076.5 [integration], T-076.6 [integration], T-076.7 [integration], T-076.8 [integration], T-076.9 [integration], T-076.10 [integration], T-076.11 [integration], T-076.12 [integration], T-076.13 [integration], T-076.14 [integration], T-076.15 [integration], T-076.16 [integration], T-076.17 [integration], T-076.18 [integration], T-076.19 [integration], T-076.20 [integration], T-076.21 [integration], T-076.22 [integration], T-076.23 [integration], T-076.24 [integration], T-076.25 [integration], T-076.26 [integration], T-076.27 [integration], T-076.28 [integration], T-076.29 [integration], T-076.30 [integration]  (test-cases/error-replay.yaml)
Traces: UJ-07; cli:prd_error

### FR-077 Replay an entry resolved with a red run
Status: verified
Source: prd-toolkit/scripts/prdlint/errorreplay.py:355 @2ea9708
Flow: 1. read the entry from `errors.md` in the working tree → 2. run its test id on the tree of `<sha>^`
      as committed → 3. run it on the tree of `<sha>` as committed → 4. print what the runs show
Acceptance (EARS):
- AC-077.1 When `prd_error.py replay <prd_dir> <E-id>` is run on an entry whose Resolution line is a red
  run, whose level is a row of the Levels table with Gate `build` and a One test command, and whose `<sha>`
  names one commit that has a parent, the error command shall make two runs, each with the test id as its
  one argument, written as the line holds it: one in a clone of `<sha>^` as committed, then one in a
  clone of `<sha>` as committed.
- AC-077.2 When the run on `<sha>^` fails and the run on `<sha>` passes, the error command shall print the
  one stdout line `<E-id>: <test id> fails on <sha>^ and passes on <sha>` and exit 0.
- AC-077.3 If the run on `<sha>^` passes, the error command shall print the finding
  `<E-id>: <test id> passes on <sha>^; <sha> did not turn it green`; if the run on `<sha>` fails, it shall
  print the finding `<E-id>: <test id> fails on <sha>: <test id>`; and on either it shall exit 1.
Errors: -
Edge cases: a `$` or a `;` in the test id reaches the command as plain text → AC-077.1; a test committed
after its fix is not in `<sha>^` or in `<sha>`, so both runs fail and the proof does not hold → AC-077.1,
AC-077.3; a One test program that calls git finds a git checkout in its clone → AC-077.1
Tests: T-077.1 [integration], T-077.2 [integration], T-077.3 [integration], T-077.4 [integration], T-077.5 [integration], T-077.6 [integration]  (test-cases/error-replay.yaml)
Traces: UJ-07; cli:prd_error

### FR-078 What the replay prints and how it exits
Status: verified
Source: prd-toolkit/scripts/prdlint/errorreplay.py:805 @6d323eb9
Flow: 1. read the entry → 2. make the checks in order, the first that matches deciding → 3. make the runs
      → 4. print one line per finding, or the one line that the proof holds or that the entry is skipped
Acceptance (EARS):
- AC-078.1 If `<E-id>` names no entry of `errors.md`, the error command shall print the stderr line
  `refused: <E-id> is not an entry`, print nothing on stdout, with or without `--json`, make no run and
  exit 1.
- AC-078.2 If the entry is open, the error command shall print the finding `<E-id> is not resolved`, and
  if its Resolution line is none of the six forms, the finding
  `<E-id>: resolution is not one of the six forms`; in either case it shall make no run and exit 1.
- AC-078.3 When the entry's Resolution line is an environment run, the error command shall print the one
  stdout line `skipped: <E-id>: resolved by an environment run`, and when it is not a defect, the line
  `skipped: <E-id>: resolved as not a defect`; in either case it shall make no run and exit 0.
- AC-078.4 If the entry's level is not a row of the Levels table, the error command shall print the
  finding `<E-id>: <level> is not a level of testing.md`, make no run and exit 1.
- AC-078.5 When the entry's level has Gate `deploy`, the error command shall print the one stdout line
  `skipped: <E-id>: <level> is a deploy-gate level`, and when the level has no One test command, the line
  `skipped: <E-id>: <level> has no One test command`; in either case it shall make no run and exit 0.
- AC-078.6 If `<sha>` names no commit, the error command shall print the finding
  `<E-id>: <sha> names no commit`; if it names more than one commit, the finding
  `<E-id>: <sha> names more than one commit`; if it names one commit that has no parent, the finding
  `<E-id>: <sha> has no parent`; in each case it shall make no run and exit 1.
- AC-078.7 The error command shall make its checks in this order and report only the first that matches:
  the entry exists (AC-078.1); it is resolved, and its line is one of the six forms (AC-078.2); it is not
  resolved by an environment run or as not a defect (AC-078.3); for a fix with a T-id, a red run or a test correction, its
  level is a row of Levels (AC-078.4), then that level's Gate is not `deploy`, then it has a One test
  command (AC-078.5), and a trace fix, which has no level, takes none of these three; `<sha>` names one
  commit, then that commit has a parent (AC-078.6); and, for a fix with a T-id, a file cites it (AC-076.4); a test correction's own checks follow
  (AC-508.10).
- AC-078.8 When the checks pass, the error command shall make every run of a cited file on `<sha>^`, then
  every run on `<sha>`, then every known-failing run (AC-076.6), each group in its argument order, whatever
  the earlier runs show, and shall print the findings of the runs of cited files on `<sha>^`, then those of
  the runs on `<sha>`, then those of the known-failing runs, one stdout line each, each group in argument
  order.
- AC-078.9 If a run times out, the error command shall print the finding
  `<E-id>: timed out after <N> s on <commit>`, where `<commit>` is `<sha>^` for a run on `<sha>^` and
  `<sha>` for a run on `<sha>`, count that run as neither passing nor failing, make the runs that remain,
  and exit 1.
- AC-078.10 If `--timeout` is given a value that is not a whole number of at least 1 written in the digits
  0 to 9, the error command shall print the stderr line
  `prd_error: --timeout must be a whole number of seconds of at least 1`, make no run and exit 2.
- AC-078.11 When run with `--json`, the error command shall print on stdout, in place of its lines, one
  JSON object on one line, ending in a newline,
  `{"interface": 1, "kind": "error-replay", "entry": <E-id>, "outcome": <outcome>, "subject": <subject>, "reason": <reason>, "findings": [<finding>, …], "runs": [<run>, …]}`,
  with its keys in that order and the exit code it has without `--json`, where `<outcome>` is `holds`,
  `skipped` or `findings`; `<subject>` is the entry's subject, or null for any other line; `<reason>` is
  the text of the skip line after `skipped: <E-id>: `, or null; each `<finding>` is a finding line as the
  text form prints it, in its order; and each `<run>` is
  `{"commit": <the full SHA of the commit whose tree ran>, "when": "before", "after" or "known-failing", "argument": <the argument>, "exit": <its exit code, or null when it timed out or cannot start>, "seconds": <a number>, "timed_out": <true or false>}`,
  in the order the runs were made.
- AC-078.12 If the error command, run with `--json`, exits 2, it shall print on stdout one JSON object on
  one line, ending in a newline, `{"interface": 1, "kind": "error-replay", "error": <message>}`, where
  `<message>` is its stderr line without the `prd_error: ` prefix, or argparse's error message for a bad
  command line, and shall print its stderr lines as it does without `--json`; and if the command line holds
  `--json=<N>` with any `<N>` other than `1`, it shall print that object with the message
  `unsupported interface <N>; this toolkit speaks 1` and the stderr line
  `prd_error: unsupported interface <N>; this toolkit speaks 1`, read no folder and exit 2.
- AC-078.13 When run as `prd_error.py replay --interface`, the error command shall print `1` on one stdout
  line and exit 0, whatever other arguments are given, reading no folder.
- AC-078.14 If a run cannot start, the error command shall print the finding
  `<E-id>: <program> cannot start on <commit>`, where `<program>` is the first word of the level's One
  test command, its quotes removed, and `<commit>` is `<sha>^` for a run on `<sha>^` and `<sha>` for a run
  on `<sha>`, count that run as neither passing nor failing, make the runs that remain, and exit 1; with
  `--json`, that run's record shall have `exit` null and `timed_out` false.
Errors: -
Edge cases: `--json=1` is the same as `--json` → AC-078.11; `seconds` is the run's time and is never
compared to a value → AC-078.11; a line of no form, such as free text written before prd-toolkit 0.6, is a
finding, so older entries need not hold → AC-078.2; a missing argument is argparse's usage error, exit 2;
the stderr is empty whenever the exit is 0 or 1, but for AC-078.1's line; a program that only `<sha>`
holds cannot start on `<sha>^`, which is no fail, so the proof does not hold → AC-078.14; a known-failing
run is a run on `<sha>^`, so its record's `when` is `known-failing` and its `commit` the full SHA of
`<sha>^`, and one that times out or cannot start is reported on `<sha>^` → AC-078.11
Tests: T-078.1 [integration], T-078.2 [integration], T-078.3 [integration], T-078.4 [integration], T-078.5 [integration], T-078.6 [integration], T-078.7 [integration], T-078.8 [integration], T-078.9 [integration], T-078.10 [integration], T-078.11 [integration], T-078.12 [integration], T-078.13 [integration], T-078.14 [integration], T-078.15 [integration], T-078.16 [integration], T-078.17 [integration], T-078.18 [integration], T-078.19 [integration], T-078.20 [integration], T-078.21 [integration], T-078.22 [integration], T-078.23 [integration], T-078.24 [integration], T-078.25 [integration], T-078.26 [integration], T-078.27 [integration]  (test-cases/error-replay.yaml)
Traces: UJ-07; cli:prd_error

### FR-079 The replay leaves nothing behind and writes nothing
Status: verified
Source: prd-toolkit/scripts/prdlint/errorreplay.py:224 @4b2f2f3
Flow: 1. make a clone for each run → 2. remove its folder when the run ends → 3. remove the folder the
      clones were made in when the command ends, however it ends
Acceptance (EARS):
- AC-079.1 When the replay ends with the proof holding, `git worktree list --porcelain` in the repository
  shall print what it printed before the command started, the folder the command made in the system
  temporary folder shall no longer exist, and `git status --porcelain` shall print what it printed before.
- AC-079.2 When the replay ends with findings, `git worktree list --porcelain` in the repository shall
  print what it printed before the command started, the folder the command made in the system temporary
  folder shall no longer exist, and `git status --porcelain` shall print what it printed before.
- AC-079.3 When a run of the replay times out, `git worktree list --porcelain` in the repository shall
  print what it printed before the command started once the command ends, the folder the command made in
  the system temporary folder shall no longer exist, and `git status --porcelain` shall print what it
  printed before.
- AC-079.4 If the command receives SIGINT while a run is going, the error command shall kill the run's
  process group, remove the folder of the run's clone, and exit 130, after which
  `git worktree list --porcelain` in the repository shall print what it printed before the command
  started and `git status --porcelain` what it printed before.
- AC-079.5 Where the command is started inside a linked worktree of the repository, the error command
  shall read `errors.md` and `testing.md` from that worktree's checkout, and when it ends
  `git worktree list --porcelain` shall print what it printed before it started, the linked worktree
  included.
- AC-079.6 Where the repository's git folder cannot take a new worktree, the error command shall make the
  same runs, print the same lines and exit with the same code as in a repository whose git folder can;
  and wherever it runs, it shall write nothing in the repository's git folder and add no worktree to it,
  so that `git worktree list --porcelain` in the repository prints the same text before, during and after
  the command.
Errors: -
Edge cases: a test points `TMPDIR` at an empty folder and finds it empty again when the command ends →
AC-079.1 to AC-079.6; a git folder whose `worktrees` entry is a regular file, or one the command may not
write, cannot take a new worktree, and the replay holds there as it holds elsewhere, since it adds no
worktree → AC-079.6; `prd error resolve --red-run`, which replays, leaves nothing behind the same way →
AC-079.2, FR-080; an internal error ends the command the same way, with exit 2; a command started with
`GIT_INDEX_FILE`, `GIT_DIR` or `GIT_WORK_TREE` set, as git sets `GIT_INDEX_FILE` for its pre-commit and
commit-msg hooks, leaves its repository's index and working tree as they were, since neither a git
command the replay runs nor a run has those variables, so a test that runs `git add -A` stages its
clone's files in its clone's index → AC-079.1 to AC-079.3; a test that leaves a folder of its clone without
write permission (mode 0500) leaves nothing behind either, since the folder the command made is removed
whatever a test left in it → AC-079.1 to AC-079.3
Tests: T-079.1 [integration], T-079.2 [integration], T-079.3 [integration], T-079.4 [integration], T-079.5 [integration], T-079.6 [integration], T-079.7 [integration], T-079.8 [integration], T-079.9 [integration]  (test-cases/error-replay.yaml)
Traces: UJ-07; cli:prd_error

### FR-080 Resolve a fix outside every adopted Boundary with a red run
Status: verified
Source: prd-toolkit/scripts/prd_error.py:170 @68d53f9
Flow: 1. read the flags → 2. read the entry, its class and the level → 3. check the test id and the paths
      the fix commit changes → 4. replay the line it would write → 5. write the line, or refuse and leave
      `errors.md` as it was
Acceptance (EARS):
- AC-080.1 When `prd_error.py resolve <prd_dir> <E-id> --commit <sha> --red-run <test id> --level <level>`
  is run on a `confirmed` entry of class `code bug`, with a level that is a row of the Levels table with
  Gate `build` and a One test command, a test id that holds no white space and does not start with `-`, a
  commit no path of which is covered by an area, and a replay (FR-077) of the line
  `fixed in <sha>, red run <test id> [<level>]` that holds, the error command shall write
  `Resolution: fixed in <sha>, red run <test id> [<level>]` into the entry, in place of its `Resolution:`
  line when it has one, leaving every other line of `errors.md` as it was; shall print the one stdout line
  `<E-id> resolved code bug`; and shall exit 0.
- AC-080.2 If `--red-run` is given with `--t`, `--version`, `--run` or `--not-a-defect`, or without
  `--commit` or without `--level`, or if `--level` is given without `--red-run`, the error command shall
  print the stderr line
  `prd_error: --red-run takes --commit and --level, and no --t, --version, --run or --not-a-defect`, leave
  `errors.md` byte for byte as it was and exit 2.
- AC-080.3 If `--red-run` is given with a `--commit` value that is not 7 to 40 lowercase hex digits, the
  error command shall print the stderr line
  `prd_error: commit must be 7 to 40 lowercase hex digits; got '<value>'`, leave `errors.md` byte for
  byte as it was and exit 2.
- AC-080.4 If the entry is not an entry, is already resolved or is not `confirmed`, the error command
  shall print the stderr line `refused: <E-id> is not an entry`, `refused: <E-id> is already resolved` or
  `refused: <E-id> is not confirmed`, as `resolve` refuses the other forms, leave `errors.md` byte for
  byte as it was and exit 1.
- AC-080.5 If the entry's class is not `code bug`, the error command shall print the stderr line
  `refused: <E-id> is classed <class>; a red run resolves a code bug only`, leave `errors.md` byte for
  byte as it was and exit 1.
- AC-080.6 If the level is not a row of the Levels table, has Gate `deploy`, or has no One test command,
  the error command shall print the stderr line `refused: <level> is not a level of testing.md`,
  `refused: <level> is a deploy-gate level`, or
  `refused: <level> has no One test command; add the One test column to testing.md Levels through /prd-toolkit:prd-change`,
  leave `errors.md` byte for byte as it was and exit 1.
- AC-080.7 If the test id holds white space or starts with `-`, the error command shall print the stderr
  line `refused: the test id must hold no white space and must not start with -`, leave `errors.md` byte
  for byte as it was and exit 1.
- AC-080.8 If the PRD has no adoption map, the error command shall print the stderr line
  `refused: the PRD has no adoption map, so every path is covered; resolve with a regression T-id`; and if
  `<sha>` names one commit that has a parent and a path it changes is covered by an area, the stderr line
  `refused: <sha> changes <path>, which area <area> covers; resolve with a regression T-id` for the first
  such path; in either case it shall leave `errors.md` byte for byte as it was and exit 1.
- AC-080.9 If the replay of the line it would write does not hold, the error command shall print each of
  the replay's findings as its own stderr line `refused: <finding>`, in the replay's order, leave
  `errors.md` byte for byte as it was and exit 1.
- AC-080.10 The error command shall make the refusals of `resolve --red-run` in this order and print only
  the first that matches: the flags (AC-080.2, AC-080.3); the entry (AC-080.4); its class (AC-080.5); the
  level, as not a level, then a deploy-gate level, then no One test command (AC-080.6); the test id
  (AC-080.7); the adoption map, then the paths the commit changes (AC-080.8); and last the replay
  (AC-080.9), with the level's timeout.
Errors: -
Edge cases: `--red-run=-x` gives a test id that starts with `-`, since `--red-run -x` reads as an option →
AC-080.7; a One test program that cannot start gives the replay's finding, so the refusal → AC-080.9,
AC-078.14; a `<sha>` that names no commit, or one with no parent, has no paths to check, so the replay's
finding is the refusal → AC-080.8, AC-080.9; a path in the PRD folder or in `.prd-toolkit/` is covered by
no area → AC-080.8; a refused write never leaves a half-written line → AC-080.2 to AC-080.9; the write
goes through the lint guard every `resolve` passes, as before → AC-080.1
Tests: T-080.1 [integration], T-080.2 [integration], T-080.3 [integration], T-080.4 [integration], T-080.5 [integration], T-080.6 [integration], T-080.7 [integration], T-080.8 [integration], T-080.9 [integration], T-080.10 [integration], T-080.11 [integration], T-080.12 [integration], T-080.13 [integration], T-080.14 [integration], T-080.15 [integration], T-080.16 [integration]  (test-cases/error-replay.yaml)
Traces: UJ-07; cli:prd_error

### FR-081 Check a red run, and the older forms as before
Status: verified
Source: prd-toolkit/scripts/prdlint/errors.py:364 @54b79d76
Flow: 1. `prd error check` finds the Resolution lines added in its range → 2. a red run is checked
      against the PRD at the range's head, with no run → 3. the three older forms are checked as before
      → 4. a CI run, which `resolve --ci-run` writes, is checked for its class and its version
Acceptance (EARS):
- AC-081.1 When `prd_error.py check <prd_dir> <base>..<head>` reads a red run added in its range, it shall
  make no run, and shall print `errors.md: <E-id>: commit <sha> is not an ancestor of HEAD` when `<sha>`
  is not an ancestor of `<head>`; `errors.md: <E-id>: the PRD has no adoption map, so every path is covered`
  when the PRD at `<head>` has no adoption map; `errors.md: <E-id>: commit <sha> changes <path>, which area <area> covers`
  for the first path the commit changes that an area of the PRD at `<head>` covers; and
  `errors.md: <E-id>: <level> is not a level of testing.md` when the level is not a row of the Levels
  table of the PRD at `<head>`; each a line of stdout, in that order, and it shall exit 1 when it prints
  any line.
- AC-081.2 If a Resolution line added in the range is none of the six forms, the check command shall
  print `errors.md: <E-id>: resolution is not one of the six forms`, the line that takes the place of
  `errors.md: <E-id>: resolution is not one of the five forms`, and exit 1.
- AC-081.3 When `prd_error.py check <prd_dir> <base>..<head>` reads a Resolution line added in its range,
  of an entry that holds a `Confirmed:` line, the check command shall make no run and shall print: for a
  fix with a T-id whose T-id has no test case in the PRD at `<head>`, the stdout line
  `errors.md: <E-id>: <T-id> has no test case`; for an environment run `-, PRD <X.Y.Z>, run <run id>`
  whose run id has no deploy run log, the stdout line
  `errors.md: <E-id>: run <run id> has no log in <folder>`, where `<folder>` is the absolute path, with
  symbolic links resolved, of the folder `prd-toolkit/deploys` in the repository's git common folder;
  nothing for not a defect; and nothing for a fix with a T-id whose T-id has a test case in the PRD at
  `<head>`, is cited by a file under a test root and is not marked `known-failing` on the entry, whose
  `<X.Y.Z>` has a section 14 row and is not above the PRD's version at `<head>`, and whose commit is an
  ancestor of `<head>`; and it shall exit 1 when it prints a line, else 0.
- AC-081.4 When `prd_error.py resolve <prd_dir> <E-id>` is run on a `confirmed` entry with
  `--t <T-id> --version <X.Y.Z> --commit <sha>`, the error command shall write the line
  `Resolution: <T-id> [<level>], PRD <X.Y.Z>, fixed in <sha>`, `<level>` being the `level:` of the T-id's
  test case; with `--t <T-id> --version <X.Y.Z> --run <run id>`, the line
  `Resolution: <T-id>, PRD <X.Y.Z>, run <run id>`; and with `--not-a-defect <why>` alone, where `<why>`
  holds no line break and no two white-space characters in a row, the line
  `Resolution: not a defect: <why>`; each in place of the entry's `Resolution:` line when it has one,
  leaving every other line of `errors.md` as it was; and in each case it shall print the one stdout line
  `<E-id> resolved <class>`, `<class>` being the entry's Classification, make no run and exit 0.
- AC-081.5 The help catalogue the toolkit ships shall name, in the `rules` of its entry `kind.E`, the red
  run `fixed in <commit>, red run <test id> [<level>]` (code bug) as a form of resolution, beside the other
  three.
- AC-081.6 When `prd_error.py resolve <prd_dir> <E-id> --ci-run <url> --version <X.Y.Z>` is run on a
  `confirmed` entry of class `environment` or `standard`, where `<url>` starts with `http://` or `https://`
  and holds no white space and `<X.Y.Z>` is three whole numbers joined by `.`, the error command shall
  write the line `Resolution: -, PRD <X.Y.Z>, CI run <url>` in place of the entry's `Resolution:` line
  when it has one, leaving every other line of `errors.md` as it was; shall print the one stdout line
  `<E-id> resolved <class>`, `<class>` being the entry's Classification; shall make no run; and shall exit
  0.
- AC-081.7 If `--ci-run` is given, and AC-080.2 does not apply, the error command shall print one stderr
  line, leave `errors.md` byte for byte as it was and exit 2: when `--ci-run` is given with `--t`,
  `--commit`, `--run`, `--not-a-defect` or `--level`, or without `--version`, the line
  `prd_error: --ci-run takes --version, and no --t, --commit, --run, --red-run, --level or --not-a-defect`;
  else, when `<url>` does not start with `http://` or `https://` or holds white space, the line
  `prd_error: --ci-run must start with http:// or https:// and hold no white space; got '<url>'`; else,
  when `<X.Y.Z>` is not three whole numbers joined by `.`, the line
  `prd_error: version must be X.Y.Z; got '<X.Y.Z>'`, each `<…>` the value as given.
- AC-081.8 If `resolve --ci-run` passes AC-081.7 and the entry is not an entry, is already resolved or is
  not `confirmed`, the error command shall print the stderr line `refused: <E-id> is not an entry`,
  `refused: <E-id> is already resolved` or `refused: <E-id> is not confirmed`, as `resolve` refuses the
  other forms; else, if the entry's class is neither `environment` nor `standard`, the stderr line
  `refused: <E-id> is classed <class>; a CI run resolves an environment or standard entry only`; in each
  case it shall leave `errors.md` byte for byte as it was and exit 1.
- AC-081.9 When `prd_error.py check <prd_dir> <base>..<head>` reads a CI run added in its range, of an
  entry that holds a `Confirmed:` line, the check command shall make no run, and shall print, each a line
  of stdout in this order:
  `errors.md: <E-id>: a CI run resolves an environment or standard entry only` when the entry's class is
  neither `environment` nor `standard`; then
  `errors.md: <E-id>: PRD <X.Y.Z> is above the PRD version <version>` when `<X.Y.Z>` is above `<version>`,
  the PRD's version at `<head>`, and otherwise `errors.md: <E-id>: PRD <X.Y.Z> has no changelog row` when
  `<X.Y.Z>` has no section 14 row in the PRD at `<head>`; and it shall exit 1 when it prints a line,
  else 0, whether or not the repository holds a deploy run log.
- AC-081.10 The help catalogue the toolkit ships shall name, in the `rules` of its entry `kind.E`, the CI
  run `-, PRD <X.Y.Z>, CI run <url>` (environment, standard) as a form of resolution, beside the forms
  AC-081.5 names.
Errors: -
Edge cases: a red run whose `<sha>` names no commit gets the ancestor line alone, since it has no paths →
AC-081.1; a deploy-gate level or a level with no One test command is not a check finding: `resolve`
refuses it → AC-081.1; an older vendored copy reports a red run as none of the three forms it knows, so a
repository re-vendors before its ledger holds one; an older vendored copy reports a CI run as none of the
four forms, so a repository re-vendors before its ledger holds one → AC-081.2; the replay skips a CI run
as an environment run, since it is one → AC-078.3; `resolve --run` still takes any run id, and only a
deploy run's id passes the check → AC-081.3; the forge is named by the address, so no forge list is kept
→ AC-081.6
Tests: T-081.1 [integration], T-081.2 [integration], T-081.3 [integration], T-081.4 [integration], T-081.5 [integration], T-081.6 [integration], T-081.7 [integration], T-081.8 [integration], T-081.9 [integration], T-081.10 [integration], T-081.11 [integration], T-081.12 [integration], T-081.13 [integration], T-081.14 [integration], T-081.15 [integration], T-081.16 [integration], T-081.17 [integration], T-081.18 [integration], T-081.19 [integration], T-081.20 [integration], T-081.21 [integration], T-081.22 [integration], T-081.23 [integration], T-081.24 [integration], T-081.25 [integration], T-081.26 [integration]  (test-cases/error-replay.yaml)
Traces: UJ-07; cli:prd_error

### FR-322 Resolve, replay and check a fix proven by trace
Status: verified
Source: prd-toolkit/scripts/prd_error.py:69 @4254c894
Flow: 1. read the flags → 2. read the entry and its class → 3. check the paths the fix commit changes →
      4. replay the line it would write: a trace run on `<sha>^`, then one on `<sha>` → 5. write the line,
      or refuse and leave `errors.md` as it was → 6. `prd error replay` makes the same two runs, and
      `prd error check` reads the line with no run
Acceptance (EARS):
- AC-322.1 When `prd_error.py resolve <prd_dir> <E-id> --trace --commit <sha> --version <X.Y.Z>` is run on
  a `confirmed` entry of class `code bug`, with a commit every path of which lies under a test root, and a
  replay (AC-322.7) of the line `trace, PRD <X.Y.Z>, fixed in <sha>` that holds, the error command shall
  write `Resolution: trace, PRD <X.Y.Z>, fixed in <sha>` into the entry, in place of its `Resolution:` line
  when it has one, leaving every other line of `errors.md` as it was; shall print the one stdout line
  `<E-id> resolved code bug`; and shall exit 0.
- AC-322.2 If `--trace` is given, and neither AC-080.2 nor AC-081.7 applies, the error command shall print
  one stderr line, leave `errors.md` byte for byte as it was and exit 2: when `--trace` is given with
  `--t`, `--run`, `--red-run`, `--level`, `--ci-run` or `--not-a-defect`, or without `--commit` or without
  `--version`, the line
  `prd_error: --trace takes --commit and --version, and no --t, --run, --red-run, --level, --ci-run or --not-a-defect`;
  else, when the `--commit` value is not 7 to 40 lowercase hex digits, the line
  `prd_error: commit must be 7 to 40 lowercase hex digits; got '<value>'`; else, when `<X.Y.Z>` is not
  three whole numbers joined by `.`, the line `prd_error: version must be X.Y.Z; got '<X.Y.Z>'`, each
  `<…>` the value as given.
- AC-322.3 If `resolve --trace` passes AC-322.2 and the entry is not an entry, is already resolved or is
  not `confirmed`, the error command shall print the stderr line `refused: <E-id> is not an entry`,
  `refused: <E-id> is already resolved` or `refused: <E-id> is not confirmed`, as `resolve` refuses the
  other forms; else, if the entry's class is not `code bug`, the stderr line
  `refused: <E-id> is classed <class>; a trace fix resolves a code bug only`; in each case it shall leave
  `errors.md` byte for byte as it was and exit 1.
- AC-322.4 If `<sha>` names one commit that has a parent and a path it changes lies under no test root,
  the error command shall print the stderr line
  `refused: <sha> changes <path>, which lies under no test root; a trace fix changes tests only` for the
  first such path, leave `errors.md` byte for byte as it was and exit 1.
- AC-322.5 If the replay of the line it would write does not hold, the error command shall print each of
  the replay's findings as its own stderr line `refused: <finding>`, in the replay's order, leave
  `errors.md` byte for byte as it was and exit 1.
- AC-322.6 The error command shall make the refusals of `resolve --trace` in this order and print only the
  first that matches: the flags (AC-322.2); the entry, then its class (AC-322.3); the paths the commit
  changes (AC-322.4); and last the replay (AC-322.5), with a timeout of 600 seconds for each trace run.
- AC-322.7 When `prd_error.py replay <prd_dir> <E-id>` is run on an entry whose Resolution line is a trace
  fix and whose `<sha>` names one commit that has a parent, the error command shall make two trace runs:
  one in a clone of `<sha>^` as committed, then one in a clone of `<sha>` as committed.
- AC-322.8 When the trace run on `<sha>^` prints a stale citation and the trace run on `<sha>` passes, the
  error command shall print the one stdout line `<E-id>: trace fails on <sha>^ and passes on <sha>` and
  exit 0.
- AC-322.9 If the trace run on `<sha>^` prints no stale citation, the error command shall print the
  finding `<E-id>: trace finds no stale citation on <sha>^; <sha> did not turn it green`; if the trace run
  on `<sha>` fails, it shall print the finding `<E-id>: trace fails on <sha>: <line>` for each line that
  run prints on stdout, in its order, or the one finding `<E-id>: trace fails on <sha>: exit <code>` when
  it prints none; and on any of them it shall exit 1.
- AC-322.10 When the replay of a trace fix is run with `--json`, the error command shall print the
  document of AC-078.11 with the subject `trace`, and with each run's `argument` the PRD folder's path
  from the repository root, the one argument its trace run is given.
- AC-322.11 When `prd_error.py check <prd_dir> <base>..<head>` reads a trace fix added in its range, of an
  entry that holds a `Confirmed:` line, the check command shall make no run, and shall print, each a line
  of stdout in this order: `errors.md: <E-id>: a trace fix resolves a code bug only` when the entry's
  class is not `code bug`; `errors.md: <E-id>: commit <sha> is not an ancestor of HEAD` when `<sha>` is
  not an ancestor of `<head>`; `errors.md: <E-id>: PRD <X.Y.Z> is above the PRD version <version>` when
  `<X.Y.Z>` is above `<version>`, the PRD's version at `<head>`, and otherwise
  `errors.md: <E-id>: PRD <X.Y.Z> has no changelog row` when `<X.Y.Z>` has no section 14 row in the PRD at
  `<head>`; and `errors.md: <E-id>: commit <sha> changes <path>, which lies under no test root` for the
  first path the commit changes that lies under no test root of `testing.md` at `<head>`, when `<sha>`
  names one commit that has a parent; and it shall exit 1 when it prints a line, else 0.
- AC-322.12 The help catalogue the toolkit ships shall name, in the `rules` of its entry `kind.E`, the trace
  fix `trace, PRD <X.Y.Z>, fixed in <commit>` (code bug) as a form of resolution, beside the forms AC-081.5
  and AC-081.10 name.
Errors: -
Edge cases: a removal round's commit deletes tests only, so every path it changes lies under a test root →
AC-322.4; a commit that also changes code is refused, since trace cannot tell a code fix from a removal →
AC-322.4; a removal that leaves another stale citation, or a live T-id that the removed test was the only
one to cite, fails trace on `<sha>`, so the proof does not hold → AC-322.9; a `<sha>^` whose trace fails
only on other rules shows no stale citation → AC-322.9; the trace that runs is the replaying toolkit's
own, never the copy vendored in `<sha>`, so an older commit replays under the same rules → Words used
below; a `<sha>` that names no commit, or one with no parent, has no paths to check, so the replay's
finding is the refusal → AC-322.4, AC-322.5, AC-078.6; the version is the PRD version the removal was
made under, which `check` reads as it reads a CI run's → AC-322.11; an older vendored copy reports a trace
fix as none of the four forms it knows, so a repository re-vendors before its ledger holds one →
AC-081.2; the replay leaves nothing behind, as FR-079 says of every run → AC-079.1, AC-079.2
Tests: T-322.1 [integration], T-322.2 [integration], T-322.3 [integration], T-322.4 [integration], T-322.5 [integration], T-322.6 [integration], T-322.7 [integration], T-322.8 [integration], T-322.9 [integration], T-322.10 [integration], T-322.11 [integration], T-322.12 [integration], T-322.13 [integration], T-322.14 [integration], T-322.15 [integration], T-322.16 [integration], T-322.17 [integration], T-322.18 [integration], T-322.19 [integration], T-322.20 [integration], T-322.21 [integration]  (test-cases/error-replay.yaml)
Traces: UJ-07; cli:prd_error; cli:prd_help

### FR-508 Resolve, replay and check a corrected test case proven by one run
Status: verified
Source: prd-toolkit/scripts/prd_error.py:71 @d2cf21ff
Flow: 1. read the flags → 2. read the entry and its class → 3. read the T-id's test case and its level →
      4. check the paths the fix commit changes → 5. replay the line it would write: one run per cited file
      on `<sha>`, none on `<sha>^` → 6. write the line, or refuse and leave `errors.md` as it was →
      7. `prd error replay` makes the same runs, and `prd error check` reads the line with no run
Acceptance (EARS):
- AC-508.1 When `prd_error.py resolve <prd_dir> <E-id> --test-correction --t <T-id> --version <X.Y.Z> --commit <sha>`
  is run on a `confirmed` entry of class `invalid requirement`, with a T-id whose test case has a `level:`
  that is a row of the Levels table with Gate `build` and a One test command, a commit every path of which
  lies under a test root, and a replay (AC-508.8) of the line
  `<T-id> [<level>], PRD <X.Y.Z>, test corrected in <sha>` that holds, `<level>` being the `level:` of the
  T-id's test case, the error command shall write
  `Resolution: <T-id> [<level>], PRD <X.Y.Z>, test corrected in <sha>` into the entry, in place of its
  `Resolution:` line when it has one, leaving every other line of `errors.md` as it was; shall print the
  one stdout line `<E-id> resolved invalid requirement`; and shall exit 0.
- AC-508.2 If `--test-correction` is given, and none of AC-080.2, AC-081.7 and AC-322.2 applies, the error
  command shall print one stderr line, leave `errors.md` byte for byte as it was and exit 2: when
  `--test-correction` is given with `--run`, `--red-run`, `--level`, `--ci-run`, `--trace` or
  `--not-a-defect`, or without `--t`, without `--commit` or without `--version`, the line
  `prd_error: --test-correction takes --t, --commit and --version, and no --run, --red-run, --level, --ci-run, --trace or --not-a-defect`;
  else, when `<T-id>` is not `T-`, three digits, `.` and digits, the line `prd_error: not a T-id: '<T-id>'`;
  else, when the `--commit` value is not 7 to 40 lowercase hex digits, the line
  `prd_error: commit must be 7 to 40 lowercase hex digits; got '<value>'`; else, when `<X.Y.Z>` is not
  three whole numbers joined by `.`, the line `prd_error: version must be X.Y.Z; got '<X.Y.Z>'`, each
  `<…>` the value as given.
- AC-508.3 If `resolve --test-correction` passes AC-508.2 and the entry is not an entry, is already
  resolved or is not `confirmed`, the error command shall print the stderr line
  `refused: <E-id> is not an entry`, `refused: <E-id> is already resolved` or
  `refused: <E-id> is not confirmed`, as `resolve` refuses the other forms; else, if the entry's class is
  not `invalid requirement`, the stderr line
  `refused: <E-id> is classed <class>; a test correction resolves an invalid requirement only`; in each
  case it shall leave `errors.md` byte for byte as it was and exit 1.
- AC-508.4 If `resolve --test-correction` passes AC-508.3 and no test case of the PRD has the T-id, the
  error command shall print the stderr line `refused: <T-id> has no test case`; else, if its test case has
  no `level:`, the line `refused: <T-id> has no level in its test case`; else, if that level is not a row of
  the Levels table, has Gate `deploy`, or has no One test command, the line AC-080.6 gives for it; in each
  case it shall leave `errors.md` byte for byte as it was and exit 1.
- AC-508.5 If `<sha>` names one commit that has a parent and a path it changes lies under no test root,
  the error command shall print the stderr line
  `refused: <sha> changes <path>, which lies under no test root; a test correction changes tests only` for
  the first such path, leave `errors.md` byte for byte as it was and exit 1.
- AC-508.6 If the replay of the line it would write does not hold, the error command shall print each of
  the replay's findings as its own stderr line `refused: <finding>`, in the replay's order, leave
  `errors.md` byte for byte as it was and exit 1.
- AC-508.7 The error command shall make the refusals of `resolve --test-correction` in this order and
  print only the first that matches: the flags (AC-508.2); the entry, then its class (AC-508.3); the T-id's
  test case, then its level (AC-508.4); the paths the commit changes (AC-508.5); and last the replay
  (AC-508.6), with the level's timeout.
- AC-508.8 When `prd_error.py replay <prd_dir> <E-id>` is run on an entry whose Resolution line is a test
  correction, whose level is a row of the Levels table with Gate `build` and a One test command, and whose
  `<sha>` names one commit that has a parent, every path of which lies under a test root, the error command
  shall take as the cited files each file under a test root, in the tree of `<sha>`, whose text cites the
  T-id, and shall make one run per cited file, in the sorted order of their paths, with the argument
  AC-353.2 gives the file as its one argument, in a clone of `<sha>` as committed; it shall make no run on
  `<sha>^`.
- AC-508.9 When every cited file passes on `<sha>`, the error command shall print the one stdout line
  `<E-id>: <T-id> passes on <sha>, which changes tests only` and exit 0.
- AC-508.10 When the checks AC-078.7 makes pass for a test correction, the error command shall make these
  checks in this order, report only the first that matches, make no run and exit 1: a path `<sha>`
  changes lies under no test root, the finding `<E-id>: <sha> changes <path>, which lies under no test root`
  for the first such path; no file under a test root of the tree of `<sha>` cites the T-id, the finding
  `<E-id>: <T-id> is cited by no test in <sha>`; a file under a test root of that tree has a line that tags
  the T-id known-failing on the entry's E-id, the finding
  `<E-id>: <T-id> is tagged known-failing on <E-id> in <sha>`.
- AC-508.11 If a cited file fails on `<sha>`, the error command shall print the finding
  `<E-id>: <T-id> fails on <sha>: <file>` for that file, `<file>` its path from the repository root, one
  stdout line per such file in argument order, and exit 1; a run that times out or cannot start gives the
  finding AC-078.9 or AC-078.14 gives, `<commit>` being `<sha>`.
- AC-508.12 When the replay of a test correction is run with `--json`, the error command shall print the
  document of AC-078.11 with the subject the T-id, and with each run's `when` `after`.
- AC-508.13 When `prd_error.py check <prd_dir> <base>..<head>` reads a test correction added in its range,
  of an entry that holds a `Confirmed:` line, the check command shall make no run, and shall print, each a
  line of stdout in this order: `errors.md: <E-id>: a test correction resolves an invalid requirement only`
  when the entry's class is not `invalid requirement`; `errors.md: <E-id>: <T-id> has no test case` when the
  T-id has no test case in the PRD at `<head>`; `errors.md: <E-id>: commit <sha> is not an ancestor of HEAD`
  when `<sha>` is not an ancestor of `<head>`;
  `errors.md: <E-id>: PRD <X.Y.Z> is above the PRD version <version>` when `<X.Y.Z>` is above `<version>`,
  the PRD's version at `<head>`, and otherwise `errors.md: <E-id>: PRD <X.Y.Z> has no changelog row` when
  `<X.Y.Z>` has no section 14 row in the PRD at `<head>`; and
  `errors.md: <E-id>: commit <sha> changes <path>, which lies under no test root` for the first path the
  commit changes that lies under no test root of `testing.md` at `<head>`, when `<sha>` names one commit
  that has a parent; and it shall exit 1 when it prints a line, else 0.
- AC-508.14 The help catalogue the toolkit ships shall name, in the `rules` of its entry `kind.E`, the test
  correction `<T-id> [<level>], PRD <X.Y.Z>, test corrected in <commit>` (invalid requirement) as a form of
  resolution, beside the forms AC-081.5, AC-081.10 and AC-322.12 name.
Errors: -
Edge cases: a test case corrected to match its own unchanged AC changes no code, so the fix commit changes
only tests and its test, the corrected one, can only pass or fail on both `<sha>^` and `<sha>`: a run on
`<sha>^` would prove nothing, so none is made (E-190) → AC-508.8; a commit that also changes code is
refused, since a code fix is proven by a run before it, with `--t` and `--commit` → AC-508.5; a test still
tagged known-failing passes while it fails, so it proves nothing → AC-508.10; `--test-correction` with
`--not-a-defect` gets this form's usage line, as `--trace` does → AC-508.2; a `<sha>` that names no commit,
or one with no parent, has no paths to check, so the replay's finding is the refusal → AC-508.5, AC-508.6,
AC-078.6; the version is the PRD version the correction was made under, which `check` reads as it reads a
trace fix's → AC-508.13; an older vendored copy reports a test correction as none of the five forms it
knows, so a repository re-vendors before its ledger holds one → AC-081.2; the replay leaves nothing behind,
as FR-079 says of every run → AC-079.1, AC-079.2
Tests: T-508.1 [integration], T-508.2 [integration], T-508.3 [integration], T-508.4 [integration], T-508.5 [integration], T-508.6 [integration], T-508.7 [integration], T-508.8 [integration], T-508.9 [integration], T-508.10 [integration], T-508.11 [integration], T-508.12 [integration], T-508.13 [integration], T-508.14 [integration], T-508.15 [integration], T-508.16 [integration], T-508.17 [integration], T-508.18 [integration], T-508.19 [integration], T-508.20 [integration], T-508.21 [integration], T-508.22 [integration], T-508.23 [integration]  (test-cases/error-replay.yaml)
Traces: UJ-07; cli:prd_error; cli:prd_help; E-190

### FR-353 Name the argument a One test command takes
Status: verified
Source: prd-toolkit/scripts/prdlint/model.py:995 @9e7a1a5e
Flow: 1. load testing.md → 2. find the Levels table's optional `One test argument` column by its header
      name, as `One test` and `Timeout` are found → 3. read each level's cell as its argument form, `path`
      or `name` → 4. a run of a cited file gives the One test command the file's path or its name → 5. lint
      reports a cell that is neither
Acceptance (EARS):
- AC-353.1 Where the Levels table of `testing.md` has a column whose header, the white space around it and
  its backticks removed, is `One test argument` in any letter case, the error command shall take as a
  level's argument form its cell in that column, the white space around it and its backticks removed, in
  lowercase, when that is `path` or `name`; and a level whose cell is empty or holds anything else, or any
  level of a Levels table with no such column, shall have the argument form `path`.
- AC-353.2 When a level's argument form is `name`, the error command shall give each run of a cited file
  (AC-076.1) the file's name as its one argument: the last part of the file's path from the repository
  root, after its last `/`, without the last `.` of that part and the text after it when that `.` is not
  the part's first character; and when the form is `path`, the file's path from the repository root.
- AC-353.3 If a level's One test argument cell, the white space around it and its backticks removed, is not
  empty and is not `path` or `name` in any letter case, the lint command shall report `runbook-tests` at
  that level's row in `testing.md` with `level '<level>': One test argument '<cell>' is not path or name`,
  where `<cell>` is the cell with the white space around it removed.
Errors: -
Edge cases: `name` fits a One test command that selects a test by its class or test name, such as an
XCTest harness whose argument is `<Class>` and whose test files are named after their classes; `path`, the
default, keeps every Levels table without the column as it was → AC-353.1; a file `tests/a.b/test_x.py`
is named `test_x`, a file `tests/.hidden` keeps the name `.hidden`, and a file with no `.` keeps its whole
name → AC-353.2; two cited files with the same name in two folders give their runs the same argument →
AC-353.2; a red run passes its test id as it was given, whatever the argument form → AC-077.1; the replay
cannot tell a run that selects no test from one that passes, so a One test command that exits 0 when its
argument selects no test leaves a real fix unproven (E-139): the harness, not the replay, must exit other
than 0 then → AC-076.3; the cell of a level with no One test command changes nothing → AC-353.1; the
finding belongs to the rule `runbook-tests`, so the rule count stays the same → AC-353.3
Tests: T-353.1 [integration], T-353.2 [integration], T-353.3 [integration], T-353.4 [integration]  (test-cases/error-replay.yaml)
Traces: UJ-07; cli:prd_error; cli:prd_lint; testing.md Levels; E-139
