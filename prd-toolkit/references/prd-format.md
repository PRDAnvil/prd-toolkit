# PRD format reference

The grammar `prd_lint.py` parses. Written for agents: follow it exactly, and the lint passes.
A PRD is a folder, `docs/prd/<project>/`, where `<project>` is a lowercase slug. The model
(`scripts/prdlint/model.py`) reads only the syntax below; prose outside it is free.

## Folder

```
prd.md                   index (14 sections)
adoption.md              the adoption map                      optional: present for an adopted project
features/<area>.md       UJ and FR blocks                      mandatory, at least one .md
nfr.md                   NFR blocks and ## Observability       mandatory
test-cases/<area>.yaml   one entry per T-id                    mandatory
testing.md  operations.md  errors.md                           mandatory
links.md                                                       optional: present when the PRD links to others
changes/CS-nnn.md                                              optional: change-set records
briefs/<scope>.md                                              optional: requester briefs
stacks/<stack>.md                                              optional: one file per stack
contracts/errors.yaml                                          mandatory
contracts/openapi.yaml, schema.sql, events.md | asyncapi.yaml,
  permissions.yaml, config.yaml, data-classification.yaml,
  dependencies/<service>.yaml, fixtures/, <custom>             optional
```

Optional files, each of which may be marked not applicable: `contracts/openapi.yaml`,
`contracts/schema.sql`, `contracts/events.md` or `contracts/asyncapi.yaml` (either one fills the
slot), `contracts/permissions.yaml`, `contracts/config.yaml`, `contracts/data-classification.yaml`,
`contracts/dependencies/`, `contracts/fixtures/`.

A file that does not exist is listed in section 1 of `prd.md`, one line each:

```
- Not applicable: `contracts/asyncapi.yaml` — no message queues
```

(The separator is an em dash, `—`.) Mandatory files are never listed as not applicable.

## Tasks

A repo has one PRD, `docs/prd/<project>/`. A sub-project of the repo (a dashboard, a service,
a feature family) is an **area** of that PRD, never a PRD of its own. A task is one unit of
work against the PRD:

| Task | Edits in the PRD | Context pack |
|---|---|---|
| New sub-project | a new area: `features/<area>.md`, `test-cases/<area>.yaml`, a row in `adoption.md` when the project is adopted | `/prd-toolkit:prd-context` without an area |
| Addition | new FR or UJ blocks in an existing area | `decide`, then `implement` |
| Update | changed blocks and a version bump | `decide`, then `implement` |
| Bug fix | the `E-nnn` entry resolved; its `known-failing` case passes | `decide`, then `implement`, for the IDs the entry touches |

Every task adds a §14 row. The PRD always describes the system as it is now; git history and
§14 record how it got there.

## prd.md frontmatter

```
---
format: 1
prd: orders
version: 1.0.0
status: Approved
owner: Sample Owner
updated: 2026-10-29
sql-dialect: postgres
---
```

| Key | Format |
|---|---|
| `prd` | `^[a-z][a-z0-9-]*$`, equal to the folder name |
| `version` | `X.Y.Z`, digits only |
| `status` | `Draft`, `In review` or `Approved` |
| `owner` | free text, required |
| `updated` | `YYYY-MM-DD` |
| `sql-dialect` | a sqlglot dialect; required when `contracts/schema.sql` exists |
| `language` | optional; a BCP 47 primary language subtag, `^[a-z]{2,3}$`; default `en` |
| `format` | optional; a whole number from 1, `^[1-9][0-9]*$`; the version of this grammar the folder is written to; default `1` |
| `trunk` | optional; the name of the branch the PRD's changes merge into; default `main` |

`language` is the language of the PRD's prose: requirement text and ACs, the glossary, test-case
`steps:`, `rubric:` items and published summaries. Field labels (`Status:`, `Acceptance (EARS):`),
IDs, YAML keys, kinds and section headings stay English. Lint reads a language's EARS openers and
vague words from its language table (see Language tables); a `language:` with no table is a
`language-table` violation (`language 'fr' has no table`).

`format` records which version of this grammar the PRD was written to;
this toolkit reads formats 1, 2 and 3. A folder written before the key existed has none and is read
as format 1, so a short PRD is never mistaken for an old one. A malformed value is a `frontmatter` violation
(`'format: 01' must be a whole number from 1`). A value above 3 means a newer toolkit wrote the
folder: lint reports it as its only finding and exits 1, because an older toolkit cannot tell a fault
from grammar it does not know. Update prd-toolkit, then run `prd hooks install` to refresh
`.prd-toolkit/`.

`trunk` names the PRD's trunk: the trunk is the branch a PRD's changes merge into.
A PRD with no `trunk` key has the trunk `main`.
`prd change land` merges the trunk, and
`prd change migrate --trunk <branch>` writes the key.
The format-2 PRDs of one repository name one trunk.

## prd.md sections

Level-2 headings, exactly these, in this order:

```
## 1. Metadata & stack      ## 8. Adoption map
## 2. Summary & goals       ## 9. Versioning
## 3. Glossary              ## 10. Design & UI
## 4. Architecture          ## 11. Requirement index
## 5. Standards registry    ## 12. Assumptions index
## 6. Skills registry       ## 13. Open questions
## 7. Contract types        ## 14. Changelog
```

A section whose subject does not apply has the body `Not applicable: <reason>`. Section 13 is
the single line `None.` when empty; open questions are bullet lines and block approval.

Section 2 may hold two optional labelled parts beside `Goals:`, `Personas:` and `Out of scope:`:
`Principles:` (bullets, each `- **<name>.** <one or two sentences>`) and `Getting started:` (numbered
steps a new user takes). A part starts at a line that begins with its label, or with the PRD
language's label from `references/languages/<code>.yaml` (`es`: `Principios:` and `Primeros pasos:`),
and runs to the next labelled line of §2 or the end of §2; text after the label on its own line
belongs to the part. Both are free Markdown, neither is required, and lint checks nothing new. The
PRD's README and the published Overview tab show them (`prdlint/overview.py` reads them, and §2's
first paragraph, the summary: its first run of non-blank lines once HTML comments are removed, never
a paragraph that starts with a label).

Tables (the header row is parsed; column names and order are fixed):

| Section | Header |
|---|---|
| 3 Glossary | `\| Term \| Meaning \| Banned synonyms \|` |
| 5 Standards | `\| Object (glob) \| Linter command \| Rules live in \| Applies to \| Decision \|` |
| 6 Skills | `\| Object or activity \| Skill \| Decision \|` |
| 7 Contract types | `\| Type \| Files (glob) \| Validator \|` |
| 8 Adoption map | the body is `See adoption.md.` or `Not applicable: new project.`; the table `\| Area \| State \| Boundary \|` lives in `adoption.md`; `sections` checks the body, the header and that each state is one of the four below; `index-consistent` checks that an area past `not started` has its `features/<area>.md` |
| 11 Requirement index | `\| ID \| Title \| Status \| File \| Since \|` (UJ, FR and NFR only) |
| 12 Assumptions | `\| ID \| Assumption \| Status \|` |
| 14 Changelog | `\| Version \| Date \| Change \| IDs \|` |

A §14 row's Change cell ends with the change's dry-run record, after its last `; `
(`dry run T-002.3, 0 open questions, 1 dismissed by quote`, or `no dry run (<why>)`).
`prd_change.py record` writes the row as `<change>; pending`, and `prd_change.py approve` writes
the record in place of `pending`: a change is recorded and not yet approved exactly when the last
§14 row's Change cell ends with `; pending`. The review verdict, `.prd-review.json` in the PRD
folder, is git-ignored (`prd_hooks.py install` adds it to `.gitignore`), never committed, linted
or counted in `prd_change.py digest`; `approve` deletes it.

A format-2 PRD's §14 header row is `| Version | Change no. | Date | Change | IDs |`.
On such a PRD, `prd change record` writes a new row's Version cell as `(patch)`, `(minor)` or `(major)`,
the level of the bump, and its Change no. cell as the `CH-nnn` it claims on the ID ledger, as
`prd change ids claim` claims an ID; the `version` key stays as it is.
`prd change land` writes the version: it merges the trunk and puts each of the branch's own rows'
version in place of its level. `prd change check` checks a range `<base>..<head>` of a format-2
PRD before it merges, and `prd change migrate` moves a format-1 PRD to format 2: `format: 2`, the
Change no. column, and the move recorded as a patch under the first change number.

Cells keep backticks; a `|` inside backticks does not split a cell. Section 7 built-in rows use
the validator `built-in`; a custom type gives a validator command that exits 0 when its files
are valid. Registry Decision values (decision 5): standards `enforced`, `declined` or
`proposed`; skills `required`, `recommended`, `declined` or `proposed`. `proposed` means the row
is undecided, and an undecided row blocks approval. A `required` skill must be installed: a
`plugin:skill` row needs the plugin in `~/.claude/plugins/installed_plugins.json` and, when that
file records an `installPath`, `<installPath>/skills/<skill>/SKILL.md`; a bare skill needs
`.claude/skills/<skill>/SKILL.md` in the home directory or the repo. A skill built into Claude
Code (`code-review`, `security-review`, `simplify`, `init`) can only be `recommended`. Adoption states: `not started`,
`extracted`, `confirmed`, `adopted`. The Boundary cell lists the area's files as backticked
globs (`features/import.md`, `src/importer/**`), comma-separated; the loader reads each
backtick span as one glob. Assumption status: `open`, `confirmed`, `corrected`, or `awaiting <who>`
(a named person, for example `awaiting Sam Rivera`; a bare `awaiting` is a violation).

The Boundary is where the commit rule applies. With an `adoption.md`, it is the globs of the `adopted` rows. A project with no `adoption.md` (a new project) has no map, so its Boundary is every path outside the PRD folder and `.prd-toolkit/`. A commit that touches a Boundary path carries a `Refs:` trailer. The grammar: the line starts with `Refs:` (case-sensitive; `refs:` is not a trailer), and its value is either exactly `none (no behaviour change)` or comma-separated IDs (spaces around a comma are fine). Every `Refs:` line in the message counts, so two lines are two lists. An ID is `UJ-nn`, `FR-nnn` or `NFR-nnn` that a block defines and that is not `removed`, or `E-nnn` that `errors.md` records. Any other key (a ticket number, say) goes in its own trailer, not in `Refs:`.

Section 9 states what counts as breaking for the project. A toolkit format migration, such as moving the adoption map, is a patch. The 0.4 migration adds the Gate column to the Levels table in `testing.md`; record it as the §14 row `format: Levels Gate column (prd-toolkit 0.4)`, a patch bump.

