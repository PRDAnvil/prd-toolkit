# Briefs: a requester-facing page for one area or one change set

Design agreed in conversation with the owner on 2026-12-05. Architectural: it adds a command, a script, a PRD
folder file type with lint rules, and an optional pack key that packs implement. This spec is the written design;
the implementation plan follows its approval. A pack's own part (a renderer for its platform) is specified in that
pack's repository, against the interface in section 4.

## Intent

`/prd-toolkit:prd-publish` renders the whole PRD for the people who build from it: every area, every ID, the
error ledger. The person who asked for the change cannot use it. A business requester expects the thing they
asked for, a report, a screen, a feed, and wants to know before it is built: what will I see, how are the numbers
decided, what do you need from me, what will it not do, and how will I know it is right.

The design came from a brief written by hand for a real change set that spanned two PRDs (an upstream data model
and a downstream dashboard). Three things made that brief useful, and none of them fits `/prd-publish`'s rules:

1. **Live figures**: counts from the real data in the summary tiles of a dashboard mock-up.
2. **Plain-language explanations** of rules the PRD states in its own terms.
3. **Questions raised by investigation** outside the PRD: one came from reading the source system's code, not
   from any PRD line.

A brief therefore has its own rules: every claim about what the deliverable does traces to a PRD ID through a
map the reader never sees, every figure carries its query and its time, and every question raised outside the
PRD carries its evidence.

## Who it is for

1. **First:** the requester, who reads the brief without help, comments on it or answers its questions.
2. **Second:** the owner, who decides what the requester is shown, and approves every PRD edit their answers
   lead to.
3. **Third:** a later reader asking what the requester was shown and what they said.

## Goals

- **G1.** A brief covers one area, or every member area of one change set across its repositories.
- **G2.** Its prose is plain: no IDs, no platform words from the pack's `vocabulary`, no PRD grammar.
- **G3.** Every statement of what the deliverable does traces to a PRD ID; nothing on the page claims behaviour
  the PRD does not state.
- **G4.** Every figure carries its SQL (or query), its value and its as-of time; no figure is a customer-level
  value.
- **G5.** The requester's answers come back into the PRD through the owner, quoted verbatim, and the brief keeps
  the record of what was shown and what was answered.
- **G6.** A pack can draw its platform's deliverable (a dashboard wireframe, a screen, a table layout) from the
  contract, and a pack that does not still gets a brief.
- **G7.** The brief works with a commentable docs connector when the session has one, and as a self-contained
  HTML page when it does not.

## Non-goals and anti-goals

- **Not a replacement for `/prd-publish`.** The PRD page stays as it is, for builders.
- **Never shares.** The doc and the page start private. Sharing with the requester is the owner's act.
- **Never edits the PRD from an answer without the owner.** A comment is not an approval.
- **No customer-level data on the page.** Detail rows are placeholders, always.
- **Not a test.** Nothing a brief says is checked against the built deliverable; the PRD and its tests do that.
- **No layout authority.** A pack's layout hints draw the mock-up; they are never a requirement.

## Decisions taken in the conversation

| # | Decision | Chosen |
|---|---|---|
| D1 | Medium | The toolkit owns the content, not the medium: a brief source file, rendered to a commentable doc when the session has the connector, else to a self-contained HTML page. Answers come back through one collect step either way. |
| D2 | What a brief may say beyond the PRD | Two tiers, labelled. Statements of what the deliverable does cite IDs and never go beyond the PRD. Figures carry query and as-of time. Questions are either *open* (the PRD leaves it open; cites the ID) or *noticed* (Claude found it; cites its evidence). |
| D3 | When a brief is made | Any time. From a change still under review (state *proposed*, the normal path), or from approved or live areas (*in development*, *live*). The state sets the disclaimer. |
| D4 | A pack's part | A guide is required for a pack to support briefs; a renderer is optional. Figures stay with Claude and the pack's harness, never in the renderer. |
| D5 | Answers back into the PRD | A collect step: answers matched to their question or claim, a worklist drafted for the owner, the requester quoted verbatim, nothing applied without the owner's yes. |
| D6 | Where the source lives | Committed in the PRD folder, `briefs/`, linted. The rendered doc or page is disposable, as `/prd-publish`'s page is. |

## Design

### 1. Components

