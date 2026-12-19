# Briefs

A brief is a page for the person who asked for a change, the requester: what they will see, how its numbers are
decided, what it needs from them, what it will not do and how they will know it is right. Its source is a Markdown
file committed in the PRD folder, `briefs/<scope>.md`, which these requirements give a grammar, seven lint rules and
four subcommands of `prd brief` (`prd_brief.py`): `scope` gathers what a brief may say, `check` lints one brief,
`render` writes it as one HTML page, and `collect` matches the requester's answers to what the brief asked. The
procedure around them (writing the prose, querying figures, the owner's review, sharing) belongs to the skill
`briefing-requesters`, which no area of this PRD covers. `prd brief` runs from the plugin only (FR-119); the seven
rules live in `prdlint/rules/briefs.py`, which the vendored copy carries, so a repository's own lint and CI run them.

Words used below:
- A **brief file** is a regular file directly in the folder `briefs/` of a PRD folder, its name ending in `.md`. That
  PRD folder is its **own PRD**. Its **scope** is its front matter's `brief` value: an area name, or a change-set ID
  `CS-nnn` (three digits). A brief whose scope is a change-set ID is a **change-set brief**; any other is an **area
  brief**.
- The **repository root** of a PRD folder is the folder three levels above it (`<prd>/../../..`), as `links.md`
  locations assume.
- The **members** of an area brief are its own PRD alone. The members of a change-set brief are the rows of its own
  PRD's record `changes/<scope>.md`, in the record's order, each named by its PRD cell. A member's **checkout** is the
  folder its Location cell names, read relative to the own PRD's repository root; its PRD folder is
  `<checkout>/docs/prd/<PRD>`; it is **found** when that folder holds a regular file `prd.md`. A Location written as a
  git URL is never found. The row whose PRD cell is the own PRD's `prd:` slug is the own PRD.
- The **member areas** of an area brief are its scope. Those of a change-set brief are, for each found member in
  order, each area of that member whose `features/<area>.md` holds a block heading for an ID in the row's IDs cell (an
  AC counted as its block), in file-name order.
- An **area's pack** is the pack its `Target:` line names, else the pack of the PRD's section 1 `Pack:` line, else
  `service 1.0.0 (prd-toolkit)`, resolved as lint resolves it (prd-format.md, Target profiles).
- The **body** is the text after the front matter. A **section** is a level-2 heading (`## `) and the lines up to the
  next one. **Prose** is the body outside pack blocks, HTML comments, fenced code and the section `## Answers`.
- A **paragraph** is a run of non-empty lines that holds no heading, list item, table row or fence line; a **list
  item** is a line that starts with `- `, `* ` or a number and `. `, with the indented lines after it; a **table row**
  is a line that starts with `|`, other than a table's header row and its separator row. A paragraph or list item
  **ends with a marker** when the last text of its last line, trailing white space aside, is a whole `<!-- ids: … -->`
  marker; a table row does when its last cell's text ends with one.
- A **cited ID** is an ID that an `ids` marker or an `open` question marker names: `FR-nnn`, `NFR-nnn`, `UJ-nn` or
  `AC-nnn.n`, written alone for an ID of the own PRD, or as `<prd>:<ID>` (`billing:FR-001`) for an ID of another member
  of a change-set brief, `<prd>` that member's PRD cell.
- The **front matter** is read as YAML with every scalar a date or a time would be kept as the text written, so
  `as-of: 2026-12-05T15:20:00Z` is a string; the brief's rules and `scope` read it the same way.
- An **SVG** is the text from a `<svg` to the `</svg>` that closes it, read in the text with every HTML comment (a
  `<!--` to the next `-->`) replaced by the line breaks it held, the text render puts on the page (AC-362.5). A
  tag's attributes are its items `name`, `name=value`, `name="…"` and `name='…'`, a `>` inside quotes being part of the
  value, and an attribute's name is read in either case. Tags are read from the text as written; every other check
  reads each attribute value and the text between tags with its character references (`&#105;`, `&#x2d;`, `&lt;`)
  decoded, as the browser decodes them, so `@&#105;mport` is `@import` and a `&lt;p&gt;` between tags is text, not a
  tag. An **HTML breakout element** is one whose start or end tag ends an SVG in the browser: `b`, `big`,
  `blockquote`, `body`, `br`, `center`, `code`, `dd`, `div`, `dl`, `dt`, `em`, `embed`, `font`, `h1` to `h6`, `head`,
  `hr`, `i`, `img`, `li`, `listing`, `menu`, `meta`, `nobr`, `ol`, `p`, `pre`, `ruby`, `s`, `small`, `span`, `strike`,
  `strong`, `sub`, `sup`, `table`, `tt`, `u`, `ul` and `var`, a tag's name matching one in either case and in whole
  (`<path` is not `p`). It is **self-contained** when it holds no `<script` and no
  `<foreignObject` (either case), no start or end tag of an HTML breakout element, no attribute whose name starts
  with `on` (`onload=`), no `<set` or `<animate…`
  element (either case) whose `attributeName` is `href`, `xlink:href` or `src`, no `href`, `xlink:href` or `src`
  attribute whose value does not start with `#`, no `url(` whose argument does not start with `#`, no `@import` and
  no `image-set(` (either case).

