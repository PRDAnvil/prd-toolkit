<!-- Format: references/prd-format.md, "Requirement blocks". -->

# change: the next IDs, the digest, the bump, the record, the pack move, the approval, landing and its check

The change bookkeeping of a PRD, `prd_change.py` (`prd change` through the launcher): the next free IDs, the
folder digest a review verdict carries, the proposed version bump, the record of a change in §14 and §11, a
pack version move, and the approval commit; and, for a format-2 PRD, the IDs claimed on the ID ledger (FR-509 to
FR-512) and the README kept beside them (FR-562), the change number a record claims (FR-514), landing a change on the trunk's version (FR-515), the check of a
range before it merges (FR-516) and the move of a format-1 PRD to format 2 (FR-517). `ids next S|P` and the unknown-kind refusal are FR-054 (practices), and `pack --lift` is FR-060
(pack-authoring).

**The trunk** (FR-510, FR-511, FR-515, FR-516, FR-517). A PRD's trunk is the branch its changes merge into
(prd.md section 3): the `trunk` value of `prd.md`'s frontmatter, or `main` where the frontmatter has no `trunk`
key. The change command reads it from the working tree's `prd.md`; `check` reads it from `<head>`'s; and
`migrate --trunk <branch>` takes the branch it is given. The trunk decides the remote a claim, a landing and a
check use (`branch.<trunk>.remote`, AC-510.1), the branch `land` merges and numbers from (AC-515.1) and the branch
`migrate` compares the others with (AC-517.2). A PRD with no `trunk` key does what it did before the key existed.
Moving `trunk:` on a format-2 PRD is a PRD change like any other: recorded, approved and landed. Lint checks the
name, and that the format-2 PRDs of one repository share one trunk (FR-565); it never checks that the trunk
exists. `land` (AC-515.7) and `migrate` (AC-517.7), which reach the remote, refuse a trunk the PRD names and the
remote lacks. The change that adds the trunk also edits the files that name the trunk to people and agents.
This area's build makes these edits:

- `references/prd-format.md` (area `prd-grammar`): `prd change land` merges the trunk. The `trunk` key's table
  row and its statements are AC-305.11's, and the prd-grammar build writes them.
- `references/help/commands.yaml` (area `help`): `--trunk` among `change`'s arguments, the `migrate_trunk_usage`
  output and the refusals that name the trunk.
- `templates/ledger-readme.md`: the ledger shares no history with the trunk, and the `no remote to claim on` row
  says to set `branch.<trunk>.remote`, `branch.main.remote` for a PRD that names no trunk (AC-562.4's texts stay).

The skills lie in areas that are not adopted, and an edit to one follows `superpowers:writing-skills` (prd.md
section 6), whose scenarios run with subagents. So the session that runs the build makes these edits beside it,
under that skill, and the builder makes none of them:

- `skills/changing-prds/SKILL.md`: **A format-2 PRD** says the trunk where it said main (`land` merges the
  trunk, and runs before the branch merges into its trunk; a refused claim is never met by setting
  `branch.<trunk>.remote`), and adds that `trunk:` in `prd.md`'s frontmatter names the trunk, `main` with none,
  and that moving `trunk:` is a PRD change like any other; its Red Flags and Common Rationalizations name the
  trunk likewise.
- `skills/changing-prds/reviewing-a-change.md`: where the branch has no upstream, the base is the PRD's trunk.
- `skills/building-from-prds/SKILL.md` and `skills/building-from-prds/running-a-build.md`: an unlanded row
  reaches the trunk, where they said main.

**A renumbered block** (FR-561). When two branches of one PRD give one ID to two blocks, the change that
renumbers one of them runs `record` with `--renumbered <old>=<new>`, and its §14 row's IDs cell ends
`renumbered <old> -> <new>`. The renumbered block keeps each AC's and T-id's suffix (`T-060.3` becomes
`T-072.3`). Tests already written for it still cite the old T-ids, and where the other block's case holds an old
T-id, the `Remove:` line cannot retire them: the tester refuses a T-id that still has a case, and the removal
check finds the other block's own tests. So the same build adds a `Remove:` line scoped to named test files and
edits the skills that carry it; what each edit does is stated here:

- `skills/changing-prds/SKILL.md` (area `changing-prds`): beside the ID table, a block renumbered because another
  block holds its ID keeps each AC's and T-id's suffix and is recorded with `record --renumbered <old>=<new>`;
  the tests that cite its old T-ids leave through the build's scoped `Remove:` line.
- `skills/building-from-prds/running-a-build.md` (area `building-from-prds`): **A removal round** says that when
  the §14 row of the change being built notes `renumbered <old> -> <new>`, each old non-unit T-id that no case
  holds goes on the line `Remove: <T-ids> (removed in <X.Y.Z>)`, and each that a case of another block still
  holds goes on the scoped line `Remove: <old T-ids> (renumbered <new T-ids> in <X.Y.Z>) in <test file> [<test file> ...]`,
  `<X.Y.Z>` being that row's version (its `CH-nnn` while a format-2 row has not landed). The caller names the
  files: it greps the old T-ids' citations under the test roots and names each file that holds tests of the
  renumbered block's area by testing.md's Layout, never one that holds the other block's tests; a file that holds
  tests of both, or one it cannot place, it names to the owner and leaves off the line. A unit T-id is never on a
  scoped line: unit tests stay the builder's. A removal round run on its own takes the scoped line the same way.
- `skills/testing-from-prds/dispatching.md` (area `testing-from-prds`): step 3 gives the scoped line beside the
  unscoped one, and step 4's removal check, for a scoped line, greps each T-id it names with each named file as
  the path, and no match may remain in those files while other files may still cite it; each test file the round
  changed is still one that TESTS names in a `removed from` line or for a T-id the round wrote, and for a scoped
  T-id one of its named files.
- `skills/testing-from-prds/SKILL.md` (area `testing-from-prds`) and `agents/prd-tester.md` (area `agents`):
  **A removal round** and the agent's rule take the scoped line. For each old T-id it names, the tester checks
  that the paired new T-id has a case in `test-cases/` (else a QUESTION, and it removes nothing for it), and that
  each named file lies under a test root (else a QUESTION); it greps only the named files for the citation and
  removes each citing test there, with the unscoped line's limits (the whole test and nothing else, never a test
  that also cites a T-id the line does not name, never a helper another test uses, no file deleted); and it
  reports `<T-id>: removed from <path> (<test>)`, or `<T-id>: no citing test in <files>`. A scoped T-id that still
  has a case is no QUESTION.
- `references/help/commands.yaml` (area `help`): `--renumbered` among `change`'s arguments, and in
  `change record`'s usage line.
- `references/prd-format.md` (area `prd-grammar`): decision 6 adds that the row that renumbers a block notes
  `renumbered <old> -> <new>` in its IDs cell.

**An `errors.md` entry.** A scoped removal resolves no entry of its own. When the renumbering change was made for
an entry (`--fixes E-nnn`), the scoped line rides on that build's `write` round, and the entry resolves as that
build resolves it, by its regression T-id's replay. A scoped removal round run on its own, for stale citations
found after the renumbering's build closed, is committed `Refs: none (no behaviour change)`, records no entry
and is never resolved with `resolve --trace`: the tests it removes cite live T-ids and pass, so trace passes
before and after it and there is no failure for a replay to prove.

**A revised block** (FR-259, FR-260, FR-262, FR-516). A change that revises a block (the text of one of its ACs, a
new or removed AC, a new, changed or removed test case under it that applies to its area's main stack before or
after the change, or a changed or removed contract item that cites it) sends the block back to `approved`, so that
a build takes it to `built` and `verified` again. A test case of another stack alone (AC-259.12) revises no block:
the block's `Status:` line states its status in its area's main stack (FR-570), whose tests the case is no part
of, and the stack the case names goes behind by its digest (FR-575, FR-576). AC-259.11 is the
one definition: `bump` reports a revised block still `built`, `verified` or `live`, `record` (AC-260.11) and
`approve` (AC-262.12) refuse it, and `check` (AC-516.9) reports it over a range. None of them writes `approved`:
the agent edits the `Status:` line and runs the command again. A contract item counts whole, so a change to the
`prd_change` item of `contracts/cli.yaml` sends every block it cites back. An `as-built` block is outside the rule.
This area's build makes this edit:

- `references/help/commands.yaml` (area `help`): bump's `revised-status` line and `revised` list, the refusals of
  `record` and `approve`, and `check`'s `revised-status` rule.

The session that runs the build makes these edits beside it, under `superpowers:writing-skills`, and the builder
makes none of them:

- `skills/changing-prds/SKILL.md`: step 2 says, in plain words, what AC-259.11 counts as revising a block, that a
  revised block goes to `approved`, and that `bump`, `record`, `approve` and `check` hold the change to it; step 3
  says a `revised-status` line from `bump` is answered by setting that block's `Status:` to `approved` and running
  `bump` again, and names `record`'s refusal; the Red Flags and Common Rationalizations name a revised block left
  `built`, `verified` or `live`. Step 2's words on a revised block say that a test case counts only when it applies
  to its area's main stack before or after the change, and the Version rule's table holds the row of AC-259.12,
  directly after the row `any other new test case under an unchanged AC`.
- `skills/changing-prds/reviewing-a-change.md`: a `revised-status` line from `bump` is a blocker,
  `revised-status: <ID> is still <status>`.

### FR-255 The change command's exit codes and usage errors
Status: verified
Source: prd-toolkit/scripts/prd_change.py:196 @ec2b79e1
Acceptance (EARS):
- AC-255.1 If `prd_change.py` is run with no subcommand, or as `prd_change.py ids` with no `next`, the
  change command shall print its usage on stderr, print nothing on stdout and exit 2.
- AC-255.2 When run with `--interface`, the change command shall print the one stdout line `1` and
  exit 0.
- AC-255.3 If `--json=<N>` names an N other than `1` and `--interface` is not given, the change command
  shall print the stderr line `prd_change: unsupported interface <N>; this toolkit speaks 1` and exit 2.
- AC-255.4 If the folder a subcommand names holds no `prd.md`, the change command shall print one
  stderr line that starts `prd_change: ` and exit 2.
- AC-255.5 If a subcommand refuses, the change command shall print the one stderr line
  `refused: <reason>`, print nothing on stdout and exit 1.
- AC-255.6 When a subcommand run with `--json` exits 2 having printed nothing on stdout, the change
  command shall print on stdout the one line `{"interface": 1, "kind": <kind>, "error": <message>}`,
  where `<kind>` is `change.ids`, `change.digest`, `change.bump`, `change.record`, `change.pack`,
  `change.approve`, `change.land`, `change.check` or `change.migrate` for the subcommand the command line names (`change` when it names none), and
  `<message>` is the stderr line.
