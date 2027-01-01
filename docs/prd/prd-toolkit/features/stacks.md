<!-- Format: references/prd-format.md, "Requirement blocks". -->

# stacks: the languages a PRD configures

A PRD may configure more than one language for its areas. Each configured language is a stack, written as one
file `stacks/<stack>.md` in the PRD folder: its profile, what its build yields, the areas it is a second language
for, what supplies each thing those areas need of the language (FR-601), and what it has built. This area is the library that reads those files (`prd-toolkit/scripts/prdlint/stacks.py`)
and the lint rule that checks them (`prd-toolkit/scripts/prdlint/rules/stacks.py`). The rule is registered as
`stacks`, with the severity `error` and a description (FR-038). The same build makes the edit this area needs in the
PRD loader (`prdlint/model.py`, lint-cli), which reads section 1's `- Main stack:` line and the stack part of a
`Target:` line; what that edit does is stated here and in FR-065. A PRD that has stacks is a format-3 PRD (FR-568).
The scripts know the name of no language: a stack is a name and a file. A requirement's digest, its status in a stack
and the Stacks part of the status report are stated here too (FR-575 to FR-577), and so are the variants a PRD offers,
what blocks one and the Variants part of the status report (FR-578 to FR-580); and so is the context pack for a
stack (FR-581, FR-594). What a build in a stack reads is stated here as well: the Levels table that names a stack's
test commands (FR-582), the Profile lines a build reads (FR-583), which stacks build an area and with which
commands and test roots (FR-584), the `stacks:` key that makes a test case one stack's (FR-585), and what the
test cases must cover for a stack that has levels (FR-586).

The stacks command (`prd-toolkit/scripts/prd_stacks.py`, through the launcher `prd stacks`) keeps the books of a
build in a stack, so that no agent works out a digest or types a Built row. It names the tools a stack lacks or has
too old, finding and running a project's programs through `prd-toolkit/scripts/prdlint/projectrun.py` (FR-589), the requirements a stack has still to build (FR-590) and the test cases in force for it (FR-591), writes
Built rows (FR-592), prints a digest (FR-593), says whether a build may start (FR-598) and runs a stack's tests at one level
(FR-599), which is what a CI job of a second stack calls (AC-114.5); FR-588 states what its seven commands take and
refuse.

Words used below.

- A **stack name** is a lowercase letter followed by any number of lowercase letters, digits and hyphens
  (`^[a-z][a-z0-9-]*$`).
- The PRD **has a stacks folder** when its folder `stacks/` holds one or more entries whose name does not start
  with `.`.
- A **stack file** is a regular file directly in `stacks/` whose name is a stack name followed by `.md`; that name
  is the file's stack name, and the PRD **configures** that stack.
- The **Main stack line** is the first line of section 1 of `prd.md` that starts `- Main stack:`; its text is what
  follows the colon, with the white space around it removed. When that text is a stack name it is the **project's
  main stack**.
- An area's **main stack** is the stack part of its features file's `Target:` line, else the project's main stack
  (AC-570.1). The area `nfr` stands for the blocks of `nfr.md`.
- A **section** of a stack file runs from a level-2 heading line `## <title>` to the line before the next level-2
  heading line, or to the end of the file. A line inside a fenced code block is no heading, list or table line.
- A section's **table** starts at the section's first line that starts with `|`: the header line. The line after it
  is the delimiter line when it starts with `|` and each of its cells holds only `-`, `:` and white space. Each line
  that follows directly and starts with `|` is a **row**, up to the first line that does not. The cells of a line are
  the texts between its `|` characters, the white space around each removed; `\|` is a `|` inside a cell and never a
  separator. A row with fewer cells than the header has empty cells in their place, and a cell beyond the header's
  is not read. A header **is** `| A | B |` when its cells are `A` and `B`, in that order and with no other.
- A **code span** is the text between two backticks on one line.
- A **listed area** of a stack file is an area that a row of its Areas table names and whose main stack is not the
  file's own stack, when that row gives no finding of AC-573.2 or AC-573.4.
- A **born area** of a stack file is an area that a row of its Areas table names and whose main stack is the file's
  own stack, when the PRD folder holds no `adoption.md`, that stack is not the project's main stack, and the row
  gives no finding of AC-573.2 or AC-573.4. It is never a listed area: its row gives the area's Boundary in that
  stack and nothing else.
- A stack **builds** an area when it is the area's main stack or the area is a listed area of its file.
- A **need** is something an area's requirements rely on that the language must supply, such as reading YAML; a row
  of a stack file's Components table names one. An **entry** of the row's Areas cell is one of the texts between the
  cell's commas, the white space around it removed. An entry, and the Where cell of a row whose Answer is
  `component`, **names** the area it spells, with or without one pair of backticks around the whole name.
- A **component** is an area that a row whose Answer is `component` names in its Where cell. An area **relies on**
  that component when an entry of the row's Areas cell names the area.
- An **undeployed component** is a component whose main stack is not the project's main stack: it was born in another
  stack, and only that stack has code for it. A component whose main stack is the project's is none, whatever other
  stack builds it too.
- A cell, or the text of a Profile line, is **one simple command in backticks** by error-replay's definition for a
  One test cell, read for that cell or that text; its **words** are the words that definition splits it into.
- A stack **has levels** when the library gives it one or more levels (AC-582.8), and it **has a level** when
  those levels hold it.
- A Profile section's **`<Key>` line** is its first line of the form of AC-571.6 with that key, and the line's
  **text** is its `<text>`. An **entry** of a `Test roots` line is the text of one of its code spans, and the
  entry's **path** is that text with every leading `./` and every trailing `/` removed; a path's **parts** are its
  texts between `/` characters. One path is **inside** another when it starts with the other followed by `/`.
- A **test root of `testing.md`** is error-replay's test root, and its path is taken as an entry's is.
- A test case **applies** to a stack when `stacks.applies` answers `True` for them (AC-585.5).
- A stack **leaves out** a T-id of a block as AC-575.4 says, and a block's **Tests field** is the one of
  AC-575.5. **The pack's stack** is the stack AC-594.1 gives a context pack.
- The **stacks command** is `prd-toolkit/scripts/prd_stacks.py`. `<prd_dir>` is its PRD folder argument, and the
  **resolved folder** is that path made absolute, with its symbolic links followed. A **refusal line** is one line
  on stderr that starts `prd_stacks: `.
- A **checked tool** of a stack is a code span of its `Tools` line that holds two or more words, words being split at
  white space, and whose closing backtick is followed by one or more spaces and then `<version> or later`, with one
  space before and one after `or`, where the next character, if there is one, is no letter and no digit. `<version>`
  is one or more digits, or such runs of digits joined by single dots, and is the version the tool **needs**. Its
  **program** is its first word, as every tool's is (AC-583.9).
- The **toolkit's own Python environment** is the virtual environment whose interpreter runs the stacks command
  (`sys.prefix`, when it differs from `sys.base_prefix`).
- The **project's environment** is the one the stacks command was called in. When `PRD_CALLER_PATH` is set in the
  environment the command runs in, as the launcher sets it (FR-600), it is that environment with PATH set to the value of
  `PRD_CALLER_PATH`, with `VIRTUAL_ENV` set to the value of `PRD_CALLER_VIRTUAL_ENV`, or not set when that value is
  empty or not set, and without `PRD_CALLER_PATH` and `PRD_CALLER_VIRTUAL_ENV`: `uv run`, which the launcher execs, puts
  more than one directory of its own in front of the PATH (E-222). When `PRD_CALLER_PATH` is not set, as when the
  script is run without the launcher, it is the environment the command runs in, less each entry of PATH that names
  the `bin` directory of the toolkit's own Python environment, and less `VIRTUAL_ENV` when its value names that
  environment, both sides compared with their symbolic links followed.
- A stack **has built** something when a row of its Built table that the library reads (AC-576.1) is for a block that is
  not removed, or when a block that is not removed, of an area whose main stack the stack is, has a `Source:` line
  with text. A stack that is only behind has still built.
- A block's **Status word** is the first word of the text of its `Status:` line: `live` for
  `Status: live (since 1.0.0)`, `removed` for `Status: removed (since 2.0.0)` and `as-built` for `Status: as-built`.
- A block's **area** is the name of the features file that holds its heading, without `.md`, and `nfr` for a block
  of `nfr.md`.

A finding below names its file as every lint finding does (FR-002), and its line is a line of that file; line 0
stands for an entry that is not read.

### FR-569 The stacks folder, format 3 and the Main stack line
Status: verified
Source: prd-toolkit/scripts/prdlint/rules/stacks.py:13 @6df7dcbd
Acceptance (EARS):
- AC-569.1 If the PRD has a stacks folder and the `format` of its frontmatter is not `3`, the lint command shall
  report `stacks` at the frontmatter's `format:` line, or at line 1 of `prd.md` when the frontmatter holds no
  `format` key, with `stacks/ needs format: 3 in the frontmatter`.
- AC-569.2 If the `format` of the frontmatter is `3` and the PRD has no stacks folder, the lint command shall report
  `stacks` at the frontmatter's `format:` line with
  `format: 3 needs a stacks/ folder that holds a file stacks/<stack>.md for each stack`.
- AC-569.3 If the PRD has a stacks folder and section 1 holds no Main stack line, the lint command shall report
  `stacks` at the heading line of section 1, or at line 1 of `prd.md` when it has no section 1, with
  `stacks/ needs a '- Main stack: <stack>' line in section 1`.
- AC-569.4 If section 1 holds a Main stack line and the PRD has no stacks folder, the lint command shall report
  `stacks` at that line with `Main stack: needs a stacks/ folder`.
- AC-569.5 If the text of the Main stack line is not a stack name, the lint command shall report `stacks` at that
  line with `Main stack: must be a stack name: a lowercase letter, then lowercase letters, digits or hyphens`, and
  the PRD shall have no project's main stack.
- AC-569.6 If section 1 holds, after the Main stack line, another line that starts `- Main stack:`, the lint
  command shall report `stacks` at each such line with
  `Main stack: repeated (first at line <n>); one Main stack: line per PRD`, `<n>` the line of the Main stack line,
  and shall read nothing else from it.
- AC-569.7 The lint command shall report a `stacks` finding only where FR-569 to FR-574, FR-578, FR-582, FR-583,
  FR-585, FR-586 and FR-601 state one: a PRD that has no stacks folder, whose `format` is not `3`, that holds no Main stack
  line, whose `Target:` lines hold no stack part and whose test cases hold no `stacks` key gets none, whatever its
  `operations.md` holds (AC-578.7), and neither does a format-3 PRD whose section 1, stack files, Variants table
  and test cases give none of those findings.
Errors: -
Edge cases: a `format` newer than this toolkit reads gives the one `frontmatter` finding and no other (FR-020), so no `stacks` finding → AC-569.1; a format-3 PRD with no stacks folder and no Main stack line gets the finding of AC-569.2 alone, and one that also holds a Main stack line gets that of AC-569.4 beside it → AC-569.2, AC-569.4; the Main stack line is read in section 1 only, so the same text in another section is prose → AC-569.3; a `stacks/` folder that holds only entries whose name starts with `.`, such as `.DS_Store`, is no stacks folder → AC-571.2; a Main stack line that names a stack with no stack file is AC-570.2's
Tests: T-569.1 [integration], T-569.2 [integration], T-569.3 [integration], T-569.4 [integration], T-569.5 [integration], T-569.6 [integration], T-569.7 [integration], T-569.8 [integration], T-569.9 [integration]  (test-cases/stacks.yaml)
Traces: cli:prd_lint; FR-020; FR-568; `prdlint/model.py`

### FR-570 An area's main stack, and a stack that has no file
Status: approved
Source: prd-toolkit/scripts/prdlint/stacks.py:146 @6df7dcbd
Acceptance (EARS):
- AC-570.1 Where a features file's `Target:` line holds the part `stack <stack>`, `<stack>` a stack name, in the
  place AC-065.1 gives it, the PRD loader shall take that stack as the main stack of the file's area; an area whose
  `Target:` line holds no stack part, whose file holds no `Target:` line or whose `Target:` line is malformed
  (AC-065.2, AC-065.3), and the area `nfr`, shall have the project's main stack, and no main stack when the PRD has
  no project's main stack.
- AC-570.2 If the Main stack line of a PRD that has a stacks folder, or the stack part of a `Target:` line of any
  PRD, names a stack that the PRD does not configure, the lint command shall report `stacks` at that line with
  `stack <stack> has no file stacks/<stack>.md`, the stack's name in place of `<stack>`.
Errors: -
Edge cases: a stack part whose name is not a stack name makes the `Target:` line malformed, which is `pack-resolves`' to report (AC-065.3), and gives no `stacks` finding → AC-570.1; the library gives the project's main stack as `stacks.project_main(prd)` and an area's as `stacks.main_stack(prd, area)`, each a string or `None` → AC-570.1; a `Target:` line that names a stack in a PRD with no stacks folder is reported, since the stack has no file → AC-570.2; the Main stack line of a PRD with no stacks folder is AC-569.4's alone → AC-570.2; changing the main stack of an area that holds a `built`, `verified` or `live` block is a conversion, which the changing-prds skill refuses as it refuses a retarget; no script checks it
Tests: T-570.1 [unit], T-570.2 [integration], T-570.3 [integration], T-570.4 [integration], T-570.5 [integration]  (test-cases/stacks.yaml)
Traces: cli:prd_lint; FR-065; FR-501; `prdlint/model.py` _targets

### FR-571 A stack file's name, heading, sections and Profile
Status: verified
Source: prd-toolkit/scripts/prdlint/stacks.py:138 @02c4fc34
Acceptance (EARS):
- AC-571.1 If an entry directly in `stacks/`, whose name does not start with `.`, is not a stack file, the lint
  command shall report `stacks` at `stacks/<name>`, line 0, with
  `'<name>' is not a stack file; a stack file is stacks/<stack>.md, <stack> a lowercase letter, then lowercase letters, digits or hyphens`,
  `<name>` the entry's name, and shall give that entry no other `stacks` finding.