## Requirements

### FR-368 The brief command line
Status: verified
Source: prd-toolkit/scripts/prd_brief.py:49 @51858afb
Acceptance (EARS):
- AC-368.1 If `prd_brief.py` is run with no subcommand, or with one that is not `scope`, `check`, `render` or
  `collect`, or with an option or a missing argument its subcommand does not take, the brief command shall print
  argparse's usage line and a `prd_brief.py: error:` line on stderr, print nothing on stdout, write no file and exit 2.
- AC-368.2 When run with `-h` or `--help`, before or after a subcommand, the brief command shall print that help on
  stdout and exit 0.
- AC-368.3 If the `<brief>` argument of `check`, `render` or `collect` names no brief file (no regular file, a name
  not ending `.md`, a parent folder not named `briefs`, or a grandparent folder with no `prd.md`), the brief command
  shall print `prd_brief: <brief>: not a brief file; a brief is briefs/<name>.md in a PRD folder` on stderr, `<brief>`
  as given, write no file and exit 2.
Errors: -
Edge cases: an unexpected failure prints `prd_brief: internal error: <exception type>: <message>` on stderr, no traceback, and exits 2 (no test: no black-box input triggers it); FR-010's missing-package line and exit 2 come before the command line is read (area lint-cli); stdout and stderr are UTF-8 whatever the locale
Tests: T-368.1 [integration], T-368.2 [integration], T-368.3 [integration]  (test-cases/briefs.yaml)
Traces: cli:prd_brief

### FR-354 The brief file's front matter and sections
Status: verified
Source: prd-toolkit/scripts/prdlint/brief.py:648 @347032ca
Acceptance (EARS):
- AC-354.1 If a brief file does not start with a line `---`, a YAML mapping and a closing line `---`, the rule
  `brief-front-matter` shall report it at line 1 with `no front matter: start the file with --- and a YAML mapping closed by ---`,
  or, when the text between the two lines is not a YAML mapping, with `front matter: <the parser's problem, or not a mapping>`,
  and the brief's other rules shall report nothing for that file.
- AC-354.2 If the front matter lacks any of `brief`, `title`, `requester`, `state`, `made-from` and `rev`, the rule
  `brief-front-matter` shall report `missing key '<key>'` at line 1, once per missing key, in that order.
- AC-354.3 If `brief` differs from the file's name without `.md`, `state` is not `proposed`, `in-development` or
  `live`, `requester` holds `@`, `made-from` is not a mapping from a name to a version `X.Y.Z`, or `rev` is not a whole
  number of at least 1, the rule `brief-front-matter` shall report, at the key's line,
  `brief '<value>' does not match the file name <name>`, `state '<value>' is not one of proposed, in-development, live`,
  `requester must be a name, not an address`, `made-from must map each member to its version X.Y.Z` or
  `rev must be a whole number of at least 1`.
- AC-354.4 If an area brief's scope has no `features/<scope>.md` in its own PRD, or a change-set brief's own PRD
  has no `changes/<scope>.md`, the rule `brief-front-matter` shall report, at the `brief` line,
  `brief '<scope>': no area features/<scope>.md` or `brief '<scope>': no change-set record changes/<scope>.md`.
- AC-354.5 If an item of the front matter's `figures` list has no `id` of the form `F` and a number, repeats an
  earlier item's `id`, has neither `value` nor `rows` or has both, or has a `rows` whose `data` holds more than 20
  rows, the rule `brief-front-matter` shall report, at the item's first line, `figure <n>: id must be F and a number`,
  `figure <id>: id repeats figure <n>`, `figure <id>: has neither value nor rows`, `figure <id>: has both value and rows`
  or `figure <id>: rows holds <k> rows; at most 20`, `<n>` the item's position from 1. An item whose `id` is not
  `F` and a number gets the first of these alone: no `figure <id>` finding of this AC or of AC-356.1 names it.
- AC-354.6 If the body's level-2 headings are not, in order, `## Why`, `## What you'll see`,
  `## How the numbers are decided`, `## Questions for you`, `## What it won't do`, `## How you'll know it's right` and
  `## What happens next`, optionally followed by `## Answers` last, the rule `brief-sections` shall report
  `missing section '<heading>'` at line 1 for each one absent, `section '<heading>' is out of order` at a heading that
  comes after one it must precede, and `unexpected section '<heading>'` at any other level-2 heading.
- AC-354.7 When a brief file's front matter and sections are as AC-354.2 to AC-354.6 require and its body
  holds no `## Answers` section, figures included, the rules `brief-front-matter` and `brief-sections` shall report
  nothing for it, since the Answers section may be absent before the first collect.
