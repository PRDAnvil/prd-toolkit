# Briefs: Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** `/prd-toolkit:prd-brief` makes, renders and collects from a requester-facing brief for one area or one
change set, with packs drawing their platform's part through an optional `brief:` key.

**Architecture:** Three kinds of work, because the files the feature touches sit in three kinds of adoption row.
- **PRD-governed (Tasks 3 and 4).** A new area `briefs`, plus revisions to the adopted `lint-cli`, `launcher`,
  `hooks-install`, `commands`, `help` and `prd-grammar` areas. One `/prd-toolkit:prd-change`, then
  `/prd-toolkit:prd-build`: prd-builder writes the code from the PRD, and prd-tester writes the black-box tests.
- **Unadopted code (Task 2).** `prdlint/packs.py` (row `packs`, not started) and the built-in packs (no row).
  Plain test-first edits, `Refs: none (unadopted packs row)`.
- **The skill (Task 5).** `skills/briefing-requesters/` gets its own `not started` row like every other skill,
  and is written with superpowers:writing-skills: a failing eval first, then the skill.

**Tech Stack:** Python 3.11+ scripts run by uv through the `prd` launcher, PyYAML, `markdown` (the publish
requirements), pytest.

**Spec:** `docs/superpowers/specs/2026-12-05-prd-toolkit-briefs-design.md`, including its final section
"Revised during planning". Where the two disagree, that section wins.

**Tracking:** the owner's internal ticket. No internal ticket key appears in this repository.

## Global Constraints