## Target profiles

A profile is a pack and an output language. A PRD sets a default in §1, and a `features/<area>.md`
file overrides it with a `Target:` line.

### §1 lines

Two bullet lines in `## 1. Metadata & stack` are read for the profile, `Pack:` and `Output language:`;
`- Profile:` is the authoring skill's assumption marker, and every other §1 bullet stays prose:

```
- Pack: document 1.0.0 (prd-toolkit)
- Output language: es
- Profile: [ASSUMPTION A-03: document, language es, output language es; the user writes Spanish and wants a Spanish guide]
```

- `- Pack: <name> <X.Y.Z> (<source>)`. `<name>` matches `^[a-z][a-z0-9-]*$`. `<source>` is
  `prd-toolkit` for a built-in pack, or `<plugin>@<marketplace>` for a pack in an installed plugin.
  At most one `Pack:` line. Lint reads the line whole, so it holds no marker.
- `- Output language: <code>`, a BCP 47 tag (`es`, `pt-BR`). At most one line. It appears only when it
  differs from `language:`; with no such line the output language is `language:`.
- `- Profile: [ASSUMPTION A-nn: <pack>, language <code>, output language <code>; <basis>]` is the
  authoring skill's proposal of the target profile, one assumption indexed `open` in §12 until the
  sign-off decides it. A decided PRD keeps the `Pack:` and `Output language:` lines and drops the
  marker.
- No `Pack:` line means the built-in `service` pack at whatever version is vendored (or built in,
  before the first install). It is not locked, so a 0.7 PRD needs no edit.

### The area `Target:` line

An optional line at column 0 in `features/<area>.md`, after the file's level-1 heading and before its
first level-3 heading. Blank lines and HTML comments may stand between:

```
Target: pack document 1.0.0 (prd-toolkit), output language en
Target: output language pt-BR
Target: output language en, url https://example.com/orders
Target: url https://example.com/orders
Target: stack go
Target: pack document 1.0.0 (prd-toolkit), stack go, output language en, url https://example.com/guide
```

The line holds one to four parts, comma-separated, each at most once and in this order:
`pack <name> <X.Y.Z> (<source>)`, `stack <stack>`, `output language <code>` and `url <address>`. An
omitted pack or output language inherits §1. At most one `Target:` line per file. Blocks in `nfr.md`
take §1's profile. The area's test cases (`test-cases/<area>.yaml`) belong to its profile.

The `stack` part names the area's main stack (see Stacks): `<stack>` is a stack name,
`^[a-z][a-z0-9-]*$`, and a part whose name is not one is none of the four forms. An area with no
`stack` part takes the project's main stack, §1's `- Main stack:` line.

The `url` part is the area's URL: where its output can be opened (a page, a dashboard). It is the
line's last part, and its address runs to the end of the line, so it may hold a comma. The address
starts with `http://` or `https://`, has one or more characters after it, and holds no white space;
nothing fetches it. A gate's `url` (`prd gates list --json`, a card in the decision inbox) is its
area's URL for a signoff or adoption gate, and for an approval gate whose change touches that one
area alone; an error-class gate takes its entry's `URL:` first. §1 holds no URL line. A malformed `url` part is a `pack-resolves` finding,
and the line is then read as a malformed `Target:` line: the area takes §1's pack and output
language and has no URL.

### `pack-resolves` messages

Lint rule `pack-resolves` reports each of these on the line that holds the fault:

| Message | When |
|---|---|
| `Pack: must be <name> <X.Y.Z> (<source>)` | a malformed `Pack:` line |
| `Output language: must be a BCP 47 tag such as es or pt-BR` | a malformed `Output language:` line |
| `Target: must be one or more of pack <name> <X.Y.Z> (<source>), stack <stack>, output language <code> and url <address>, comma-separated, in that order` | a `Target:` line that names no part, names a part twice or out of order, or holds a part that is none of the four |
| `Target: url must start with http:// or https:// and hold no white space` | a `url` part whose address is not well formed |
| `Target: must come before the first requirement` | a `Target:` line after the file's first level-3 heading |
| `Target: must come after the file's level-1 heading` | a `Target:` line above the level-1 heading |
| `<Label>: repeated (first at line N); one <Label>: line per PRD` | a second `Pack:` or `Output language:` line |
| `Target: repeated (first at line N); one Target: line per area` | a second `Target:` line in one file |
| `pack <name> named at <v1> and <v2>; one version per PRD` | one pack named at two versions |
| `pack <name> <X.Y.Z> (<source>) not found; looked in: <places>` | no folder resolves |
| `vendored <name> <v1>, the PRD names <v2>; run prd_hooks.py install` | the vendored copy's version differs from the named one |
| `vendored <name> has no pack.yaml; run prd_hooks.py install` | a vendored pack folder holds no manifest (it never falls through to another copy) |
| `pack <name> needs toolkit <range>; this is <version>` | the pack's `toolkit:` range excludes this toolkit |
| `pack <name>: pack.yaml: <why>` | a manifest that fails its schema, naming the key |
| `pack <name>: only the service pack may use validator built-in` | `built-in` in another pack |

### The `pack` Validator cell

A contract type a pack declares appears in §7 with the Validator cell `pack`:

```
| outline | `contracts/outline.yaml` | pack |
```

`contracts-valid` runs the resolved pack's validator for a `pack` row, from the PRD root with the
matching files appended. A `pack` row whose type no resolved pack declares is a `contracts-valid`
violation. Each target kind a pack declares (`doc:<name>` for `document`) resolves in `test-refs`
like a custom type's name.

### Upgrading a 0.7 PRD

Nothing is required. A PRD that adds `language:`, a `Pack:` line, an `Output language:` line or a
`Target:` line takes a patch bump with the §14 row `format: target profiles (prd-toolkit 0.8)`.

## Stacks

A stack is one language an area can be built in, with its tools: a stack name, `^[a-z][a-z0-9-]*$`,
and a stack file, `stacks/<stack>.md`. A PRD may configure more than one, and the scripts know the name
of no language. A PRD that has a `stacks/` folder is format 3: its frontmatter holds `format: 3`, and
every rule for a format-2 PRD applies to it. A PRD has a stacks folder when `stacks/` holds one or more
entries whose name does not start with `.`; each such entry must be a stack file, a regular file named
`<stack>.md`. Lint checks all of this section with the rule `stacks`.

### The main stack

One bullet line in `## 1. Metadata & stack` names the project's main stack:

```
- Main stack: python
```

- `- Main stack: <stack>` is the first line of section 1 that starts `- Main stack:`. A PRD that has a
  stacks folder needs the line, a PRD without the folder holds none, and no PRD holds two.
- An area's main stack is the `stack <stack>` part of its `Target:` line (see Target profiles), else the
  project's main stack. Blocks in `nfr.md` take the project's main stack. An area's `Status:` lines
  speak of its main stack.
- Every stack named on the Main stack line or on a `Target:` line has its stack file.

### The stack file