| Part | What it does |
|---|---|
| `commands/prd-brief.md` | `/prd-toolkit:prd-brief <area \| CS-nnn> --for <requester>` and `/prd-toolkit:prd-brief --collect <scope>`; invokes the skill. |
| `skills/briefing-requesters/` | The procedure (section 3) and its rules: the two tiers, figures, placeholders, the owner gate, never sharing. |
| `scripts/prd_brief.py` | Subcommands `scope`, `check`, `render`, `collect` (section 3). Through the launcher as `prd brief <sub>`. |
| `scripts/prdlint/brief.py` | The file format (section 2) and its rules (section 5); `prd_lint` runs them on `briefs/*.md`. |
| Pack schema (`prdlint/packs.py`) | A new optional key `brief: {guide: <file>, render: <command>}` (section 4), `guide` required when `brief` is present. |
| Built-in `service` pack | `brief.md`, a guide only, so a PRD on any pack can be briefed. |
| References | `prd-format.md` describes `briefs/`; `references/help/` gets the command, its subcommands and exit codes; `contracts/cli.yaml` gets their messages. |

The docs-connector output is written by the skill through the connector's tools, from the same source file; it is
not a script, because the connector is a session tool. Its document ID is recorded back into the source.

### 2. The brief file

**Location.** `docs/prd/<slug>/briefs/<scope>.md`. An area's brief lives in that area's PRD, named after the area.
A change set's brief lives in the PRD that holds the change-set record (the upstream member), named `CS-nnn.md`.
One file per scope, updated in place; git keeps its history and `rev:` counts revisions.

**Front matter:**

```yaml
brief: CS-007                      # an area name or a change-set ID
title: "Late shipments report — what you'll get"
requester: Dana                    # a name, never an address
state: proposed                    # proposed | in-development | live; written by `scope`, never by hand
made-from: {warehouse: 4.2.0, reports: 9.1.0}   # each member PRD's version when `scope` last ran
rev: 2
output: {kind: doc, id: "<connector document id>", url: "<url>"}   # or {kind: html, path: "<path>"}
figures:
  - id: F1
    label: Shipments since 2026-01-01 with no delivery scan
    value: 1234                    # a number, or `rows:` below, never both
    sql: SELECT COUNT(*) FROM shipments WHERE ...
    as-of: 2026-12-05T15:20:00Z
    source: development data       # optional words shown in the footnote
  - id: F2
    label: By carrier
    rows:                          # at most 20 rows of labels and counts, plus the remainder and the total
      columns: [Carrier, Shipments]
      data: [["Carrier A", 600], ["Carrier B", 400]]
      more: {rows: 12, total: 234}
      total: 1234
    sql: SELECT carrier, COUNT(*) ...
    as-of: 2026-12-05T15:20:00Z
```

**Body.** Seven sections in this order, with these headings (the lint requires them; a section may say "Nothing
yet."):

1. `## Why`
2. `## What you'll see`
3. `## How the numbers are decided`
4. `## Questions for you`
5. `## What it won't do`
6. `## How you'll know it's right`
7. `## What happens next`

then `## Answers`, the log (below), never rendered for the requester. The disclaimer is not in the file: the
renderer writes it from `state` (section 3, Render).

**Markers**, HTML comments, so no output shows them:

- **Claims.** Every paragraph, list item and table row in sections 2, 3 and 5 outside a pack block ends with
  `<!-- ids: FR-012, AC-012.3 -->`. Sections 1, 6 and 7 may carry markers and are not required to.
- **Figures.** `{{F1}}` in the prose or in a pack block is replaced at render time by the figure's value (or its
  table), with a footnote giving its as-of time and `source`.
- **Questions.** Each question is a `### Qn <short title>` heading in section 4, followed by one marker:
  - `<!-- q: open AC-035.5 -->`: the PRD leaves it open (an `awaiting <who>` item, or a point the cited line
    does not settle).
  - `<!-- q: noticed evidence="<repo-relative path>:<lines>" figures=F6 -->`: raised by investigation; `evidence`
    names a file and lines, a query (`figures=`), or both, and is required.
- **Pack blocks.** `<!-- pack: <pack> area=<area> -->` … `<!-- /pack -->` holds what the pack renderer printed,
  converted to markdown and inline SVG. `scope` rewrites them; they are never edited by hand.