- **Commits.**
  - Commit as `ivan@badgeretl.com`, with the trailer `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
  - Commits in Tasks 3 and 4 carry the `Refs:` the PRD skills write.
  - Task 2's commits carry `Refs: none (unadopted packs row)`, and Task 5's `Refs: none (skill)`.
- **Push and merge.** Push only on the owner's word. The owner merges the PR.
- **IDs and version.**
  - The parallel branch `prd/adopt-errors` holds FR-343..352, E-121..125, Q-64..66 and PRD 20.1.0.
  - This change starts at FR-353, E-126, Q-67 and PRD 20.2.0, and stays inside FR-353..FR-372, E-126..E-130 and
    Q-67..Q-72: `prd/adopt-judge` takes FR-373, E-131, Q-73 and 20.3.0 onward.
  - Renumbered 2026-12-06: main's PR #122 took FR-353 first, so the brief command line is FR-368 (AC-368.x, T-368.x) since PRD 24.1.0; the briefs blocks are FR-354 to FR-368.
  - Before committing PRD IDs, message the session `adopt-errors` with the IDs taken.
  - If `prd/adopt-errors` merges first, merge `origin/main` in and re-record.
- **Never touch** `scripts/prd_error.py`, `scripts/prdlint/errors.py` (adopt-errors' Boundary) or the publish
  area's files (`prd_publish.py`, `prdlint/publish.py`, `templates/publish/**`).
- **Public repository.**
  - No Acuantia names, people, counts or URLs anywhere: fixtures, tests, evals or docs.
  - Examples use the spec's neutral ones (Dana, the late-shipments report).
- **Exact copy from the spec:**
  - the seven section headings and `## Answers` (spec §2);
  - the three disclaimers (spec §3, Render);
  - the marker forms `<!-- ids: … -->`, `<!-- q: open … -->`, `<!-- q: noticed evidence="…" figures=… -->`,
    `<!-- pack: <pack> area=<area> -->` / `<!-- /pack -->` (spec §2);
  - the seven lint rule names (spec §5);
  - the renderer JSON shape and exit codes (spec §4).
- **Limits.** A figure's `rows` holds at most 20 rows. The detail placeholder tables are the pack's; the toolkit adds
  the *sample* mark.

## Review Focus

Each item becomes an AC of the change in Task 3, so prd-tester tests it.

1. **A comment on text the brief no longer has.** After a revision, an answer whose quote is in no paragraph.
   Expected: `collect` lists it as `unanchored`, never matched to the nearest paragraph, never dropped.
2. **A change-set brief citing another member's IDs while that member's checkout is absent.** Expected: `check`
   prints `unchecked: looker:FR-064 (member checkout not found)` and exits 0. `prd_lint` reports nothing for it.
   A prefixed ID whose member *is* present and lacks it fails `brief-id-unknown`.
3. **A renderer SVG with an external reference** (`<image href="https://…">`, `<script>`, an `onload=`). Expected:
   `scope` refuses the block (exit 2, naming the pack and the area), and `check` fails `brief-pack-block` on a
   brief file that holds one.
4. **Rendering over an existing page path inside the PRD folder.** `render --out docs/prd/<slug>/x.html`.
   Expected: refused with `refused: --out is inside the PRD folder`, exit 1, as publish refuses it.
5. **A brief file with figures but no `## Answers` section.** Expected: `check` passes, since Answers may be empty
   or absent before the first collect, and `collect` creates the section when it first appends.

---

### Task 1: Revise the spec for the planning decisions

**Files:** Modify `docs/superpowers/specs/2026-12-05-prd-toolkit-briefs-design.md`: append
`## Revised during planning (2026-12-05)`.

- [ ] **Step 1: Write the section,** one numbered item per decision:
  1. **State.** The brief is *proposed* when `prd.md`'s `status:` is `Draft` or `In review`, or when an
     `approval:<current branch>` gate is pending (`prdlint.gates.approval_gate(prd_root, branch_of(prd_root))` returns a gate).
     Otherwise it is *in development* when any cited block is `approved`, `built` or `verified`, and *live* when
     every cited block is `live` or `as-built`. A `removed` cited block fails `brief-id-unknown`.
  2. **Another member's IDs.** In a change-set brief, an ID from another member PRD is written `<prd>:<ID>`
     (`looker:FR-064`), where `<prd>` is the member's name in the record. `brief-id-unknown` checks it when the
     record's `Location` resolves to a checkout. When it doesn't, `check` prints an `unchecked:` line (report-only)
     and `prd_lint` reports nothing.
  3. **The lint model.** `briefs/` is kept out of `Prd.docs`, the way `changes/` is under `links.md`, so the
     ID-reference and section rules never read a brief. `model.load` returns the briefs as `Prd.briefs`
     (`dict[str, str]`, relative path to text) for the brief rules alone.
  4. **Plugin-only.** `prd brief` is plugin-only, like `publish`. It is never vendored, and the launcher gives it
     the publish requirements (for `markdown`). The lint rules are in `prdlint/rules/briefs.py`, vendored with
     `prdlint`, so CI lints briefs.
  5. **Its own page template**, `templates/brief/page.html`. It does not reuse publish's template: the publish
     area is not adopted.
  6. **The answers and worklist shapes** for `collect`: the answers file is the spec's §3 list. The worklist is
     `{"items": [{"n": 1, "who", "when", "via", "text", "anchor": "question"|"claim"|"unanchored", "question":
     "Q1"|null, "ids": ["FR-…"]}]}` on stdout. `--append <worklist-with-outcomes>` writes the approved outcomes to
     `## Answers` (each item plus `"outcome": "<text>"`), creating the section when absent.
  7. **The skill's row.** `briefing-requesters | not started | prd-toolkit/skills/briefing-requesters/**`, like
     its siblings.
- [ ] **Step 2: Commit** (`docs(spec): briefs, revised during planning`, `Refs: none`).

### Task 2: Accept `brief:` in a pack manifest (unadopted code)

**Files:**
- Modify: `prd-toolkit/scripts/prdlint/packs.py`: `KEYS` gains `"brief"`; a `brief` property; `validate` checks it.
- Create: `prd-toolkit/packs/service/brief.md`, `prd-toolkit/packs/document/brief.md`.
- Modify: `prd-toolkit/packs/service/pack.yaml`, `prd-toolkit/packs/document/pack.yaml` (`brief: {guide: brief.md}`).
- Test: `prd-toolkit/tests/test_pack_brief_key.py`.

**Interfaces:**
- Produces: `Pack.brief -> tuple[Path | None, str | None]` (the guide's path inside the pack, the render command
  with `${PACK}` left unexpanded), `(None, None)` when the key is absent. Task 3's `scope` uses it.

- [ ] **Step 1: Write the failing tests:**
  - `test_brief_key_accepted`: a pack with `brief: {guide: brief.md, render: "uv run --script ${PACK}/r.py"}` and
    the guide file validates clean, and `Pack.brief == (<folder>/brief.md, "uv run --script ${PACK}/r.py")`.
  - `test_brief_guide_required`: `brief: {render: x}` gives the finding `brief: guide is required`.
  - `test_brief_guide_missing_file`: `brief: {guide: nope.md}` gives `brief: nope.md is not a file in the pack`.
  - `test_brief_render_must_be_string`: `brief: {guide: brief.md, render: [a]}` gives `brief: render must be a string`.
  - `test_brief_unknown_subkey`: `brief: {guide: brief.md, colour: red}` gives `brief: 'colour' is not a brief key`.
  - `test_builtin_packs_have_brief_guide`: both built-in packs validate and have a guide.
- [ ] **Step 2: Run** `cd prd-toolkit && uv run --group dev pytest tests/test_pack_brief_key.py -q`.
  Expected: FAIL.
- [ ] **Step 3: Implement** the key and property in `packs.py`, beside `clarify`'s handling. Write the two guides
  (each under 40 lines):
  - **service**: describe the deliverable through its endpoints and behaviours in the user's terms; figures only
    from a read-only query the PRD's Harness allows, aggregates only.
  - **document**: describe the document's sections and who it is for.
- [ ] **Step 4: Run** the new tests and `uv run --group dev pytest tests/test_builtin_packs.py
  tests/test_packs.py tests/test_rules_packs.py -q`. Expected: PASS.
- [ ] **Step 5: Commit** (`feat(packs): accept a brief key`, `Refs: none (unadopted packs row)`).

### Task 3: The PRD change

Run `/prd-toolkit:prd-change` from a session started in this worktree. prd-tester must run from the PRD's own repo.
Before committing, message `adopt-errors` with the IDs taken (Global Constraints).

**What the change has to say.** It follows the spec, as revised in Task 1:
- **New area `briefs`** (`features/briefs.md`; adoption row `briefs | adopted`, since the area is new and built
  from its PRD).
  - **Boundary:** `prd-toolkit/scripts/prd_brief.py`, `prd-toolkit/scripts/prdlint/brief.py`,
    `prd-toolkit/scripts/prdlint/rules/briefs.py`, `prd-toolkit/templates/brief/**`.
  - **The requirements**, starting at FR-353:
    - `scope` (spec §3 Make 1, with the Task 1 state rule and the pack call, renderer exits per §4);
    - the brief file and markers (§2);
    - `check` and its `stale:`, `jargon:` and `unchecked:` lines (§5, Task 1 item 2);
    - `render` (§3 Make 5: self-contained, the disclaimers, figure footnotes, the *sample* mark, markers and
      Answers absent, `--out` refused inside the PRD folder);
    - `collect` and `--append` (§3 Collect, Task 1 item 6);
    - the seven lint rules (§5).
  - Review Focus 1-5 each become an AC.
  - `contracts/cli.yaml` gets `prd_brief` (arguments, outputs, exit codes) and the rules' messages.
  - The test cases name fixtures:
    - two linked toy PRDs with a change-set record;
    - a stub-renderer pack and a guide-only pack;
    - a good brief and one bad brief per rule.
- **lint-cli.** `model.load` keeps `briefs/` out of `docs` and returns `Prd.briefs` (Task 1 item 3).
  `rules/__init__.py` imports `briefs`.
- **launcher and hooks-install.**
  - `prd brief` uses the publish requirements.
  - `prd_dispatch.py`'s command list gains `brief`, and `PLUGIN_ONLY` becomes `("publish", "brief")`.
  - The vendored file list is unchanged.
- **commands.** `commands/prd-brief.md`, invoking `prd-toolkit:briefing-requesters` with the arguments.
- **help.** `references/help/commands.yaml` gets `brief` and its subcommands. `findings.yaml` gets the seven rules
  with why and how to fix. The coverage check must stay green.
- **prd-grammar.** `references/prd-format.md` gets a `briefs/` section: the file format of spec §2, the Task 1
  items 1-2 forms.
- **adoption.md** gets the skill's `not started` row (Task 1 item 7).
- **Version.** `prd change bump` decides; expected 20.2.0 (minor: additions only).

- [ ] **Step 1: Run the change flow,** including its dry run. Expected: the PRD lints clean (exit 0), and one
  approval gate waits for the owner.
- [ ] **Step 2: The owner approves.** Never answer the gate for them.

### Task 4: Build

- [ ] **Step 1: Run `/prd-toolkit:prd-build`** for the change's IDs:
  - first lint-cli and launcher/hooks-install (the model and dispatch changes);
  - then `briefs`, in the order `brief.py` (format and markers), `rules/briefs.py`, `check`, `scope`, `render`,
    `collect`;
  - then commands, help and prd-grammar.
- [ ] **Step 2: Verify.** Expected: every ID is `verified`, and
  `uv run --script scripts/site_docs.py --check --site <prdanvil_com checkout>` reports no coverage gap.
- [ ] **Step 3: Run `scripts/ci-local.sh`.** Expected: green.

### Task 5: The skill

**Files:**
- Create: `prd-toolkit/skills/briefing-requesters/SKILL.md`, `prd-toolkit/evals/briefing-requesters-*/`,
  `prd-toolkit/evals/baselines/briefing-requesters.md`.

- [ ] **Step 1: Write the six eval cases** of spec Testing in the repo's existing eval layout. Each prompt has a
  scaffold with a toy PRD that has a `briefs` area:
  - `briefing-requesters-claim-not-in-prd`
  - `-customer-rows`
  - `-share-it`
  - `-apply-answers`
  - `-no-connector`
  - `-unanchored`
- [ ] **Step 2: Run them without the skill** and write the failing behaviour, quoted, into the baseline file.
  Expected: at least four of six fail.
- [ ] **Step 3: Write `SKILL.md`** in the shape of `publishing-prds/SKILL.md`:
  - **Sections:** Overview, Non-negotiable rules, Making a brief step by step, Collecting step by step, Red Flags
    (quoted from Step 2's baseline), Common Rationalizations, Related skills.
  - **Rules:**
    - two tiers;
    - figures with SQL and as-of time, aggregates only;
    - detail rows only as pack placeholders;
    - the owner opens the source before any render to the requester;
    - never share;
    - never apply an answer without the owner's yes;
    - run `check` before every render, and stop on `stale:`;
    - collect before a revision rewrites commented text;
    - the docs connector when the session has one, else `render`.
  - **Description:** starts "Use when" and names `/prd-toolkit:prd-brief`, "brief for the requester", "what
    you'll get", and collecting answers.
- [ ] **Step 3b: Add the skill's adoption row** if Task 3 did not.
- [ ] **Step 4: Run the evals with the skill.** Expected: all six pass. Re-run any that fails after a fix to the
  skill, never to the grader.
- [ ] **Step 5: Commit** (`feat(skills): briefing-requesters`, `Refs: none (skill)`).

### Task 6: Release

- [ ] **Step 1: Run the release area's steps.**
  - The version goes in plugin.json, marketplace.json and `.prd-toolkit/VERSION`, through `prd_hooks.py vendor`.
  - Expected: 0.8.32, unless adopt-errors released first. The owner confirms the number.
  - Pin it with `test_release_<version>.py`.
  - The changelog entry names no spec file.
- [ ] **Step 2: On the owner's word, push and open the PR.** The owner merges and the release is tagged.
- [ ] **Step 3: Tell the acuantia-prd plan the released version** (its Task 1 waits on it).
