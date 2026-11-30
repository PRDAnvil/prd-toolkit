# The docs site's reference pages, rebuilt on a description catalogue

Design agreed in conversation with the owner on 2026-11-29. Architectural: it changes what `prd help` prints,
what `scripts/site_docs.py` writes and checks, and the page addresses prdanvil-com's PRD pins. This spec is the
written design; the implementation plan follows its approval.

## Intent

The site's CLI reference (`/prd-toolkit/docs/reference/cli/`) is `docs/prd/prd-toolkit/contracts/cli.yaml`
printed as tables. That file is prd-tester's oracle: exact message templates joined by `|`, `<placeholders>` and
FR citations. It says what the toolkit prints, to the character, and never what a thing is for or what to do
about it. Its `testcases_findings` section, for example, is eight rule names, each beside one cell holding every
message the rule can print. A person cannot use it, and `llms-full.txt`, built from the same page, carries the
same tables padded to their widest cell.

Human text exists in two places already: each lint rule's `description=` on its `@rule` registration (the Lint
rules page renders it) and `references/help.yaml` (the PRD fields page and `prd help`). Commands, arguments,
exit codes, output kinds and settings have none.

The fix is a description catalogue in the plugin, beside the code, that `prd help` prints offline and the site
renders, with a check that fails when anything the contract lists has no description.

## Who it is for

1. **First:** a person who ran a command and has a finding line (`<path>:<line>: <rule>: <message>`) or an exit
   code in hand, and wants to know what it means and what to do.
2. **Second:** a person learning what each command does and when to use it.

Agents working a task are not served by the site and must not depend on it: they read the installed plugin's
skills, references, `prd help` and the scripts' own messages, which match the code they run. The site and its
`llms*.txt` serve people and outside agents discovering the toolkit.

## Goals

- **G1.** Every reference page answers "what is this for, and what do I do" in prose, with the exact format
  beside it where a format matters.
- **G2.** A finding lands on its rule: what the rule checks, why it matters, how to fix it, then each message
  it can print on its own line, verbatim, with an optional note on how to fix that message.
- **G3.** A command has a page: what it is for, when to use it, its usage, its subcommands and arguments, its
  exit codes with what each means and what to do, its output kinds, its JSON shape where it has `--json`.
- **G4.** One source per fact, in the plugin: `prd help` prints the same text the site renders, offline.
- **G5.** The site cannot go bare again: a check fails when a contract key, command, argument, exit code or
  rule has no description, or a note matches no message.
- **G6.** Existing links keep working: the three removed addresses redirect.

## Non-goals and anti-goals

- **The guide pages stay as written.** They are hand-written and readable; their overlap with the reference
  (`guide/command-line.md` repeats usage lines) is a later, separate pass.
- **`--help` output does not change.** The usage and help lines are contract items (FR-004 and its
  equivalents); argparse `help=` strings are not the catalogue.
- **`cli.yaml` does not change shape.** It stays the tester's oracle and the list of what must be described.
  No description moves into it, and no PRD requirement text moves into the catalogue.
- **No per-message text for every message.** About 187 messages across the 32 rules `cli.yaml` lists; a note is
  written only where the rule's own fix sentence does not cover the message.
- **PRD lint, as users run it, gains no rule.** The coverage check guards the toolkit's own catalogue, not a
  user's PRD.
- **No runtime dependency on the site.** Nothing in the plugin fetches prdanvil.com.

## Decisions taken in the conversation

| Question | Options | Chosen |
|---|---|---|
| Reader | finding/exit code; learning; evaluating; agents | finding or exit code first, learning second |
| Scope | the CLI page; all seven reference pages; the whole site | all seven reference pages |
| Finding text | rule-level only; a line per message; rule-level required, notes optional | rule-level required, notes optional |
| Where the text lives | one grown `help.yaml`; beside the code (argparse, constants); a catalogue folder with rules on `@rule` | a catalogue folder, rules on `@rule` |

## Design

### 1. The Reference section

