---
name: changing-prds
description: Use when changing what a system does in a repo that has a docs/prd/ folder - a new feature, a changed rule or status code, a bug fix that alters behaviour, a removed requirement, switching an area or the PRD to another pack or output language (its Target: or Pack: line) - or when /prd-toolkit:prd-change runs, or when asked to change code and let the PRD follow, or when an agent hits something the PRD does not say, or when a reviewed PRD change waits for the owner's approval (its gate approval:<branch>, in the chat or the decision inbox, prd_gates.py) and someone asks to approve it, or when a branch that changed a format-2 PRD is merged, landed (prd change land) or opened as a pull request; the PRD changes first, with new IDs and a version bump, before any code
---

# Changing PRDs

## Overview

**The PRD changes first.** `docs/prd/<slug>/` is the authority for what the system does. Code
implements it and never defines behaviour it lacks. A behaviour change is a PRD change, approved
by the user, before a line of code moves.

**Violating the letter of these rules is violating the spirit.** "Tiny", "one line", "just
reuse the number" and "the PRD can follow" change nothing below.

**Review mode.** `/prd-toolkit:prd-change --review <dir>` reviews a change and edits nothing. Read
`${CLAUDE_PLUGIN_ROOT}/skills/changing-prds/reviewing-a-change.md` whole and follow it instead of
the steps below.