Errors: -
Edge cases: an internal error prints `prd_change: internal error: <type>: <message>` and exits 2 → AC-255.4; argparse's own errors exit 2 → AC-255.1
Tests: T-255.1 [integration], T-255.2 [integration], T-255.3 [integration], T-255.4 [integration], T-255.5 [integration], T-255.6 [integration], T-255.7 [integration]  (test-cases/change.yaml)
Traces: cli:prd_change

### FR-256 The next free requirement, AC and T-id
Status: verified
Source: prd-toolkit/scripts/prdlint/change.py:106 @b1c6f30e
Acceptance (EARS):
- AC-256.1 When `prd change ids next <prd_dir> FR` or `… NFR` is run on a format-1 PRD, the change command shall print
  one stdout line, the kind asked, `-`, and one more than the highest number of any FR or NFR found in
  the requirement blocks (removed ones included), the §11 index rows and the `FR-` and `NFR-` IDs of
  the §14 changelog's IDs cells, written with at least three digits, and exit 0.
- AC-256.2 When `prd change ids next <prd_dir> UJ` is run on a format-1 PRD, the change command shall print `UJ-` and one
  more than the highest UJ number found in the blocks, the §11 rows and the changelog's IDs cells,
  written with at least two digits, `UJ-01` when none is found, and exit 0.
- AC-256.3 When `prd change ids next <prd_dir> AC-<nnn>` is run on a format-1 PRD, the change command shall print `AC-`,
  `<nnn>` written with three digits, `.` and one more than the highest AC number of the FR or NFR block
  numbered `<nnn>`, its removed ACs included, and exit 0.
- AC-256.4 When `prd change ids next <prd_dir> T-<nnn>` is run on a format-1 PRD, the change command shall print `T-`,
  `<nnn>` written with three digits, `.` and one more than the highest second number among the T-ids of
  requirement `<nnn>` that its block's `Tests:` line, the keys of every test-cases file and the
  changelog's IDs cells name, and exit 0.
- AC-256.5 If no FR or NFR block has the number of an `AC-<nnn>` or `T-<nnn>` kind, the change command
  shall print the one stderr line `refused: no block FR-<nnn> or NFR-<nnn>`, `<nnn>` as typed, and
  exit 1.
- AC-256.6 When `ids next` is run with `--json`, the change command shall print instead the one line
  `{"interface": 1, "kind": "change.ids", "next": <the ID>}`.
Errors: -
Edge cases: FR and NFR share one sequence → AC-256.1; an ID that survives only in §14 counts → AC-256.1, AC-256.2, AC-256.4; on a format-1 PRD it reads and never writes → AC-256.1; on a format-2 PRD it claims the ID instead (AC-509.8)
Tests: T-256.1 [integration], T-256.2 [integration], T-256.3 [integration], T-256.4 [integration], T-256.5 [integration], T-256.6 [integration], T-256.7 [integration]  (test-cases/change.yaml)
Traces: cli:prd_change

### FR-257 The digest of a PRD folder
Status: verified
Source: prd-toolkit/scripts/prdlint/change.py:163 @b1c6f30e
Acceptance (EARS):
- AC-257.1 When `prd change digest <prd_dir>` is run, the change command shall print one stdout line of
  64 lowercase hexadecimal digits, the SHA-256 over the folder's files in sorted order of their paths
  relative to the folder, each fed as its path, a NUL byte, its content and a NUL byte, and exit 0; with
  `--json` the one line `{"interface": 1, "kind": "change.digest", "digest": <the digest>}`.
- AC-257.2 The change command shall leave out of the digest the frontmatter `version:` and `updated:`
  lines of `prd.md`, the body rows of its §11 and §14 tables, the folder's root `README.md`, and every
  file whose path relative to the folder holds a part that is `__pycache__` or starts with `.` (other
  than `.gitkeep`), `.prd-review.json` included, so that a change to any of them leaves the digest as
  it was.
- AC-257.3 When an AC's text or the frontmatter `status:` line of `prd.md` changes, the change command
  shall print a digest that differs from the one before.
- AC-257.4 The change command shall read the folder's files from disk, so that a file git ignores
  changes the digest and a folder in no git repository has a digest.
Errors: -
Edge cases: a review verdict carries the digest, and `record` writes only what the digest leaves out, so a verdict written before `record` still matches → AC-257.2
Tests: T-257.1 [integration], T-257.2 [integration], T-257.3 [integration], T-257.4 [integration]  (test-cases/change.yaml)
Traces: cli:prd_change

### FR-258 The proposed version bump and its output
Status: verified
Source: prd-toolkit/scripts/prdlint/change.py:637 @ec2b79e1
Acceptance (EARS):
- AC-258.1 When `prd change bump <prd_dir> --base <ref>` is run, the change command shall compare the
  PRD folder at the commit `<ref>` names with the working tree, print one stdout line per changed item,
  `<level> <ID> <file>:<line> <reason>` with `<file>` relative to the PRD folder, then the line
  `level <level>`, write nothing and exit 0; with `--json` the one line
  `{"interface": 1, "kind": "change.bump", "level": <level>, "items": [{"id", "file", "line", "change", "level", "reason"}]}`,
  each item's `change` being `added`, `removed` or `changed`.
- AC-258.2 The change command shall give the level `needs judgment` when any item is `needs judgment`,
  else the highest item level in the order `patch`, `minor`, `major`, and `patch` when there is no
  item.
- AC-258.3 If `<ref>` names no commit, or its tree holds no PRD folder at the PRD folder's path, the
  change command shall print the one stderr line `bump: <ref> has no <the PRD folder's path from the repository root>`,
  print nothing on stdout and exit 2.
- AC-258.4 If the PRD folder lies in no git repository, the change command shall print one stderr line
  that ends `is not in a git repository` and exit 2.
