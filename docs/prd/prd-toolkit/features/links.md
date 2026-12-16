<!-- Format: references/prd-format.md, "Requirement blocks". -->

# links: linked PRDs, their snapshots, checks and change-set records

### FR-432 Report every outcome as an exit code and one stderr line
Status: live (since 20.5.0)
Source: prd-toolkit/scripts/prd_links.py:88 @24731a57
  prd-toolkit/scripts/prd_links.py:146 @24731a57
Acceptance (EARS):
- AC-432.1 When it is run with no command, the links command shall print its usage and the line `prd_links: give a command`
  on stderr and exit 2; when it is run as `changeset` with no action, it shall print its usage and `prd_links: changeset: give new, set, approve, stop, log, close or abandon`
  on stderr and exit 2.
- AC-432.2 If its arguments do not parse, the links command shall print nothing on stdout and exit 2; when it is
  given `-h` or `--help`, it shall print its help on stdout and exit 0.
- AC-432.3 If the PRD folder cannot be loaded, the links command shall print `prd_links: <the loader's message>` on
  stderr and exit 2; if the folder's prd.md still holds the adoption map in section 8, it shall print `prd_links: <folder>/prd.md: <the loader's unmigrated message>`
  on stderr and exit 2.
- AC-432.4 When a command refuses, the links command shall print `refused: <why>` on stderr, print nothing on
  stdout and exit 1.
- AC-432.5 If an argument is malformed, the links command shall print `prd_links: <why>` on stderr, print nothing
  on stdout and exit 2.
- AC-432.6 If a command raises any other error, the links command shall print `prd_links: internal error: <exception type>: <message>`
  on stderr and exit 2.
Errors: -
Edge cases: a missing Python package is the lint-cli area's (deps.require) → AC-432.3
Tests: T-432.1 [integration], T-432.2 [integration], T-432.3 [integration], T-432.4 [integration], T-432.5 [integration], T-432.6 [integration]  (test-cases/links.yaml)
Traces: cli:prd_links

### FR-433 Bound every git call and keep it from prompting
Status: verified
Source: prd-toolkit/scripts/prdlint/links.py:64 @f5edc52a
  prd-toolkit/scripts/prdlint/links.py:56 @24731a57
Acceptance (EARS):
- AC-433.1 The links command shall run every git call with `GIT_TERMINAL_PROMPT=0` and `GIT_OPTIONAL_LOCKS=0`, and
  with `GIT_SSH_COMMAND=ssh -o BatchMode=yes` unless the caller's environment sets `GIT_SSH_COMMAND`, whose value it
  then keeps.
- AC-433.2 If a git call runs longer than `PRD_LINKS_TIMEOUT` seconds, the links command shall kill the call's
  process group and take the location it was reading as unreachable, with a reason that ends `git <git subcommand> timed out after <N> s`,
  `<N>` the limit in Python's `g` format.
- AC-433.3 Where `PRD_LINKS_TIMEOUT` is unset, empty, not a number or not a number above 0, the links command shall use a
  limit of 60 seconds.
- AC-433.4 If git cannot start, the links command shall print `prd_links: git cannot run: <the OS error>` on stderr
  and exit 2.
Errors: -
Edge cases: a value of 0 or below means 60, the owner's answer to Q-76 (2026-12-06) → AC-433.3
Tests: T-433.1 [integration], T-433.2 [integration], T-433.4 [integration], T-433.5 [integration], T-433.6 [unit], T-433.7 [integration]  (test-cases/links.yaml)
Traces: cli:prd_links; PRD_LINKS_TIMEOUT (contracts/config.yaml)

### FR-434 Read a Location cell
Status: live (since 20.5.0)
Source: prd-toolkit/scripts/prdlint/links.py:120 @24731a57
Acceptance (EARS):
- AC-434.1 When a Location's backticked text starts with `<scheme>://` (a letter, then letters, digits, `+`, `.` or
  `-`) or with `<user>@<host>:`, the links command shall read it as a git URL, the URL being the text before its
  first `#` and the PRD folder the text after it with blanks and `/` removed at both ends; it shall read any other
  backticked text as a path.
- AC-434.2 If a Location is not one backticked span whose text starts with a character other than a blank, or is a
  git URL whose PRD folder is empty, the links command shall reject it with `<cell>: location must be a backticked path or a backticked <git URL>#<folder>`,
  `<cell>` written as Python's repr of the cell.
- AC-434.3 When `add` or `changeset new --member` is given a location without backticks, the links command shall
  read it as that text in backticks, and a location given in backticks as it is.
Errors: -
Edge cases: in check and impact a malformed row is an unreachable side → AC-444.3, AC-449.2
Tests: T-434.1 [integration], T-434.2 [integration], T-434.3 [integration]  (test-cases/links.yaml)
Traces: cli:prd_links

### FR-435 Find the PRD at a path location
Status: live (since 20.5.0)
Source: prd-toolkit/scripts/prdlint/links.py:271 @24731a57
  prd-toolkit/scripts/prdlint/links.py:100 @24731a57