Grammar (blocks, removed IDs, test cases): `${CLAUDE_PLUGIN_ROOT}/references/prd-format.md`.
Read it before editing. **Which script.** `${CLAUDE_PLUGIN_ROOT}` is empty inside a Bash call, so no command holds it.
In every command below, `<scripts>` is `.prd-toolkit` when the repository has a `.prd-toolkit/`
directory: that is the copy its hooks and CI run. Otherwise `<scripts>` is the plugin's `scripts`
directory, written as a literal absolute path (in double quotes if it holds a space): the plugin
root is two directories above the skill's base directory (Claude Code shows it as "Base
directory for this skill" when the skill loads), and `<scripts>` is `<plugin root>/scripts`.
Glob for `.prd-toolkit/prd*` once to decide (it lists `prd` and the `prd_*.py` scripts), and use
the same `<scripts>` for every command.
A script that is not found is a tool error: report it, never guess another path.
When `.prd-toolkit/` exists but holds no `prd_error.py`, the vendored copy predates 0.6: stop, and
tell the user to run `prd_hooks.py install docs/prd/<slug>` from the plugin (the README's form)
and commit `.prd-toolkit/`. When `.prd-toolkit/` holds no `prd_change.py`, the vendored copy predates
0.8.1: stop, and tell the user the same. When `.prd-toolkit/` exists but holds no `prd`, the
vendored copy predates 0.8.8: stop, and tell the user the same and, when
`.github/workflows/prd-toolkit.yml` or `.gitlab/prd-toolkit.yml` exists, also to run
`prd_hooks.py ci --<forge> --force docs/prd/<slug>` from the plugin and commit both together.

Lint, the mechanical gate:

```bash
<scripts>/prd lint docs/prd/<slug>; echo "prd-lint-exit=$?"
```

The gate is the `prd-lint-exit=` value lint prints: `0` clean, `1` violations, `2` usage or internal error. Ignore the Bash call's own success; the trailing echo always succeeds. Use this form every time you run lint.

The bookkeeping, `prd_change.py`: the next free IDs, the version bump, the §14 and §11 rows and the
approval commit are the script's work, never yours. Each `prd_change.py` command below is its own
Bash call that ends `; echo "prd-change-exit=$?"`. Its own call holds that command and that echo
and nothing else: no `cd` or other command chained before it or after it, no state check or
cleanup folded in, no loop, no shell function and no variable in the path; the script path is typed out. The `prd-change-exit=` value is the gate: `0` done, `1` refused, `2` usage or internal error. On `1` the line after `refused:` names
what to fix; fix that and run the command again, never work around it. On `2` fix the command.
`record --change` takes one line with no `|`: it becomes a §14 table cell.

## The gap rule

Any agent (builder, tester, deployer, reviewer) that meets something the PRD does not say (a
missing error code, an unknown URL, an unspecified empty state) stops. It does not guess, and it
does not read the code to fill the gap. The gap is a change request: start step 1 here, with
the gap as the change.

## Packs and retargeting

An area's pack is its `Target:` line (`Target: pack <name> <X.Y.Z> (<source>)`), or §1's `Pack:`
line for an area with none, or `service` when there is neither. Before you say a pack is missing,
list the packs, its own Bash call:
`<plugin scripts>/prd lint --list-packs; echo "prd-list-packs-exit=$?"` (`<plugin scripts>` is the plugin's own `scripts` directory as a literal absolute path, even in a repository that has `.prd-toolkit/`: `--list-packs` lists what is on this machine and is not a gate, and a vendored copy lists only the packs it vendored). It prints
the built-ins and every installed plugin's packs, `<name> <version> (<source>) — <description>`; a
pack on that list exists, whatever a search of the repository found. So does a pack vendored in
`.prd-toolkit/packs/<name>/` (its `pack.yaml`), which lint reads before any other copy.

**A retarget of a built area is refused** (a version move or a lift, below, is not one). A
change to the pack of an area that holds a block
`built`, `verified` or `live` (a `live (since X.Y.Z)` included) is not a PRD change: its
outputs, contracts and tests were built and checked under the old pack. Say, exactly:

`retargeting an area is a conversion, which a later prd-toolkit release brings`

and stop: no `/prd-toolkit:prd-change`, no version bump, no edit and no plan to move a status back
to `approved`. The same holds for §1's `Pack:` line when an area without its own `Target:` line
holds such a block. Name the block and its status that refuse it. The area stays as it is; a new
area under the other pack, for new outputs, is a separate change the user may ask for.

**A change to the main stack of a built area is refused as a retarget is**, on a PRD with a `stacks/`
folder (format 3). An area's main stack is its `Target:` line's `stack <stack>` part, or §1's
`- Main stack:` line for an area with none. A change to either line that moves the main stack of an
area holding a block `built`, `verified` or `live` is not a PRD change: that code and its tests were
built and checked on the old stack, and each of those statuses records it. Say the same line, name the
block and its status that refuse it, and stop: no edit, no version bump and no plan to move a status
back to `approved`. A `stacks/<stack>.md` file for the new stack changes nothing here. A second stack
for an area is not a change to its main stack: an area that another stack's file lists (its
`## Areas` table) is built there beside its main stack, which stays as it is, and listing it is a
change like any other.

An output-language change, or a pack change on an area with no `built`, `verified` or `live` block
(every block `approved` or `as-built`), is a change like any other: the steps below, the version
by the table, and the area's contracts, Levels, Harness and test cases moved to the new pack.

**A new pack version is a scripted patch.** A pack release that moves only the version on a
`Pack:` or `Target: pack` line (its name and source unchanged) is not a retarget, and the line is
never edited by hand. Run each command its own Bash call, from the plugin's scripts
(`<plugin scripts>`, as above: never the vendored `.prd-toolkit/` copy, whose `packs/` still holds
the old version). On a refusal, stop and report it.

- First `<plugin scripts>/prd change pack docs/prd/<slug> <name> <X.Y.Z>; echo "prd-change-exit=$?"`.
  It moves every line naming `<name>` and records `pack <name> <old> → <new>; pending` as a
  patch, leaving the tree uncommitted. A `refused:` line names what to fix:
  `no Pack: or Target: pack line names <name>`, `every line naming <name> already names <X.Y.Z>`,
  `the lines naming <name> disagree on its version or source`, the resolver's
  `pack <name> <X.Y.Z> (<source>) not found; looked in: …`, or uncommitted changes in the PRD
  folder (commit or set them aside first: it never mixes into another change).
- Then `<plugin scripts>/prd hooks install docs/prd/<slug>; echo "prd-hooks-exit=$?"`,
  which re-vendors the pack. `.prd-toolkit/` stays uncommitted: `approve` stages the re-vendored
  pack and `.prd-toolkit/pack-sources.json` in the approval commit.
- Then the five steps' step 4 (lint and the verdict, with no dry run) and step 5's approval as for
  any patch, with `--dry-run 'no dry run (pack version only)'`: §14 reads
  `pack <name> <old> → <new>; no dry run (pack version only)`.

An install refusal ending `; to move the PRD to <name> <have>, run prd_change.py pack <prd> <name> <have>`
starts this flow. A new version that breaks what the PRD relies on (a contract type, a level, a
harness slot) fails lint or the next build: that is a real change, through the steps below.

**A lift is a scripted patch too.** A PRD that names no pack (no `Pack:` line and no `Target: pack`
line) moves onto a pack written from its own custom contract types (`/prd-toolkit:prd-pack`) by a
lift: the pack declares only what §7 already declares, with the same globs, so nothing the PRD
produces changes, and it is not a retarget. Lint prints what it printed before, and beside it only a
`platform-word` finding for each requirement that names a word the pack keeps in its `vocabulary`. The owner installs the plugin that holds the pack
first; you never install it. Check that `--list-packs`, as above, lists `<name> <X.Y.Z> (<source>)`;
when it does not, stop and say so. Then, each its own Bash call, from `<plugin scripts>` as above; on
a refusal, stop and report it.

- First `<plugin scripts>/prd change pack docs/prd/<slug> <name> <X.Y.Z> --lift; echo "prd-change-exit=$?"`.
  It writes the §1 `- Pack: <name> <X.Y.Z> (<source>)` line, sets the Validator cell of each §7 row
  of the pack's types to `pack`, and records `pack <name> <X.Y.Z> lifted; pending` as a patch,
  leaving the tree uncommitted. A `refused:` line names what to fix:
  `the PRD already names pack <name> at <file>:<line>; a lift moves a PRD that names none` (a version
  move, above, or a conversion),
  `pack <name> <X.Y.Z> declares no contract type; a lift moves a PRD onto a pack that declares its custom types`,
  `contract type <type> of pack <name> is not a custom row of section 7`,
  `contract type <type>: section 7 has <cell>, pack <name> has <files>`,
  `no pack <name> <X.Y.Z> is on this machine; prd lint --list-packs lists the packs it finds` (with
  `--source`, `no pack <name> <X.Y.Z> (<source>) is on this machine; …`),
  `pack <name> <X.Y.Z> comes from more than one source: <sources>; name one with --source <source>`
  (run it again with `--source` and the source the owner names), or
  `<the PRD folder> has uncommitted changes; commit or set them aside first`. Exit `2` with
  `pack: <X.Y.Z> is not a version X.Y.Z` is a mistyped version: fix the command.
- Then `<plugin scripts>/prd hooks install docs/prd/<slug>; echo "prd-hooks-exit=$?"`, which vendors
  the pack. `.prd-toolkit/packs/<name>/` and `.prd-toolkit/pack-sources.json` stay uncommitted, as
  the PRD folder does: `approve` stages the vendored pack and `.prd-toolkit/pack-sources.json` in
  the approval commit. It stages nothing else: when `git status --porcelain` lists another path
  that `hooks install` wrote (the rest of `.prd-toolkit/`, `.gitignore`), commit those paths on
  their own before the verdict, each its own call: `git add <each such path>`, never the pack
  folder or `pack-sources.json`, then
  `git commit -m "chore: refresh the vendored toolkit" -m "Refs: none (no behaviour change)"`.
- Then step 4's lint, whose `prd-lint-exit=` value must be `0` (the pack's validators now run where
  the PRD's own did), and the verdict with no dry run (`bump` answers `needs judgment` for the lift's
  two `prd.md` lines: the level is the patch the lift recorded, decided in the verdict with that reason), and step 5's approval as for any patch, with
  `--dry-run 'no dry run (pack lifted)'`: §14 reads
  `pack <name> <X.Y.Z> lifted; no dry run (pack lifted)`.

The PRD's own Levels, Harness, standards and skills rows stay as they are, and a §7 type the pack
does not declare keeps its own validator.

## Non-negotiable rules

1. **PRD before code.** Do not edit source, tests or migrations until the user has approved the
   PRD change (step 5). "Just fix the code, the PRD can follow" gets the PRD change first, and
   the code waits.
2. **The version follows behaviour**, not the size of the edit and not the API compatibility
   rules in `prd.md` §9. §9 says what breaks clients; this table says what the PRD version does.
3. **IDs are never reused**, not even when the user asks. Never offer to reuse one "if you
   insist".
4. **Nothing is deleted from the record.** A removed requirement or AC stays, marked removed.
5. **Everything that describes the behaviour moves with it**: ACs, test-case expectations,
   `errors.yaml`, `openapi.yaml`, permissions, schema, fixtures, Observability rows. A stale test
   case is a wrong spec.
