<!-- Format: references/prd-format.md, "Requirement blocks". -->

# prd-grammar: the PRD grammar references and the PRD folder template

The six reference files under `prd-toolkit/references/` (prd-format.md, contract-types.md, ears.md,
clarify-categories.md, quality-checklist.md and test-levels.md) state the PRD grammar that skills and agents read,
and `prd-toolkit/templates/prd/` is the PRD folder a new PRD is copied from. The requirements of this area pin only
those files' headings, tables and load-bearing sentences; a grammar statement's behaviour belongs to the lint area
whose code implements it (the owner's answer, 2026-11-27).

### FR-295 The PRD template folder holds nineteen tracked files
Status: live (since 14.2.0)
Source: prd-toolkit/templates/prd/prd.md:1 @ef6ef52
Acceptance (EARS):
- AC-295.1 The folder `prd-toolkit/templates/prd/` shall hold exactly nineteen tracked files: `contracts/config.yaml`,
  `contracts/data-classification.yaml`, `contracts/dependencies/.gitkeep`, `contracts/dependencies/README.md`,
  `contracts/errors.yaml`, `contracts/events.md`, `contracts/fixtures/.gitkeep`, `contracts/fixtures/README.md`,
  `contracts/openapi.yaml`, `contracts/permissions.yaml`, `contracts/schema.sql`, `errors.md`, `features/core.md`,
  `nfr.md`, `operations.md`, `practices.md`, `prd.md`, `test-cases/core.yaml` and `testing.md`, and both `.gitkeep`
  files shall be empty.
Errors: -
Edge cases: the template has no `adoption.md`, `links.md` or `contracts/asyncapi.yaml`
Tests: T-295.1 [integration]  (test-cases/prd-grammar.yaml)
Traces: `code:prd-toolkit/templates/prd`

### FR-296 The template's prd.md frontmatter and its four fill slots
Status: live (since 14.2.0)
Source: prd-toolkit/templates/prd/prd.md:1 @ef6ef52
Acceptance (EARS):
- AC-296.1 The template `prd.md` shall start with these nine lines, in order: `---`, `format: 1`, `prd: {{project}}`,
  `version: 0.1.0`, `status: Draft`, `owner: {{owner}}`, `updated: {{date}}`, `sql-dialect: {{sql_dialect}}`, `---`.
- AC-296.2 The template prd.md shall hold the slots `{{project}}`, `{{owner}}`, `{{date}}`, `{{sql_dialect}}`,
  `{{project}}` and `{{date}}`, in that order, and no other template file shall hold a `{{<name>}}` slot.
Errors: -
Edge cases: line 14 is the title `# {{project}}`; `format: 1` is the format prd-format.md says this toolkit reads (prd-format.md:84)
Tests: T-296.1 [integration], T-296.2 [integration]  (test-cases/prd-grammar.yaml)
Traces: `code:prd-toolkit/templates/prd/prd.md`; FR-305

### FR-297 A filled copy of the template lints clean as a Draft and keeps its markers
Status: live (since 14.2.0)
Source: prd-toolkit/templates/prd/prd.md:5 @ef6ef52
Acceptance (EARS):
- AC-297.1 When the template is copied to `docs/prd/sample/` with every slot replaced in every file but the `.gitkeep`
  files (`{{project}}` by `sample`, `{{owner}}` by `Sample Owner`, `{{date}}` by `2026-10-29`, `{{sql_dialect}}` by
  `postgres`), `prd_lint.py docs/prd/sample` shall exit 0 and print nothing.
- AC-297.2 When the filled copy's `status: Draft` line becomes `status: Approved`, `prd_lint.py docs/prd/sample` shall
  exit 1 and report `open-questions-empty` in prd.md and `markers-open` on lines 8, 9 and 10 of
  `contracts/data-classification.yaml`, line 6 of `contracts/openapi.yaml`, line 4 of `contracts/schema.sql` and each
  of lines 27 to 41 of `testing.md`.
- AC-297.3 If the template is copied with no slot replaced, `prd_lint.py` on the copy shall report a `frontmatter`
  finding in prd.md.
Errors: -
Edge cases: lines 27 to 41 of testing.md are the fifteen Harness slots (FR-299); line 33, Layout, holds two markers; the four sample values stand for any values: the requirement is that a filled copy lints clean (the owner's answer, 2026-11-27)
Tests: T-297.1 [integration], T-297.2 [integration], T-297.3 [integration]  (test-cases/prd-grammar.yaml)
Traces: `code:prd-toolkit/templates/prd`; `cli:prd_lint`

### FR-298 The template's prd.md holds the fourteen sections and their tables
Status: live (since 14.2.0)
Source: prd-toolkit/templates/prd/prd.md:16 @ef6ef52
Acceptance (EARS):
- AC-298.1 The template prd.md shall hold these level-2 heading lines, in this order: `## 1. Metadata & stack`,
  `## 2. Summary & goals`, `## 3. Glossary`, `## 4. Architecture`, `## 5. Standards registry`,
  `## 6. Skills registry`, `## 7. Contract types`, `## 8. Adoption map`, `## 9. Versioning`, `## 10. Design & UI`,
  `## 11. Requirement index`, `## 12. Assumptions index`, `## 13. Open questions` and `## 14. Changelog`.
- AC-298.2 The template prd.md shall hold, as consecutive lines, an empty line, the header
  `| Type | Files (glob) | Validator |`, its separator and nine rows, each with the Validator `built-in`: openapi
  `contracts/openapi.yaml`, schema `contracts/schema.sql`, events `contracts/events.md`, errors
  `contracts/errors.yaml`, permissions `contracts/permissions.yaml`, config `contracts/config.yaml`, classification
  `contracts/data-classification.yaml`, dependencies `contracts/dependencies/*.yaml` and fixtures
  `contracts/fixtures/**`, then an empty line.
- AC-298.3 The template prd.md shall end with these lines: an empty line, the header
  `| ID | Title | Status | File | Since |` and its separator, an empty line, `## 12. Assumptions index`, an empty
  line, the header `| ID | Assumption | Status |` and its separator, an empty line, `## 13. Open questions`, an empty
  line, `- Q-01 [NEEDS CLARIFICATION: what is the first question to settle with the owner]`, an empty line,
  `## 14. Changelog`, an empty line, the header `| Version | Date | Change | IDs |`, its separator and the row
  `| 0.1.0 | {{date}} | Draft started | none |`.
- AC-298.4 The template prd.md shall hold, as consecutive lines, `## 1. Metadata & stack`, an empty line, six bullets
  labelled `Language:`, `Framework:`, `Database:`, `Hosting:`, `Repository:` and `Not used:`, each value a
  `[NEEDS CLARIFICATION: …]` marker, and a line starting `<!--`; and no line of the file shall start with `- Pack:`,
  `- Output language:` or `- Not applicable:`.
Errors: -
Edge cases: the §1 hint about `Pack:` and `Output language:` sits in an HTML comment (line 24); §8 is one marker line
Tests: T-298.1 [integration], T-298.2 [integration], T-298.3 [integration], T-298.4 [integration]  (test-cases/prd-grammar.yaml)
Traces: `code:prd-toolkit/templates/prd/prd.md`; FR-306

### FR-299 The template's testing.md holds the Levels, the fifteen Harness slots and the four other tables
Status: live (since 14.2.0)
Source: prd-toolkit/templates/prd/testing.md:7 @ef6ef52
Acceptance (EARS):
- AC-299.1 The template testing.md's `## Levels` table shall hold the header
  `| Level | Harness command | Environment | Gate |` and seven rows, Level and Gate: unit build, integration build,
  component build, system deploy, e2e deploy, acceptance deploy and smoke deploy; each Harness command cell shall be a
  marker, and the Environment cell shall be `production` for smoke and a marker for the other six.
- AC-299.2 The template testing.md shall hold, as consecutive lines, an empty line, fifteen bullets in the order
  Lifecycle, Environment switch, Database access, Tools on the runner, Clean state, Persistent environments, Layout,
  HTTP requests, Fixtures, Browser identity, Assertions, Waits, Effects, Leaks and Acceptance, each starting
  `- **<slot>.** [NEEDS CLARIFICATION:`, and an empty line; and the file shall hold
  `Test roots: [NEEDS CLARIFICATION: the test directories, each in backticks]`.
- AC-299.3 The template testing.md shall hold, as consecutive lines from `## Environments` to its end: the
  Environments table, header `| Environment | Purpose | Access | Base URL | Database | Logs |`, with two rows, the
  first's Environment a marker and the second's `production`; `## Leak checks` and its table, header
  `| Sink | Read from | Scanned for |`, with the rows `application logs` and `error bodies`; `## Fixtures` and its
  table, header `| Fixture | Creates | Load | Teardown |`, with one row whose first cell is a marker; and
  `## Sign-offs` and its table, header `| T-id | Owner | Date | Result |`, with no row, the file's last lines.
Errors: -
Edge cases: the Levels table has no Timeout or One test column; the Harness is preceded by an HTML comment; smoke and component stay default rows (the owner's answer, 2026-11-27)
Tests: T-299.1 [integration], T-299.2 [integration], T-299.3 [integration]  (test-cases/prd-grammar.yaml)
Traces: `code:prd-toolkit/templates/prd/testing.md`; FR-306

### FR-300 The template's operations.md holds two environments and a three-step runbook
Status: live (since 14.2.0)
Source: prd-toolkit/templates/prd/operations.md:5 @ef6ef52
Acceptance (EARS):
- AC-300.1 The template operations.md shall hold the heading lines `## Environments`, `## Runbook` and `## Secrets`,
  in that order, and, as consecutive lines from `## Environments`, an empty line, the header
  `| Environment | URL | Production |`, its separator and two rows, a marker environment with a marker URL and `no`,
  and `production` with a marker URL and `yes`, then an empty line.
- AC-300.2 The template operations.md's runbook shall hold three numbered steps: step 1 `(actor: agent)` with a marker
  env and the indented lines `Run:`, `Check:` and `Rollback:`, each a marker; step 2 `(actor: agent)` with a marker env
  and the indented line `Run: tests system`; step 3 `(actor: human) (env: production)` with the indented lines `Do:`
  and `Check:`, each a marker; and `## Secrets` shall hold one bullet, a marker.
Errors: -
Edge cases: step 3, the first step on production, is a human step
Tests: T-300.1 [integration], T-300.2 [integration]  (test-cases/prd-grammar.yaml)
Traces: `code:prd-toolkit/templates/prd/operations.md`

### FR-301 The template's errors.md is an empty ledger with one placeholder line
Status: verified
Source: prd-toolkit/templates/prd/errors.md:6 @ef6ef52
Acceptance (EARS):
- AC-301.1 The template errors.md shall hold the lines `# Error ledger` and
  ``No entries yet. Add `### E-001 <title>` when the first error is diagnosed.``, in that order, and no line that
  starts with `### E-`.
- AC-301.2 The template errors.md shall name the entry lines in the order of prd-format.md's errors.md entry shape,
  the optional ones included: Detected, Classification, Reopened, Confirmed, Touches, URL, Evidence, Explanation,
  Diagnosis, Resolution and Recurrence of.
Errors: -
Edge cases: today the comment leaves out Reopened, URL and Explanation (E-100)
Tests: T-301.1 [integration], T-301.2 [integration]  (test-cases/prd-grammar.yaml)
Traces: `code:prd-toolkit/templates/prd/errors.md`

### FR-302 The template's contract files are empty shapes with markers
Status: verified
Source: prd-toolkit/templates/prd/contracts/errors.yaml:2 @ef6ef52
Acceptance (EARS):
- AC-302.1 The template's YAML contracts, each parsed with `yaml.safe_load`, shall be: `errors.yaml` `{}`;
  `config.yaml` `{settings: {}}`; `permissions.yaml` `{roles: {}, operations: {}}`; `data-classification.yaml`
  `{tables: {}, masking: {logs, errors, fixtures}}` with the masking values
  `[NEEDS CLARIFICATION: what is never written to logs]`, `[NEEDS CLARIFICATION: what error bodies may carry]` and
  `[NEEDS CLARIFICATION: how fixtures avoid real personal data]`; and `openapi.yaml`
  `{openapi: "3.1.0", info: {title: "[NEEDS CLARIFICATION: API title]", version: "0.1.0"}, paths: {}}`.
- AC-302.2 The template's `contracts/schema.sql` shall be four lines, each starting `-- `, the fourth
  `-- [NEEDS CLARIFICATION: first table; COMMENT ON every table and column]`, and `contracts/events.md` shall hold the
  heading `# Events and jobs`, one marker line and no line starting `### `.
- AC-302.3 The template's `contracts/dependencies/README.md` shall hold the heading `# Dependencies` and name the keys
  `sends`, `expects`, `auth`, `limits`, `mock` and `failures`, and `contracts/fixtures/README.md` shall hold the
  heading `# Fixtures` and say that data is synthetic only and that every fixture is listed in `testing.md` under
  Fixtures.
- AC-302.4 The template's `contracts/openapi.yaml` shall say that `x-prd-ids` holds UJ, FR, NFR or AC ids, as
  contract-types.md's openapi section does.
Errors: -
Edge cases: comment lines above the YAML data state the required content; today openapi's names FR ids only (E-106)
Tests: T-302.1 [integration], T-302.2 [integration], T-302.3 [integration], T-302.4 [integration]  (test-cases/prd-grammar.yaml)
Traces: `code:prd-toolkit/templates/prd/contracts`

### FR-303 The template's features, NFR, test-case and practices files hold no requirement, case or row
Status: live (since 14.2.0)
Source: prd-toolkit/templates/prd/features/core.md:24 @ef6ef52
Acceptance (EARS):
- AC-303.1 The template `features/core.md` shall hold the lines `# Core features` and
  ``[NEEDS CLARIFICATION: add `### UJ-01 title` and `### FR-001 title` blocks here, then list them in prd.md section 11]``,
  in that order, and its one line starting `### ` shall be `### FR-001 <title>`, the block shape inside its HTML
  comment.
- AC-303.2 The template `nfr.md` shall hold, as consecutive lines, `# Non-functional requirements`, an empty line, a
  marker, an empty line, `## Observability`, an empty line, a marker, an empty line, the header
  `| Metric | Error code | Alert threshold |`, its separator and one row of three markers.
- AC-303.3 The template `test-cases/core.yaml` shall parse with `yaml.safe_load` to an empty mapping, and `{}` shall
  be its only non-empty line that does not start with `#`.
- AC-303.4 The template `practices.md` shall end with `# Practices`, `## Sources` with the header
  `| ID | Title | Location | Covers | Read | Decision |` and no row, and `## Practices` with the header
  `| ID | Source | Object (glob) | Applies to | Practice |` and no row.
Errors: -
Edge cases: the features comment shows an FR block's shape inside a code fence
Tests: T-303.1 [integration], T-303.2 [integration], T-303.3 [integration], T-303.4 [integration]  (test-cases/prd-grammar.yaml)
Traces: `code:prd-toolkit/templates/prd`

### FR-304 Each template file names the reference section it follows
Status: live (since 14.2.0)
Source: prd-toolkit/templates/prd/testing.md:1 @ef6ef52
Acceptance (EARS):
- AC-304.1 The template files shall each name the reference section they follow:
  `references/prd-format.md, "Contract YAML shapes"` for contracts/config.yaml, contracts/data-classification.yaml,
  contracts/errors.yaml, contracts/permissions.yaml, contracts/dependencies/README.md and contracts/events.md;
  `references/contract-types.md, "openapi"` for contracts/openapi.yaml; `references/contract-types.md, "schema"` for
  contracts/schema.sql; `references/prd-format.md, "Test cases"` for contracts/fixtures/README.md and
  test-cases/core.yaml; `references/prd-format.md, "errors.md"` for errors.md;
  `references/prd-format.md, "Requirement blocks"` for features/core.md and nfr.md;
  `references/prd-format.md, "operations.md"` for operations.md; `references/prd-format.md, "practices.md"` for
  practices.md; `references/prd-format.md, "testing.md"` for testing.md; and
  `references/prd-format.md, "prd.md sections"` for prd.md.
- AC-304.2 The sections the template files name in the form `<reference>.md, "<section>"` shall each be a whole line
  `## <section>` of that reference file.
Errors: -
Edge cases: contracts/fixtures/README.md also names `"testing.md"`; the `.gitkeep` files are empty
Tests: T-304.1 [integration], T-304.2 [integration]  (test-cases/prd-grammar.yaml)
Traces: `code:prd-toolkit/templates/prd`; FR-305; FR-308

### FR-305 prd-format.md's sections and frontmatter keys
Status: approved
Source: prd-toolkit/references/prd-format.md:7 @2cb596cd
Acceptance (EARS):
- AC-305.1 The file `prd-toolkit/references/prd-format.md` shall hold these level-2 heading lines, in order: Folder,
  Tasks, prd.md frontmatter, prd.md sections, Target profiles, Stacks, Language tables, Lint output, Requirement blocks, Test
  cases, Judged cases, links.md, practices.md, briefs/, testing.md, operations.md, errors.md, Contract YAML shapes, Not
  parsed.
- AC-305.2 The file prd-format.md shall hold consecutive table rows for the frontmatter keys `prd`, `version`,
  `status`, `owner`, `updated`, `sql-dialect`, `language` and `format`, in that order, and shall state
  `this toolkit reads formats 1, 2 and 3`.
- AC-305.3 The section `briefs/` of prd-format.md shall state the location `briefs/<scope>.md`; the front matter
  keys `brief`, `title`, `requester`, `state`, `made-from`, `rev`, `output` and `figures`; the seven section headings
  that AC-354.6 names (features/briefs.md) and `## Answers`, in order; the marker forms `<!-- ids: … -->`,
  `<!-- q: open … -->`, `<!-- q: noticed evidence="…" figures=… -->`, `<!-- pack: <pack> area=<area> -->` and
  `<!-- /pack -->`; the form `<prd>:<ID>` for another member's ID; the states `proposed`, `in-development` and `live`
  and when each holds; and the names of the seven `brief-*` rules.
- AC-305.4 The file prd-format.md shall state that a format-2 PRD takes every new ID from
  `prd change ids claim`, and shall name the branch `prd-ids`, the file `<PRD folder name>.ids`, the claim line form
  `<ID> <YYYY-MM-DD> claim` and the seed line form `<ID> <YYYY-MM-DD> seed`.
- AC-305.5 The file prd-format.md shall state that a format-2 PRD's §14 header row is
  `| Version | Change no. | Date | Change | IDs |`, that `prd change record` writes a new row's Version cell as
  `(patch)`, `(minor)` or `(major)` and its Change no. cell as the `CH-nnn` it claims, and that `prd change land`
  writes the version; and shall name `prd change check` and `prd change migrate`.
- AC-305.6 The file prd-format.md shall state that on a format-2 PRD a Resolution line may name
  `PRD CH-nnn`, the change number of the fix's PRD change, in place of `PRD X.Y.Z` (FR-518).
- AC-305.7 The file prd-format.md shall state that on a format-2 PRD a removed AC is marked
  `(removed in CH-nnn)` and a removed requirement's status is `Status: removed (since CH-nnn)`, `CH-nnn` the
  change number of the PRD change that removed it, in place of `X.Y.Z` (FR-519).
- AC-305.8 The file prd-format.md shall state that a brief's `made-from` value may be `CH-nnn`, a format-2 member's
  change number while that change has not landed (FR-359); that on a format-2 PRD `prd links changeset new` claims
  the record's number on the ID ledger (FR-450); and that a change-set row's Version may read `<base> → CH-nnn` for
  a format-2 member (FR-453).
- AC-305.9 The file prd-format.md shall state that on a format-2 PRD a Deployed row's PRD version is `CH-nnn`, the
  change number of the last §14 row that has not landed, for a deploy made before that change lands (FR-401,
  FR-420); that `prd change land` writes the landed version in its place (FR-515); and that a production run waits
  until the change lands (FR-400).
- AC-305.10 The file prd-format.md shall state that on a format-2 PRD a requirement made live before its change
  lands, such as one an adoption confirms, has the status `Status: live (since CH-nnn)` and the §11 Since cell
  `CH-nnn`, `CH-nnn` the change number of that change, and that `prd change land` writes the landed version in
  their place (FR-515).
- AC-305.11 The file prd-format.md shall hold a table row for the frontmatter key `trunk` directly after the row for
  `format`, and shall state that the trunk is the branch a PRD's changes merge into, that a PRD with no `trunk` key
  has the trunk `main`, that `prd change land` merges the trunk (FR-515), that `prd change migrate --trunk <branch>`
  writes the key (FR-517), and that the format-2 PRDs of one repository name one trunk (FR-565).
- AC-305.12 The file prd-format.md shall hold, with white space normalized, these texts, which give the grammar
  of a stack file (FR-569 to FR-574) in a section `Stacks` and the stack part of a `Target:` line (FR-570) in the
  section `Target profiles`: ``A PRD that has a `stacks/` folder is format 3``,
  `stacks/<stack>.md optional: one file per stack` (a line of the Folder list), `# Stack: <stack>`,
  `- Main stack: <stack>`, `## Profile`, `## Deliverables`, `## Areas`, `## Built`,
  `| Deliverable | Step | Output | Runs on |`, `| Area | Boundary |`, `| ID | Status | Digest | Commit |`,
  `` `Language`, `Tools`, `Subject`, `Build`, `Test roots`, `Runner setup`, `Code`, `Libraries` and `Practices` ``, ``the rule `stacks` ``,
  `` `stack <stack>` `` and the message of AC-065.3.
- AC-305.13 The file prd-format.md shall hold, with white space normalized, these texts, which give the Variants
  table of `operations.md` (FR-578, FR-579) in the section `operations.md` and a requirement's digest and status
  in a stack (FR-575, FR-576) in the section `Stacks`: `## Variants`,
  `| Variant | Stack | Deliverables | Needs |`, `A variant is releasable when no requirement blocks it`,
  `The Digest cell holds the digest of the requirement` and
  ``is behind in that stack and reads `approved` there``.
- AC-305.14 The file prd-format.md shall hold in the section `operations.md`, with white space normalized, the text
  `A PRD that has no stacks folder has no variant, and its Variants section is prose`, which says where the Variants
  table is read (AC-578.6, AC-578.7).
- AC-305.15 The file prd-format.md shall hold, with white space normalized, these texts, which give a stack file's
  Levels table (FR-582) and what builds an area (FR-584) in the section `Stacks`, and the `stacks:` key of a test
  case (FR-585) in the section `Test cases`: `## Levels`, `| Level | Harness command |`,
  `A stack builds an area when it is the area's main stack or its Areas table lists the area`,
  ``The file of the project's main stack has no `## Levels` section: its levels are those of `testing.md` `` and
  `` `stacks:` (optional) lists the stacks the case applies to ``.
- AC-305.16 The file prd-format.md shall hold, with white space normalized, these texts, which give a requirement's
  digest in a stack (AC-575.4) in the section `Stacks`:
  ``A test case whose `stacks:` key does not name a stack is left out of the digest in that stack`` and
  `so a case added for one stack leaves the others where they are`.
- AC-305.17 The file prd-format.md shall hold, with white space normalized, these texts, which give what trace and
  the commit rule read of a stack file (FR-083, FR-084, FR-090, FR-587) in the section `Stacks`:
  ``Trace reads citations under the test roots of `testing.md` and of every stack file``,
  `a unit case is cited under that stack's own test roots, and a case of any other level under any root`,
  `The commit rule covers a stack file's Boundary for an adopted area` and
  `A tracked file inside both a stack's Boundary for an area and the area's own is a trace finding`; and it shall
  not hold the text `overlaps its adoption.md Boundary`.
- AC-305.18 The file prd-format.md shall hold, with white space normalized, in the section `Stacks`, this text on a
  stack's test root (FR-597): ``A stack's test root that is, holds or lies inside the PRD folder or `.prd-toolkit/` is a trace finding, and trace takes no citation from it``.
- AC-305.19 The file prd-format.md shall hold, with white space normalized, in the section `Stacks`, this text on a
  stack file's Areas table (FR-573): ``An area whose main stack is this stack has a row only when the PRD has no `adoption.md` and the stack is not the project's main stack; that row gives the area's Boundary and nothing else``.
- AC-305.20 The file prd-format.md shall hold, with white space normalized, in the section `practices.md`, these two
  texts on the Stack column (FR-048, FR-055): ``The Practices table may have a sixth column, headed `Stack`, which counts only in a PRD with a stacks folder: the one stack the practice is for. Empty, `-` or no column means every stack.`` and ``A `code` practice that names a stack enters every implement pack for that stack, whether or not a file matches its glob, with its glob after its source; it enters no pack for another stack.``
- AC-305.21 The file prd-format.md shall hold, with white space normalized, in the section `Stacks`, these texts on a
  stack's tools and settings (FR-583, FR-589):
  - ``- Tools: `go version` 1.27 or later, `gofmt` ``
  - ``A code span of two or more words with `<version> or later` after it has its version checked: `prd stacks tools` runs the span and reports a version that is lower or that it cannot read``
  - ``` `` `go` 1.27 or later `` checks that `go` is there and reads no version ```
  - ``` A Profile line with any other key is a **setting**, a value the stack's code must hold, such as ``- Module path: `example/hello`, in `go/go.mod` `` ```

  and it shall not hold the text ``- Tools: `go` 1.27 or later``.
- AC-305.22 The file prd-format.md shall hold, with white space normalized, in the section `Stacks`, these texts on
  practices before code (FR-583, FR-598):
  - `` `Practices`: only `none (<reason>)`, the owner's decision that this stack's code needs no practices``
  - ``A stack that has built nothing may start a build only when a `code` practice from an approved source names it, or its Profile holds the line `- Practices: none (<reason>)`: `prd stacks ready <prd_dir> <stack> --area <area>` prints a `refused:` line and exits 1 when neither holds``
- AC-305.23 The file prd-format.md shall hold, with white space normalized, in the section `Stacks`, this text on a
  second stack's CI jobs (FR-114, FR-599):
  ``In the generated CI file, each level of a stack other than the project's main stack whose `testing.md` row has the Gate `build` gets the job `test-<stack>-<level>`, which runs `prd stacks test <prd_dir> <stack> <level>`: the stack's `Build` command, when it has one, and then the level's Harness command. For a stack that has built nothing it runs neither and passes.``
- AC-305.24 The file prd-format.md shall hold, with white space normalized, in the section `Stacks`, these texts on a
  stack file's Components table (FR-601): `## Components`, `| Need | Answer | Where | Areas |`,
  ``Answer is `standard` (the language's own library), `library` (a named one, with its version) or `component` (an area of this PRD that supplies the need)``,
  `Where is prose for the first two, and for a component the name of an area this stack builds` and
  `A component may not rely on itself, directly or through others`.
- AC-305.25 The file prd-format.md shall hold, with white space normalized, in the section `practices.md`, this text
  on the heading of the Stack column (FR-049):
  ``In a PRD with a stacks folder, a sixth heading that reads `stack` in another case, or in backticks, is a finding. No other heading is checked``;
  and it shall not hold the text `The header row is not checked`.
- AC-305.26 The file prd-format.md shall hold, with white space normalized, in the section `Stacks`, this text on a
  build that waits for its components (FR-598):
  `` `prd stacks ready` also refuses while a component the area relies on is not verified in that stack, whether or not the stack has built anything: it prints a `refused:` line for each such component and exits 1``.
- AC-305.27 The file prd-format.md shall hold, with white space normalized, in the section `Stacks`, this text on a
  component and a deploy (FR-602):
  `A component whose main stack is not the project's main stack takes no part in a deploy, because a deploy ships only the project's main stack today`.
Errors: -
Edge cases: lines such as `## Levels` and `## Environments` inside code fences are examples, not headings
Tests: T-305.1 [integration], T-305.2 [integration], T-305.3 [integration], T-305.4 [integration], T-305.5 [integration], T-305.6 [integration], T-305.7 [integration], T-305.8 [integration], T-305.9 [integration], T-305.10 [integration], T-305.11 [integration], T-305.12 [integration], T-305.13 [integration], T-305.14 [integration], T-305.15 [integration], T-305.16 [integration], T-305.17 [integration], T-305.18 [integration], T-305.19 [integration], T-305.20 [integration], T-305.21 [integration], T-305.22 [integration], T-305.23 [integration], T-305.24 [integration], T-305.25 [integration], T-305.26 [integration], T-305.27 [integration]  (test-cases/prd-grammar.yaml)
Traces: FR-598; FR-599; `code:prd-toolkit/references/prd-format.md`; FR-296; FR-065; FR-569; FR-571; FR-572; FR-573; FR-574; FR-575; FR-576; FR-578; FR-579; FR-582; FR-584; FR-585; FR-509; FR-512; FR-514; FR-515; FR-516; FR-517; FR-518; FR-519; FR-359; FR-450; FR-453; FR-400; FR-401; FR-420; FR-565; FR-083; FR-084; FR-090; FR-587; FR-597; FR-048; FR-055; FR-589; FR-601; FR-049; FR-602

### FR-306 prd-format.md names the fourteen sections, the Harness slot order and the harness facts
Status: live (since 14.2.0)
Source: prd-toolkit/references/prd-format.md:96 @ef6ef52
Acceptance (EARS):
- AC-306.1 The file prd-format.md shall name each of the fourteen headings of AC-298.1.
- AC-306.2 The file prd-format.md shall name the Harness slots in the order Lifecycle, Environment switch, Database
  access, Tools on the runner, Clean state, Persistent environments, Layout, HTTP requests, Fixtures, Browser
  identity, Assertions, Waits, Effects, Leaks, Acceptance.
- AC-306.3 The file prd-format.md shall hold, with white space normalized, the sentence ``Test roots:` and its whole
  list sit on the Layout bullet's first line: a wrapped continuation line is not read.`, the phrase
  `lists no backticked directory`, the headers `| Environment | Purpose | Access | Base URL | Database | Logs |` and
  `| Sink | Read from | Scanned for |`, the heading text `## Leak checks`, the shape
  `roles: {<r>: {identity, secret}}` and the phrase ``the type's `.yaml` files under `contracts/```.
Errors: -
Edge cases: the slot order matches the template's (AC-299.2)
Tests: T-306.1 [integration], T-306.2 [integration], T-306.3 [integration]  (test-cases/prd-grammar.yaml)
Traces: `code:prd-toolkit/references/prd-format.md`; FR-298; FR-299

### FR-307 prd-format.md states the lint output line forms
Status: verified
Source: prd-toolkit/references/prd-format.md:274 @ef6ef52
Acceptance (EARS):
- AC-307.1 The file prd-format.md shall state ``One line per finding: `<file>:<line>: <rule>: <message>`.``,
  ``A rule of severity `warn` prints `<file>:<line>: warn: <rule>: <message>` `` and
  `The exit code counts errors only, so a warning never fails a gate.`
- AC-307.2 The file prd-format.md shall name no rule as the one warn rule, and shall point to
  `prd_lint.py --list-rules` for each rule's severity.
Errors: -
Edge cases: today the section calls platform-word the one warn rule (E-101)
Tests: T-307.1 [integration], T-307.2 [integration]  (test-cases/prd-grammar.yaml)
Traces: `code:prd-toolkit/references/prd-format.md`

### FR-308 contract-types.md's examples are lint-valid and its sections cover each type
Status: verified
Source: prd-toolkit/references/contract-types.md:10 @ef6ef52
Acceptance (EARS):
- AC-308.1 The file `prd-toolkit/references/contract-types.md` shall hold, in this order, one example first line
  naming each of these contract files (`# file: `, `-- file: ` or `<!-- file: … -->`): `contracts/openapi.yaml`,
  `contracts/schema.sql`, `contracts/events.md`, `contracts/errors.yaml`, `contracts/permissions.yaml`,
  `contracts/config.yaml`, `contracts/data-classification.yaml`, `contracts/dependencies/geocoder.yaml` and
  `contracts/outline.yaml`.
- AC-308.2 When each example of AC-308.1, in that order, is written over the same path of the orders PRD folder of
  fixture lint-cli/orders and `prd_lint.py` runs after each write, the lint shall report no `contracts-valid` finding.
- AC-308.3 If the errors.yaml example, with its line `  metric: orders_not_found_total` removed, is written over the
  orders folder's `contracts/errors.yaml`, `prd_lint.py` shall report a `contracts-valid` finding.
- AC-308.4 The file contract-types.md shall hold these level-2 heading lines, in order: openapi, schema, events,
  errors, permissions, config, classification, dependencies, fixtures, pack, outline, components, custom,
  Observability.
- AC-308.5 The file contract-types.md shall hold, with white space normalized,
  ``A row whose glob matches no file is a `contracts-valid` violation.``, `only top-level keys count`,
  `` `view.field` `` and ``.yaml` files under `contracts/``, and shall not hold `is skipped`.
- AC-308.6 The file contract-types.md shall give no example validator that exits 0 on every input, as
  `python3 -c "import sys; sys.exit(0)"` does.
Errors: -
Edge cases: the outline example belongs to the document pack and the orders folder declares no outline type; today the custom example's validator exits 0 on any input (E-107)
Tests: T-308.1 [integration], T-308.2 [integration], T-308.3 [integration], T-308.4 [integration], T-308.5 [integration], T-308.6 [integration]  (test-cases/prd-grammar.yaml)
Traces: `code:prd-toolkit/references/contract-types.md`; `cli:prd_lint`

### FR-309 ears.md gives the five EARS patterns and what ac-ears checks
Status: verified
Source: prd-toolkit/references/ears.md:9 @ef6ef52
Acceptance (EARS):
- AC-309.1 The file `prd-toolkit/references/ears.md` shall hold a pattern table of five rows, Pattern and Form:
  Ubiquitous ``The `<system>` shall `<response>`.``, Event ``When `<trigger>`, the `<system>` shall `<response>`.``,
  State ``While `<state>`, the `<system>` shall `<response>`.``, Unwanted
  ``If `<condition>`, then the `<system>` shall `<response>`.`` and Optional
  ``Where `<feature is present>`, the `<system>` shall `<response>`.``, and five examples AC-012.1 to AC-012.5,
  labelled Ubiquitous, Event, State, Unwanted and Optional.
- AC-309.2 The file ears.md shall state that every `- AC-nnn.n` item starts with `When`, `While`, `If` or `Where`, or
  with `The <thing> shall`, and contains the word `shall`.
- AC-309.3 The file ears.md shall hold the sentence ``Combine patterns when a criterion needs both (`While` plus
  `When`), with the `While` clause first, but keep one response per criterion so one test case proves it.``
Errors: -
Edge cases: the vague-word paragraph says a number on the line silences the rule
Tests: T-309.1 [integration], T-309.2 [integration], T-309.3 [integration]  (test-cases/prd-grammar.yaml)
Traces: `code:prd-toolkit/references/ears.md`

### FR-310 clarify-categories.md gives thirteen categories, three scores and a round of at most five questions
Status: live (since 14.2.0)
Source: prd-toolkit/references/clarify-categories.md:8 @ef6ef52
Acceptance (EARS):
- AC-310.1 The file `prd-toolkit/references/clarify-categories.md` shall list thirteen numbered categories, named in
  order Stack, Data model, Flows, Error and empty states, Edge cases, Integrations, Permissions, Configuration, Data
  classification, NFR bounds, Terminology, Done signals and Packaging.
- AC-310.2 The file clarify-categories.md shall hold a table of three scores, Clear, Partial and Missing, and state
  ``Exit phase 3 when no `[NEEDS CLARIFICATION]` marker remains and every category is Clear.``
- AC-310.3 The file clarify-categories.md shall hold, as consecutive lines, five numbered steps, 1 to 5, the first
  starting `Ask at most five questions.` and the second starting
  `Make each question multiple choice, two to four options`.
Errors: -
Edge cases: the last line says to ask nothing the repo, its notes or a lookup can answer
Tests: T-310.1 [integration], T-310.2 [integration], T-310.3 [integration]  (test-cases/prd-grammar.yaml)
Traces: `code:prd-toolkit/references/clarify-categories.md`

### FR-311 quality-checklist.md's sections and yes-or-no questions
Status: verified
Source: prd-toolkit/references/quality-checklist.md:5 @ef6ef52
Acceptance (EARS):
- AC-311.1 The file `prd-toolkit/references/quality-checklist.md` shall hold the level-2 heading lines Requirements,
  Data and contracts, Flows and people, Scope and honesty and The PRD's own practices, in that order, and state
  ``Run this after `prd_lint.py` exits 0 (authoring phase 5).``
- AC-311.2 The quality-checklist.md headings Requirements, Flows and people and Scope and honesty shall each be
  followed by an empty line, four consecutive item lines starting `- [ ] `, and an empty line.
- AC-311.3 The file quality-checklist.md shall state, with white space normalized, that each practice with Applies to
  `prd` is one more question of the checklist, listed with `prd practices docs/prd/<slug>`, and
  ``A `code` practice is not asked here: the builder answers it.``
- AC-311.4 The lines of quality-checklist.md that start with `- [ ] ` shall each end with `?`, and no empty line shall
  sit between two such lines.
Errors: -
Edge cases: the Data and contracts items are not counted; today its Leaks item is a statement set apart by a blank line (E-103)
Tests: T-311.1 [integration], T-311.2 [integration], T-311.3 [integration], T-311.4 [integration]  (test-cases/prd-grammar.yaml)
Traces: `code:prd-toolkit/references/quality-checklist.md`

### FR-312 test-levels.md's level table, emphasis table and rules
Status: verified
Source: prd-toolkit/references/test-levels.md:3 @90fbb5d0
Acceptance (EARS):
- AC-312.1 The file `prd-toolkit/references/test-levels.md` shall hold rows for the levels unit, integration,
  component, system, e2e and acceptance, in that order, with other rows allowed before, between and after them, and
  its rows shall hold the Owner and Reads code? cells `builder` and `yes` for unit, `tester` and `no` for integration,
  component, system and e2e, and ``tester writes scripts from `steps:`; people sign`` and `no` for acceptance.
- AC-312.2 The file test-levels.md shall hold, after its line `## Fields each level emphasises`, rows for the levels
  unit, integration, component, system, e2e and acceptance, in that order.
- AC-312.3 The file test-levels.md shall hold, with white space normalized,
  ``Lint rule `sufficiency` fails without them.``, ``Its `expect.effects` is `[]`;``,
  ``Tests never call production third parties. Use `mock:<service>`.`` and ``Keep it on every case.``
- AC-312.4 The file test-levels.md shall state no number of levels a case can carry, shall say that a level is a row
  of the PRD's testing.md Levels table, and shall hold a row for the level `smoke`.
- AC-312.5 The references prd-format.md, contract-types.md and test-levels.md shall each count eight sufficiency
  elements, `ac` included, wherever they count them.
- AC-312.6 The file test-levels.md shall set no level limit on a `code:` target, as prd-format.md sets none.
Errors: -
Edge cases: today test-levels.md counts six levels and has no smoke row (E-102), and prd-format.md and contract-types.md count seven sufficiency elements (E-104); and its emphasis table calls a `code:` target unit level only (E-105)
Tests: T-312.1 [integration], T-312.2 [integration], T-312.3 [integration], T-312.4 [integration], T-312.5 [integration], T-312.6 [integration]  (test-cases/prd-grammar.yaml)
Traces: `code:prd-toolkit/references/test-levels.md`