- AC-354.8 The rule `brief-front-matter` shall take a `made-from` value that is `CH-` followed by at least three
  digits, a format-2 member's change number (FR-359), as it takes a version `X.Y.Z`, and report nothing for it.
Errors: -
Edge cases: the optional keys `output` and `figures` are not required; a section may hold the one paragraph `Nothing yet.` → AC-354.6; a heading inside fenced code is not a heading → AC-354.6; findings are lint findings, printed by `prd lint` (FR-365) and by `prd brief check` (FR-358); a `made-from` value `CH-nnn` is checked by its form only, its member's format by scope and check → AC-354.8
Tests: T-354.1 [integration], T-354.2 [integration], T-354.3 [integration], T-354.4 [integration], T-354.5 [integration], T-354.6 [integration], T-354.7 [integration], T-354.8 [integration], T-354.9 [integration], T-354.10 [integration], T-354.11 [integration], T-354.12 [integration]  (test-cases/briefs.yaml)
Traces: cli:prd_brief; cli:prd_lint

### FR-355 Every claim carries its IDs, and every cited ID exists
Status: verified
Source: prd-toolkit/scripts/prdlint/brief.py:573 @51858afb
Acceptance (EARS):
- AC-355.1 If a paragraph, list item or table row of the sections `## What you'll see`,
  `## How the numbers are decided` or `## What it won't do`, outside a pack block, does not end with a marker, the rule
  `brief-claim-unmarked` shall report it at its first line with
  `a <paragraph|list item|table row> in '<heading>' has no ids marker`; a paragraph that is exactly `Nothing yet.`, or
  that holds only figure references (`{{F1}}`), is not reported.
- AC-355.2 The rule `brief-claim-unmarked` shall report nothing for the sections `## Why`,
  `## How you'll know it's right` and `## What happens next`, marked or not.
- AC-355.3 If a cited ID of the own PRD is not the ID of a block or an AC there, or a cited ID of a found member
  is not the ID of a block or an AC in that member's PRD folder, the rule `brief-id-unknown` shall report it at the
  marker's line with `<cited ID> is in no member PRD`; and if the ID is a block whose `Status:` is `removed`, or an AC
  marked `(removed in X.Y.Z)`, with `<cited ID> is removed`.
- AC-355.4 If a marker names a token that is not an ID of AC-355.3's forms, a prefix other than the own PRD's
  slug in an area brief, or, in a change-set brief, a prefix that names no member of the record, the rule `brief-id-unknown` shall report, at the marker's line,
  `'<token>' is not an ID`, `'<token>': an area brief cites its own PRD only` or
  `'<token>': <prd> is not a member of <scope>`.
- AC-355.5 If a cited ID's prefix names a member that is not found, the rule `brief-id-unknown` shall report
  nothing for that ID.
Errors: -
Edge cases: a prefix equal to the own PRD's slug cites the own PRD → AC-355.3; a marker inside fenced code is not a marker; which IDs a member that is not found would hold is reported by `check` alone (AC-358.3)
Tests: T-355.1 [integration], T-355.2 [integration], T-355.3 [integration], T-355.4 [integration], T-355.5 [integration], T-355.6 [integration], T-355.7 [integration]  (test-cases/briefs.yaml)
Traces: cli:prd_brief; cli:prd_lint

### FR-356 Figures carry their query and time, and questions their marker
Status: approved
Source: prd-toolkit/scripts/prdlint/brief.py:774 @10813fb1
Acceptance (EARS):
- AC-356.1 If a `figures` item lacks a `sql` or an `as-of` that is a string, or has an `as-of` that is not an ISO
  8601 date and time (`2026-12-05T15:20:00Z`), the rule `brief-figure` shall report, at the item's first line,
  `figure <id>: missing sql`, `figure <id>: missing as-of` or `figure <id>: as-of '<value>' is not an ISO 8601 date and time`,
  for an item whose `id` is `F` and a number; an item with any other `id` gets AC-354.5's `id must be F and a number` alone.
- AC-356.2 If the body outside the section `## Answers` holds a figure reference `{{F<n>}}` that names no
  `figures` item, the rule `brief-figure` shall report `{{F<n>}} names no figure` at that line.
- AC-356.3 If a level-3 heading in the section `## Questions for you` is not `### Q<n> <title>`, repeats an earlier
  question's `Q<n>`, or is not followed, as its next non-empty line, by one question marker, `<!-- q: open <IDs> -->`
  or `<!-- q: noticed evidence="<path>:<lines>" figures=<Fn>[,<Fn>] -->`, the rule `brief-question` shall report, at
  the heading, `question heading must be ### Q<n> <title>`, `question Q<n> repeats an earlier Q<n>` or
  `question Q<n> has no q marker`.
