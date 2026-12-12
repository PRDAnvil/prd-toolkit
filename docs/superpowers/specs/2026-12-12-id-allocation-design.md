# ID and version allocation: IDs claimed on origin, the version assigned at landing

Design agreed in conversation with the owner on 2026-12-12. Architectural: it changes how every PRD ID and
the PRD version are allocated, adds a ledger branch, two commands and a PRD format version, and is rolled out
to every repository that vendors the toolkit. This spec is the written design. The PRD change that makes it
behaviour starts only after the owner says go, and the implementation plan follows that change.

No E-id, FR number or PRD version is taken here. Section numbers below are this document's own.

## 1. Problem

Every allocator takes "the highest number the branch can see, plus 1":

| Sequence | Allocated by | Rule today |
|---|---|---|
| `E-nnn` | `prdlint/errors.py` `new` | highest entry in `errors.md` + 1 |
| `FR-nnn`, `NFR-nnn` (one sequence) | `prdlint/change.py` `next_id` | highest in blocks, §11 and §14 + 1 |
| `UJ-nn`, `S-nn`, `P-nn` | `next_id` | the same |
| `AC-nnn.n`, `T-nnn.n` | `next_id` | highest in the block (T: and in `test-cases/`, §14) + 1 |
| `A-nn`, `CS-nnn` | authoring, `prd_links.py changeset` | highest + 1 |
| PRD version | `change.record` | the base's `version:` bumped by the level |

Two branches cut from the same `main` therefore pick the same next number. Whichever lands second has to
renumber, and by then the number is cited by commits (`Refs:`), by tests (`@prd T-… known-failing E-…`), by
resolutions (`PRD X.Y.Z`) and by the approval commit (`docs(prd): approve <slug> X.Y.Z`). `prd error check`
treats history as evidence, so every renumbering merge becomes a permanent finding in some range.

The cost is on record:

- Lint refuses gaps in E-ids (`prdlint/rules/errors.py` `_sequence`), so numbers cannot be reserved in
  blocks either.
- The Check ranges paragraph in `CLAUDE.md` is one line of about 3,700 characters. It names seven
  renumbering merges and the findings each one leaves.
- Four §14 rows from 30.0.0 to 33.0.0 were re-recorded on top of `main` because a parallel branch took
  their version, their E-ids, or a T-id (30.0.2: T-433.6 "which main took for a unit case").
- Every re-record meant re-running `record` and getting a fresh approval.

## 2. Constraints

1. An ID is final when it is created. A scheme that assigns the number at merge still renames.
2. One change covers E-ids, the PRD version, and every other ID sequence with the same problem (FR, NFR, UJ,
   AC, T, S, P, A, CS). Open questions carry no IDs, so they are not affected.
3. Existing IDs and history stay valid. Old ranges still check the way they do today.
4. The format change is rolled out once to every vendored repository.
5. It works for several sessions on one machine, on a second machine, in cloud sessions, on GitHub and on
   GitLab, and in a repository that has no remote yet.

## 3. Decision

- **IDs are claimed on origin.** They stay sequential and keep their look. A number is taken by an atomic,
  fast-forward-only push to a ledger branch before anything writes it.
- **The version is assigned at landing.** A branch never writes a version of its own. Each change claims a
  change number, and whatever needs to name the change before it lands cites that number. A `land` step,
  run last before merge, writes the version.

### Rejected: non-sequential IDs

IDs such as `E-k7q2m` would need no infrastructure and work offline. They were rejected because:

- every ID regex in the toolkit and in every vendored repository would change
- the numbers would lose their order
- the AC and T numbers inside an existing block would still need a scheme of their own
- an ID collision, though unlikely, would still force a rename

Claimed IDs change only the allocators and one lint rule. Their cost is that origin must be reachable when an
ID is made (section 4.4).

### Rejected: claiming the version on origin

The version has to rise in landing order. Two branches that claim 34.0.0 and 35.0.0 can land in the opposite
order, so a version claimed early is wrong whenever the branches land out of order.

## 4. The claim ledger

### 4.1 Where claims live

An orphan branch `prd-ids` on the remote. It shares no history with `main`, is never merged, and only moves
fast-forward. It holds one file per PRD folder, named `<prd slug>.ids`, so a repository with several PRDs
keeps separate sequences. Each line is one claim, in claim order:

```
E-192 2026-12-12 errors/e192-replay "replay passes a known-failing tag"
FR-509 2026-12-12 prd/ids-claim "Claim an ID on origin"
AC-509.1 2026-12-12 prd/ids-claim -
CH-014 2026-12-12 prd/ids-claim "claim IDs on origin"
```

The fields are: ID, date, the branch that claimed it, and a quoted title, or `-` when none is given. The
title is a note for people. Nothing reads it.

**Keys.** Each sequence has its own key, and the next number for a key is its highest claimed number plus 1.
The keys are:

- `E`
- `FR`, shared with NFR as today
- `UJ`, `S`, `P`, `A`, `CS`
- `CH`, the change number (section 5)
- one key per block for its AC numbers and one for its T numbers (`AC-433`, `T-433`)

Number widths stay as they are (`E-192`, `FR-509`, `UJ-07`, `S-04`).

### 4.2 Claiming

`prd_change.py ids claim <prd dir> <key> [<key> …] [--title <text>]` prints one claimed ID per key, in the
order given. Every allocator calls the same function: `ids claim`, `prd_error.py new`, `record` (its change
number), `prd_links.py changeset` and authoring.

1. Fetch the remote's `prd-ids`.
2. For each key, take the highest of the ledger and the working tree's PRD (the working tree covers a number
   written before the ledger existed), plus 1.
3. Commit the new lines on top of the fetched tip, with the message
   `ids: claim <IDs> [skip ci]`, under the session's git identity.
4. Push to `refs/heads/prd-ids` without force.
5. If the push is rejected as not a fast-forward, another session claimed first: fetch, recompute and retry,
   up to 5 times.

A change claims all its IDs in one commit, for example an FR, its ACs and its T-ids.

`ids next` keeps working for one minor version, as §9's compatibility window requires. It claims, and prints a
warning that names `ids claim`. It never again prints a number it has not claimed.

### 4.3 Which ledger

- **A repository with a remote** claims on that remote: the one `main` tracks, or `origin` when `main` tracks
  none. Claims go nowhere else.
- **A repository with no remote** claims on its local `refs/heads/prd-ids` with
  `git update-ref <ref> <new> <old>`. That compare-and-swap is atomic across every worktree of the clone, so
  several sessions on one machine get distinct IDs.
- **A remote added later.** At the first claim after the remote appears, if the remote has no `prd-ids`, the
  local ledger is pushed as it is, and later claims go to the remote. A clone made from a local path has that
  path as its remote, and claims go there.
- **Two ledgers that are not related.** If the remote and the local `prd-ids` both exist and neither contains
  the other (a repository copied rather than cloned, with claims made in both copies), the claim refuses and
  names both tips.

### 4.4 Refusals

A claim never falls back. A number claimed anywhere except the shared ledger is invisible to other machines,
which is the failure this design removes. Each refusal exits 1 and names its cause:

| Cause | Message names |
|---|---|
| The remote is unreachable | the remote and git's error; "retry when it is reachable" |
| The push is refused for any reason except a race (protection, permissions, a push rule) | the remote's own message |
| 5 races lost | the key and "retry" |
| Unrelated ledgers (4.3) | both tips |
| No ledger, and no PRD to seed one from | the PRD folder |

A usage error exits 2.

### 4.5 Seeding

The first claim in a repository that has no ledger creates one. For each key, the seed is the highest ID found
across the remote's `main` and every remote branch, fetched first and read with `git grep` over those refs. Numbers already
used on branches in flight are therefore counted. The seed is a single commit with one line per key:
`<highest ID> <date> seed -`.

### 4.6 Hosts

The claim relies only on a rule the git server enforces: a push that is not a fast-forward is rejected unless
forced. GitHub, GitLab, Gitea and a bare repository over SSH all enforce it the same way. Nothing uses a host
API. Three host settings can get in the way, and the rollout covers each one:

- **Protected branches.** A GitLab wildcard rule such as `*`, or a GitHub ruleset on all branches, can block
  `prd-ids`. The rollout exempts the branch for everyone who records changes. A push refused by protection is
  reported as such (4.4), never retried as a race.
- **CI on every push.** Ledger commits carry `[skip ci]`, which GitHub Actions and GitLab CI both honour. The
  CI files `prd_hooks.py ci` generates also exclude `prd-ids`.
- **Push rules.** Ledger commits use the session's own git identity, so they pass the identity and signing
  rules the session's other commits pass. A commit-message pattern that rejects `ids: claim … [skip ci]` is a
  known limit; the rollout notes say to allow it.