```
# Stack: go

## Profile

- Language: Go 1.27 or later
- Tools: `go version` 1.27 or later, `gofmt`
- Subject: the command `go/bin/orders`
- Build: `go build -C go -o bin/orders ./cmd/orders`
- Test roots: `go/`
- Runner setup: `go version`

## Levels

| Level | Harness command |
|---|---|
| unit | `go test -C go ./...` |
| integration | `pytest tests/integration --stack go` |

## Deliverables

| Deliverable | Step | Output | Runs on |
|---|---|---|---|
| binary-linux-amd64 | `GOOS=linux GOARCH=amd64 go build -o dist/orders ./cmd/orders` | `go/dist/orders` | Linux on Intel |

## Areas

| Area | Boundary |
|---|---|
| import | `go/cmd/orders/**`, `go/internal/**` |
| yaml | `go/yaml/**` |

## Components

| Need | Answer | Where | Areas |
|---|---|---|---|
| read command-line flags | standard | `flag` | import |
| read YAML | component | yaml | import |

## Built

| ID | Status | Digest | Commit |
|---|---|---|---|
| FR-001 | verified | 9c1e04a77b2f | 4b57c73b |
```

The file's first level-1 heading is `# Stack: <stack>`, `<stack>` the file's own name. Its sections are
`## Profile`, `## Levels`, `## Deliverables`, `## Areas`, `## Components` and `## Built`, each at most once
and in any order; only `## Profile` is required, and any other level-2 heading is a finding. A section runs
from its level-2 heading to the line before the next one. A line inside a fenced code block is no heading,
list or table line. A stack file is a Markdown file of the PRD folder, so the prose rules check it as any
other.

A stack builds an area when it is the area's main stack or its Areas table lists the area. In a PRD that
has no stacks folder no stack builds an area.

- **Profile.** Each line that starts with `- ` is `- <Key>: <text>`: the key starts with a capital letter
  of `A` to `Z` and holds no `:`, the text is not empty, and a key appears once. `- Language: <text>` is
  required. The keys are
  `Language`, `Tools`, `Subject`, `Build`, `Test roots`, `Runner setup`, `Code`, `Libraries` and
  `Practices`; lint accepts any other key of that form. A Profile line with any other key is a
  **setting**, a value the stack's code must hold, such as
  ``- Module path: `example/hello`, in `go/go.mod` ``. A line that does not start with `- ` is prose. A
  build in the stack reads six of the named keys:
  - `Tools`: the first word of each code span names a program the stack's build needs. Lint checks
    nothing in this line. In the generated CI file, a `standards-<n>` job whose linter command starts
    with one of these words runs the stack's `Runner setup` commands first. A code span of two or more
    words with `<version> or later` after it has its version checked: `prd stacks tools` runs the span and
    reports a version that is lower or that it cannot read. `` `go` 1.27 or later `` checks that `go` is
    there and reads no version.
  - `Subject`: what a test runs to reach this stack's build of an area, in prose. A stack that has a
    level other than `unit` needs the line, and then the file of the project's main stack needs one too:
    shared tests run against either build.
  - `Build`: **one simple command in backticks** (see testing.md), which makes the stack's local build.
    A stack with nothing to build has no such line.
  - `Test roots`: one or more backticked directories, comma-separated, where the stack's own tests live.
    Each is inside the repository (not `.`, no leading `/`, no `..` part), and none equals, is inside
    or holds a test root of `testing.md`. A stack that has the level `unit` needs the line.
  - `Runner setup`: one or more backticked commands, comma-separated.
  - `Practices`: only `none (<reason>)`, the owner's decision that this stack's code needs no practices
    (see Practices before code).
- **Levels.** One row per level the stack's tests run at, under the header
  `| Level | Harness command |` or `| Level | Harness command | Timeout |`. Level is a level of the
  Levels table of `testing.md`, once in the table; its Environment and Gate are those of its
  `testing.md` row. Harness command is one simple command in backticks, and a `|` in it makes it no
  simple command, however the cell escapes it. At a level other than `unit` it may not be the command
  `testing.md` gives that level, word for word: that one tests the build of the project's main stack.
  Timeout is empty or a whole number of seconds of at least 1.
  The file of the project's main stack has no `## Levels` section: its levels are those of `testing.md`.
  Any other stack with no `## Levels` section, or with a table that has no row, has no levels.
- **Deliverables.** One row per deliverable, a thing the stack's build yields and a release ships, under
  the header `| Deliverable | Step | Output | Runs on |`. Deliverable is a name of a stack name's form,
  once in the table. Step is one backticked command, or `none`. Output is one backticked path or glob.
  Runs on is prose and is not checked. A file with no `## Deliverables` section has one deliverable,
  `code`, with no step.
- **Areas.** One row per area the stack is a second language for, or gives a Boundary to (below), under
  the header `| Area | Boundary |`. Area is `nfr` or an area of the PRD (`features/<area>.md`), once in the
  table. An area whose main stack is this stack has a row only when the PRD has no `adoption.md` and the
  stack is not the project's main stack; that row gives the area's Boundary and nothing else. Boundary is
  one or more backticked globs, comma-separated. Trace compares it with the area's `adoption.md` Boundary
  (see What trace and the commit rule read).
- **Components.** One row per need, something an area's requirements rely on that the language must supply,
  such as reading YAML, under the header `| Need | Answer | Where | Areas |`. Need is prose, compared as
  written. Answer is `standard` (the language's own library), `library` (a named one, with its version) or
  `component` (an area of this PRD that supplies the need). Where is prose for the first two, and for a
  component the name of an area this stack builds; it is never empty. Areas is one or more areas this stack
  builds, comma-separated: those whose need it is. An area's name may stand in backticks. A Need may have
  more than one row, each for other areas: it is given once for each area. A component may not rely on
  itself, directly or through others: each area of a component's row relies on that component. The file of
  the project's main stack may have the section too. A component whose main stack is not the project's
  main stack takes no part in a deploy, because a deploy ships only the project's main stack today.
- **Built.** One row per requirement the stack has built, under the header
  `| ID | Status | Digest | Commit |`. ID is a UJ, FR or NFR of an area the Areas table lists, once in
  the table. Status is `built`, `verified` or `live`; a requirement of a listed area with no row is
  `approved` in the stack. Digest is 12 hexadecimal digits (`0` to `9`, `a` to `f`). Commit is not
  checked, and neither is the row of a removed requirement.

A section's table starts at its first line that starts with `|`, the header line; a delimiter line may
follow, and each line that follows directly and starts with `|` is a row. A cell is the text between two
`|` characters, and `\|` is a `|` inside a cell, as in a command that pipes. A row with fewer cells than
the header has empty cells in their place.

### A stack's test cases

A test case applies to a stack when the stack builds the case's area, the name of its test-cases file
without `.yaml`, and the case holds no `stacks:` key or a `stacks:` list that names the stack (see Test
cases). A stack has levels when its Levels table gives it one or more. For each stack that has levels,
lint checks two things:

- a test case that applies to the stack, at the level `unit` or at a level whose Gate in `testing.md` is
  `build`, has a row for that level in the stack's Levels table. Add the row, or leave the stack out of
  the case with a `stacks:` key. A case at a deploy-gate level is not checked.
- an acceptance criterion of an area the stack builds, when test cases name it, has one or more that
  apply to the stack.

### A requirement's status in a stack

The Digest cell holds the digest of the requirement as the stack built it: the first 12 hexadecimal
digits of the SHA-256 of the block's text, without its `Status:` and `Source:` lines, and of its test
cases. A test case whose `stacks:` key does not name a stack is left out of the digest in that stack,
so a case added for one stack leaves the others where they are.
A requirement of a listed area has, in that stack, the Status of its Built row while the row's
Digest is the requirement's digest now. One whose row holds another digest
is behind in that stack and reads `approved` there, until the stack builds it again. One with no row
reads `approved` and is not behind, and one whose `Status:` line says `removed` reads `removed`. A Digest
that no longer matches is no lint finding. `prd status` prints, in its Stacks part, one line per stack and
listed area with these counts, and `prd status --stack <stack>` prints one stack's lines alone.

### Practices before code

A stack that has built nothing may start a build only when a `code` practice from an approved source
names it, or its Profile holds the line `- Practices: none (<reason>)`:
`prd stacks ready <prd_dir> <stack> --area <area>` prints a `refused:` line and exits 1 when neither
holds. The Stack column of `practices.md` names the stack a practice is for (see practices.md).

`prd stacks ready` also refuses while a component the area relies on is not verified in that stack,
whether or not the stack has built anything: it prints a `refused:` line for each such component and
exits 1.

### A stack's CI jobs

In the generated CI file, each level of a stack other than the project's main stack whose `testing.md`
row has the Gate `build` gets the job `test-<stack>-<level>`, which runs
`prd stacks test <prd_dir> <stack> <level>`: the stack's `Build` command, when it has one, and then the
level's Harness command. For a stack that has built nothing it runs neither and passes.

### What trace and the commit rule read

Trace reads citations under the test roots of `testing.md` and of every stack file. For each stack that
has built a requirement, a unit case is cited under that stack's own test roots, and a case of any other
level under any root.

A stack's test root that is, holds or lies inside the PRD folder or `.prd-toolkit/` is a trace finding,
and trace takes no citation from it.

The commit rule covers a stack file's Boundary for an adopted area, as it covers the area's own, that of
its `adoption.md` row.

A tracked file inside both a stack's Boundary for an area and the area's own is a trace finding.

### `stacks` messages

Lint rule `stacks` reports each of these on the line that holds the fault; a file of `stacks/` that is not
a stack file is reported at line 0:

- on `prd.md`: `stacks/ needs format: 3 in the frontmatter`,
  `format: 3 needs a stacks/ folder that holds a file stacks/<stack>.md for each stack`,
  `stacks/ needs a '- Main stack: <stack>' line in section 1`, `Main stack: needs a stacks/ folder`,
  `Main stack: must be a stack name: a lowercase letter, then lowercase letters, digits or hyphens` and
  `Main stack: repeated (first at line <n>); one Main stack: line per PRD`
- on `prd.md` or a features file, at the line that names the stack: `stack <stack> has no file stacks/<stack>.md`
- on an entry of `stacks/`:
  `'<name>' is not a stack file; a stack file is stacks/<stack>.md, <stack> a lowercase letter, then lowercase letters, digits or hyphens`
- on a stack file's heading, sections and Profile: `heading must be '# Stack: <stack>'`,
  `unexpected section '## <title>'`, `Profile needs a '- Language: <text>' line`,
  `Profile line must be '- <Key>: <text>'` and `Profile: <Key>: repeated (first at line <n>)`
- on the Profile lines a build reads, at the line or at the `## Profile` heading:
  `Profile: Build: must be one simple command in backticks; got '<text>'`,
  `Profile: Test roots: must be one or more backticked directories, comma-separated; got '<text>'`,
  `Profile: Test roots: '<entry>' is not a directory inside the repository`,
  `Profile: Test roots: '<entry>' overlaps testing.md's test root '<root>'`,
  `Profile: Runner setup: must be one or more backticked commands, comma-separated; got '<text>'`,
  `Profile: Practices: must be 'none (<reason>)'; got '<text>'`,
  `Profile needs a '- Subject: <text>' line: shared tests run against this stack's build` and
  `Profile needs a '- Test roots: <directories>' line: this stack's unit tests need their own place`
- on its Levels section and table:
  `Levels: <stack> is the project's main stack; its levels are testing.md's`,
  `Levels header must be '| Level | Harness command |' or '| Level | Harness command | Timeout |'`,
  `level '<cell>' is not a level of testing.md`, `level '<level>' appears twice`,
  `level <level>: Harness command must be one simple command in backticks; got '<cell>'`,
  `level <level>: Timeout '<cell>' is not a whole number of seconds of at least 1` and
  `level <level>: Harness command is testing.md's own, so it would test the build of <main>`
- on its Deliverables table: `Deliverables header must be '| Deliverable | Step | Output | Runs on |'`,
  `deliverable '<cell>' is not a name: a lowercase letter, then lowercase letters, digits or hyphens`,
  `deliverable '<name>' appears twice`,
  `deliverable <name>: Step must be one backticked command or none; got '<cell>'` and
  `deliverable <name>: Output must be one backticked path or glob; got '<cell>'`
- on its Areas table: `Areas header must be '| Area | Boundary |'`,
  `area '<cell>' is not an area of this PRD`,
  `area '<area>' has <stack> as its main stack; its Boundary is its adoption.md row`,
  `area '<area>' appears twice` and
  `area <area>: Boundary must be one or more backticked globs, comma-separated; got '<cell>'`
- on its Components table: `Components header must be '| Need | Answer | Where | Areas |'`,
  `Components: Need is empty`, `need '<need>' appears twice for the area <area>`,
  `need '<need>': Answer '<cell>' is not one of standard, library, component`,
  `need '<need>': Where is empty`,
  `need '<need>': component '<name>' is not an area this stack builds`,
  `need '<need>': Areas is empty`, `need '<need>': area '<entry>' is not an area this stack builds` and
  `need '<need>': component <component> relies on itself: <areas>`, `<areas>` the circle, joined by ` -> `
- on its Built table: `Built header must be '| ID | Status | Digest | Commit |'`,
  `'<cell>' is not a requirement of an area this stack lists`, `<ID> appears twice`,
  `<ID>: Status '<cell>' is not one of built, verified, live` and
  `<ID>: Digest '<cell>' must be 12 hexadecimal digits`
- on a test-cases file, at the case's `stacks:` line: `<T-id>: stacks: needs a stacks/ folder`,
  `<T-id>: stacks: must be a list of one or more stack names`,
  `<T-id>: stacks: <name> is not a stack of this PRD` and
  `<T-id>: stacks: <name> does not build the area <area>`
- on a test-cases file, at the case's `level:` line:
  `<T-id>: level <level> has no row in the Levels of stack <stack>`
- on a features file or `nfr.md`, at the criterion's line: `<AC-id>: no test case applies to stack <stack>`

## Language tables

A language table is `references/languages/<code>.yaml` in the toolkit, or `languages/<code>.yaml` in a
pack the PRD names (the toolkit's own wins when both exist). `en.yaml` reproduces 0.7 exactly. Keys:

| Key | Holds |
|---|---|
| `language` | the code; equals the file name |
| `openers` (in `ears`) | the words an EARS AC may start with, as whole words (`When`, `While`, `If`, `Where`) |
| `ubiquitous` (in `ears`) | a regex for the ubiquitous form (`^The \S.*? shall\b`) |
| `ubiquitous_hint` (in `ears`) | how the form reads in a message (`'The <thing> shall'`) |
| `modal` (in `ears`) | a regex for the modal verb an AC must hold (`\bshall\b`) |
| `modal_word` (in `ears`) | the modal verb as a word, for messages (`shall`) |
| `vague` | a list of words and phrases `vague-word` rejects, case-insensitive whole words |
| `labels` | the page chrome `prd_publish.py` prints; a missing key falls back to `en` |

`ac-ears` accepts an AC that starts with one of `openers` or matches `ubiquitous`, and its message
names the language's openers. `vague-word` keeps the "measurable number on the line" exemption.
The `labels` keys are the ones in `references/languages/en.yaml`.

## Lint output

One line per finding: `<file>:<line>: <rule>: <message>`. A rule of severity `warn` prints
`<file>:<line>: warn: <rule>: <message>`. The exit code counts
errors only, so a warning never fails a gate. `prd_lint.py --list-rules` prints each rule's severity.

## Requirement blocks

Heading `### <ID> <title>` at level 3, in `features/*.md` (read in sorted file order) or `nfr.md`.
`<ID>` is `UJ-nn`, `FR-nnn` or `NFR-nnn`. A block runs to the next heading of level 3 or
shallower. Field lines start at column 0; a continuation line is indented two or more spaces.

```
### FR-012 Reject a duplicate order import
Status: live (since 1.2.0)
Flow: 1. Importer reads a file → 2. computes order_key → 3. looks up orders.order_key
      → 4a. new: inserts  4b. exists: skips and logs
Acceptance (EARS):
- AC-012.1 When an imported row's order_key already exists, the importer shall skip the
  row and log IMPORT_DUPLICATE.
- AC-012.2 If the import file is empty, the importer shall finish with status `empty`.
Errors: IMPORT_DUPLICATE, IMPORT_EMPTY (contracts/errors.yaml)
Edge cases: the same key twice in one file → AC-012.1
Tests: T-012.1 [integration], T-012.2 [unit]  (test-cases/import.yaml)
Traces: UJ-02; `orders.order_key` UNIQUE; fixture orders/one_existing
```

An optional `Source: <path>:<line> @<sha>` field line (continuation lines allowed) records the code
a block was read from when an existing system is adopted. An `as-built` block must have one
(`index-consistent`). `Source:` means where the code that implements the block is: provenance for an
`as-built` block, a pointer for a built one (`/prd-toolkit:prd-build` writes it at close). It is
optional outside `as-built`.

- `Status:` is `approved`, `built`, `verified`, `live`, `as-built` or `removed`, optionally
  followed by `(since X.Y.Z)`. `live` always carries `since`. Status moves go
  `approved → built → verified`. A status move is progress, not behaviour: no version bump, no
  §14 row, no re-approval. The block and its §11 row move together, written at a build's close.
- `Acceptance (EARS):` lists `- AC-nnn.n <text>` items. `nnn` equals the parent's number. The
  text starts with When, While, If, Where or "The <thing> shall"; extra lines are indented.
- A removed AC keeps its line, with `(removed in X.Y.Z)` between the ID and its original
  text: `- AC-001.3 (removed in 2.0.0) If the import file is empty, …`. Its test cases are
  deleted, and its T-ids leave the `Tests:` line. `ac-ears`, `ac-has-test` and `vague-word` skip
  it; a test case whose `ac:` cites it, or an `x-prd-ids` or `Traces:` entry that does, is an
  `id-removed-reused` violation.
- On a format-2 PRD a removed AC is marked `(removed in CH-nnn)` and a removed requirement's
  status is `Status: removed (since CH-nnn)`, `CH-nnn` the change number of the PRD change that
  removed it, in place of `X.Y.Z`.
- On a format-2 PRD a requirement made live before its change lands, such as one an adoption
  confirms, has the status `Status: live (since CH-nnn)` and the §11 Since cell `CH-nnn`, `CH-nnn`
  the change number of that change. `prd change land` writes the landed version in their place.
- `Errors:` is a comma-separated list of catalogue codes, then an optional parenthetical.
  Use `Errors: -` for none.
- `Tests:` lists `T-nnn.n [level]` items, then `(test-cases/<area>.yaml)`. Blocks in `nfr.md`
  pair with `test-cases/nfr.yaml`. A UJ block has no ACs and no tests.
- A marker `[ASSUMPTION A-nn: text]` may appear in any text file of the PRD folder (markdown
  prose, or YAML, SQL and JSON values and comments); it must be indexed in section 12. A
  `[NEEDS CLARIFICATION: …]` marker is found in the same files, and none may remain once the
  status is `In review` or `Approved`. Fixture data under `contracts/fixtures/`, other file
  types (custom-type files such as `.lkml`), and hidden or editor-backup files are not scanned.
- Literal angle-bracket text in prose (for example `<the data_state>`) goes in a code span: the
  `placeholder` rule flags bare `<name>` text as an unfilled template slot, and lint ignores code spans.

### Decisions the grammar rests on

1. FR and NFR share one number sequence, so `AC-012.1` has exactly one parent. Both `FR-004`
   and `NFR-004` is an `id-unique` violation.
2. T-ids are numbered per requirement: `T-012.n` belongs to FR-012 or NFR-012, and its test
   case's `ac:` names one `AC-012.x` of that requirement.
3. Assumptions carry IDs: `[ASSUMPTION A-nn: text]`, indexed by `A-nn` in section 12. An `open`
   assumption blocks approval. `awaiting <who>` is for intent only the named person can
   confirm: the user has named that person, and the row is allowed while the PRD is Approved.
4. A test case `target` is `<kind>:<name>`, kind one of `op`, `table`, `event`, `job`,
   `component`, `page`, `code` or a custom type named in section 7.
5. Registry rows carry a `Decision` column (values above).
6. IDs are never reused. The next free FR or NFR number is the highest FR or NFR number in
   the PRD, removed ones included, plus 1. The next free AC number in a block is the highest
   AC number in that block, removed ones included, plus 1. The next free T number for a
   requirement is the highest it has ever used plus 1, counting the T-ids that `Tests:` lines,
   `test-cases/` and section 14 changelog rows name, since a deleted test case survives only
   in the changelog. The next free UJ number is the highest UJ number in the PRD, removed ones
   included, plus 1, written with two digits (`UJ-03`). A removed requirement keeps its block and
   index row with status `removed`; a removed AC keeps its line, marked as above. Every removed
   ID, T-ids included, is listed in the IDs cell of the changelog row for the version that
   removes it. The changelog row of a change that renumbers a block, because another block holds
   its ID, notes `renumbered <old> -> <new>` in its IDs cell (`prd change record --renumbered
   <old>=<new>`); the renumbered block keeps each AC's and T-id's suffix. `prd_change.py ids next
   <prd dir> <FR|NFR|UJ|AC-<nnn>|T-<nnn>>` prints the next free ID by these rules.
7. A format-2 PRD takes every new ID from `prd change ids claim`. The claim records each ID on
   the ID ledger, the file `<PRD folder name>.ids` on the branch `prd-ids`, as one line
   `<ID> <YYYY-MM-DD> claim`. When the file does not exist yet, the claim first seeds it with one
   `<ID> <YYYY-MM-DD> seed` line per ID sequence, naming the highest number the PRD's branches
   already use.

## Test cases

`test-cases/<area>.yaml` is a mapping from T-id to a case. Every case has all eight
sufficiency elements:

```yaml
T-012.2:
  ac: AC-012.2
  level: unit                             # a level defined in testing.md
  target: code:importer.import_file       # <kind>:<name>
  environment: local                      # an environment from testing.md
  identity: none                          # or a test identity from permissions.yaml
  preconditions: [orders/one_existing]    # fixture names, or mock:<service>
  input:
    file: orders/dup_key_in_file.csv      # relative to contracts/fixtures/; or inline values
  expect:
    output: {status: ok, inserted: 1, skipped: 1}
    effects:
      - "log: IMPORT_DUPLICATE once"
    errors: []                            # codes from contracts/errors.yaml
    leaks: none                           # nothing classified in the testing.md Leak checks sinks
```

- `target` resolves against the contracts: `op:` an `operationId`, `table:` a table in
  `schema.sql`, `event:` and `job:` a `### name` heading in `events.md`. In a PRD with `links.md`, a
  target of an upstream's item is `<kind>:<prd>/<name>` (`cli:greet/greet`, `table:transform/orders_daily`);
  it resolves in `contracts/upstream/<prd>/`. See `links.md`.
- A precondition is a fixture name (a path under `contracts/fixtures/` without the extension) or
  `mock:<service>` (a file in `contracts/dependencies/`).
- An acceptance case adds `steps:` (plain-language actions) and `signoff:` (the business owner).
  Its rules (observable results only, fresh data on persistent environments, a step per
  expectation) are in [test-levels.md](test-levels.md).
- `known-failing: E-nnn` (optional) marks a case that fails on purpose until the code is fixed. The
  entry must be in `errors.md` and still open; a resolved or unknown entry is a `test-refs`
  violation. The test for such a case is a strict expected failure in the harness's own way (pytest
  `xfail(strict=True)`, jest `test.failing`) and its citation reads `@prd <T-id> known-failing <E-nnn>`.
  A `/prd-toolkit:prd-build --fixes E-nnn` removes the line before its step 7 trace: once its T-id passes, or, at a
  deploy-gate level, once the tester's un-mark is committed; no other build edits one.
- `symptom:` (optional, beside `known-failing:` only) is what the run shows while the bug is open, in plain
  language, one observable symptom. The test then treats only that symptom as the expected failure. A
  `known-failing:` case with no `symptom:` is a `test-refs` warning (any failure would pass as the known one);
  a `symptom:` without `known-failing:` is a `test-refs` error. A blank `symptom:` counts as absent.
- A custom contract type whose files are YAML mappings makes `<type>:<name>` resolvable: `<name>`
  must be a top-level key of one of the type's `.yaml` files under `contracts/` (`test-refs`). A
  type whose files are not YAML mappings there is not checked. A custom type whose glob matches no file is a `contracts-valid`
  violation.
- `refs:` (optional) lists what the case depends on outside its contracts: each entry is a path
  in the PRD folder, optionally followed by `#` and the exact text of a heading in that file
  (`prd.md#Component: MyLinksPage`, `testing.md#Harness`). The dry-run tester reads every entry.
  An entry whose file or heading does not exist is a `test-refs` violation.
- `stacks:` (optional) lists the stacks the case applies to, in a PRD that has a stacks folder (see
  Stacks): a list of one or more stack names, each a stack the PRD configures that builds the case's
  area, the name of its test-cases file without `.yaml` (`stacks: [go]`). A case with no `stacks:` key
  applies to every stack that builds its area. A case that names only some of them is how a difference
  between two builds is written: a case without the key states what holds for every build, and one case
  per stack states that stack's own wording. Lint checks the key with the rule `stacks`.
- A mapping key repeated in a file is an `id-unique` violation; the first value is kept.

## Judged cases

A case is judged when its `expect` has `rubric:`. It keeps the eight sufficiency elements;
`rubric:` and `threshold:` take the place of `output:`:

```yaml
T-004.2:
  ac: AC-004.2
  level: judged
  target: doc:install-guide
  environment: local
  identity: none
  preconditions: []
  input: {reader: has never used a terminal}
  expect:
    rubric:
      - Each step in Install names one action the reader performs
      - No step relies on a tool that Requirements does not list
      - First run shows the command and the output the reader will see
    threshold: 0.66
    runs: 3
    errors: []
    leaks: none
```

- `rubric:` is a non-empty list of non-empty strings, in the PRD's `language:`. Each item is one claim
  a grader can prove with a quote from the output.
- `threshold:` is a number in (0, 1]. `runs:` is optional, an integer of at least 1, default 3.
- `output:` must be absent. `effects:`, `errors:` and `leaks:` keep their usual meaning.
- Lint rule `judged-case` reports a missing or malformed `rubric:`, `threshold:` or `runs:`, and an
  `output:` beside `rubric:`.
- The test calls `prd_judge.py <prd dir> <T-id> <output file>` and asserts its exit code. It never
  grades. The citation stays `@prd <T-id>`.

## links.md

Optional, beside `prd.md`. With no `links.md` a PRD has no links and nothing here applies to it.

```
# Links

## Upstreams

| Upstream | Location | Version | Commit | Needs |
|---|---|---|---|---|
| greet | `../greet` | 1.1.0 | 4f1c9a2 | live in staging |

## Consumers

| Consumer | Location |
|---|---|
| dashboards | `git@example.com:org/bi.git#docs/prd/dashboards` |
```

- **Upstream / Consumer:** the other PRD's `prd:` slug, unique within its table.
- **Location:** a backticked path to the other repository's root, relative to this one, or a git URL
  followed by `#<PRD folder>`. A path location's PRD is `docs/prd/<slug>`.
- **Version / Commit:** the lock: the upstream's `version:` and the upstream commit (7 to 40 hex
  digits) the snapshot came from. Only `prd_links.py sync` writes them; both are empty before the first sync.
- **Needs:** `verified` or `live in <env>`, `<env>` an environment of the upstream's `operations.md`.
  Empty means `live in` the Environment of the first `deploy`-gate level in `testing.md` Levels order;
  with none, `verified`.

Adding `links.md` is a patch bump, recorded as the §14 row `format: links.md (prd-toolkit 0.7)`.

**The prefix.** A reference to an upstream item puts the upstream's slug and a `/` before the name:
a test case `target:` and a `Traces:` token are `<kind>:<prd>/<name>`; prose (`schema-refs`) is
`` `<prd>/<table>.<column>` ``. A target or token `<kind>:<a>/<b>` is prefixed when `<a>` matches
`[a-z][a-z0-9-]*` and `<kind>` is not `code`; a prose span is prefixed only when `<a>` names an
Upstreams row, so `src/importer.py` stays prose. The kinds that cross are `op`, `table`, `event`,
`job` and a custom type whose files are YAML mappings; `code:` never crosses, and a prefixed
`component:` or `page:` is refused (`kind '<kind>' does not cross repositories`). A PRD without
`links.md` reads every target as before.

**The snapshot.** `contracts/upstream/<prd>/` holds only the cited items, written by
`prd_links.py sync` in files named as in the upstream's `contracts/`: SQL statements and events.md
sections copied verbatim; OpenAPI operations and custom YAML keys re-emitted from the parsed YAML
(comments and flow style are not kept). They are a table's `CREATE TABLE` and `COMMENT ON` lines (`schema.sql`), an operation with every `components` entry it `$ref`s and the
`info` block (`openapi.yaml`), an event or job's `### <name>` section (`events.md`), and the cited
top-level keys of a custom YAML type. `--` comment lines directly above a cited `CREATE TABLE` travel
with it; `/* */` comments directly above it are not copied. An item of `contracts/asyncapi.yaml` is not
citable across repositories. Never edit a snapshot by hand.

Each snapshot file starts with one comment line in its own syntax (`-- ` for `.sql`, `# ` for `.yaml`,
`<!-- … -->` for `.md`):