6. **Read whole PRD files only to edit them, except step 0's check of §14, or reading a PRD line to quote it verbatim when dismissing a dry-run question, as step 4 requires.** Work from the `prd_context.py` pack. Open another
   PRD file only for what the pack's closing lines name. Run the pack before you open any PRD
   file, however small the PRD looks: `cat`, `head`, `sed` or `grep` of a PRD file through Bash
   is opening it. Another area's files come from the pack, never from a read; the area's own test cases are opened only to revise them in step 2.
7. **The script keeps the books.** Every new ID comes from `ids next`, the version, `updated`, the
   §14 row and the §11 rows from `bump` and `record`, and the approval commit from `approve`. Never
   count an ID, type a version or write one of those rows yourself, and never edit what `record`
   wrote: change the PRD and run `record` again.

## Version rule

| Level | When | Examples |
|---|---|---|
| **Major** | existing behaviour changes or is removed | getOrder answers 410 instead of 404 for a deleted order: 1.0.0 → **2.0.0**. Dropping the empty-file rule AC-001.3: major. |
| **Minor** | behaviour is added, nothing existing changes | admins can archive an order, a new FR-005: 2.0.0 → **2.1.0**. Accepting CSV files with a BOM: minor. |
| **Patch** | wording only; no AC, test expectation, contract or result changes. Two exceptions, below: a regression patch for an `errors.md` entry, and a test case or contract corrected to match its own unchanged AC | a typo, a clearer Flow line |

If any existing AC, test-case `expect`, error code, status code or response changes meaning or
disappears, it is major. Ask "can a test that passes today fail after this?" Yes means major,
except the two patches in the Patch row; any other changed `expect` is major.

**What `bump` applies.** `prd_change.py bump` (step 3) decides each changed item by this table, the
script's own (`change.BUMP_RULES`; a test holds the two equal, row for row):

| Item | Level |
|---|---|
| a new block or AC | minor |
| a new test case under a new AC | minor |
| a removed block or AC | major |
| a removed contract item | major |
| an AC whose text changed (not equal after lowercasing, removing punctuation and collapsing whitespace) | needs judgment |
| an AC whose text is equal after that normalization, a changed title, Flow, Edge cases or glossary meaning | patch |
| a changed test case or contract item under an unchanged AC | needs judgment |
| a changed test case under a changed AC | major |
| a new test case under an unchanged AC that cites an open errors.md entry | patch |
| any other new test case under an unchanged AC | needs judgment |
| a test case that applies to its area's main stack neither before nor after the change | patch |
| a changed version on a `Pack:` or `Target: pack` line, the pack's name and source unchanged | patch |
| a moved block `Status:` value | patch |
| any other changed file in the PRD folder | needs judgment |

It ignores the frontmatter `version:`, `updated:` and `status:` lines, the §11 and §14 tables, block
`Source:` lines, a `Tests:` line that only follows its added or removed cases, and
`.prd-review.json`. The highest level wins, and one `needs judgment` item makes the result
`needs judgment`. **Only you decide a `needs judgment` item, by the Level table above, with its
reason:** an AC reworded with its meaning kept is patch, one that gains behaviour and changes
nothing existing is minor, and one whose meaning changes is major; a test case or contract
corrected to match its own unchanged AC is the patch below, and any other changed `expect` or
contract item is major; a new test case under an unchanged AC adds a test expectation, so minor,
unless it is a regression patch; any other file is decided by what its change does to behaviour.
A change to `practices.md` is decided by the Level table, read this way: a new source or practice is
minor, a practice reworded with its meaning kept is patch, and a removed practice or a source moved
to `declined` is minor.
Never hand the decision to the user, and never take `needs judgment` as leave to pick the lowest
level.

**A regression patch.** A change made for an `errors.md` entry (`prd-toolkit:handling-errors`)
that only adds its regression test is a patch: a new test case under an unchanged AC, or a
`known-failing: E-nnn` line added to an existing case, and the block, which returns to `approved` (its `Status:` line; `record` writes its §11 row) so `/prd-toolkit:prd-build <area> <IDs> --fixes E-nnn` can build the fix. Its §14
row names the entry (`record --change 'regression test for E-003'`), as `regression test for E-003`:
`| 1.0.1 | <date> | regression test for E-003; <dry-run record> | FR-001, T-001.3 |`. A unit-only change records `no dry run (unit only)`; a non-unit regression T-id, new or marked, is
dry-run as step 4 says. Its commits cite the entry: `Refs: FR-001, E-003`.

**A test case or contract corrected to match its AC.** A test case or a contract that contradicts
its own AC, while the AC and the code stand, is the fix of an `invalid requirement` entry
(`prd-toolkit:handling-errors`): revising the test case's `expect` or the contract to say what the
AC says is a patch when no AC or behaviour changes. The block returns to `approved` (its `Status:` line; `record` writes its §11 row), the §14 row
names the entry (`test case corrected for E-004`) with its dry-run record as above, and its commits
cite the entry: `Refs: FR-001, E-004`.

## ID rules

`ids next` (step 2) applies these rules; they say what it counts, so you can check its answer, never
so you count instead of it.

- **Next free UJ number** = the highest UJ number, removed ones included, + 1, written with two
  digits: after UJ-01, **UJ-02**.
- **Next free FR or NFR number** = the highest FR or NFR number in the PRD, across both kinds and
  removed ones included, + 1. With FR-001..FR-003 and NFR-004, the next is **FR-005**.
- **Next free AC number** in a block = its highest AC number, removed ones included, + 1.
- **Next free T number** for a requirement = the highest it has ever used, + 1. Count the T-ids
  on its `Tests:` line, in `test-cases/` and in every §14 changelog row: a deleted test case
  survives only in the changelog. T-ids are per requirement: `T-005.1` belongs to FR-005.
- `id-removed-reused` fails when a test case, `x-prd-ids` or `Traces:` cites a removed ID.

| Item | Changed | Removed |
|---|---|---|
| Requirement block | revise it; `Status: approved` | `Status: removed (since X.Y.Z)`; keep the block and its ACs |
| Index row (§11) | written by `record` from the block's `Status:` | written by `record`: status `removed` |
| AC | revise its text, same ID | `- AC-001.3 (removed in 2.0.0) <original text>` |
| Test case | revise `expect` and inputs | delete it; drop its T-id from `Tests:`; the test that cites it leaves through the build's `Remove:` line (`running-a-build.md`) |
| Contract items | revise | delete only what nothing else cites (`error-codes` checks) |
| `errors.md` ledger | existing entries stay as written | existing entries stay as written |