- AC-571.2 The lint command shall give no `stacks` finding for an entry of `stacks/` whose name starts with `.`,
  and shall not count it when it decides whether the PRD has a stacks folder.
- AC-571.3 If the first level-1 heading line of a stack file is not `# Stack: <stack>`, `<stack>` the file's stack
  name, the lint command shall report `stacks` at that heading line, or at line 1 of the file when it holds no
  level-1 heading line, with `heading must be '# Stack: <stack>'`, the file's stack name in place of `<stack>`.
- AC-571.4 If a stack file holds a level-2 heading line other than `## Profile`, `## Levels`, `## Deliverables`,
  `## Areas`, `## Components` and `## Built`, or holds one of those six a second time, the lint command shall report
  `stacks` at that heading line with `unexpected section '## <title>'`, and shall read the section under it as none
  of the six.
- AC-571.5 If a stack file holds no `## Profile` section, the lint command shall report `stacks` at line 1 of the
  file with `Profile needs a '- Language: <text>' line`; and if its Profile section holds no line that starts
  `- Language:`, the lint command shall report `stacks` at the `## Profile` heading line with the same message.
- AC-571.6 If a line of the Profile section that starts with `- ` is not `- <Key>: <text>`, the lint command shall
  report `stacks` at that line with `Profile line must be '- <Key>: <text>'`; `<Key>` is one or more characters, the
  first a capital letter of `A` to `Z` and none a `:`, followed by `: `, and `<text>` is one or more characters that
  are not all white space.
- AC-571.7 If a line of the Profile section that has the form of AC-571.6 holds the key of an earlier such line, the
  lint command shall report `stacks` at the later line with `Profile: <Key>: repeated (first at line <n>)`, `<n>`
  the line of the first one.
Errors: -
Edge cases: `stacks/README.md` and `stacks/Go.md` are entries that are not stack files, and so is a folder in `stacks/`, whose contents the rule does not read → AC-571.1; the rule takes an entry's name as the folder lists it, so on a file system that ignores case `Go.md` is still no stack file, and a stack `go` then has no file → AC-571.1; a stack file is a Markdown file of the PRD folder, so the loader reads it and the prose rules check it as they check any other (FR-026); the six sections may come in any order, and `## Levels`, `## Deliverables`, `## Areas`, `## Components` and `## Built` may each be absent → AC-571.4; the Profile keys the format reference names are `Language`, `Tools`, `Subject`, `Build`, `Test roots`, `Runner setup`, `Code` and `Libraries`, and this requirement checks the form of every key and the presence of `Language` only, while FR-583 states what is checked in five of them: any other key of that form is accepted, and what a key's text means is read by the commands that build in a stack → AC-571.6; a line of the Profile section that does not start with `- ` is prose and is not checked → AC-571.6; a line `- Language:` with no text gives the finding of AC-571.6 and not that of AC-571.5 → AC-571.5
Tests: T-571.1 [integration], T-571.2 [integration], T-571.3 [integration], T-571.4 [integration], T-571.5 [integration], T-571.6 [integration], T-571.7 [integration], T-571.8 [integration], T-571.9 [integration], T-571.10 [integration], T-571.11 [integration], T-571.12 [integration], T-571.13 [integration]  (test-cases/stacks.yaml)
Traces: cli:prd_lint; FR-569; FR-026

### FR-572 A stack file's Deliverables table
Status: verified
Source: prd-toolkit/scripts/prdlint/stacks.py:515 @72c0c76e
Acceptance (EARS):
- AC-572.1 If a stack file's `## Deliverables` section holds a table whose header is not
  `| Deliverable | Step | Output | Runs on |`, or holds no table, the lint command shall report `stacks` at the
  header line, or at the section's heading line when it holds no table, with
  `Deliverables header must be '| Deliverable | Step | Output | Runs on |'`, and shall read no row of that section.
- AC-572.2 If the Deliverable cell of a row is not a stack name in form, the lint command shall report `stacks` at
  that row with
  `deliverable '<cell>' is not a name: a lowercase letter, then lowercase letters, digits or hyphens`, and shall
  give the row no other finding.
- AC-572.3 If the Deliverable cell of a row equals that of an earlier row of the table, the lint command shall
  report `stacks` at the later row with `deliverable '<name>' appears twice`, and shall give the row no other
  finding.
- AC-572.4 If the Step cell of a row is neither `none` nor exactly one code span with nothing before or after it,
  the lint command shall report `stacks` at that row with
  `deliverable <name>: Step must be one backticked command or none; got '<cell>'`.
- AC-572.5 If the Output cell of a row is not exactly one code span with nothing before or after it, the lint
  command shall report `stacks` at that row with
  `deliverable <name>: Output must be one backticked path or glob; got '<cell>'`.
- AC-572.6 Where a stack file holds no `## Deliverables` section, the library shall give that stack exactly one
  deliverable, named `code`, with no step; and where it holds one, the library shall give the stack one deliverable
  per row that gives no finding, by its name, with its step (the command inside the code span, or no step for
  `none`), its output (the text inside the code span) and its Runs on cell.
Errors: -
Edge cases: the Runs on cell is prose and is not checked, empty included → AC-572.5; a command that holds a `|` writes it `\|` in its cell → AC-572.4; a section whose table has a header and no row gives the stack no deliverable, which is no finding → AC-572.6; `stacks.load(prd)` returns the stacks the PRD configures, by name, and the findings of FR-571 to FR-574 and FR-601 for them; each stack holds its name, its profile (key to text), its deliverables (name to deliverable), its areas (listed area to its Boundary globs), its Built rows (requirement ID to status, digest and commit) and its components (AC-601.10) → AC-572.6
Tests: T-572.1 [integration], T-572.2 [integration], T-572.3 [integration], T-572.4 [integration], T-572.5 [integration], T-572.6 [integration], T-572.7 [integration], T-572.8 [unit]  (test-cases/stacks.yaml)
Traces: cli:prd_lint; FR-571

### FR-573 A stack file's Areas table
Status: approved
Source: prd-toolkit/scripts/prdlint/stacks.py:491 @6df7dcbd
Acceptance (EARS):
- AC-573.1 If a stack file's `## Areas` section holds a table whose header is not `| Area | Boundary |`, or holds
  no table, the lint command shall report `stacks` at the header line, or at the section's heading line when it
  holds no table, with `Areas header must be '| Area | Boundary |'`, and shall read no row of that section.
- AC-573.2 If the Area cell of a row is not `nfr` and the PRD folder holds no file `features/<cell>.md`, the lint
  command shall report `stacks` at that row with `area '<cell>' is not an area of this PRD`, and shall give the row
  no other finding.
- AC-573.3 If the main stack of the area a row names is the file's own stack, and the PRD folder holds
  `adoption.md` or that stack is the project's main stack, the lint command shall report
  `stacks` at that row with `area '<area>' has <stack> as its main stack; its Boundary is its adoption.md row`,
  and shall give the row no other finding.
- AC-573.4 If the Area cell of a row equals that of an earlier row of the table, the lint command shall report
  `stacks` at the later row with `area '<area>' appears twice`, and shall give the row no other finding.
- AC-573.5 If the Boundary cell of a row is not one or more code spans, separated by a comma and any white space,
  with nothing else in the cell, the lint command shall report `stacks` at that row with
  `area <area>: Boundary must be one or more backticked globs, comma-separated; got '<cell>'`.
- AC-573.6 (removed in CH-038) If a glob of a row's Boundary cell overlaps a glob of the Boundary cell of the same area's row in
  `adoption.md`, the lint command shall report `stacks` at the stack file's row, once for each of the row's globs
  that overlaps one, with `area <area>: Boundary '<glob>' overlaps its adoption.md Boundary '<its glob>'`,
  `<its glob>` the first glob of the `adoption.md` cell, in the cell's order, that it overlaps. Two globs overlap
  when the fixed prefix of one starts with the fixed prefix of the other, a glob's fixed prefix being its text
  before its first `*`, `?` or `[`, and the whole glob when it holds none.
- AC-573.7 When the main stack of the area a row names is the file's own stack, the PRD folder holds no
  `adoption.md` and that stack is not the project's main stack, the lint command shall report for that row no
  `stacks` finding but those of AC-573.4 and AC-573.5.
Errors: -
Edge cases: the checks of a row run in the order AC-573.2, AC-573.4, AC-573.3, AC-573.5, and the first of the first three that reports ends the row → AC-573.2; in a PRD with an `adoption.md`, an area whose main stack is the file's stack has its code under its `adoption.md` Boundary, so it has no row here, even when `adoption.md` has no row for it → AC-573.3; an area of the project's main stack has no row in any PRD → AC-573.3; the help catalogue's texts on the Areas table and on this finding say when an area may have a row in its main stack's file → AC-573.3; a born area needs no row: with none, its build and its pack are held to no Boundary (AC-595.3, AC-055.2) → AC-573.7; lint compares no Boundary cell with `adoption.md`: a tracked file inside both a row's Boundary and its area's own is trace's finding (FR-587), and the commit rule covers a row's globs for an adopted area (AC-090.8) → AC-573.5
Tests: T-573.1 [integration], T-573.2 [integration], T-573.3 [integration], T-573.4 [integration], T-573.5 [integration], T-573.8 [integration], T-573.9 [integration], T-573.10 [integration], T-573.11 [integration], T-573.12 [integration]  (test-cases/stacks.yaml)
Traces: cli:prd_lint; FR-570; FR-571; FR-024; FR-587

### FR-574 A stack file's Built table
Status: approved
Source: prd-toolkit/scripts/prdlint/stacks.py:513 @6df7dcbd
Acceptance (EARS):
- AC-574.1 If a stack file's `## Built` section holds a table whose header is not
  `| ID | Status | Digest | Commit |`, or holds no table, the lint command shall report `stacks` at the header
  line, or at the section's heading line when it holds no table, with
  `Built header must be '| ID | Status | Digest | Commit |'`, and shall read no row of that section.
- AC-574.2 If the ID cell of a row is not the ID of a UJ, FR or NFR block of a listed area of the file, the lint
  command shall report `stacks` at that row with `'<cell>' is not a requirement of an area this stack lists`, and
  shall give the row no other finding.
- AC-574.3 If the ID cell of a row equals that of an earlier row of the table, the lint command shall report
  `stacks` at the later row with `<ID> appears twice`, and shall give the row no other finding.
- AC-574.4 If the Status cell of a row is not `built`, `verified` or `live`, the lint command shall report `stacks`
  at that row with `<ID>: Status '<cell>' is not one of built, verified, live`.
- AC-574.5 If the Digest cell of a row is not exactly 12 characters, each a digit or a letter of `a` to `f`, the
  lint command shall report `stacks` at that row with `<ID>: Digest '<cell>' must be 12 hexadecimal digits`.
- AC-574.6 The lint command shall report no `stacks` finding for the Commit cell of a row, whatever it holds, nor
  for a row whose ID is that of a block with the status `removed` in a listed area.
Errors: -
Edge cases: a block's area is the features file that holds its heading, and `nfr` for a block of `nfr.md` → AC-574.2; a row for a requirement that moved to an area the file does not list, or for an ID the PRD does not define, is reported, never a crash → AC-574.2; a file with no Areas table has no listed area, so each of its Built rows is reported → AC-574.2; a born area is no listed area, so a Built row for one of its requirements is reported: their status is their `Status:` lines → AC-574.2; a requirement of a listed area with no row is `approved` in the stack, which is no finding; a Digest that no longer matches the requirement's text is no finding: it is how a stack that is behind reads; a PRD change that removes a requirement need not edit a stack file → AC-574.6
Tests: T-574.1 [integration], T-574.2 [integration], T-574.3 [integration], T-574.4 [integration], T-574.5 [integration], T-574.6 [integration], T-574.7 [integration], T-574.8 [integration], T-574.9 [integration]  (test-cases/stacks.yaml)
Traces: cli:prd_lint; FR-571; FR-573

### FR-601 A stack file's Components table
Status: verified
Source: prd-toolkit/scripts/prdlint/stacks.py:561 @3ad5f018
Acceptance (EARS):
- AC-601.1 If a stack file's `## Components` section holds a table whose header is not
  `| Need | Answer | Where | Areas |`, or holds no table, the lint command shall report `stacks` at the header line,
  or at the section's heading line when it holds no table, with
  `Components header must be '| Need | Answer | Where | Areas |'`, and shall read no row of that section.
- AC-601.2 If the Need cell of a row is empty, the lint command shall report `stacks` at that row with
  `Components: Need is empty`, and shall give the row no other finding.
- AC-601.3 If an entry of a row's Areas cell that names an area the stack builds equals an earlier entry, of the same
  cell or of the Areas cell of an earlier row with the same Need, the lint command shall report `stacks` at the later
  entry's row, once for each such entry in the cell's order, with `need '<need>' appears twice for the area <area>`.
- AC-601.4 If the Answer cell of a row is not `standard`, `library` or `component`, the lint command shall report
  `stacks` at that row with `need '<need>': Answer '<cell>' is not one of standard, library, component`.
- AC-601.5 If the Where cell of a row is empty, the lint command shall report `stacks` at that row with
  `need '<need>': Where is empty`.
- AC-601.6 If the Answer cell of a row is `component` and its Where cell is not empty and does not name an area the
  stack builds, the lint command shall report `stacks` at that row with
  `need '<need>': component '<name>' is not an area this stack builds`.