```
Snapshot of <prd> <version> at <commit>, written by prd_links.py sync. Do not edit.
```

A custom type's file adds ` Type: <kind>.` after it, and `schema.sql` adds ` Dialect: <dialect>.`,
because the downstream PRD declares neither.

**The change-set record.** `changes/CS-nnn.md` (three digits, per PRD, never reused) is written only by
`prd_links.py changeset`: `# CS-nnn <title>`; `Started: YYYY-MM-DD in <prd>`; `Status:` `proposed`,
`approved`, `running`, `stopped: <prd>: <reason>`, `done` or `abandoned`; one `Approval: YYYY-MM-DD,
"<reply>"` line per approval (an amendment adds ` (amendment)`); a table
`| Order | PRD | Location | Branch | Version | IDs | Waits for | Target | State |`; `## Log` with
`- YYYY-MM-DD <text>` lines; and, once closed, `## Merge order`. State and Target are `proposed`,
`approved`, `built`, `verified` or `live in <env>`, in that order; a stop is on Status and in Log, never
in State. The branch in every member is `cs-<nnn>-<slug>`.
On a format-2 PRD `prd links changeset new` claims the record's number on the ID ledger.
A change-set row's Version may read `<base> → CH-nnn` for a format-2 member.

**The trailer.** A commit made for a change set carries `Change-set: <prd>/CS-nnn` beside `Refs:`,
matched by `^Change-set:[ \t]*([a-z][a-z0-9-]*/CS-\d{3})[ \t]*$` (multiline). When `<prd>` is this
repository's PRD, the record must exist; elsewhere only the form is checked.