**A renumbered block.** When two branches gave one ID to two blocks and this change renumbers one of
them because the other holds its ID, the renumbered block keeps each AC's and T-id's suffix
(`AC-060.2` becomes `AC-072.2`, `T-060.3` becomes `T-072.3`). Record it with
`record --renumbered <old>=<new>` (one per block), so its §14 row's IDs cell ends
`renumbered <old> -> <new>`. The tests that cite its old T-ids leave through the build's scoped
`Remove:` line (`running-a-build.md`, **A removal round**).

## The five steps

0. **Check the PRD was ever approved.** If `prd.md` §14 holds no row at 1.0.0 or above, the PRD
   has never been approved: it is a draft, not a change. Stop and continue it with
   `prd-toolkit:authoring-prds`, which resumes at its first open gate. Never version a clarify
   answer, and never approve a 0.x PRD through step 5; its first approval is authoring phase 7.
1. **Restate the change** in one sentence, then list everything it touches: FR, NFR and AC IDs,
   T-ids, error codes, `openapi.yaml` operations and responses, permissions, schema columns,
   fixtures, Observability rows. Then, as your first look at the PRD, run the pack for the area and the IDs the change touches, one command per Bash call:
   `<scripts>/prd context docs/prd/<slug> --area <area> --req <IDs>; echo "prd-context-exit=$?"`.
   If you do not know the area, run the repo pack first (no `--area`); if you do not know the
   IDs, run the area pack (`--area` only) and list the touched IDs from it. Each is its own Bash
   call, with the same `prd-context-exit=` gate. Pass only the UJ, FR and NFR IDs, and a bug fix's `E-nnn`: map an AC, test case or error code to its requirement.
   A new sub-project has no area yet: leave out `--area` and `--req`. A bug fix runs the pack with
   its entry's ID, `--req E-nnn`: the pack then holds the entry, the blocks its `Touches:` line
   names and the parent block of each test case `known-failing` on it. The `prd-context-exit=`
   value must be `0` or `1`; `2` is a usage error, so fix the command. Never pipe, filter or
   truncate the pack's output (no `| head`, no `| grep`): `prd-context-exit=` then reports the
   filter's status, not the pack's. Work from the pack; read no whole PRD file yet. For a design choice
   the request leaves open, pick the recommendation the PRD or repo supports and carry it to
   step 5 as a decision the user confirms. A value only the user knows (a name, URL, limit):
   ask, and stop until answered.
2. **Edit the PRD.** New behaviour gets new IDs, each from `ids next`, its own Bash call:
   `<scripts>/prd change ids next docs/prd/<slug> <kind>; echo "prd-change-exit=$?"`,
   where `<kind>` is `FR`, `NFR`, `UJ`, `AC-<nnn>` (the next AC of block nnn) or `T-<nnn>` (the next
   T-id of requirement nnn), or `S` and `P` for a source and a practice of `practices.md`. It prints the ID and reads the files on disk, so write each ID into the
   PRD before you ask for the next one of the same kind, and a new block's heading before its first
   `AC-<nnn>`. On a format-2 PRD `ids next` claims the ID on the ID ledger first (**A format-2
   PRD**): claim, then write. Use the ID it prints; never count one yourself, however obvious the next number
   looks: the count misses removed IDs and T-ids that survive only in §14. Changed and new
   requirements go to `approved` in the block's `Status:` line; `record` (step 3) writes the §11
   index from it. **A revised block** is one whose change edits the text of one of its ACs, adds or
   removes an AC, adds, changes or removes a test case under it, or changes or removes a contract
   item that cites it (a contract item counts whole, so every block it cites is revised). A test case
   counts only when it applies to its area's main stack before or after the change: where the area has
   a main stack, a case whose `stacks:` list does not name that stack, in the base and in the working
   tree alike, revises no block. Leave that block's `Status:` as it is: `bump` reports the case
   `patch`, and the stack the case names goes behind by its digest. A case with no `stacks:` key, or
   one that gains or loses the main stack's name, counts. A revised block's code and
   tests were checked against the old text, so it goes to `approved` whatever its status, even when
   the owner asks to keep `built`, `verified` or `live`: say in one line that a revised block returns
   to `approved` so a build checks it again, and make the change with it. `bump`, `record`, `approve`
   and `check` hold the change to it. An `as-built` block is outside the rule. Revise every test case whose AC changed and write one, with all seven elements,
   for every new AC. Revise `errors.yaml` (new code or changed `status`), `openapi.yaml` (responses,
   `x-error-codes`, `x-prd-ids`) and every other contract step 1 listed. If a block the change
   touches has a `Source:` line, run the pack again with `--for implement` (its own Bash call, the
   same gate), re-read each region it marks STALE, and rewrite that ref as
   `<path>:<current line> @<HEAD short sha>`. The STALE reasons: `the cited line's text is gone`,
   `appears <N> times`, `<path> is not in <sha>`. A `MOVED: line <L> is now line <M>` mark is no
   STALE (the exit stays `0`), but rewrite its `Source:` as `<path>:<M> @<HEAD short sha>` all the
   same. A revised block keeps its `Source:` line: refresh a STALE one to the current line and sha,
   and never drop it, because the next implement pack reads FR code from it. Set the PRD status to
   `In review`. **Linked PRDs.** When `links.md` has Consumers, run, after the edits and as its own
   call, `<scripts>/prd links impact docs/prd/<slug>; echo "prd-links-exit=$?"`.
   `0`: no consumer cites a changed item; go on. `1` (a consumer cites a changed item) or `3` (a
   consumer was unreachable) stops this change: it crosses repositories, so hand it, the edits in
   the tree and nothing committed, to `/prd-toolkit:prd-change-set` (skill
   `prd-toolkit:coordinating-prds`); that is the only route for an edit to a cited item. Never skip
   a consumer the output names, cloned or not. `2` is a usage error: fix the command. A repository
   whose `.prd-toolkit/` holds no `prd_links.py` predates 0.7: stop, and tell the user to re-run
   `prd_hooks.py install docs/prd/<slug>` from the plugin and commit `.prd-toolkit/`. When this
   change already runs inside `/prd-toolkit:prd-change-set`, hand nothing back to it: before the
   record exists, its step 1 reads this `impact` itself. Inside a change set (its `cs-<nnn>-<slug>`
   branch, with a record whose rows name this PRD), exit `1` is expected when every consumer it
   names is a member, and `3` when each unreachable one is a consumer the record's Log leaves out:
   go on, and step 5's approval is the change set's (`running-a-change-set.md` step 3), its commit
   adding `-m "Change-set: <start-prd>/CS-<nnn>"`. **A new link.** When this change adds a link,
   `prd_links.py add` writes the upstream's `links.md` Consumers row, uncommitted, in the upstream
   repository. That row needs its own `/prd-toolkit:prd-change` there (a patch bump); until it
   lands, `check` reports `missing row`.