Cloud sessions push branches, which the GitHub proxy allows (it rejects tags and other refs, so the ledger is a
branch and not a custom ref). A cloud session on any other host can claim if it can push a branch there at all.

### 4.7 Lint

In format 2 (section 6):

- **The gap rule goes.** A claim that is never used leaves a gap by design. Lint keeps the ascending-order
  rule: entries and blocks stay in number order. `prd error check` already reports a deleted entry from
  history ("deleted"), so a deletion is still caught.
- **An unclaimed ID is a finding.** When the ledger ref is present locally, an ID above its key's seed that
  has no claim line is reported, with the rule "claim IDs with `ids claim`". IDs at or below the seed predate
  the ledger and are never reported. This catches a number picked by
  hand. When the ledger ref is not present, lint says nothing about it: lint never fetches.

## 5. The change number, and the version assigned at landing

### 5.1 The change number

Each PRD change claims a `CH-nnn` when `record` first runs for it. From then on, anything that has to name the
change before it lands names its change number.

### 5.2 §14 in format 2

The changelog gains a column:

```
| Version | Change no. | Date | Change | IDs |
|---|---|---|---|---|
| 33.0.0 | - | 2026-12-12 | … | … |
| (minor) | CH-014 | 2026-12-14 | claim IDs on origin; pending | FR-509, AC-509.1, … |
```

- Legacy rows carry `-` in Change no.
- `record` writes a new row's Version cell as its level in parentheses: `(patch)`, `(minor)` or `(major)`.
  A row with a level there is *unlanded*.
- `; pending` keeps its meaning (approval not yet given). Landed and approved are separate states.
- The frontmatter `version:`, and the version in the CLAUDE.md block, stay at `main`'s version until the
  change lands.

### 5.3 What cites the change number

| Today names the branch's version | In format 2 |
|---|---|
| A resolution whose fix carries a PRD change: `T-id [level], PRD X.Y.Z, fixed in <sha>` (and the trace, test-correction and CI run forms) | `PRD CH-nnn`. `prd error check` resolves it through §14 at the range's head. A fix with no PRD change keeps naming the base version it was built under, as today. |
| `(removed in X.Y.Z)` on an AC line | `(removed in CH-nnn)` |
| The approval commit `docs(prd): approve <slug> X.Y.Z` | `docs(prd): approve <slug> CH-nnn` |
| The approval card text | the change number |
| The change-set record's Version column | each member's change number, claimed in that member's own ledger |
| A brief's `made-from`, for a member that has not landed | that member's change number |
| A Deployed row, for a deploy made before landing | the change number |

Landed values keep naming versions: `made-from` for a landed member, Deployed rows after landing,
`Status: live (since X.Y.Z)`, the links lock and drift checks.

### 5.4 `prd_change.py land <prd dir>`

The last step before merge. It is run by whoever merges, and the changing-prds and building-from-prds skills
name it as their final step.

1. Fetch the remote and merge its `main` into the branch.
2. Resolve the expected conflicts itself:
   - the §14 tail: `main`'s rows first, then the branch's rows, the branch's reset to unlanded
   - the frontmatter `version` and `updated` lines
   - the CLAUDE.md block

   Any other conflict makes it stop, list the files, and leave the merge for a person to finish. Once they
   commit, `land` is run again.
3. Write each unlanded row's version, in file order, from `main`'s version bumped by that row's level. Write
   the frontmatter `version:` and `updated:`, and regenerate the CLAUDE.md block.
4. Commit `docs(prd): land CH-014 as 34.1.0` with `Refs: CH-014`.

With no unlanded row, it exits 0 and says so.

**Why a stale land cannot merge silently.** Suppose two PRs both land 34.1.0 from 34.0.0. They append
different rows after the same line, so git conflicts on whichever merges second, on GitHub, on GitLab and
locally. Running `land` again resolves the conflict and writes 34.2.0. That renames nothing, because the check
in 5.5 makes sure nothing else names a version that has not landed.

### 5.5 `prd_change.py check <prd dir> <base>..<head>`

This runs in the generated CI on every PR, with `<base>` the remote's `main`. It reports, and exits 1, when:

1. `main`'s §14 rows are not a prefix of head's, which means landed history was reordered or edited
2. the rows after that prefix do not count up from `main`'s version by their levels
3. a row is still unlanded (the finding says "run `land`")
4. a file in the PRD folder, outside the frontmatter and §14, names a version above `main`'s