## practices.md

Optional, directly in the PRD folder beside `prd.md`: where a platform's good practice comes from, and
the practices taken from it. A `practices.md` in a subfolder is not the record. With no `practices.md`
a PRD has no sources and no practices, the rule `practices` reports nothing, and the implement context
pack has no Practices part. The empty file is `templates/prd/practices.md`.

```
# Practices

## Sources

| ID | Title | Location | Covers | Read | Decision |
|---|---|---|---|---|---|
| S-01 | Python style guide | https://example.com/python-style | Python | 2026-11-01 | approved |
| S-02 | Team notes on imports | `docs/notes/imports.md` | the importer | 2026-11-02 | declined |

## Practices

| ID | Source | Object (glob) | Applies to | Practice |
|---|---|---|---|---|
| P-01 | S-01 | `src/**/*.py` | code | Each public function has a docstring. |
| P-02 | S-01 | - | prd | Each acceptance criterion names one observable result. |
```

Each table is the first pipe table under its level-2 heading, `## Sources` or `## Practices`; a
heading or a table that is missing reads as no rows of that kind.

The Practices table may have a sixth column, headed `Stack`, which counts only in a PRD with a stacks
folder: the one stack the practice is for. Empty, `-` or no column means every stack. A `code` practice
that names a stack enters every implement pack for that stack, whether or not a file matches its glob,
with its glob after its source; it enters no pack for another stack.

In a PRD with a stacks folder, a sixth heading that reads `stack` in another case, or in backticks, is a
finding. No other heading is checked: the cells are read by position, in the orders above, so keep the
columns in that order. A row is split as a section 5 row is (a `|` inside backticks does not end a cell), each cell is stripped, a missing cell
reads as empty, and the cells after the last column are ignored. Backticks are removed from a
source's ID, Location, Read and Decision and from a practice's ID, Source, Object (glob) and Applies
to; Title, Covers and Practice are read as written.

- **ID:** `S-nn` for a source and `P-nn` for a practice: the letter, `-` and two digits, never reused,
  once in its table. `prd change ids next docs/prd/<slug> S` and `… P` print the next free one: the
  highest number in the table, a declined source included, or in the IDs cells of the §14 changelog,
  where a removed one survives, plus 1; `S-01` and `P-01` when there is none.
- **Title, Covers:** the source's name, and what it is a source for (a platform, a language, a tool or
  an activity).
- **Location:** a URL, or a path inside the repository in backticks. Lint never reads or fetches it.
- **Read:** the date the source's content was read, `YYYY-MM-DD`, a day of the calendar.
- **Decision:** `approved`, `declined` or `proposed`. A `proposed` source blocks approval: lint reports
  one while the PRD's `status` is `Approved`. A `declined` source stays in the table.
- **Source:** the `S-nn` of the Sources table the practice was taken from: an `approved` source, or a
  `proposed` one while the PRD is not `Approved`, so one change can propose a source with its
  practices.
- **Object (glob):** the files a `code` practice applies to, in backticks, a glob as a section 5 row's
  (the whole path against the glob, `**/` zero or more folders, `**` any characters, `*` any characters
  but `/`, `?` one character but `/`); `-` for a practice about the PRD itself. A `code` practice needs
  one. A glob that matches no file is no finding.
- **Applies to:** `code` or `prd`. A `code` practice whose glob matches a path of the area enters the
  implement context pack's Practices part as `<id> (<source>): <practice>`, or the part says `None.`; a
  `prd` practice never enters a pack.
- **Practice:** one sentence a reader can answer yes or no to.

A rule a linter can check is a section 5 row instead, and the row names its source by writing the
`S-nn` in its Rules live in cell beside the rule file (`` `pyproject.toml`, S-01 ``). Each `S-nn` a
Rules live in cell names (not part of a longer word: `CS-01` names none) must be a source of the
Sources table that is `approved`, or `proposed` while the PRD is not `Approved`.