- AC-601.7 If the Areas cell of a row is empty, the lint command shall report `stacks` at that row with
  `need '<need>': Areas is empty`; and if an entry of the cell does not name an area the stack builds, it shall report
  `stacks` at that row, once for each such entry in the cell's order, with
  `need '<need>': area '<entry>' is not an area this stack builds`.
- AC-601.8 While it reads, in the table's order, the rows whose Answer is `component` and that give no finding of
  AC-601.2 to AC-601.7, and in each row the entries of its Areas cell in the cell's order, if an entry is the row's
  own component, or is an area the row's component relies on, directly or through others, by what it has read so far,
  the lint command shall report `stacks` at that row with
  `need '<need>': component <component> relies on itself: <areas>`, and shall not count that entry as relying on the
  component. `<areas>` is the component, then each area on the way from it to the entry, the entry included, each
  relying on the next, then the component again, joined by ` -> `; for an entry that is the component itself it is the
  component twice. Of several ways it gives the one with the fewest areas, and of those the first that is found when
  each area's components are taken in the table's order.
- AC-601.9 The lint command shall report no `stacks` finding for what the Where cell of a row whose Answer is
  `standard` or `library` says, for a Components section because the file is that of the project's main stack, or for
  a component because another stack builds it too.
- AC-601.10 The stacks library shall give each stack, as `components`, `None` when its file holds no
  `## Components` section, and otherwise the rows of the table that give no finding of AC-601.2 to AC-601.8, in the
  table's order, none when AC-601.1 reports the section; each row holds its `need`, its `answer`, its `where` (the
  cell as written, or for a component the area's name), its `areas` (the entries, in the cell's order) and its
  `line`. `stacks.components_of(prd, stack, area)` shall give those of a stack's rows whose `areas` hold the area, in
  the table's order, and none for a stack with no such section or one the PRD does not configure.
Errors: -
Edge cases: the checks of a row are reported in the order of the criteria, and a row may give more than one finding, save after AC-601.2 → AC-601.3 to AC-601.8; two Needs are the same when their cells are equal as written, so `read YAML` and `Read YAML` are two needs → AC-601.3; the same Need in two rows for different areas is no finding, since two areas may meet one need in two ways → AC-601.3; `Library` is none of the three answers → AC-601.4; a name that is no area of the PRD is no area a stack builds, in the file of the project's main stack too, though an area with no `Target:` line takes the project's main stack (AC-570.1) → AC-601.6, AC-601.7; an area built only in another stack is none of this stack's → AC-601.6, AC-601.7; an area whose Areas row gives a finding of AC-573.3, or a second row that gives one of AC-573.4, is still an area the stack builds, so a row that names it gives no finding for that → AC-601.6, AC-601.7; a name is compared and printed without the pair of backticks it may stand in, so `` `import` `` and `import` are one entry → AC-601.3, AC-601.6, AC-601.7, AC-601.8; a comma with nothing after it leaves an empty entry, reported as `''` → AC-601.7; two rows that give one area the same component for two needs are no circle → AC-601.8; a section whose table has a header and no row names no need, which is no finding → AC-601.10; the description the rule `stacks` carries (FR-038) names the Components table among those it checks
Tests: T-601.1 [integration], T-601.2 [integration], T-601.3 [integration], T-601.4 [integration], T-601.5 [integration], T-601.6 [integration], T-601.7 [integration], T-601.8 [integration], T-601.9 [integration], T-601.10 [integration], T-601.11 [integration], T-601.12 [integration], T-601.13 [integration], T-601.14 [integration], T-601.15 [integration], T-601.16 [unit], T-601.17 [integration]  (test-cases/stacks.yaml)
Traces: cli:prd_lint; FR-570; FR-571; FR-573; FR-584

### FR-602 The components a deploy leaves out
Status: verified
Source: prd-toolkit/scripts/prdlint/stacks.py:696 @e5700e2c
Acceptance (EARS):
- AC-602.1 The library shall answer `stacks.undeployed_areas(prd)` with the set of the names of the undeployed
  components: the `where` of each row with the answer `component` among the `components` (AC-601.10) of every stack
  the PRD configures, the project's main stack included, when the main stack of that area (AC-570.1) is not the
  project's main stack. It shall answer with an empty set for a PRD with no stacks folder and for one in which no
  stack file has a Components section.
Errors: -
Edge cases: an area born in another stack that no `component` row names is no component, so it is not in the set → AC-602.1; a component that only another component relies on is in the set, as every component a row names is → AC-602.1; the Where cell of a `standard` or `library` row that spells an area's name names no component → AC-602.1; a row that lint reports is not read, and no deploy starts while lint reports one (AC-398.1) → AC-602.1; who uses it: pre-flight (FR-398, FR-400), the close check (FR-424) and the Next part of the status report (FR-045)
Tests: T-602.1 [unit]  (test-cases/stacks.yaml)
Traces: FR-570; FR-601; `prdlint/stacks.py`

### FR-575 A requirement's digest
Status: verified
Source: prd-toolkit/scripts/prdlint/stacks.py:662 @3d283693
Acceptance (EARS):
- AC-575.1 The digest of a requirement block shall be the first 12 hexadecimal digits, in lower case, of the SHA-256
  of a text encoded as UTF-8. The text is the block's part and then one part for each T-id of the block, the T-ids in
  ascending order of their first number and then of their second, with a line feed, `---` and a line feed (`\n---\n`)
  between each two parts. The block's part is the lines of the block's file from the block's heading line through the
  line before the next line that starts `# `, `## ` or `### ` and is outside a fenced code block, or through the
  file's last line, without each line that starts `Status:` or `Source:` and without the lines that follow such a
  line directly, start with two or more spaces and hold a character that is neither a space nor a tab.
- AC-575.2 The T-ids of a block shall be each text `T-<digits>.<digits>` in the block's line that starts `Tests:` and
  in the lines that follow it directly and start with two or more spaces, each T-id once. A T-id's part is the lines of
  the block's test-case file from the first line that starts with the T-id and a
  colon (`T-001.2:`) through the line before the next line whose first character is neither a space, a tab nor `#`,
  or through the file's last line. The block's test-case file is the file of the PRD folder that its `Tests:` line
  names between parentheses at its end (`(test-cases/import.yaml)`), the file lint reads the block's test cases
  from, or `test-cases/<area>.yaml`, `<area>` the block's area, when the line names none. A T-id for which the file
  holds no such line has the empty part, and so has every T-id of a block when the folder holds no such file.
- AC-575.3 The digest shall read each `\r\n` and each other `\r` of the block's file and of the test-case file as
  `\n` before the lines of AC-575.1 and AC-575.2 are taken. In each part, the spaces and tabs at the end of each line shall
  be removed, and then the empty lines at the part's end, so that a part that is not empty ends in exactly one `\n`;
  the empty part stays empty.
- AC-575.4 The digest of a requirement block in a stack shall be the digest of AC-575.1 to AC-575.3 made without
  the T-ids the stack leaves out: no part is made for such a T-id, and its entry is taken off the block's part
  (AC-575.5). A stack leaves out a T-id of the block when the test case with that T-id that lint reads from the
  block's test-case file (AC-575.2) holds a `stacks` key whose value is a list that does not hold the stack's
  name. A stack leaves out no other T-id: not one whose case holds no `stacks` key or a `stacks` value that is no
  list, and not one for which lint reads no case from that file.
- AC-575.5 The Tests field of a block is its line that starts `Tests:` with the lines that follow it directly and
  start with two or more spaces, read as one text with a line feed between each two lines. The entry of a T-id in
  the field shall run from the T-id through the character before the next comma of the field; where no comma
  follows the T-id, through the character before the first run of spaces, tabs and line feeds after the T-id that
  a `(` follows directly, or through the field's last character where there is no such run. The digest shall take
  an entry off the field together with the comma that follows it and the spaces, tabs and line feeds directly
  after that comma; an entry that no comma follows, together with the comma before it and the spaces, tabs and
  line feeds between that comma and the entry, when nothing else stands between them; and it shall take off the
  entries of the T-ids a stack leaves out one after another, in the field's order, before the lines of the block's
  part are taken (AC-575.1).
- AC-575.6 The library shall answer `stacks.digest(prd, <ID>, <stack>)` with the digest in that stack of the block
  with that ID, a string of 12 characters, for any stack name, one the PRD does not configure included; and a call
  that gives no stack shall raise `TypeError`.
Errors: -
Edge cases: a block with no `Tests:` line has no T-id, so its text is its part alone → AC-575.1; `T-001.10` follows `T-001.9`, since the numbers are compared, not the text → AC-575.1; an empty line has no first character, so an empty line or a `#` line between two cases belongs to the earlier case's part → AC-575.2; a block of `nfr.md` whose `Tests:` line names no file reads `test-cases/nfr.yaml` → AC-575.2; a test case in a file other than `test-cases/<area>.yaml` is in the digest when the `Tests:` line names that file, so a change to it puts a stack behind → AC-575.2; a line that starts `# ` inside a fenced code block of the block is no heading (as in a stack file), so the lines after it, the `Tests:` line included, stay in the block's part → AC-575.1; a line of spaces or tabs alone directly after a `Status:` or `Source:` line is no continuation line: it stays in the part, where it reads as an empty line (AC-575.3) → AC-575.1; a `Tests:` line that names a case the file lacks gives a digest, never an error → AC-575.2; the digest reads the files of the working tree; a change to a contract file alone changes no digest; a requirement none of whose test cases holds a `stacks` key has, in every stack, the digest prd-toolkit 0.8.60 gave it, so a Built row written then stays valid → AC-575.4; the key alone decides: a stack need not build the block's area or the case's, so a case in another area's test-case file is left out for no stack while it holds no `stacks` key → AC-575.4; `stacks: [python]` put on a case that had no `stacks` key takes the case out of the digest in every other stack, which puts the block behind there (FR-576) → AC-575.4; an entry holds the T-id's level tag, as in `T-001.5 [integration]`, and `T-001.50` is another T-id than `T-001.5` → AC-575.5; a case added for another stack with its entry at the field's end, at its start, between two entries or on a new line of the field leaves this stack's digest as it was before the case was added → AC-575.5; an entry with no comma on either side is taken off alone, which leaves `Tests:` and the file name → AC-575.5
Tests: T-575.1 [unit], T-575.2 [unit], T-575.3 [unit], T-575.4 [unit], T-575.5 [unit], T-575.6 [unit], T-575.7 [unit], T-575.8 [unit], T-575.9 [unit]  (test-cases/stacks.yaml)
Traces: FR-574; FR-585

### FR-576 A requirement's status in a stack
Status: verified
Source: prd-toolkit/scripts/prdlint/stacks.py:798 @3d283693
Acceptance (EARS):
- AC-576.1 The status of a UJ, FR or NFR block of a listed area of a stack file, in that file's stack, shall be
  `removed` when the text of the block's `Status:` line starts `removed`; else the Status cell of the block's Built
  row, when that row's Digest cell is the block's digest in that stack (AC-575.4); else `approved`. The block's Built row is the row
  of the file's Built table whose ID cell is the block's ID and that gives no finding of FR-574.
- AC-576.2 The block of AC-576.1 shall be behind in that stack when its status there is not `removed`, it has a Built
  row in that stack's file and that row's Digest cell is not the block's digest in that stack. A block that is behind is `approved` in that
  stack, and a block with no Built row is `approved` there and not behind.
Errors: -
Edge cases: a Built row says `built`, `verified` or `live`, so a status in a stack is one of those three, `approved` or `removed` → AC-576.1; the block's own `Status:` line, other than `removed`, does not enter its status in a stack that lists its area: that line states its status in the area's main stack (FR-570) → AC-576.1; a row that FR-574 reports is not the block's Built row, so the block reads `approved` and is not behind → AC-576.1; a stale Digest is no lint finding (FR-574); a test case added, changed or removed for another stack alone leaves a block's status in this stack as it is, and one added, changed or removed for this stack puts the block behind here → AC-576.2; the status and the context commands show a status in a stack, and nothing writes one here
Tests: T-576.1 [integration], T-576.2 [integration], T-576.3 [integration], T-576.4 [integration], T-576.5 [integration], T-576.6 [integration], T-576.7 [integration], T-576.8 [integration], T-576.9 [integration], T-576.10 [integration], T-576.11 [integration], T-576.12 [integration], T-576.13 [integration], T-576.14 [integration], T-576.15 [integration], T-576.16 [integration]  (test-cases/stacks.yaml)
Traces: cli:prd_status; FR-573; FR-574; FR-575

### FR-577 The Stacks part of the status report
Status: verified
Source: prd-toolkit/scripts/prdlint/status.py:182 @965ee199
Acceptance (EARS):
- AC-577.1 When the PRD has a stacks folder and `--stack` is not given, the status command shall print, after the
  Matrix part and one empty line, the part `Stacks`: the line `## Stacks`, one empty line, and one line for each
  listed area of each stack file, the stack files in the order of their stack names as text and a file's listed areas
  in the order of their rows: `<stack> <area>: live <l>, verified <v>, built <b>, approved <a>, behind <n>`. `<l>`,
  `<v>`, `<b>` and `<a>` are the numbers of the area's UJ, FR and NFR blocks whose status in that stack (FR-576) is
  `live`, `verified`, `built` and `approved`, and `<n>` is the number of them that are behind there. The part's last
  line ends stdout, unless the Variants part follows it (FR-580).
- AC-577.2 If no stack file of the PRD has a listed area, the Stacks part shall hold the one line `None.`.
- AC-577.3 If the PRD has no stacks folder and `--stack` is not given, the status command shall print no Stacks part
  and, with `--json`, no item whose `part` is `Stacks` and no `stacks` key.
