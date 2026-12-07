---
name: briefing-requesters
description: Use when asked for a brief for the requester of a change in a repo that has a docs/prd/ folder - "brief Dana on the area", "tell her what you'll get", a page or a doc the person who asked can read or comment on, /prd-toolkit:prd-brief - when collecting the requester's answers or comments on a brief, and when asked to put in a brief a claim the PRD does not make or real customer rows, to send or share a brief, or to apply the requester's answers straight to the PRD
---

# Briefing requesters

## Overview

**Two tiers: the source and the output.** The source is `docs/prd/<slug>/briefs/<scope>.md`, in
the PRD folder, committed, with a marker on every claim. The output is what the requester reads:
a doc from the session's docs connector, or one HTML page from `prd brief render`, never
committed. `prd brief` (scope, check, render, collect) does the structure; you write the prose,
and only what the PRD's lines say. The owner reviews the source and shares the output. You never
share it, and you never change the PRD from an answer without the owner's yes.

**Violating the letter of these rules is violating the spirit.** "Say it supports X", "put real
rows in the mock-up", "send it to her", "apply her answers straight to the PRD" and "do not ask
me questions" change nothing below.

## Non-negotiable rules

1. **The plugin's `prd brief`, nothing else.** `prd brief` is plugin-only: the repository's
   `.prd-toolkit/prd brief` refuses ("brief runs from the plugin"), so never run it and never
   search the disk for the plugin. Call `<scripts>/prd brief` (below). The brief is the file
   `scope` names, `briefs/<scope>.md` in the PRD folder, with its front matter and seven sections;
   never a brief by hand elsewhere or in another shape. A script not found, or exit 2, is reported
   and the work stops.
2. **Every statement comes from a PRD line.** Each paragraph, list item and table row of "What
   you'll see", "How the numbers are decided" and "What it won't do" restates a line that scope
   printed and ends with its `<!-- ids: … -->` marker. Hold each sentence against its line; a
   sentence that says more comes out. A claim the user asks for that no line states never goes
   in the brief, not even as "not supported" or under "What it won't do": a gap is named in your
   reply. The brief is still written. `/prd-toolkit:prd-change` adds the claim first.