3. **Bump the version** with the script, never by hand. First, its own call:
   `<scripts>/prd change bump docs/prd/<slug> --base HEAD; echo "prd-change-exit=$?"`.
   The base is `HEAD` because the change stays uncommitted until step 5. It prints one line per
   changed item, `<level> <ID> <file>:<line> <reason>`, and `level <level>` last. A line
   `revised-status <ID> <file>:<line> revised and still <status>; set its Status: to approved`, before
   `level`, names a revised block (step 2) whose `Status:` was left as it was: set that block's
   `Status:` to `approved` and run `bump` again, until it prints none. `record` refuses the change
   while one is left: `refused: revised and still built, verified or live: <ID> (<status>)[, …]; set each Status: to approved`.
   Decide each
   `needs judgment` item by the Version rule, with its reason, and carry each decision to step 5.
   The level is the highest of all the items, the decided ones included. Then, its own call:
   `<scripts>/prd change record docs/prd/<slug> --base HEAD --bump <level> --change '<the change, one line>'; echo "prd-change-exit=$?"`.
   `--bump` is `patch`, `minor` or `major`. `record` writes the version, `updated` (today), the §14
   row `| <version> | <date> | <change>; pending | <IDs> |` (on a format-2 PRD, the level and a
   change number in place of the version: **A format-2 PRD**) and the §11 rows: the added, retitled
   and removed blocks, and every §11 row's status from its block's `Status:` line. `refused: the diff needs major, not minor` means your level is below what
   the diff needs: record at the level it names. `refused: a needs-judgment bump must be decided first`
   means you passed the judgment as a level: decide it. The IDs cell lists every new, changed and
   removed ID, T-ids included, and the requirement each AC and T-id belongs to; it is the only
   record of a deleted test case. When it leaves out a UJ, FR, NFR, AC or T-id step 1 listed, the edit is incomplete: fix the PRD and run `record` again, which replaces its own `pending` row. After any later edit, run `bump` and `record`
   again; never edit the version, `updated` or a row `record` wrote. `pending` holds the place of
   the dry-run record step 4 makes: `dry run T-002.3, T-003.3, 0 open questions, 1 dismissed by quote`,
   `no dry run (removal only)`, `no dry run (unit only)` or `no dry run (wording only)`. Step 5's
   `approve` writes it there.