- AC-356.4 If an `open` marker names no ID, a `noticed` marker has neither `evidence` nor `figures`, an `evidence`
  is not `<path>:<line>` or `<path>:<first>-<last>`, or a `figures` names an ID no `figures` item has, the rule
  `brief-question` shall report, at the marker's line, `question Q<n>: an open marker cites no ID`,
  `question Q<n>: a noticed marker needs evidence or figures`,
  `question Q<n>: evidence '<value>' must be <path>:<line> or <path>:<first>-<last>` or
  `question Q<n>: figures=<Fn> names no figure`.
- AC-356.5 If a `figures` item whose `id` is `F` and a number lacks a `label` that is a non-empty string, the rule
  `brief-figure` shall report, at the item's first line, `figure <id>: missing label`, before that item's
  `missing sql` and `missing as-of` findings.
- AC-356.6 If an SVG in the body outside the section `## Answers` holds a figure reference `{{F<n>}}`, the rule
  `brief-figure` shall report `{{F<n>}} is inside an SVG; put it outside the SVG` at that line, in place of
  AC-356.2's finding for that reference.
Errors: -
Edge cases: `value` and `rows` are AC-354.5's; a `noticed` marker with `figures` alone and no `evidence` passes → AC-356.4; the evidence's file is not opened; an `open` marker's IDs are cited IDs, checked by `brief-id-unknown` → AC-355.3; a figure with no label is stopped by check and render's AC-362.2, so the footnote list of AC-362.6 always has a label → AC-356.5; a figure reference inside an SVG is a finding, never filled, since AC-362.6's footnote `<sup>` and a `rows` figure's `<table>` are HTML breakout elements that would end the SVG, so a pack draws the figure's value in the SVG itself and puts the reference outside it; that finding replaces `names no figure` for a reference inside an SVG → AC-356.6
Tests: T-356.1 [integration], T-356.2 [integration], T-356.3 [integration], T-356.4 [integration], T-356.5 [integration], T-356.6 [integration], T-356.7 [integration], T-356.8 [integration], T-356.9 [integration]  (test-cases/briefs.yaml)
Traces: cli:prd_brief; cli:prd_lint

### FR-357 Pack blocks are closed, flat, the area's own and self-contained
Status: verified
Source: prd-toolkit/scripts/prdlint/brief.py:222 @f5e2043e
Acceptance (EARS):
- AC-357.1 If a pack block opened by `<!-- pack: <pack> area=<area> -->` has no `<!-- /pack -->` after it, is
  opened inside another pack block, or a `<!-- /pack -->` closes no open block, the rule `brief-pack-block` shall
  report, at that line, `pack block is not closed`, `pack block opened inside the pack block at line <n>` or
  `<!-- /pack --> closes no pack block`.
- AC-357.2 If a pack block's `area=` names no member area of the brief, written `<area>` for an area of the
  own PRD or `<prd>:<area>` for one of another found member, or names a member area whose pack is not `<pack>`, the
  rule `brief-pack-block` shall report, at the opening line, `pack block names area '<area>', which is not a member area`
  or `pack block names pack '<pack>', but area '<area>' uses pack '<its pack>'`.
