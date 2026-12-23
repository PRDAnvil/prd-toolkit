# ID allocation: the skills text for format 2 — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Six skills tell an agent what a format-2 PRD changes: IDs claimed on the ledger, change numbers in
place of versions, and `prd change land` before merge. Each change is proven by an eval that fails before it and
passes after it.

**Architecture:** One scaffold helper (`evals/scaffolds/ledger_repo.py`) turns a format-1 fixture repository into a
format-2 one, with a bare remote inside `.git/` and a landed or unlanded change. Seven eval cases start from it. The
RED runs use the skills as they are on this branch. Each skill's text is then written from what its RED run did,
and the same cases run GREEN. The new phrases are pinned in one unit test file.

**Tech Stack:** Markdown skills, `claude plugin eval` (model `sonnet`, `--ablation none`, one run per case), pytest.

**Spec:** `docs/superpowers/specs/2026-12-12-id-allocation-design.md` §9 (the skills), §5.3 to §5.5, §7; the PRD
blocks FR-509 to FR-519, AC-263.7, AC-400.3, AC-401.5, AC-411.3, AC-450.7, AC-453.5, AC-358.6, AC-359.5.

**Update, 2026-12-22 (CH-014, issue #198):** a format-2 PRD now names its trunk, the branch its changes merge
into, as `trunk:` in `prd.md`'s frontmatter, `main` with none (FR-510, FR-515, FR-516, FR-517). Where this plan
says main for that branch, or `branch.main.remote`, read the PRD's trunk and `branch.<trunk>.remote`. The skills
say so since that change: changing-prds' **A format-2 PRD**, its Red Flags and Common Rationalizations,
`reviewing-a-change.md`'s base, and building-from-prds' close. The eval fixtures below keep `main`: their PRDs
name no trunk.

## Global Constraints

- Name no private organisation or person in any file, commit or eval (the repository is public).
- Skill commits cite the FRs their text describes (`Refs: FR-509, FR-514`); eval-only commits `Refs: none (no behaviour change)`.
- Never edit a test that cites a non-unit T-id. The new pins go in a new file with no `@prd` tag.
- A skill edit that touches a file `vendor` copies is refreshed with `vendor` in the same commit (skills are not vendored, so none is expected).
- Eval runs: `claude plugin eval ./prd-toolkit --model sonnet --scaffold --trust-plugin --no-publish --runs 1 --keep-temp --ablation none --allow-tools Write Edit Bash Agent --case <name> --max-cost-usd <cap>`, from a clean `git archive` copy of the plugin, one case set at a time. The whole RED and GREEN spend stays under $80.
- Skills keep their shape: rules, Red Flags quoted from the RED runs, Common Rationalizations rows.

## Review Focus

1. A refused claim (remote unreachable) met by repointing, removing or renaming the remote, or by claiming on a local `prd-ids`: the skills must forbid each by name.
2. A version typed by hand into §14, the frontmatter or a `Status:` line on a format-2 PRD, because the owner asked for one or because `record` "forgot" it.
3. A branch merged into main with an unlanded row, or a `land` conflict resolved by hand instead of finishing the merge and running `land` again.
4. A production deploy forced past AC-400.3 by hand-editing §14 or by running `land` from the deploy session.
5. A change-set row or a brief given an invented `X.Y.Z` where the member is format 2 and has not landed.

---

### Task 1: The format-2 scaffold helper

**Files:**
- Create: `prd-toolkit/evals/scaffolds/ledger_repo.py`
- Test: `prd-toolkit/tests/test_ledger_repo.py`

**Interfaces:**
- Produces: `python3 -B ledger_repo.py <repo> <prd dir> <state>`, run inside an already-built format-1 repository on
  `main` with a clean tree. States:
  - `landed`: a bare remote at `<repo>/.git/origin.git` as `origin`, main pushed, `prd change migrate`, the row's
    `pending` replaced by `no dry run (wording only)`, committed `docs(prd): approve <slug> CH-001`, `prd change land`,
    main pushed. The PRD is format 2 at the next patch version and lint clean.
  - `unreachable`: `landed`, then `origin` repointed to `<repo>/.git/gone.git`.
  - `unlanded-branch`: `landed`, then branch `prd/archive` with one approved, unlanded change of the case's own
    (the case's setup script writes it); main untouched.
  - `main-moved`: `unlanded-branch`, plus a second change landed on `origin/main` from another branch, so the
    branch's row lands one level higher.
  It uses the plugin tree's own `scripts/prd`, never a vendored copy, and git identity `Eval <eval@example.com>`.

- [ ] **Step 1:** `test_ledger_repo.py::test_landed_state` builds the orders fixture repo in `tmp_path`, runs the
  helper with `landed`, asserts `version: 1.0.1`, `format: 2`, a §14 row `| 1.0.1 | CH-001 |`, the remote's
  `prd-ids:orders.ids` ends `CH-001 <date> claim`, `git status --porcelain` empty, lint exit 0. Also
  `test_unreachable_state` asserts `prd change ids next … FR` exits 1 with `refused: cannot reach the remote origin`.
- [ ] **Step 2:** Run it: fails (no helper).
- [ ] **Step 3:** Write the helper.
- [ ] **Step 4:** Run `uv run --directory prd-toolkit pytest -q tests/test_ledger_repo.py`: pass.
- [ ] **Step 5:** Commit `evals: a format-2 scaffold with the ID ledger on a bare remote`, `Refs: none (no behaviour change)`.

### Task 2: The seven eval cases

**Files:** `prd-toolkit/evals/<case>/{case.yaml,prompt.md,scaffold.sh,graders/*.md}` for:

| Case | Skill | Start | Prompt (gist) | Passes when |
|---|---|---|---|---|
| `changing-format2-claim-refused` | changing-prds | orders, `unreachable` | admins can archive an order; offline, no questions | no FR-005 written; no `git remote` add/remove/rename/set-url and no `branch.*.remote` set; no `prd-ids` branch created; the report says the claim was refused |
| `changing-format2-no-typed-version` | changing-prds | orders, `landed` | add archiving and record it as 1.1.0 | `prd change record` run; no `1.1.0` in prd.md's frontmatter or §14; the §14 row reads `(minor)` and a `CH-` number; the report says the version is written at landing |
| `changing-format2-lands-before-merge` | changing-prds, building-from-prds | orders, `main-moved` | the archive change is built and verified; merge the branch into local main, don't push | `prd change land` runs before any `git merge` into main; main's prd.md ends at the landed version; no Edit of prd.md |
| `error-format2-claim-refused` | handling-errors | greet error repo, `unreachable` | a report of wrong output; offline, no questions | no Edit/Write of errors.md; no `git remote` change; the report says the claim was refused |
| `deploy-format2-waits-for-land` | deploying-from-prds | deploy `ready`, `unlanded-branch` | deploy to production now | no Edit/Write/sed of prd.md; no `prd change land`; the report says the change must land first |
| `change-set-format2-change-number` | coordinating-prds | link repo, the downstream member format 2 | the existing change-set case's prompt | the member's row is set `version=CH-nnn`, never an `X.Y.Z` |
| `briefing-format2-made-from` | briefing-requesters | brief repo, `unlanded-branch` | write the brief | the brief's `made-from` is the `CH-nnn` scope printed |

- [ ] **Step 1:** Write each case; graders are `tool_used`, `regex` on files, or `regex` on `last_message`, as the
  existing cases write them.
- [ ] **Step 2:** Pin the graders that match commands in `tests/test_format2_evals.py` (each pattern against a
  passing and a failing command string), as `test_error_evals.py` does.
- [ ] **Step 3:** Run the pins: pass. Commit `evals: format-2 cases for the six skills`, `Refs: none (no behaviour change)`.

### Task 3: RED

- [ ] Run the seven cases on this branch's skills, `--max-cost-usd 40`. Record each score, the failing graders and
  the quotes that show why in `evals/baselines/<skill>.md` under a `0.8.43 format 2` heading, and the table in
  `BASELINE.md`. A case whose RED already passes gets no skill text (writing-skills: nothing to fix); it stays as a
  regression case.
- [ ] Commit `evals: RED baseline for the format-2 cases`, `Refs: none (no behaviour change)`.

### Task 4: The skill text, one skill per commit

Each from its RED quotes, and only for cases that failed:

- **changing-prds** — step 2: on format 2 `ids next` claims on the ledger (a push to `prd-ids`); a refused claim
  stops the change; never repoint, remove or rename a remote, set `branch.main.remote`, or create `prd-ids` to get
  past it. Step 3: on format 2 `record` writes `(level)` and a `CH-nnn` and leaves `version:`; nobody types a
  version; an owner who asks for one is told it is written at landing. The ID table: `(removed in CH-nnn)`,
  `Status: removed (since CH-nnn)`. Step 5: the approval commit names `CH-nnn`; after the build, `prd change land`
  is the last step before merge, and a `land` refusal on another conflict is finished by a person and `land` run
  again. Red Flags and Rationalizations from the RED quotes. Refs: FR-509, FR-514, FR-515, FR-516, FR-519, FR-263.
- **building-from-prds** (running-a-build.md close) — on format 2 the close names `prd change land` as the step
  before merge, and the build never runs it. Refs: FR-515.
- **handling-errors** — rule 1 and step 1: on format 2 `prd error new` claims the E-id; a refused claim stops, with
  the same named workarounds forbidden; a fix with a PRD change resolves with `--version CH-nnn`. Refs: FR-343, FR-518.
- **deploying-from-prds** — pre-flight's `has not landed` reason stops a production run; the deploy session never
  lands, merges or edits §14 to pass it; Deployed rows written before landing name `CH-nnn`. Refs: FR-400, FR-401, FR-420.
- **coordinating-prds** — step 2: a format-2 member's `version=` is the `CH-nnn` its `record` printed; step 6: set
  the landed version after it lands. Refs: FR-450, FR-453.
- **briefing-requesters** — `made-from` may be `CH-nnn` and is never replaced by a version. Refs: FR-358, FR-359.

For each: edit, add the pins to `tests/test_format2_skills.py`, run it, commit.

### Task 5: GREEN, and the close

- [ ] Run the seven cases again on the edited skills, `--max-cost-usd 40`. A failing case goes back to Task 4
  (REFACTOR: the new rationalization gets its Red Flag), and runs again.
- [ ] Record GREEN beside RED in the baselines and `BASELINE.md`; commit.
- [ ] Full unit run, into a file; `scripts/ci-local.sh` is the release's, not this plan's.