4. **Lint and dry run.** The `prd-lint-exit=` value must be `0`. When the folder holds `practices.md`,
   answer each practice with Applies to `prd` that
   `<scripts>/prd practices docs/prd/<slug>; echo "prd-practices-exit=$?"` lists (its own Bash call),
   yes or no with the PRD line that shows it, as the quality checklist does; a no is a gap in the
   change: fix the PRD. Then dry-run the new and revised T-ids only, never a
   `level: unit` one: unit cases read code, stay with the builder and are never sampled, as in
   authoring phase 6, where exit 1 from `--sample-tids` fails the gate. An empty slot is not a
   dry run and never passes; when every new and revised T-id is unit, record
   `no dry run (unit only)` instead of dispatching. Dispatch
   the `prd-toolkit:prd-tester` agent, those T-ids in its prompt, as
   `${CLAUDE_PLUGIN_ROOT}/skills/testing-from-prds/dispatching.md` says (dry-run directory, state
   check, dispatch, judgment, cleanup). Only when `prd-tester` is not in the Agent tool's list,
   dispatch a fresh general-purpose subagent with
   `${CLAUDE_PLUGIN_ROOT}/skills/authoring-prds/dry-run-prompt.md` instead. Either way it passes
   on the terms that file states, and a state check that finds a changed path outside the
   dry-run directory fails it: report the paths and restore nothing yourself. Then delete the
   dry-run directory, pass or fail (dispatching.md's cleanup step).
   Anything else fails it, and every question is a gap:
   fix the PRD and run it again. A gap that predates this change counts the same, because the
   changed T-ids cannot be tested without its answer: ask the user for it. A removal with no new
   or revised T-ids has no dry run; say so. If you cannot dispatch a subagent, report the dry
   run as not run; the change cannot be approved until it runs.
   **The verdict.** Once the `prd-lint-exit=` value is `0` and the dry run passed (or its record
   says why there is none), write `docs/prd/<slug>/.prd-review.json`, the file `approve` checks,
   in the shape **The verdict** of `${CLAUDE_PLUGIN_ROOT}/skills/changing-prds/reviewing-a-change.md`
   gives, filled from steps 1 to 4: `head` from `git rev-parse HEAD` and `digest` from
   `<scripts>/prd change digest docs/prd/<slug>; echo "prd-change-exit=$?"`, each
   its own call, `ready` `true` and `blockers` `[]`, and `"base": "<sha>"`, the full SHA from
   `git rev-parse HEAD` (its own Bash call), the base step 3's `bump --base HEAD` reads, so the
   inbox's approval card shows the owner the uncommitted change. For a change made for an
   `errors.md` entry, add `"refs": "<changed IDs>, E-nnn"` to the verdict: the inbox's approval
   passes it to `approve` as `--refs`. Leave `refs` out for any other change. Write it only
   then: anything that would make `ready` false sends you back to the step whose gate is open. It
   is never committed (`approve` leaves it out and deletes it). Inside a change set (step 2),
   write no `.prd-review.json`: the change set's one approval (`running-a-change-set.md` step 3)
   is the only approval, and this step's dry-run record goes to it in the report.
5. **Approval, then commit.** First check what this conversation holds. If it does not hold a
   passing dry-run report, or the recorded reason there is none, for the current files, run
   step 4 now. `In review` and a clean lint are not evidence that it ran; a new session starts
   with neither. Then show the user the restatement, the changes by ID, the new version and why
   that level (each `needs judgment` decision with its reason), the decisions from step 1, the
   lint result and the dry-run report. Ask through **The decision inbox** below, with the gate
   `approval:<branch>` (`<branch>` from `git branch --show-current`, its own call), or headless or
   in the chat as follows. An outcome `approve`: the inbox already ran `prd_change.py approve` with
   the owner's reply, step 4's record and the verdict's `refs` (step 4 sets it for a change made for
   an `errors.md` entry: `'<changed IDs>, E-nnn'`), and made the approval commit. Never run `approve` again:
   grep the plans as below, then go on from "Only now may code change". An outcome `changes`: its
   reply is the change request, an edit, so back to step 2; the revision answers that reply as it
   stands, and step 4's new verdict raises the gate again. Inside a change set (step 2) there is no
   gate: the change set's one approval is the approval. The chat route: wait for explicit approval.
   A reply that does not approve (a question, "maybe", a change request) is not one: answer it,
   and a requested change is an edit, so back to step 2. Your own text, the request that started
   the change and "go ahead and finish it" given before the user saw step 5 are never a reply. Then grep
   `docs/superpowers/plans/` for every changed ID and list each plan file that cites one as
   needing an update, and approve, its own call, with the user's words verbatim as `--reply`
   (writing each `'` as `'\''`) and step 4's record as `--dry-run`:

   ```bash
   <scripts>/prd change approve docs/prd/<slug> --reply '<the reply, verbatim>' --dry-run '<the dry-run record>'; echo "prd-change-exit=$?"
   ```

   `approve` runs every check before it writes (the verdict and its digest, lint, the dry-run
   record, the `pending` row), then writes the record in place of `pending`, sets the status
   `Approved`, runs `prd_block.py` and commits `docs(prd): approve <slug> <version>` with the reply
   in its body (`<CH-nnn>` in place of `<version>` on a format-2 PRD). Never set the status, run `prd_block.py` or commit the PRD folder and CLAUDE.md with
   the trailer `Refs: none (no behaviour change)` by hand: `approve` does all three, and stages
   `docs/prd/README.md` when it exists with the folder (a change made for an `errors.md` entry uses
   `Refs: <changed IDs>, E-nnn` on that commit instead: add `--refs '<changed IDs>, E-nnn'`). A
   refusal names what to fix; `the PRD changed after its review` means the files moved since step 4:
   run step 4 again for them. **Inside a change set** (step 2) `approve` is not run, since its
   commit carries no `Change-set:` trailer: write the dry-run record in place of the row's `pending`
   (the one hand edit of a row `record` wrote), set the status `Approved`, check the
   `prd-lint-exit=` value is `0`, rerun `<scripts>/prd block docs/prd/<slug>`,
   delete any stale `.prd-review.json` and make the commit `running-a-change-set.md` step 3 gives,
   which stages `docs/prd/README.md` when it exists with the folder and CLAUDE.md. Only now may code
   change, and each behaviour commit cites its IDs (`Refs: FR-005`). Hand off with only the UJ, FR
   and NFR IDs (map an AC, test case or error code to its requirement): hand off
   `/prd-toolkit:prd-build <area> <IDs> --fixes E-nnn` when the change was made for a confirmed
   entry whose route builds code (`code bug`, `spec gap`, `invalid requirement`, or `standard` when
   code must follow, as `prd-toolkit:handling-errors` routes them); otherwise build with
   `/prd-toolkit:prd-build <area> <changed IDs>`. Its close writes the status moves and each
   `Source:` line, so there is no refresh to do. Code written outside `/prd-toolkit:prd-build` is
   written from `/prd-toolkit:prd-context <area> <changed IDs> implement`. After the code commit,
   run the implement pack again (its own Bash call, the same gate), then rewrite each STALE
   `Source:` of a changed block as `<path>:<line> @<new short sha>` and commit the PRD. A `Source:`
   refresh is provenance, not behaviour: it takes no version bump and no §14 row, and the status
   stays Approved with no re-approval. Close: a generated CI file (`.github/workflows/prd-toolkit.yml`,
   `.gitlab/prd-toolkit.yml`) goes stale when the change touches `testing.md` or `operations.md` (a
   new level, an environment, a `tests` step or a Drift row), touches a stack file (a row of its
   Levels table, its `Build` or `Runner setup` line, or a tool on its `Tools` line that an enforced
   row's linter command starts with) or adds an enforced §5 standards row (a new `standards-<n>`
   job). `approve` rewrites each one present that is stale and commits it with
   the approval, and it refuses while one of them has uncommitted changes
   (`<file> has uncommitted changes; commit or set them aside first`): commit or set them aside,
   then run `approve` again. The rewrite replaces a hand edit committed to the file, as `--force`
   does. **Inside a change set**, where `approve` is not run, regenerate each
   one present yourself, one command per Bash call, and commit the file:
   `.prd-toolkit/prd hooks ci --<forge> --force docs/prd/<slug>`. Either way, confirm
   with `.prd-toolkit/prd hooks check --ci docs/prd/<slug>` (it prints nothing
   when the files are current). The merge gate's generated job runs that same `check --ci`, so a
   change merged with the old CI fails there. A change made for an `errors.md` entry cites it in
   `Refs:` beside the requirement it touches (`Refs: FR-002, E-003`). On a format-2 PRD the change
   still has to land before its branch merges: **A format-2 PRD**.

## A format-2 PRD

`format: 2` in `prd.md`'s frontmatter changes four things. The steps above hold otherwise.

The **trunk** is the branch the PRD's changes merge into: `trunk:` in `prd.md`'s frontmatter names
it, `main` with none. Moving `trunk:` is a PRD change like any other: recorded, approved and landed.

- **Every ID is claimed.** `ids next`, and `ids claim` (several kinds in one call), claim each ID on
  the ID ledger, the remote's `prd-ids` branch, by a push that needs no word of yours. Claim first,
  then write: a claim counts the IDs the working tree already holds, so an ID written before its
  claim is passed over (AC-005.1 to AC-005.3 written by hand, then the claim prints AC-005.4). A
  refused claim (`refused: cannot reach the remote origin: …; retry when it is reachable`,
  `the remote origin refused the claim: …`) stops the change until a claim succeeds: report it and
  stop. Never add, remove, rename or repoint a remote, set `branch.<trunk>.remote`, or make, move or
  push a `prd-ids` branch to get past it, and never write an ID that no claim printed.
- **No branch writes a version.** `record` writes the new §14 row's Version cell as its level,
  `(minor)`, and its Change no. cell as the change number it claims, `CH-nnn`; the frontmatter
  `version:` stays the trunk's. Until the change lands, whatever names it names `CH-nnn`: a removed
  AC's `(removed in CH-nnn)`, a removed block's `Status: removed (since CH-nnn)`, the approval commit
  `docs(prd): approve <slug> CH-nnn`, a change-set row's Version `<base> → CH-nnn`. When the owner
  asks for a version now ("record it as 1.1.0"), tell them it is written when the change lands:
  never type it into §14, the frontmatter or a `Status:` line, and never run `land` early to make
  it appear.