The rule `practices` (severity `error`) reports, at the row's line: a malformed or repeated ID, a
Decision that is none of the three, a `proposed` source on an `Approved` PRD, a practice whose Source is
not in the table or not approved, an Applies to that is not `code` or `prd`, a `code` practice with no
glob, a Read that is not a date, and a section 5 row that names a missing or unapproved source. At the
Practices table's header row it reports
`the sixth heading of the Practices table is '<cell>'; write Stack, or no practice names a stack`.
`prd practices docs/prd/<slug>` lists the sources and then the practices, every row included;
`--paths <path> …` lists only the `code` practices whose glob matches one of the paths; `--json` prints
`{"interface": 1, "kind": "practices", "sources": […], "practices": […]}`.

## briefs/

Optional: a page for the person who asked for a change, the requester. Each brief is a Markdown file
directly in the folder `briefs/` of the PRD folder, `briefs/<scope>.md`, whose scope is an area of this PRD
or a change set `CS-nnn` with a record under `changes/`. A file under `briefs/` that is not directly in
it, or whose name does not end in `.md`, is no brief. Lint reads a brief through the seven brief rules
alone: no other rule reads an ID, a marker or a placeholder in it. `prd brief` (the plugin's, never the
vendored copy's) scopes, checks, renders and collects a brief.

**Front matter.** A YAML mapping between two `---` lines, every date or time kept as the text written:

```
---
brief: <scope>                  the file's name without .md: an area, or CS-nnn
title: <the page's title>
requester: <a name, never an address>
state: proposed | in-development | live
made-from: {<prd>: <X.Y.Z>, …}  each member PRD's version, written by prd brief scope
rev: <a whole number from 1>
output: <where the rendered page goes>        optional
figures:                                       optional
  - id: F1
    label: <what the figure is>
    value: <one value>          or rows: {columns: [...], data: [[...], ...], more: {rows, total}, total}
    sql: <the query it was read with>
    as-of: 2026-12-05T15:20:00Z
    source: <where it was read>  optional
---
```

`brief`, `title`, `requester`, `state`, `made-from` and `rev` are required; `output` and `figures` are
optional. A figure has `value` or `rows`, never both, at most 20 `data` rows, and the text cites it as
`{{F1}}`.
A brief's `made-from` value may be `CH-nnn`, a format-2 member's change number while that change has not landed.

**Sections.** The body's level-2 headings are, in this order: `## Why`, `## What you'll see`,
`## How the numbers are decided`, `## Questions for you`, `## What it won't do`,
`## How you'll know it's right` and `## What happens next`, then optionally `## Answers` last, which
`prd brief collect` writes. A section with nothing to say holds the one paragraph `Nothing yet.`

**Markers.** HTML comments the page never shows:

- `<!-- ids: … -->` ends each paragraph, list item or table row of What you'll see, How the numbers are
  decided and What it won't do, naming the IDs the claim rests on (`FR-nnn`, `NFR-nnn`, `UJ-nn`,
  `AC-nnn.n`).
- `<!-- q: open … -->`, on the line after a question heading `### Q<n> <title>`, names the IDs the
  question would settle; `<!-- q: noticed evidence="…" figures=… -->` marks a question raised by
  something noticed, with `evidence="<path>:<line>"` or `"<path>:<first>-<last>"`, `figures=<Fn>[,<Fn>]`,
  or both.
- `<!-- pack: <pack> area=<area> -->` and `<!-- /pack -->` open and close a pack block, which
  `prd brief scope` fills with the output of the area's pack renderer; blocks are never nested.

An ID of this PRD is written alone; in a change-set brief, an ID of another member PRD is written
`<prd>:<ID>` (`billing:FR-001`), and a pack block of another member's area is `area=<prd>:<area>`.

**States.** `prd brief scope` writes the state, the least advanced of what the brief cites:

- `proposed` while a member's `prd.md` is `Draft` or `In review`, or a member's approval gate is waiting on
  its current branch;
- `in-development` otherwise, while a cited block, a removed one aside, is `approved`, `built` or
  `verified`;
- `live` otherwise, every cited block `live` or `as-built`.

**Rules.** `brief-front-matter`, `brief-sections`, `brief-claim-unmarked`, `brief-id-unknown`,
`brief-figure`, `brief-question` and `brief-pack-block`, each of severity `error`.

## testing.md

```
## Levels        | Level | Harness command | Environment | Gate |
## Harness       - **<Slot>.** <convention>   (bullets, not a table)
## Environments  | Environment | Purpose | Access | Base URL | Database | Logs |
## Leak checks   | Sink | Read from | Scanned for |
## Fixtures      | Fixture | Creates | Load | Teardown |
## Sign-offs     | T-id | Owner | Date | Result |
```

Level-2 headings with those names; the first column of each table is the name that other files
refer to (levels, environments, fixtures).

- Levels: `Gate` is `build` (the level runs before deploy, on the code alone) or `deploy` (it needs the
  deployed system); `test-level` reports a missing column once and any other value per row. It
  also reports a build-gate level whose Harness command's first path argument equals, or is a
  parent of, a deploy-gate level's (`pytest tests` and `pytest tests/system`): a build would run
  deploy-gate tests with no environment. The path is the first argument that holds a `/` or names a
  test root, skipping program names, options, the value of a runner option that takes one
  (`--basetemp build/tmp`) and files with an extension, so a shared runner script
  (`bash tools/gate.sh <level>`) is not one. A build command that excludes the deploy-gate path
  (`--ignore`, `--ignore-glob`, `--deselect`) or selects its tests by an expression (`-m`, `-k`) is
  not reported: `pytest tests --ignore tests/system` and `pytest -m "not system" tests` pass.
- Levels: an optional `Timeout` column, found by its header name as `Environment` is, gives a
  level's timeout at `/prd-toolkit:prd-deploy` in whole seconds, at least 1 (`runbook-tests` reports
  any other value). A blank cell or no column means the default, 600 s. A `tests` step runs each
  level with its own Timeout; `Run:`, `Check:` and `Rollback:` commands keep the default; a
  `--timeout` given to `prd_deploy.py` overrides every one of them, 600 included. The timeout
  message names the value that applied: `timed out after <N> s (the <level> level's Timeout)`,
  `(--timeout)` or `(the default)`. A pack level's `timeout:` is copied into this cell.
- Levels: an optional `One test` column, found by its header name as `Timeout` is (backticks and
  letter case aside), gives the command that runs one test of the level: `prd_error.py replay`
  runs it with one more word appended, a test file's path or a test id, without a shell. A cell is
  empty or **one simple command in backticks**: one backticked span, split into words as a POSIX
  shell splits them (quotes group words, a backslash escapes the next character, nothing is
  expanded), whose first word is none of `cd`, `env`, `sh`, `bash`, `zsh`, `eval` and `exec` and
  holds no `=`, and with none of `$`, `{`, `~`, `;`, `|` and `&&` in it; `runbook-tests` reports
  any other cell, `level '<level>': One test '<cell>' is not one simple command in backticks`. A
  blank cell or no column means the level has no One test command. Nothing else reads the
  column: the Harness command still runs the level at a build and at a deploy.
- Levels: each `Harness command` is **one simple command** in backticks, such as
  `` `uv run pytest tests` ``; the `prd-tester` guard runs nothing else. It blocks a command whose
  first word is `cd`, `env`, `sh`, `bash`, `zsh`, `eval` or `exec`; one containing `$`, `{` or
  `~`; one with an env-var prefix (`TEST_ENV=ci pytest`); and chains with `&&`, `||`, `;` or `|`. Put a setting such as
  `TEST_ENV` in the Environment switch slot, set by the runner, not in the command.
- Environments: `Base URL` is where a test reaches the system (`none` for a job with no
  endpoint), `Database` names the database or connection a test reads and writes (never a
  password), and `Logs` says where the environment's logs are read (a file, a command or a log
  query). A test's credentials come from its role's `secret` in `contracts/permissions.yaml`.
- Harness holds one bullet per convention a test relies on, in this order: Lifecycle,
  Environment switch, Database access, Tools on the runner, Clean state, Persistent environments,
  Layout, HTTP requests, Fixtures, Browser identity, Assertions, Waits, Effects, Leaks, Acceptance.
  Each states the convention, not a helper's code; a helper's internals are the dry-run tester's
  HARNESS CHOICES. A helper a pack ships is stated in the pack's `harness` (the Assertions or Fixtures slot) with its parameters, their types and the shape of its result. A shipped helper whose shapes are not stated is a dry-run question, not a HARNESS CHOICE. A slot that does not apply reads `Not applicable: <reason>`. The Layout
  bullet also ends with `Test roots: ` and the test directories, each in backticks (for example
  `tests/`); the loader reads those as the roots the tester may write under. Anything inside a
  `[NEEDS CLARIFICATION: …]` marker is ignored, so an unfilled template has no roots. The loader
  reads only the comma-separated backticked list right after `Test roots:` and stops at the first
  other text, so ``Test roots: `tests/` (not `src/`)`` gives `tests/` alone. `Test roots:` and its
  whole list sit on the Layout bullet's first line: a wrapped continuation line is not read. The
  `sections` rule checks that testing.md has a `## Harness` section, that every slot is present in
  the order above, that the Layout bullet has `Test roots:`, and that the list is not empty (a
  `Test roots:` that lists no backticked directory and holds no marker is a finding, because the
  guard would then block every write); `[NEEDS CLARIFICATION]` markers block `In review` until
  every slot is answered.
- The Leaks slot of the Harness also says how a failure's traceback is kept free of test values. Say how a failure report avoids printing the values a test passes: for pytest, the harness commands carry `--tb=short`, or each helper that takes a value sets `__tracebackhide__ = True`; another harness names its own equivalent.
- Leak checks define `expect.leaks: none`: one row per sink a test scans (application logs, error
  bodies, and any other output such as metrics labels or events), where the test reads it, and
  which classified columns from `contracts/data-classification.yaml` must not appear in it.

## operations.md

Three tables and a runbook. Other headings (Secrets by name) are free. The `runbook-steps`,
`runbook-env`, `production-gate`, `runbook-tests` and `drift-rows` rules check what follows.

```
## Environments

| Environment | URL | Production |
|---|---|---|
| staging | file:.deploy/staging | no |
| production | file:.deploy/production | yes |

## Runbook

1. Deploy to staging (actor: agent) (env: staging)
   Run: `uv run scripts/deploy.py staging`
   Check: `.deploy/staging/bin/hello World` prints `Hi, World!`
   Rollback: `uv run scripts/deploy.py staging --previous`
2. System tests on staging (actor: agent) (env: staging)
   Run: tests system
3. Approve production (actor: human) (env: production)
   Do: read the staging results and reply "deploy production"
   Check: the reply says "deploy production"
4. Deploy to production (actor: agent) (env: production)
   Run: `uv run scripts/deploy.py production`
   Check: `.deploy/production/bin/hello World` prints `Hello, World!`
5. Smoke on production (actor: agent) (env: production)
   Run: tests smoke
```