Errors: -
Edge cases: `<ref>` may be a branch → AC-258.1; `record`, `pack` and `approve` print this same `bump:` line for a missing base, as intended (the owner's answer to Q-53) → AC-258.3
Tests: T-258.1 [integration], T-258.2 [integration], T-258.3 [integration], T-258.4 [integration]  (test-cases/change.yaml)
Traces: cli:prd_change

### FR-259 How the bump classifies each changed item
Status: approved
Source: prd-toolkit/scripts/prdlint/change.py:182 @b1c6f30e
Acceptance (EARS):
- AC-259.1 When a block is new, the change command shall report the block, at its heading line, and
  each of its ACs, at the AC's line, `minor` with the reason `a new block or AC`; when an AC is new in a
  block that was there, the AC the same; and each new test case of a new block or a new AC `minor` with
  the reason `a new test case under a new AC`.
- AC-259.2 When a block is removed (gone, or its `Status:` becomes `removed`), the change command shall
  report the block and each AC of it that was not already removed, at their lines in the base, and
  each test case under it, `major` with the reason `a removed block or AC`; and a removed AC of a block
  that stays (marked `(removed in …)` or deleted) `major` with the same reason.
- AC-259.3 When an AC's text differs from the base's after both are lowercased, stripped of punctuation
  and underscores and have their runs of white space collapsed, the change command shall report it
  `needs judgment` with the reason
  `an AC whose text changed (not equal after lowercasing, removing punctuation and collapsing whitespace)`;
  when the text differs but is equal after that normalization, or a block's title, `Flow:` or
  `Edge cases:` changes, `patch` with the reason
  `an AC whose text is equal after that normalization, a changed title, Flow, Edge cases or glossary meaning`.
- AC-259.4 When a test case's mapping changes, the change command shall report it `major` with the
  reason `a changed test case under a changed AC` when its AC changed or was removed, and otherwise
  `needs judgment` with the reason `a changed test case or contract item under an unchanged AC`; and a
  contract item whose text changes (an `errors.yaml` code, a `config.yaml` setting, an OpenAPI
  operation, an event, an SQL table, a top-level key of a custom or pack type's YAML file, or any other
  contracts file outside `contracts/fixtures/` as one item named by its path) the same
  `needs judgment`, and one that is removed `major` with the reason `a removed contract item`.
- AC-259.5 When a test case is new under an AC that did not change, the change command shall report it
  `patch` with the reason `a new test case under an unchanged AC that cites an open errors.md entry`
  when its `known-failing:` names an open `errors.md` entry or an open entry's `Touches:` names the
  AC's requirement, and otherwise `needs judgment` with the reason
  `any other new test case under an unchanged AC`.
- AC-259.6 When a block's `Status:` line changes and the block is not removed, the change command shall
  report the block at its `Status:` line, `patch`, with the reason `status <old value> → <new value>`.
- AC-259.7 When a `Pack:` or `Target: pack` line names the same pack and source as in the base at
  another version, the change command shall report one `patch` item, the ID the pack's name, with the
  reason `` a changed version on a `Pack:` or `Target: pack` line, the pack's name and source unchanged ``,
  and no other item for that line.
- AC-259.8 The change command shall report no item for the frontmatter `version:`, `updated:` and
  `status:` lines, the body rows of the §11 and §14 tables, a block's `Source:` lines, the folder's root
  `README.md`, `.prd-review.json`, and a `Tests:` line whose only change is the T-ids of test cases
  added or removed for that block, each with its case's level tag and test-cases file.
- AC-259.9 When anything else changes, the change command shall report it `needs judgment` with the
  reason `unclassified change in <file>`: a file other than `prd.md`, `test-cases/` and `contracts/`
  (fixtures excepted) whose bytes differ (ID its path, line 1); the text of a features file or `nfr.md`
  outside its blocks (ID its path, line 1); another field of a block such as `Errors:` or `Traces:`
  (ID the block); the part of `prd.md` before its first section (ID `prd.md`) or a section other than
  §3 (ID `section <n>`); a new contract item (ID its name); and a removed test case whose requirement
  stays (ID its T-id).
- AC-259.10 When the body of §3 changes, the change command shall report one `patch` item with the ID
  `glossary`, at `prd.md`, with the reason of a wording-only AC (AC-259.3).
- AC-259.11 When a block that is in the base and in the working tree has the status `built`, `verified` or `live`
  in the working tree (`live (since X.Y.Z)` included), and the change command reports for it an AC whose text
  changed (AC-259.3's `needs judgment` item), a new AC (AC-259.1), a removed AC (AC-259.2), a new, changed or
  removed test case under it (AC-259.4, AC-259.5, AC-259.9) that is no case of AC-259.12, or a changed or removed
  contract item (AC-259.4) that
  cites it as AC-260.2 reads the item, the change command shall print, after the items and before the `level`
  line, one line `revised-status <ID> <file>:<line> revised and still <status>; set its Status: to approved` for
  each such block, a revised block, at its `Status:` line in the working tree, `<status>` the first word of that
  line's value, ordered by file and line; with `--json`, the document shall also hold `revised`, a list of
  `{"id", "file", "line", "status"}` in that order, empty when there is none; and the level and the exit shall be
  what the items alone give.
- AC-259.12 When a test case under a block that is in the base and in the working tree is new, changed or removed,
  would get the item of AC-259.4, AC-259.5 or AC-259.9, and applies to its block's main stack neither in the base
  nor in the working tree, the change command shall report it, in place of that item and with that item's ID, file
  and line, `patch` with the reason
  `a test case that applies to its area's main stack neither before nor after the change`, and the case shall
  revise no block (AC-259.11). A case applies to its block's main stack in the base, or in the working tree, when
  that tree holds the case and either gives the block's area no main stack (FR-570) or holds the case with no
  `stacks` key, with a `stacks` value that is no list, or with a list that holds the name of that main stack.
Errors: -
Edge cases: an open entry whose `Touches:` names the requirement makes a new case `patch` even without `known-failing:`, as intended (the owner's answer to Q-54) → AC-259.5; a test case with no `ac:` is read as testing `AC-<nnn>.0` of its T-id's requirement → AC-259.4, AC-259.5; a test case of a new or removed block gets its own item with AC-259.1's or AC-259.2's level and reason, never AC-259.4's or AC-259.5's → AC-259.1, AC-259.2; an AC reworded only in case, punctuation or white space, a changed title, `Flow:` or `Edge cases:`, and a moved `Status:` line revise no block, and a block at `approved` or `as-built` is never a revised block (E-193) → AC-259.11; a regression patch's new test case revises its block, which returns to `approved` as the changing-prds skill already says → AC-259.11; a case that gains or loses its `stacks` key, or whose list gains or loses the main stack's name, applies to the main stack in one of the two trees, so it keeps the item of AC-259.4 and revises its block → AC-259.12; a test case of a new or removed block, or of a new AC, keeps the item of AC-259.1 or AC-259.2 → AC-259.12; an area with no main stack, as every area of a PRD with no `- Main stack:` line and no `Target:` stack, has no case of AC-259.12, so a PRD without stacks is read as before → AC-259.12; the row of AC-259.12 stands in `BUMP_RULES` directly after `any other new test case under an unchanged AC` → AC-259.12
Tests: T-259.1 [integration], T-259.2 [integration], T-259.3 [integration], T-259.4 [integration], T-259.5 [integration], T-259.6 [integration], T-259.7 [integration], T-259.8 [integration], T-259.9 [integration], T-259.10 [integration], T-259.11 [integration], T-259.12 [integration], T-259.13 [integration], T-259.14 [integration], T-259.15 [integration], T-259.16 [integration], T-259.17 [integration], T-259.18 [integration], T-259.19 [integration], T-259.20 [integration], T-259.21 [integration]  (test-cases/change.yaml)
Traces: cli:prd_change; `prdlint/change.py` BUMP_RULES; FR-570; FR-585

### FR-260 Record a change in the version, §14 and §11
Status: approved
Source: prd-toolkit/scripts/prdlint/change.py:902 @ec2b79e1
Acceptance (EARS):
- AC-260.1 When `prd change record <prd_dir> --base <ref> --bump <level> --change <text>` is run on a
  format-1 PRD and no check of AC-260.5 refuses it, the change command shall write into `prd.md` the frontmatter
  `version:` as the base's version bumped (`major` X+1.0.0, `minor` X.Y+1.0, `patch` X.Y.Z+1),
  `updated:` as today's local date, and the §14 row
  `| <version> | <YYYY-MM-DD> | <text, stripped>; pending | <IDs> |` after the table's last row; stage
  nothing; print `<version>` and that row on two stdout lines and exit 0; with `--json`, the one line
  `{"interface": 1, "kind": "change.record", "version": <version>, "row": <row>}`.
- AC-260.2 The change command shall fill the IDs cell with every FR, NFR, AC and T-id that a bump item
  of FR-259 names, the FR or NFR each such AC and T-id belongs to, and the FR or NFR blocks an added,
  changed or removed contract item cites (an OpenAPI operation's `x-prd-ids`; for any other item the
  `FR-nnn` and `NFR-nnn` tokens of its text and the block of each `AC-nnn.n` token, read at the working
  tree, or at the base for a removed item, and kept to blocks of either PRD), each once, ordered UJ, FR,
  NFR, AC, T and by number, joined by `, `, or `-` when there is none.
- AC-260.3 The change command shall rewrite the §11 rows from the base's: a block a bump item names as
  removed gets the status `removed`; a block an item names that is in the working tree gets its title
  and file from there; a new block is appended as `| <ID> | <title> | <status, approved when none> | <file> | <since> |`;
  then every row whose block is in the working tree takes that block's status, and the Since of its
  `(since X.Y.Z)` (empty when there is none) when an item names the block, the block is `live` or the
  status moved; every other row keeps its Since.
- AC-260.4 When the last §14 row's version is the computed version and its Change cell ends
  `; pending`, the change command shall replace that row instead of adding one, so that a second run
  with the same arguments leaves `prd.md` byte for byte as the first left it.
- AC-260.5 If `--bump` is `needs-judgment`, the change command shall refuse with
  `a needs-judgment bump must be decided first`; else if the change text is empty or holds a newline or
  `|`, with `the change text must be one non-empty line without |`; else if `--bump` is below the
  bump's level (for a `needs judgment` bump, the highest level of its other items, `patch` when there is
  none), with `the diff needs <level>, not <given>`; each writing nothing and exiting 1.
- AC-260.6 If `--bump` is none of `patch`, `minor`, `major` and `needs-judgment`, the change command
  shall print a usage error on stderr and exit 2.
- AC-260.7 When `prd.md` ends its lines in CRLF, the change command shall write it with CRLF line
  endings.
- AC-260.8 If the working `prd.md`'s §14 holds no table, the change command shall refuse with
  `§14 has no changelog table` and write nothing.
- AC-260.9 The change command shall also put in the IDs cell each `UJ-nn` that the text of an added,
  changed or removed contract item names and that a block of either PRD defines, read as AC-260.2 reads
  the item's `FR-nnn` and `NFR-nnn` tokens.
- AC-260.10 When the last §14 row's Change cell ends `; pending`, the change command shall replace that
  row whatever its version, so that a second `record` at another level leaves one row ending `; pending`.
- AC-260.11 If the bump at `--base` reports a revised block (AC-259.11), the change command shall refuse, after the
  checks of AC-260.5 and before it claims a change number (FR-514) or writes anything, with
  `revised and still built, verified or live: <ID> (<status>)[, <ID> (<status>)…]; set each Status: to approved`,
  the blocks and their `<status>` as AC-259.11 orders and gives them, and exit 1.
Errors: -
Edge cases: a missing base is FR-258's usage error, prefixed `bump:` (the owner's answer to Q-53) → AC-258.3; a rerun at the same version is AC-260.4's, at another version AC-260.10's → AC-260.4, AC-260.10; a base `prd.md` with no frontmatter version prints `record: the base prd.md has no frontmatter version` and exits 2 → AC-260.1; a working frontmatter with no `version:` or `updated:` line is refused `prd.md frontmatter has no <key>:` → AC-260.8; a refused record on a format-2 PRD leaves the ID ledger as it was, so no change number is spent on it (E-193) → AC-260.11
Tests: T-260.1 [integration], T-260.2 [integration], T-260.3 [integration], T-260.4 [integration], T-260.5 [integration], T-260.6 [integration], T-260.7 [integration], T-260.8 [integration], T-260.9 [integration], T-260.10 [integration], T-260.11 [integration], T-260.12 [integration], T-260.13 [integration], T-260.14 [integration]  (test-cases/change.yaml)
Traces: cli:prd_change

### FR-261 Move a PRD to a new version of its pack
Status: verified
Source: prd-toolkit/scripts/prdlint/change.py:970 @ec2b79e1
Acceptance (EARS):
- AC-261.1 When `prd change pack <prd_dir> <name> <X.Y.Z>` is run without `--lift` and no check of
  AC-261.2 refuses it, the change command shall replace, in each §1 `Pack:` line and features
  `Target:` line that names `<name>`, the text `<name> <old> (<source>)` with `<name> <X.Y.Z> (<source>)`;
  record the change against `HEAD` as `record --bump patch` would, with the change text
  `pack <name> <old> → <X.Y.Z>`; print what `record` prints; and stage and commit nothing.
- AC-261.2 The change command shall refuse, in this order: a `<X.Y.Z>` that is not three runs of digits
  joined by `.` (`pack: <X.Y.Z> is not a version X.Y.Z` on stderr, exit 2); no line naming `<name>`
  (`no Pack: or Target: pack line names <name>`); lines naming `<name>` at different versions or
  sources (`the lines naming <name> disagree on its version or source`); a `<X.Y.Z>` the lines already
  name (`every line naming <name> already names <X.Y.Z>`); a path of the PRD folder that
  `git status --porcelain --untracked-files=all` lists
  (`<the PRD folder from the repository root> has uncommitted changes; commit or set them aside first`);
  and a pack the resolver does not find at `<X.Y.Z>`, refused with the resolver's message; each
  writing nothing, and each exiting 1 apart from the first, which exits 2.
- AC-261.3 If the record refuses after the lines moved, the change command shall put back every file it
  edited byte for byte and exit 1.
Errors: -
Edge cases: a features file's `Target: pack` line moves with §1's → AC-261.1; `--source` without `--lift` is FR-060's → AC-060.8
Tests: T-261.1 [integration], T-261.2 [integration], T-261.3 [integration], T-261.4 [integration]  (test-cases/change.yaml)
Traces: cli:prd_change

### FR-262 The checks before an approval
Status: verified
Source: prd-toolkit/scripts/prdlint/change_approve.py:79 @b1c6f30e
Acceptance (EARS):
- AC-262.1 If `--reply` is empty or white space, the change command shall refuse
  `prd change approve` with `the owner's reply is empty`; if `--dry-run`, stripped, is empty or
  `pending`, with `the dry-run record is pending; give the record or "no dry run (<why>)"`; and if it
  holds a newline or `|`, with `the dry-run record must be one non-empty line without |`.
- AC-262.2 If the PRD folder holds no `.prd-review.json`, the change command shall refuse with
  `there is no .prd-review.json; run the review first`; if the file is not JSON, with
  `.prd-review.json is not valid JSON`; if it is not an object whose `ready` is `true`, with
  `the review is not ready`, followed by `: ` and its `blockers` joined by `; ` when that list is not
  empty; and if its `digest` differs from the folder's digest (FR-257), with
  `the PRD changed after its review; review it again`.
- AC-262.3 If `prd_lint.py` exits other than 0 on the PRD folder, the change command shall refuse with
  `lint exits <code>; fix it first`.
- AC-262.4 If the dry-run record starts `no dry run` and the last §14 row's IDs cell names a T-id whose
  test case has a level other than `unit`, the change command shall refuse with
  `the change adds or revises a non-unit test (<T-ids>) and has no dry-run record`, the T-ids joined by
  `, `; a T-id with no test case does not count.
- AC-262.5 If no §14 row's version has a major number of 1 or more, the change command shall refuse with
  `a first approval is authoring's, not a change's`.
- AC-262.6 If the last §14 row's Change cell does not end `; pending`, the change command shall refuse
  with `the last §14 row is not recorded and pending; run record first`.
- AC-262.7 If git lists `CLAUDE.md` at the repository root as changed, does not ignore it, and the file
  is anything other than `HEAD`'s `CLAUDE.md` with the managed block `prd_block.py` renders for the
  working PRD, the change command shall refuse with
  `CLAUDE.md has uncommitted changes; commit or set them aside first`.
- AC-262.8 The change command shall run the checks of AC-262.1 to AC-262.7, AC-262.11 and AC-262.12 in that order
  before it writes anything, so that a refusal (exit 1) leaves every file, the verdict included, as it was.
- AC-262.9 The change command shall read a dry-run record that starts `no dry run` in any letter case
  (`No dry run (unit only)`) as AC-262.4's record with no dry run.
- AC-262.10 If the verdict's `blockers` is a string, the change command shall refuse with
  `the review is not ready: <blockers>`, the string written whole.
- AC-262.11 If git lists a generated CI file (`.github/workflows/prd-toolkit.yml` or
  `.gitlab/prd-toolkit.yml` at the repository root) as changed, staged or not, and does not ignore it,
  the change command shall refuse with `<file> has uncommitted changes; commit or set them aside first`,
  `<file>` that path, the GitHub file first.
- AC-262.12 If the verdict holds a `base` that is not a string naming a commit, the change command shall refuse with
  `the review's base <base> names no commit; review it again`, `<base>` the string, or the value as JSON writes it
  when it is not a string; and if the bump of FR-259 that compares the PRD folder with the commit the verdict's
  `base` names, or with `HEAD` when the verdict has no `base`, reports a revised block (AC-259.11), with
  AC-260.11's message.
Errors: -
Edge cases: a CLAUDE.md that git ignores is neither checked nor staged → AC-262.7, AC-263.3; a deleted CLAUDE.md counts as an uncommitted change → AC-262.7; a CI file that does not exist is not changed → AC-262.11; the changing-prds skill writes the verdict's `base` as the commit its `bump --base HEAD` read, so an approval of a change committed before `approve` still compares it with the commit before the change (E-193) → AC-262.12; a block revised after `record` ran is refused here → AC-262.12
Tests: T-262.1 [integration], T-262.2 [integration], T-262.3 [integration], T-262.4 [integration], T-262.5 [integration], T-262.6 [integration], T-262.7 [integration], T-262.8 [integration], T-262.9 [integration], T-262.10 [integration], T-262.11 [integration], T-262.12 [integration], T-262.13 [integration], T-262.14 [integration], T-262.15 [integration], T-262.16 [integration]  (test-cases/change.yaml)
Traces: cli:prd_change

### FR-263 The approval commit
Status: verified
Source: prd-toolkit/scripts/prdlint/change_approve.py:258 @ec2b79e1
Acceptance (EARS):
- AC-263.1 When `prd change approve <prd_dir> --reply <reply> --dry-run <record>` passes every check of
  FR-262, the change command shall replace the last §14 row's trailing `; pending` with
  `; <record, stripped>`, set the frontmatter `status:` line to `status: Approved`, run `prd_block.py`
  on the folder, commit, delete `.prd-review.json`, print the one stdout line
  `approved <the PRD folder's name> <version> <the commit's short SHA>` and exit 0; with `--json`, the
  one line `{"interface": 1, "kind": "change.approve", "commit": <the full SHA>}`.
- AC-263.2 The change command shall commit with the message
  `docs(prd): approve <the PRD folder's name> <the row's version>`, an empty line,
  `Reply: "<reply>"`, `Dry run: <record, stripped>`, an empty line and the trailer
  `Refs: none (no behaviour change)`, or `Refs: <refs>` when `--refs` is given and not empty, with a
  space put before each reply line that starts `Refs:`.
- AC-263.3 The change command shall commit the PRD folder without `.prd-review.json`; the
  `README.md` beside the folder when the folder's parent is named `prd`, the file exists and git does
  not ignore it; `CLAUDE.md` when `prd_block.py` changed its bytes or it held only that block's change,
  and git does not ignore it; and, for a change that moved a pack's version, every file under
  `.prd-toolkit/packs/<name>/` and `.prd-toolkit/pack-sources.json` that exists and git does not
  ignore; each CI file AC-263.6 rewrote; and leave no other path staged.
- AC-263.4 If `--refs` holds a newline or a carriage return, the change command shall print the one
  stderr line `approve: --refs must be one line` and exit 2.
- AC-263.5 If `git add` or `git commit` fails, the change command shall unstage the paths it named, put
  back `prd.md`, `CLAUDE.md`, the READMEs and the CI files it wrote as they were, removing each of them that the run
  created, keep `.prd-review.json`, and refuse
  with `git add failed: <git's message>` or `git commit failed: <git's message>`, git's message being its
  stderr stripped, or for `git commit` its stdout stripped when its stderr is empty.
- AC-263.6 When `prd change approve` passes every check of FR-262 and, after it writes `prd.md`, a
  generated CI file that exists and git does not ignore (`.github/workflows/prd-toolkit.yml` for
  `--github`, `.gitlab/prd-toolkit.yml` for `--gitlab`, the GitHub file first) differs from the text
  `prd_hooks.py ci --<forge> <prd_dir>` would write now (FR-113), the change command shall rewrite that
  file with that text, as `ci --<forge> --force` does (AC-113.2), before it commits; a CI file that does
  not exist, or already holds that text, it shall leave as it is. It prints no line for a rewrite.
- AC-263.7 Where the PRD is format 2, the change command shall name the last §14 row's change number (its
  Change no. cell, `CH-nnn`) in place of the version, in AC-263.1's stdout line
  (`approved <the PRD folder's name> <CH-nnn> <the commit's short SHA>`) and in AC-263.2's first message line
  (`docs(prd): approve <the PRD folder's name> <CH-nnn>`), since the row's Version cell holds a level until
  the change lands (FR-514, FR-515).