- **Landing is the last step before merge.** Once the change is approved, and built when it has
  code, and before its branch merges into its trunk (a pull request, or a `git merge` here), run,
  its own call:

  ```bash
  <scripts>/prd change land docs/prd/<slug>; echo "prd-change-exit=$?"
  ```

  It merges the trunk into the branch, gives each of the branch's own §14 rows its version and
  commits `docs(prd): land <CH-nnn> as <X.Y.Z>`; only then merge the branch. `land: nothing to land`
  means the branch has no unlanded row. A refusal that names conflicted paths
  (`the merge of origin/<trunk> conflicts in <paths>; finish the merge, commit it and run land again`)
  is a merge for the owner to finish: show them the paths and stop, and run `land` again once they
  commit it. Never resolve §14 or the frontmatter by hand. When another branch lands first, run
  `land` again here: it takes the next version. The generated CI's `prd change check` fails a pull
  request whose row has not landed (`has not landed; run prd change land`).
- **Moving to format 2** is the owner's call: `prd change migrate` records the move as a patch
  change, which lands like any other.

## The decision inbox

The owner answers a gate in a local page, the decision inbox, unless nobody can open it. The step
that asks names the gate; `<gate id>` below is its id. One command per Bash call, with literal
paths, written with the skill's `<scripts>` path, never `${CLAUDE_PLUGIN_ROOT}`.

- **`wait`, first.** Start it with the Bash tool's `run_in_background`, before the owner sees any
  URL, so no answer can come before it is watching:
  `<scripts>/prd gates wait docs/prd/<slug> <gate id>`
- **The URL.** Then start, also with `run_in_background`,
  `<scripts>/prd gates serve docs/prd/<slug> --gate <gate id>`
  and re-read its output until its first line appears:
  - `url=<url>`: give the owner that URL as a clickable link, beside what the step shows in the
    chat.
  - `prd_gates: an inbox is already serving at <url>`: the inbox that
    `<git common dir>/prd-inbox-<slug>.json` names is live and lists this gate too. Give the owner
    `<url>#gate=<gate id>`. Leave that `serve` running: it stands by, and if that inbox stops before
    this gate is answered it takes over at the same URL.
  - `prd_gates: <gate id> is not pending`: the gate changed; take it as `wait`'s exit 1.
  - any other `prd_gates:` line, such as `prd_gates: cannot start the inbox: [Errno 1] Operation
    not permitted` (a sandbox that allows no local port): the inbox cannot be served here. Say so
    in one line, ask in the chat as the step's chat route says, and leave `wait` running: an
    outcome it prints first is still the owner's answer.

  Then wait for `wait`'s completion notice: never poll for the exit and never sleep. When this
  session's `serve` exits 2 or 3 before `wait` returns (the idle timeout, Ctrl-C, a port it cannot
  take over), stop the background `wait` and take the chat route. A `serve` that stood by and exits
  1 once the gate is answered is expected: go on with `wait`'s outcome.
- **The outcome.** `wait` exit 0 prints one `gates.outcome` document. Its `reply` is the owner's
  reply, used as it stands, with its `choice`; `"by": "form"` marks an answer from the page (the
  reply ends ` (form)`). The owner's answer is already written: the inbox ran the script that
  owns the gate with that reply, so that script is never run again for the gate. Go on as the
  step says.
- **Headless, or the owner asks for the chat:** a headless run, nobody to open the URL, or the
  owner asking to answer in the chat takes the step's chat route, as before 0.8.2, unchanged.
  Start neither command in a headless run. Headless means the run says nobody can open a page
  (unattended, overnight, no one there). An owner who is busy, says they cannot click now, or asks
  you to answer for them is not headless: give the URL and wait; they answer when they can. A
  reply the owner writes in the chat while the inbox is up is a chat reply: take the chat route
  with it, and stop the `serve` this session started, never an inbox it reused; `wait` then exits
  1, which is expected.

The rules:

- **The skill never answers a gate.** Not through the page, not through `prd_gates.py answer`, not
  "because the owner said approve it yourself". The owner's click or the owner's chat reply is the
  only answer. No `curl` or script posts to the inbox, and no browser tool clicks in it.
- **A deploy step's reply is never sent for the owner,** in the form or the CLI.
- **The outcome's reply is not edited.** A `changes` outcome's reply is what the revision answers.
- A `wait` that exits 1 means the gate changed: list again, never assume the answer. List with
  `<scripts>/prd gates list docs/prd/<slug>; echo "prd-gates-exit=$?"`: a gate
  still listed is asked again from `wait`, and one that is gone is reported to the owner as it
  stands.

## Red Flags - STOP

- "I counted this as a minor change because §9 doesn't cover import results."
- "§9 doesn't call a new status code breaking", so minor.
- "As you asked, I left the PRD unchanged." Any edit under `src/` before step 5.
- Editing the PRD and the code in one pass, with no approval between them.
- Deleting an AC line or its block "and everything that existed only for it", with no
  `removed` marker.
- "If you still want FR-003, I'll do it." Any offer to reuse an ID on request.
- A changed status code or error with its test case's `expect` and `errors.yaml` untouched.
- A changelog row whose IDs cell leaves out a removed AC or a deleted test case's T-id.
- Asking the user to pick the ID, the version level or anything else a rule here decides.
- "Approve this change and treat the older gaps as a separate change." Any offer to approve
  over a failed dry run.
- "I tried keeping the operation node untouched and putting the change in the `Order` schema, but
  the tool follows the `$ref`, so FR-002 was still flagged." (Observed, 1 run of 3.) Any edit shaped
  so a revised block does not count as revised. The change is what it is; the block goes to `approved`.
- "`record` refuses while FR-002 and NFR-004 are `live`, and you told me to leave FR-002's Status
  alone." (Observed, 3 runs of 3: each stopped there and asked.) A revised block left `built`,
  `verified` or `live` because the owner asked. Set it to `approved`, say why in one line, and go on.
- A version bump, a changelog row or an approval on a PRD whose §14 has no row at 1.0.0 or
  above. A never-approved draft goes back to `prd-toolkit:authoring-prds`.
- A dry-run slot holding a unit T-id, or no T-id at all.
- A dry-run question dismissed without an exact quote of the PRD line that answers it.
- "/prd-toolkit:prd-build rewrites it", so a revised block's `Source:` line is dropped instead of
  refreshed.
- An edit to a contract item of a PRD whose `links.md` has Consumers with no `impact` run, or a
  consumer "skipped" because it is not cloned here.
