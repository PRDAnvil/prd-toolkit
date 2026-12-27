<!-- Format: references/prd-format.md, "Requirement blocks". -->

# stacks: the languages a PRD configures

A PRD may configure more than one language for its areas. Each configured language is a stack, written as one
file `stacks/<stack>.md` in the PRD folder: its profile, what its build yields, the areas it is a second language
for, and what it has built. This area is the library that reads those files (`prd-toolkit/scripts/prdlint/stacks.py`)
and the lint rule that checks them (`prd-toolkit/scripts/prdlint/rules/stacks.py`). The rule is registered as
`stacks`, with the severity `error` and a description (FR-038). The same build makes the edit this area needs in the
PRD loader (`prdlint/model.py`, lint-cli), which reads section 1's `- Main stack:` line and the stack part of a
`Target:` line; what that edit does is stated here and in FR-065. A PRD that has stacks is a format-3 PRD (FR-568).
The scripts know the name of no language: a stack is a name and a file. What a stack's status is, when it is behind,
and what the status and context commands show of it are stated with those commands.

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
- A **listed area** of a stack file is an area that a row of its Areas table names, when that row gives no finding
  of AC-573.2, AC-573.3 or AC-573.4.

A finding below names its file as every lint finding does (FR-002), and its line is a line of that file; line 0
stands for an entry that is not read.

### FR-569 The stacks folder, format 3 and the Main stack line
Status: verified
Source: prd-toolkit/scripts/prdlint/rules/stacks.py:12 @f3d99c04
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
- AC-569.7 The lint command shall report a `stacks` finding only where FR-569 to FR-574 state one: a PRD that has
  no stacks folder, whose `format` is not `3`, that holds no Main stack line and whose `Target:` lines hold no
  stack part gets none, and neither does a format-3 PRD whose section 1 and stack files give none of those
  findings.
Errors: -
Edge cases: a `format` newer than this toolkit reads gives the one `frontmatter` finding and no other (FR-020), so no `stacks` finding → AC-569.1; a format-3 PRD with no stacks folder and no Main stack line gets the finding of AC-569.2 alone, and one that also holds a Main stack line gets that of AC-569.4 beside it → AC-569.2, AC-569.4; the Main stack line is read in section 1 only, so the same text in another section is prose → AC-569.3; a `stacks/` folder that holds only entries whose name starts with `.`, such as `.DS_Store`, is no stacks folder → AC-571.2; a Main stack line that names a stack with no stack file is AC-570.2's
Tests: T-569.1 [integration], T-569.2 [integration], T-569.3 [integration], T-569.4 [integration], T-569.5 [integration], T-569.6 [integration], T-569.7 [integration], T-569.8 [integration], T-569.9 [integration]  (test-cases/stacks.yaml)
Traces: cli:prd_lint; FR-020; FR-568; `prdlint/model.py`

### FR-570 An area's main stack, and a stack that has no file
Status: verified
Source: prd-toolkit/scripts/prdlint/stacks.py:89 @f3d99c04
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
Source: prd-toolkit/scripts/prdlint/stacks.py:64 @f3d99c04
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
- AC-571.4 If a stack file holds a level-2 heading line other than `## Profile`, `## Deliverables`, `## Areas` and
  `## Built`, or holds one of those four a second time, the lint command shall report `stacks` at that heading line
  with `unexpected section '## <title>'`, and shall read the section under it as none of the four.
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
Edge cases: `stacks/README.md` and `stacks/Go.md` are entries that are not stack files, and so is a folder in `stacks/`, whose contents the rule does not read → AC-571.1; the rule takes an entry's name as the folder lists it, so on a file system that ignores case `Go.md` is still no stack file, and a stack `go` then has no file → AC-571.1; a stack file is a Markdown file of the PRD folder, so the loader reads it and the prose rules check it as they check any other (FR-026); the four sections may come in any order, and `## Deliverables`, `## Areas` and `## Built` may each be absent → AC-571.4; the Profile keys the format reference names are `Language`, `Tools`, `Code`, `Unit tests`, `Standards` and `Libraries`, and the rule checks the form of every key and the presence of `Language` only: any other key of that form is accepted, and what a key's text means is read by the commands that build in a stack → AC-571.6; a line of the Profile section that does not start with `- ` is prose and is not checked → AC-571.6; a line `- Language:` with no text gives the finding of AC-571.6 and not that of AC-571.5 → AC-571.5
Tests: T-571.1 [integration], T-571.2 [integration], T-571.3 [integration], T-571.4 [integration], T-571.5 [integration], T-571.6 [integration], T-571.7 [integration], T-571.8 [integration], T-571.9 [integration], T-571.10 [integration], T-571.11 [integration], T-571.12 [integration]  (test-cases/stacks.yaml)
Traces: cli:prd_lint; FR-569; FR-026