- AC-357.3 If the body holds an SVG that is not self-contained, the rule `brief-pack-block` shall report it at
  the line of its `<svg` with `svg is not self-contained: <reason>`, `<reason>` the first of `script element`,
  `foreignObject element`, `html element <name>` (`<name>` the breakout element's, in lower case),
  `event attribute <name>`, `animated reference <attributeName>`, `external reference <value>`, `import rule` and
  `image-set function` that it holds, in that order.
Errors: -
Edge cases: an `area=<prd>:<area>` whose member is not found gives no finding → AC-357.2; an SVG outside a pack block is checked too → AC-357.3; an `href="#a"` passes → AC-357.3; a tag or attribute name split by an HTML comment (`<scr<!-- -->ipt>`) is judged joined, as the page gets it → AC-357.3; a `>` inside a quoted attribute value does not end the tag → AC-357.3; a `<p>` or a `<meta http-equiv="refresh">` inside an SVG is refused, since the browser ends the SVG there and a refresh moves the reader to another page, which the page's Content-Security-Policy does not stop → AC-357.3; `<path` is an SVG element and passes → AC-357.3; `@&#105;mport` is refused as `import rule`, and a `&lt;p&gt;` between tags is text → AC-357.3
Tests: T-357.1 [integration], T-357.2 [integration], T-357.3 [integration], T-357.4 [integration], T-357.5 [integration], T-357.6 [integration], T-357.7 [integration], T-357.8 [integration], T-357.9 [integration], T-357.10 [integration]  (test-cases/briefs.yaml)
Traces: cli:prd_brief; cli:prd_lint

### FR-358 Check one brief and report what is stale, jargon or unchecked
Status: verified
Source: prd-toolkit/scripts/prd_brief.py:64 @51858afb
Acceptance (EARS):
- AC-358.1 When `prd brief check <brief>` runs, the brief command shall run the seven rules of FR-354 to
  FR-357 on that one file and print each finding on its own stdout line as `<brief>:<line>: <rule>: <message>`,
  `<brief>` as given, sorted by line and then rule, before any line of AC-358.2 to AC-358.4, and shall write no
  file.
- AC-358.2 When the front matter's `made-from` is as AC-354.3 requires and a cited ID's member PRD has a section 14 row whose version is above the member's `made-from`
  version and whose IDs cell names the cited ID or, for an AC, its block, or a member is missing from `made-from`, the
  brief command shall print one stdout line `stale: <cited IDs>`, each such cited ID once, as written in the brief, in
  the order of first citation, joined by `, `.
- AC-358.3 When a cited ID's prefix names a member that is not found, the brief command shall print one stdout
  line `unchecked: <cited ID> (member checkout not found)` for each such cited ID, once, in the order of first citation,
  after any `stale:` line.
- AC-358.4 When the prose holds a word of the `vocabulary` of a member area's pack, matched as a whole word and
  ignoring case, the brief command shall print one stdout line `jargon: <word> at <line>` per occurrence, the word as
  the vocabulary writes it, in line order, after any `unchecked:` line.
- AC-358.5 The brief command shall exit 1 when `check` printed a finding, and otherwise exit 0, whatever `stale:`,
  `unchecked:` or `jargon:` lines it printed.
- AC-358.6 Where a member PRD is a format-2 PRD, the brief command shall read, for AC-358.2, its section 14 rows'
  Version, Change no. and IDs cells from the columns its header row names; shall take as above a `made-from` value
  `CH-nnn` each row after the row whose Change no. cell is `CH-nnn`, or every row when no row's Change no. cell holds
  it; and shall take as above a `made-from` version `X.Y.Z` each row whose version is above it and each row whose
  Version cell is a level `(patch)`, `(minor)` or `(major)`, a change not landed.
Errors: -
Edge cases: a brief that passes with no report line prints nothing and exits 0 → AC-358.5; Review focus: a change-set brief citing `billing:FR-064` while billing's checkout is absent prints `unchecked: billing:FR-064 (member checkout not found)` and exits 0, and `prd lint` reports nothing for it → AC-358.3, AC-355.5; a stale brief is shared again only after `scope` and a revision (the skill's rule); a brief made while a member's change had not landed names its change number, and the row keeps that number when the change lands, so the brief stays current until a later change names a cited ID → AC-358.6
Tests: T-358.1 [integration], T-358.2 [integration], T-358.3 [integration], T-358.4 [integration], T-358.5 [integration], T-358.6 [integration], T-358.7 [integration], T-358.8 [integration], T-358.9 [integration]  (test-cases/briefs.yaml)
Traces: cli:prd_brief

### FR-359 Scope prints what a brief may say, from every member
Status: verified
Source: prd-toolkit/scripts/prd_brief.py:210 @347032ca
Acceptance (EARS):
- AC-359.1 When `prd brief scope <prd_dir> <scope>` runs, the brief command shall print on stdout one JSON object
  on one line, ending in a newline,
  `{"interface": 1, "kind": "brief-scope", "scope": <scope>, "brief": "briefs/<scope>.md", "exists": <bool>, "state": <state>, "made-from": {<prd>: <version>, …}, "members": [<member>, …]}`,
  `exists` true when the own PRD holds that brief file, `made-from` each found member's `version` in member order, and
  one `<member>` per member area in order,
  `{"prd": <slug>, "dir": <PRD folder, absolute and resolved>, "version": <version>, "area": <area>, "pack": {"name": <name>, "version": <version>, "source": <source>, "guide": <absolute path or null>, "render": <command or null>}, "blocks": [<block>, …], "glossary": [{"term": <term>, "meaning": <meaning>}, …], "questions": [<text>, …], "cited": <text>}`,
  and shall exit 0.
- AC-359.2 The brief command shall write each `<block>` of a member area as
  `{"id": <ID>, "title": <title>, "status": <Status value>, "text": <the block's lines from its heading to its last non-empty line, joined by \n>}`,
  in file order; `glossary` as the rows of section 3 of that member's `prd.md`, in order; `questions` as each item of
  its section 13 (a `- ` line and its continuation lines, the `- ` dropped, joined by single spaces) and then each
  section 12 row whose status is `open` or starts with `awaiting`, as `<A-id>: <assumption> (<status>)`; and `cited`
  as the lines of the part `## Cited` that `prd context <member PRD> --area <area>` prints, from the line after its
  heading to the line before the next `## ` line, or to the last line when no `## ` line follows, joined by `\n` with
  empty lines at both ends removed.
- AC-359.3 The brief command shall give `pack` the area's pack, its `guide` the absolute path of the file its
  manifest's `brief.guide` names and its `render` the manifest's `brief.render` text, `${PACK}` left as written, and
  `null` for each one the manifest does not give.
