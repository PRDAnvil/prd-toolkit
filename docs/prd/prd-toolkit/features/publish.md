<!-- Format: references/prd-format.md, "Requirement blocks". -->

# publish: the PRD as one self-contained HTML page

`prd publish render` (`prd_publish.py`) renders a PRD folder's own text as one HTML page with three tabs, Overview,
Business and Technical, outside the PRD folder, with optional per-area summaries that cite their IDs. The procedure
around it (writing the summaries, deleting them, offering the page as an Artifact) belongs to the skill
`publishing-prds`, which no area of this PRD covers. Like `prd brief` (FR-368), `prd publish` runs from the plugin
only (FR-119), and the launcher gives both the publish requirements (FR-366).

Words used below:
- The **page** is the one HTML file `prd publish render` writes. Its **panels** are its three
  `<section class="panel">` elements, Overview, Business and Technical (FR-472).
- The **summaries document** is the JSON value the `--summaries` file holds,
  `{"version": <PRD version>, "areas": {<area>: {"text": <text>, "ids": [<IDs>]}}}`.
- An **area of the PRD** is the name, without `.md`, of a `features/*.md` file that holds a requirement block, or
  `nfr` for an `nfr.md` that holds one.
- The page's **chrome** is the text the page prints around the PRD's own text: tab names, headings, fact names, table
  headers, summary labels, the diagram source summary and the Overview lines. A **chrome label** is one entry of a
  language table's `labels` (prd-format.md, Language tables), and the **page language** is the language whose table
  the page takes them from (FR-485).
- An **SVG drawing element** is a tag name of the list in FR-484's Edge cases, compared lowercased.

### FR-464 The publish command takes the render subcommand, a PRD folder and --out
Status: live (since 26.1.0)
Source: prd-toolkit/scripts/prd_publish.py:31 @06707c1e
Acceptance (EARS):
- AC-464.1 If the command line names no subcommand, a subcommand other than `render`, no PRD folder or no
  `--out`, the publish command shall print argparse's usage line and error line on stderr, write no file and exit 2.
- AC-464.2 When the command line holds `-h` or `--help`, the publish command shall print its help on stdout and
  exit 0.
Errors: -
Edge cases: `render` also takes `--summaries` (FR-467); argparse's own wording past the `error:` prefix is not pinned
Tests: T-464.1 [integration], T-464.2 [integration]  (test-cases/publish.yaml)
Traces: cli:prd_publish

### FR-465 Render stops on a folder it cannot load as a PRD
Status: live (since 26.1.0)
Source: prd-toolkit/scripts/prd_publish.py:42 @06707c1e
Acceptance (EARS):
- AC-465.1 If the PRD folder holds no file named `prd.md`, the publish command shall print
  `prd_publish: <folder>: no prd.md` on stderr, `<folder>` the folder resolved, followed by
  `; found <name>; the file name is lowercase prd.md` when the folder holds an entry named `prd.md` in another
  letter case, or `prd_publish: <folder>: prd.md must be a file` when `prd.md` is a folder; write no file; and exit 2.
- AC-465.2 If section 8 of `prd.md` holds a table and the folder has no `adoption.md`, the publish command shall
  print `prd_publish: <folder>/prd.md: section 8: the adoption map moved to adoption.md in prd-toolkit 0.3; move the table there and leave "See adoption.md."`
  on stderr, write no file and exit 2.
- AC-465.3 If loading the folder raises any other error, the publish command shall print
  `prd_publish: internal error: <type>: <message>` on stderr, write no file and exit 2.
Errors: -
Edge cases: the same internal-error line follows any error other than a refusal while the page is built
(prd_publish.py:67); no black-box input is known to raise one there
Tests: T-465.1 [integration], T-465.2 [integration], T-465.3 [integration]  (test-cases/publish.yaml)
Traces: cli:prd_publish; `prdlint/model.py` load

### FR-466 Render refuses an --out inside the PRD folder
Status: live (since 26.1.0)
Source: prd-toolkit/scripts/prd_publish.py:53 @06707c1e
Acceptance (EARS):
- AC-466.1 If `--out`, resolved, is the PRD folder or a path under it, the publish command shall print
  `refused: --out is inside the PRD folder` on stderr, write no file and exit 1, before it reads any summaries file.