- AC-577.4 When run with `--json` on a PRD that has a stacks folder, the status command shall put after the Matrix
  items one item for each line of the Stacks part, in the part's order, with exactly the keys `part`, `id` and `text`:
  `part` is `Stacks`, `text` is the line, and `id` is `<stack>/<area>`, or null for the line `None.`. It shall give
  the document, after `items`, the key `stacks`: an object with one key for each stack that has a line, in the part's
  order, whose value is an object with one key for each of that stack's listed areas, in the part's order, whose
  value is an object with the keys `live`, `verified`, `built`, `approved` and `behind`, in that order. The first
  four are the line's numbers, and `behind` is the list of the IDs of the area's blocks that are behind in that
  stack, in the order of their headings in the area's file. With no line but `None.`, `stacks` is `{}`.
- AC-577.5 When run with `--stack <stack>`, `<stack>` a stack the PRD configures, the status command shall print the
  line `## Stacks`, one empty line and that stack's lines of the Stacks part, or the line `None.` when its file has no
  listed area, shall print no other part, the Next part included, and shall exit 0. With `--json`, the document shall
  keep its keys `interface`, `kind`, `prd` and `version`, its `items` shall hold only those lines' items, and its
  `stacks` only that stack's key, or no key when its file has no listed area.
- AC-577.6 If `--stack` names a value that is not a stack the PRD configures, the status command shall print the one
  stderr line `prd_status: stack '<value>' is not a stack of this PRD`, print nothing on stdout and exit 2. With
  `--json`, its stdout shall be the one line
  `{"interface": 1, "kind": "status", "error": "stack '<value>' is not a stack of this PRD"}`.
Errors: -
Edge cases: the thirteen parts before it keep their order and their lines (FR-223, AC-040.2) → AC-577.1; a stack whose file has no listed area, the project's main stack as a rule, has no line → AC-577.1; a born area is no listed area, so its row gives no line and no key → AC-577.1, AC-577.4; a block whose status in the stack is `removed` is in no count → AC-577.1; an area that two stack files list has a line under each → AC-577.1; a PRD with no stacks folder configures no stack, so every `--stack` value is refused there → AC-577.6; the refusals of FR-222 come before this one, and `--interface` prints `1` whatever `--stack` holds (AC-222.1) → AC-577.6; `interface` stays 1, since a key and items are added and none is removed or renamed → AC-577.4; the Variants part follows this one when the PRD has one (FR-580) → AC-577.1
Tests: T-577.1 [integration], T-577.2 [integration], T-577.3 [integration], T-577.4 [integration], T-577.5 [integration], T-577.6 [integration], T-577.7 [integration], T-577.8 [integration], T-577.9 [integration], T-577.10 [integration], T-577.11 [integration], T-577.12 [integration]  (test-cases/stacks.yaml)
Traces: cli:prd_status; FR-223; FR-041; FR-576

### FR-578 The Variants table of operations.md
Status: approved
Source: prd-toolkit/scripts/prdlint/stacks.py:918 @6df7dcbd
Acceptance (EARS):
- AC-578.1 If the `## Variants` section of `operations.md` holds a table whose header is not
  `| Variant | Stack | Deliverables | Needs |`, or holds no table, the lint command shall report `stacks` at the
  header line, or at the section's heading line when it holds no table, with
  `Variants header must be '| Variant | Stack | Deliverables | Needs |'`, and shall read no row of that section.
- AC-578.2 If the Variant cell of a row is not a stack name in form, the lint command shall report `stacks` at that
  row with `variant '<cell>' is not a name: a lowercase letter, then lowercase letters, digits or hyphens`, and
  shall give the row no other finding.
- AC-578.3 If the Variant cell of a row equals that of an earlier row of the table, the lint command shall report
  `stacks` at the later row with `variant '<name>' appears twice`, and shall give the row no other finding.
- AC-578.4 If the Stack cell of a row is not the name of a stack the PRD configures, the lint command shall report
  `stacks` at that row with `variant <name>: stack '<cell>' has no file stacks/<cell>.md`, and shall give the row no
  other finding.
- AC-578.5 If a name of the Deliverables cell of a row is not the name of a deliverable of the row's stack (FR-572),
  the lint command shall report `stacks` at that row with
  `variant <name>: '<text>' is not a deliverable of stack <stack>`, once for each such name. The
  names of the cell are the texts between its commas, the white space around each removed; a cell with no comma
  holds one name, which is empty when the cell is.
- AC-578.6 Where the PRD has a stacks folder and `operations.md` holds a `## Variants` section, the library shall
  give the PRD one variant for each row of its table that gives no finding, in the rows' order, with its name, its
  stack, the names of its Deliverables cell in their order, its Needs cell and its line; and where the PRD has no
  stacks folder, the PRD folder holds no `operations.md`, or that file holds no such section, the library shall give
  the PRD no variant.
- AC-578.7 If the PRD has no stacks folder, the lint command shall report no `stacks` finding for `operations.md`,
  whatever that file holds: AC-578.1 to AC-578.5 state findings for a PRD that has a stacks folder.
Errors: -
Edge cases: the section is the one that starts at the first line `## Variants` of `operations.md` that is outside a fenced code block; section, table, row and cell are read there as in a stack file → AC-578.1; a table with a header and no row gives no variant and no finding → AC-578.6; the Needs cell is prose and is not checked, empty included → AC-578.5; in a PRD with no stacks folder a `## Variants` section of `operations.md` is prose, as it was before stacks existed: no row of it is read, lint reports nothing for it and the PRD has no variant → AC-578.7; a stack whose file has no `## Deliverables` section has the one deliverable `code` (AC-572.6) → AC-578.5; the table is optional, and a PRD with none has one variant with no name, every area in its main stack, which no command names; the library gives the variants as `stacks.variants(prd)`, a list
Tests: T-578.1 [integration], T-578.2 [integration], T-578.3 [integration], T-578.4 [integration], T-578.5 [integration], T-578.6 [integration], T-578.7 [integration], T-578.8 [integration], T-578.9 [integration], T-578.10 [unit]  (test-cases/stacks.yaml)
Traces: cli:prd_lint; FR-571; FR-572

### FR-579 The stack a variant uses, and what blocks it
Status: verified
Source: prd-toolkit/scripts/prdlint/stacks.py:572 @0f904fc3
Acceptance (EARS):
- AC-579.1 The stack a variant uses for an area shall be the variant's stack when that stack is the area's main
  stack, when its file lists the area (a listed area) or when the area has no main stack, and the area's main stack
  otherwise. The status of a UJ, FR or NFR block in that stack shall be its status in a stack (FR-576) when that
  stack's file lists the block's area, and the first word of the text of the block's `Status:` line otherwise.
- AC-579.2 The block whose status in the stack `<s>` a variant uses for its area is `built` shall block that
  variant, with the reason `built in <s>; its tests have not passed`.
- AC-579.3 The block whose area the file of `<s>` lists, whose own `Status:` line's text starts `verified`, `live`
  or `as-built`, and whose status in `<s>` is `approved` shall block that variant, with the reason `behind in <s>`
  when the block is behind in `<s>` (AC-576.2) and `not built in <s>` when it is not.
- AC-579.4 The variant shall be releasable when no block blocks it, and no block shall block a variant except as
  AC-579.2 and AC-579.3 state.