### FR-572 A stack file's Deliverables table
Status: verified
Source: prd-toolkit/scripts/prdlint/stacks.py:262 @f3d99c04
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
Edge cases: the Runs on cell is prose and is not checked, empty included → AC-572.5; a command that holds a `|` writes it `\|` in its cell → AC-572.4; a section whose table has a header and no row gives the stack no deliverable, which is no finding → AC-572.6; `stacks.load(prd)` returns the stacks the PRD configures, by name, and the findings of FR-571 to FR-574 for them; each stack holds its name, its profile (key to text), its deliverables (name to deliverable), its areas (listed area to its Boundary globs) and its Built rows (requirement ID to status, digest and commit) → AC-572.6
Tests: T-572.1 [integration], T-572.2 [integration], T-572.3 [integration], T-572.4 [integration], T-572.5 [integration], T-572.6 [integration], T-572.7 [integration], T-572.8 [unit]  (test-cases/stacks.yaml)
Traces: cli:prd_lint; FR-571

### FR-573 A stack file's Areas table
Status: verified
Source: prd-toolkit/scripts/prdlint/stacks.py:282 @f3d99c04
Acceptance (EARS):
- AC-573.1 If a stack file's `## Areas` section holds a table whose header is not `| Area | Boundary |`, or holds
  no table, the lint command shall report `stacks` at the header line, or at the section's heading line when it
  holds no table, with `Areas header must be '| Area | Boundary |'`, and shall read no row of that section.
- AC-573.2 If the Area cell of a row is not `nfr` and the PRD folder holds no file `features/<cell>.md`, the lint
  command shall report `stacks` at that row with `area '<cell>' is not an area of this PRD`, and shall give the row
  no other finding.
- AC-573.3 If the main stack of the area a row names is the file's own stack, the lint command shall report
  `stacks` at that row with `area '<area>' has <stack> as its main stack; its Boundary is its adoption.md row`,
  and shall give the row no other finding.
- AC-573.4 If the Area cell of a row equals that of an earlier row of the table, the lint command shall report
  `stacks` at the later row with `area '<area>' appears twice`, and shall give the row no other finding.
- AC-573.5 If the Boundary cell of a row is not one or more code spans, separated by a comma and any white space,
  with nothing else in the cell, the lint command shall report `stacks` at that row with
  `area <area>: Boundary must be one or more backticked globs, comma-separated; got '<cell>'`.
- AC-573.6 If a glob of a row's Boundary cell overlaps a glob of the Boundary cell of the same area's row in
  `adoption.md`, the lint command shall report `stacks` at the stack file's row, once for each of the row's globs
  that overlaps one, with `area <area>: Boundary '<glob>' overlaps its adoption.md Boundary '<its glob>'`,
  `<its glob>` the first glob of the `adoption.md` cell, in the cell's order, that it overlaps. Two globs overlap
  when the fixed prefix of one starts with the fixed prefix of the other, a glob's fixed prefix being its text
  before its first `*`, `?` or `[`, and the whole glob when it holds none.
Errors: -
Edge cases: the checks of a row run in the order AC-573.2, AC-573.4, AC-573.3, AC-573.5, AC-573.6, and the first of the first three that reports ends the row → AC-573.2; an area that has no row in `adoption.md`, the area `nfr`, and a PRD with no `adoption.md` have no Boundary to overlap → AC-573.6; `go/**` and `go/cmd/**` overlap, `go/cmd/**` and `src/orders/**` do not, and `src/go` and `src/gopher/**` do, since the rule compares the prefixes as text → AC-573.6; an area whose main stack is the file's stack has its code under its `adoption.md` Boundary, so it has no row here → AC-573.3; the commit rule, the hooks and trace do not read a stack file's Boundary cells
Tests: T-573.1 [integration], T-573.2 [integration], T-573.3 [integration], T-573.4 [integration], T-573.5 [integration], T-573.6 [integration], T-573.7 [integration], T-573.8 [integration]  (test-cases/stacks.yaml)
Traces: cli:prd_lint; FR-570; FR-571; FR-024

### FR-574 A stack file's Built table
Status: verified
Source: prd-toolkit/scripts/prdlint/stacks.py:309 @f3d99c04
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
Edge cases: a block's area is the features file that holds its heading, and `nfr` for a block of `nfr.md` → AC-574.2; a row for a requirement that moved to an area the file does not list, or for an ID the PRD does not define, is reported, never a crash → AC-574.2; a file with no Areas table has no listed area, so each of its Built rows is reported → AC-574.2; a requirement of a listed area with no row is `approved` in the stack, which is no finding; a Digest that no longer matches the requirement's text is no finding: it is how a stack that is behind reads; a PRD change that removes a requirement need not edit a stack file → AC-574.6
Tests: T-574.1 [integration], T-574.2 [integration], T-574.3 [integration], T-574.4 [integration], T-574.5 [integration], T-574.6 [integration], T-574.7 [integration], T-574.8 [integration]  (test-cases/stacks.yaml)
Traces: cli:prd_lint; FR-571; FR-573