Errors: -
Edge cases: a `..` that leads back into the folder is resolved first; the PRD folder itself as `--out` is refused;
the brief command refuses its own `--out` with the same line (AC-362.1)
Tests: T-466.1 [integration]  (test-cases/publish.yaml)
Traces: cli:prd_publish

### FR-467 Render stops on a summaries file it cannot read
Status: live (since 26.1.0)
Source: prd-toolkit/scripts/prd_publish.py:56 @06707c1e
Acceptance (EARS):
- AC-467.1 If the `--summaries` file cannot be read or does not parse as JSON, the publish command shall print
  `prd_publish: cannot read <file>: <reason>` on stderr, `<file>` as the command line gives it, write no file and
  exit 2.
Errors: -
Edge cases: a file that does not decode as UTF-8 takes the same line
Tests: T-467.1 [integration]  (test-cases/publish.yaml)
Traces: cli:prd_publish

### FR-468 Render refuses summaries that do not fit the PRD
Status: verified
Source: prd-toolkit/scripts/prdlint/publish.py:145 @b679edaf
Acceptance (EARS):
- AC-468.1 If the summaries document is a JSON array, string, number or boolean, or its `areas` is not an object,
  the publish command shall print `refused: summaries: must be an object with version and areas` as its one
  stderr line, write no file and exit 1.
- AC-468.2 If the document's `version` differs from the PRD's `version:`, the publish command shall print
  `refused: summaries: version <v> is not the PRD's <version>` on stderr, write no file and exit 1.
- AC-468.3 If a key of `areas` is not an area of the PRD, that is, neither the name without `.md` of a
  `features/*.md` file that holds a requirement block nor `nfr` for an `nfr.md` that holds one, the publish command
  shall print `refused: summaries: area '<name>' does not exist` on stderr, write no file and exit 1.
- AC-468.4 If an area's entry is not an object whose `text` is a string, the publish command shall print
  `refused: summaries: <area>: must be an object with text and ids`, check nothing else of that entry, write no
  file and exit 1.
- AC-468.5 If an entry has `ids` that is not a list of strings, the publish command shall print
  `refused: summaries: <area>: ids must be a list of requirement IDs`, check nothing else of that entry, write no
  file and exit 1.
- AC-468.6 If an ID in an entry's `ids` is no requirement block's ID, the publish command shall print
  `refused: summaries: <area>: <ID> is not defined`, and if it is a block of another area,
  `refused: summaries: <area>: <ID> belongs to area '<owner>'`; and write no file and exit 1.
- AC-468.7 If an entry's `text` is longer than 600 characters, the publish command shall print
  `refused: summaries: <area>: text is <n> characters; at most 600`, write no file and exit 1.
- AC-468.8 When a summaries document has more than one problem, the publish command shall print one `refused:`
  line per problem, the version's first, then each area's in the document's order, an area's IDs in their order
  before its length.
- AC-468.9 If the summaries document is JSON `null`, the publish command shall print
  `refused: summaries: must be an object with version and areas` as its one stderr line, write no file and exit 1.
- AC-468.10 If the summaries document is an object that has no `areas` key, the publish command shall print
  `refused: summaries: must be an object with version and areas` as its one stderr line, write no file and exit 1.