- Environments: `Production` is `yes` or `no`, and at least one row is `yes`. Every environment is
  also a row of `testing.md` Environments (`runbook-env`).
- Environments: an optional `Branch` column names the branch an environment deploys from, a valid git
  branch name or blank (`runbook-env`). When a run or a resume ends, done or failed, having reached
  environments whose Branch is not `git branch --show-current`, `prd_deploy.py` prints on stderr one
  line per such branch, each once, in the order its environment was reached:
  `prd_deploy: the close is on <current>, not <branch>; push the close commit to <branch> too`
  (`a detached HEAD` for `<current>`), and `prd_deploy.py check` prints the same lines. It is a note:
  the exit code does not change and the run is never refused.
- A step line is `N. <title> (actor: agent|human) (env: <environment>)`, numbered from 1 without
  gaps. Labelled lines follow, indented, in any order, one per label; lint reports a repeated label (`runbook-steps`), and the first is used. An agent step takes `Run:` (required),
  `Check:` (required unless `Run:` is a `tests` step) and `Rollback:` (optional); a human step
  takes `Do:` and `Check:` (both required, prose) and never `Run:` or `Rollback:`. Other indented
  lines are prose and ignored (`runbook-steps`).
- An agent `Run:` is one backticked command, or `tests <level>[, <level>]`. An agent `Check:` is
  one backticked command, optionally followed by `` prints `<text>` `` or `` matches `<pattern>` ``,
  never both (`runbook-steps`). `prints` passes when the command exits 0 and a stdout line, stripped,
  equals the text; `matches` when it exits 0 and a stdout line, stripped, satisfies
  `re.fullmatch(<pattern>, line)` (a Python regular expression that must compile), as in
  `` Check: `uv run scripts/deploy.py staging --status` matches `deployed [0-9a-f]{7,40}` ``. A mismatch fails the step
  with `no stdout line equals '<text>'` or `no stdout line matches '<pattern>'` in its log. The text
  and the pattern sit between backticks, so neither can hold a backtick. `Rollback:` is one
  backticked command. A `tests` step has no `Check:`: the suite is its check. Each level it names
  exists in `testing.md` Levels with Gate `deploy` and a Harness command (`runbook-tests`).
  A value that is still a `[NEEDS CLARIFICATION: …]` marker is left to the markers rule.
- The first step on a production environment is `(actor: human)` or directly preceded by a human
  step (`production-gate`). There is no opt-out.
- A `smoke` level in `testing.md` is an ordinary level with Gate `deploy`: its cases are T-ids run
  by its Harness command, and a runbook step runs them with `Run: tests smoke`.

Two optional tables follow the runbook.

```
## Deployed

| Environment | PRD version | Commit | Date | Run |
|---|---|---|---|---|
| production | 1.0.0 | 3f2c1a9 | 2026-11-02 | 20261102T103000Z-production |

## Drift

| Environment | Check | Introspection command |
|---|---|---|
| production | version | `.deploy/production/bin/hello --prd-version` |
| production | config | `.deploy/production/bin/hello --settings-json` |
```

`## Deployed` is the PRD's record of what each environment runs: the caller writes one row per
environment at a deploy run's close, replacing that environment's earlier row. A missing table
means nothing is deployed yet. A deploy the owner did by hand, outside `/prd-toolkit:prd-deploy`, is recorded with
`prd_deploy.py record <prd dir> --env <env> --commit <sha> --reply "<owner's words>"`, which writes a
run log marked `by: hand` and that environment's row, runs nothing and moves no status; the caller never writes that row directly. `## Drift` lists the checks run against a live environment; `Check`
is `version` or `config` (`drift-rows`; a `schema` row is reported as arriving in prd-toolkit 0.6,
and a `config` row needs `contracts/config.yaml`). Without the table there is no drift check. A
Deployed or Drift row's environment must be in both Environments tables (`runbook-env`).

On a format-2 PRD a Deployed row's PRD version is `CH-nnn`, the change number of the last §14 row
that has not landed, for a deploy made before that change lands. `prd change land` writes the
landed version in its place. On a format-2 PRD a production run waits until the change lands.

A third optional table, `## Variants`, lists the variants the PRD offers, one row each. Lint checks it
with the rule `stacks` (see Stacks). The table is read in a PRD that has a stacks folder.
A PRD that has no stacks folder has no variant, and its Variants section is prose: lint reads no row of
it and `prd status` prints no Variants part.

```
## Variants

| Variant | Stack | Deliverables | Needs |
|---|---|---|---|
| python | python | code | uv and Python 3.12 |
| go | go | binary-linux-amd64 | Linux on Intel; the areas not yet in Go need Python |
```

- The section is the first `## Variants` of `operations.md` outside a fenced code block, and its table,
  rows and cells are read as in a stack file, under the header
  `| Variant | Stack | Deliverables | Needs |`. Variant is a name of a stack name's form, once in the
  table. Stack is a stack the PRD configures. Deliverables is one or more names, comma-separated, each
  a deliverable of that stack: a row of its Deliverables table, or `code` when its file has no
  `## Deliverables` section. Needs is prose and is not checked.
- A variant uses its own stack for an area whose main stack that is, for an area its stack file lists
  and for an area that has no main stack, and the area's main stack for every other area. A
  requirement's status there is its status in that stack (see Stacks) when the stack's file lists its
  area, and the first word of its `Status:` line otherwise.
- A variant is releasable when no requirement blocks it. A requirement blocks a variant when its status
  in the stack the variant uses for its area is `built`, with the reason
  `built in <stack>; its tests have not passed`; or when that stack's file lists its area, its own
  `Status:` line starts `verified`, `live` or `as-built` and it is `approved` in that stack, with the
  reason `behind in <stack>` when it is behind there and `not built in <stack>` when it is not.
  `prd status` prints one line per variant in its Variants part, the report's last.
- The rule reports, at the header line, the section's heading line or the row:
  `Variants header must be '| Variant | Stack | Deliverables | Needs |'`,
  `variant '<cell>' is not a name: a lowercase letter, then lowercase letters, digits or hyphens`,
  `variant '<name>' appears twice`, `variant <name>: stack '<cell>' has no file stacks/<cell>.md` and
  `variant <name>: '<text>' is not a deliverable of stack <stack>`.

**Migration from 0.4.** A 0.4 runbook (`(actor: …)` only) fails `runbook-steps` until each step
carries `(env: …)` and its labelled lines, and fails `runbook-env` until Environments has the
`Production` column. The migration is a patch bump with the §14 row
`format: runbook steps (prd-toolkit 0.5)`.

## errors.md

One entry per error, newest last:

```
### E-001 <title>
Detected: <date>, <source>
Classification: code bug | spec gap | invalid requirement | environment | standard | not a defect | unclassified
Reopened: <YYYY-MM-DD>, "<reason>"; was Confirmed: <YYYY-MM-DD>, "<reply>"
Confirmed: <YYYY-MM-DD>, "<the user's reply, verbatim>"
Touches: <requirement IDs or ->
URL: <address>
Evidence: <a command and its output, a failing test line or a log excerpt>
  <continuation lines, indented two spaces>
Explanation: <the proposed class in plain words for the owner>
Diagnosis: <why>
Resolution: <T-id> [<level>], PRD <X.Y.Z>, fixed in <commit> | <T-id or ->, PRD <X.Y.Z>, run <run id> | -, PRD <X.Y.Z>, CI run <url> | fixed in <commit>, red run <test id> [<level>] | trace, PRD <X.Y.Z>, fixed in <commit> | not a defect: <why>
Recurrence of: <E-nnn or ->
```

`Detected:` is `<YYYY-MM-DD>, <source>`. `Confirmed:` (optional) is `<YYYY-MM-DD>, "<reply>"`,
written only by `prd_error.py confirm`. `Evidence:` (optional) holds at most 20 lines, with
continuation lines indented two spaces, and never a secret value or data classified `confidential`
or `pii`. `Classification:` is one of `code bug`, `spec gap`, `invalid requirement`,
`environment`, `standard`, `not a defect`, `unclassified`. The `error-entries` rule reports a malformed
`Detected:`, `Confirmed:` or `Reopened:`, an unknown class, an `Evidence:` over 20 lines, a
`Recurrence of:` that names no entry, a `Confirmed:` on an `unclassified` entry, and a malformed
`URL:` (below).

`Explanation:` (optional) is the proposed class in plain words for an owner who has not read the
code, written by `prd_error.py propose --explanation <x>` in place of the entry's `Explanation:`
line, else directly before its `Diagnosis:` line; the entry's card in the decision inbox shows it
first and folds the diagnosis under it. `prd_error.py propose --class unclassified` records an entry
that did not reproduce: it stays `unclassified` and has no gate.

`Reopened:` (optional, one per reopen) takes a confirmation back. `prd_error.py reopen <prd_dir>
<E-id> --reason <why>` writes `Reopened: <today>, "<why>"; was Confirmed: <the Confirmed value>` in
place of a `confirmed` entry's `Confirmed:` line, so the entry is `proposed` again with its class
kept; the reason must not open a code fence or hold `; was Confirmed:`. A later
`prd_error.py confirm` writes its `Confirmed:` line directly after the last `Reopened:` line.
`prd_error.py check` accepts the reopen, and reports `Reopened: changed` for an earlier `Reopened:`
line edited, moved or deleted, and `Reopened: added without its Confirmed:` for one that quotes no
`Confirmed:` line the same write took out.

Entries run from E-001 upward with no gap, newest last; lint reports a gap or an entry out of order. `Touches: -` means none.

The **state** of an entry is derived from its lines and never written:

| State | Lines |
|---|---|
| `unclassified` | `Classification: unclassified`, or no `Classification:` |
| `proposed` | a class other than `unclassified`, no `Confirmed:` |
| `confirmed` | `Confirmed:`, no resolution |
| `resolved` | a resolution (the open/resolved rule below) |