| Page | Address under `/prd-toolkit/docs/` | Serves | Built from |
|---|---|---|---|
| Findings | `reference/findings/` | finding in hand | `@rule` registrations, `help/findings.yaml`, `cli.yaml`'s `*_findings` |
| Commands (index) | `reference/commands/` | both | `help/commands.yaml` |
| One page per command | `reference/commands/<command>/` | exit code in hand; learning | `help/commands.yaml`, `cli.yaml` via `covers:` |
| Internals | `reference/internals/` | learning | `help/commands.yaml` entries marked `internal: true` |
| PRD fields | `reference/prd-fields/` | both | `help/fields.yaml` (today's `help.yaml`) |
| PRD format | `reference/prd-format/` | learning | copied from `references/prd-format.md`, unchanged |
| Contract types | `reference/contract-types/` | learning | copied from `references/contract-types.md`, unchanged |
| Settings | `reference/settings/` | learning | `contracts/config.yaml`, plus `help/commands.yaml`'s `settings:` text |

- **Findings.** One entry per registered rule, grouped as `cli.yaml` groups them (structure, registries, test
  cases, contracts; a rule `cli.yaml` lists under no group goes under "Other"). Each entry: the severity; what it
  checks (`description=`); why it matters (`why=`); its messages, one per line in a code span, in `cli.yaml`'s
  order, each followed by its note when it has one; "Checks these fields", linking each PRD field whose
  `checked_by` names the rule. The anchor is the rule name.
- **Commands index.** One line per command, grouped by stage (author, change, build, test, deploy, errors,
  links, hooks, inspect), each linking its page. It carries the sentence the Error codes page carries today:
  the toolkit defines no error codes; every failure is an exit code and a stderr line. It also carries an
  anchor for each old `cli.yaml` top-level key (`#prd_lint`, `#prd_error` …) on the matching command's line,
  so an old `reference/cli/#prd_lint` link, redirected, lands on that line.
- **A command page.** What and when; the usage line; then per subcommand its usage and an argument table
  (argument, what it does); an exit-code table (code, what it means, what to do); the output kinds (name, what
  it is, the exact format from `cli.yaml` in a code span); the JSON document's shape when the command has
  `--json`. A "Contract" link at the foot points to `cli.yaml` on GitHub.
- **No page prints a `cli.yaml` value as prose.** Exact formats appear only in code spans beside the prose that
  explains them.
- **Removed:** `reference/cli/`, `reference/lint-rules/`, `reference/error-codes/`. Each redirects (section 5).

### 2. The catalogue

```
prd-toolkit/references/help/
  fields.yaml     today's references/help.yaml, moved with its content unchanged
  commands.yaml   one entry per command a person types, and per internal piece
  findings.yaml   the optional per-message notes, keyed by rule
```

**Rules stay on `@rule`**, which gains a required `why`:

```python
@rule("test-refs", description="Checks that each test case's references resolve: …",
      why="A test case is the tester's whole brief; a reference to nothing has it test against nothing.")
```

`prdlint/registry.py`'s `rule()` takes `why: str = ""`; the coverage check, not the registry, refuses an empty
one, so a rule module still imports while its text is being written.

**`commands.yaml`**, organised by what a person types, not by `cli.yaml`'s keys (which flatten subcommands
into keys like `resolve_red_run_invocation` and include pieces nobody runs):

```yaml
- command: error resolve          # the words after `prd`; the page is commands/error/, this a section of it
  stage: errors
  what: Closes an errors.md entry once its fix is proven.
  when: After the fix's build passed and its regression test is green on the fix commit.
  usage: prd error resolve <prd> <E-id> (--red-run <T-id> | --ci-run <url>) --commit <sha> --version <X.Y.Z>
  covers:                         # every cli.yaml key this entry describes, <script>.<key> or <script>.<key>.<item>
    - prd_error.resolve_red_run_invocation
    - prd_error.resolve_ci_run_invocation
    - prd_error.resolve_arguments
    - prd_error.resolve_output
    - prd_error.resolve_exit_codes
  arguments:
    --red-run T-ID: Replays the test at the commit before the fix, where it must fail, and at the fix, where it must pass.
  exit_codes:
    0: Resolved and written. Commit errors.md.
    1: The replay or a ledger check refused it; the line after `refused:` names what to fix.
    2: A usage error. Fix the command.
  outputs:
    refused: The one line naming why it was refused; nothing was written.

- command: git hook
  internal: true                  # described once on the Internals page; no command page
  what: The pre-commit and commit-msg hook prd hooks install writes; it runs lint on a commit that touches the PRD.
  covers: [prd_git_hook, git_hook_shims]
```