Errors: -
Edge cases: `null` and a missing `areas` are refused like any other document that is not an object with version and
areas (AC-468.9 for E-162, AC-468.10 for Q-79, the owner's answers of 2026-12-08); an entry with no `ids` key is read as no IDs; a text of exactly 600 characters is accepted
(AC-468.7); an `AC-` or `T-` ID is not defined (AC-468.6); `overview` is no area (AC-468.3)
Tests: T-468.1 [integration], T-468.2 [integration], T-468.3 [integration], T-468.4 [integration], T-468.5 [integration], T-468.6 [integration], T-468.7 [integration], T-468.8 [integration], T-468.9 [integration], T-468.10 [integration]  (test-cases/publish.yaml)
Traces: cli:prd_publish

### FR-469 Render writes the page and names it
Status: live (since 26.1.0)
Source: prd-toolkit/scripts/prd_publish.py:72 @06707c1e
Acceptance (EARS):
- AC-469.1 When the page renders, the publish command shall write it to `--out` as UTF-8, creating missing parent
  folders and replacing an existing file, print `wrote <out>` on stdout, `<out>` as the command line gives it, and
  exit 0.
- AC-469.2 If the page cannot be written, the publish command shall print `prd_publish: cannot write <path>: <reason>`
  on stderr, `<path>` the `--out` path resolved, and exit 2.
- AC-469.3 The publish command shall write its stdout and stderr as UTF-8 whatever the locale.
Errors: -
Edge cases: diagram notes (FR-483) are printed before the page is written, so a write failure follows them
Tests: T-469.1 [integration], T-469.2 [integration], T-469.3 [integration]  (test-cases/publish.yaml)
Traces: cli:prd_publish

### FR-470 The page loads nothing and shows PRD text as text
Status: live (since 26.1.0)
Source: prd-toolkit/scripts/prdlint/publish.py:21 @06707c1e
Acceptance (EARS):
- AC-470.1 The page shall hold no `<script`, `<link`, `<img`, `<iframe`, `<object` or `<embed`, no tag with a `src`
  attribute, no `url(` before its first `</style>`, and no `href` value that starts with anything but `#`, `http://`, `https://`
  or `mailto:`.
- AC-470.2 When PRD text holds raw HTML, `$name` or a double-brace placeholder, the page shall show it as text,
  HTML escaped; an image `![alt](url)` shall show as `!` followed by a link when the URL starts with `http://` or
  `https://`, and as text otherwise; and a Markdown link whose target starts with none of `#`, `http://`,
  `https://` and `mailto:` shall stay text.
- AC-470.3 When a part the page renders from Markdown holds no text (a section of `prd.md`, the Levels section of
  `testing.md`, the Environments section of `operations.md`, the body of `links.md`), the page shall show
  `<p class="none">None.</p>` in its place.
Errors: -
Edge cases: PRD text renders as CommonMark with tables, raw HTML off and images off; the template's own style
sheet holds no `url(`; the PRD's own words may quote `src=`, since the page shows them as text (AC-470.2), which
loads nothing (E-166)
Tests: T-470.1 [integration], T-470.2 [integration], T-470.3 [integration]  (test-cases/publish.yaml)
Traces: cli:prd_publish

### FR-471 The page header names the project, version, status, commit and date
Status: verified
Source: prd-toolkit/scripts/prdlint/publish.py:261 @b679edaf
Acceptance (EARS):
- AC-471.1 The page shall open with a header holding an `<h1>` of the text of the first line of `prd.md` that
  starts with `# `, or the `prd:` slug when there is none, then a facts list of `Project` (the slug),
  `PRD version`, `Status`, `Commit` and `Generated` (the local date, `YYYY-MM-DD`), and its `<title>` shall be
  `<slug> PRD <version>`.
- AC-471.2 When the PRD's `status:` is other than `Approved`, the header shall show it inside
  `<span class="status-flag">`; when it is `Approved`, no element after the style sheet shall carry that class.
- AC-471.3 The header's `Commit` shall be the short hash `git rev-parse --short HEAD` prints in the PRD's
  repository, or `no commit` when the PRD is in no git repository or the repository has no commit.
- AC-471.4 When a file under the PRD folder differs from HEAD (changed, staged, deleted or untracked), the header's
  `Commit` shall be the short hash followed by one space and the page language's label for uncommitted changes,
  `(uncommitted changes)` in `en`.
Errors: -
Edge cases: with git not on PATH the commit is `no commit` (AC-471.3); a change outside the PRD folder leaves the
hash bare (AC-471.4, Q-82, the owner's answer of 2026-12-08)
Tests: T-471.1 [integration], T-471.2 [integration], T-471.3 [integration], T-471.4 [integration]  (test-cases/publish.yaml)
Traces: cli:prd_publish

### FR-472 The page has three tabs switched without script, Overview first
Status: live (since 26.1.0)
Source: prd-toolkit/templates/publish/page.html:56 @06707c1e
Acceptance (EARS):
- AC-472.1 The page shall hold three radio inputs `tab-overview`, `tab-business` and `tab-technical`, in that
  order, with only `tab-overview` checked, their labels `Overview`, `Business` and `Technical`, and three
  `<section class="panel">` elements with the ids `overview`, `business` and `technical`, in that order, inside
  `<html lang="<code>">`.
- AC-472.2 The page's style sheet shall show every panel and hide the tab bar when the page is printed.
Errors: -
Edge cases: the style sheet carries light and dark colours (`prefers-color-scheme`)
Tests: T-472.1 [integration], T-472.2 [integration]  (test-cases/publish.yaml)
Traces: cli:prd_publish

### FR-473 The Overview tab shows the PRD's own facts in a fixed order
Status: live (since 26.1.0)
Source: prd-toolkit/scripts/prdlint/publish.py:414 @06707c1e
Acceptance (EARS):
- AC-473.1 The Overview panel shall hold, in this order: the line
  `<version> · <status> · Owner: <owner> · Updated <updated>` from the frontmatter; `What it is`, the first
  paragraph of section 2; `Principles`, section 2's `Principles:` part; `Architecture`, section 4; `Areas`;
  `Open errors`; `Linked PRDs`; `Getting started`, section 2's `Getting started:` part; and the line
  `A snapshot of the PRD at version <version>. The PRD in the repository is the authority.`; each part under an
  `<h2>`, the PRD's text rendered from Markdown.
- AC-473.2 When a part's source is empty or absent, the Overview panel shall leave out that part and its heading.
- AC-473.3 The Areas part shall be a table `Area | Adoption | Requirements` with one row per `features/*.md` file,
  sorted by name, its adoption state from `adoption.md` or `-`, and its FR and NFR blocks counted by status as
  `<n> <status>`, comma-separated, in the order live, verified, built, approved, as-built, removed blocks left out
  and `-` when nothing is counted.
- AC-473.4 The Open errors part shall read `No open errors.`, `1 open error; the Technical tab lists them` or
  `<n> open errors; the Technical tab lists them`, by the number of open `errors.md` entries.
- AC-473.5 The Linked PRDs part shall list the Upstreams locations of `links.md` under `Upstreams` and its
  Consumers locations under `Consumers`, each in a code span without its backticks, and `None.` under a heading
  whose table has no row.
Errors: -
Edge cases: the Overview takes no summary box; `nfr.md` is no row of Areas; a part is left out when its source is
empty, so Linked PRDs needs a links.md row
Tests: T-473.1 [integration], T-473.2 [integration], T-473.3 [integration], T-473.4 [integration], T-473.5 [integration]  (test-cases/publish.yaml)
Traces: cli:prd_publish; `prdlint/overview.py` facts

### FR-474 The Business tab
Status: verified
Source: prd-toolkit/scripts/prdlint/publish.py:310 @b679edaf
Acceptance (EARS):
- AC-474.1 The Business panel shall hold, in this order, the `<h2>` headings `Summary and goals` (section 2),
  `Glossary` (section 3), `User journeys`, one `Requirements: <area>` per area other than `nfr` in the order of the
  requirement blocks, `Open assumptions`, `Open questions` (section 13), `Running in each environment` and
  `Open error entries`, each area's heading followed by its summary box and its FR and NFR blocks, never its UJ
  blocks.
- AC-474.2 The User journeys part shall show each UJ block as FR-475 shows a block, followed by a paragraph of its
  `Flow:` text, or `None.` when the PRD has no UJ block.
- AC-474.3 The Open assumptions part shall be a table `ID | Assumption | Status` of the section 12 rows whose status
  is `open` or `awaiting <who>`, leaving out `confirmed` and `corrected` rows, or `None.` when no row is left.
- AC-474.4 The Running in each environment part shall be a table `Environment | PRD version | Commit | Date` with one
  row per Deployed row of `operations.md`, then, for each environment whose Production is `yes` and that has no
  Deployed row, a row of the environment, `not deployed` and two empty cells.
- AC-474.5 The Open error entries part shall list `<E-id> <title>` for each open `errors.md` entry, in file order,
  or `None.` when none is open.
- AC-474.6 When a UJ block's `Flow:` runs over continuation lines, the User journeys part shall show the whole Flow
  in its one paragraph, each continuation line, its leading white space removed, joined to the line before it by one
  space.
- AC-474.7 The Running in each environment part shall show a Deployed row's PRD version cell as the row holds it, a
  change number (`CH-` and digits) included.
Errors: -
Edge cases: an environment with Production `no` and no Deployed row is not listed (AC-474.4); an `awaiting <who>`
row is open (AC-474.3, Q-80, the owner's answer of 2026-12-08); a Flow over several lines is E-158 (AC-474.6), and a
`corrected` assumption E-161 (AC-474.3)
Tests: T-474.1 [integration], T-474.2 [integration], T-474.3 [integration], T-474.4 [integration], T-474.5 [integration], T-474.6 [integration], T-474.7 [integration], T-474.8 [integration]  (test-cases/publish.yaml)
Traces: cli:prd_publish

### FR-475 Each requirement block shows its ID, title, status and criteria
Status: live (since 26.1.0)
Source: prd-toolkit/scripts/prdlint/publish.py:212 @06707c1e
Acceptance (EARS):
- AC-475.1 The page shall show a requirement block as an `<h3>` whose id is the block's ID, holding the ID, the
  title, a chip `<span class="chip chip-<letters>">` with the block's status, `<letters>` the status's lowercase
  letters alone, and a `<small class="none">` holding ` since <X.Y.Z>` when the Status line has one, followed by a
  list of its ACs, each an `<li>` whose id is the AC's ID, holding the ID in bold and the criterion as inline
  Markdown.
- AC-475.2 When an AC is removed, the page shall show its ID and original text struck through inside
  `<span class="removed">`, followed by ` (removed)`.
Errors: -
Edge cases: a block with no Status line shows the chip `-` (class `chip-`); `as-built` gives the class `chip-asbuilt`
Tests: T-475.1 [integration], T-475.2 [integration]  (test-cases/publish.yaml)
Traces: cli:prd_publish

### FR-476 A summary box sits under its area, labelled with its IDs
Status: live (since 26.1.0)
Source: prd-toolkit/scripts/prdlint/publish.py:192 @06707c1e
Acceptance (EARS):
- AC-476.1 When the summaries document has an entry for an area, the page shall show directly after that area's
  heading a `<div class="summary">` holding the label `Summary by Claude of <IDs>, PRD <version>`, the entry's text
  HTML escaped and never read as Markdown, and `Blocks:` followed by a link to `#<ID>` for each ID; and with no
  `--summaries` the page shall hold no summary box.
- AC-476.2 The label shall join the entry's IDs with `, `, in their order, writing each run of three or more
  adjacent IDs of one kind whose numbers rise by one as `<first>–<last>`.
- AC-476.3 When an entry's `ids` is empty or absent, the box's label shall be
  `Summary by Claude of area <area>, PRD <version>` and the box shall hold no `Blocks:` line.
- AC-476.4 When the summaries document has an entry for `nfr`, the page shall show its box in the Technical panel's
  Non-functional requirements part, before the NFR blocks.
Errors: -
Edge cases: two adjacent IDs stay two (AC-476.2)
Tests: T-476.1 [integration], T-476.2 [integration], T-476.3 [integration], T-476.4 [integration]  (test-cases/publish.yaml)
Traces: cli:prd_publish

### FR-477 The Technical tab
Status: live (since 26.1.0)
Source: prd-toolkit/scripts/prdlint/publish.py:368 @06707c1e
Acceptance (EARS):
- AC-477.1 The Technical panel shall hold, in this order, the `<h2>` headings `Metadata and stack` (each frontmatter
  key and value, in file order, then section 1), `Architecture` (section 4), `Contracts`,
  `Non-functional requirements`, `Test levels` (the `## Levels` section of `testing.md`),
  `Requirement to test matrix`, `Environments` (the `## Environments` section of `operations.md`), `Runbook`,
  `Standards registry` (section 5), `Skills registry` (section 6), `Contract types` (section 7) and `Error ledger`.
- AC-477.2 When the PRD folder holds `links.md`, the Technical panel shall hold `Links` between Environments and
  Runbook, showing the text of `links.md` without its first line when that line is a level-1 heading.
- AC-477.3 The Non-functional requirements part shall show each NFR block as FR-475 does, or `None.` when the PRD
  has no NFR block.
Errors: -
Edge cases: with no `links.md` there is no Links heading (AC-477.2)
Tests: T-477.1 [integration], T-477.2 [integration], T-477.3 [integration]  (test-cases/publish.yaml)
Traces: cli:prd_publish

### FR-478 The Technical tab indexes the contracts
Status: live (since 26.1.0)
Source: prd-toolkit/scripts/prdlint/publish.py:306 @06707c1e
Acceptance (EARS):
- AC-478.1 The Contracts part shall list, each in a code span, under `Operations` the operationIds of
  `contracts/openapi.yaml` sorted, under `Tables` the tables of `contracts/schema.sql` sorted, each followed by its
  sorted columns in parentheses, and under `Events` the event names of `contracts/events.md` sorted; and under
  `Error codes` a table `Code | Status | Meaning` of the codes of `contracts/errors.yaml` in file order.
- AC-478.2 When a contract has no item, the Contracts part shall show `None.` under its heading.
Errors: -
Edge cases: -
Tests: T-478.1 [integration], T-478.2 [integration]  (test-cases/publish.yaml)
Traces: cli:prd_publish

### FR-479 The requirement to test matrix
Status: verified
Source: prd-toolkit/scripts/prdlint/publish.py:351 @b679edaf
Acceptance (EARS):
- AC-479.1 The matrix shall be a table `Requirement | Status | Test | Level | Gate | In code` holding, for each
  FR and NFR block in block order, UJ blocks left out, one row per T-id of its Tests line with the block's status
  chip, the T-id, its level, the level's Gate from the Levels table of `testing.md` or `-`, and `cited` when a file
  under the test roots cites the T-id, else `missing`; and one row `no tests`, with empty Level, Gate and In code,
  for a block with no T-id.
Errors: -
Edge cases: a UJ block never has tests, so it takes no row (Q-81, the owner's answer of 2026-12-08)
Tests: T-479.1 [integration], T-479.2 [integration]  (test-cases/publish.yaml)
Traces: cli:prd_publish; `prdlint/status.py` matrix

### FR-480 The runbook
Status: live (since 26.1.0)
Source: prd-toolkit/scripts/prdlint/publish.py:348 @06707c1e
Acceptance (EARS):
- AC-480.1 The Runbook part shall be a numbered list of the runbook steps of `operations.md`, each its title as
  inline Markdown, followed by ` (<actor>, <env>)` when the step line follows the step grammar, and a list of its
  labelled lines, each `<strong>Label:</strong>` and the label's value as inline Markdown, in the step's order; or
  `None.` when there is no step.
Errors: -
Edge cases: a repeated label shows its first value
Tests: T-480.1 [integration]  (test-cases/publish.yaml)
Traces: cli:prd_publish

### FR-481 The error ledger, without evidence
Status: verified
Source: prd-toolkit/scripts/prdlint/publish.py:378 @b679edaf
Acceptance (EARS):
- AC-481.1 The Error ledger part shall show each `errors.md` entry, in file order, as a `<div class="entry">` whose
  id is the entry's ID, holding an `<h3>` of the ID and title, then a facts list of State, Detected, Classification,
  Reopened, Confirmed, Touches, URL, Explanation, Diagnosis, Resolution and Recurrence of, in that order (the order
  of prd-format.md's entry shape, Evidence left out), each value as inline Markdown, leaving
  out each fact whose value is empty or `-`.
- AC-481.2 The page shall hold no line of any entry's `Evidence:`.
Errors: -
Edge cases: State is the derived state (unclassified, proposed, confirmed, resolved); `Reopened:`, `URL:` and
`Explanation:` are shown like the other facts and only `Evidence:` is left out (E-159, the owner's answer of
2026-12-08; T-481.3)
Tests: T-481.1 [integration], T-481.2 [integration], T-481.3 [integration]  (test-cases/publish.yaml)
Traces: cli:prd_publish

### FR-482 A mermaid diagram is drawn as inline SVG with its source folded
Status: verified
Source: prd-toolkit/scripts/prdlint/publish.py:34 @b679edaf
Acceptance (EARS):
- AC-482.1 When a `mermaid` fence renders and its SVG passes the check of FR-484, the page shall show a
  `<figure class="diagram">` holding the SVG, whose root id is `diagram-<n>` and every other id `diagram-<n>-<id>`,
  each `url(#…)` and `href="#…"` pointing into `diagram-<n>`, followed by a closed `<details>` whose summary is the page language's label for the diagram
  source, `Diagram source` in `en`, and which holds the fence's source, HTML escaped, in `<pre class="mermaid-source">`.
- AC-482.2 The page shall number its `mermaid` fences from 1 in the order its panels hold them, Overview, then
  Business, then Technical, a fence that is not drawn included, so that section 4, shown on two tabs, takes two
  numbers.
Errors: -
Edge cases: a source is rendered once per page and numbered per place; a fence's text between SVG tags keeps its
`#` text; the summary follows the page language like every other chrome label (E-160, the owner's answer of
2026-12-08; T-482.3)
Tests: T-482.1 [integration], T-482.2 [integration], T-482.3 [integration]  (test-cases/publish.yaml)
Traces: cli:prd_publish; `prdlint/diagrams.py` render_svg

### FR-483 A diagram that cannot be drawn shows its source
Status: live (since 26.1.0)
Source: prd-toolkit/scripts/prdlint/publish.py:42 @06707c1e
Acceptance (EARS):
- AC-483.1 If a `mermaid` fence cannot be drawn, the page shall show its source, HTML escaped, in
  `<pre class="mermaid">`, and the publish command shall print
  `prd_publish: diagram at <file>:<line> shown as source: <reason>` on stderr once per file, line and reason,
  `<file>` the PRD file and `<line>` the fence's opening line, and still write the page and exit 0.
- AC-483.2 The reason shall be `the renderer cannot load: <first line>` when the renderer cannot be imported,
  `the renderer failed: <first line>` when it raises, and otherwise the reason FR-484 returns, `<first line>` the
  first line of the error's message, or its type's name when the message is empty.
- AC-483.3 When a fence's info string starts with a word other than `mermaid`, the page shall show it as
  `<pre><code class="language-<word>">`.
Errors: -
Edge cases: a failure while renumbering or checking the SVG gives `the SVG could not be read: <type>: <first line>`
(diagrams.py:48), with no black-box input known to cause one; the publish command checks pyyaml, sqlglot,
openapi-spec-validator and markdown-it-py on start (FR-010) and never the renderer, so a missing renderer is
AC-483.2's first reason
Tests: T-483.1 [integration], T-483.2 [integration], T-483.3 [integration]  (test-cases/publish.yaml)
Traces: cli:prd_publish

### FR-484 The SVG check admits only a self-contained numbered drawing
Status: live (since 26.1.0)
Source: prd-toolkit/scripts/prdlint/diagrams.py:171 @06707c1e
Acceptance (EARS):
- AC-484.1 When `check_svg` is given one `<svg>` element, with nothing around it but white space and one leading
  `<?xml …?>` declaration, whose root id is `diagram-<n>`, whose tags are SVG drawing elements, and whose every
  `href` and `url(` targets `#diagram-<n>` or `#diagram-<n>-…`, it shall return None.
- AC-484.2 If the text is not one `<svg>` element, `check_svg` shall return `the SVG is not one <svg> element`; if
  it holds `<!`, or `<?` from the root on, `the SVG holds a comment, CDATA or processing instruction`; and if the
  root's id is not `diagram-<n>`, `the SVG's root has no diagram-<n> ID`.
- AC-484.3 If the SVG holds `<script` or `:script`, in any letter case, `check_svg` shall return
  `the SVG holds <script`; `<foreignObject` in any letter case, `the SVG holds <foreignObject`; and an attribute
  whose name starts with `on`, or `on…=` in its text with character references decoded,
  `the SVG holds an on…= attribute`.
- AC-484.4 If an `href` or `…:href` attribute's value, as written or decoded, does not start with `#diagram-<n>`
  followed by `-` or its end, `check_svg` shall return `the SVG holds an href that is not #…`; and if a `url(`, as
  written or decoded, does not target `#diagram-<n>` followed by `-`, `)`, a quote or white space,
  `the SVG holds a url( that is not url(#…)`.
- AC-484.5 If a tag's name is not an SVG drawing element, `check_svg` shall return
  `the SVG holds <name>, which is not a drawing element`, `<name>` lowercased; if a tag does not close,
  `the SVG holds a tag that does not close`; and if a `<title>` or `<desc>` holds a tag or does not close,
  `the SVG holds a tag inside <title>, where HTML reads it`, or `<desc>`.
- AC-484.6 If the decoded text holds a backslash, `check_svg` shall return
  `the SVG holds a backslash, which CSS can use to hide url( or @import`; and if it holds `@import`, `@font-face`,
  `image-set(`, `image(`, `src(` or `src=`, `the SVG holds <word>` for the first of them in that order.
- AC-484.7 When an SVG breaks more than one rule, `check_svg` shall return the reason of the first in the order of
  AC-484.2 to AC-484.6.
Errors: -
Edge cases: the drawing elements are a, circle, clipPath, defs, desc, ellipse, feBlend, feColorMatrix,
feComponentTransfer, feComposite, feConvolveMatrix, feDiffuseLighting, feDisplacementMap, feDistantLight,
feDropShadow, feFlood, feFuncA, feFuncB, feFuncG, feFuncR, feGaussianBlur, feMerge, feMergeNode, feMorphology,
feOffset, fePointLight, feSpecularLighting, feSpotLight, feTile, feTurbulence, filter, g, line, linearGradient,
marker, mask, metadata, path, pattern, polygon, polyline, radialGradient, rect, stop, style, svg, switch, symbol,
text, textPath, title, tspan, use and view, compared lowercased; attributes are read as the HTML tokenizer reads
them, the first of a repeated attribute counting
Tests: T-484.1 [integration], T-484.2 [integration], T-484.3 [integration], T-484.4 [integration], T-484.5 [integration], T-484.6 [integration], T-484.7 [integration]  (test-cases/publish.yaml)
Traces: code:prdlint.diagrams.check_svg

### FR-485 The page chrome follows the PRD's language
Status: verified
Source: prd-toolkit/scripts/prdlint/publish.py:60 @b679edaf
Acceptance (EARS):
- AC-485.1 When `prd.md` names a `language:` that has a table, the page shall show each chrome label the table's
  `labels` holds (tab names, headings, facts, table headers, summary labels, the diagram source summary and the
  Overview lines) in that
  language, set `<html lang>` to the language's code, and show the PRD's own text as written.
- AC-485.2 When `prd.md` names no `language:`, or one with no table, the page shall take its chrome from the `en`
  table and hold `<html lang="en">`.
Errors: -
Edge cases: a key a language table lacks falls back to `en` (publish.py:61), untested here since the toolkit's
`en` and `es` tables hold the same keys; stderr lines stay English; the diagram source summary is AC-482.1's
Tests: T-485.1 [integration], T-485.2 [integration]  (test-cases/publish.yaml)
Traces: cli:prd_publish; `references/languages/*.yaml` labels

### FR-486 The publish requirements file lists the script's dependencies
Status: live (since 26.1.0)
Source: prd-toolkit/scripts/requirements-publish.txt:1 @06707c1e
Acceptance (EARS):
- AC-486.1 The publish requirements file shall hold one line per package of the dependency header of
  `prd_publish.py`, with the same version specifier, sorted by name: `markdown-it-py>=3.0`, `mermaidx==0.11.3`,
  `openapi-spec-validator>=0.7`, `pyyaml>=6.0` and `sqlglot>=25`.
Errors: -
Edge cases: the launcher passes it for `prd publish` and `prd brief` (FR-366); it is not vendored (AC-098.5)
Tests: T-486.1 [integration]  (test-cases/publish.yaml)
Traces: code:prd-toolkit/scripts/requirements-publish.txt