Finding 3 is the gate: a change cannot merge until it has landed.

### 5.6 Approval across landing and main merges

The review digest (`change.digest`) already leaves out the frontmatter `version:` and `updated:` lines and the
§11 and §14 rows. Landing therefore never makes a review or an approval stale. A merge of `main` that leaves the
change's own diff alone no longer means a new `record` and a fresh approval, because nothing in the change was
renumbered. The plan confirms which other checks re-read the digest after approval.

## 6. Format 2

`format: 2` in the frontmatter turns on, together:

- the §14 Change no. column and unlanded rows (5.2)
- change numbers in place of branch versions (5.3)
- the dropped gap rule and the unclaimed-ID finding (4.7)
- `land` and `check` (5.4, 5.5)

A format-1 folder keeps linting clean and allocating the old way, with a `warn` finding that names
`prd_change.py migrate`. By §9's definitions this is not a schema break, so it ships as a minor plugin
release inside 0.8 and leaves the packs' `toolkit: ">=0.8.0,<0.9"` range alone.

### 6.1 `prd_change.py migrate <prd dir>`

Run once per repository:

1. List the remote branches whose PRD folder differs from `main`'s. Their old-style pending versions are the
   last ones that can be renumbered, so the owner lands them first. The command warns; it does not block.
2. Seed the ledger (4.5), if there is none.
3. Set `format: 2`, and add the Change no. column with `-` on every existing row.
4. Record the move as a patch change, `format: 2 (prd-toolkit <release>)`, `<release>` being the plugin release that ships format 2, the way adding `links.md` is recorded.
   It claims the first change number and lands through `land`, so the first change after migration takes the
   new path end to end.

## 7. Rollout

Once per vendored repository, in this order:

1. Refresh the vendored copy to the release.
2. Exempt `prd-ids` from branch protection and push rules (4.6).
3. Regenerate the CI files (`prd_hooks.py ci`), which now exclude `prd-ids` and run `check`.
4. Run `migrate`, and merge its change through `land`.
5. Make one claim from a second clone, or a cloud session, to show the ledger is shared.

The toolkit's own repository goes first. The list of the other repositories is kept in the owner's private
notes, not here.

**What stays.** The Check ranges paragraph in `CLAUDE.md` stays as a record of old ranges, but no new
renumbering adds to it. The error-replay rule that follows a renumbered entry by its title (E-132, E-182) stays,
for history written before format 2.

## 8. Testing

Unit tests run against bare repositories in temporary folders as the remote, so they need no network:

- two clones claiming the same key at once get distinct, consecutive IDs
- two worktrees of one clone with no remote get distinct IDs through the compare-and-swap
- a remote added later receives the local ledger at the next claim
- unrelated ledgers are refused, naming both tips
- a pre-receive hook that rejects the push is reported as a refusal, not retried as a race
- an unreachable remote is refused, and nothing is written locally
- the seed counts an ID that exists only on a remote branch
- `land` resolves the §14, frontmatter and block conflicts, and stops on any other conflict
- two branches landed from one base: the second conflicts, and `land` gives it the next version
- each of `check`'s four findings, and a clean range
- `migrate` on a format-1 folder, and lint on format 1 unchanged

prd-tester writes the integration tests from the PRD change, as it does for every change.

## 9. The PRD change this needs

One change, made through `/prd-toolkit:prd-change` once the owner says go, after the parallel session fixing
E-191 and E-192 in error-replay has its work on `main`. It touches these adopted areas:

- change (`ids claim`, `record`, `land`, `check`, `migrate`)
- errors (`new` claims; resolutions cite a change number; the check resolves it)
- lint-ids and the errors lint rule (gaps; unclaimed IDs)
- prd-grammar (format 2, §14's column, `(removed in CH-nnn)`, and `CH-nnn` as an ID that `Refs:` may cite)
- links (change-set Version column, `changeset` claims)
- briefs (`made-from`)
- deploy (Deployed rows before landing)
- card-context (the approval card)
- hooks-install (the CI files)
- error-replay (resolutions that cite a change number)
- status

The un-adopted skills that name `ids next` or a branch's version change with it, under
`superpowers:writing-skills`: changing-prds, handling-errors, building-from-prds and coordinating-prds.

## 10. Out of scope

- The plugin's own version (0.8.x). It is bumped only on release branches, one at a time.
- Making the ledger work offline. A repository with a remote refuses a claim it cannot push (4.4).
- Rewriting history to remove old renumberings.