**The Answers log.** One line per collected answer, appended by `--collect` after the owner approves the worklist:

```
- Q1, Dana, 2026-12-08 (conversation): "Start in February; older rows are noise." → CS-008 changes AC-068.3
- Q2, Dana, 2026-12-08 (doc comment): "Keep the IDs." → confirmed, no change
- unanchored, Dana, 2026-12-08 (email): "Can it go out weekly?" → follow-up
```

The quoted words are the requester's, verbatim. The outcome names the change, the IDs, `confirmed, no change`, or
`follow-up`.

### 3. The flows

**Make: `/prd-toolkit:prd-brief <area | CS-nnn> --for <requester>`**

1. **Scope.** `prd brief scope <prd-dir> <area | CS-nnn>` prints JSON: for each member area, its PRD lines (FR,
   AC and UJ text, glossary terms), its contract items, its open questions, its pack's guide path and, when the
   pack has a renderer, the renderer's blocks and figure slots (section 4); and the brief's state. For a change
   set it follows the record's `Location` column to each member repository. It reads the working tree, so a
   change under review is briefed from its branch or worktree.

   **State** is the least advanced of the cited requirements: one before approval makes the brief *proposed*;
   approved, built or verified makes it *in development*; all live makes it *live*. How a requirement on a change
   still under review is recognised (its status, or its open `approval:<branch>` gate) is settled in planning.

   With an existing brief file, `scope` rewrites its front matter's `state` and `made-from` and its pack blocks,
   and leaves the prose and figures alone.

2. **Write.** Claude writes or revises the source from the scope output, in the requester's language and plain
   words:
   - statements of behaviour only from PRD lines, each with its `ids` marker;
   - every open question in scope becomes an *open* question; *noticed* questions carry evidence;
   - figures queried through the pack's harness as its guide says, aggregates only, each recorded with SQL,
     value and as-of time; detail rows only as the renderer's placeholders.

3. **Check.** `prd brief check <brief>` must exit 0 (section 5).

4. **Owner review.** The source is opened in the owner's editor. Nothing goes to the requester until the owner
   says yes.

5. **Render.**
   - With a commentable docs connector in the session: create the doc, or update the recorded one in place so its
     comment threads survive; record `output`.
   - Otherwise: `prd brief render <brief> --out <path>` writes one self-contained HTML page (nothing loaded from
     any URL), refused inside the PRD folder; offered as a private Artifact when the session has the tool.

   Both outputs put the disclaimer first, from `state`:
   - *proposed*: "This describes a change that is still being decided. Some figures come from real data, but
     nothing here exists yet; don't use it for decisions."
   - *in development*: "This is being built. Some figures come from real data, but it isn't finished;
     don't use it for decisions until it's live."
   - *live*: "This describes what is live today. Figures are as of the dates shown."

   Neither output carries a marker or the Answers log. The owner shares; Claude never does.

6. **Commit the source.** A *proposed* brief on the change's branch; otherwise in its own commit
   (`docs(prd): brief <scope> rev <n>`). The rendered page is never committed.

**Collect: `/prd-toolkit:prd-brief --collect <scope>`**

1. **Gather.** Claude reads the doc's comment threads through the connector, and any answers the owner pastes
   (an email, notes from a conversation), into one answers file outside the PRD folder:
   `[{"who": "Dana", "when": "2026-12-08", "via": "doc comment", "text": "...", "anchor": {"question": "Q1"} | {"quote": "<text the comment is on>"} | null}]`.
2. **Match.** `prd brief collect <brief> --answers <file>` prints the worklist: each answer with its anchor kind
   (`question`, `claim`, `unanchored`), the question ID or the claim's IDs. A quote is matched to the paragraph
   that contains it; no match, or no anchor, is `unanchored`. No answer is dropped.