- A top-level command (`error`) has its own entry with `what`, `when` and `stage`; its subcommands
  (`error new`, `error resolve` …) are entries of their own and become sections of its page.
- `arguments`, `exit_codes` and `outputs` are keyed by the same names `cli.yaml` uses under the covered keys,
  so the generator pairs each description with its exact format.
- `settings:` (a top-level mapping in `commands.yaml`, setting name to text) gives each `config.yaml` setting
  its "what it is for" line.

**`findings.yaml`** holds only notes worth writing:

```yaml
test-refs:
  - message: "<T-id>: fixture '<name>' is not in the Fixtures table of testing.md"
    fix: Add a row for it to testing.md's Fixtures table, or correct the name in the case's preconditions.
```

A note's `message` must equal one of the rule's messages in `cli.yaml` exactly, after `cli.yaml`'s value is
split at ` | ` and `; ` into messages and each message's leading `<file>: ` or `at the <place>: ` location is
taken off. The location prints beside the message on the Findings page, not in the note's key.

### 3. `prd help`

- `prd help` (no option): commands, then PRD fields, then rules, each one line, in that order.
- `prd help --command "<words>"`: one command entry: what, when, usage, arguments, exit codes, outputs; for a
  top-level command, its subcommands listed after it.
- `prd help --rule <name>`: as today, plus `Why:`, its messages and each message's note.
- `prd help --key <key>`: unchanged.
- `--json` covers the new parts; the interface number stays 1, the document gaining keys only.
- `PRD_HELP_FILE` (the test seam, FR-037) becomes `PRD_HELP_DIR`, a folder laid out as `references/help/`;
  unset or empty means the folder the toolkit ships.

### 4. The coverage check

In `scripts/site_docs.py --check` and in the toolkit's own unit suite, never in user-facing lint. It prints one
line per finding and exits 1 when any is found:

- a top-level `cli.yaml` key, or a key under one, that no entry's `covers:` names (a key under a covered key is
  covered with it, except `arguments`, `exit_codes` and `output` items, which need their own text);
- an argument, exit code or output item of a covered key with no text in the entry;
- an entry with no `what`, or a non-internal entry with no `when`, `stage` or `usage`;
- a `covers:` item that is not a `cli.yaml` key;
- a `cli.yaml` key that two entries' `covers:` name;
- a registered rule with an empty `why`;
- a `findings.yaml` note whose `message` is not one of its rule's messages, or whose rule is not registered;
- a `config.yaml` setting with no `settings:` text.

Before it is relied on, each kind of finding is shown failing on a fixture catalogue (one entry missing an exit
code, one rule missing its why, one orphan note), so the check is known to fail when it should.

### 5. Redirects

In the docs-site's own `vercel.json` (the prdanvil-docs project answers every `/prd-toolkit/docs/` path through
prdanvil_com's rewrite), as permanent redirects:

| From | To | An old fragment lands on |
|---|---|---|
| `/prd-toolkit/docs/reference/cli/` | `/prd-toolkit/docs/reference/commands/` | the command's line in the index (section 1's old-key anchors) |
| `/prd-toolkit/docs/reference/lint-rules/` | `/prd-toolkit/docs/reference/findings/` | the rule's entry (same anchor) |
| `/prd-toolkit/docs/reference/error-codes/` | `/prd-toolkit/docs/reference/commands/` | the index |

The fragment never reaches the server; a browser keeps it across a redirect whose target has none, which is why
the anchors above exist.

## Delivery