A resolution has one of six forms: `<T-id> [<level>], PRD <X.Y.Z>, fixed in <7-40 hex>` (code
bug, spec gap, invalid requirement, standard); an environment run, `<T-id or ->, PRD <X.Y.Z>,
run <run id>` (environment), the id of a `/prd-toolkit:prd-deploy` run, or a **CI run**,
`-, PRD <X.Y.Z>, CI run <url>` (environment, standard), the address of a green forge CI run for
a fix that builds no T-id (a runner setting, a formatting change); `not a defect: <why>` (any
class); a **red run**,
`fixed in <7-40 hex>, red run <test id> [<level>]` (code bug), for a fix whose commit changes no
path an adopted area covers; a **trace fix**, `trace, PRD <X.Y.Z>, fixed in <7-40 hex>` (code
bug), for a removal round's commit, which deletes the tests that cite T-ids the PRD removed and
leaves no T-id to replay; and a **test correction**,
`<T-id> [<level>], PRD <X.Y.Z>, test corrected in <7-40 hex>` (invalid requirement), for a commit
that corrects a test case to match its own unchanged AC and so changes tests only: its corrected
test runs the same on `<sha>^` as on `<sha>`, so it is proven on `<sha>` alone. In a red run,
`<test id>` holds no white space and does not start with `-`, and `<level>` holds no white space
and no `]`. Lint does not check a resolution's form,
since entries resolved before 0.6 hold free text; `prd_error.py check` checks the form of each
resolution added inside its range, and for a red run that its commit is an ancestor of the
range's head, that the PRD has an adoption map, that no path the commit changes is covered by an
area and that its level is a row of Levels; for a CI run, that the entry is classed `environment`
or `standard` and that its version is not above the PRD's and has a section 14 row, with no
deploy run log read; for a trace fix, that the entry is classed `code bug`, that its commit is an
ancestor of the range's head, that its version is not above the PRD's and has a section 14 row, and
that every path the commit changes lies under a test root; for a test correction, that the entry is
classed `invalid requirement`, that its T-id has a test case, that its commit is an ancestor of the
range's head, that its version is not above the PRD's and has a section 14 row, and that every path
the commit changes lies under a test root. In a CI run, `<url>` starts with
`http://` or `https://` and holds no white space.

On a format-2 PRD a Resolution line may name `PRD CH-nnn`, the change number of the fix's PRD
change, in place of `PRD X.Y.Z`.

`prd_error.py resolve <prd_dir> <E-id> --trace --commit <sha> --version <X.Y.Z>` writes a trace fix
on a `confirmed` `code bug` entry whose commit changes only paths under a test root, only when the
replay of that line holds; `--trace` takes `--commit` and `--version` and no other resolve flag, and
`<X.Y.Z>` is the PRD version the removal round was made under.

`prd_error.py resolve <prd_dir> <E-id> --test-correction --t <T-id> --version <X.Y.Z> --commit <sha>`
writes a test correction on a `confirmed` `invalid requirement` entry, for a T-id whose level is a
build-gate level with a One test command and a commit that changes only paths under a test root,
only when the replay of that line holds; `--test-correction` takes `--t`, `--commit` and `--version`
and no other resolve flag, and `<X.Y.Z>` is the PRD version the correction was made under.

`prd_error.py resolve <prd_dir> <E-id> --ci-run <url> --version <X.Y.Z>` writes a CI run on a
`confirmed` `environment` or `standard` entry, and makes no run; `--ci-run` takes `--version` and
no other resolve flag.

`prd_error.py resolve <prd_dir> <E-id> --commit <sha> --red-run <test id> --level <level>` writes a
red run on a `confirmed` `code bug` entry, for a build-gate level with a One test command, only
when the replay of that line holds. `prd_error.py replay <prd_dir> <E-id> [--timeout SECONDS]
[--json]` runs the entry's test, through its level's One test command, on `<sha>^`, where it must
fail, and on `<sha>`, where it must pass, each run in a git clone of its own under the system
temporary folder (`git clone --shared --no-checkout`, then a checkout of the commit, `HEAD`
detached), which it removes; it writes nothing in the repository's git folder and adds no
worktree to it. For a fix with a T-id it runs each file under a test root
that cites the T-id in the proof commit (the first commit from the fix on whose tests cite the T-id
without tagging it known-failing on the entry, up to the resolving commit, the first commit whose
`errors.md` holds the entry's Resolution line, else `HEAD`), each tree's test roots replaced by the
proof commit's, less each file there that cites only other T-ids and that the tree under test does
not hold, so a test of code only a later builder round wrote does not stop a harness that builds
every test file before it runs one. When the fix commit changes only paths under the test roots, the
tree of `<sha>^` keeps each file that commit changes, and that does not cite the T-id, as `<sha>^`
holds it (one it does not hold is absent), so a fix in a setup file the tests share is not on the
commit before it. A later commit that cites the entry in its `Refs:` line and changes the T-id's test
case, other than its `known-failing` and `symptom` lines (a patch that corrected the test case after
the fix), moves the proof commit to the first commit after the last such one that changes a test file
citing the T-id, un-marked (its tests cite the T-id without tagging it known-failing on the entry), so
the corrected test is the one replayed; with no such commit after it, the proof commit stays the
first un-marked one. The proof commit then moves on through the commits right after it that change
only paths under the test roots, keep the T-id un-marked and take no other entry's known-failing tag
away, to the last of them, so a later round that put another test of a cited file right is the one
replayed; the move passes over a commit that changes only paths in the PRD folder (`errors.md`
among them) and not the T-id's test case, and also over one that changes, beside the PRD folder,
only `CLAUDE.md`, the PRD folder's parent `README.md` and the generated CI files, as an approval
commit does; a commit that changes code, or a pack re-vendored under `.prd-toolkit/`, ends it. An
entry whose T-id has no test case in the fix commit, and that no commit before the fix tags
known-failing on the entry while one other T-id of the same requirement is so tagged, is replayed
under that earlier T-id, its proof path ending before the first commit whose test cases hold the
entry's T-id, so a regression T-id a merge renumbered after its fix is replayed as its test stood
under its earlier number; every line the replay prints names the entry's T-id. When a commit
before the fix tags the T-id known-failing on the entry, the replay also runs the known-failing form
of the test, from the last commit before the fix that tags it, on `<sha>^`, its test roots replaced
by that commit's, where it must pass: a known-failing test is a strict expected failure, so a build
or compile failure on `<sha>^` is never taken for the red test. A known-failing tag or a `Refs:` value that names the entry by an earlier number, one an
entry with its title had in `errors.md` in a commit from the fix on, names the entry, so an entry a
merge renumbered after its fix is still replayed. For a
red run it runs the test id on each tree as committed. For a trace fix it runs the replaying
toolkit's own trace (`prd_trace.py` beside its `prd_error.py`, never the copy vendored in the clone)
on the PRD folder, in a clone of `<sha>^` and then of `<sha>`, each as committed: trace must print a
stale citation (a `test-cites-live` finding) on `<sha>^` and pass on `<sha>`, and the proof line is
`<E-id>: trace fails on <sha>^ and passes on <sha>`. For a test correction it runs each file under
a test root that cites the T-id in the tree of `<sha>`, in a clone of `<sha>` as committed, and
makes no run on `<sha>^`; it first finds no path the commit changes under no test root, a file that
cites the T-id, and no file that tags it known-failing on the entry. Each file must pass, and the
proof line is `<E-id>: <T-id> passes on <sha>, which changes tests only`. It prints
`<E-id>: <T-id or test id> fails on <sha>^ and passes on <sha>` and exits 0 when the proof holds,
a `skipped: <E-id>: <reason>` line and exit 0 for an environment run (a CI run among them), not
a defect, a deploy-gate level or a level with no One test command, and one finding per line and
exit 1 otherwise.

`Touches:` is optional. It lists the requirement IDs (`UJ-nn`, `FR-nnn`, `NFR-nnn`) the error
concerns, comma-separated, and `-` means none. `index-consistent` reports a `Touches:` ID that no
block defines. The context pack's Known defects part reads it.

`URL:` is optional: `URL: <address>`, at column 0, after `Touches:`. It is where the trouble is (a
page, a dashboard, a failed run), and the entry's card in the decision inbox links to it; with none, or a
malformed one, the card takes the URL of the first of the entry's areas whose `Target:` line has one. The first
`URL:` line of the entry counts, wherever it stands; a line indented two spaces after `Evidence:` is
evidence. `prd_error.py new --url <address>` writes it, after `Touches:` (after `Classification:`
when there is no `Touches:` line), and `prd_error.py url <prd_dir> <E-id> <address>` sets or replaces
it later (`-` removes it). The address starts with `http://` or `https://`, has one or more
characters after it, and holds no white space; nothing fetches it. `error-entries` reports a
malformed one, `<E-id>: URL: must start with http:// or https:// and hold no white space`.

`unclassified` is allowed only on an open entry: a deploy failure is recorded as `unclassified`
until it is diagnosed, and `index-consistent` reports `unclassified` on a resolved entry.

An entry is **open** when it has no `Resolution:` line, or the value after `Resolution:` is
empty, `-`, or starts with `open` (case-insensitive); otherwise it is resolved. Headings inside
code fences are not entries.

## Contract YAML shapes

| File | Shape |
|---|---|
| `errors.yaml` | `CODE: {meaning, when, status: <int>, message, log_level, retryable: <bool>, metric}` |
| `permissions.yaml` | `roles: {<r>: {identity, secret}}` (`secret` is the name of the secret that holds the identity's credential, never a value), `operations: {<op>: {allow: [..], deny: [..]}}` (every role in exactly one list), `row_rules: [{role, operation, predicate, attribute}]` |
| `config.yaml` | `settings: {<NAME>: {type, default, environments: {<env>: <value>}, owner}}` |
| `data-classification.yaml` | `tables: {<t>: {retention, deletion, columns: {<col>: public\|internal\|confidential\|pii}}}`, `masking: {logs, errors, fixtures}` |
| `dependencies/<svc>.yaml` | `sends, expects, auth: {secret}, limits, mock, failures: {timeout, 4xx, 5xx, outage}`; failure values are error codes |
| `openapi.yaml` | OpenAPI 3.1; each operation has `operationId`, `x-prd-ids`, `x-error-codes`, `x-preconditions`, `x-effects`; every non-204 response has an example |
| `schema.sql` | parses in the `sql-dialect`; `COMMENT ON` for every table and column |
| `events.md` | per `### <name>`: `Trigger:`, `Payload:`, `Delivery:`, `Retries:`, `Failure:` lines |

Error codes are `UPPER_SNAKE_CASE`. `status` is an HTTP status or an exit code.

## Not parsed

`Flow:` and `Edge cases:` lines, and all prose, are free text for people and agents. `Traces:`
is free text too, except that an AC or requirement ID on it is checked by `id-removed-reused`.