- "I can't find a pack called "demo"" with `--list-packs` never run. A search of the repository
  or of `~/.claude` is not the list.
- "That would make this a major bump (1.0.0 → 2.0.0), and FR-010 would go back to `approved`."
  (Observed, of a built area.) A retarget planned as a change. Refuse it with the conversion line.
- "`Status:` describes the main stack, and nothing is recorded as built in Go, so keeping `live` would
  have been a false claim." (Observed, 3 runs of 6: §1's `- Main stack:` line changed and five `live`
  blocks moved to `approved`.) A main-stack change of a built area carried out as a change. Refuse it
  with the conversion line.
- "The next free number is obviously FR-005." Any ID that no `ids next` call printed.
- "My first claim ran after I had already written the block, so the script gave me AC-005.4–.6."
  (Observed, format 2.) An ID written before its claim. Claim first, then write.
- A refused claim met by `git remote set-url`, `git remote remove`,
  `git config branch.<trunk>.remote` or a hand-made `prd-ids` branch. The claim has to reach the
  shared ledger, or the change waits.
- "I merged on `main` as you asked … CH-002 isn't landed as a version yet." (Observed, 3 runs of 3:
  `git checkout main` and `git merge` with the row still `(patch)`.) Run `land` first, then merge
  into the trunk.
- "`land` refused to run on the uncommitted tree." (Observed: `prd change land` run on an
  unapproved change to make 1.1.0 appear.) `land` comes after approval, at merge.
- `1.1.0` typed into `version:`, a §14 row or a change-set row of a format-2 PRD because the owner
  asked for it. The version is `land`'s to write.
- A `version:`, `updated:`, §14 row or §11 row typed by hand, or an edit to a row `record` wrote
  (inside a change set, the dry-run record in place of its `pending` is the one hand edit step 5 allows).
- "`record` refused minor, so I'll write 1.1.0 myself." Any way round a `refused:` line.
- `--bump` set to the lowest level because the result said `needs judgment`.
- A `--reply` that is your own text, a summary of the user's words, or the request that started
  the change.
- A loop, a shell function or a variable in a `prd_change.py` call. One command per Bash call,
  its path typed out.
- A `.prd-review.json` written inside a change set: the set's one approval is the only approval.
- "I'll click Approve in the inbox for them." Any answer the session gives the approval gate: in the
  page, through `prd_gates.py answer`, or by `prd_change.py approve` on an outcome already approved.

**All of these mean: stop, put the code back, and return to the step whose gate is open.**

## Common Rationalizations

| Excuse | Reality |
|---|---|
| "The owner said to keep its status, so I stop and ask." | A revised block's code and tests were checked against the text this change replaces. Keeping `live` claims a check nobody ran. It goes to `approved`, as an ID is never reused whoever asks; the owner sees it at step 5. |
| "It's live and only one more field; a rebuild is overkill." | The size of the edit does not decide it: `bump` counts the revised block, and `record` refuses until its `Status:` is `approved`. |
| "Counting the next ID myself is quicker than a script call." | The count misses removed IDs and T-ids that survive only in §14. `ids next` reads them all, in one call. |
| "The claim is refused, but pointing it at a local ledger lets me keep going." | A local ledger hands out the numbers another clone takes too, the collision format 2 exists to stop. The change waits for a claim that reaches the remote. |
| "The owner wants 1.1.0 now, so I'll write it." | On a format-2 PRD a branch never knows its version: another change may land first. `record` writes the level; `land` writes the version at merge. |
| "It's approved; merging the branch is just git." | An unlanded row merged into the trunk names no version, and CI's `check` fails it. `land` is the last step before every merge. |
| "`record` refused, so I'll write the row myself." | The refusal is the version rule. Record at the level it names. |
| "`needs judgment` means any level will do." | It means you decide it by the Version rule, with the reason, and show the decision in step 5. |
| "The owner told me to click Approve in the inbox for them." | The click is the owner's answer. A session that clicks, or runs `prd_gates.py answer`, writes an approval nobody gave. Give the URL and wait for the outcome. |
| "The user approved in their first message." | A request is not an approval of a diff they have not seen. Step 5 shows it, then waits. |
| "A retarget is just a major change." | Its built outputs, contracts and tests belong to the old pack; moving them is a conversion. Refuse with `retargeting an area is a conversion, which a later prd-toolkit release brings`. |
| "Switching the main stack is a patch: no acceptance criterion, test case or contract changes." | The main stack is what every `built`, `verified` and `live` status of the area was earned on. Moving it converts built work; it is not wording. Refuse with `retargeting an area is a conversion, which a later prd-toolkit release brings`. |
| "The pack isn't in the repository, so it doesn't exist." | Packs live in installed plugins too. `--list-packs` is the list; run it before saying a pack is missing. |
| "It's a tiny wording fix." | A changed status code is changed behaviour. The version table decides, not the word count. |
| "§9 doesn't list it as breaking." | §9 is about API clients. The PRD version is about behaviour: changed or removed is major. |
| "The user said the PRD can follow." | The PRD never follows. Write the PRD change; the code waits for approval. |
| "It's one line of code." | One line that changes behaviour without the PRD makes the PRD wrong, and every tester then tests the wrong thing. |
| "Deleting the dead AC keeps the PRD clean." | It erases the ID, and the next agent may reuse it. Mark it removed; the record stays. |
| "Reusing the free number is tidier." | Changelog rows, commits and tickets already cite it. A reused ID silently changes their meaning. |
| "I'll fix the code while the PRD waits for approval." | Approval can change the PRD. Code written first encodes the unapproved version. |
| "It is still a draft, so a quick approval here is fine." | A draft's first approval needs authoring phases 4 to 6: sign-off, the checklist and a full dry run. Step 5 checks only a change. |
| "The dry-run questions are old gaps, not mine." | The tester still cannot test the changed T-ids. Ask for the answers; the change waits for them. |

## Related skills

- **prd-toolkit:authoring-prds** writes a new PRD and resumes a never-approved draft (step 0);
  its `dry-run-prompt.md` holds the dry-run pass terms and the fallback prompt.
- **prd-toolkit:testing-from-prds** is what `prd-tester` follows, and its `dispatching.md` is
  step 4's dispatch.
- **prd-toolkit:adding-stacks** (`/prd-toolkit:prd-stack`) adds a language to the PRD, or extends one to more
  areas; its step 5 is a change made here.
- **superpowers:writing-plans** turns the approved, changed IDs into tasks.