Errors: -
Edge cases: the commit runs the repository's hooks; it never passes `--no-verify` → AC-263.5; the gate inbox's approve runs this same command → AC-263.1; approve never creates a CI file the repository does not have → AC-263.6; a rewritten CI file is what the merge gate's `hooks check --ci` compares (AC-068.5), so the approval commit leaves it current → AC-263.6
Tests: T-263.1 [integration], T-263.2 [integration], T-263.3 [integration], T-263.4 [integration], T-263.5 [integration], T-263.6 [integration], T-263.7 [integration], T-263.8 [integration], T-263.9 [integration], T-263.10 [integration], T-263.11 [integration], T-263.12 [integration]  (test-cases/change.yaml)
Traces: cli:prd_change

### FR-509 Claim IDs on the ID ledger
Status: verified
Source: prd-toolkit/scripts/prdlint/change.py:1122 @ec2b79e1
Flow: 1. check every kind → 2. read the ID ledger's tip (FR-510) → 3. number each ID one above the ID ledger and the
      working tree → 4. append one line per ID in one commit on that tip → 5. publish it (FR-510) → 6. print the IDs
Acceptance (EARS):
- AC-509.1 When `prd change ids claim <prd_dir> <kind> [<kind> …]` is run on a format-2 PRD, the change command
  shall claim one ID for each `<kind>`, in the order given, `<kind>` being `FR`, `NFR`, `UJ`, `S`, `P`, `A`, `CS`,
  `E`, `AC-<nnn>` or `T-<nnn>`; print each claimed ID on its own stdout line in that order; and exit 0; with
  `--json`, the one line `{"interface": 1, "kind": "change.ids", "claimed": [<the IDs, in that order>]}`.
- AC-509.2 The change command shall give a claimed ID the number one above the higher of the highest number of its
  sequence that a line of the ID ledger names and the highest number of that sequence AC-509.3 finds in the working
  tree, each kind of AC-509.1 being one sequence except FR and NFR, which share one, and the AC numbers and the T
  numbers of each block `<nnn>` being a sequence of their own; a kind given more than once in one run takes
  consecutive numbers. It shall write FR, NFR, E and CS IDs with at least three digits, UJ, S, P and A IDs with at
  least two, and `AC-<nnn>.<n>` and `T-<nnn>.<n>` with `<nnn>` in three digits.
- AC-509.3 The change command shall find the working tree's highest number of a sequence as follows: FR, NFR, UJ,
  `AC-<nnn>` and `T-<nnn>` as `ids next` counts them (AC-256.1 to AC-256.4), S and P as AC-054.1 and AC-054.2 count
  them, E from the `### E-nnn` entry headings of `errors.md`, A from the `A-nn` IDs of §12's rows and of the
  `[ASSUMPTION A-nn:` markers in the PRD folder's files, and CS from the files `changes/CS-nnn.md`; and 0 for a sequence it finds no number of.
- AC-509.4 The change command shall add the claimed IDs to the ID ledger as one commit whose parent is the ID ledger's
  tip, whose message is `ids: claim <the IDs joined by ", "> [skip ci]`, whose author and committer are
  `prd-toolkit <prd-toolkit@invalid>`, or the repository's git identity (`user.name`, `user.email`) where the setting
  `PRD_IDS_IDENTITY` is `repository`, and whose tree is the tip's tree with one line appended to
  `<PRD folder name>.ids` per claimed ID, in claim order: `<ID> <YYYY-MM-DD> claim`, the date today's local date;
  every other file of the tree staying as it was, `README.md` aside (AC-562.1). `ids claim` takes no `--title`,
  and a run that gives one is a usage error (exit 2) that claims nothing.
- AC-509.5 The change command shall make a claim without writing any file of the working tree, without changing
  the index, and without moving `HEAD`.
- AC-509.6 If a `<kind>` is none of AC-509.1's, the change command shall refuse with
  `unknown kind <kind>; use FR, NFR, UJ, S, P, A, CS, E, AC-<nnn> or T-<nnn>`, and if a `<kind>` is `AC-<nnn>` or
  `T-<nnn>` and the working tree holds no FR or NFR block numbered `<nnn>`, with
  `no block FR-<nnn> or NFR-<nnn>`; it shall check every `<kind>` before it claims any, so that a refusal claims
  none of them.