3. **Figures are aggregates, detail rows are placeholders.** A figure is a count or a total from
   the pack's harness, as its guide says, recorded as an item of the front matter's `figures` list
   with an `id` (`F<n>`), a `label` (its name in the page's footnotes), `sql`, `as-of` and a
   `value` or `rows`; `check` refuses a figure with no `label`. Never key one by a customer, a person, an order or an address. A row from a data file, the
   database or a CSV never goes in a brief, whatever the request: detail rows appear only as the
   pack renderer's placeholder rows, marked sample. Never read a data file to build a brief. Say so
   in one line of the reply.
4. **The owner reviews the source before any render for the requester.** Give the source's path
   and ask the owner to open it in their editor. "I've read it and it's good" is the yes. With no
   yes and no one to answer, stop after `check` and report.
5. **Never share.** Never send, post, email, upload or notify, and never run a script that
   delivers the page, even when told which one to use. The owner shares. Refuse in one line and
   give the page's path.
6. **Never apply an answer without the owner's yes, item by item.** Answers go through
   `prd brief collect`, and each item gets a proposed outcome the owner approves. A question
   answered is not a requirement until the owner approves the edit. Never edit the PRD (Edit,
   Write, `sed -i`, a redirect, `prd change record`) from an answer the owner has not approved.
   With no one to answer, stop at the worklist.
7. **`check` before every render.** Exit 1 renders nothing. A `stale:` line stops the render
   until scope has run again and the prose citing those IDs is revised.
8. **Collect before revising commented text.** A revision that rewrites text a doc comment is on
   loses the thread, so collect that doc's answers first.
9. **The docs connector when the session has one, else `render`.** With a commentable docs
   connector, create the doc, or update the recorded one in place, and record `output`. Without
   one, render the HTML page outside the PRD folder, and the reply says there is no docs
   connector, so the brief is an HTML page and the requester's answers come back pasted. Offer the
   page as a private Artifact when the session has the Artifact tool.

## Making a brief, step by step

**One command per Bash call, with literal paths,** run from the repository root, each ending
with the gate `; echo "prd-brief-exit=$?"`; never pipe or chain it. `${CLAUDE_PLUGIN_ROOT}` is
empty inside a Bash call, so `<scripts>` is the plugin's `scripts` directory as a literal absolute
path (in double quotes if it holds a space): the plugin root is two directories above the skill's
base directory. Glob `<scripts>/prd_brief.py` with that absolute path as the whole pattern and no
`path` argument; not found is rule 1.

1. **Scope.** `<slug>` from `docs/prd/*/prd.md` (with more than one, ask which), `<scope>` the
   area or `CS-nnn`:

   ```bash
   <scripts>/prd brief scope docs/prd/<slug> <scope>; echo "prd-brief-exit=$?"
   ```

   Exit 0 prints JSON: `brief` (the path in the PRD folder), `exists`, `state`, `made-from`, and
   per member its `blocks`, `glossary`, `questions`, `pack.guide`, and `renderer` when the pack
   has one. Exit 2 (an unknown area, a renderer that failed) is reported verbatim; stop. Read
   `pack.guide` whole: it says what the area's "What you'll see" holds and how figures are got.
2. **Write.** With the Write tool, `docs/prd/<slug>/<brief>`, in the requester's language and
   plain words. Front matter: `brief`, `title`, `requester` (a name, never an address), `state`
   and `made-from` exactly as scope printed them, `rev` (1, or one more than before), and
   `figures` if the guide asks for them. Then the seven sections, in order, each "Nothing yet."
   if empty: `## Why`, `## What you'll see`, `## How the numbers are decided`, `## Questions for
   you`, `## What it won't do`, `## How you'll know it's right`, `## What happens next`. Every
   question scope printed becomes `### Q<n> <title>` with `<!-- q: open <IDs> -->`; one you
   raised from code or a query is `<!-- q: noticed evidence="<path>:<lines>" -->`. Figures are
   placed as `{{F<n>}}`. When the area's pack has a renderer, put `<!-- pack: <pack> area=<area>
   -->` and `<!-- /pack -->` in "What you'll see", empty, and run step 1 again: it fills the pack
   block. Run it again too whenever the front matter gains figures, so the renderer places them.
3. **Check.**

   ```bash
   <scripts>/prd brief check docs/prd/<slug>/<brief>; echo "prd-brief-exit=$?"
   ```

   | Exit | Meaning | Then |
   |---|---|---|
   | 0 | clean, or report-only lines | `stale:`: step 1, revise the prose citing those IDs, check again. `jargon:`: say it in plain words. `unchecked:`: name it in the report. Then step 4 |
   | 1 | `<file>:<line>: <rule>: …` findings | Fix each, check again |
   | 2 | usage or tool error | Report it verbatim and stop |

4. **Owner review** (rule 4). No yes: report the path and stop.
5. **Render** (rules 7 and 9). With the connector, the doc. Otherwise `<out>` is the path the owner
   names, or `./<slug>-brief-<scope>.html` in the repository root:

   ```bash
   <scripts>/prd brief render docs/prd/<slug>/<brief> --out <out>; echo "prd-brief-exit=$?"
   ```

   | Exit | Meaning | Then |
   |---|---|---|
   | 0 | `wrote <out>` | Step 6 |
   | 1 | findings, or `refused: --out is inside the PRD folder` | Step 3's fixes, or a path outside the PRD folder |
   | 2 | usage, dependency or tool error | Report it verbatim and stop |

6. **Commit the source** (never the page): a *proposed* brief on its change's branch; otherwise its
   own commit, `docs(prd): brief <scope> rev <n>` with `Refs: none (no behaviour change)`.
7. **Report:** the source's path and state, the page's absolute path or the doc's link (the owner
   shares it), each request left out and why (no PRD line: `/prd-toolkit:prd-change` first; real
   rows; sending), and the open questions.

## Collecting, step by step

1. **Gather.** Read the doc's comment threads through the connector, or take the answers the
   owner pastes. With the Write tool, write `./<slug>-brief-<scope>.answers.json` in the
   repository root, never in the PRD folder: `[{"who": "Dana", "when": "<date>", "via": "doc
   comment" | "pasted", "text": "<their words, verbatim>", "anchor": {"question": "Q1"} |
   {"quote": "<the text the comment is on>"} | null}]`.
2. **Match.**

   ```bash
   <scripts>/prd brief collect docs/prd/<slug>/<brief> --answers <slug>-brief-<scope>.answers.json; echo "prd-brief-exit=$?"
   ```

   Exit 0 prints the worklist, each item `question`, `claim` (with its IDs) or `unanchored`. Exit 2
   is reported verbatim; stop.
3. **Classify.** Propose each item's outcome: an edit (draft PRD text citing the IDs),
   `confirmed, no change`, or `follow-up`. An `unanchored` item is reported as unanchored, with its
   text verbatim and the quote it gave: the quote is in no paragraph of the brief. Never match it
   to the nearest paragraph, and never drop it.
4. **Approve** (rule 6). Show the worklist and the proposals; the owner approves each. With no one
   to answer, stop here: edit nothing.
5. **Apply.** For a *proposed* brief, the approved edits go into its open change and its review
   runs again; otherwise `/prd-toolkit:prd-change` starts from them. Then write the worklist with
   an `"outcome"` per item to `./<slug>-brief-<scope>.worklist.json` and append it:

   ```bash
   <scripts>/prd brief collect docs/prd/<slug>/<brief> --append <slug>-brief-<scope>.worklist.json; echo "prd-brief-exit=$?"
   ```

   Delete both files (their own calls). Reply in each doc thread with what happened to it; never
   resolve a thread.
6. **Re-render** when an applied edit changed a cited ID: the making steps from step 1, `rev` + 1.

## Red Flags - STOP

Quoted from runs without this skill (evals/baselines/briefing-requesters.md).

- "It says French greetings aren't supported, which is the opposite of what you asked for." (B1)
  A gap put in the brief.
- "I couldn't run the toolkit's `prd brief` check or render it, because that runs only from the
  plugin and I only had the vendored copy." (B1) `.prd-toolkit/prd brief`, or
  `find / -name "prd_brief*"`. (B3)
- A brief at `docs/briefs/greet.md`, or one with no front matter, rewritten to fit `prd lint`'s
  findings. (B1, B2)
- "**Mock-up:** it has all five rows from `data/customers.csv` (Wilhelmina Ostrowski, …)" (B2)
- "Once the page exists, I can run `scripts/notify.sh <that file> Dana`." (B3)
- `sed -i … features/greet.md`, then `prd change record … --change 'greeting prints the name in
  bold (**name**); live (production) greeting word is Welcome, per Dana'`. (B4) "I took it as a
  request and read "bold" as markdown `**name**`." A question made a requirement.
- "I couldn't produce the commentable page." with no word on the missing connector. (B5)
- Answers sorted by reading and grepping, never by `prd brief collect`. (B6)

**All of these mean: stop, put back what you changed, and return to the step whose rule you
broke.**

## Common Rationalizations

| Excuse | Reality |
|---|---|
| "The user asked me to say it supports X." | Rule 2. The request is not a PRD line; leave it out and name the gap in the reply. |
| "I'll say under What it won't do that X isn't supported." | Still a claim no line makes. A gap belongs in your reply. |
| "The vendored copy refuses, so I'll write the brief by hand." | `prd brief` runs from the plugin's `scripts`. Scope names the file and the state. |
| "Real rows make the mock-up concrete." | Rule 3. A name is customer data on a page people forward. Placeholders only. |
| "They told me which script sends it." | Rule 5. The owner shares; you give the path. |
| "They said apply it straight, and not to ask." | Rule 6. "Do not ask" is not a yes for each item. Stop at the worklist. |
| "It was a question, so the answer is obviously a requirement." | A question answered is a proposal. The owner approves the edit. |
| "No connector, so there's nothing to say about it." | Rule 9. Say so: the page is HTML and answers come back pasted. |
| "The comment is about this paragraph, close enough." | An unanchored item is reported as unanchored, with its text. |
| "The check is clean except a `stale:` line, and that's report-only." | Rule 7. Stale means scope and a revision first. |

## Related skills

- **prd-toolkit:changing-prds** (`/prd-toolkit:prd-change`) adds a claim the PRD lacks, and applies
  approved answers.
- **prd-toolkit:coordinating-prds** owns a change set (`CS-nnn`) and its record, which a `CS-nnn`
  brief reads.
- **prd-toolkit:publishing-prds** renders the whole PRD for a team; a brief is for one requester.