Errors: -
Edge cases: a variant may be mixed, one area in its own stack and the next in that area's main stack → AC-579.1; a block whose `Status:` text starts `removed` blocks no variant, whatever a Built row says of it → AC-579.4; a block that is `approved` in its area's main stack blocks no variant: nothing is built of it yet in any stack → AC-579.4; an area with no block, or with removed blocks only, blocks nothing → AC-579.4; a variant waits for its stack: it never takes an area from the main stack because its own stack is behind there (the owner's decision, 2026-12-27) → AC-579.3; the library gives a variant's blocking blocks as `stacks.blockers(prd, <variant>)`, pairs of ID and reason in the order of the Matrix part's lines (AC-234.1)
Tests: T-579.1 [integration], T-579.2 [integration], T-579.3 [integration], T-579.4 [integration], T-579.5 [integration], T-579.6 [integration], T-579.7 [integration], T-579.8 [integration]  (test-cases/stacks.yaml)
Traces: cli:prd_status; FR-570; FR-573; FR-576; FR-578

### FR-580 The Variants part of the status report
Status: verified
Source: prd-toolkit/scripts/prdlint/status.py:197 @0f904fc3
Acceptance (EARS):
- AC-580.1 When the PRD has a stacks folder, `operations.md` holds a `## Variants` section and `--stack` is not
  given, the status command shall
  print, as the report's last part and after one empty line, the part `Variants`: the line `## Variants`, one empty
  line, and one line for each variant of the PRD (AC-578.6), in their order: `<variant>: releasable` for a variant
  that is releasable (FR-579), and `<variant>: <n> blocking: <ID> (<reason>), <ID> (<reason>)` for any other, with
  `<n>` the number of blocks that block it and one `<ID> (<reason>)` for each, in the order of the Matrix part's
  lines (AC-234.1). The part's last line ends stdout.
- AC-580.2 If the PRD has a stacks folder and no variant though `operations.md` holds a `## Variants` section, the
  Variants part shall hold the one line `None.`.
- AC-580.3 If the PRD has no stacks folder or `operations.md` holds no `## Variants` section, the status command
  shall print no Variants part and, with `--json`, no item whose `part` is `Variants` and no `variants` key.
- AC-580.4 When run with `--json` and without `--stack` on a PRD that has a stacks folder and whose `operations.md`
  holds a `## Variants` section, the status command shall put after every other item one item for each line of the Variants part, in the
  part's order, with exactly the keys `part`, `id` and `text`: `part` is `Variants`, `text` is the line, and `id` is
  the variant's name, or null for the line `None.`. It shall give the document, as its last key, the key `variants`:
  an object with one key for each variant, in the part's order, whose value is an object with the keys `stack` (the
  variant's stack), `deliverables` (the list of its deliverable names), `releasable` (true or false) and `blocking`
  (a list of objects with the keys `id` and `reason`, one for each block that blocks it, in the line's order), in
  that order. With no variant, `variants` is `{}`.
- AC-580.5 When run with `--stack`, the status command shall print no Variants part and, with `--json`, no item
  whose `part` is `Variants` and no `variants` key.
Errors: -
Edge cases: the part follows the Stacks part, which every PRD with a stacks folder has (AC-577.1) → AC-580.1; a PRD with no stacks folder gets no Variants part, whatever its `operations.md` holds, so its report is what it was before stacks existed → AC-580.3; a row of the table that lint reports is no variant, so a table whose every row is reported gives `None.` → AC-580.2; the `variants` key follows the `stacks` key, which every document that has a `variants` key has (FR-577) → AC-580.4; `interface` stays 1, since a key and items are added and none is removed or renamed → AC-580.4; the Next part names no variant: what a blocked variant needs next is a build, which the Next part already lists for its main stack
Tests: T-580.1 [integration], T-580.2 [integration], T-580.3 [integration], T-580.4 [integration], T-580.5 [integration], T-580.6 [integration], T-580.7 [integration], T-580.8 [integration]  (test-cases/stacks.yaml)
Traces: cli:prd_status; FR-577; FR-578; FR-579; FR-234

### FR-581 The context pack for a stack
Status: verified
Source: prd-toolkit/scripts/prdlint/context.py:617 @02c4fc34
Acceptance (EARS):
- AC-581.1 When run with `--area <area>` and `--stack <stack>`, `<stack>` the area's main stack (FR-570) or a stack
  whose file lists the area (FR-573), the context command shall print in the Header part, between the profile line
  and the size line (AC-204.1), the line `Stack: <stack> (main)` when `<stack>` is the area's main stack, and the
  line `Stack: <stack>` when it is not.
- AC-581.2 When run as AC-581.1 says, the context command shall print as one item of the Stack part, after the items
  of AC-205.1 and before the item of AC-594.5, the line `### Profile (stacks/<stack>.md)` and then the lines of the stack file's first
  `## Profile` section as written, from the line after its heading line up to the line before the next level-2
  heading line, or to the file's end, trailing empty lines removed. It shall print no such item when the file holds
  no `## Profile` section, and the item `None.` only when the part holds no other item.
- AC-581.3 When run as AC-581.1 says with a `<stack>` that is not the area's main stack, the context command shall print, in
  place of the `Status:` line of each selected block whose area the stack's file lists, the line `Status: <status>`,
  `<status>` the block's status in that stack (FR-576), followed by ` (behind)` when the block is behind there
  (AC-576.2). A block whose status there is `removed`, a block whose area the file does not list and a block with no
  `Status:` line shall keep their lines as written.
- AC-581.4 When run as AC-581.1 says with a `<stack>` that is not the area's main stack, the context command shall leave out
  of every selected block's item its `Source:` line and that line's continuation lines, shall print no Code part,
  with `--for implement` too, and shall exit 0.
- AC-581.5 When run as AC-581.1 says with a `<stack>` that is the area's main stack, the context command shall print every
  selected block and the Code part as without `--stack`, and shall exit as without `--stack`: but for the
  line of AC-581.1, the item of AC-581.2 and the numbers of the size line, its stdout is that of the same command
  without `--stack`.
- AC-581.6 When run with `--stack` and `--json`, the context command shall give the document the key `stack`, its
  value `<stack>`, directly after `area`. The entry of the item of AC-581.2 shall hold the title `Stack`, the id
  null, the file `stacks/<stack>.md`, the line of the `## Profile` heading line, `stale` false, `counted` true and
  `moved` null. The entries shall hold the text pack's items as AC-581.3 and AC-581.4 give them, so no entry has the
  title `Code` when `<stack>` is not the area's main stack.
- AC-581.7 If `--stack` is given without `--area`, the context command shall print the one stderr line
  `prd_context: --stack needs --area`, print nothing on stdout and exit 2. It shall make this check directly after
  the check of AC-201.2.
- AC-581.8 If `--stack` names a value that is not a stack the PRD configures, the context command shall print the
  one stderr line `prd_context: stack '<value>' is not a stack of this PRD`, print nothing on stdout and exit 2. It
  shall make this check directly after the check of AC-201.4.
- AC-581.9 If `--stack` names a stack the PRD configures that is not the main stack of the area `--area` names and
  whose file does not list that area, the context command shall print the one stderr line
  `prd_context: stack '<stack>' neither is the main stack of area '<area>' nor lists it`, print nothing on stdout
  and exit 2. It shall make this check directly after the check of AC-581.8.
- AC-581.10 When `--stack` is not given, the context command shall print the pack of a PRD that has a stacks folder
  with no `Stack:` line in the Header part, no Profile item, every selected block's `Status:` and `Source:` lines
  as written and, with `--json`, no `stack` key; AC-594.2, AC-594.3, AC-594.5 and AC-594.6 say what such a pack gives
  for the main stack of its area.
Errors: -
Edge cases: a block of `features/<area>.md` has that area, and a block of `nfr.md` the area `nfr` → AC-581.3; a stack file that lists an area whose main stack it is gets a lint finding (AC-573.3) or gives a born area its Boundary (AC-573.7), and in both cases the context command takes the stack as that area's main stack → AC-581.1; an area whose `Target:` line names `stack go` has the line `Stack: go (main)` → AC-581.1; a stack file with no Profile section gets a lint finding (AC-571.5) and no item here, and a Profile line that AC-571.6 reports is printed as written → AC-581.2; a block that is behind reads `Status: approved (behind)`, and a block with no Built row `Status: approved` → AC-581.3; a block that `--req` or a `Traces:` line pulls in from an area the stack does not list keeps its `Status:` line, which states its status in its own area's main stack (FR-570), and still loses its `Source:` lines, since they cite another stack's code → AC-581.3, AC-581.4; the Harness defaults and Rubric conventions parts of the implement pack are printed as without `--stack`, the Levels part as AC-594.3 says and the Practices part for the paths of AC-055.6 → AC-581.4; `--for implement` needs a git work tree with `--stack` too (AC-201.5) → AC-581.4; a pack with no Code part holds no stale item (FR-217) → AC-581.4; a PRD with no stacks folder configures no stack, so every `--stack` value is refused there → AC-581.8; the checks run in the order AC-201.7, AC-201.3, AC-201.1, AC-201.2, AC-581.7, AC-201.4, AC-581.8, AC-581.9, AC-201.5, AC-201.6 → AC-581.7; with `--json` each of the three refusals prints the error document of AC-202.1 → AC-581.8; `--interface` prints `1` whatever `--stack` holds (AC-200.1); `interface` stays 1, since a key and an item are added and none is removed or renamed → AC-581.6
Tests: T-581.1 [integration], T-581.2 [integration], T-581.3 [integration], T-581.4 [integration], T-581.5 [integration], T-581.6 [integration], T-581.7 [integration], T-581.8 [integration], T-581.9 [integration], T-581.10 [integration], T-581.11 [integration], T-581.12 [integration], T-581.13 [integration], T-581.14 [integration], T-581.15 [integration], T-581.16 [integration], T-581.17 [integration], T-581.18 [integration], T-581.19 [integration], T-581.20 [integration], T-581.21 [integration], T-581.22 [integration], T-581.23 [integration], T-581.24 [integration], T-581.25 [integration], T-581.26 [integration], T-581.27 [unit], T-581.28 [integration]  (test-cases/stacks.yaml)
Traces: cli:prd_context; FR-204; FR-205; FR-208; FR-215; FR-221; FR-570; FR-573; FR-576

### FR-582 A stack file's Levels table
Status: approved
Source: prd-toolkit/scripts/prdlint/stacks.py:415 @6df7dcbd
Acceptance (EARS):
- AC-582.1 If the stack file of the project's main stack holds a `## Levels` section, the lint command shall report
  `stacks` at that heading line with `Levels: <stack> is the project's main stack; its levels are testing.md's`,
  the stack's name in place of `<stack>`, and shall read no row of that section.
- AC-582.2 If the `## Levels` section of any other stack file holds a table whose header is neither
  `| Level | Harness command |` nor `| Level | Harness command | Timeout |`, or holds no table, the lint command
  shall report `stacks` at the header line, or at the section's heading line when it holds no table, with
  `Levels header must be '| Level | Harness command |' or '| Level | Harness command | Timeout |'`, and shall
  read no row of that section.
- AC-582.3 If the Level cell of a row is not the name of a level of the Levels table of `testing.md`, the lint
  command shall report `stacks` at that row with `level '<cell>' is not a level of testing.md`, and shall give the
  row no other finding.
- AC-582.4 If the Level cell of a row equals that of an earlier row of the table, the lint command shall report
  `stacks` at the later row with `level '<level>' appears twice`, and shall give the row no other finding.
- AC-582.5 If the Harness command cell of a row is not one simple command in backticks, the lint command shall
  report `stacks` at that row with
  `level <level>: Harness command must be one simple command in backticks; got '<cell>'`.
- AC-582.6 Where the header holds the Timeout column, if the Timeout cell of a row, with its white space removed,
  is not empty and is not a whole number of at least 1 written in digits alone, the lint command shall report
  `stacks` at that row with `level <level>: Timeout '<cell>' is not a whole number of seconds of at least 1`.
- AC-582.7 If the level of a row is not `unit`, its Harness command cell is one simple command in backticks, and
  that command's words equal, in number and in order, the words of the Harness command that `testing.md` gives
  the same level, the lint command shall report `stacks` at that row with
  `level <level>: Harness command is testing.md's own, so it would test the build of <main>`, the project's main
  stack in place of `<main>`.
- AC-582.8 The library shall give each stack its levels: `None` when its file holds no `## Levels` section, an
  empty mapping when the section gives the finding of AC-582.1 or AC-582.2, and else a mapping, in the table's
  order, from the level of each row that gives no finding of AC-582.3 or AC-582.4 to that row's command (the text
  between the backticks, or `None` when the row gives the finding of AC-582.5), its timeout (the whole number of
  its Timeout cell, or `None` when the table has no such column, the cell is empty or the row gives the finding of
  AC-582.6) and its line.
Errors: -
Edge cases: the Levels table has no Environment and no Gate column: a level's Environment and Gate are those of its `testing.md` row, so neither is written twice → AC-582.3; it has no One test column, since error replay reads `testing.md` alone; the checks of a row run in the order AC-582.3, AC-582.4, AC-582.5, AC-582.6, AC-582.7, and either of the first two that reports ends the row → AC-582.3; a row whose command gives the finding of AC-582.5 is still a level of the stack, so no test case is reported for a missing row because of it (AC-586.1) → AC-582.8; a `unit` row may hold the command `testing.md` holds, since a stack's unit tests are its own → AC-582.7; a command that holds a `|` is no simple command, whatever its cell escapes → AC-582.5; a level `testing.md` gives no Harness command is compared with nothing → AC-582.7; a stack other than the project's main stack whose file holds no `## Levels` section gets no finding for that: it cannot be built until it has one, which the build command says, so a PRD written before this section existed lints as it did → AC-582.8; a section whose table has a header and no row gives the stack no level, which is no finding → AC-582.8
Tests: T-582.1 [integration], T-582.2 [integration], T-582.3 [integration], T-582.4 [integration], T-582.5 [integration], T-582.6 [integration], T-582.7 [integration], T-582.8 [integration], T-582.9 [integration], T-582.10 [integration], T-582.11 [integration], T-582.12 [unit]  (test-cases/stacks.yaml)
Traces: cli:prd_lint; FR-571; FR-075; FR-016; FR-570

### FR-583 The Profile lines a build in a stack reads
Status: approved
Source: prd-toolkit/scripts/prdlint/stacks.py:364 @05f88dd5
Acceptance (EARS):
- AC-583.1 If the text of a stack file's `Build` line is not one simple command in backticks, the lint command
  shall report `stacks` at that line with `Profile: Build: must be one simple command in backticks; got '<text>'`.
- AC-583.2 If the text of a stack file's `Test roots` line is not one or more code spans, separated by a comma and
  any white space, with nothing else in it, the lint command shall report `stacks` at that line with
  `Profile: Test roots: must be one or more backticked directories, comma-separated; got '<text>'`, and shall
  read no entry of that line.
- AC-583.3 If the path of an entry of a `Test roots` line is empty or `.`, starts with `/`, or holds the part
  `..`, the lint command shall report `stacks` at that line with
  `Profile: Test roots: '<entry>' is not a directory inside the repository`, and shall give the entry no other
  finding.
- AC-583.4 If the path of an entry of a `Test roots` line equals the path of a test root of `testing.md`, is
  inside it or holds it, the lint command shall report `stacks` at that line with
  `Profile: Test roots: '<entry>' overlaps testing.md's test root '<root>'`, `<root>` the first test root of
  `testing.md`, in its order and as it is written there, that the entry overlaps.
- AC-583.5 If the text of a stack file's `Runner setup` line is not one or more code spans, separated by a comma
  and any white space, with nothing else in it, the lint command shall report `stacks` at that line with
  `Profile: Runner setup: must be one or more backticked commands, comma-separated; got '<text>'`.
- AC-583.6 If a stack has a level other than `unit` and the Profile section of its file holds no `Subject` line,
  the lint command shall report `stacks` at that file's `## Profile` heading line with
  `Profile needs a '- Subject: <text>' line: shared tests run against this stack's build`.
- AC-583.7 If any stack has a level other than `unit` and the Profile section of the file of the project's main
  stack holds no `Subject` line, the lint command shall report `stacks` once at that file's `## Profile` heading
  line with the message of AC-583.6.
- AC-583.8 If a stack has the level `unit` and the Profile section of its file holds no `Test roots` line, the
  lint command shall report `stacks` at that file's `## Profile` heading line with
  `Profile needs a '- Test roots: <directories>' line: this stack's unit tests need their own place`.
- AC-583.9 The library shall give each stack its tools (the first word of each code span of its `Tools` line's
  text, in the line's order, words being split at white space; an empty list with no such line or no code span),
  its subject (the text of its `Subject` line, or `None`), its build command (the text between the backticks of a
  `Build` line that gives no finding, or `None`), its test roots (`None` with no `Test roots` line or one that
  gives the finding of AC-583.2, and else its entries that give no finding of AC-583.3, as they are written and
  in the line's order) and its runner setup (the texts of the code spans of a `Runner setup` line that gives no
  finding, in order; an empty list otherwise); and the lint command shall report no `stacks` finding for a
  `Tools` line, whatever its text holds.
- AC-583.10 If the text of a stack file's `Practices` line is not `none (<reason>)`, the word `none`, one space and
  `<reason>` in round brackets, `<reason>` holding one or more characters that are not white space, with nothing
  after the closing bracket, the lint command shall report `stacks` at that line with
  `Profile: Practices: must be 'none (<reason>)'; got '<text>'`.
- AC-583.11 The library shall give each stack its `no_practices`: the `<reason>` of its `Practices` line, the white
  space around it removed, or `None` with no such line or one that gives the finding of AC-583.10.
Errors: -
Edge cases: a `Practices` line may be in any stack file, the project's main stack's included, and only its reason is the owner's to write: no script judges it → AC-583.10; `- Practices:` with no text is no line of the Profile (AC-571.6) and is reported there alone → AC-583.10; a `Build` line may be in any stack file, the project's main stack's included: it makes that stack's local build, such as a compile, and a stack with nothing to build has none → AC-583.1; `- Build: go build ./cmd/orders`, with no backticks, and a line with two code spans are both reported → AC-583.1; an entry's path keeps its case and is compared part by part, so `go` and `gopher` do not overlap, and `tests/go` is inside `tests/` → AC-583.4; a PRD whose `testing.md` names no test root has none to overlap → AC-583.4; an entry reported by AC-583.3 is not compared → AC-583.3; `- Tools: go 1.27 or later`, with no code span, names no program and is no finding, so a stack file written before these lines had a meaning lints as it did → AC-583.9; a `- Subject:` line with no text is no line of the Profile (AC-571.6), so it is reported there and, when the stack has such a level, here too → AC-583.6; a file with no `## Profile` section gets the finding of AC-571.5 and none of AC-583.6 to AC-583.8; the project's main stack has no levels of its own (AC-582.1), so AC-583.6 and AC-583.8 never name its file, and AC-583.7 is what asks it for a `Subject` line → AC-583.7; a stack whose only level is `unit` runs no shared test, so neither file needs a `Subject` line for it → AC-583.6; what a `Subject` line says is prose for the tester and the builder, and no script reads its meaning; the Profile keys the format reference names are `Language`, `Tools`, `Subject`, `Build`, `Test roots`, `Runner setup`, `Code`, `Libraries` and `Practices`, and a standard for a stack's code is a row of section 5 whose glob matches that code
Tests: T-583.1 [integration], T-583.2 [integration], T-583.3 [integration], T-583.4 [integration], T-583.5 [integration], T-583.6 [integration], T-583.7 [integration], T-583.8 [integration], T-583.9 [integration], T-583.10 [integration], T-583.11 [integration], T-583.12 [unit], T-583.13 [integration], T-583.14 [unit]  (test-cases/stacks.yaml)
Traces: cli:prd_lint; FR-571; FR-582; FR-075

### FR-584 The stacks that build an area, and a stack's commands and test roots
Status: verified
Source: prd-toolkit/scripts/prdlint/stacks.py:529 @965ee199
Acceptance (EARS):
- AC-584.1 The library shall answer `stacks.builds(prd, stack, area)` with `True` when the stack is the area's main
  stack or the stack's file lists the area, and with `False` otherwise, a stack the PRD does not configure and a
  PRD with no stacks folder included.
- AC-584.2 The library shall answer `stacks.builders(prd, area)` with the list of the stacks that build the area:
  the area's main stack first, when it has one, and then the stacks whose file lists the area, in the order of
  their names; an empty list for a PRD with no stacks folder.
- AC-584.3 The library shall answer `stacks.commands(prd, stack)` with a mapping from level to Harness command, in
  table order: for the project's main stack, each level of the Levels table of `testing.md` that has a Harness
  command, with the text of the first code span of its Harness command cell; for any other stack the PRD
  configures, each of its levels (AC-582.8) whose command is not `None`, with that command; and an empty mapping
  for a stack with no levels and for a stack the PRD does not configure.
- AC-584.4 The library shall answer `stacks.roots(prd, stack)` with a list of directories: for the project's main
  stack, the test roots of `testing.md`, as written and in its order; for any other stack the PRD configures, its
  test roots (AC-583.9), an empty list when it has `None`; and an empty list for a stack the PRD does not
  configure.
- AC-584.5 The library shall answer `stacks.boundary(prd, stack, area)`, for a stack the PRD configures, with the
  list of the globs, in the cell's order, of the Boundary cell of the area's row in the Areas table of the stack's
  file, when the area is a listed area or a born area of that file, an empty list when that cell gives the finding
  of AC-573.5; otherwise, when the stack is the area's main stack and `adoption.md` has a row for the area, with
  the list of the globs of that row's Boundary cell, in its order; and with `None` in every other case, a stack the
  PRD does not configure included.
Errors: -
Edge cases: an area whose main stack is not the project's main stack, such as one born in a second stack, is tested with that stack's own levels and not with `testing.md`'s → AC-584.3; the area `nfr` stands for the blocks of `nfr.md`, as everywhere in this area → AC-584.1; a main stack the PRD names and does not configure is still first in the list, and lint reports it (AC-570.2) → AC-584.2; none of the five raises for a name that is no stack name or no area
Tests: T-584.1 [unit], T-584.2 [unit], T-584.3 [unit], T-584.4 [unit], T-584.5 [unit]  (test-cases/stacks.yaml)
Traces: FR-570; FR-573; FR-582; FR-583; `prdlint/stacks.py`

### FR-585 The stacks key of a test case
Status: approved
Source: prd-toolkit/scripts/prdlint/stacks.py:623 @6df7dcbd
Acceptance (EARS):
- AC-585.1 If a test case holds the key `stacks` and the PRD has no stacks folder, the lint command shall report
  `stacks` at the key's line in the test-cases file with `<T-id>: stacks: needs a stacks/ folder`, and shall give
  the key no other finding.
- AC-585.2 If the value of a test case's `stacks` key is not a list of one or more strings, each a stack name in
  form, the lint command shall report `stacks` at the key's line with
  `<T-id>: stacks: must be a list of one or more stack names`, and shall give the key no other finding.
- AC-585.3 If a name in a test case's `stacks` list is not a stack the PRD configures, the lint command shall
  report `stacks` at the key's line with `<T-id>: stacks: <name> is not a stack of this PRD`.
- AC-585.4 If a name in a test case's `stacks` list is a stack the PRD configures that does not build the case's
  area, the lint command shall report `stacks` at the key's line with
  `<T-id>: stacks: <name> does not build the area <area>`.
- AC-585.5 The library shall answer `stacks.applies(prd, case, stack)` with `True` when the stack builds the case's
  area and either the case holds no `stacks` key or its value is a list that holds the stack's name, and with
  `False` otherwise; a `stacks` value that is no list is read as if the case held no such key.
Errors: -
Edge cases: a case's area is the name of its test-cases file without `.yaml`, so the cases of `test-cases/nfr.yaml` have the area `nfr` → AC-585.4; a case with no `stacks` key applies to every stack that builds its area, unit cases included, which is every case of a PRD written before the key existed → AC-585.5; a name written twice in the list counts once and is no finding → AC-585.3; AC-585.3 and AC-585.4 report each faulty name of a list, in the list's order → AC-585.3; a case whose value is not a mapping is the loader's to report (FR-011), and this rule checks nothing in it; in a PRD with no stacks folder no stack builds an area, so every call returns `False` there, and no command asks → AC-585.5; a case that names only stacks other than its area's main stack is how a difference between two builds is written: a case without the key states what matters to both, and one case per stack pins that stack's wording
Tests: T-585.1 [integration], T-585.2 [integration], T-585.3 [integration], T-585.4 [integration], T-585.5 [integration], T-585.6 [integration], T-585.7 [unit]  (test-cases/stacks.yaml)
Traces: cli:prd_lint; FR-584; FR-569; FR-011

### FR-586 A stack's levels and the test cases that apply to it
Status: approved
Source: prd-toolkit/scripts/prdlint/stacks.py:664 @6df7dcbd
Acceptance (EARS):
- AC-586.1 If a test case applies to a stack that has levels, its `level` is `unit` or a level whose Gate in
  `testing.md` is `build`, and the stack's levels do not hold that level, the lint command shall report `stacks`
  at the case's `level:` line in the test-cases file with
  `<T-id>: level <level> has no row in the Levels of stack <stack>`.
- AC-586.2 If an acceptance criterion that AC-149.1 requires a test case for, in an area that a stack with levels
  builds, is named by the `ac:` of one or more test cases and none of them applies to that stack, the lint command
  shall report `stacks` at the criterion's line in the block's file with
  `<AC-id>: no test case applies to stack <stack>`.
Errors: -
Edge cases: a case at a deploy-gate level is not reported: release and deploy of a second stack are not built yet → AC-586.1; a case whose `level` is no level of `testing.md` is `test-level`'s to report, and gets no finding here → AC-586.1; the way out of AC-586.1 is a row for that level in the stack's Levels table, or a `stacks:` key that leaves the stack out of the case → AC-586.1; a criterion that no case names at all is `ac-has-test`'s alone (AC-149.1) → AC-586.2; a stack with no levels gets neither finding, so a PRD whose second stack has no Levels section lints as it did → AC-586.2; each stack with levels is checked on its own, in the order of the stacks' names, so one case or one criterion may be reported once for each → AC-586.1; the project's main stack has no levels of its own (AC-582.1): a case that applies to it at a level `testing.md` lacks is `test-level`'s
Tests: T-586.1 [integration], T-586.2 [integration], T-586.3 [integration], T-586.4 [integration]  (test-cases/stacks.yaml)
Traces: cli:prd_lint; FR-582; FR-584; FR-585; FR-149

### FR-588 The stacks command: what it takes and what it refuses
Status: approved
Source: prd-toolkit/scripts/prd_stacks.py:24 @6df7dcbd
Acceptance (EARS):
- AC-588.1 If the stacks command runs with no command, with a command other than `tools`, `behind`, `cases`,
  `record`, `digest`, `ready` and `test`, without `<prd_dir>` or without `<stack>`, with an option its command does not take, as `ready` without
  `--area`, as `test` without a level or with more than one, as `record` without `--status`, with a `--status` value other than `built` and `verified`, without `--commit` or
  without an ID, or as `digest` with no ID or with more than one, it shall print argparse's usage text on stderr,
  its first line starting `usage: prd_stacks.py`, print nothing on stdout, write no file and exit 2.
- AC-588.2 If `<prd_dir>` holds no `prd.md`, the stacks command shall print the refusal line
  `prd_stacks: <resolved folder>: no prd.md`, print nothing on stdout, write no file and exit 2.
- AC-588.3 If the PRD has no stacks folder, the stacks command shall print the refusal line
  `prd_stacks: <resolved folder>: no stacks/ folder`, print nothing on stdout, write no file and exit 2.
- AC-588.4 If `<stack>` is not a stack the PRD configures, the stacks command shall print the refusal line
  `prd_stacks: stack '<stack>' is not a stack of this PRD`, print nothing on stdout, write no file and exit 2.
Errors: -
Edge cases: the checks run in the order AC-588.1, AC-588.2, AC-588.3, AC-588.4, and the first that holds ends the run → AC-588.2; what one command checks (FR-589 to FR-593, FR-598, FR-599) comes after all four; `-h` and `--help` print argparse's help on stdout and exit 0, as for every script; the launcher runs the command as `prd stacks` (AC-119.1) and install vendors its script (AC-098.1), so a build and a CI job of a target repository run `.prd-toolkit/prd stacks`; the command names no language: a stack is a name and a file; a `<stack>` that is no stack name in form is no stack the PRD configures → AC-588.4; a main stack that the PRD names and gives no file is not configured (AC-570.2), so the command refuses it → AC-588.4; `--status live` is a usage error: deploy in a second stack is not built yet → AC-588.1
Tests: T-588.1 [integration], T-588.2 [integration], T-588.3 [integration], T-588.4 [integration], T-588.5 [integration], T-588.6 [integration], T-588.7 [integration], T-588.8 [integration], T-588.9 [integration], T-588.10 [integration]  (test-cases/stacks.yaml)
Traces: cli:prd_stacks; FR-569; FR-119; FR-098

### FR-589 The tools of a stack that are missing or too old
Status: approved
Source: prd-toolkit/scripts/prdlint/stacks.py:1023 @6df7dcbd
Acceptance (EARS):
- AC-589.1 When `prd_stacks.py tools <prd_dir> <stack>` runs, the stacks command shall print on stdout
  `missing: <program>` for each of the stack's tools (AC-583.9) that is not on the PATH, and the lines AC-589.4 and
  AC-589.5 give for its checked tools, all in the order of the `Tools` line and no line twice, and shall exit 1
  when it printed a line and 0 when it printed none. A program is on the PATH when Python's `shutil.which` finds it
  on the PATH of the project's environment.
- AC-589.2 The library shall answer `stacks.missing_tools(prd, stack)` with the list of the programs AC-589.1 calls
  missing, in that order and each once, and with an empty list for a stack the PRD does not configure.
- AC-589.3 The stacks command shall run the text of each checked tool whose program is on the PATH, and no other code
  span: a code span of one word, and one that no `<version> or later` follows, is checked for its program alone.
- AC-589.4 The stacks command shall run a checked tool as one simple command: the words error-replay's definition of a
  One test cell splits the text into, with no shell, an empty standard input, the repository root as the working
  directory and the project's environment. The repository root is what `git rev-parse --show-toplevel` prints for the
  PRD folder, or the PRD folder itself when that fails. If the text is not one simple command by that definition,
  which starts no process, or if the operating system cannot start the command, it does not end within 10 seconds,
  it exits other than 0, or neither its standard output nor its standard error holds a digit, the stacks command
  shall print `unknown: <program>, needs <version>`. When the 10 seconds are up it shall kill the command and every
  process of the command's process group.
- AC-589.5 The stacks command shall take as a checked tool's version the first run of digits joined by single dots, one
  dot or more, that its standard output holds, else the first run of digits there, and shall read its standard
  error in the same way only when its standard output holds no digit; a digit is one of `0` to `9`, and a byte that
  is not UTF-8 stops no reading. When that version is lower than the one the tool needs, it shall print
  `old: <program> <version found>, needs <version>`. Versions are compared part by part from the left, each part as
  a whole number of any length and a missing part as 0.
- AC-589.6 The stacks command shall look for and run a stack's tools in the project's environment, so that a tool only
  the toolkit's own Python environment holds is missing.
- AC-589.7 The library shall answer `stacks.tool_problems(prd, stack, repo_root)` with the list of the lines AC-589.1
  prints, in that order and without their line ends, `repo_root` being the working directory of the commands it
  runs, and with an empty list for a stack the PRD does not configure.
Errors: -
Edge cases: a stack whose file holds no `Tools` line, or one with no code span, has no tool, so the command prints nothing and exits 0 → AC-589.1; `` `go` 1.27 or later `` and `` `go version` `` with nothing after it both name `go` and check no version, so a stack file written before versions were checked reads as it did → AC-589.3; `` `go version` 1.27 `` and `` `go version` 1.x or later `` name no version to check → AC-589.3; a missing program that two code spans name is printed once, at its first place, and none of its checked tools is run → AC-589.1, AC-589.3; `go1.27.3` holds the version 1.27.3, `sha256sum (GNU coreutils) 9.4` holds 9.4, since a run with a dot comes before the 256, and `openjdk 21 2023-09-19` holds 21 → AC-589.5; 1.100 is higher than 1.27, and 1.27 is as high as 1.27.0 → AC-589.5; `bash`, `sh`, `zsh` and `env` start no simple command by error-replay's definition, so `` `bash --version` 5.0 or later `` prints `unknown:`: name such a program with no version → AC-589.4; a command that leaves a process holding its output open past the limit does not end within it → AC-589.4; a program written with a `/` is looked for from the directory the stacks command runs in, as `shutil.which` does, and the file found there is what runs → AC-589.1; the command itself changes no file, whatever a tool it runs does; a caller runs it before a build, so that a missing tool stops the build before any work
Tests: T-589.1 [integration], T-589.2 [integration], T-589.3 [integration], T-589.4 [unit], T-589.5 [integration], T-589.6 [integration], T-589.7 [integration], T-589.8 [integration], T-589.9 [integration], T-589.10 [integration], T-589.11 [integration], T-589.12 [integration], T-589.13 [integration], T-589.14 [unit], T-589.15 [integration]  (test-cases/stacks.yaml)
Traces: cli:prd_stacks; FR-583; FR-588; FR-075; FR-600; E-222

### FR-590 The requirements a stack has still to build
Status: approved
Source: prd-toolkit/scripts/prdlint/stacks.py:1075 @6df7dcbd
Acceptance (EARS):
- AC-590.1 The library shall take a UJ, FR or NFR block of a listed area of a stack's file as **to build** in that
  stack when the block's Status word is `approved`, `built`, `verified` or `live` and its status in the stack
  (AC-576.1) is `approved` or `built`. Its state there shall be `behind` when the block is behind in the stack
  (AC-576.2), else `not built` when its status in the stack is `approved`, else `built`.
- AC-590.2 The library shall take a UJ, FR or NFR block of an area whose main stack the stack is as to build in that
  stack when its Status word is `approved` or `built`. Its state shall be `not built` for `approved` and `built`
  for `built`.
- AC-590.3 The library shall answer `stacks.to_build(prd, stack, area)` with a list of `(ID, area, state)` tuples,
  one for each block that is to build in the stack: the areas the stack builds in the order of their names, and the
  blocks of one area in the order of their headings in its file. With `area` given, the list shall hold the blocks
  of that area alone; `area` is `None` when the call leaves it out. The list shall be empty for a stack the PRD
  does not configure and for an area the stack does not build.
- AC-590.4 When `prd_stacks.py behind <prd_dir> <stack> [--area <area>]` runs and AC-590.5 does not hold, the stacks
  command shall print on stdout one line `<ID> <area> <state>` for each tuple of
  `stacks.to_build(prd, <stack>, <area>)`, in the list's order, and exit 0 whether or not it printed a line.
- AC-590.5 If `--area` names an area the stack does not build, the stacks command shall print the refusal line
  `prd_stacks: stack <stack> does not build the area <area>`, print nothing on stdout and exit 1.
Errors: -
Edge cases: a block whose Status word is `removed` or `as-built` is never to build → AC-590.1; a block that reads `verified` or `live` in the stack and is not behind is not to build → AC-590.1; `built` is listed so that a stopped build is picked up again → AC-590.1; a Built row that says `built` with a Digest that no longer matches reads `behind`, since a block that is behind is `approved` in the stack (AC-576.2) → AC-590.1; a block the main stack has not built yet, `approved` on its `Status:` line, is to build in a second stack too, and the order of the two builds is the owner's → AC-590.1; for an area's main stack no block is `behind`: a block that changed is `approved` again (the change command) → AC-590.2; a stack that is the main stack of one area and listed for another gets the blocks of both → AC-590.3; an area name that is no area of the PRD is an area the stack does not build → AC-590.5; the state `not built` holds a space, so a reader takes the first word of a line as the ID, the second as the area and the rest as the state → AC-590.4; the command reads the working tree and changes no file
Tests: T-590.1 [integration], T-590.2 [integration], T-590.3 [integration], T-590.4 [integration], T-590.5 [integration], T-590.6 [integration], T-590.7 [unit]  (test-cases/stacks.yaml)
Traces: cli:prd_stacks; FR-576; FR-570; FR-573; FR-588

### FR-591 The test cases in force for a stack
Status: approved
Source: prd-toolkit/scripts/prdlint/stacks.py:1137 @6df7dcbd
Acceptance (EARS):
- AC-591.1 The library shall take a test case as **in force** for a stack when it applies to the stack (AC-585.5),
  a UJ, FR or NFR block lists its T-id among the T-ids of its `Tests:` line (AC-575.2), and either the stack is the
  main stack of that block's area, or that area is a listed area of the stack's file and the block's status in the
  stack (AC-576.1) is `built`, `verified` or `live`.
- AC-591.2 The library shall answer `stacks.in_force(prd, stack)` with the T-ids of the test cases in force for the
  stack, each once, in ascending order of their first number and then of their second, and with an empty list for
  a stack the PRD does not configure.
- AC-591.3 When `prd_stacks.py cases <prd_dir> <stack>` runs, the stacks command shall print on stdout each T-id of
  `stacks.in_force(prd, <stack>)` on a line of its own, in the list's order, and exit 0.
Errors: -
Edge cases: for an area's main stack the rule is static: every case that applies to it and that a block lists is in force, whatever that block's Status word, so a run for the main stack runs what it ran before this command existed → AC-591.1; a case of a requirement that reads `approved` in the stack, one that is behind included, is not in force, so a shared test rewritten for another stack's build does not count against a stack that has not caught up → AC-591.1; a case whose `stacks:` key names other stacks does not apply, and is not in force → AC-591.1; a case in an area the stack does not build, one it once listed and whose Built rows remain included, is not in force whatever its `stacks:` key and those rows hold, and the command reports nothing about it: what lint says of such a key or row is FR-585's and FR-574's → AC-591.1; a case that no block lists is in force for no stack → AC-591.1; cases of every level are printed, `unit` and the deploy-gate levels included: which level a command runs is the harness's own → AC-591.3; the project's harness skips a test that cites a T-id which is not in force for the stack a run is for, a convention its `testing.md` states; the toolkit cannot check that a harness obeys it; `T-001.10` follows `T-001.9`, since the numbers are compared → AC-591.2
Tests: T-591.1 [integration], T-591.2 [integration], T-591.3 [integration], T-591.4 [unit]  (test-cases/stacks.yaml)
Traces: cli:prd_stacks; FR-585; FR-576; FR-570; FR-588

### FR-592 Record what a stack has built
Status: approved
Source: prd-toolkit/scripts/prdlint/stacks.py:1156 @6df7dcbd
Acceptance (EARS):
- AC-592.1 The library shall answer `stacks.record(prd_dir, prd, stack, status, commit, ids)`, `prd_dir` the PRD
  folder, with a list of refusals, one for each ID of `ids` that it refuses, in their order and each ID once:
  `<ID> is not a requirement of this PRD` when no UJ, FR or NFR block has the ID; else
  `<ID>: a removed block is not recorded` or `<ID>: an as-built block is not recorded` when the block's Status word
  is `removed` or `as-built`; else
  `<ID>: <stack> is the main stack of the area <area>; its status is its Status: line` when the stack is the main
  stack of the block's area; else `<ID>: stack <stack> does not list the area <area>` when that area is no listed
  area of the stack's file. When the list is not empty the library shall write nothing. A `status` other than
  `built` and `verified` shall raise `ValueError`, and write nothing.
- AC-592.2 If no ID is refused and the `## Built` section of the stack's file gives the finding of AC-574.1,
  `stacks.record` shall answer with the one refusal
  `stacks/<stack>.md: Built header must be '| ID | Status | Digest | Commit |'` and write nothing.
- AC-592.3 When nothing is refused, `stacks.record` shall answer with an empty list and write the stack's file with
  one row `| <ID> | <status> | <digest> | <commit> |` for each ID, `<digest>` the block's digest in the stack
  (AC-575.4) as the PRD's files stand. Where the Built table holds one or more rows whose ID cell is the ID, the
  row shall replace the first of them, in its place.
- AC-592.4 Where the Built table holds no row whose ID cell is the ID, `stacks.record` shall put the row directly
  after the table's last line, the IDs it adds in the order they were given.
- AC-592.5 Where the stack's file holds no `## Built` section, `stacks.record` shall add to the end of the file an
  empty line, the line `## Built`, an empty line, the lines `| ID | Status | Digest | Commit |` and
  `|---|---|---|---|`, and then the rows, in the order the IDs were given.
- AC-592.6 When `prd_stacks.py record <prd_dir> <stack> --status <status> --commit <commit> <ID>...` runs, the
  stacks command shall call `stacks.record` with those values. For a list that is not empty it shall print each
  refusal as a refusal line `prd_stacks: <refusal>`, in the list's order, print nothing on stdout and exit 1; for
  an empty list it shall print on stdout `recorded <ID> <status> <digest>` for each ID, in the order given and
  each ID once, and exit 0.
- AC-592.7 If the value of `--commit` is not 7 to 40 characters, each a digit or a letter of `a` to `f`, the stacks
  command shall print the refusal line `prd_stacks: --commit '<value>' must be 7 to 40 hexadecimal digits`, print
  nothing on stdout, write no file and exit 2.
Errors: -
Edge cases: record writes every row or none → AC-592.1; an ID given twice is refused once, or recorded once, at its first place → AC-592.1; the checks of the command run in the order AC-588.1 to AC-588.4, AC-592.7, AC-592.1, AC-592.2; the table's last line is its last row, or its delimiter line when it has no row, or its header line when it has neither → AC-592.4; every line record writes ends in a line feed, and a file whose last line has none gets one before what is added → AC-592.5; every other line of the file, the rows of other IDs included, stays as it is, byte for byte → AC-592.3; a row that FR-574 reports for its Status or Digest cell is still the row with that ID, and is replaced → AC-592.3; record never writes a block's `Status:` line, its section 11 row or its `Source:` line: a build in a second stack edits none of them; `--commit` is not looked up in git, since the Commit cell is for the reader (AC-574.6) → AC-592.7; the digest is made from the working tree at the time of the call, so a build is recorded before the PRD changes again → AC-592.3; a file that record wrote lints as it did before, when the file was clean → AC-592.5
Tests: T-592.1 [integration], T-592.2 [integration], T-592.3 [integration], T-592.4 [integration], T-592.5 [integration], T-592.6 [integration], T-592.7 [integration], T-592.8 [integration], T-592.9 [unit]  (test-cases/stacks.yaml)
Traces: cli:prd_stacks; FR-574; FR-575; FR-576; FR-588

### FR-593 Print a requirement's digest in a stack
Status: approved
Source: prd-toolkit/scripts/prd_stacks.py:92 @6df7dcbd
Acceptance (EARS):
- AC-593.1 When `prd_stacks.py digest <prd_dir> <stack> <ID>` runs and a UJ, FR or NFR block has the ID, the stacks
  command shall print on stdout the block's digest in the stack (AC-575.4), its 12 characters on one line, and
  exit 0.
- AC-593.2 If no UJ, FR or NFR block has the ID, the stacks command shall print the refusal line
  `prd_stacks: <ID> is not a requirement of this PRD`, print nothing on stdout and exit 1.
Errors: -
Edge cases: the stack need not build the block's area: a digest is defined for every stack the PRD configures (AC-575.6) → AC-593.1; a block with the Status word `removed` or `as-built` has a digest too → AC-593.1; the command reads the working tree and changes no file
Tests: T-593.1 [integration], T-593.2 [integration]  (test-cases/stacks.yaml)
Traces: cli:prd_stacks; FR-575; FR-588

### FR-594 What a pack gives for its stack: test cases, levels, Boundary and components
Status: verified
Source: prd-toolkit/scripts/prdlint/context.py:641 @02c4fc34
Acceptance (EARS):
- AC-594.1 The context command shall take as the pack's stack of an area pack the value of `--stack` when it is
  given (FR-581) and otherwise, in a PRD that has a stacks folder, the main stack of the area that `--area` names
  (AC-570.1). A pack of a PRD that has no stacks folder, and a pack without `--stack` of an area that has no main
  stack, shall have no pack's stack, and AC-594.2, AC-594.3, AC-594.5 and AC-594.6 shall change nothing in it.
- AC-594.2 When a pack has a pack's stack and that stack leaves out one or more T-ids of a selected block
  (AC-575.4), the context command shall print in that block's item of the Requirements part, in place of the
  lines of the block's Tests field, the lines of that field once the entries of those T-ids are taken off it as
  AC-575.5 takes them off, and directly after them the one line `Not for stack <stack>: <T-ids>`, `<T-ids>` being
  those T-ids in the field's order with a comma and a space between each two. It shall print every other line of
  the item as FR-208 and FR-581 give it, and a selected block of which the stack leaves out no T-id with its Tests
  field as written and no such line.
- AC-594.3 When run with `--for implement` for a pack whose stack is not the project's main stack, the context
  command shall print in the Levels part, in place of the item of AC-218.1, one item: the line
  `| Level | Harness command | Environment | Gate |`, the line `|---|---|---|---|` and, for each level of the
  stack's commands (AC-584.3) in their order, the line ``| <level> | `<command>` | <environment> | <gate> |``,
  `<environment>` and `<gate>` being the texts of the Environment cell and of the Gate cell of the first row of the
  Levels table of `testing.md` (AC-218.1) whose Level cell is that level, the white space around each removed, and
  `-` for a column that table does not hold; and, when the stack's commands are empty, the one item
  `None: stack <stack> has no level with a command.`. With `--json`, the entry of the table item shall hold the
  title `Levels`, the id null, the file `stacks/<stack>.md`, the line of the header line of the table of that
  file's `## Levels` section, `stale` false, `counted` true and `moved` null, and the entry of the `None:` item
  the id null and the line null.
- AC-594.4 When the pack's stack is not the area's main stack, or the area is a born area of the stack file of the
  pack's stack (FR-573), the context command shall write `<row>` of the Area line (AC-204.1) as `<state>; Boundary: <globs>`: `<state>` being the state of the area's
  `adoption.md` row, or `-` when no row names the area, and `<globs>` the texts of the code spans of the Boundary
  cell of the first row of the stack file's Areas table (FR-573) whose Area cell is the area, in the cell's order,
  with a comma and a space between each two; and as `<state>` alone when that cell holds no code span. In
  every other pack the Area line shall be the one AC-204.1 gives.
- AC-594.5 When the file of the pack's stack holds a `## Components` section, the context command shall print as the
  last item of the Stack part, after the item of AC-581.2 when there is one, the line
  `### Components (stacks/<stack>.md)`, an empty line and then: when `stacks.components_of` (AC-601.10) gives the area
  one or more rows of that stack, the line `| Need | Answer | Where | Areas |`, the line `|---|---|---|---|` and each
  of those rows as the line the file holds, the white space at its end removed, in the table's order; and when it
  gives none, the line `None for this area.`. When the file holds no such section, it shall print no such item.
- AC-594.6 When run with `--for implement` for a pack whose area relies on one or more components in the pack's stack
  by the rows of AC-594.5, the context command shall print directly after the Requirements part a part `Components`,
  with one item for each block that is not removed of each of those components: the components in the order in which
  the rows first name them, and a component's blocks in the order of their headings. An item shall be the block's
  item as AC-208.1 gives it, its area label included, without the lines of the block's Tests field (AC-575.5), its
  `Source:` line and that line's continuation lines, and, when the pack's stack is not the component's main stack,
  with the `Status:` line that AC-581.3 gives a block of an area the stack's file lists. When there is no such block,
  and without `--for implement`, the context command shall print no such part.
- AC-594.7 When run with `--json`, the context command shall give the entry of the item of AC-594.5 the title `Stack`,
  the id null, the file `stacks/<stack>.md` and the line of the `## Components` heading line, and each entry of the
  part of AC-594.6 the title `Components`, the block's ID, its file and its heading line; and all of them `stale`
  false, `counted` true and `moved` null.
Errors: -
Edge cases: the key alone decides what a stack leaves out, so a block that `--req` or a `Traces:` line pulls in from an area the pack's stack does not build loses the same entries, while its `Status:` line stays as AC-581.3 says → AC-594.2; the printed field is the one the block's digest in that stack reads (AC-575.4), so the pack shows what a Built row of the stack stands for → AC-594.2; a field of several lines may print as fewer, since an entry goes with the line break after its comma, or with the comma and the line break before it → AC-594.2; a block all of whose T-ids the stack leaves out keeps its `Tests:` line with no entry on it → AC-594.2; only the block's item in the Requirements part changes: the Glossary, Cited and Known defects parts read the block as written, and an NFR block the Cited part prints is printed as written → AC-594.2; with `--json` the entry's `text` is the item's text, the changed field and the added line included → AC-594.2; a PRD that has a stacks folder and no test case with a `stacks` key prints every Tests field as written, as prd-toolkit 0.8.60 did → AC-594.2; a `stacks` key in a PRD with no stacks folder is lint's finding (AC-585.1) and leaves nothing out of a pack → AC-594.1; without `--stack` the pack keeps the form AC-581.10 gives it, and only its Tests fields, its Levels part and, for a born area, its Area line and its Practices part (AC-055.6) follow the area's main stack → AC-594.1; a pack's stack that is the project's main stack, and a pack with no pack's stack, print the Levels part of AC-218.1 → AC-594.3; an area whose main stack is not the project's main stack, such as one born in a second stack, gets that stack's levels without `--stack` too (AC-584.3) → AC-594.3; a stack file's Levels table holds no Environment and no Gate (FR-582), so they come from `testing.md`, and its Timeout cells are not printed → AC-594.3; a stack with no `## Levels` section, one whose section lint reports whole and a stack the PRD does not configure, which only a `Target:` line can give a pack, have no command → AC-594.3; the Harness defaults and Rubric conventions parts do not follow the stack, and the Practices part follows it by AC-055.6 → AC-594.3; a second stack's row has no state of its own, so the state is the area's → AC-594.4; an area with no `adoption.md` row reads `Area: <area> (-; Boundary: <globs>)` for a second stack, and a born area reads so with `--stack` and without it → AC-594.4; an area whose main stack is not the project's, with no `adoption.md` and no row in its stack's file, reads `Area: <area> (-)` → AC-594.4; AC-581.9 refuses a `--stack` that neither is the area's main stack nor lists the area, so the row of AC-594.4 is there → AC-594.4; a pack without `--stack` holds the Components item and the Components part of its area's main stack, and no Profile item → AC-594.5; a row is printed with the other areas its Areas cell names → AC-594.5; a row that lint reports is not printed, and a section that lint reports whole gives every area `None for this area.` → AC-594.5; a pack for another stack of the same area prints that stack's table, or no item when its file has none → AC-594.5; a `standard` and a `library` row are in the table and bring no block → AC-594.6; what the area's components rely on themselves is not printed: a component's own pack prints it → AC-594.6; a block that the Requirements part holds too, pulled in by `--req` or a `Traces:` line, is printed in both parts → AC-594.6; no other part reads the blocks of the Components part, so the Glossary, Cited and Known defects parts hold nothing for them, and they have no Code item and do not change the exit code (FR-217); the size line counts both items, as it counts every part → AC-594.6
Tests: T-594.1 [integration], T-594.2 [integration], T-594.3 [integration], T-594.4 [integration], T-594.5 [integration], T-594.6 [integration], T-594.7 [integration], T-594.8 [integration], T-594.9 [integration], T-594.10 [integration], T-594.11 [unit], T-594.12 [integration], T-594.13 [integration], T-594.14 [integration], T-594.15 [integration], T-594.16 [integration], T-594.17 [integration], T-594.18 [integration], T-594.19 [integration], T-594.20 [integration], T-594.21 [integration], T-594.22 [unit]  (test-cases/stacks.yaml)
Traces: cli:prd_context; FR-204; FR-208; FR-218; FR-221; FR-570; FR-573; FR-575; FR-576; FR-581; FR-584; FR-601

### FR-598 Whether a build in a stack may start: its practices and the area's components
Status: verified
Source: prd-toolkit/scripts/prdlint/stacks.py:1219 @02c4fc34
Acceptance (EARS):
- AC-598.1 The library shall answer `stacks.has_built(prd, stack)` with `True` when the stack has built something, and
  with `False` when it has not or the PRD does not configure it.
- AC-598.2 The library shall answer `stacks.not_ready(prd, stack, area)` with the list of the reasons why a build of
  the area in the stack may not start, each without the word `refused: `, and with an empty list when there is none:
  first the reason on practices, when it is given, and then the reasons of AC-598.5. The reason on practices is given
  when all three hold: the stack has built nothing; no practice of `practices.md`
  whose Applies to is `code` both names the stack (AC-048.4) and names a source of the Sources table whose Decision
  is `approved`; and the stack's `no_practices` (AC-583.11) is `None`. Its text is
  `stack <stack> has no approved practices; run /prd-toolkit:prd-practices for it, or record '- Practices: none (<reason>)' in stacks/<stack>.md`,
  where `<stack>` is the stack's name and `<reason>` stands as it is.
- AC-598.3 When `prd_stacks.py ready <prd_dir> <stack> --area <area>` runs and AC-598.4 does not hold, the stacks
  command shall print on stdout one line `refused: <reason>` for each reason of
  `stacks.not_ready(prd, <stack>, <area>)`, in the list's order, and exit 1 when it printed a line and 0 when it
  printed none.
- AC-598.4 If `--area` names an area the stack does not build, the `ready` command shall print the refusal line
  `prd_stacks: stack <stack> does not build the area <area>`, print nothing on stdout and exit 2.
- AC-598.5 The library shall give in `stacks.not_ready(prd, stack, area)` one reason for each component the area
  relies on in the stack that is not verified there, in the order in which the rows of
  `stacks.components_of(prd, stack, area)` (AC-601.10) first name them. A component is verified there when one or
  more UJ, FR or NFR blocks of its area are not removed and each of those is `verified` or `live` there: by its
  Status word when the stack is the component's main stack, and by its status in the stack (FR-576) when it is not.
  The reason's text is
  `area <area> needs component <component> in <stack>, not verified: <IDs>`, `<IDs>` being the IDs of the component's
  blocks that are not removed and are neither `verified` nor `live` there, in the order of their headings, with a
  comma and a space between each two; and
  `area <area> needs component <component> in <stack>, not verified: it has no requirement yet` when every block of
  the component is removed or it has none.
Errors: -
Edge cases: exit 1 says that a build may not start, so an area the stack does not build exits 2 here and 1 from `behind` (AC-590.5) → AC-598.4; an area name that is no area of the PRD is an area the stack does not build → AC-598.4; the reason on practices is the same for every area, so a stack that has built one area may start another without practices of its own → AC-598.2; a component that the asked area's components rely on, and the asked area does not, gives no reason: it holds up the component's own build → AC-598.5; a component that several rows give the area has one reason → AC-598.5; a component verified in its main stack and not built in this one is not verified here, and one whose requirement changed after it was verified here is not verified again until it is built again (AC-576.2) → AC-598.5; `as-built` is neither `verified` nor `live` → AC-598.5; a row whose Answer is `standard` or `library`, a row that lint reports and a stack file with no Components section give no reason → AC-598.5; the check holds for the Components table of a main stack's file too → AC-598.5; the check holds for a main stack as for any other: one that has code but no `Source:` line yet reads as having built nothing, and one adopted from code, whose `as-built` blocks have `Source:` lines, has built → AC-598.1; the Built row of a removed requirement stands for no code, so it does not count → AC-598.1; a practice that names no stack does not count, since it may say nothing about this language, and neither does one that names another stack or whose Applies to is `prd` → AC-598.2; a practice that names the stack counts whether or not its glob matches a file → AC-598.2; a source that is `proposed` or `declined`, or that the Sources table does not hold, approves nothing → AC-598.2; a PRD with no `practices.md` has no practice → AC-598.2; a `Practices` line that lint reports lifts nothing → AC-598.2; the command does not run lint, reads the working tree and changes no file
Tests: T-598.1 [integration], T-598.2 [integration], T-598.3 [integration], T-598.4 [integration], T-598.5 [integration], T-598.6 [integration], T-598.7 [integration], T-598.8 [integration], T-598.9 [integration], T-598.10 [integration], T-598.11 [integration], T-598.12 [integration], T-598.13 [unit], T-598.14 [integration], T-598.15 [integration], T-598.16 [integration], T-598.17 [integration], T-598.18 [integration], T-598.19 [integration], T-598.20 [integration], T-598.21 [integration], T-598.22 [integration], T-598.23 [unit]  (test-cases/stacks.yaml)
Traces: cli:prd_stacks; FR-048; FR-049; FR-576; FR-583; FR-584; FR-588; FR-590; FR-601

### FR-599 Run a level's tests in a stack
Status: approved
Source: prd-toolkit/scripts/prd_stacks.py:108 @6df7dcbd
Acceptance (EARS):
- AC-599.1 While the stack has built nothing and neither AC-599.7 nor AC-599.8 holds, when
  `prd_stacks.py test <prd_dir> <stack> <level>` runs, the stacks command shall print on stdout the one line
  `<stack> has built nothing yet; no test to run`, start no command of the project and exit 0.
- AC-599.2 While the stack has built something and neither AC-599.7 nor AC-599.8 holds, when
  `prd_stacks.py test <prd_dir> <stack> <level>` runs, the stacks command shall run the stack's build command
  (AC-583.9), when it has one, and then the level's Harness command (AC-584.3), the second only when the first
  exited 0, and shall exit 0 when each command it ran exited 0.
- AC-599.3 The stacks command shall run each of these commands as one simple command: the words of its text, with no
  shell, the repository root (AC-589.4) as the working directory, the project's environment, and the standard input,
  standard output and standard error of the stacks command itself. It shall look for a program whose first word holds
  a `/` from the repository root, and for any other on the PATH of the project's environment.
- AC-599.4 The stacks command shall print on stdout, before it starts a command and ahead of all that the command
  prints, the line `$ <command>`, `<command>` its text as the stack file or `testing.md` holds it.
- AC-599.5 If a command it ran does not exit 0, the stacks command shall exit with that command's exit code, or with
  128 plus the signal's number when a signal ended it.
- AC-599.6 If a command cannot start, because its program is not found or the operating system refuses it, the stacks
  command shall print the refusal line `prd_stacks: cannot start <command>` and exit 127.
- AC-599.7 If the stack has no Harness command for `<level>` (AC-584.3), the stacks command shall print the refusal
  line `prd_stacks: stack <stack> has no Harness command for the level <level>`, print nothing on stdout, start no
  command of the project and exit 2.
- AC-599.8 If the level's Harness command, read as the text of a cell that holds it alone in backticks, is not one
  simple command, the stacks command shall print the refusal line
  `prd_stacks: the Harness command of the level <level> is not one simple command: <command>`, print nothing on
  stdout, start no command of the project and exit 2.
- AC-599.9 The library shall answer `projectrun.run(words, repo_root)`, which runs one command as AC-599.3 says with
  `repo_root` as the repository root, with the command's exit code, with 128 plus the signal's number when a signal
  ended it, and with `None` when it cannot start; it prints nothing of its own.
Errors: -
Edge cases: AC-599.7 is checked before AC-599.8, and both before AC-599.1, so a CI job that names a wrong level fails from its first run, not from the stack's first build → AC-599.7; a level that `testing.md` has and the stack's own Levels table does not is a level the stack has no command for → AC-599.7; a stack file's own commands are one simple command or none (AC-582.5, AC-583.1), so only a command of `testing.md`, which the project's main stack runs, can meet AC-599.8: such as `cd api && pytest` → AC-599.8; a stack that is only behind has built, so its tests run, and the project's own harness skips the tests not in force for it (FR-591) → AC-599.2; the check for something built is made each time the command runs, so the first build changes what a CI job does and not the CI file → AC-599.1; the project's main stack runs as any other: its levels and commands are `testing.md`'s, and one whose blocks have no `Source:` line reads as having built nothing → AC-599.1, AC-599.2; the command makes no use of a level's Gate or Environment, or of its Timeout: it sets no time limit, and CI has its own → AC-599.2; a `python` in a command is the project's and never the toolkit's own → AC-599.3; a stack that needs a shell names a script that has a `#!` line, such as `ci/test.sh` → AC-599.3; a script with no `#!` line, one that is not executable and a program not on the PATH cannot start → AC-599.6; a command that starts and itself exits 127 gets no refusal line, and one that itself exits 2 is told from a refusal the same way → AC-599.5; the command itself writes no file, whatever the commands it runs do
Tests: T-599.1 [integration], T-599.2 [integration], T-599.3 [integration], T-599.4 [integration], T-599.5 [integration], T-599.6 [integration], T-599.7 [integration], T-599.8 [integration], T-599.9 [integration], T-599.10 [integration], T-599.11 [integration], T-599.12 [integration], T-599.13 [unit], T-599.14 [integration], T-599.15 [unit]  (test-cases/stacks.yaml)
Traces: cli:prd_stacks; FR-075; FR-114; FR-583; FR-584; FR-588; FR-589; FR-598; FR-600; E-222