- AC-509.7 If `ids claim` is run on a PRD that is not a format-2 PRD, the change command shall refuse with
  `ids claim needs a format-2 PRD; <PRD folder name> is format <n>`, and if `ids next` is run on a PRD whose format
  is none of 1, 2 and 3, with `ids next reads formats 1, 2 and 3; <PRD folder name> is format <n>`, `<n>` being the
  frontmatter's `format` value, or 1 where it has none; and claim nothing.
- AC-509.8 When `prd change ids next <prd_dir> <kind>` is run on a format-2 PRD, the change command shall claim the
  ID as `ids claim <prd_dir> <kind>` does, print it on stdout as AC-256.1 to AC-256.4 and AC-054.1 and AC-054.2 print
  an ID (with `--json`, as AC-256.6 says), print the one stderr line
  `prd_change: on a format-2 PRD ids next claims the ID; use ids claim`, and exit 0.
Errors: -
Edge cases: a number used only by a line of the ID ledger, never written into the PRD, is not used again, so an
abandoned claim leaves a gap → AC-509.2; the ID ledger names IDs for several PRD folders of one repository, one
file each, and a claim touches only its own → AC-509.4; the ID ledger is pushed before any review and is never
rewritten, so a line names no branch, title or person, and the commit carries a neutral identity unless the
repository asks for its own (a host that accepts only a known committer) → AC-509.4; a detached `HEAD` writes the
same line → AC-509.4; a newer format is refused, because this toolkit cannot know how it numbers → AC-509.7; where the ID ledger is and how the commit reaches it
are FR-510's, and its refusals FR-511's; an ID ledger with no file for this PRD is seeded first (FR-512)
Tests: T-509.1 [integration], T-509.2 [integration], T-509.3 [integration], T-509.4 [integration], T-509.5 [integration], T-509.6 [integration], T-509.7 [integration], T-509.8 [integration], T-509.9 [integration], T-509.10 [integration], T-509.11 [integration], T-509.12 [integration]  (test-cases/change.yaml)
Traces: cli:prd_change; FR-054; FR-256; FR-510; FR-511; FR-512; FR-562

### FR-510 Publish a claim on the remote's ledger or the local one
Status: verified
Source: prd-toolkit/scripts/prdlint/change.py:1311 @ec2b79e1
Flow: 1. pick the remote, or none → 2. join a local ledger to the remote's (AC-510.4) → 3. read the ID ledger's tip
      → 4. make the claim's commit on it (FR-509) → 5. push it, or move the local branch, only if the tip has not
      moved → 6. on a lost race, read the tip again and number again, up to five times
Acceptance (EARS):
- AC-510.1 Where the repository has a remote, the change command shall claim on the remote that
  `git config branch.<trunk>.remote` names, `<trunk>` being the PRD's trunk (the `trunk` value of the working tree's
  `prd.md` frontmatter, or `main` where it has no `trunk` key), or, when that names none, on the remote `origin`: it shall fetch that
  remote's `refs/heads/prd-ids` by a refspec it gives on the git command line, never by the remote's configured
  fetch refspecs, make the claim's commit (AC-509.4) on the fetched tip, push the commit to that remote's
  `refs/heads/prd-ids` without force, and, once the push succeeds, set `refs/remotes/<remote>/prd-ids` to it,
  leaving the local branch `prd-ids` as it was.
- AC-510.2 If the remote rejects a push of AC-510.1 because its `prd-ids` moved after the fetch (git reports the
  ref rejected as `non-fast-forward` or `fetch first`), the change command shall fetch again, number the IDs again
  from the new tip, make the commit again and push it again, up to five pushes in one run.
- AC-510.3 Where the repository has no remote, the change command shall claim on the local branch `prd-ids`: it
  shall make the claim's commit on the branch's tip and move the branch to it only while it still points at that
  tip (`git update-ref refs/heads/prd-ids <new> <old>`), and when it no longer does, read the new tip, number the
  IDs again and try again, up to five tries in one run, so that claims made from two worktrees of one repository
  never take one number twice.
- AC-510.4 Where the repository has a remote and the local branch `prd-ids` exists, the change command shall,
  before it claims as AC-510.1 says, push the local branch to the remote's `refs/heads/prd-ids` without force when
  the remote has no `prd-ids` or its tip is an ancestor of the local one; leave the local branch out when its tip
  is the remote's or an ancestor of it; and otherwise, when neither tip is an ancestor of the other, refuse with
  `the local prd-ids <local tip, 7 hex digits> and <remote>/prd-ids <remote tip, 7 hex digits> are unrelated ledgers; join them by hand`
  and claim nothing.
Errors: -
Edge cases: a repository whose remote is added after its first claims keeps them, since the local ID ledger is pushed
before the first claim on the remote → AC-510.4; a cloud session claims by pushing a branch, which a git host's
proxy allows where it refuses tags and other refs, so the ID ledger is a branch → AC-510.1; a push carries the
commit's `[skip ci]`, so a host's CI does not run for a claim → AC-509.4; a single-branch or shallow clone, as cloud
sessions and CI often make, fetches no `prd-ids` by its configured refspecs, so the claim names its own → AC-510.1; the claim never falls back to the local
branch when the remote cannot take it (FR-511) → AC-510.1; a PRD that names `trunk: dev` claims on the remote
`branch.dev.remote` names, and one that names no trunk on the remote `branch.main.remote` names, as before the
key existed → AC-510.1; `prd error new` and `prd links changeset new` claim through this same choice → AC-510.1
Tests: T-510.1 [integration], T-510.2 [integration], T-510.3 [integration], T-510.4 [integration], T-510.5 [integration], T-510.6 [integration], T-510.7 [integration], T-510.8 [integration], T-510.9 [integration], T-510.10 [integration]  (test-cases/change.yaml)
Traces: cli:prd_change; FR-509; FR-511

### FR-511 Refuse a claim the shared ledger cannot take
Status: verified
Source: prd-toolkit/scripts/prdlint/change.py:1125 @ec2b79e1
Acceptance (EARS):
- AC-511.1 If the repository has a remote, `git config branch.<trunk>.remote` names none and no remote is named
  `origin`, the change command shall refuse the claim with
  `no remote to claim on: set branch.<trunk>.remote or add the remote origin`, `<trunk>` the PRD's trunk as
  AC-510.1 takes it (`branch.main.remote` for a PRD that names no trunk).
- AC-511.2 If git cannot read or write the chosen remote (a fetch, an `ls-remote` or a push exits other than 0
  without reporting a status for `refs/heads/prd-ids`), the change command shall refuse with
  `cannot reach the remote <remote>: <the last non-empty line of git's stderr, stripped>; retry when it is reachable`.
- AC-511.3 If the remote rejects the push for any reason other than AC-510.2's (a hook, a protected branch, a
  permission), the change command shall refuse at once, never trying again, with
  `the remote <remote> refused the claim: <reason>`, `<reason>` being the text that `git push --porcelain` gives in
  parentheses for the ref, followed, when the claim's commit carried `prd-toolkit <prd-toolkit@invalid>`, by
  `; if the host requires a known committer, set PRD_IDS_IDENTITY=repository`.
- AC-511.4 If the fifth push of AC-510.2, or the fifth try of AC-510.3, loses the race too, the change command
  shall refuse with `5 claims in a row lost the race to another claim; retry`.
- AC-511.5 When the change command refuses a claim (FR-509, FR-510 or this block), it shall write no file of the
  working tree, leave the local branch `prd-ids` where it was, and add no line of the run to the ID ledger, so that no
  ID of the refused run is ever claimed.
Errors: -
Edge cases: a remote that is unreachable is never replaced by the local branch: a number claimed there would not be
seen by another machine → AC-511.2; a ref a protected branch or a host's push rule refuses reaches the user with
the host's reason → AC-511.3; another session's claims that won the races stay on the ID ledger → AC-511.5;
`prd_error.py new` passes the reason on (AC-343.10)
Tests: T-511.1 [integration], T-511.2 [integration], T-511.3 [integration], T-511.4 [integration], T-511.5 [integration], T-511.6 [integration], T-511.7 [integration]  (test-cases/change.yaml)
Traces: cli:prd_change; FR-509; FR-510

### FR-512 Seed the ID ledger file of a PRD folder
Status: verified
Source: prd-toolkit/scripts/prdlint/change.py:1250 @ec2b79e1
Acceptance (EARS):
- AC-512.1 When the ID ledger a claim uses holds no file `<PRD folder name>.ids` (the branch `prd-ids` missing
  included), the change command shall write that file in the claim's commit as the seed lines followed by the
  claim's lines, and make that commit with no parent when the branch does not exist.
- AC-512.2 The change command shall write one seed line, `<ID> <YYYY-MM-DD> seed` with today's local date, for each
  sequence of AC-509.2 that holds a number, `<ID>` the highest ID of that sequence (for FR and NFR, the one with the
  highest number, of its own kind), in this order: UJ, FR and NFR, the AC sequences by block number, the T sequences
  by block number, E, S, P, A, CS.
- AC-512.3 The change command shall take a seed's highest numbers as AC-509.3 finds them in the PRD folder of each
  branch of the remote, after fetching every branch (`refs/heads/*`) by a refspec it gives on the git command line,
  never by the remote's configured fetch refspecs, or of each local branch where there is no remote, the branch
  `prd-ids` left out, and in the working tree, so that a number used on a branch that is not merged is never
  claimed again.
Errors: -
Edge cases: a second PRD folder of the repository gets its own file on the same branch, seeded in its first claim
→ AC-512.1; numbers are read the way the allocators read them, so an example ID in prose (the template's
`### E-001 <title>` hint) is no number of the sequence → AC-512.3; a sequence with no number gets no seed line →
AC-512.2
Tests: T-512.1 [integration], T-512.2 [integration], T-512.3 [integration], T-512.4 [integration], T-512.5 [integration]  (test-cases/change.yaml)
Traces: cli:prd_change; FR-509; FR-510

### FR-514 Record a change on a format-2 PRD under a change number
Status: verified
Source: prd-toolkit/scripts/prdlint/change.py:933 @ec2b79e1
Flow: 1. run AC-260.5's and AC-260.8's checks → 2. keep the pending row's change number, or claim one on the ID
      ledger → 3. write the row, its Version cell its level in parentheses → 4. leave the frontmatter `version:` as it is
Acceptance (EARS):
- AC-514.1 When `prd change record <prd_dir> --base <ref> --bump <level> --change <text>` is run on a format-2 PRD
  and no check of AC-260.5, AC-260.8 or AC-514.5 refuses it, the change command shall write into `prd.md` the §14
  row `| (<level>) | <CH-nnn> | <YYYY-MM-DD> | <text, stripped>; pending | <IDs> |` after the table's last row, its
  IDs cell as AC-260.2 and AC-260.9 fill it, the §11 rows as AC-260.3 rewrites them and the frontmatter `updated:`
  as today's local date; leave the frontmatter `version:` line as it is; stage nothing; print `<CH-nnn>` and that
  row on two stdout lines and exit 0; with `--json`, the one line
  `{"interface": 1, "kind": "change.record", "version": "(<level>)", "change": <CH-nnn>, "row": <row>}`.