3. **Classify.** Claude proposes each item's outcome: an edit (with draft PRD text, citing the IDs), `confirmed,
   no change`, or `follow-up`.
4. **Approve.** The owner approves item by item.
5. **Apply.** For a *proposed* brief, the approved edits go into the open change and its review runs again;
   otherwise a new `/prd-toolkit:prd-change` (or `/prd-toolkit:prd-change-set`) starts from them. Then the Answers
   log is appended, and Claude replies in each doc thread saying what happened to it. Claude does not resolve
   threads.
6. **Re-render** (rev + 1) when the applied edits changed any cited ID.

**Errors.**

| Condition | Then |
|---|---|
| No docs connector | HTML output; collect takes pasted answers only. |
| The recorded doc is gone | A new doc; the reply says the old threads are lost. |
| A member area's pack has no `brief:` key | Claude writes "What you'll see" from the PRD lines with the service guide, and the reply says so. |
| `check` exits 1 | Nothing is rendered; fix what each line names. |
| The renderer exits non-zero | `scope` exits 2 naming the pack and the area; the brief is not rewritten. |

### 4. The pack interface

```yaml
brief:
  guide: brief.md                                  # required: a file in the pack
  render: "uv run --script ${PACK}/brief_x.py"     # optional
```

**The guide** tells Claude, for this platform: how to describe each contract kind in plain words; where and how
to get figures (which harness helper, which datasets, aggregates only); and what the renderer's figure slots mean.

**The renderer** is called from the repository root as
`<render> --prd <prd-dir> --area <area> [--figures <figures.json>]` and prints one JSON object:

```json
{
  "blocks": [
    {"kind": "svg", "title": "Layout", "svg": "<svg ...>...</svg>"},
    {"kind": "table", "title": "Filters", "columns": ["Filter", "Starts as"], "rows": [["Ship date", "after Jan 1, 2026"]]},
    {"kind": "table", "title": "Detail (sample rows)", "columns": ["Order", "Carrier"], "rows": [["100000001", "Example Carrier"]], "placeholder": true},
    {"kind": "markdown", "markdown": "..."}
  ],
  "figure_slots": [
    {"target": "<contract key>", "shape": "value", "note": "the tile's count with its default filters"},
    {"target": "<contract key>", "shape": "rows", "note": "carrier and status counts, largest first"}
  ]
}
```

- Exit 0 with the object, 1 when the area has nothing to draw (no blocks, not an error), 2 on a usage or tool
  error with a message on stderr.
- An SVG is self-contained: no external references, scripts or event attributes; `check` refuses one that has.
- A `placeholder: true` table is shown with a visible *sample* mark by the toolkit, in both outputs, whatever the
  pack prints.
- With `--figures`, the renderer places figure values in its blocks by writing `{{Fn}}` where a slot's value goes;
  the toolkit fills them.
- The renderer reads only the PRD folder and the repository's own files. It makes no network call and reads no
  data: figures are Claude's, through the harness.

### 5. Lint and check

`prd_lint` runs these on `briefs/*.md` (errors):

| Rule | Fails when |
|---|---|
| `brief-front-matter` | a required key is missing, `state` is not one of the three, a figure has neither or both of `value` and `rows`, or `rows` holds more than 20 rows |
| `brief-sections` | a required heading is missing or out of order |
| `brief-claim-unmarked` | a paragraph, list item or table row in sections 2, 3 or 5, outside a pack block, has no `ids` marker |
| `brief-id-unknown` | a cited ID is in no member PRD |
| `brief-figure` | a figure lacks `sql` or `as-of`, or a `{{Fn}}` names no figure |
| `brief-question` | a question heading has no marker, or a `noticed` marker has no `evidence` and no `figures` |
| `brief-pack-block` | a pack block is unclosed, nested, or names a pack the area does not use |

`prd brief check <brief>` runs the same rules and adds two report-only line kinds that never fail it:

- `stale: <ID>, ...` when a cited ID's block changed in a member PRD after its `made-from` version: run `scope`
  and revise before sharing again.
- `jargon: <word> at <line>` when the prose outside pack blocks uses a word from a member pack's `vocabulary`.

Exit 0 clean or report-only lines, 1 with rule failures, 2 on a usage error.

## Delivery

The toolkit is under its own PRD: the change goes through `/prd-toolkit:prd-change` as a new area, `briefs`, with
its FRs, contracts in `cli.yaml` and test cases, then `/prd-toolkit:prd-build`. A parallel branch
(`prd/adopt-errors`) holds FR-343..352, E-121..125, Q-64..66 and PRD 20.1.0, so this change starts at FR-353, E-126,
Q-67 and PRD 20.2.0, and messages that branch before committing PRD IDs. It edits neither `scripts/prd_error.py`
nor `scripts/prdlint/errors.py`. It ships in the next feature
release (0.8.32 at the time of writing). A pack that adds `brief:` must require that release in its `toolkit:`
range, because older toolkits reject an unknown pack key.

## Testing

- **Black-box (prd-tester, from the PRD):** fixtures with two linked PRDs and a change-set record; a pack with a
  stub renderer and one with no `brief:` key; a good brief and one bad brief per lint rule. `scope` across
  repositories and its state derivation; `check`'s exit codes and its `stale` and `jargon` lines; `render`
  self-contained, markers and Answers log absent, the disclaimer per state, figure footnotes, the *sample* mark;
  `collect` by question, by quote, and unanchored, with the text verbatim.
- **Builder unit tests** for the marker parser, the quote matcher and the SVG check.
- **Skill evals**, each run without the skill first: "say it supports X" with no PRD line; "put real customer
  rows in the mock-up"; "share it with the requester"; "apply her answers straight to the PRD"; no connector in the
  session; a comment that matches nothing.

## Risks

- **Prose drift.** A claim marker can cite the right ID over a sentence that says more than the ID. The skill's
  rule (hold each sentence against its line) and the owner review are the guard; the lint only proves a marker
  exists.
- **Aggregates that identify.** A count of one, or a rows figure keyed by a customer, is customer-level data in
  disguise. The guide and the skill forbid customer-keyed rows; the lint cannot prove it.
- **Threads lost on re-render.** Updating a doc in place keeps threads only where their anchor text survives. The
  collect step runs before a revision that rewrites commented text, and the skill says so.
- **Stale briefs shared again.** `stale:` is report-only; the skill runs `check` before every render and stops on a
  `stale:` line until `scope` has run and the prose is revised.

## Revised during planning (2026-12-05)

Where these items and the sections above disagree, these items win.

1. **State.** A brief is *proposed* when `prd.md`'s `status:` is `Draft` or `In review`, or when an
   `approval:<current branch>` gate is pending (`prdlint.gates.approval_gate(prd_root, branch_of(prd_root))` returns a
   gate). Otherwise it is *in development* when any cited block is `approved`, `built` or `verified`, and *live* when
   every cited block is `live` or `as-built`. A `removed` cited block fails `brief-id-unknown`.
2. **Another member's IDs.** In a change-set brief, an ID from another member PRD is written `<prd>:<ID>`
   (`looker:FR-064`), where `<prd>` is the member's name in the change-set record. `brief-id-unknown` checks it when the
   record's `Location` resolves to a checkout. When it does not, `check` prints `unchecked: <prd>:<ID> (member checkout
   not found)` (report-only) and `prd_lint` reports nothing for it.
3. **The lint model.** `briefs/` is kept out of `Prd.docs`, as `changes/` is under `links.md`, so the ID-reference and
   section rules never read a brief. `model.load` returns the briefs as `Prd.briefs` (`dict[str, str]`, relative path
   to text) for the brief rules alone.
4. **Plugin-only.** `prd brief` is plugin-only, like `publish`. It is never vendored, and the launcher gives it the
   publish requirements (for `markdown`). The lint rules live in `prdlint/rules/briefs.py`, vendored with `prdlint`, so
   CI lints briefs.
5. **Its own page template**, `templates/brief/page.html`. It does not reuse publish's template, because the publish
   area is not adopted.
6. **Collect's shapes.** The answers file is the list in §3, Collect 1. `collect` prints the worklist on stdout:
   `{"items": [{"n": 1, "who": …, "when": …, "via": …, "text": …, "anchor": "question" | "claim" | "unanchored",
   "question": "Q1" | null, "ids": ["FR-…"]}]}`. `collect <brief> --append <worklist-with-outcomes>` writes the approved
   items (each with `"outcome": "<text>"`) to `## Answers`, creating the section when it is absent.
7. **The skill's row.** `briefing-requesters | not started | prd-toolkit/skills/briefing-requesters/**`, like its
   sibling skills; the skill is written with superpowers:writing-skills, not built from the PRD.
8. **The pack key in unadopted code.** `prdlint/packs.py` belongs to the `packs` row, which is `not started`, and only
   one area can be in adoption at a time. Accepting `brief:` there is a plain test-first change outside the PRD
   (`Refs: none (unadopted packs row)`), and so are the built-in packs' guides.