Acceptance (EARS):
- AC-435.1 The links command shall resolve a path Location against the root of the git checkout that holds the PRD
  folder, as `git rev-parse --show-toplevel` prints it (in a linked worktree, that worktree's own root), or against
  the PRD folder itself when git finds no checkout, with symbolic links resolved.
- AC-435.2 If the resolved path is not a directory, the links command shall take the location as unreachable with
  the reason `<cell> is unreachable: no directory <resolved path>`.
- AC-435.3 Where a row names the PRD it expects, the links command shall take `docs/prd/<name>` of that repository
  when its working-tree prd.md says `prd: <name>`, and otherwise refuse with `<cell> holds PRD <the slugs found, sorted, joined by ", ">, not <name>`
  (`(none)` for a prd.md with no `prd:`), or with `<cell> holds no PRD` when no `docs/prd/*/prd.md` exists there.
- AC-435.4 Where no PRD is expected (`add`, `changeset new`), the links command shall take the one folder under
  `docs/prd/` that holds a prd.md, and refuse with `<cell> holds no PRD` when there is none and with `<cell> holds PRDs <slugs, sorted, joined by ", ">; a path location names a repository with one PRD`
  when there are several.
Errors: -
Edge cases: in a linked worktree a relative Location resolves against that worktree's root, not the main checkout's → AC-435.1
Tests: T-435.1 [integration], T-435.2 [integration], T-435.3 [integration], T-435.4 [integration], T-435.5 [integration], T-435.6 [integration]  (test-cases/links.yaml)
Traces: cli:prd_links

### FR-436 Read a URL location through the cache
Status: live (since 20.5.0)
Source: prd-toolkit/scripts/prdlint/links.py:142 @24731a57
  prd-toolkit/scripts/prdlint/links.py:136 @24731a57
Acceptance (EARS):
- AC-436.1 When a Location is a git URL, the links command shall read it from a bare partial clone
  (`--filter=blob:none`) at `<cache>/prd-toolkit/links/<the first 16 hex digits of the URL's SHA-256>`, `<cache>`
  being `XDG_CACHE_HOME` when that is an absolute path and `~/.cache` otherwise; it shall clone it on first use and,
  on each later use, fetch every branch and tag into it, pruned.
- AC-436.2 If the clone or the fetch fails, the links command shall take the location as unreachable with the
  reason `<cell> is unreachable: git <clone or fetch>: <git's last stderr line>` (or the FR-433 timeout reason), and
  leave no clone at the cache path.
- AC-436.3 The links command shall read a URL location's PRD from `<folder>/prd.md` on its default branch, and
  refuse with `<cell> holds no PRD` when that file is absent there and with `<cell> holds PRD <slug or (none)>, not <name>`
  when the row expects another slug.
Errors: -
Edge cases: a relative XDG_CACHE_HOME is ignored → AC-436.1
Tests: T-436.1 [integration], T-436.2 [integration], T-436.3 [integration], T-436.4 [integration]  (test-cases/links.yaml)
Traces: cli:prd_links; XDG_CACHE_HOME (contracts/config.yaml)

### FR-437 Read the other repository at its default branch
Status: live (since 20.5.0)
Source: prd-toolkit/scripts/prdlint/links.py:187 @24731a57
  prd-toolkit/scripts/prdlint/links.py:208 @24731a57
Acceptance (EARS):
- AC-437.1 The links command shall take a repository's default branch to be the ref that `origin/HEAD` points to
  (`origin/<branch>`) when that is set, else, for a URL location, the branch its clone's HEAD names, else `main`.
- AC-437.2 If no `--ref` is given and the default branch names no commit, the links command shall report `<cell> has no ref <branch>; pass --ref <branch>`;
  if a given `--ref` names no commit, it shall report `<cell> has no ref <ref>`.
Errors: -
Edge cases: sync and changeset refuse with it; check and impact take the side as unreachable → AC-444.3, AC-449.2
Tests: T-437.1 [integration], T-437.2 [integration]  (test-cases/links.yaml)
Traces: cli:prd_links

### FR-438 Add a link to a repository on disk
Status: live (since 20.5.0)
Source: prd-toolkit/scripts/prdlint/links.py:361 @24731a57
  prd-toolkit/scripts/prdlint/links.py:310 @24731a57
Acceptance (EARS):
- AC-438.1 When `add <PRD> <location>` names a path location, the links command shall append the row `| <other> | <location> |  |  | <needs> |`
  to the Upstreams table of this PRD's links.md, `<other>` being the slug of the PRD found there and `<needs>` the
  trimmed `--needs` value (empty by default), and print `links.md: added Upstreams row <other> <location>`.
- AC-438.2 When `add` names a path location, the links command shall append the row `| <this> | <this repository's root relative to the other's, backticked> |`
  to the Consumers table of the other PRD's links.md and print `<location text, trailing / removed>/<the other PRD folder>/links.md: added Consumers row <this> <that cell>`;
  when that table already has a row `<this>`, it shall leave that file unchanged and print `<the same path>: already has a Consumers row <this>`.
- AC-438.3 Where a links.md does not exist, the links command shall start it from the skeleton `# Links`, ``, `## Upstreams`,
  ``, the Upstreams header and separator, ``, `## Consumers`, ``, the Consumers header and separator; it shall put a
  row after the last row of its section's table, and add a missing section with its table, Upstreams before `## Consumers`
  and Consumers at the end.
Errors: -
Edge cases: a URL location → AC-439.1; refusals → FR-440, AC-435.2, AC-435.4
Tests: T-438.1 [integration], T-438.2 [integration], T-438.3 [integration], T-438.4 [integration], T-438.5 [integration]  (test-cases/links.yaml)
Traces: cli:prd_links

### FR-439 Add a link to a repository known by URL
Status: live (since 20.5.0)
Source: prd-toolkit/scripts/prdlint/links.py:392 @24731a57
Acceptance (EARS):
- AC-439.1 When `add` names a git URL location, the links command shall write only this PRD's Upstreams row and
  print `<other> is not on disk: add this row to the Consumers table of its links.md (<url>#<folder>): <row>`,
  `<row>` being `| <this> | <loc> |` with `<loc>` the text `<origin>#<this PRD folder relative to its root>` in
  backticks, and `<origin>` being `git remote get-url origin` of this repository, or the text
  `<git URL of this repository>` when it has none.
Errors: -
Edge cases: -
Tests: T-439.1 [integration], T-439.2 [integration]  (test-cases/links.yaml)
Traces: cli:prd_links

### FR-440 Refuse a link that cannot be added
Status: live (since 20.5.0)
Source: prd-toolkit/scripts/prdlint/links.py:366 @24731a57
Acceptance (EARS):
- AC-440.1 If the location holds this PRD (its slug, or, for a path, this very folder), the links command shall
  refuse with `a PRD cannot link to itself` and write nothing.
- AC-440.2 If this PRD's links.md already has an Upstreams row for the other slug, the links command shall refuse
  with `links.md already has an Upstreams row '<other>'` and write nothing.
- AC-440.3 If `--needs` is not empty and is neither `verified` nor `live in ` followed by text, the links command
  shall print `prd_links: --needs '<value>': must be verified or live in <env>` on stderr, write nothing and exit 2.
Errors: -
Edge cases: -
Tests: T-440.1 [integration], T-440.2 [integration], T-440.3 [integration]  (test-cases/links.yaml)
Traces: cli:prd_links

### FR-441 Sync the cited items of an upstream
Status: live (since 20.5.0)
Source: prd-toolkit/scripts/prdlint/links.py:415 @24731a57
  prd-toolkit/scripts/prdlint/links.py:333 @24731a57
Acceptance (EARS):
- AC-441.1 When `sync <PRD> <upstream> [--ref R]` runs, the links command shall read the upstream at R (default:
  its default branch) and, for each contract file holding an item this PRD cites from it (FR-459), write
  `contracts/upstream/<upstream>/<file>` as the header line, a newline and the items (FR-443), printing `wrote contracts/upstream/<upstream>/<file>`
  for each, sorted by file name.
- AC-441.2 When it syncs, the links command shall delete every file under `contracts/upstream/<upstream>/` that it
  did not write, except files whose path there has a part starting with `.`, printing `removed contracts/upstream/<upstream>/<path>`
  for each, sorted, then remove the empty folders below it and the folder itself when empty.
- AC-441.3 When it syncs, the links command shall set the Version and Commit cells of the upstream's row to the
  upstream's `version:` and the full SHA of the commit read, keep its other cells, and print `links.md: locked <upstream> <version> at <sha> (<the ref read>)`
  after the wrote and removed lines.
- AC-441.4 When this PRD cites nothing from the upstream, the links command shall print the last line `note: nothing in this PRD cites <upstream>/; the snapshot is empty`.
Errors: -
Edge cases: refusals write nothing → FR-442
Tests: T-441.1 [integration], T-441.2 [integration], T-441.3 [integration], T-441.4 [integration]  (test-cases/links.yaml)
Traces: cli:prd_links

### FR-442 Refuse a sync and write nothing
Status: live (since 20.5.0)
Source: prd-toolkit/scripts/prdlint/links.py:418 @24731a57
  prd-toolkit/scripts/prdlint/links.py:400 @24731a57
Acceptance (EARS):
- AC-442.1 If links.md has no Upstreams row `<upstream>`, the links command shall refuse with `no Upstreams row '<upstream>'`.
- AC-442.2 If the row's Location is malformed, the links command shall refuse with `Upstreams row '<upstream>': <the AC-434.2 message>`.
- AC-442.3 If cited items are not in the upstream at the ref read, the links command shall refuse with one
  `<kind>:<name>: not in <upstream> at <ref>` per such item, sorted, joined by `; `.
- AC-442.4 If the upstream's version is not X.Y.Z, the links command shall refuse with `<upstream> at <ref> has no X.Y.Z version (found '<version>')`.
- AC-442.5 If the upstream at the commit read holds another PRD, the links command shall refuse with `<cell> holds PRD <slug or (none)>, not <upstream>`;
  if its folder holds no prd.md at that commit, with `<cell> holds no PRD at <folder> on <sha>`.
Errors: -
Edge cases: every refusal leaves links.md and the snapshot as they were; an event or job the upstream lists in contracts/asyncapi.yaml is refused as `<kind>:<name>: asyncapi items cannot be cited across repositories` → AC-442.3
Tests: T-442.1 [integration], T-442.2 [integration], T-442.3 [integration], T-442.4 [integration], T-442.5 [integration], T-442.6 [integration]  (test-cases/links.yaml)
Traces: cli:prd_links

### FR-443 What a snapshot file holds
Status: live (since 20.5.0)
Source: prd-toolkit/scripts/prdlint/snapshot.py:258 @24731a57
  prd-toolkit/scripts/prdlint/snapshot.py:307 @24731a57
Acceptance (EARS):
- AC-443.1 Where tables are cited (names matched without case), the snapshot's schema.sql shall hold each cited
  table's CREATE TABLE and COMMENT ON statements exactly as written upstream, in file order, joined by newlines, each
  with the `--` lines directly above it (no blank line between) and a `--` comment after its semicolon on the same
  line.
- AC-443.2 Where operations are cited, the snapshot's openapi.yaml shall hold the upstream's `openapi`, `info` and
  `servers` keys that exist, each cited operation under its path in `paths` or `webhooks` with that path's
  `parameters`, and `components` holding every entry reachable from them by `#/components/<section>/<name>`
  references, written as YAML in that key order.
- AC-443.3 Where events or jobs are cited, the snapshot's events.md shall hold each one's `### <name>` section of
  the upstream's events.md, from its heading to the next heading of level 1 to 3, trailing blank lines dropped, in
  file order, separated by an empty line.
- AC-443.4 Where items of an upstream custom contract type are cited, the snapshot shall hold the cited top-level
  keys of the type's first YAML-mapping file under the upstream's contracts/, in a file of that name, as YAML.
- AC-443.5 The links command shall start each snapshot file with the line `Snapshot of <upstream> <version> at <sha>, written by prd_links.py sync. Do not edit.`,
  followed on that line by ` Type: <kind>.` for a custom type's file and by ` Dialect: <sql-dialect>.` for schema.sql
  when the upstream's prd.md names one, written as `-- <text>` in a .sql file, `<!-- <text> -->` in a .md file and `# <text>`
  otherwise.
Errors: -
Edge cases: `/* */` comments above a statement are not copied → AC-443.1
Tests: T-443.1 [integration], T-443.2 [integration], T-443.3 [integration], T-443.4 [integration], T-443.5 [integration]  (test-cases/links.yaml)
Traces: cli:prd_links

### FR-444 Check each upstream link
Status: live (since 20.5.0)
Source: prd-toolkit/scripts/prdlint/links.py:588 @24731a57
Acceptance (EARS):
- AC-444.1 When `check` runs, the links command shall read each Upstreams row's upstream at `--ref` (default: its
  default branch) and print, in this order, each line that applies: `upstream <name>: needs env <env> is not an environment of <name>`
  (Needs `live in <env>` and `<env>` not in the upstream's operations.md Environments), `upstream <name>: missing row`
  (the upstream's Consumers table has no row for this PRD), `upstream <name>: newer than lock` (the upstream's
  version is above the row's Version) and `upstream <name>: orphaned lock` (the row's Commit is not an ancestor of
  the upstream's default branch, or of the ref read when the default branch names no commit).
- AC-444.2 When `check` runs, the links command shall then print, for each item of this PRD's snapshot of that
  upstream, sorted by `<kind>:<name>`, `upstream <name> <kind>:<name>: <same, changed or removed>` (FR-446).
- AC-444.3 If an upstream cannot be read (a malformed Location, no directory, a failed fetch, a timeout, no default
  branch or no such ref), the links command shall print for that row only `upstream <name>: unreachable (<reason>)`.
Errors: -
Edge cases: an empty Needs is not judged against the upstream's environments (the owner's answer to Q-77, 2026-12-06); an events.md name is labelled `job:` only when cited as a job and never as an event → AC-444.2
Tests: T-444.1 [integration], T-444.2 [integration], T-444.3 [integration], T-444.4 [integration]  (test-cases/links.yaml)
Traces: cli:prd_links

### FR-445 Check each consumer link
Status: live (since 20.5.0)
Source: prd-toolkit/scripts/prdlint/links.py:626 @24731a57
Acceptance (EARS):
- AC-445.1 When `check` runs, the links command shall read each Consumers row's consumer at its default branch,
  whatever `--ref` says, and print `consumer <name>: missing row` when the consumer's Upstreams table has no row for
  this PRD, or else `consumer <name>: newer than lock` when this PRD's version is above that row's Version.
- AC-445.2 When `check` runs, the links command shall then print, for each item of the consumer's committed
  snapshot of this PRD, sorted, `consumer <name> <kind>:<name>: <verdict>`, compared with this PRD's working tree.
- AC-445.3 If a consumer cannot be read, the links command shall print for that row only `consumer <name>: unreachable (<reason>)`.
Errors: -
Edge cases: -
Tests: T-445.1 [integration], T-445.2 [integration], T-445.3 [integration], T-445.4 [integration]  (test-cases/links.yaml)
Traces: cli:prd_links

### FR-446 Compare items by their canonical text
Status: live (since 20.5.0)
Source: prd-toolkit/scripts/prdlint/snapshot.py:238 @24731a57
  prd-toolkit/scripts/prdlint/links.py:564 @24731a57
Acceptance (EARS):
- AC-446.1 The links command shall judge an item `same` when its canonical text in the snapshot equals the other
  side's, `changed` when they differ, and `removed` when the other side lacks the item.
- AC-446.2 The canonical text of a table shall be its CREATE TABLE statement and its COMMENT ON statements, sorted,
  each re-rendered by sqlglot (pretty, in the PRD's sql-dialect), so a change of spacing alone is `same`, and a
  change to a `--` comment line directly above the CREATE TABLE statement is `changed`.
- AC-446.3 The canonical text of an event or job shall be its section's text with trailing blanks dropped; of an
  operation, its path, method, operation, reachable components, path parameters and references outside components,
  dumped as YAML with sorted keys; of a custom item, the item dumped as YAML with sorted keys.
Errors: -
Edge cases: impact uses the same text → AC-449.1
Tests: T-446.1 [integration], T-446.2 [integration], T-446.3 [integration], T-446.4 [integration]  (test-cases/links.yaml)
Traces: cli:prd_links

### FR-447 Exit a check by drift, then by reach
Status: live (since 20.5.0)
Source: prd-toolkit/scripts/prdlint/links.py:492 @24731a57
  prd-toolkit/scripts/prdlint/links.py:650 @24731a57
Acceptance (EARS):
- AC-447.1 When a check line is `changed`, `removed`, `orphaned lock`, `missing row` or a `needs env` line, the
  links command shall exit 1; else, when a line is `unreachable`, exit 3; else exit 0, `newer than lock` alone
  included.
- AC-447.2 While the PRD folder has no links.md, the links command shall print nothing for `check` and exit 0.
- AC-447.3 If a row's location holds a PRD other than the row names, or the row names this PRD, the links command
  shall refuse (AC-435.3, AC-436.3, or `a PRD cannot link to itself`) and print no check line.
Errors: -
Edge cases: drift beside an unreachable side still exits 1 → AC-447.1
Tests: T-447.1 [integration], T-447.2 [integration], T-447.3 [integration], T-447.4 [integration]  (test-cases/links.yaml)
Traces: cli:prd_links

### FR-448 Let an open change set's drift through in CI
Status: live (since 20.5.0)
Source: prd-toolkit/scripts/prd_links.py:126 @24731a57
  prd-toolkit/scripts/prdlint/links.py:499 @24731a57
  prd-toolkit/scripts/prdlint/links.py:530 @24731a57
Acceptance (EARS):
- AC-448.1 When `check --ci` finds a drift line whose other side and this PRD are both members of an open
  change-set record, the links command shall print it as `drift allowed by <start-prd>/CS-nnn: <line>` and leave it
  out of the exit code.
- AC-448.2 The links command shall count as open a record whose Status is neither `done` nor `abandoned` and one of
  whose rows names this PRD, read from the working tree under this PRD's changes/ and under `docs/prd/*/changes/` of
  each path Location in links.md, `<start-prd>` being the text after the last ` in ` of its Started line (this PRD
  when empty).
- AC-448.3 When `check --ci` would exit 3, the links command shall exit 0, after printing the unreachable lines.
- AC-448.4 When `check` runs without `--ci`, the links command shall print and exit as FR-447 says, whatever
  records are open.
Errors: -
Edge cases: the deploy pre-flight reads the same lookup (deploy area, FR-399) → AC-448.2
Tests: T-448.1 [integration], T-448.2 [integration], T-448.3 [integration], T-448.4 [integration], T-448.5 [integration]  (test-cases/links.yaml)
Traces: cli:prd_links; FR-399

### FR-449 List the consumers a working-tree change reaches
Status: live (since 20.5.0)
Source: prd-toolkit/scripts/prdlint/links.py:671 @24731a57
  prd-toolkit/scripts/prd_links.py:133 @24731a57
Acceptance (EARS):
- AC-449.1 When `impact <PRD> [--base B]` runs, the links command shall compare this PRD's contract items in the
  working tree with those at B (default `HEAD`) and print `changed: <kind>:<name>` for each item whose canonical text
  differs or that exists on one side only, sorted, a job counted as an event.
- AC-449.2 When `impact` runs, the links command shall read each Consumers row's consumer at its default branch,
  take as cited the items its PRD cites from this PRD and the items of its committed snapshot of this PRD, print
  `consumer <name>: <kind>:<name>` for each cited item that changed, sorted by consumer then item, and then `consumer <name>: unreachable`
  for each consumer it cannot read, in table order.
- AC-449.3 When a consumer cites a changed item, the links command shall exit 1; else, when a consumer is
  unreachable, exit 3; else exit 0.
- AC-449.4 Where the PRD folder holds no prd.md at B, the links command shall count every item of the working tree
  as changed.
- AC-449.5 If B names no commit, a consumer holds another PRD or this one, or the PRD cannot be read at B, the
  links command shall print `prd_links: <why>` on stderr, print nothing on stdout and exit 2.
Errors: -
Edge cases: B naming no commit reads `this repository has no ref <B>` → AC-449.5
Tests: T-449.1 [integration], T-449.2 [integration], T-449.3 [integration], T-449.4 [integration], T-449.5 [integration]  (test-cases/links.yaml)
Traces: cli:prd_links

### FR-450 Number and write a change-set record
Status: approved
Source: prd-toolkit/scripts/prdlint/changeset.py:175 @24731a57
  prd-toolkit/scripts/prdlint/changeset.py:125 @24731a57
  prd-toolkit/scripts/prdlint/changeset.py:239 @24731a57
Acceptance (EARS):
- AC-450.1 When `changeset new <PRD> --title T --member L …` runs, the links command shall take as members this PRD
  (Location `` `.` ``) and the PRD at each path location L, resolved against the starting repository's root, each
  row's Location being its repository's root relative to that root, backticked; a member that is the starting
  repository is skipped.
- AC-450.2 The links command shall order the rows so that every member comes after each member its links.md
  Upstreams table names (each member's links.md read from its working tree, as for AC-450.3 and AC-450.4), members free at the same time in slug order, numbered from 1.
- AC-450.3 The links command shall write each row's Waits for as `<upstream> <need>` for each upstream member, in
  Order, joined by `; `, the need being the row's Needs cell, or when empty `live in <env>` for the Environment of
  the first deploy-gate level in the downstream member's testing.md Levels order, else `verified`; `—` when none.
- AC-450.4 The links command shall write each row's Target as the highest need its downstream members have of it,
  `live in` above `verified`, and of two environments the later in that member's operations.md Environments;
  `verified` when none.
- AC-450.5 The links command shall write `changes/CS-<nnn>.md` (one above the highest `CS-nnn.md` in changes/,
  `CS-001` first) as `# CS-<nnn> <title>`, ``, `Started: <today> in <this PRD>`, `Status: proposed`, ``, the table
  header and separator, one row per member with Branch `cs-<nnn>-<slug>`, Version the member's `version:` on its
  default branch (its working tree's when that branch has no prd.md), IDs `—` and State `proposed`, ``, `## Log`, and
  print the record's path.
- AC-450.6 The links command shall make the slug from the title: lowercased, each run of characters other than
  `a`-`z` and `0`-`9` one `-`, `-` removed at both ends, cut to 40 characters, a trailing `-` removed again.
- AC-450.7 Where this PRD is a format-2 PRD, the links command shall number the record `CS-<nnn>` by claiming `CS`
  on this PRD's ID ledger, as `prd change ids claim <PRD> CS` claims it (FR-509 to FR-512), in place of one above the
  highest `CS-nnn.md` in changes/, once every check of FR-451 has passed and before it writes any file, the claim
  line's date being the date it writes as today (FR-458).
- AC-450.8 If the claim of AC-450.7 refuses (FR-511), the links command shall refuse with the claim's reason and
  write no file.
Errors: -
Edge cases: two downstream members needing different environments → AC-450.4; the default need comes from the downstream member's own testing.md, the PRD whose links.md holds the row (the owner's answer to Q-77, 2026-12-06) → AC-450.3; a format-1 PRD numbers the record one above the highest file in changes/, and a format-2 PRD from its ID ledger, so it may skip a number another branch claimed → AC-450.5, AC-450.7; a refused claim writes no record → AC-450.8
Tests: T-450.1 [integration], T-450.2 [integration], T-450.3 [integration], T-450.4 [integration], T-450.5 [integration], T-450.6 [integration], T-450.7 [integration], T-450.8 [integration]  (test-cases/links.yaml)
Traces: cli:prd_links; FR-509; FR-511

### FR-451 Refuse a change set that cannot be written
Status: live (since 20.5.0)
Source: prd-toolkit/scripts/prdlint/changeset.py:175 @24731a57
  prd-toolkit/scripts/prdlint/changeset.py:125 @24731a57
Acceptance (EARS):
- AC-451.1 If a member is a git URL, the links command shall refuse with `<url> is not cloned on this machine`.
- AC-451.2 If a member's links name no other member and no other member names it, the links command shall refuse
  with `<slug> is linked to no other member`, checking the start first.
- AC-451.3 If the members' links form a cycle, the links command shall refuse with `the members' links form a cycle: <a> → <b> → … → <a>`.
- AC-451.4 If two members in different folders hold one slug, the links command shall refuse with `two members hold PRD <slug>: <location 1> and <location 2>`.
- AC-451.5 If a member's version is not X.Y.Z, the links command shall refuse with `<slug> has no X.Y.Z version (found '<version>')`;
  if a need cannot be written in the table (an environment holding a character other than letters, digits, `_`, `.`
  or `-`), with `<need> cannot be written into the record table`; and if changes/ holds CS-999, with `changes/ already holds CS-999; the record numbers have run out`.
- AC-451.6 If the title is empty after collapsing, the links command shall print `prd_links: --title is empty` on
  stderr and exit 2; if it holds no letter or digit, `prd_links: --title '<title>' has no letter or digit to name the branch`,
  exit 2.
Errors: -
Edge cases: a Location the table cannot hold reads `<cell> cannot be written into the record table`; a Target between two environments one member's table lacks reads `<slug>'s operations.md Environments has no <env>, so its Target between <a> and <b> is unknown` → AC-451.5
Tests: T-451.1 [integration], T-451.2 [integration], T-451.3 [integration], T-451.4 [integration], T-451.5 [integration], T-451.6 [integration], T-451.7 [integration], T-451.8 [integration]  (test-cases/links.yaml)
Traces: cli:prd_links

### FR-452 Load a record before changing it, and write it whole
Status: verified
Source: prd-toolkit/scripts/prdlint/changeset.py:252 @24731a57
  prd-toolkit/scripts/prdlint/changeset.py:305 @f5edc52a
Acceptance (EARS):
- AC-452.1 If a record argument is not a file named `CS-nnn.md` in a folder named `changes`, the links command
  shall print `prd_links: <record>: a record is <PRD>/changes/CS-nnn.md` on stderr and exit 2.
- AC-452.2 If the record does not exist, the links command shall refuse with `no record <record>`.
- AC-452.3 If the record does not read back clean (a grammar fault, no Started or Status line, a Status, State or
  Target outside the grammar, or no row), the links command shall refuse with `<record> is not a record this script wrote: line <n>: <the first fault>`,
  `<n>` being the line the fault is on, and leave it unchanged.
- AC-452.4 While a record's Status is `done` or `abandoned`, the links command shall refuse every record command
  but `log` with `<CS-id> is <status>`.
- AC-452.5 When a record command succeeds, the links command shall write the record whole through a temporary file
  beside it moved into place, keeping the file's mode, and print the record's path as given.
Errors: -
Edge cases: the record text layout → AC-450.5; a Status fault is refused on the line it is on, not as line 1 (E-147, fixed) → AC-452.3
Tests: T-452.1 [integration], T-452.2 [integration], T-452.3 [integration], T-452.4 [integration], T-452.5 [integration]  (test-cases/links.yaml)
Traces: cli:prd_links

### FR-453 Set a row's Branch, Version or IDs
Status: approved
Source: prd-toolkit/scripts/prdlint/changeset.py:349 @139e6816
Acceptance (EARS):
- AC-453.1 When `changeset set <record> <prd> branch=<b>` runs, the links command shall write `<b>` in the row's
  Branch, `<b>` matching `[A-Za-z0-9][A-Za-z0-9._/-]*` and holding no `..`; field names are read without case.
- AC-453.2 When `set … version=<v>` runs, the links command shall write `<base> → <v>`, `<base>` being the Version
  before any ` → `, or `<base>` alone when `<v>` equals it.
- AC-453.3 When `set … ids=<list>` runs, the links command shall write the comma-separated UJ-, FR- or NFR- IDs
  joined by `, `, or `—` for an empty list, `—` or `-`.
- AC-453.4 If a field is none of branch, version, ids or state, or its value is malformed, the links command shall
  print `prd_links: <why>` on stderr, leave the record unchanged and exit 2; if the record has no row `<prd>`, it
  shall refuse with `<CS-id> has no row <prd>`.
- AC-453.5 When `set … version=CH-<nnn>` runs, `CH-` followed by at least three digits, on a row whose member PRD
  (read through the row's Location from the working tree) is a format-2 PRD, the links command shall take `CH-<nnn>`,
  that member's change number, as the `<v>` of AC-453.2, so that the row's Version reads `<base> → CH-<nnn>`.
Errors: -
Edge cases: these fields leave Status unchanged → AC-453.1; a format-2 member's change has no version until it lands, so its row names the change number its own `prd change record` claimed on that member's ID ledger, and a later `set … version=<X.Y.Z>` names the landed version → AC-453.5, AC-453.2; on a format-1 member, `version=CH-<nnn>` is malformed as AC-453.4 says → AC-453.5
Tests: T-453.1 [integration], T-453.2 [integration], T-453.3 [integration], T-453.4 [integration], T-453.5 [integration], T-453.6 [integration]  (test-cases/links.yaml)
Traces: cli:prd_links

### FR-454 Move a row's State
Status: live (since 20.5.0)
Source: prd-toolkit/scripts/prdlint/changeset.py:375 @24731a57
  prd-toolkit/scripts/prdlint/changeset.py:71 @24731a57
  prd-toolkit/scripts/prdlint/changeset.py:82 @24731a57
Acceptance (EARS):
- AC-454.1 If a `state=` value is none of `proposed`, `approved`, `built`, `verified` and `live in <env>` (`<env>`
  letters, digits, `_`, `.` or `-`), the links command shall print `prd_links: state '<v>': must be proposed, approved, built, verified or live in <env>, the environment a name of letters, digits, `_`, `.` or `-``
  and exit 2.
- AC-454.2 If the record has no Approval line, the links command shall refuse a State with `<CS-id> is not approved yet`,
  whatever its Status.
- AC-454.3 If a State comes before the row's State in the order proposed, approved, built, verified, live in, the
  links command shall refuse with `<prd> cannot go back from <state> to <value>`; between two `live in` states, one
  in an earlier environment of the member's operations.md Environments, with `<prd>: <value> is before <state>`.
- AC-454.4 If a State is past the row's Target in that order, the links command shall refuse with `<prd>: <value> is past its Target <target>`.
- AC-454.5 If a State of `built` or later is set while a Waits for entry does not hold, the links command shall
  refuse with `<prd> waits for <up> <need>; <up> is <state>`, a need `verified` holding for `verified` or any `live in`,
  and `live in <e1>` for `live in <e2>` with `<e2>` at or after `<e1>` in the upstream's operations.md Environments.
- AC-454.6 When a State is accepted, the links command shall write it in the row and set Status to `running`.
- AC-454.7 If a `live in` comparison needs an environment the member's operations.md Environments lacks, the links
  command shall refuse with `<prd>'s operations.md Environments has no <env>`.
Errors: -
Edge cases: the environments are read from the member's working tree through the row's Location, relative to the starting repository's root → AC-454.5
Tests: T-454.1 [integration], T-454.2 [integration], T-454.3 [integration], T-454.4 [integration], T-454.5 [integration], T-454.6 [integration], T-454.7 [integration], T-454.8 [integration], T-454.9 [integration], T-454.10 [integration]  (test-cases/links.yaml)
Traces: cli:prd_links

### FR-455 Approve a change set
Status: live (since 20.5.0)
Source: prd-toolkit/scripts/prdlint/changeset.py:395 @24731a57
Acceptance (EARS):
- AC-455.1 When `changeset approve <record> --reply R` runs on a proposed record, the links command shall add the
  line `Approval: <today>, "<R>"` after the last Status or Approval line, set every `proposed` row to `approved` and
  set Status to `approved`.
- AC-455.2 When `--amendment` is given, the links command shall add ` (amendment)` to the Approval line and set
  Status to `approved`; if the record has no Approval line yet, it shall refuse with `<CS-id> has no approval to amend`.
- AC-455.3 If the record is not proposed and `--amendment` is not given, the links command shall refuse with
  `<CS-id> is <status>, not proposed; a later approval is an --amendment`, unless AC-455.4 applies.
- AC-455.4 While a record is stopped and has no Approval line, the links command shall take the reply as its first
  approval and add the Log line `<today> <prd> stop cleared by the first approval` when every row is `proposed`, and
  otherwise refuse with `<CS-id> is <status> with no approval, and <prd> is <state>; abandon it and start a new change set`.
- AC-455.5 If the reply is empty after collapsing, the links command shall print `prd_links: --reply is empty` and
  exit 2.
Errors: -
Edge cases: an amendment moves a running or stopped record back to approved → AC-455.2
Tests: T-455.1 [integration], T-455.2 [integration], T-455.3 [integration], T-455.4 [integration], T-455.5 [integration], T-455.6 [integration], T-455.7 [integration]  (test-cases/links.yaml)
Traces: cli:prd_links

### FR-456 Stop, log and abandon a change set
Status: live (since 20.5.0)
Source: prd-toolkit/scripts/prdlint/changeset.py:423 @24731a57
  prd-toolkit/scripts/prdlint/changeset.py:434 @24731a57
  prd-toolkit/scripts/prdlint/changeset.py:454 @24731a57
Acceptance (EARS):
- AC-456.1 When `changeset stop <record> <prd> <reason>` runs, the links command shall set Status to `stopped: <prd>: <reason>`,
  add the Log line `<today> <prd> stopped: <reason>` and keep every State; if the record has no row `<prd>`, it shall
  refuse with `<CS-id> has no row <prd>`.
- AC-456.2 When `changeset log <record> <text>` runs, the links command shall add the Log line `<today> <text>`, on
  a done or abandoned record too.
- AC-456.3 When `changeset abandon <record> <reason>` runs, the links command shall set Status to `abandoned` and
  add the Log line `<today> abandoned: <reason>`.
- AC-456.4 If the reason or text is empty after collapsing, the links command shall print `prd_links: the reason is empty`
  (stop, abandon) or `prd_links: the Log text is empty` (log) and exit 2.
Errors: -
Edge cases: Log lines render as `- <date> <text>` → AC-456.2
Tests: T-456.1 [integration], T-456.2 [integration], T-456.3 [integration], T-456.4 [integration], T-456.5 [integration]  (test-cases/links.yaml)
Traces: cli:prd_links

### FR-457 Close a change set
Status: live (since 20.5.0)
Source: prd-toolkit/scripts/prdlint/changeset.py:441 @24731a57
Acceptance (EARS):
- AC-457.1 If a row's State is not exactly its Target, the links command shall refuse `close` with `<CS-id>: <prd> is <state>, not its target <target>`,
  naming the first such row.
- AC-457.2 When every row's State equals its Target, the links command shall set Status to `done`, add the Log line
  `<today> closed: every row reached its target`, and end the record with `## Merge order`, an empty line and `<n>. <prd> (<branch>)`
  for each row in Order.
Errors: -
Edge cases: -
Tests: T-457.1 [integration], T-457.2 [integration]  (test-cases/links.yaml)
Traces: cli:prd_links

### FR-458 Keep free text on one line and today's date settable
Status: live (since 20.5.0)
Source: prd-toolkit/scripts/prdlint/changeset.py:48 @24731a57
  prd-toolkit/scripts/prdlint/changeset.py:36 @24731a57
Acceptance (EARS):
- AC-458.1 The links command shall write a title, reply, reason or Log text on one line: each line stripped of
  blanks at both ends, empty lines dropped, the rest joined by one space.
- AC-458.2 Where `PRD_LINKS_TODAY` is set to a real `YYYY-MM-DD` date, the links command shall write it as today;
  where it is set to anything else that is not blank, it shall print `prd_links: PRD_LINKS_TODAY '<value>': must be YYYY-MM-DD`
  and exit 2.
- AC-458.3 Where `PRD_LINKS_TODAY` is unset or blank, the links command shall write the local date as today.
Errors: -
Edge cases: -
Tests: T-458.1 [integration], T-458.2 [integration], T-458.3 [integration]  (test-cases/links.yaml)
Traces: cli:prd_links; PRD_LINKS_TODAY (contracts/config.yaml)

### FR-459 Collect a PRD's citations of upstream items
Status: live (since 20.5.0)
Source: prd-toolkit/scripts/prdlint/citations.py:45 @24731a57
Acceptance (EARS):
- AC-459.1 Where the PRD has links.md, the links command and lint shall read as a citation each test-case `target:`
  and each `Traces:` token `<kind>:<a>/<b>` whose `<a>` is a slug and whose kind is `op`, `table`, `event`, `job` or
  no built-in target kind, a table's name lowercased; `code:`, `component:` and `page:` are never citations.
- AC-459.2 Where the PRD has links.md, they shall read as a table citation each backticked span `<a>/<t>.<c>` in a
  Markdown file of the folder other than errors.md and links.md, outside fenced code, whose `<a>` names an Upstreams
  row and whose `<c>` is not a file extension.
- AC-459.3 While the PRD has no links.md, they shall read no citation.
Errors: -
Edge cases: changes/ and contracts/upstream/ are not read for prose when links.md exists (lint-cli loader) → AC-459.2
Tests: T-459.1 [integration], T-459.2 [integration], T-459.3 [integration]  (test-cases/links.yaml)
Traces: cli:prd_links; cli:prd_lint

### FR-460 The links-format lint rule
Status: verified
Source: prd-toolkit/scripts/prdlint/rules/links.py:33 @24731a57
Acceptance (EARS):
- AC-460.1 Where the PRD has links.md, lint shall report `links.md: missing heading "<h>"` at line 0 for each of `# Links`,
  `## Upstreams` and `## Consumers` it lacks, and, when the Upstreams table's header is not `| Upstream | Location | Version | Commit | Needs |`,
  `links.md:<line>: Upstreams header must be | Upstream | Location | Version | Commit | Needs |` at that line, rule
  `links-format`.
- AC-460.2 Where the PRD has links.md, lint shall report at an Upstreams row's line: `upstream '<name>' is not a PRD slug`,
  `upstream '<name>' appears twice`, the AC-434.2 location message without its cell, `version '<v>' must be X.Y.Z`,
  `commit '<c>' must be 7-40 hex digits`, `version and commit are both set or both empty` and `needs '<n>' must be verified or live in <env>`,
  each when it applies.
- AC-460.3 Where the PRD has links.md, lint shall report at a Consumers row's line
  `consumer '<name>' is not a PRD slug`, `consumer '<name>' appears twice` (a name of an earlier Consumers row, not
  checked for a name that is not a slug) and the AC-434.2 location message without its cell, each when it applies.
- AC-460.4 While the PRD has no links.md, lint shall report no `links-format` finding.
Errors: -
Edge cases: a Consumers row's name is checked as an Upstreams row's is, the owner's answer to E-141 (2026-12-06) → AC-460.3
Tests: T-460.1 [integration], T-460.2 [integration], T-460.3 [integration], T-460.4 [integration], T-460.5 [integration], T-460.6 [integration], T-460.7 [integration], T-460.8 [integration]  (test-cases/links.yaml)
Traces: cli:prd_lint

### FR-461 The upstream-refs lint rule
Status: live (since 20.5.0)
Source: prd-toolkit/scripts/prdlint/rules/links.py:90 @24731a57
Acceptance (EARS):
- AC-461.1 Where the PRD has links.md, lint shall report `<T-id>: target <target>: kind '<kind>' does not cross repositories`
  at a test case whose target is prefixed and whose kind is `component` or `page`, rule `upstream-refs`.
- AC-461.2 Where the PRD has links.md, lint shall report `<who> names no Upstreams row '<prd>'` at each citation of
  a prefix no Upstreams row names, `<who>` being `<T-id or requirement ID>: target <ref>`.
- AC-461.3 Where the PRD has links.md, lint shall report `<who>: no <kind> '<name>' in the <prd> snapshot` for a
  cited item the snapshot lacks, and `<who>: no column '<c>' in table <t> in the <prd> snapshot` for a prose citation
  of a column the snapshot's table lacks, `<who>` for prose being the backticked span.
Errors: -
Edge cases: table names compare without case → AC-461.3
Tests: T-461.1 [integration], T-461.2 [integration], T-461.3 [integration], T-461.4 [integration]  (test-cases/links.yaml)
Traces: cli:prd_lint

### FR-462 The snapshot-cited lint rule
Status: live (since 20.5.0)
Source: prd-toolkit/scripts/prdlint/rules/links.py:131 @24731a57
Acceptance (EARS):
- AC-462.1 Where the PRD has links.md, lint shall report `contracts/upstream/<f>/: no Upstreams row '<f>'` at
  `contracts/upstream/<f>` line 0 for a snapshot folder no Upstreams row names, rule `snapshot-cited`.
- AC-462.2 Where the PRD has links.md, lint shall report `<file>: no snapshot header line` at line 0 of a snapshot
  file whose first line is not a snapshot header.
- AC-462.3 Where the PRD has links.md, lint shall report `<file>: <kind> <name> is cited nowhere` at line 0 for
  each item of a snapshot file the PRD does not cite, an events.md item counting as cited when cited as an event or a
  job.
- AC-462.4 Where the PRD has links.md, lint shall report `Upstreams row '<name>' is cited nowhere` at the row's
  line for each Upstreams row no citation names.
Errors: -
Edge cases: a file the loader cannot read as UTF-8 is reported by the loader and skipped here → AC-462.2
Tests: T-462.1 [integration], T-462.2 [integration], T-462.3 [integration], T-462.4 [integration]  (test-cases/links.yaml)
Traces: cli:prd_lint

### FR-463 The change-sets lint rule
Status: verified
Source: prd-toolkit/scripts/prdlint/rules/links.py:176 @f5edc52a
Acceptance (EARS):
- AC-463.1 Where the PRD has links.md, lint shall report, rule `change-sets`, each fault the record parser finds,
  and `<CS-id>: no Started: line`, `<CS-id>: no Status: line`, `<CS-id>: Status: appears twice` (at the second) and
  `<CS-id>: no ## Log section` (line 1) for a record under changes/.
- AC-463.2 Where the PRD has links.md, lint shall report `<CS-id>: status '<s>' is outside the grammar` at the
  Status line and `<CS-id>: row <prd>: <state or target> '<v>' is outside the grammar` at a row's line.
- AC-463.3 Where the PRD has links.md, lint shall report `<CS-id>: Order must be 1, 2, … in table order` at the
  first row whose Order is not its place in the table.
- AC-463.4 While a record's Status is `done`, lint shall report
  `<CS-id>: Status done, but row <prd> is <state>, not its target <target>` at each row whose State and Target are
  both in the grammar and whose State is not exactly its Target.
- AC-463.5 Where the PRD has links.md, lint shall report `<CS-id> is defined twice` at each `# CS-nnn` heading line
  after the first for one ID across the records.
- AC-463.6 While the PRD has no links.md, lint shall report no `change-sets` finding.
Errors: -
Edge cases: a row at `live in staging` whose Target is `live in production` is reported, as `close` refuses it, the owner's answer to E-142 (2026-12-06) → AC-463.4
Tests: T-463.1 [integration], T-463.2 [integration], T-463.3 [integration], T-463.4 [integration], T-463.5 [integration], T-463.6 [integration], T-463.7 [integration], T-463.8 [integration]  (test-cases/links.yaml)
Traces: cli:prd_lint