- AC-514.2 When the last §14 row's Change cell ends `; pending` and its Change no. cell holds a change number
  `CH-nnn`, the change command shall replace that row, whatever its Version cell, and keep that change number,
  claiming none; otherwise it shall claim one change number before it writes any file.
- AC-514.3 The change command shall claim a change number as `ids claim` claims an ID (AC-509.2, AC-509.4, AC-509.5
  and FR-510 to FR-512), in a sequence CH of its own: written `CH-` and at least three digits, the working tree's
  highest number being the highest `CH-nnn` of §14's Change no. cells, and its seed line, when a seed holds one,
  following CS's (AC-512.2). If the claim refuses (FR-511), the change command shall refuse `record` with the
  claim's reason and write no file.
- AC-514.4 Where the PRD is format 2, the change command shall read a §14 row's Version, Change and IDs cells from the
  columns that the table's header row names `Version`, `Change` and `IDs`, wherever it reads them: the changelog's
  IDs cells that `ids next` and `ids claim` count (AC-256.1 to AC-256.4, AC-509.3) and the last row that `approve`
  checks (AC-262.4 to AC-262.6).
- AC-514.5 If, on a format-2 PRD, the header row of §14's table has no cell `Change no.`, the change command shall
  refuse `record` with `§14 of a format-2 PRD has no Change no. column` and write no file.
Errors: -
Edge cases: the frontmatter version stays the trunk's until `land` writes it (FR-515), so two branches never write one
version → AC-514.1; a second `record` at another level keeps the row's change number and rewrites its Version cell
→ AC-514.2; a change number that no row keeps (a change given up before approval) leaves a gap → AC-514.3; `ids
claim` and `ids next` take no kind `CH` (AC-509.6), so only `record` claims a change number → AC-514.3; on a
format-1 PRD, `record` is FR-260's → AC-260.1
Tests: T-514.1 [integration], T-514.2 [integration], T-514.3 [integration], T-514.4 [integration], T-514.5 [integration], T-514.6 [integration], T-514.7 [integration], T-514.8 [integration]  (test-cases/change.yaml)
Traces: cli:prd_change; FR-260; FR-509; FR-510; FR-511; FR-512

### FR-515 Land a change: merge the trunk and write its version
Status: verified
Source: prd-toolkit/scripts/prdlint/change.py:1695 @ec2b79e1
Flow: 1. refuse what cannot land → 2. fetch the trunk → 3. find the branch's own §14 rows; with none, say so and stop
      → 4. merge the trunk, resolving the conflicts landing expects → 5. write each own row's version, the frontmatter
      and the managed blocks, and the Deployed rows and live statuses that name an own row's change number → 6. commit
Acceptance (EARS):
- AC-515.1 When `prd change land <prd_dir>` is run on a format-2 PRD and no check of AC-515.7 refuses it, the change
  command shall take as the trunk, `<trunk>` being the PRD's trunk as AC-510.1 takes it (`main` for a PRD that names
  none), where the repository has a remote, `refs/remotes/<remote>/<trunk>` after fetching the branch `<trunk>` of
  the remote AC-510.1 picks by the refspec `+refs/heads/<trunk>:refs/remotes/<remote>/<trunk>` given on the git
  command line, never by the remote's configured fetch refspecs; and, where the repository has no remote, the local
  branch `<trunk>`.
- AC-515.2 The change command shall take as the branch's own rows each §14 body row of `HEAD`'s `prd.md` whose
  Change no. cell names a change number that no §14 row of the trunk's `prd.md` names; when there is none, it shall
  print the one stdout line `land: nothing to land`, merge nothing, write nothing and exit 0.
- AC-515.3 When the trunk is not an ancestor of `HEAD`, the change command shall merge the trunk into `HEAD` without
  committing (`git merge --no-commit --no-ff`), and shall resolve each conflict hunk of `prd.md` whose lines, on
  both sides, are all frontmatter `version:` or `updated:` lines or §14 body rows, and each conflict hunk of a
  managed block file of AC-515.4 that lies inside the block `prd_block.py` manages, by writing those parts as
  AC-515.4 says.
- AC-515.4 The change command shall write `prd.md`'s §14 body as the trunk's rows, in the trunk's order and as the trunk holds them
  (each given the Change no. cell `-` second when the trunk's table has no such column), followed by the branch's own rows
  in `HEAD`'s order; give each own row the Version cell of the trunk's frontmatter `version:` for the first and of the
  own row before it for each later one, bumped by the row's level (`major` X+1.0.0, `minor` X.Y+1.0, `patch`
  X.Y.Z+1), the level being the one its Version cell names in parentheses or, for a row whose Version cell names a
  version, the level by which that version rises from the version of the row before it in `HEAD`'s §14; write the
  frontmatter `version:` as the last own row's version and `updated:` as today's local date; and write, in each
  managed block file of AC-104.1 that exists (the repository root's `CLAUDE.md` where git does not ignore it, the
  PRD folder's `README.md`, and the parent folder's `README.md` when that parent is named `prd`), its managed block
  as `prd_block.py` renders it for the folder, creating none of them.
- AC-515.5 The change command shall then stage `prd.md` and those managed block files and commit, as the merge's commit when
  a merge is in progress, with the message `docs(prd): land <changes> as <version>`, `<changes>` the own rows' change numbers joined by
  `, ` and `<version>` the last own row's version, an empty line and the trailer `Refs: none (no behaviour change)`; print one stdout line
  `landed <CH-nnn> as <version>` per own row, in order; and exit 0; with `--json`, the one line
  `{"interface": 1, "kind": "change.land", "landed": [{"change": <CH-nnn>, "version": <version>}, …], "commit": <the full SHA, or null when it committed nothing>}`.
- AC-515.6 If the merge conflicts in any other hunk or file, the change command shall leave the merge in progress as
  git left it, write no file, and refuse with
  `the merge of <trunk ref> conflicts in <the conflicted paths from the repository root, in git's order, joined by ", ">; finish the merge, commit it and run land again`,
  `<trunk ref>` being `<remote>/<trunk>` or, where the repository has no remote, `<trunk>`.
- AC-515.7 The change command shall refuse, writing nothing and in this order: a PRD whose format is not 2
  (`land needs a format-2 PRD; <PRD folder name> is format <n>`, `<n>` as AC-509.7 gives it); a merge in progress
  (`a merge is in progress; finish it and commit it first`); a tracked path that
  `git status --porcelain --untracked-files=no` lists (`the working tree has uncommitted changes; commit or set them aside first`);
  a repository whose remotes AC-510.1 picks none of
  (`no remote to land from: set branch.<trunk>.remote or add the remote origin`); a fetch that fails
  (`cannot reach the remote <remote>: <the last non-empty line of git's stderr, stripped>; retry when it is reachable`);
  a trunk that the frontmatter names with a `trunk` key and that is missing (where the repository has a remote,
  `the trunk <trunk> is not a branch of <remote>; push it or name another trunk`; where it has none,
  `the trunk <trunk> is not a local branch; create it or name another trunk`); a trunk that holds no `prd.md` at the
  PRD folder's path, or a `main` that no `trunk` key names and that is missing
  (`<trunk ref> has no <the PRD folder from the repository root>/prd.md`, `<trunk ref>` as AC-515.6 gives it); and a
  body row of `HEAD`'s §14 that no row of the trunk's §14 equals cell for cell (the trunk's given AC-515.4's `-`) and
  whose Change no. cell names no change number
  (`§14 row <n> is not <trunk>'s and names no change number`, `<n>` its position among the body rows, from 1, and
  `<trunk>` the trunk's branch name, so `main's` for a PRD that names no trunk).
- AC-515.8 When the writes of AC-515.4 leave `prd.md` and the managed block files as they were and no merge is in progress, the
  change command shall commit nothing, print AC-515.5's lines and exit 0.
- AC-515.9 When the change command writes the own rows' versions (AC-515.4), it shall also write, in the PRD
  folder's `operations.md`, the PRD version cell of each `## Deployed` row that names an own row's change number
  as that row's version, leaving every other cell and line as it was; stage `operations.md` with `prd.md` for
  AC-515.5's commit; and count `operations.md` with `prd.md` and the managed block files in AC-515.8's comparison.
- AC-515.10 When the change command writes the own rows' versions (AC-515.4), it shall also write, in the PRD
  folder's `nfr.md` and each file `features/*.md` that exists, each line `Status: live (since <CH-nnn>)` whose
  `<CH-nnn>` is an own row's change number as `Status: live (since <that row's version>)`, and, in `prd.md`'s §11
  table, the Since cell of each row whose Status cell is `live` and whose Since cell is an own row's change number
  as that row's version, leaving every other cell and line as it was; stage each of those files it writes with
  `prd.md` for AC-515.5's commit; and count them with `prd.md`, `operations.md` and the managed block files in
  AC-515.8's comparison.
Errors: -
Edge cases: the refusals of AC-515.7 up to the remote come before the fetch, the rest after it, and AC-515.2's
`nothing to land` after them all → AC-515.7, AC-515.2; two branches landed from one base append different rows
after the same line, so whichever merges second conflicts in §14, and `land` run again gives it the next version →
AC-515.3, AC-515.4; a row landed before the trunk moved takes back its level from the versions → AC-515.4; landing
writes only what the digest leaves out (AC-257.2), so it never makes an approval stale → AC-515.4; a pending row
lands as any other → AC-515.2; the commit runs the repository's hooks and never passes `--no-verify` → AC-515.5; the
trailer is `Refs: none`, since `Refs:` takes no change number (AC-091.6) and the subject names it → AC-515.5; a
person who finishes a refused merge commits it and runs `land` again, which then finds the trunk an ancestor of `HEAD`
→ AC-515.6, AC-515.3; a second `land` with the trunk unchanged rewrites nothing → AC-515.8; a deploy made before
landing wrote the change number in its Deployed row (AC-401.5, AC-420.3), and landing writes the version there →
AC-515.9; a Deployed row that names another change's number is left as it is → AC-515.9; an `operations.md` that
conflicts in the merge is AC-515.6's refusal → AC-515.6; each managed block names the PRD's version, so a land that
writes a version leaves none of them stale for `prd hooks check` (AC-111.1) → AC-515.4; two branches landed from
one base both rewrite each managed block, so whichever merges second conflicts inside it too, and `land` run again
resolves it → AC-515.3; a managed block file that does not exist stays absent, as it is before the land →
AC-515.4; a requirement an adoption confirms on a branch is written `live (since <CH-nnn>)` before its change
lands (AC-305.10), and landing writes the version there and in its §11 row, as for a Deployed row → AC-515.10; a
`live (since <CH-nnn>)` that names another change's number, and a `removed (since <CH-nnn>)` or
`(removed in <CH-nnn>)`, which keep the change number (AC-305.7), are left as they are → AC-515.10; a
repository that integrates on `dev` and releases on `main` names `trunk: dev`, so `land` merges and numbers from
`dev`, never from the release branch, and two branches merged into `dev` before a release take consecutive
versions → AC-515.1, AC-515.4; the branch that moves `trunk:` lands against the trunk it names, since `land` reads
the working tree's `prd.md` → AC-515.1; a missing `main` that no `trunk` key names keeps the refusal it had before
the key existed → AC-515.7
Tests: T-515.1 [integration], T-515.2 [integration], T-515.3 [integration], T-515.4 [integration], T-515.5 [integration], T-515.6 [integration], T-515.7 [integration], T-515.8 [integration], T-515.9 [integration], T-515.10 [integration], T-515.11 [integration], T-515.12 [integration], T-515.13 [integration], T-515.14 [integration], T-515.15 [integration], T-515.16 [integration], T-515.17 [integration], T-515.18 [integration]  (test-cases/change.yaml)
Traces: cli:prd_change; FR-510; FR-511; FR-514; FR-401; FR-420

### FR-516 Check a range of a format-2 PRD before it merges
Status: approved
Source: prd-toolkit/scripts/prdlint/change.py:1952 @ec2b79e1
Flow: 1. read the PRD folder at both ends of the range → 2. read the ID ledger, failing closed → 3. report each
      finding of AC-516.2 to AC-516.6
Acceptance (EARS):
- AC-516.1 When `prd change check <prd_dir> <base>..<head>` is run and no check of AC-516.7 or AC-516.8 refuses it,
  the change command shall read the PRD folder at the commits `<base>` and `<head>` name, never the working tree,
  and print one stdout line per finding, `<file>:<line>: <rule>: <message>`, `<file>` relative to the PRD folder and
  `<line>` a line of `<head>`'s file, ordered as AC-516.2 to AC-516.6 and AC-516.9 list the rules and, within a rule, by file and
  line; then exit 1, or, with no finding, print nothing and exit 0; with `--json`, the one line
  `{"interface": 1, "kind": "change.check", "findings": [{"file", "line", "rule", "message"}, …]}`.
- AC-516.2 When `<base>`'s §14 body rows (each given the Change no. cell `-` second when `<base>`'s table has no such
  column) are not, cell for cell and in order, the first body rows of `<head>`'s §14, the change command shall
  report `history` at the first `<head>` row that differs, or at the last line of `<head>`'s §14 table when it holds
  fewer rows, with `§14 row <n> differs from <base>'s; landed rows are never edited or reordered`, `<n>` its
  position among the body rows from 1 and `<base>` as the range gives it.