- AC-359.4 If `<prd_dir>` holds no `prd.md`, the area scope has no `features/<scope>.md`, a change-set scope has no
  `changes/<scope>.md`, or a member of a change-set scope is not found, the brief command shall print
  `prd_brief: scope: <prd_dir>: no prd.md`, `prd_brief: scope: no area '<scope>' in <slug>`,
  `prd_brief: scope: no change-set record changes/<scope>.md in <slug>` or
  `prd_brief: scope: member <prd> not found at <its PRD folder, absolute and resolved>` on stderr, print nothing on stdout, write no file and
  exit 2.
- AC-359.5 Where a found member's PRD is a format-2 PRD whose section 14 holds a row whose Version cell is a level
  `(patch)`, `(minor)` or `(major)`, the brief command shall give that member's `made-from` value as the Change no.
  cell of the last such row, the change number of a change not landed, in place of its `version`; the member's
  `<member>` objects keep `version` as AC-359.1 gives it.
Errors: -
Edge cases: scope reads the working tree, so a change under review is scoped from its branch or worktree; a pack with no `brief` key gives `guide` and `render` null, and the skill then writes from the PRD lines with the service guide → AC-359.3; with one member area per found member area of a change set, a member with two areas gives two `<member>` objects → AC-359.1; a removed block is listed with its status → AC-359.2; a format-2 member whose changes have all landed gives its version, and one whose change has not landed gives that change's number, so a brief written on a change's branch names the change it was made from → AC-359.5
Tests: T-359.1 [integration], T-359.2 [integration], T-359.3 [integration], T-359.4 [integration], T-359.5 [integration], T-359.6 [integration], T-359.7 [integration], T-359.8 [integration], T-359.9 [integration]  (test-cases/briefs.yaml)
Traces: cli:prd_brief; cli:prd_context

### FR-360 A brief's state is the least advanced of what it cites
Status: verified
Source: prd-toolkit/scripts/prd_brief.py:256 @51858afb
Acceptance (EARS):
- AC-360.1 When any member's `prd.md` has `status: Draft` or `status: In review`, or `prd gates list` of a found
  member's PRD folder lists the gate `approval:<branch>`, `<branch>` the branch `git branch --show-current` prints in
  that member's checkout, the brief command shall give `state` the value `proposed`.
- AC-360.2 When AC-360.1 does not hold and any cited block, other than a removed one, has the status
  `approved`, `built` or `verified`, the brief command shall give `state` the value `in-development`.
- AC-360.3 When neither AC-360.1 nor AC-360.2 holds, the brief command shall give `state` the value `live`.
- AC-360.4 The brief command shall take as the cited blocks the blocks of the cited IDs of the existing brief file
  (an AC counted as its block, a prefixed ID as its member's), or, when the brief file does not exist, every block of
  every member area.
Errors: -
Edge cases: a block `live (since X.Y.Z)` or `as-built` is live → AC-360.3; a brief that cites only live blocks of an area that also holds an approved one is `live` → AC-360.4; a removed cited block is `brief-id-unknown`'s → AC-355.3
Tests: T-360.1 [integration], T-360.2 [integration], T-360.3 [integration], T-360.4 [integration], T-360.5 [integration]  (test-cases/briefs.yaml)
Traces: cli:prd_brief; cli:prd_gates

### FR-361 Scope calls the pack's renderer and rewrites the brief's pack blocks
Status: verified
Source: prd-toolkit/scripts/prd_brief.py:298 @51858afb
Acceptance (EARS):
- AC-361.1 When a member area's pack gives `brief.render`, the brief command shall run it once for that area,
  from the member's repository root, as the words `shlex.split` gives for the text, each `${PACK}` in each word then
  replaced by the pack folder's absolute path, so a folder whose path holds a space stays one word, followed by `--prd <member PRD folder, relative to that root> --area <area>`, and, when
  the existing brief's front matter holds `figures`, `--figures <file>`, a file the brief command writes outside the PRD folder holding that list as JSON, each item a
  mapping of its keys and values as the front matter holds them.
- AC-361.2 When the renderer exits 0 with one JSON object on stdout, the brief command shall add to that area's
  `<member>` the key `renderer` holding the object's `blocks` and `figure_slots` lists; when it exits 1, the key
  `renderer` with `{"blocks": [], "figure_slots": []}`.
- AC-361.3 If the renderer exits other than 0 or 1, prints anything but one JSON object whose `blocks` and
  `figure_slots` are lists, or prints a block of kind `svg` whose SVG is not self-contained, the brief command shall
  print `prd_brief: scope: pack <pack> renderer failed for area <area>: <reason>` on stderr, `<reason>` `exit <code>`,
  `not a JSON object with blocks and figure_slots` or `svg block <n> is not self-contained: <reason>` (`<n>` from 1),
  print nothing on stdout, leave the brief file unchanged and exit 2.
- AC-361.4 When the brief file exists, the brief command shall rewrite in it only the front matter's `state` and
  `made-from` lines, to FR-359's values (`made-from` as one flow mapping, `{<prd>: <version>, …}`), appending a
  missing one before the closing `---`, and the lines between each pack block's opening and closing marker whose
  `pack` and `area` name a member area with a renderer, every other line unchanged.
- AC-361.5 The brief command shall write a pack block's lines as its renderer's blocks in order, separated by one
  empty line: an `svg` block as the line `**<title>**`, an empty line and the SVG; a `table` block as the line
  `**<title>**`, followed by ` *(sample)*` when the block has `placeholder: true`, an empty line and a Markdown table of
  its `columns` and `rows` (the line `| <column> | … |`, the line `|---|…|` with one `---` per column, and a line
  `| <cell> | … |` per row, each cell as `str()` writes it); and a `markdown` block as its `markdown` text. The first
  line after the opening marker is the first block's first line, and the last line before the closing marker is the
  last block's last line.
Errors: -
Edge cases: a renderer that exits 1 leaves its blocks empty and is not an error → AC-361.2; scope never inserts a pack block: the skill writes the empty pair of markers once → AC-361.4; figure values are Claude's, never the renderer's: the renderer writes `{{Fn}}` where a slot's value goes; the renderer makes no network call and reads only the PRD folder and the repository (the pack's contract, not checked)
Tests: T-361.1 [integration], T-361.2 [integration], T-361.3 [integration], T-361.4 [integration], T-361.5 [integration], T-361.6 [integration], T-361.7 [integration]  (test-cases/briefs.yaml)
Traces: cli:prd_brief