1. **One change set** (`/prd-toolkit:prd-change-set`): prd-toolkit lists prdanvil-com as a consumer, and
   prdanvil-com's `features/docs.md` pins today's addresses and titles. One record, one approval of both PRD
   diffs, builds in dependency order.
   - **prd-toolkit PRD** (the bump is likely major; see "Revised during planning"):
     - help area: the catalogue folder, `--command`, the richer `--rule`, `PRD_HELP_DIR`;
     - hooks-install area: the catalogue folder vendored as `.prd-toolkit/help/` (see "Revised during planning");
     - site-docs area: FR-316 (the CLI page) replaced by the Commands index, the command pages and the
       Internals page; FR-317 drops the Error codes page; FR-318 revised for the Findings page; the coverage
       check added to `--check`.
   - **prdanvil-com PRD**, `features/docs.md`: the new address list and sidebar, and the three redirects.
2. **The text first, reviewed, with no behaviour change.** Claude drafts `help/commands.yaml`, the rules'
   `why=` text and a first set of notes (`test-refs`, `sufficiency`, `test-cases-consistent`) on this branch;
   the owner reviews them in Incise. The text is published content, and roughly 370 descriptions are a writing
   job, not a builder's. With the catalogue done, the gate build's coverage check passes on its first run.
3. **Build and release:** prd-toolkit builds and releases; `site_docs.py` writes the pages into prdanvil_com;
   prdanvil-com builds; `/prd-toolkit:prd-deploy` ships it. `llms*.txt` follow on that deploy.
4. **Sequencing.** E-111's change (session E111) and E-011's (session E011) each rewrite their PRD's version
   line and section 14. The prd-toolkit PRD change starts from main after E-111's release; the prdanvil-com
   change after E-011's PR merges. Step 2 touches no PRD and starts now.

## Testing

- prd-toolkit: prd-tester writes the tests of the new `prd help` outputs and of each coverage finding, from the
  PRD, with fixture catalogues through `PRD_HELP_DIR`; the site-docs tests of the new pages and of `--check`.
  Unit tests pin the move of `help.yaml` to `help/fields.yaml` (content unchanged).
- prdanvil-com: the built-site tests of the new addresses and titles, the sidebar and the three redirects.
- Each coverage finding is shown failing on a fixture before it is relied on (section 4).

## Risks

- **The writing is the bulk and can stall.** Mitigation: the check names every gap, so progress is a count, and
  step 2 can land in parts before the build.
- **`covers:` mapping errors** hide a key under the wrong entry. Mitigation: the check refuses a `covers:` item
  that is not a key, and a key two entries cover.
- **Message splitting** (section 2's rule for note keys) is heuristic over `cli.yaml`'s joined strings. If a
  rule's messages do not split cleanly, the remedy is a `cli.yaml` fix under the PRD's normal change process,
  never a looser match.

## Revised during planning (2026-11-29)

Three facts the code showed while the plan was written; each supersedes the section it names.

1. **The rules' `why` lives in `findings.yaml`, not on `@rule`** (supersedes section 2's "Rules stay on `@rule`").
   `prdlint/registry.py`'s `rule()` takes no `why`, so adding one edits the registry and ten rule modules: code,
   which only a build may write. Text drafted and reviewed before the build needs a home that is data. Each rule
   key of `findings.yaml` holds `why:` (required) and `notes:` (optional); `description=` stays on `@rule`
   (FR-038). The coverage check requires a `why` for every registered rule, and finds a rule key in
   `findings.yaml` that is not a registered rule.
2. **The catalogue is vendored** (adds to Delivery's prd-toolkit change). Today `help.yaml` is vendored as
   `.prd-toolkit/help.yaml` (AC-098.1, `cli.yaml` `prd_hooks.vendored_files`) and a vendored copy answers
   `prd help` byte for byte as the plugin does (FR-039). The hooks-install area moves that to `.prd-toolkit/help/`,
   and FR-039 extends to `--command` and the richer `--rule`.
3. **The prd-toolkit bump is likely major** (corrects Delivery's "a minor change"). FR-316 is removed and
   AC-037.1 and AC-037.2 change meaning with `PRD_HELP_DIR`; `prd change bump` and the version table decide.