- AC-516.3 The change command shall, for each body row of `<head>`'s §14 after the first as many as `<base>`'s §14 holds (the range's rows)
  whose Version cell is a version, report `version-order` at the row when that version
  is not the one before it bumped by exactly one level (AC-515.4's bumps), the one before it being the version of
  the last range row above it whose Version cell is a version or, when there is none, `<base>`'s frontmatter
  `version:`, with `§14 row <n>: <version> does not follow <the one before it>; each change rises one level`.
- AC-516.4 The change command shall, for each range row whose Version cell is `(patch)`, `(minor)` or `(major)`,
  report `unlanded` at the row with `§14 row <n> (<its change number>) has not landed; run prd change land`.
- AC-516.5 The change command shall, for each line of a file of the PRD folder at `<head>`, other than the frontmatter and the §14 table of
  `prd.md` and, where that folder holds a `links.md`, the files under its `changes/` and `contracts/upstream/`, that names `(since X.Y.Z)`, `(removed in X.Y.Z)` or `PRD X.Y.Z` with an X.Y.Z above `<base>`'s frontmatter
  `version:` (compared number by number), report `version-ahead` at the line, once per
  such version, with `names PRD version <X.Y.Z>, above <base>'s <its version>; name the change number until it lands`.
- AC-516.6 The change command shall, for each definition of the PRD folder at `<head>` that AC-513.1 would report `id-claimed` at, with the ID
  ledger AC-516.7 reads in place of the ref AC-513.1 names, report `id-unclaimed` at that
  definition with AC-513.1's message.
- AC-516.7 The change command shall, before it reports any finding, read the ID ledger, where the repository has a
  remote, from the remote AC-510.1 picks for the trunk that `<head>`'s `prd.md` names (`main` where its frontmatter
  has no `trunk` key), fetching its `refs/heads/prd-ids` by a refspec it gives on the git command
  line, and, where the repository has no remote, from the local branch `prd-ids`; and it shall fail closed,
  refusing, with no finding printed, a repository whose remotes AC-510.1 picks none of
  (`no remote to check against: set branch.<trunk>.remote or add the remote origin`, `<trunk>` that trunk), a fetch that fails, a remote
  with no `prd-ids` included
  (`cannot fetch the ID ledger from <remote>: <the last non-empty line of git's stderr, stripped>; check fails closed`),
  and an ID ledger with no file `<PRD folder name>.ids`, a repository with no branch `prd-ids` included
  (`the ID ledger holds no <PRD folder name>.ids; check fails closed`).
- AC-516.8 The change command shall check, before AC-516.7, that the range is two refs joined by `..`, each naming a
  commit that holds `prd.md` at the PRD folder's path, and otherwise print the one stderr line
  `check: <range> does not name two commits that hold <the PRD folder from the repository root>/prd.md` and exit 2;
  and then that `<head>`'s `prd.md` is format 2, and otherwise refuse with
  `check needs a format-2 PRD; <PRD folder name> is format <n> at <head>`, `<n>` as AC-509.7 gives it.
- AC-516.9 The change command shall, for each block AC-259.11 would report as a revised block with the PRD folder at
  `<base>` as the base and the folder at `<head>` as the working tree, report `revised-status` at the block's
  `Status:` line in `<head>` with `<ID> is revised and still <status>; set its Status: to approved`, `<status>` as
  AC-259.11 gives it, unless the block's `Status:` line reads `approved` in the PRD folder at a commit that
  `git rev-list <base>..<head>` lists.
Errors: -
Edge cases: the generated CI runs it on every pull or merge request of a format-2 PRD (AC-114.4), and its
`unlanded` finding keeps a change from merging before it lands → AC-516.4; lint never fetches, so its
`id-claimed` finding is a `warn` (FR-513), and this finding makes it fail where the ledger is fetched → AC-516.6; a fork
cannot claim on the upstream's ID ledger, so it fails every fork pull request that adds an ID, a known limit →
AC-516.6; a block's `Status: live (since X.Y.Z)` is written on the trunk after a deploy, so a branch names the trunk's version
there or one below it, and a block a branch makes live before its change lands names the change number,
`live (since <CH-nnn>)`, which landing writes as the version (AC-515.10) → AC-516.5; a change-set record's log and an
upstream's snapshot name other PRDs' versions, which say nothing of this PRD's, so where the PRD has links.md no line of either
is reported, even one that names a version of this PRD, and where it has none both are read as any other file (E-216) → AC-516.5; a base that is format 1 is the migrating change's own, whose rows take `-` →
AC-516.2; a branch that approves a change and then builds it reads `approved` at the approval commit, so the
blocks its own build took back to `verified` are no finding (E-193) → AC-516.9; a block that read `approved` in the
range and was revised again after it was built is not reported here, a known limit, and `record` and `approve`
refuse that later change → AC-516.9
Tests: T-516.1 [integration], T-516.2 [integration], T-516.3 [integration], T-516.4 [integration], T-516.5 [integration], T-516.6 [integration], T-516.7 [integration], T-516.8 [integration], T-516.9 [integration], T-516.10 [integration], T-516.11 [integration], T-516.12 [integration], T-516.13 [integration], T-516.14 [integration], T-516.15 [integration]  (test-cases/change.yaml)
Traces: cli:prd_change; FR-510; FR-511; FR-513

### FR-517 Move a format-1 PRD to format 2
Status: verified
Source: prd-toolkit/scripts/prdlint/change.py:2087 @ac764ab4
Flow: 1. refuse what cannot move → 2. warn of each branch that changes the PRD folder → 3. write `format: 2`, the
      Change no. column and, given `--trunk`, the `trunk:` line → 4. record the move as a patch under the first change
      number (FR-514)
Acceptance (EARS):
- AC-517.1 When `prd change migrate <prd_dir>` is run on a format-1 PRD and no check of AC-517.3 refuses it, the
  change command shall write the frontmatter line `format: 2` in place of a `format: 1` line or, where there is
  none, directly after the `version:` line; write §14's header row as `| Version | Change no. | Date | Change | IDs |`
  and its separator row as `|---|---|---|---|---|`; give every §14 body row the cell `-` second; then record the move
  as `prd change record <prd_dir> --base HEAD --bump patch --change 'format: 2 (prd-toolkit <release>)'` records on a
  format-2 PRD (FR-514), `<release>` being the `version` of the toolkit's `.claude-plugin/plugin.json` when it runs
  from the plugin, or the line of `.prd-toolkit/VERSION` when it runs from a vendored copy; print what `record`
  prints; and stage and commit nothing.
- AC-517.2 The change command shall, before it writes, print on stderr, for each branch other than the trunk whose PRD
  folder differs from the trunk's, in the order of their names,
  `migrate: <branch> changes <the PRD folder from the repository root>; land it before the first format-2 change`,
  and go on; the branches being, where the repository has a remote, those of the remote AC-510.1 picks, fetched by
  the refspec `refs/heads/*` as AC-512.3 fetches them, with the trunk its branch of that name, and, where it has none,
  the local branches, with the trunk the local branch of that name; the trunk being the branch `--trunk` names or,
  without `--trunk`, the PRD's trunk as AC-510.1 takes it; `prd-ids`, the ID ledger, is left out either way, and
  where neither `--trunk` nor a `trunk` key names the trunk and there is no branch `main`, the change command shall
  print no such line.
- AC-517.3 The change command shall refuse, in this order and writing nothing: a PRD that is already format 2
  (`<PRD folder name> is already format 2`); a PRD of any other format but 1
  (`migrate moves a format-1 PRD; <PRD folder name> is format <n>`); a path of the PRD folder that
  `git status --porcelain --untracked-files=all` lists (AC-261.2's refusal); a §14 with no table
  (`§14 has no changelog table`); a §14 whose header row is not `| Version | Date | Change | IDs |`
  (`§14's header is not | Version | Date | Change | IDs |`); and a fetch of AC-517.2 that fails
  (`cannot reach the remote <remote>: <the last non-empty line of git's stderr, stripped>; retry when it is reachable`).
  Where AC-510.1 picks no remote, it warns of no branch, and the claim refuses (AC-511.1) as AC-517.4 says.
- AC-517.4 If the record refuses after the edits (a refused claim, AC-514.3), the change command shall put back every
  file it edited byte for byte and refuse with the record's reason.
- AC-517.5 When `prd change migrate <prd_dir> --trunk <branch>` is run on a format-1 PRD and no check of AC-517.3,
  AC-517.6 or AC-517.7 refuses it, the change command shall do what AC-517.1 says and also write the frontmatter
  line `trunk: <branch>` in place of the frontmatter's `trunk:` line or, where there is none, directly after the
  `format: 2` line, before it records the move; without `--trunk` it shall write no `trunk:` line and leave one
  the frontmatter holds as it is.
- AC-517.6 If the value of `--trunk` is `prd-ids`, or one for which `git check-ref-format --branch <value>` exits
  with a status other than 0, the change command shall print the one stderr line
  `migrate: --trunk <value> is not a branch a PRD can name as its trunk` and exit 2, before any check of AC-517.3
  and writing no file.
- AC-517.7 If `--trunk` or the frontmatter's `trunk` key names the trunk and that branch is missing, the change
  command shall refuse after the checks of AC-517.3, printing no line of AC-517.2 and writing nothing: where the
  repository has a remote, when the remote AC-510.1 picks for that trunk has no branch of that name, with
  `the trunk <trunk> is not a branch of <remote>; push it or name another trunk`; and where it has none, when
  there is no local branch of that name, with `the trunk <trunk> is not a local branch; create it or name another trunk`.
Errors: -
Edge cases: the claim of the first change number seeds the ID ledger when it holds no file for the folder
(AC-512.1) → AC-517.1; the move is a patch, approved as any change and merged through `land`, so the first change
after it takes the new path end to end → AC-517.1; its IDs cell is `-`, since the move names no requirement →
AC-517.1; a branch the stderr line names still carries an old-style pending version, which it can renumber only while
the trunk is format 1, so it lands first → AC-517.2; the stderr line never blocks → AC-517.2; a repository with no
`main` moves to format 2 in one step with `--trunk <branch>`, and lands against that branch → AC-517.5; `--trunk`
sets the key only at migration: `migrate` refuses a format-2 PRD (AC-517.3), and moving `trunk:` there is a PRD
change like any other → AC-517.5; `--trunk main` writes `trunk: main` → AC-517.5; a format-1 PRD that already holds
a `trunk:` line keeps it without `--trunk`, and it is then the trunk of AC-517.2 and AC-517.7 → AC-517.5; the
claim of the first change number goes to the remote of the trunk the edited `prd.md` names (AC-510.1) → AC-517.5;
a PRD that names no trunk, in a repository with no `main`, moves as it did before the key existed, with no stderr
line, and cannot land until its `prd.md` names its trunk (AC-515.7) → AC-517.2; `HEAD`, `a b` and `main..x` are
refused by git as branch names → AC-517.6; where the remotes are none AC-510.1 picks, no trunk is looked for and
the claim refuses (AC-517.3) → AC-517.7
Tests: T-517.1 [integration], T-517.2 [integration], T-517.3 [integration], T-517.4 [integration], T-517.5 [integration], T-517.6 [integration], T-517.7 [integration], T-517.8 [integration]  (test-cases/change.yaml)
Traces: cli:prd_change; FR-512; FR-514

### FR-561 Note a renumbered block in the changelog row
Status: verified
Source: prd-toolkit/scripts/prdlint/change.py:869 @ec2b79e1
Flow: 1. run AC-260.5's and AC-260.8's checks → 2. check each `--renumbered <old>=<new>` pair → 3. write the row
      as FR-260 or FR-514 writes it, its IDs cell ending in one `renumbered <old> -> <new>` per pair
Acceptance (EARS):
- AC-561.1 When `prd change record <prd_dir> --base <ref> --bump <level> --change <text>` is given one or more
  `--renumbered <old>=<new>` arguments and no check of AC-260.5, AC-260.8, AC-514.5 or AC-561.2 refuses it, the
  change command shall write the §14 row as AC-260.1 writes it on a format-1 PRD and AC-514.1 on a format-2 PRD,
  its IDs cell being the IDs AC-260.2 and AC-260.9 give followed by `, renumbered <old> -> <new>` for each
  distinct pair, ordered by the number of `<new>`, and print that row as those ACs print it.
- AC-561.2 If a pair's `<old>` names no FR or NFR block of the base's PRD, the change command shall refuse
  `record` with `renumbered <old>: no block at the base`; else if its `<new>` names no block that a bump item
  of FR-259 names as a new block, with `renumbered <new>: not a block this change adds`; each writing no file,
  claiming no change number and exiting 1, the pairs checked in the order given.
- AC-561.3 If a `--renumbered` value is not `<old>=<new>` with `<old>` and `<new>` two different IDs, each
  `FR-nnn` or `NFR-nnn`, the change command shall print on stderr
  `record: --renumbered <value> is not <old>=<new> with two different FR or NFR IDs` and exit 2, writing no
  file.
Errors: -
Edge cases: the old ID stays in use when another block holds it (the collision the renumbering mends), so the
check reads only that the base defines it → AC-561.2; a pair given twice is written once → AC-561.1; a second
`record` replaces the pending row (AC-260.4, AC-260.10, AC-514.2) and writes only the pairs that run gives →
AC-561.1; a UJ has no T-ids, so no test cites it and a renumbered UJ needs no note → AC-561.3; the note names
blocks, never T-ids: a renumbered block's T-ids keep their suffix (`T-060.3` becomes `T-072.3`) → AC-561.1
Tests: T-561.1 [integration], T-561.2 [integration], T-561.3 [integration], T-561.4 [integration], T-561.5 [integration]  (test-cases/change.yaml)
Traces: cli:prd_change; FR-260; FR-514

### FR-562 Keep a README on the ID ledger
Status: verified
Source: prd-toolkit/scripts/prdlint/change.py:1111 @ec2b79e1
Flow: 1. read the ledger README template → 2. make the claim's commit (AC-509.4) with `README.md` beside the `.ids`
      files holding the template → 3. publish it (FR-510)
Acceptance (EARS):
- AC-562.1 When the change command makes a claim's commit (AC-509.4), a seed's commit (AC-512.1) included, it shall
  give the commit's tree, at its root beside the `.ids` files, the file `README.md` holding the ledger README
  template byte for byte, whether the tip's tree holds no `README.md` or one with any other content.
- AC-562.2 The change command shall read the ledger README template from `templates/ledger-readme.md` in the folder
  that holds the running `prd_change.py`, as a vendored copy holds it (`.prd-toolkit/templates/ledger-readme.md`),
  or, where that folder holds none, from `templates/ledger-readme.md` in that folder's parent, as the plugin holds
  it (`prd-toolkit/templates/ledger-readme.md`); and where neither file exists, it shall leave `README.md` as the
  tip's tree holds it, absent included, and claim as AC-509.4 says.
- AC-562.3 The change command shall take the numbers a line of the ID ledger names (AC-509.2) from the
  `<PRD folder name>.ids` files alone, so that no text of the ledger's `README.md` changes an ID a claim gives.
- AC-562.4 The ledger README template, `prd-toolkit/templates/ledger-readme.md`, shall hold the texts
  `cannot reach the remote`, `refused the claim`, `PRD_IDS_IDENTITY=repository`,
  `5 claims in a row lost the race to another claim; retry`, `are unrelated ledgers; join them by hand` and
  `no remote to claim on`; the commands `prd change ids claim`, `prd error new`, `prd change record`,
  `prd links changeset` and `prd change land`; and the text `[skip ci]`; and no date, that is no text of four
  digits, a hyphen, two digits, a hyphen and two digits.
Errors: -
Edge cases: a person who finds the branch `prd-ids` on a git host reads what it is, why it is never merged, rebased,
force-pushed, deleted or edited, and how IDs are claimed, from the README the host shows → AC-562.1; a toolkit release
that changes the template reaches a repository at its next claim, with no extra commit or command → AC-562.1; a
README edited by hand is replaced at the next claim, and the template says so → AC-562.1; a README that already
holds the template keeps its blob, so the claim's commit changes only the `.ids` file → AC-562.1; a local-only ledger
(AC-510.3) gets the README the same way → AC-562.1; the template names no project, branch or person, since the
ledger is public and never rewritten, so its blob is the same in every repository → AC-562.4; an ID written in the
README (an example) is never counted → AC-562.3; lint's unclaimed-ID rule (FR-513) and `check` (FR-516) read the
`.ids` file of their own PRD folder by name, so the README changes no finding of theirs → AC-562.3
Tests: T-562.1 [integration], T-562.2 [integration], T-562.3 [integration], T-562.4 [integration], T-562.5 [integration], T-562.6 [integration], T-562.7 [integration], T-562.8 [integration], T-562.9 [unit]  (test-cases/change.yaml)
Traces: cli:prd_change; FR-509; FR-510; FR-512

### FR-568 Read a format-3 PRD as a format-2 PRD
Status: verified
Source: prd-toolkit/scripts/prdlint/model.py:297 @1c4b3fdf
Flow: 1. a command reads `format` from prd.md's frontmatter → 2. `3` is read as `2` wherever a requirement names a
      format-2 PRD → 3. a message that prints the format prints `3`
Acceptance (EARS):
- AC-568.1 Where prd.md's frontmatter holds `format: 3`, every toolkit command shall act as it acts on the same
  folder with `format: 2` in that line's place, except as AC-568.2 says.
- AC-568.2 If `prd change migrate` is run on a PRD whose frontmatter holds `format: 3`, the change command shall
  refuse with `migrate moves a format-1 PRD; <PRD folder name> is format 3`, writing nothing.
Errors: -
Edge cases: format 3 is format 2 with grammar an older toolkit does not know, so an older toolkit reports the one
finding of AC-020.8 and stops, where it would otherwise report that grammar as faults → AC-568.1; nothing a
format-2 PRD may hold is refused in a format-3 PRD → AC-568.1; the claim of an ID, a change number or an error
number, the level in a new §14 row and the landing of a change are those of format 2 → AC-568.1; to `migrate` a
format-3 PRD is not one that is already format 2, and its message names the format the frontmatter holds →
AC-568.2; a format above 3 is refused by lint (AC-020.8) and by `ids next` (AC-509.7)
Tests: T-568.1 [integration], T-568.2 [integration], T-568.3 [integration], T-568.4 [integration], T-568.5 [integration], T-568.6 [unit]  (test-cases/change.yaml)
Traces: cli:prd_change; FR-020; FR-509; FR-514; FR-515; FR-517