### FR-362 Render writes one self-contained page for the requester
Status: approved
Source: prd-toolkit/scripts/prd_brief.py:468 @10813fb1
Acceptance (EARS):
- AC-362.1 If `--out` names a path inside the brief's own PRD folder, the path resolved, the brief command shall
  print `refused: --out is inside the PRD folder` on stderr, write no file and exit 1.
- AC-362.2 If any of the seven rules reports a finding for the brief, the brief command shall print the findings as
  AC-358.1 does, write no file and exit 1.
- AC-362.3 When `prd brief render <brief> --out <path>` runs on a brief with no finding, the brief command shall
  write `<path>` as one UTF-8 HTML page that loads nothing: no `<script`, `<link`, `<iframe`, `<img`, `@import`, no
  `src=` attribute, no `href=` whose value does not start with `#`, and no `url(` whose argument does not start with
  `#` or `data:`, outside the SVGs the brief holds; print `wrote <path>` on stdout and exit 0.
- AC-362.4 The page shall hold the front matter's `title` as its `<title>` and as its one `<h1>`, then, before every
  other text of the body, one paragraph holding, by `state`, `This describes a change that is still being decided. Some figures come from real data, but nothing here exists yet; don't use it for decisions.`,
  `This is being built. Some figures come from real data, but it isn't finished; don't use it for decisions until it's live.`
  or `This describes what is live today. Figures are as of the dates shown.`
- AC-362.5 The page shall hold the seven sections of AC-354.6 as `<h2>` headings in order with their content as
  HTML, the pack blocks' content included, and shall hold no `<!--`, no text of the section `## Answers` and no
  heading `Answers`.
- AC-362.6 The page shall write each figure reference `{{F<n>}}` as the figure's `value`, or, for a `rows` figure,
  as a table of its `columns` and `data` rows, then, when it has `more`, the row `<more.rows> more` with `more.total`,
  and, when it has `total`, the row `Total` with it; each followed by a superscript footnote number, numbered from 1
  in the order of first reference; and shall end with a list whose item `<k>` reads
  `<label>: as of <as-of>` followed by `; <source>` when the figure has one.
- AC-362.7 The page shall hold in its `<head>`, before its first `<style>` element, the element
  `<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; img-src data:">`,
  so a browser loads nothing for it, from an SVG of the brief included.
Errors: -
Edge cases: Review focus: `render --out docs/prd/<slug>/x.html` is refused, exit 1 → AC-362.1; a placeholder table keeps its *sample* mark from the pack block (AC-361.5); an `--out` that exists outside the PRD folder is replaced; a figure's `sql` is not on the page; the page is offered as a private Artifact by the skill and never committed; an SVG whose tag is split by an HTML comment is refused as a finding, since the rules judge the text the page gets → AC-362.2, AC-357.3; a figure reference inside an SVG is a `brief-figure` finding, so render writes no page for it → AC-362.2, AC-356.6
Tests: T-362.1 [integration], T-362.2 [integration], T-362.3 [integration], T-362.4 [integration], T-362.5 [integration], T-362.6 [integration], T-362.7 [integration], T-362.8 [integration], T-362.9 [integration]  (test-cases/briefs.yaml)
Traces: cli:prd_brief

### FR-363 Collect matches each answer to its question or claim, and drops none
Status: verified
Source: prd-toolkit/scripts/prd_brief.py:536 @024db352
Acceptance (EARS):
- AC-363.1 When `prd brief collect <brief> --answers <file>` runs, the brief command shall print on stdout one
  JSON object on one line, ending in a newline,
  `{"interface": 1, "kind": "brief-worklist", "brief": <scope>, "items": [{"n": <n>, "who": <who>, "when": <when>, "via": <via>, "text": <text>, "anchor": <kind>, "question": <Q-id or null>, "ids": [<cited ID>, …]}, …]}`,
  one item per answer in the file's order, `n` from 1, `who`, `when`, `via` and `text` as the file holds them, write no
  file and exit 0.
- AC-363.2 When an answer's `anchor` is `{"question": "Q<n>"}` and the brief holds `### Q<n>`, the brief command
  shall write `anchor` as `question`, `question` as `Q<n>` and `ids` as the IDs of that question's `open` marker, `[]`
  for a `noticed` one.
- AC-363.3 When an answer's `anchor` is `{"quote": <text>}` and the text, its white space collapsed to single
  spaces, is inside the text of a paragraph, list item or table row of the sections of AC-354.6 as the page shows it
  (FR-362), white space collapsed the same way: markers and other HTML comments removed, Markdown formatting removed
  (the marks of emphasis, strong and inline code, a link's target, its text kept, and backslash escapes), each
  `{{F<n>}}` of a `value` figure written as that value with no footnote number, the reference of a `rows` figure
  written as nothing, and a table row's cells joined by one space, the brief command shall write, for the first such
  one in file order, `anchor`
  `claim` with `ids` its `ids` marker's IDs (`[]` without one) and `question` null; or, when it lies under a question
  heading of `## Questions for you`, `anchor` `question` as AC-363.2 says.
- AC-363.4 When an answer's `anchor` is null or absent, names a question the brief does not hold, or quotes text
  that no paragraph, list item or table row holds, the brief command shall write `anchor` `unanchored`, `question`
  null and `ids` `[]`, matching it to no nearby paragraph and dropping no answer.
- AC-363.5 If the answers file cannot be read, is not JSON, is not a list, or holds an item that is not a
  mapping whose `who`, `when`, `via` and `text` are strings, the brief command shall print
  `prd_brief: collect: <file>: <reason>` on stderr, `<reason>` `cannot read`, `not JSON`, `not a list` or
  `answer <n> needs who, when, via and text as strings`, print nothing on stdout and exit 2.
Errors: -
Edge cases: Review focus: after a revision, a comment whose quote is in no paragraph is `unanchored`, never matched to the nearest paragraph and never dropped → AC-363.4; the answers file lives outside the PRD folder; a quote in the section `## Answers` matches nothing → AC-363.3; a quote holding the brief's source marks (a backtick, `**`, `{{F1}}`) is not page text and matches only where the page shows those characters → AC-363.3; a quote of a `rows` figure's table matches nothing → AC-363.4
Tests: T-363.1 [integration], T-363.2 [integration], T-363.3 [integration], T-363.4 [integration], T-363.5 [integration], T-363.6 [integration]  (test-cases/briefs.yaml)
Traces: cli:prd_brief

### FR-364 Collect appends the approved answers to the Answers log
Status: verified
Source: prd-toolkit/scripts/prd_brief.py:611 @51858afb
Acceptance (EARS):
- AC-364.1 When `prd brief collect <brief> --append <worklist>` runs with a worklist whose `brief` is the brief's
  scope and each of whose items holds AC-363.1's keys and an `outcome` string, the brief command shall append
  to the brief's section `## Answers` one line per item, in order,
  `- <where>, <who>, <when> (<via>): <text as JSON> → <outcome>`, `<where>` the item's `question` for `anchor`
  `question`, `claim` and the `ids` in parentheses joined by `, ` for `claim` (`claim` alone when `ids` is empty), and
  `unanchored` for `unanchored`; print `appended <k> answers to <brief>` on stdout and exit 0.
- AC-364.2 When the brief has no `## Answers` section, the brief command shall add, at the end of the file, an
  empty line, the line `## Answers`, an empty line and then the lines of AC-364.1; when it has one, it shall
  insert them after that section's last non-empty line, every other line unchanged.
- AC-364.3 If the worklist cannot be read, is not one JSON object with an `items` list, names another scope, or
  holds an item with no `outcome` string, the brief command shall print `prd_brief: collect: <worklist>: <reason>` on
  stderr, `<reason>` `cannot read`, `not a worklist`, `the worklist is for <brief>, not <scope>` or
  `item <n> has no outcome`, leave the brief unchanged and exit 2.
- AC-364.4 If both `--answers` and `--append` are given, or neither, the brief command shall print
  `prd_brief: collect needs exactly one of --answers or --append` on stderr, write no file and exit 2.
Errors: -
Edge cases: `<text as JSON>` is `json.dumps` with non-ASCII text written as itself, so the requester's words stay verbatim and a quote or line break in them stays on one line → AC-364.1; Review focus: a brief with figures and no Answers section gains one on its first append → AC-364.2; the owner approves each outcome before the append (the skill's rule)
Tests: T-364.1 [integration], T-364.2 [integration], T-364.3 [integration], T-364.4 [integration]  (test-cases/briefs.yaml)
Traces: cli:prd_brief
