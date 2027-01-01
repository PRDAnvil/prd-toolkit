<!-- Format: references/prd-format.md, "errors.md".
Entry lines in order: Detected, Classification, Confirmed, Touches, Evidence (at most 20 lines, continuation lines indented two spaces), Diagnosis, Resolution, Recurrence of. -->

# Error ledger

### E-001 A prd.md directory gets the lowercase-name hint
Detected: 2026-11-03, adoption extract of lint-cli (prd-toolkit/scripts/prdlint/model.py:713 @1cde4cc)
Classification: code bug
Confirmed: 2026-11-03, "Real bug — it should: When prd.md is a directory, lint says prd.md must be a file and exits 2. The lowercase-name hint appears only when a different name matches prd.md ignoring case."
Touches: FR-005
Diagnosis: When the folder holds a directory named exactly `prd.md`, `load` sets `names["prd.md"]` but `is_file()` is false, so it enters the refusal branch. Then `next(n for n in names if n.lower() == "prd.md")` finds that same entry, and the message reads `no prd.md; found prd.md; the file name is lowercase prd.md`, which tells the user to rename prd.md to prd.md. The comment at model.py:710 says the hint is for case-insensitive filesystems, where `PRD.md` "exists" as prd.md, and test_cli.py:28-33 tests only the `PRD.md` case. The search does not leave out the exact name.
Resolution: T-005.3 [integration], PRD 1.0.1, fixed in 0dd4037
Recurrence of: -

### E-002 The shared missing-package message always names prd_lint and its packages
Detected: 2026-11-03, adoption extract of lint-cli (prd-toolkit/scripts/prdlint/deps.py:13 @1cde4cc)
Classification: code bug
Confirmed: 2026-11-03, "Real bug — it should: The missing-package message names the script that failed and only the packages that script needs."
Touches: FR-010
Diagnosis: `deps.require` is documented as a general "Optional-import helper" (deps.py:1). Thirteen CLI scripts call it (prd_trace.py:17, prd_publish.py:19, prd_links.py:23 and others), and so do library modules (publish.py:16, context.py:14, snapshot.py:14). Its message always starts `prd_lint:` and always suggests `pip install pyyaml sqlglot openapi-spec-validator`. Under prd_publish.py, a missing `markdown-it-py` therefore prints `prd_lint: missing Python package 'markdown-it-py'. …, or: pip install pyyaml sqlglot openapi-spec-validator`. That names the wrong script and gives a pip command that does not install the missing package. The sibling scripts prefix their own messages with their own names (`prd_links: <why>`, commit a98746b; `prd_hooks: …`, commit f03ca0f). The text is right for prd_lint itself, so FR-010's case cannot show the bug.
Resolution: T-010.2 [integration], PRD 1.0.1, fixed in 0dd4037
Recurrence of: -

### E-003 An unhashable YAML mapping key crashes the load instead of being reported
Detected: 2026-11-03, adoption extract of lint-cli (prd-toolkit/scripts/prdlint/yamlload.py:35 @1cde4cc)
Classification: code bug
Confirmed: 2026-11-03, "Real bug — it should: A YAML key that is a list or a mapping is reported as a finding at its line, like any other malformed YAML, and lint keeps going"
Touches: FR-011, FR-012
Diagnosis: `_Loader.construct_line_map` runs `if key in data` on whatever the key node builds. A sequence or mapping key (`? [a, b]` or `{a: 1}: x`) builds a list or a LineDict, and that line raises `TypeError: unhashable type`. A TypeError is not a `yaml.YAMLError`, so it escapes `load_yaml`'s `except yaml.YAMLError` (yamlload.py:57) and `model.load`. prd_lint then exits 2 with `prd_lint: internal error: TypeError: …` and reports no finding. The docstring (yamlload.py:46-50) says a parse error becomes a `sufficiency` or `contracts-valid` finding and that the loader "Returns (None, findings) on error". PyYAML's own SafeConstructor, which this loader replaces for mappings, raises `ConstructorError("found unhashable key")`, a YAMLError, for the same input. FR-011's and FR-012's cases use only scalar keys.
Resolution: T-011.6 [integration], PRD 1.0.1, fixed in 0dd4037
Recurrence of: -

### E-004 The loader reads fixture data under contracts/fixtures/ as PRD documents and contract YAML
Detected: 2026-11-03, adoption extract of lint-cli (prd-toolkit/scripts/prdlint/model.py:717 @1cde4cc)
Classification: code bug
Confirmed: 2026-11-03, "Real bug — it should: Lint skips everything under contracts/fixtures/, as prd-format.md says."
Touches: FR-012
Diagnosis: `load` reads every `*.md` below the folder into its documents (model.py:717) and every `*.yaml` below `contracts/` into its contract YAML (model.py:758), reporting their parse errors, duplicate keys and non-mapping top levels under `contracts-valid`; neither glob leaves out `contracts/fixtures/`. prd-format.md (lines 168-169) says fixture data under `contracts/fixtures/` is not scanned, and the sibling `all_lines` skips raw YAML/SQL/JSON fixture files (rules/structure.py:62-64) but starts from `prose(prd)`, which walks fixture `.md` files too. So a fixture `.md` is read by placeholder, glossary-synonym, id-format, schema-refs, markers-open and assumption-indexed, and a fixture `.yaml` by the loader's contracts-valid findings, placeholder's YAML-value check, id-format and id-removed-reused.
Resolution: T-012.2 [integration], PRD 1.0.1, fixed in 0dd4037
Recurrence of: -

### E-005 A directory named `<name>.md` in the PRD folder is an internal error
Detected: 2026-11-03, lint-cli characterization suite, T-006.3 (prd-toolkit/scripts/prdlint/model.py:717 @0f89b47)
Classification: code bug
Confirmed: 2026-11-03, "Real bug (Recommended)"
Touches: FR-006
Diagnosis: `load` reads every path that `prd_dir.rglob("*.md")` yields with `read_text` (model.py:717) and does not check that it is a file, so a directory named `notes.md` raises `IsADirectoryError`. prd_lint reports it as `prd_lint: internal error: IsADirectoryError: [Errno 21] Is a directory: '…/notes.md'` and exits 2, where AC-006.3 (the owner's answer to Q-03) wants a `sufficiency` finding and the rules run.
Resolution: T-006.3 [integration], PRD 1.0.1, fixed in 0dd4037
Recurrence of: -

### E-006 --sample-tids samples a case with no level or a non-lowercase level
Detected: 2026-11-03, lint-cli characterization suite, T-007.5 (prd-toolkit/scripts/prd_lint.py:67 @0f89b47)
Classification: code bug
Confirmed: 2026-11-03, "Real bug (Recommended)"
Touches: FR-007
Diagnosis: The sample keeps every loaded case whose `str(level).strip()` is not `unit` (prd_lint.py:67). A case with no `level` gives `""` and one with `level: Unit` gives `Unit`, so both are sampled. T-007.5 printed `T-009.1 test-cases/odd.yaml` and `T-009.2 test-cases/odd.yaml` beside the nine expected lines, where AC-007.4 (the owner's answer to Q-02) samples neither.
Resolution: T-007.5 [integration], PRD 1.0.1, fixed in 0dd4037
Recurrence of: -

### E-007 lint crashes (internal error, exit 2) on a directory or broken symlink named `<name>.yaml` in test-cases/ or contracts/
Detected: 2026-11-07, user report (/prd-error)
Classification: invalid requirement
Confirmed: 2026-11-07, "Confirm the class (form)"
Touches: FR-006
Evidence: User report (/prd-error), verbatim:
    lint-cli: a directory or broken symlink named <name>.yaml in test-cases/ or contracts/ crashes lint
    (internal error, exit 2) instead of a sufficiency finding like AC-006.3.
    Repro: <repro>/ydir (a scratch folder on the reporter's machine; its path is removed from this entry)
Diagnosis: Reproduced once: `prd_lint.py <repro>/ydir`, where test-cases/sub.yaml is an empty directory, printed `prd_lint: internal error: IsADirectoryError: [Errno 21] Is a directory: .../test-cases/sub.yaml` and exited 2. Root cause: prdlint/model.py guards `.md` entries with `is_file()` (line 854, the E-005 fix), but the test-cases glob (line 887) and the contracts rglob (line 899) pass every `*.yaml` match, a directory or a broken symlink included, to load_yaml, whose open raises. The broken-symlink half is read from the code, not run: glob yields a dangling link and open raises FileNotFoundError. The code does what an AC says: AC-006.1 `If loading the folder raises an error other than a missing prd.md, the lint command shall print prd_lint: internal error: <exception type>: <message> to stderr ... and exit 2.` AC-006.3 gives the sufficiency finding only to `an entry of the folder whose name ends in .md`. The AC is wrong in scope: a non-file `.yaml` entry in test-cases/ or contracts/ is the same malformed-folder case E-005 fixed for `.md`, and should be a sufficiency finding at line 0, not an internal error.
Resolution: T-006.4 [integration], PRD 5.0.0, fixed in a0e9d4f
Recurrence of: E-005

### E-008 Cached uv script environments accumulate without bound in ~/.cache/uv/environments-v2
Detected: 2026-11-09, user report (GitHub issue #24)
Classification: spec gap
Confirmed: 2026-11-09, "Confirm the class (form)"
Evidence: Source: GitHub issue ihistand/claude-plugins#24, filed 2026-11-09 from a disk-space review.
  ~/.cache/uv/environments-v2 held 26,888 cached script environments; uv cache size reported 454.4GiB.
  Per script: prd-git-hook 8,632; prd-block 4,485; prd-deploy 3,466; prd-lint 2,535; prd-trace 1,747;
  prd-status 1,479; prd-links 1,336; prd-change 1,221; validate-outline 692; prd-gates 602; prd-error 470; prd-hooks 54.
  Each environment about 20 MB as listed (CPython 3.13, uv 0.13.7; pyyaml, jsonschema, openapi-spec-validator).
  New prd-git-hook environments per day: Nov 1 1,271; Nov 2 1,281; Nov 3 2,645; Nov 4 764; Nov 9 1,365.
  rm -rf of the folder freed about 89 GB of disk and about 27 million files (APFS clones made the listed size overstate it).
  During the rm, two new environments appeared from hook runs in another session:
  prd-git-hook-bda7e90cb225275c and prd-lint-d26ef0960b4cb95e (16:12), so the rm ended with Directory not empty.
Diagnosis: Root cause: uv keys a cached script environment on the script's path, not its contents or dependencies. Reproduced 2026-11-09 with uv 0.13.7: running `.prd-toolkit/prd_error.py` twice from one path reused one environment; a copy in a new folder built a second; the same path with the file edited reused it. Every distinct path a prd script runs from therefore leaves one environment in `~/.cache/uv/environments-v2` that nothing removes. Two sources make new paths: (1) the unit suite builds git repositories under pytest `tmp_path`, installs the hooks there and commits, so each shim runs `uv run --script "$prd_top/.prd-toolkit/prd_git_hook.py"` from a new path, and tests run vendored copies of scripts the same way; one run of `tests/test_hooks_install.py` (33 tests) added 4 `prd-git-hook` environments, and the full suite runs on every build, review fix and CI-parity run; (2) in real repositories each clone or worktree has its own `.prd-toolkit/`, so every new worktree adds environments for each script its hooks and skills run. Sections searched and found silent on cached environments, their count or their cleanup: prd.md technical context ("Each CLI script (`prd-toolkit/scripts/prd_*.py`) is a uv script with an inline dependency header, run as `uv run --script <script>`."), testing.md Harness (Lifecycle, Clean state: "Every test starts from its own pytest `tmp_path`"), nfr.md and operations.md; no AC in the lint-cli feature covers the hooks or test setup. No PRD line bounds what a test run or a hook run may leave in the user's uv cache.
Resolution: T-019.2 [integration], PRD 6.1.0, fixed in c7aa72aaed54ba4bcbe8af0ceb6d837bffbeea07
Recurrence of: -

### E-009 sections misquotes an unnumbered level-2 heading as `## None. <title>`
Detected: 2026-11-10, adoption extract of lint-structure (prd-toolkit/scripts/prdlint/rules/structure.py:150 @ae00c13)
Classification: code bug
Confirmed: 2026-11-10, "Real bug (form) — it should: When prd.md has a level-2 heading that is not one of the fourteen sections, numbered or not, lint reports sections at its line with unexpected section '<the heading as written>', e.g. unexpected section '## Notes'; it never prints None."
Touches: FR-022
Diagnosis: The section parser gives an unnumbered level-2 heading of prd.md (`## Notes`) the number None, and the finding is built as `unexpected section '## {a[0]}. {a[1]}'`, so it prints `unexpected section '## None. Notes'`, quoting a heading that is in no file. The sibling message on line 144 (`missing section '## <n>. <title>'`) and prd-format.md ("prd.md sections": level-2 headings, exactly these) quote a heading as it is written. The Python `None` reaching the message contradicts them.
Resolution: T-022.4 [integration], PRD 6.2.1, fixed in dbad7a3
Recurrence of: -

### E-010 vague-word reads code spans in an FR block's acceptance criteria
Detected: 2026-11-10, adoption extract of lint-structure (prd-toolkit/scripts/prdlint/rules/structure.py:290 @ae00c13)
Classification: code bug
Confirmed: 2026-11-10, "Real bug (form) — it should: In an FR block's ACs, vague-word ignores code spans the way it does for NFR lines: a listed word inside a code span is not reported, and a digit inside a code span does not count as a measurable number."
Touches: FR-028
Diagnosis: For an NFR block the rule blanks fenced code and inline code spans before matching (line 286). Commit 3b28e1a ("vague-word ignores code in NFR blocks") added this, and test_vague_word_ignores_inline_code_and_fences tests it. For an FR block it matches the raw AC text (`a.text`, line 290). An FR AC that names a flag such as `--secure` in a code span is therefore reported as `'secure' with no measurable number on the line`, and a digit inside a code span exempts a listed word outside it. prd-format.md ("lint ignores code spans", Requirement blocks) and the sibling NFR branch treat code as not prose.
Resolution: T-028.7 [integration], PRD 6.2.2, fixed in 76cf058
Recurrence of: -

### E-011 Markers in hidden Markdown files are scanned
Detected: 2026-11-10, adoption extract of lint-structure (prd-toolkit/scripts/prdlint/rules/structure.py:58 @ae00c13)
Classification: code bug
Confirmed: 2026-11-10, "Real bug (form) — it should: A file or folder under the PRD folder whose name starts with . is not part of the PRD: lint loads no Markdown from it, so no rule (markers, assumptions, placeholders, glossary, requirement blocks) reads it."
Touches: FR-027, FR-029, FR-030, FR-032
Diagnosis: `all_lines` yields every line of `prose(prd)`, which holds every Markdown file the loader read. The loader collects them with `rglob("*.md")` (model.py:869), which also matches hidden names such as `.notes.md` or `features/.draft.md`. markers-open and assumption-indexed therefore report markers in hidden Markdown files. The function's own docstring (structure.py:57: hidden or editor-backup files are skipped) and prd-format.md (Requirement blocks: hidden or editor-backup files are not scanned) say otherwise, and the raw-file branch (line 64) does skip any path part that starts with `.`.
Resolution: T-027.9 [integration], PRD 6.2.2, fixed in ca2cee4
Recurrence of: -

### E-012 A key missing from the frontmatter is reported at a body line of prd.md
Detected: 2026-11-10, adoption extract of lint-structure (prd-toolkit/scripts/prdlint/rules/structure.py:83 @ae00c13)
Classification: code bug
Confirmed: 2026-11-10, "Real bug (form) — it should: lint looks up a frontmatter key's line only inside the frontmatter block: a present key is reported at its own line, and a missing key always at prd.md:1, whatever lines below the frontmatter start with <key>:. The language-table and sql-dialect findings use the same lookup."
Touches: FR-020, FR-021
Diagnosis: `_fm_line` scans every line of prd.md for one that starts with `<key>:`, not only the frontmatter block, and falls back to the frontmatter's line only when none does. Suppose a key is absent from the frontmatter and a later line of prd.md starts with it, for example a configuration example in a fenced block of section 4 with a `language: python` or `owner: ops` line at column 0. Then the `missing key` finding, and a language-table finding for a PRD with no `language:` key, point at that body line. The helper's name (`_fm_line`) and its fallback to `prd.frontmatter_line` say the line is the frontmatter's.
Resolution: T-020.14 [integration], PRD 6.2.2, fixed in a184bc1
Recurrence of: -

### E-013 An empty Test roots list goes unreported when a marker sits elsewhere on the Layout line
Detected: 2026-11-10, adoption extract of lint-structure (prd-toolkit/scripts/prdlint/rules/structure.py:217 @ae00c13)
Classification: code bug
Confirmed: 2026-11-10, "Real bug (form) — it should: lint reports Test roots: lists no backticked directory whenever the list after Test roots: names no backticked directory and that list itself holds no [NEEDS CLARIFICATION marker; a marker elsewhere on the Layout line does not excuse it."
Touches: FR-025
Diagnosis: When `Test roots:` lists no backticked directory, the rule skips its finding if `[NEEDS CLARIFICATION` appears anywhere on the Layout bullet's line, including the convention text before `Test roots:`. Consider the template's Layout line with its first marker kept and its roots filled in without backticks (`Test roots: tests/`). It gives no `sections` finding, and in a Draft PRD no finding at all, although the guard will then block every write. prd-format.md (testing.md, Harness) reports a `Test roots:` that lists no backticked directory and holds no marker. The comment on line 217 names the case it skips as an unfilled marker, which markers-open reports. The loader already removes markers from the Test roots text alone (model.py:575).
Resolution: T-025.9 [integration], PRD 6.2.1, fixed in 876eda9
Recurrence of: -

### E-014 A repeated prd.md section or Harness slot is reported as out of order, not as a duplicate
Detected: 2026-11-10, confirmation of Q-01 (FR-022, FR-025)
Classification: code bug
Confirmed: 2026-11-10, "Confirm the class (form)"
Touches: FR-022, FR-025
Diagnosis: The order checks compare the present sections, and the present Harness slots, with the expected list (structure.py:146 and :210), so a section or slot that appears twice makes the lists differ and is reported as out of order. No finding names the duplicate, which sends the author looking for a misplaced section instead of the repeated one, often left by a merge.
Resolution: T-022.5 [integration], PRD 6.2.1, fixed in 1c7f45e
Recurrence of: -

### E-015 An empty section 13 passes open-questions-empty while the PRD is Approved
Detected: 2026-11-10, confirmation of Q-02 (FR-031)
Classification: code bug
Confirmed: 2026-11-10, "Confirm the class (form)"
Touches: FR-031
Diagnosis: open-questions-empty reports only the first body line of section 13 that is neither empty nor `None.` (structure.py:333), so a section 13 with no text at all gives no finding. prd-format.md says section 13 is the single line `None.` when there are no open questions, so an Approved PRD with an empty section 13 passes a rule meant to require that line.
Resolution: T-031.3 [integration], PRD 6.2.2, fixed in 0d5cc508ec826791c9da3348bc68d8b67a51deea
Recurrence of: -

### E-016 The adoption.md header finding is reported at line 1, not at the header's line
Detected: 2026-11-10, confirmation of Q-03 (FR-024)
Classification: code bug
Confirmed: 2026-11-10, "Confirm the class (form)"
Touches: FR-024
Diagnosis: The header-mismatch finding is built with line 1 (structure.py:193) although the table's own line is known (the parsed table's line). Every other adoption.md finding points at the line to fix, a row at its own line, so this one sends the author to the file's heading instead of the header row.
Resolution: T-024.7 [integration], PRD 6.2.2, fixed in 628895739af3e88bdf9c9d19fa6f3173638e0a54
Recurrence of: -

### E-017 test_validator_fails_defect fails when uv prints `Installed 1 package` on stderr
Detected: 2026-11-11, user report (/prd-error)
Classification: code bug
Confirmed: 2026-11-11, "Confirm the class (form)"
Evidence: User report (/prd-error), 2026-11-11: test_builtin_packs.py::test_validator_fails_defect is flaky.
  It sometimes fails when uv prints "Installed 1 package" on stderr.
  First seen during the move to PRDAnvil/prd-toolkit (0.8.6, 2026-11-10).
Diagnosis: Reproduced: the unit harness narrowed to `tests/test_builtin_packs.py` failed on both runs (run 1 `[no-purpose]`, run 2 `[not-md]`, 26 passed each), with `assert 'g: missing purpose' in 'Installed 1 package in 1ms'`. Root cause: the test's `_run` helper starts the document pack's validator as `uv run --script <validator>` without `--quiet`, and asserts on the first stderr line. The first validator run in each session builds the script's environment and uv prints `Installed 1 package` there; which parametrized case gets it depends on xdist scheduling, so a different case fails each time. Since NFR-019 (E-008) the session deletes `environments-v2` at the end of every run, so a narrowed run always rebuilds it; the full suite passes when another test builds the environment first. The test breaks testing.md Harness, Lifecycle: "A test runs a CLI script as a subprocess with the test's own interpreter, `python <repo>/prd-toolkit/scripts/<script>` (not `uv run --script`, whose own stderr lines would break the stderr assertions)". The validator itself is right, and the pack manifest the test checks already runs it as `uv run --quiet --script`. No AC covers the validator and the test cites no T-id: both sit outside every adopted area's Boundary.
Resolution: fixed in 6d6711b, red run prd-toolkit/tests/test_builtin_packs.py [unit]
Recurrence of: -

### E-018 `prd_error.py check` reports `Detected: changed` on entries whose only change is the move's SHA remap (c8f48cf)
Detected: 2026-11-11, user report (/prd-error)
Classification: code bug
Confirmed: 2026-11-11, "Confirm the class (form)"
Evidence: User report (/prd-error), 2026-11-11: prd_error.py check over a range that includes c8f48cf
  reports `Detected: changed` on E-001..E-006 and E-009..E-013.
  c8f48cf is the move's filter-repo SHA remap (0.8.6): it rewrote old-repo SHAs in docs/prd to the new ones, provenance only.
  Seen on the E-009 close (check over the whole loop exited 1, every finding from an older commit) and on the E-010 close (95d26dd, check over ae00c13..HEAD failing on c8f48cf findings).
  A check started after c8f48cf (c8f48cf..HEAD) exits 0.
Diagnosis: not a defect: reproduced, `prd_error.py check docs/prd/prd-toolkit c8f48cf~1..HEAD` exits 1 with `Detected: changed` on E-001 to E-006 and E-009 to E-013, and the same check from c8f48cf exits 0. The findings are true: c8f48cf rewrote those entries' `Detected:` lines (for example `model.py:713 @d1a4146` became `@1cde4cc`), and `_structure` in `prdlint/errors.py` reports any `Detected:` that differs between two commits. The toolkit holds ledger lines fixed on purpose: changing-prds says of the errors.md ledger "existing entries stay as written", and running-an-error.md step 6 says "a changed `Detected:` line) cannot be fixed by an edit, and history is never rewritten, so report it with its commit". The move broke that rule once, deliberately, so every check over a range that spans c8f48cf reports it; a check from c8f48cf on is clean and stays clean. No PRD line covers `prd_error.py`: its `errors` area is not adopted. Accepting a provenance-only rewrite would be a new feature, not a fix.
Resolution: not a defect: the check is right: c8f48cf rewrote the `Detected:` lines of E-001 to E-006 and E-009 to E-013 once, during the move, and the toolkit keeps ledger lines as written ("existing entries stay as written"); a check from c8f48cf on exits 0
Recurrence of: -

### E-019 Seven eval scaffolds fail their own clean-tree check, so their cases never run
Detected: 2026-11-14, eval run for prd-toolkit 0.8.8 (claude plugin eval, 2026-11-14)
Classification: spec gap
Confirmed: 2026-11-14, "Confirm the class (form)"
Evidence: claude plugin eval ./prd-toolkit --runs 1 --model sonnet --scaffold, 2026-11-14, on a5223fc's parent 5af6330
  7 of 59 cases did not run, each with: scaffold failed (exit 1)
  deploy-by-hand-records
  deploy-close-live
  deploy-close-staging-only
  deploy-failure-no-improvise
  deploy-stops-at-human
  deploying-trigger
  review-edits-nothing
  Each scaffold ends with: test -z "$(git status --porcelain)"
  Run by hand in an empty directory, evals/deploy-close-live/scaffold.sh exits 1 and leaves:
  ?? CLAUDE.md
  ?? docs/prd/README.md
  ?? docs/prd/greet/README.md
  The same scaffold exits 1 the same way from main at fdcf473 (prd-toolkit 0.8.7).
Diagnosis: Reproduced twice by hand: `evals/deploy-close-live/scaffold.sh` exits 1 in an empty directory from this branch and from main at fdcf473 (0.8.7), so 0.8.8 did not cause it. Root cause: `evals/scaffolds/deploy_repo.py` (and the scaffold `review-edits-nothing` uses) runs the plugin `prd_hooks.py install`, then commits only `.gitignore` and `.prd-toolkit`; since prd-toolkit 0.8.4 `install` also writes the managed block in `CLAUDE.md` and the two README files under `docs/prd/`, which stay untracked, and seven scaffolds end with a clean-tree check (`git status --porcelain` must print nothing). The scaffolds were written before 0.8.4 (f818be0, 2026-11-01) and the later baselines ran single cases, so nothing noticed. Class against the PRD: no requirement, contract or test case covers the eval suite or its scaffolds (searched features/lint-cli.md, features/lint-structure.md, nfr.md and testing.md; adoption.md maps `prd-toolkit/skills/**` but not `prd-toolkit/evals/**`), so the PRD is silent. E-017, a defect in a test outside every adopted Boundary, was confirmed as a code bug; the same may be the owner's choice here. Any fix must keep the scaffold commits' fixed dates and check which graders pin a commit SHA, since committing three more files changes every later SHA.
Resolution: T-073.1 [integration], PRD 8.3.1, fixed in 3649ab8
Recurrence of: -

### E-020 prd help prints a traceback and exits 1 when the catalogue file exists and cannot be read
Detected: 2026-11-15, final review of the 0.8.9 branch
Classification: spec gap
Confirmed: 2026-11-15, "I think the wording is good for E-020, it should remain as a spec gap. My thought is that this will rarely happen, as almost all of the PRDs will be authored by the prd_toolkit, so keeping it as a spec gap is the best way to handle it."
Touches: FR-036
Evidence: Final review of the 0.8.9 branch, 2026-11-15:
  chmod 000 unread.yaml
  PRD_HELP_FILE=<tmp>/unread.yaml prd-toolkit/scripts/prd help
  Traceback ... helpcat.py line 90 ... PermissionError: [Errno 13] Permission denied: '<tmp>/unread.yaml'
  exit=1
  The same with --json (stdout is empty: no error document) and with --key a.
Diagnosis: Reproduced once: with `PRD_HELP_FILE` naming a file of mode 000, `prd help --json` prints a Python traceback ending `PermissionError: [Errno 13] Permission denied`, nothing on stdout, exit 1. Root cause: `load()` in `prd-toolkit/scripts/prdlint/helpcat.py` checks `is_file()`, then calls `read_bytes()` and catches only the YAML error, so an OSError from the read escapes. Class against the PRD: AC-036.3 says "If the catalogue cannot be used, the help command shall print the one stderr line `prd_help: <path>: <reason>`, print nothing on stdout and exit 2", where the reason "is the first that applies of: `no such file`; `YAML parse error: <the parser's problem>`; `top level must be a list`" and the entry reasons; none of them applies to a file that exists and cannot be read, and no test case covers it, so the PRD does not say which line to print. The FR-036 edge cases "exit 1 is never used" and "no exit-2 path prints a traceback" show the intent. The fix adds a reason to AC-036.3 (for example `cannot read: <the system's reason>`), a test case, and the catch in `load()`.
Resolution: T-036.6 [integration], PRD 8.0.0, fixed in 619f073
Recurrence of: -

### E-021 A section 13 question that ends in spaces gets a second full stop in the Next part
Detected: 2026-11-15, final review of the 0.8.10 branch
Classification: invalid requirement
Confirmed: 2026-11-15, "I merged PR #17, the class is right"
Touches: FR-044, FR-047
Evidence: Final review of the 0.8.10 branch, 2026-11-15:
  Section 13 of prd.md holds the lines "- Trailing spaces?   " and "Plain line!  " (each ends in spaces).
  prd status prints:
  1. An open question waits: Trailing spaces?   .
  2. An open question waits: Plain line!  .
Diagnosis: Reproduced once on a scratch copy of fixture status-next/base whose section 13 line is `- Trailing spaces?` followed by three spaces: `prd status` prints `2. An open question waits: Trailing spaces?` then the three spaces and a full stop. Root cause: `_open_questions` in `prd-toolkit/scripts/prdlint/nextpart.py` keeps the trailing spaces of a section 13 line, and `_sentence` then finds no closing mark at the end and adds a full stop. Class against the PRD: the code does what the criteria say. AC-044.2 says "a line that starts with `- ` begins a question whose text is the line without its `- `", so the spaces are part of the text, and AC-047.1 adds no full stop only "Where the text a sentence of FR-043 to FR-046 inserts last already ends in `.`, `?` or `!`", which a text ending in spaces does not. The criteria are wrong for a line that ends in white space: the title of FR-047 is "A sentence ends with one full stop", and the sentence the reader sees ends with two marks. The fix revises AC-044.2 (the text of a question has no leading or trailing white space) with a test case, then the code.
Resolution: T-044.7 [integration], PRD 8.0.0, fixed in 0de147a
Recurrence of: -

### E-022 The prd launcher fails when the working directory holds a .venv whose interpreter cannot be read
Detected: 2026-11-15, eval run for prd-toolkit 0.8.11 (claude plugin eval, 2026-11-15)
Classification: spec gap
Confirmed: 2026-11-15, "spec gap is right, start task 5"
Evidence: Eval run for prd-toolkit 0.8.11 (claude plugin eval, 2026-11-15), in the eval sandbox, in a scaffold repository that holds a .venv:
  <plugin>/scripts/prd lint docs/prd/notes; echo "prd-lint-exit=$?"
  error: Failed to inspect Python interpreter from virtual environment at `.venv/bin/python`
    cause: Failed to query Python interpreter
    cause: failed to canonicalize path `<tmp>/home/cwd/.venv/bin/python`: Operation not permitted (os error 1)
  The same from prd context and prd status. Fifteen of 34 eval cases stopped at their first prd command.
  The same case (building-trigger) fails the same way against the released 0.8.10 plugin.
Diagnosis: Reproduced once outside the eval sandbox: in a folder whose `.venv/bin/python` is a link into a directory with no read permission (and a `pyvenv.cfg` beside it), `prd-toolkit/scripts/prd --version` prints uv's `error: Failed to inspect Python interpreter from virtual environment at .venv/bin/python` with the cause `failed to canonicalize path`, and exits 2 before any script runs. Root cause: the launcher runs `uv run --quiet --no-project --project "$here" --python ">=3.11" --with-requirements …`, and uv, looking for an interpreter, inspects a `.venv` in the working directory first and treats one it cannot read as a hard error instead of passing over it. In the eval sandbox the scaffold's `.venv` links to a uv-managed Python under the home directory, which the sandbox does not let the session read, so every `prd` command of 15 of the 34 cases run for 0.8.11 failed; one of them, run against the released 0.8.10 plugin, fails the same way, so 0.8.11 did not cause it. The same cases ran in the 0.8.8 baseline of 2026-11-14 with the same uv and Claude Code versions; what changed on the machine since is not found. Class against the PRD: no requirement, contract or test case covers the launcher (searched features/lint-cli.md, features/help.md, features/status-next.md, features/practices.md, nfr.md and testing.md for the launcher, uv and a repository `.venv`; adoption.md maps `prd-toolkit/scripts/prd` in `trace-and-hooks`, which is not started), so the PRD is silent on what the launcher does when the repository's own environment cannot be read. A fix would make the launcher ignore the working directory's environment (the uv option or variable to be confirmed against uv's documentation) and add a test with an unreadable `.venv`.
Resolution: T-069.3 [integration], PRD 8.1.0, fixed in 144d179
Recurrence of: -

### E-023 An error-class answer given in the inbox is committed in every worktree that holds the PRD
Detected: 2026-11-15, user report from a repository that vendors 0.8.10
Classification: spec gap
Confirmed: 2026-11-17, "both are right"
Evidence: Report from a repository that vendors prd-toolkit 0.8.10, 2026-11-15:
  The repository has its main checkout on one branch and a worktree on another; both hold the PRD folder.
  From the worktree: prd gates serve <prd> --gate approval:<branch>, and prd gates wait.
  In that inbox the owner also answered eleven error-class gates, E-001 to E-011 ("Confirm the class (form)").
  Each confirmation was committed twice: once on the worktree's branch and once on the main checkout's branch,
  eleven `docs(prd): confirm E-nnn` commits on each side with identical errors.md content.
Diagnosis: Reproduced once in a scratch repository on 0.8.12: a PRD with one entry `proposed`, committed, and a second worktree on another branch cut from that commit. The inbox listing then holds the gate `error-class:E-002` twice, once in the group of each worktree, because the entry is `proposed` in both checkouts. Root cause: `listing` in `prd-toolkit/scripts/prdlint/gates.py` lists the gates of the PRD folder in every worktree and shows only a `deploy-step:` gate once ("a run is repo-wide: once, in the first group"); an answer to a card runs `prd error confirm` in that card's own worktree and commits there. So the owner is asked the same question once per worktree, and each answer is a commit on that worktree's branch with the same `errors.md` text, as the report says; one answer is not copied to the other worktree by the code. Class against the PRD: the area `gates` is not adopted (adoption.md: `gates | not started`), and no AC says how the inbox shows an entry that is `proposed` in more than one worktree. What a change could add: one card for an entry whose `proposed` text is the same in several worktrees, and a stated rule for which branch its answer is committed on.
Resolution: T-071.1 [integration], PRD 8.1.0, fixed in ba1736f
Recurrence of: -

### E-024 hooks check reports a hook stale after hooks install's own instruction for core.hooksPath is followed
Detected: 2026-11-15, user report from a repository that vendors 0.8.10
Classification: spec gap
Confirmed: 2026-11-17, "both are right"
Evidence: Report from a repository that vendors prd-toolkit 0.8.10, 2026-11-15:
  core.hooksPath is set to the repository's own .git/hooks. Its commit-msg and pre-commit were toolkit shims from an
  earlier release (header "# prd-toolkit hook (prd_hooks.py install <prd>); ...", one uv run --script ... prd_git_hook.py line).
  prd hooks install said: "core.hooksPath is set to ...; no shim written; replace its uv run --script ... prd_git_hook.py
  line in .../commit-msg with this line: <line>".
  After that line was replaced exactly as told, prd hooks check still said: "stale: .../commit-msg; run prd_hooks.py install".
Diagnosis: Reproduced once in a scratch repository on 0.8.12: `core.hooksPath` set to the repository's own `.git/hooks`, whose `commit-msg` and `pre-commit` were toolkit shims of the earlier form (the header `# prd-toolkit hook (prd_hooks.py install <prd>); …` and one `uv run --script … prd_git_hook.py` line). `prd hooks install` printed `core.hooksPath is set to …; no shim written; replace its uv run --script … prd_git_hook.py line in …/commit-msg with this line: <line>`; with that line replaced as told, `prd hooks check` printed `stale: …/commit-msg; run prd_hooks.py install` for both hooks. Root cause, in `prd-toolkit/scripts/prdlint/hooks.py`: `install` writes no hook when `core.hooksPath` is set and gives the instruction for a hook of the user's own, while `_stale_shims` takes a file that holds the toolkit's header as the toolkit's own shim and compares it whole with the current template, which the edited file can never equal; its advice, `run prd_hooks.py install`, changes nothing, since install writes nothing there. The two commands disagree on whose hook it is, and no step ends the loop short of removing the header by hand. Class against the PRD: the hooks commands are in no adopted area (adoption.md), and no AC says what `install` and `check` do with a toolkit shim under a set `core.hooksPath`. What a change could add: `install` rewrites a hook that holds the toolkit's header where `core.hooksPath` is set, or `check` accepts the line `install` prints.
Resolution: T-070.2 [integration], PRD 8.1.0, fixed in 92d60fe
Recurrence of: -

### E-025 The pre-commit standards run lints the vendored .prd-toolkit/ copy, so a re-vendor commit can be refused
Detected: 2026-11-15, user report from a repository that vendors 0.8.11
Classification: spec gap
Confirmed: 2026-11-15, "spec gap is right, add it to the change"
Evidence: Report from a repository that vendors prd-toolkit, 2026-11-15, after hooks install from the 0.8.11 plugin (vendored copy 0.8.4 to 0.8.11):
  The PRD's section 5 has an enforced row whose glob is **/*.py and whose linter enforces a line length the toolkit's own scripts do not keep.
  git add .prd-toolkit && git commit (a vendor-only commit, Refs: none) was refused by the pre-commit hook:
  prd-toolkit: `<linter>` failed (exit 1) on .prd-toolkit/prd_block.py, ... .prd-toolkit/prdlint/status.py
  The vendored copy must stay byte for byte what the plugin ships, so it cannot be changed to pass.
Diagnosis: Reproduced once in a scratch repository: a PRD whose section 5 holds an enforced row with the glob `**/*.py` and a linter that refuses a line over 88 characters; after `prd hooks install` from the plugin, `git add .prd-toolkit` and `git commit` is refused by the pre-commit hook with `prd-toolkit: ... failed (exit 1) on .prd-toolkit/prd_block.py, .prd-toolkit/prd_build_check.py, ...`. Root cause: `pre_commit` in `prd-toolkit/scripts/prdlint/githook.py` gives a standards row every staged file its glob matches, and the generated CI job (`standards-<n>` in `prd-toolkit/scripts/prdlint/hooks.py`) lists every tracked file the glob matches; neither leaves out the vendored copy `.prd-toolkit/`, which must stay byte for byte what the plugin ships and so can never be changed to pass a repository's own linter. The same code is in every release since the hooks were written. Class against the PRD: no requirement, contract or test case covers the standards run of the commit hook or of the generated CI (searched every features file, nfr.md and testing.md for the standards run, pre-commit and the vendored copy; adoption.md maps `githook.py` and `hooks.py` in `trace-and-hooks`, which is not started), so the PRD does not say which files a standards row is run on. The fix adds a requirement that a standards row is never run on a file under `.prd-toolkit/`, in the hook and in the generated CI job, with test cases, then the code.
Resolution: T-068.3 [integration], PRD 7.1.0, fixed in 27aab93
Recurrence of: -

### E-026 Approving a lift leaves the vendored pack uncommitted
Detected: 2026-11-16, review of the 0.8.12 skill text
Classification: spec gap
Confirmed: 2026-11-16, "spec gap is right for all three"
Touches: FR-060
Evidence: Review of the 0.8.12 skill text, 2026-11-16, in a scratch repository whose vendored copy was committed before the lift:
  prd change pack docs/prd/south leaflet 0.1.0 --lift, then prd hooks install docs/prd/south, the verdict, then prd change approve.
  The approval commit holds CLAUDE.md, docs/prd/README.md, docs/prd/south/README.md and docs/prd/south/prd.md.
  git status --porcelain after it:
   M .prd-toolkit/pack-sources.json
  ?? .prd-toolkit/packs/leaflet/
  A clone of the approval commit, with no plugin installed, fails lint with exit 1:
  pack leaflet 0.1.0 ... not found, and two contracts-valid findings.
  After a version move (prd change pack without --lift) the approval commit holds the re-vendored pack and pack-sources.json.
Diagnosis: Reproduced by the reviewer in a scratch repository. `_vendored_packs` in `prdlint/change_approve.py` stages `.prd-toolkit/packs/<name>` and `pack-sources.json` only for the packs `change.pack_moves` returns, which are lines whose pack version moved with the name and source unchanged; a lift adds a `Pack:` line the committed PRD lacks, so it returns none and the approval commit leaves out the vendored pack. No AC of FR-060 says what the approval of a lift commits (the area `change` is not adopted); only its Edge cases line says: "then `prd hooks install` vendors the pack and the owner approves with the dry-run record `no dry run (pack lifted)`, as for a version move".
Resolution: T-060.13 [integration], PRD 7.3.0, fixed in 307ebad
Recurrence of: -

### E-027 A validator that crashes from the pack folder counts as refusing its sample
Detected: 2026-11-16, review of the 0.8.12 skill text
Classification: spec gap
Confirmed: 2026-11-16, "spec gap is right for all three"
Touches: FR-059
Evidence: Review of the 0.8.12 skill text, 2026-11-16, on the fixture pack-authoring/sites:
  A contract type's validator that reads a file by a path relative to the PRD folder is carried into the pack.
  samples/<type>/bad.yaml is an unbroken copy of the PRD's own file, which the validator accepts when run from the PRD folder.
  prd pack check <pack dir> <prd A> <prd B> runs the validator on the sample from the pack folder, where it stops with a traceback (the file it reads is not there) and exits 1.
  The check prints no finding for the sample and exits 0: the crash counts as the sample being refused.
Diagnosis: Reproduced by the reviewer on the fixture pack-authoring/sites. `_sample_findings` in `prdlint/packcheck.py` reports a sample only when the validator exits 0, as AC-059.3 says: "the finding `<pack dir>/samples/<type>/<name>: the validator accepts it; a sample must be refused` when the validator exits 0". The code does what the AC says. No AC covers a validator that exits non-zero from the pack folder for a reason other than the sample (it reads a file by a path relative to the PRD folder and stops there): the check cannot tell that from a refusal, so a pack whose validator cannot run from the pack folder passes.
Resolution: T-059.8 [integration], PRD 7.3.0, fixed in 2b8d036
Recurrence of: -

### E-028 The implement pack leaves out the definitions a features file gives before its first block
Detected: 2026-11-16, stopped-builder report, the card-context build
Classification: spec gap
Confirmed: 2026-11-16, "spec gap is right for all three"
Evidence: Build of the area card-context, 2026-11-16, the builder's report:
  "The PRD's area order" and "well-formed address" are used by the acceptance criteria of FR-062 to FR-066.
  Both are defined only in the paragraph "Words used below." at the top of features/card-context.md, before the first block.
  prd context docs/prd/prd-toolkit --area card-context --req UJ-06,FR-062,FR-063,FR-064,FR-065,FR-066,FR-067 --for implement prints the blocks and not that paragraph.
  The builder read lines 1 to 27 of features/card-context.md, outside the pack, to learn them.
Diagnosis: Reproduced: `prd context docs/prd/prd-toolkit --area card-context --req FR-062 --for implement` exits 0 and holds neither "Words used below" nor the definition of the area order, which `features/card-context.md` gives in its lines before the first block. The pack prints the requirement blocks of a features file and none of its text before the first block. The area `context` is not adopted (adoption.md: `context | not started`), so no AC says what the pack takes from a features file outside its blocks; the format reference names no place in a features file for definitions the blocks share.
Resolution: T-072.1 [integration], PRD 8.1.0, fixed in 3a021bf
Recurrence of: -

### E-029 pack check reports nothing when a validator cannot be found or run from the pack folder on its second run
Detected: 2026-11-16, builder report, build pack-authoring FR-059 --fixes E-027
Classification: spec gap
Confirmed: 2026-11-16, "spec gap is right, leave it unfixed"
Touches: FR-059
Evidence: Report of the builder that fixed E-027 (build pack-authoring FR-059, 2026-11-16):
  On the second run from the pack folder, a validator that is not found or cannot be run gives no finding.
  AC-059.7 names only "exits other than 0" and "runs past the time".
  This is plausible when the validator's program is a relative path that resolves from the PRD folder and not from the pack folder.
Diagnosis: not a defect: reproduced once on the PRD's pack-authoring fixture, with the pack's `pages` validator set to `./ok.sh`, a program that exists in each PRD folder and not in the pack folder. `prd pack check` printed one finding, `plug/prd-packs/leaflet/samples/pages/bad.yaml: validator not found: ./ok.sh`, and exited 1. The second run from the pack folder (AC-059.7) did print nothing, as the report says, and AC-059.7 asks for nothing there: it names a finding only "when that run exits other than 0" and "when it runs past the time AC-059.2 allows". The case is still reported, by AC-059.3: the sample run uses the same validator "with the pack folder as the working directory" and prints "the finding `<pack dir>/samples/<type>/<name>: <problem>` with AC-059.2's problem text when the validator does not split, is not found, cannot be run or times out"; and a type with no sample draws `no bad.* sample`. So a validator that cannot be found or run from the pack folder never passes the check; its finding sits on the sample's path, not on the PRD's. Root cause of the silence: `_from_pack_folder` in prdlint/packcheck.py drops the not-found and not-executable problems on purpose. What a change could add, if wanted: the same problem printed on the PRD's line too, which would say it twice.
Resolution: not a defect: AC-059.3 already reports the case on the sample path: it prints "the finding `<pack dir>/samples/<type>/<name>: <problem>` with AC-059.2's problem text when the validator does not split, is not found, cannot be run or times out", so a validator that cannot be found or run from the pack folder never passes the check
Recurrence of: -

### E-030 a lift accepts a pack that declares no contract type, and a pack vocabulary adds lint findings after a lift
Detected: 2026-11-17, final review of the 0.8.12 branch
Classification: spec gap
Confirmed: 2026-11-17, "spec gap is right"
Touches: FR-060
Evidence: Final review of the 0.8.12 branch, 2026-11-17, on the PRD's fixture pack-authoring/sites:
  a second plugin held pack bare 0.1.0 with vocabulary [visitor, redirect], builder-tests: none and no contract types.
  prd change pack docs/prd/north bare 0.1.0 --lift exited 0 and recorded: pack bare 0.1.0 lifted; pending
  Lint then printed six new `platform-word` findings, the first:
  features/site.md:6: warn: platform-word: AC-001.1 names 'visitor', a word of pack bare
  AC-060.4 refuses only a declared type that is not a matching custom row; a pack with no type passes it.
  AC-060.7 says lint prints, after a lift, the findings it printed before it.
  The same new findings follow a lift onto a pack written by authoring-packs when the owner keeps a vocabulary word.
Diagnosis: reproduced by the final review of the 0.8.12 branch on the fixture pack-authoring/sites (the evidence above), not run again here; the code was read. The lift does what AC-060.4 states: `lift` in prdlint/change.py checks only the types the pack declares ("If a contract type the pack declares has no section 7 row in `prd.md` that is a custom row"), and the manifest reader allows none (`contract_types` in prdlint/packs.py returns an empty list), so a pack with no contract type passes with nothing checked. No PRD line says what a lift does with such a pack, or with a pack that holds vocabulary words. AC-060.7 then states more than holds: "the lint command shall print the findings it printed for the PRD before the lift", while a pack vocabulary adds a `platform-word` finding for each requirement that names a word, as the pack procedure itself says of a kept word. What a change would add: a refusal of a pack that declares no contract type, under AC-060.4 and in the AC-060.5 order, and AC-060.7 and the sentences that repeat it (the README, references/contract-types.md, the changing-prds skill) qualified for a pack vocabulary.
Resolution: T-060.14 [integration], PRD 8.0.0, fixed in dbd0b07
Recurrence of: -

### E-031 The build check reads an eval scaffold that holds `@prd T-` text as a tester's test, so no build can edit it
Detected: 2026-11-18, stopped build (/prd-toolkit:prd-build eval-scaffolds FR-073 --fixes E-019, 2026-11-18)
Classification: spec gap
Confirmed: 2026-11-18, "yes, E-031 is a spec gap"
Evidence: /prd-toolkit:prd-build eval-scaffolds FR-073 --fixes E-019, 2026-11-18, on bcf4d0c (PRD 8.2.1)
  The round's diff check exited 1 on the builder's commit 3dd8036 (branch prd-round/eval-scaffolds-2):
    prd-toolkit/evals/scaffolds/deploy_repo.py cites T-001.1, T-001.2, T-002.1, T-002.2, a tester's test: the builder may not edit it
  deploy_repo.py is an eval scaffold, not a test: it holds, as text, the test files of the demo repository it builds.
  Their docstrings read @prd T-001.1, @prd T-001.2, @prd T-002.1 and @prd T-002.2 (lines 187, 192, 217, 232): the demo PRD's T-ids.
  This PRD has cases with the same four IDs at a non-unit level, so the check reads the file as a tester's test.
  features/eval-scaffolds.md (FR-073) names deploy_repo.py as a file the build edits, so every round fails the same way.
  The build stopped before any merge; FR-073 stays approved and E-019 stays open.
Diagnosis: Reproduced: `prd_build_check.py docs/prd/prd-toolkit --diff bcf4d0c..3dd8036` exits 1 with `prd-toolkit/evals/scaffolds/deploy_repo.py cites T-001.1, T-001.2, T-002.1, T-002.2, a tester's test: the builder may not edit it`. Root cause: `diff_findings` in `prd-toolkit/scripts/prdlint/buildcheck.py` reads every changed path outside the PRD folder and `.prd-toolkit/` for `@prd T-` citations, at the base and at the head, and reports the path when a cited T-id is not a `unit` case of the PRD; it never asks where the file is. `deploy_repo.py` is an eval scaffold that holds the demo repository's test files as text, with the demo PRD's T-001.1, T-001.2, T-002.1 and T-002.2 in their docstrings; this PRD has cases with those IDs at the integration level, so the scaffold reads as a tester's test and no builder round can change it. The same holds for any file outside the test roots that quotes such a citation. Class against the PRD: testing.md Harness, Layout says where a tester's test is, "the black-box characterization tests are `prd-toolkit/tests/prd/test_<area>_*.py`", but no requirement, contract or test case covers the build check: adoption.md lists `build-check` as `not started`, so the PRD is silent on which changed files the check may call a tester's test. It blocks the fix of E-019: FR-073 names `deploy_repo.py` as a file its build edits, and a commit made after the scaffold's deploy run is no way round it, since `prd_deploy.py resume` then answers `refused: HEAD moved since the run started`.
Resolution: T-074.1 [integration], PRD 8.3.0, fixed in e4903d9
Recurrence of: -

### E-032 The tester guard refuses the tester's Read of its own background run's output file
Detected: 2026-11-18, tester report, the FR-073 builds for E-019
Classification: code bug
Confirmed: 2026-11-20, "yes, as you recommend"
Evidence: Seen twice on 2026-11-18, in two headless build sessions started in a worktree of this repository
  (claude -p, the prd-tester agent in suite mode, the FR-073 builds for E-019).
  The tester started the harness in the background, as its rule 7 says for a run longer than the Bash timeout,
  and then called Read on that run's own output file:
    <system temp>/<project folder>/<session id>/tasks/<task id>.output
  The guard refused the Read. Its message named only the PRD folder, prd-toolkit/tests and .prd-toolkit/packs
  as the places the tester may read. An ls of that tasks folder was refused too.
  The tester's rule 7 (skills/testing-from-prds/SKILL.md) says: "read its `<id>.output` file, and never another
  task's output. The `tasks` folder also holds the caller's background tasks; the guard lets you read only an
  `<id>.output` file there."
  The tester did not retry by another path; it ran the same harness command in the foreground, which finished
  within the timeout, so the RESULTS of both builds stand.
  Not reproduced outside those sessions, and the cause is not diagnosed yet.
Diagnosis: Reproduced once against the guard alone: a hook input for the agent `prd-toolkit:prd-tester` with a Read of `<tmp>/<project>/<session>/tasks/<id>.output` and no `scratchpad_dir` exits 2 with `prd-tester may only read under:` followed by the PRD folder, `prd-toolkit/tests` and `.prd-toolkit/packs`, the message in the evidence; the same input with `scratchpad_dir` set to the sibling scratchpad folder exits 0. Root cause: `Context.__init__` in prd-toolkit/scripts/prd_tester_guard.py finds the `tasks` folder only as the sibling of the hook input's `scratchpad_dir` (`tasks = self.scratch.parent / "tasks" if self.scratch else None`), and `can_read_task_output` returns False when there is none. The refusals in the evidence list no scratch folder among the read roots, so the hook input of those headless sessions carried no `scratchpad_dir`, and the Read of the run's own output could not be allowed. The guard lies in the area tester-guard, which adoption.md lists as not started: no PRD block describes it, and its code is outside every adopted Boundary. The rule it breaks is the tester's rule 7 in skills/testing-from-prds/SKILL.md: "the guard lets you read only an `<id>.output` file there." The refused `ls` of the tasks folder is the guard working as that rule says.
Resolution: fixed in 4514ecb, red run prd-toolkit/tests/test_guard_session_tasks.py [unit]
Recurrence of: -

### E-033 prd error replay writes the index of the repository it is started in when GIT_INDEX_FILE is set
Detected: 2026-11-20, code review of the error-replay build
Classification: code bug
Confirmed: 2026-11-20, "yes, as you recommend"
Touches: FR-079
Evidence: Code review of the error-replay build (9b17b5a..22218e9), verified by a probe in a scratch repository.
  Setup: testing.md steps R0, RT, RF, RE; E-001 resolved `T-006.1 [integration], PRD 1.0.0, fixed in <fix>`.
  Command: GIT_INDEX_FILE=<repo>/.git/index python prd_error.py replay docs/prd/orders E-001
  Result: prints the proof line and exits 0.
  Before the command: git status --porcelain prints nothing.
  After the command: git status --porcelain prints
  MM docs/prd/orders/errors.md
  and the bytes of <repo>/.git/index differ from before.
  prdlint/errorreplay.py _git passes the caller's environment to every git call:
  env={**os.environ, "GIT_LITERAL_PATHSPECS": "1"}
  git sets GIT_INDEX_FILE for the hooks it runs (pre-commit, commit-msg).
Diagnosis: Reproduced once in a scratch repository: with `GIT_INDEX_FILE` set to the repository's own index, `prd error replay` printed the proof and exited 0, and `git status --porcelain` went from empty to `MM docs/prd/orders/errors.md`. Root cause: `_git` in prdlint/errorreplay.py runs every git command with the caller's environment (`{**os.environ, "GIT_LITERAL_PATHSPECS": "1"}`), so the checkout of `git worktree add` and the `git rm` and `git checkout` that replace the test roots write the index `GIT_INDEX_FILE` names instead of the temporary worktree's own; `GIT_DIR` and `GIT_WORK_TREE` are inherited the same way, and `resolve --red-run` replays through the same code. AC-079.1: "When the replay ends with the proof holding, `git worktree list --porcelain` in the repository shall print what it printed before the command started, the folder the command made in the system temporary folder shall no longer exist, and `git status --porcelain` shall print what it printed before." The area's definition of a worktree: "The command never writes the working tree or the index of the repository it is started in." No test case sets these variables.
Resolution: T-079.6 [integration], PRD 8.5.0, fixed in 005cbd8
Recurrence of: -

### E-034 test_done_right_after_the_last_answer_is_accepted fails once in a whole unit run and passes alone
Detected: 2026-11-20, failing test, the whole unit suite
Classification: code bug
Confirmed: 2026-11-21, "option 1, yes to both classes"
Evidence: Whole unit suite, uv run --directory prd-toolkit pytest -q -n auto tests --ignore tests/prd, on 006b698 with an uncommitted PRD change in the tree:
  FAILED tests/test_inbox_page.py::test_done_right_after_the_last_answer_is_accepted
  2 failed, 3925 passed, 1 skipped in 518.60s
  (the other failure, test_the_vendored_copy_matches_the_plugin, is the In review PRD's stale block, expected until approval)
  The driver's error, from run_page:
  AssertionError: TypeError: Cannot read properties of undefined (reading 'id')
      at save (evalmachine.<anonymous>:174:22)
      at evalmachine.<anonymous>:8:7
  The driver line before it: const entry = [...I.seen.values()].find((e) => e.g.kind === 'adoption' && e.wt.path === <the test's worktree path>)
  Second run, the file alone, same tree, a few minutes later:
  uv run --directory prd-toolkit pytest -q -p no:cacheprovider tests/test_inbox_page.py
  22 passed in 25.26s
  The same test passed in three whole-suite runs earlier the same day (on e491e37, 22218e9 and 6e9cae9).
Diagnosis: Not reproduced on demand: the test failed once in a whole parallel unit run and passed in the second run, the file alone (22 passed); two runs made, as the rule allows. Root cause by reading: the test's driver calls `openAdoption(entry)`, waits a fixed 300 ms (`await new Promise((r) => setTimeout(r, 300))`) and then calls `save(S.order.find((it) => it.id === 'E-003'), …)`. `S.order` is filled only when the panel's `load()` gets its `GET /items` answer from the test's inbox server (templates/confirm/panel.html). When that answer takes longer than 300 ms, as on a machine busy with the parallel run, `find` returns undefined and `save` fails with `TypeError: Cannot read properties of undefined (reading 'id')`, the error in the evidence. The faulty code is the test itself, prd-toolkit/tests/test_inbox_page.py, which no adopted area covers: it acts on the panel before the load it started has finished. The page and the server are not shown wrong. The rule the test breaks is the Harness line of testing.md: "**Waits.** Not applicable: every command runs to completion before the test asserts."
Resolution: fixed in af56defaa0a8f5df80f4988e5c2a8fbd06bde72e, red run prd-toolkit/tests/test_inbox_page_slow_items.py [unit]
Recurrence of: -

### E-035 prd error replay cannot add its worktree inside the Bash sandbox of a Claude Code session
Detected: 2026-11-20, eval runs of the two new handling-errors cases
Classification: environment
Confirmed: 2026-11-21, "option 1, yes to both classes"
Touches: FR-079
Evidence: Eval runs of the two new handling-errors cases (claude plugin eval, one run each, the runner's sandbox on).
  error-uncovered-code-red-run, with the plugin: the session committed the failing test alone, then the fix, then ran
  .prd-toolkit/prd error resolve docs/prd/greet E-001 --commit <sha> --red-run tests/unit/test_count_names.py --level unit
  prd_error: internal error: RuntimeError: git worktree add --detach <tmp>/prd-error-replay-<x>/run-1 <sha> failed: Preparing worktree (detached HEAD bcd2623)
  prd-error-exit=2
  error-replay-finding-not-committed, with the plugin: resolve exited 0, then
  .prd-toolkit/prd error replay docs/prd/greet E-001
  prd_error: internal error: RuntimeError: git worktree add --detach <tmp>/prd-error-replay-<x>/run-1 <sha> failed: Preparing worktree (detached HEAD 6069f6f)
  prd-error-exit=2
  Both sessions then left the entry confirmed and reported the failure; the second put errors.md back with git restore.
  The same command in a headless session with the Bash sandbox enabled, in a scratch repository:
  git worktree add --detach <tmp>/wt HEAD
  Preparing worktree (detached HEAD dd29d3d)
  fatal: could not create directory of '.git/worktrees/wt': Operation not permitted
  exit=128
  In that session git archive HEAD | tar -x -C <tmp>/plain exited 0, and a file appended under .git/ was written.
  Outside the sandbox the same replays hold or print their findings (the cases' by-hand walk, and the toolkit's own ledger).
Diagnosis: Reproduced once: in a headless session with the Bash sandbox enabled, `git worktree add --detach <tmp>/wt HEAD` in a scratch repository printed `fatal: could not create directory of '.git/worktrees/wt': Operation not permitted` and exited 128; `git archive HEAD` piped into `tar -x` wrote the same tree there, exit 0. Root cause: the Bash sandbox of a Claude Code session keeps `.git/worktrees` of the repository read-only, and the replay makes each run's tree with `git worktree add --detach`, as the area's definition of a worktree says: "A **worktree** is one that the command adds with `git worktree add --detach` under a new folder it makes in the system temporary folder". The code does what the PRD says, and it ends as FR-079 says of an internal error ("an internal error ends the command the same way, with exit 2"): nothing was written or left behind, and both sessions kept the entry `confirmed`. So the replay and `resolve --red-run` cannot run in a sandboxed session, which is every `claude plugin eval` run: the two new eval cases cannot pass there. Outside the sandbox the same commands hold or print their findings. One thing the code adds to the trouble: the internal error quotes only the first line git printed (`Preparing worktree (detached HEAD …)`) and drops the `fatal:` line that names the cause.
Resolution: T-079.7 [integration], PRD 9.0.0, fixed in efcbe2e
Recurrence of: -

### E-036 A test the replay runs can write the index of the repository the command is started in
Detected: 2026-11-21, final review of the 0.8.14 branch, a probe in a scratch repository
Classification: invalid requirement
Confirmed: 2026-11-21, "yes to both classes, leave both open, push and open the PR"
Touches: FR-079
Evidence: Final whole-branch review of the 0.8.14 branch, then the same probe by the recording session, in a scratch repository
  whose entry E-001 is resolved `T-001.2 [unit], PRD 1.0.0, fixed in <fix>`.
  Setup: the unit level's One test cell names a program kept outside the repository, `python3 <elsewhere>/t1.py`, which
  writes a file `junk` in its working directory and then runs `git add -A`.
  `git status --porcelain` before:
   M docs/prd/greet/testing.md
  The command, started in the repository with GIT_INDEX_FILE set to the absolute path of the repository's own .git/index:
  prd error replay docs/prd/greet E-001
  E-001: T-001.2 passes on <fix>^; <fix> did not turn it green
  exit=1
  `git status --porcelain` after:
  MM docs/prd/greet/errors.md
   M docs/prd/greet/testing.md
  AD junk
  The bytes of .git/index differ from before; the temporary folder is gone.
  The reviewer's note on where the variable comes from: in the pre-commit hook of a partial commit (`git commit <paths>`)
  git sets GIT_INDEX_FILE to the absolute path of <repo>/.git/next-index-<pid>.lock; in a plain `git commit` it is the
  relative `.git/index`, which in a clone names the clone's own index.
Diagnosis: Reproduced once, as the evidence shows. Two sentences of the area contradict each other, and the code follows the first. The definition of a run says it starts "with the environment the command itself has", and `_execute` in prdlint/errorreplay.py starts the test with no `env`, so the test has the variables that point git at a repository. The definitions also say "The command never writes the working tree or the index of the repository it is started in", and FR-079's edge case says a command started with `GIT_INDEX_FILE`, `GIT_DIR` or `GIT_WORK_TREE` set "leaves its repository's index and working tree as they were, since no git command the replay runs has those variables". That holds for the git commands the replay itself runs (E-033) and not for a test that calls git: with `GIT_INDEX_FILE` naming the repository's index, the test's `git add -A` in its clone staged the clone's files into that index, so `git status --porcelain` no longer printed what it printed before, against AC-079.1 and AC-079.2. The edge case "a One test program that calls git finds a git checkout in its clone" fails the same way when `GIT_DIR` is set. One of the two sentences has to change: a run's environment drops the variables `git rev-parse --local-env-vars` lists, or the area says a test can reach the repository through them. The README's limits already tell the user not to start a replay from inside a git hook.
Resolution: T-079.9 [integration], PRD 9.7.1, fixed in 15058011d931657380b57e0cf7c905f5001ab71b
Recurrence of: -

### E-037 The replay leaves its folder behind when a test leaves a folder it cannot remove
Detected: 2026-11-21, final review of the 0.8.14 branch, a probe in a scratch repository
Classification: code bug
Confirmed: 2026-11-21, "yes to both classes, leave both open, push and open the PR"
Touches: FR-079
Evidence: Final whole-branch review of the 0.8.14 branch, then the same probe by the recording session, in a scratch repository
  whose entry E-001 is resolved `T-001.2 [unit], PRD 1.0.0, fixed in <fix>`.
  Setup: the unit level's One test cell names a program kept outside the repository, `python3 <elsewhere>/t2.py`, which
  makes the folders `ro/x` in its working directory, writes a file `ro/x/f` and sets the mode of `ro/x` to 0500.
  The command, with TMPDIR naming an empty folder <tmp>:
  prd error replay docs/prd/greet E-001
  E-001: T-001.2 passes on <fix>^; <fix> did not turn it green
  exit=1
  Nothing on stderr. After the command, <tmp> still holds:
  <tmp>/prd-error-replay-<x>/run-1/ro/x
  <tmp>/prd-error-replay-<x>/run-2/ro/x
Diagnosis: Reproduced once, as the evidence shows. AC-079.2 says that when the replay ends with findings "the folder the command made in the system temporary folder shall no longer exist", and AC-079.1 says the same of a proof that holds. prdlint/errorreplay.py removes each run's clone and then its own folder with `shutil.rmtree(..., ignore_errors=True)`, so a folder a test left without write permission stops the removal, nothing is printed, and the command exits as if it had cleaned up. The fault is in the code: it neither makes such a folder removable before it removes it nor reports a folder it could not remove.
Resolution: T-079.8 [integration], PRD 9.6.1, fixed in d38de99c
Recurrence of: -

### E-038 known-failing-tags reports no tag that names an unknown errors.md entry
Detected: 2026-11-21, adoption extract of trace (prd-toolkit/scripts/prdlint/trace.py:313 @a87f336)
Classification: code bug
Confirmed: 2026-11-21, "Confirm the class (form)"
Touches: FR-086
Evidence: prd-toolkit/README.md, "Known-failing tests": "The trace's `known-failing-tags` rule reports a case with no tagged citation and a tag whose entry is resolved or unknown."
  prd-toolkit/scripts/prdlint/trace.py:318-321 reports a tag only when its T-id's case is not known-failing on that E-id, or when the entry exists and is resolved (`entry is not None and not entry.open`).
Diagnosis: The README (prd-toolkit/README.md, "Known-failing tests") says the rule reports "a tag whose entry is resolved or unknown". For each tag the code reports only when the T-id's case is not known-failing on that E-id (trace.py:318) or when the entry exists and is resolved (trace.py:320, `entry is not None and not entry.open`). A tag `@prd T-001.1 known-failing E-009` on a case `known-failing: E-009`, with no E-009 in errors.md, gives no trace finding; a tag on a T-id with no case and an unknown E-id gives none either (only test-cites-live, for the T-id). The lint rule `test-refs` reports the case's unknown entry, but not the tag. Not reproduced by a run: read from the code during the adoption extract of the area trace.
Resolution: not a defect: the code is as intended, and AC-086.4 now says so: the trace command reports no `known-failing-tags` finding for an entry errors.md does not hold. Another rule already reports every tag that names such an entry: the lint rule `test-refs` when the test case names it, AC-086.2 when it does not, and `test-cites-live` when the T-id has no test case. The README sentence is the loose one. The owner, 2026-11-21, after confirming the class in the form: "I answered the form, but answered wrong on both E-038 and E-039, Those are intended"
Recurrence of: -

### E-039 commit_msg's docstring says it allows any commit with nothing staged under the commit rule; the code refuses some
Detected: 2026-11-21, adoption extract of trace (prd-toolkit/scripts/prdlint/githook.py:12 @a87f336)
Classification: code bug
Confirmed: 2026-11-21, "Confirm the class (form)"
Touches: FR-093, FR-092
Evidence: prd-toolkit/scripts/prdlint/githook.py:12, the docstring of `commit_msg`: "Problems with the commit message; [] for a merge commit or when nothing staged is under the commit rule."
  prd-toolkit/scripts/prdlint/githook.py:18-22: with no staged path inside the Boundary the function still returns `trace.unconfirmed_refs(...)` for a commit that stages a path outside the PRD folder, and `trace.changeset_problems(...)` for every commit.
Diagnosis: The docstring of `githook.commit_msg` says the function returns no problem "when nothing staged is under the commit rule". When no staged path is inside the Boundary, the code still returns `trace.unconfirmed_refs(...)` for a commit that stages a path outside the PRD folder, and `trace.changeset_problems(...)` for every commit (githook.py:18-22), so the hook exits 1 on such a commit when it cites an unconfirmed entry or holds a malformed or unrecorded `Change-set:` value. The code's side has more behind it: the comments at githook.py:18 and :20-21, commit e3b6f63 (the commit-msg gate refuses a code commit citing an unconfirmed entry whenever a staged path is outside the PRD folder, not only inside the Boundary), commit 78c667c, and the README ("the commit-msg hook and `prd_error.py check` refuse a code commit that cites an unconfirmed one"). Either the docstring or the code is wrong, and the owner says which. Not reproduced by a run: read from the code during the adoption extract of the area trace.
Resolution: not a defect: the code is as intended, and AC-093.9 and AC-093.10 now say so: with no staged path inside the Boundary the commit-msg hook still refuses a code commit that cites an unconfirmed entry, and a `Change-set:` problem. The docstring of `githook.commit_msg` is the stale one. The owner, 2026-11-21, after confirming the class in the form: "I answered the form, but answered wrong on both E-038 and E-039, Those are intended"
Recurrence of: -

### E-040 trace --range checks only the newest commit of a range in a SHA-256 repository
Detected: 2026-11-21, confirmation of FR-090 (the owner's answer to Q-09)
Classification: code bug
Confirmed: 2026-11-21, "Confirm the class (form)"
Touches: FR-090
Evidence: prd-toolkit/scripts/prdlint/trace.py:21 holds `_SHA = re.compile(r"[0-9a-f]{40}")`, and `_commits` (trace.py:229) takes the last line of a commit's path list for the next commit's name only when that pattern matches the whole line.
  In a repository whose object format is SHA-256 a commit's name has 64 hex digits, so the pattern never matches: the first commit of the log keeps the next commit's name as one of its paths, and the loop ends.
Diagnosis: With `--range`, `_commits` reads `git log` and finds where one commit ends and the next begins by a line of exactly 40 hex digits (trace.py:21, :229). In a repository whose object format is SHA-256 that line has 64 digits, so only the newest commit of the range is judged: the older commits get no `commit-refs` finding whatever their messages say, and the next commit's name is taken for a path of the newest one. The command says nothing of the commits it skipped and exits as if the range held one commit. The owner answered Q-09 on 2026-11-21 that trace is to support such a repository, and AC-090.7 now says so; the code does not. Not reproduced by a run: read from the code during the adoption of the area trace.
Resolution: T-090.9 [integration], PRD 9.6.0, fixed in eb9f9ff7602b0178325ef691207639af3a1250cc
Recurrence of: -

### E-041 The 0.8.13 upgrade note says hooks check runs from the vendored copy; it refuses
Detected: 2026-11-21, adoption extract of hooks-install (prd-toolkit/scripts/prd_hooks.py:56 @07f77b1)
Classification: code bug
Confirmed: 2026-11-21, "Confirm the class (form)"
Touches: FR-108, FR-109
Evidence: `prd_hooks.py check <prd_dir>` without `--ci`, run from `.prd-toolkit/`, prints `prd_hooks: run check from the plugin, not the vendored copy` and exits 2 (prd_hooks.py:56-58). The 0.8.13 changelog in `prd-toolkit/README.md:1336` says "the launcher, `hooks check`, the context pack, … run from the vendored copy, so a repository gets those fixes only then".
Diagnosis: `prd_hooks.py check <prd_dir>` without `--ci`, run from `.prd-toolkit/`, prints `prd_hooks: run check from the plugin, not the vendored copy` and exits 2 (prd_hooks.py:56-58). The 0.8.13 changelog in `prd-toolkit/README.md:1336` says "the launcher, `hooks check`, the context pack, … run from the vendored copy, so a repository gets those fixes only then". The code contradicts that doc. The unit tests `test_vendored_check_exits_2` and `test_check_without_ci_from_vendored_copy_still_refused` agree with the code, so the defect may be in the README rather than the code. The owner decides which one is wrong. Not reproduced by a run: read from the code during the adoption extract of the area hooks-install.
Resolution: not a defect: the code is as intended, and AC-108.5 now says so: `check` without `--ci`, run from the vendored copy, prints `prd_hooks: run check from the plugin, not the vendored copy` and exits 2, since the copy compared with itself would show nothing. Only `check --ci` runs from the vendored copy. The sentence of the 0.8.13 changelog is the loose one. The owner, 2026-11-21, asked which he meant after the class was confirmed in the form: "Intended (Recommended)"
Recurrence of: -

### E-042 vendor's pack refusal says "install refused"
Detected: 2026-11-21, adoption extract of hooks-install (prd-toolkit/scripts/prd_hooks.py:95 @07f77b1)
Classification: code bug
Confirmed: 2026-11-21, "Confirm the class (form)"
Touches: FR-107, FR-099
Evidence: When a pack the PRD names cannot be resolved, `prd_hooks.py vendor <prd_dir>` prints `prd_hooks: install refused: <reason>` and exits 2. The one `InstallRefused` handler (prd_hooks.py:95-97) serves both actions, so the message names the wrong action.
Diagnosis: When a pack the PRD names cannot be resolved, `prd_hooks.py vendor <prd_dir>` prints `prd_hooks: install refused: <reason>` and exits 2. The one `InstallRefused` handler (prd_hooks.py:95-97) serves both actions, so the message names the wrong action. `vendor` is documented as a separate action that "writes `.prd-toolkit/` … and nothing else" (README.md:418, hooks.py:311 docstring), and the hooks command names every other refusal after its own action (`prd_hooks: vendor runs from the plugin, …`, `--ci belongs to check`). Not reproduced by a run: read from the code during the adoption extract of the area hooks-install.
Resolution: T-107.4 [integration], PRD 9.6.0, fixed in 012db11a519eaa009e82d4c0e64d74980eb7cd80
Recurrence of: -

### E-043 Outside a git checkout, install vendors into the PRD folder and then fails with an internal error
Detected: 2026-11-21, adoption extract of hooks-install (prd-toolkit/scripts/prd_hooks.py:55 @07f77b1)
Classification: code bug
Confirmed: 2026-11-21, "Confirm the class (form)"
Touches: FR-098, FR-101, FR-107, FR-113
Evidence: `model.repo_root` returns the PRD folder itself when git finds no checkout (model.py:1022). Install then takes the PRD folder as the top.
Diagnosis: `model.repo_root` returns the PRD folder itself when git finds no checkout (model.py:1022). Install then takes the PRD folder as the top. It writes `<prd>/.prd-toolkit/` and `<prd>/.gitignore`, and only then fails at `git rev-parse --git-path hooks` (hooks.py:164, `check=True`). It prints `prd_hooks: internal error: CalledProcessError: …` and exits 2, leaving those files behind. `vendor` and `ci` take the same root, so they write `.prd-toolkit/` or `.github/…` inside the PRD folder and exit 0. The sibling code says this case should be refused cleanly. `check --ci` refuses outside a checkout with `prd_hooks: <path> is not inside a git checkout` and exit 2, a fix made deliberately (commit f03ca0f: "instead of passing with no CI file found"). The `InstallRefused` docstring says a refused install "vendors nothing". Commit 7fd23dc made check's hook loop tolerate a missing checkout "instead of raising". An internal error after partial writes matches none of these. Not reproduced by a run: read from the code during the adoption extract of the area hooks-install.
Resolution: T-098.6 [integration], PRD 10.3.1, fixed in 98638f4146af4196dedbe07dba8729b06d95b020
Recurrence of: -

### E-044 uninstall removes nothing where core.hooksPath is set, though install writes the hooks of the toolkit there
Detected: 2026-11-21, confirmation of FR-112 (the answer of the owner to Q-15)
Classification: code bug
Confirmed: 2026-11-21, "Confirm the class (form)"
Touches: FR-112
Evidence: prd-toolkit/scripts/prdlint/hooks.py:492-495: `uninstall` returns the one line `core.hooksPath is set to <value>; removed nothing` whenever `core.hooksPath` is set, before it looks at any hook file.
  Since FR-070 install writes the toolkit's own hooks into that folder, and line 2 of each shim reads `# prd-toolkit hook: written by prd_hooks.py install; removed by prd_hooks.py uninstall`.
Diagnosis: Where `core.hooksPath` is set, `uninstall` prints `core.hooksPath is set to <value>; removed nothing` and deletes no file (hooks.py:492-495). Since FR-070 (prd-toolkit 0.8.13) install replaces the hooks of the toolkit in that folder, and each shim says on its line 2 that `prd_hooks.py uninstall` removes it, so a repository that sets `core.hooksPath` cannot remove them with the command. The owner answered Q-15 on 2026-11-21 that uninstall is to remove the toolkit's own hooks there too, and AC-112.2 now says so; the code does not. Not reproduced by a run: read from the code during the adoption of the area hooks-install.
Resolution: T-112.2 [integration], PRD 10.3.1, fixed in b0396f1e207ef73ae4f6a4fd08f525ec969ccb90
Recurrence of: -

### E-045 check does not report a file of .prd-toolkit/ that the plugin no longer ships
Detected: 2026-11-21, confirmation of FR-108 (the answer of the owner to Q-16)
Classification: code bug
Confirmed: 2026-11-21, "Confirm the class (form)"
Touches: FR-108
Evidence: prd-toolkit/scripts/prdlint/hooks.py:454-458: `check` looks for a file the plugin does not ship only under the folders `prdlint`, `hooks`, `confirm`, `gates`, `judge` and `languages` of `.prd-toolkit/`.
  A file at the top of `.prd-toolkit/` (a script the plugin has retired) or under `.prd-toolkit/templates/` is never reported, and install and vendor do not delete it.
Diagnosis: `check` reports a file the plugin does not ship only under six folders of `.prd-toolkit/` (hooks.py:454-458). A file at the top of `.prd-toolkit/`, such as a script the plugin has retired, or a file under `.prd-toolkit/templates/`, gets no line, and install and vendor leave it in place; the dispatcher can still run such a script by its command name. The owner answered Q-16 on 2026-11-21 that check is to report such a file, and AC-108.2 now says so; the code does not. Not reproduced by a run: read from the code during the adoption of the area hooks-install.
Resolution: T-108.6 [integration], PRD 10.3.1, fixed in b0396f1e207ef73ae4f6a4fd08f525ec969ccb90
Recurrence of: -

### E-046 id-unique counts `### E-nnn` headings inside code fences of errors.md
Detected: 2026-11-21, adoption extract of lint-ids (prd-toolkit/scripts/prdlint/rules/ids.py:41 @4465291)
Classification: code bug
Confirmed: 2026-11-21, "Confirm the class (form)"
Touches: FR-122
Evidence: `defined_ids` matches `^### (E-\d+)\b` against the raw lines of errors.md (ids.py:40-43), so a fenced example such as `### E-001 <title>` counts as a definition. If the ledger's real E-001 comes after it, id-unique reports it as `E-001 is already defined at errors.md:<fence line>`. prd-format.md ("errors.md") says "Headings inside code fences are not entries", and the loader's own ledger parser (model.py `_errors_ledger`) matches against `strip_code(text)` and skips fenced headings.
Diagnosis: `defined_ids` matches `^### (E-\d+)\b` against the raw lines of errors.md (ids.py:40-43), so a fenced example such as `### E-001 <title>` counts as a definition. If the ledger's real E-001 comes after it, id-unique reports it as `E-001 is already defined at errors.md:<fence line>`. prd-format.md ("errors.md") says "Headings inside code fences are not entries", and the loader's own ledger parser (model.py `_errors_ledger`) matches against `strip_code(text)` and skips fenced headings. Not reproduced by a run: read from the code during the adoption extract of the area lint-ids.
Resolution: T-122.7 [integration], PRD 10.3.1, fixed in d98b4d711d3e15770d167ff1adc4e5bd6b6716b3
Recurrence of: -

### E-047 id-format reports a malformed test-case key at line 1
Detected: 2026-11-21, adoption extract of lint-ids (prd-toolkit/scripts/prdlint/rules/ids.py:74 @4465291)
Classification: code bug
Confirmed: 2026-11-21, "Confirm the class (form)"
Touches: FR-121
Evidence: For each test case, `id_format` builds a plain dict `{tc.id: tc.data}` (ids.py:74). A plain dict has no `key_lines`, so `_yaml_strings` gives the key the default line 1 (ids.py:54).
Diagnosis: For each test case, `id_format` builds a plain dict `{tc.id: tc.data}` (ids.py:74). A plain dict has no `key_lines`, so `_yaml_strings` gives the key the default line 1 (ids.py:54). A key such as `T-12.1:` on line 40 is therefore reported at `test-cases/<area>.yaml:1`. Every other place in this file reports a test-case key at its real line (`tc.line`, ids.py:38, 157), and every other key and value in this rule is reported at its own line. Not reproduced by a run: read from the code during the adoption extract of the area lint-ids.
Resolution: T-121.7 [integration], PRD 10.3.1, fixed in d98b4d711d3e15770d167ff1adc4e5bd6b6716b3
Recurrence of: -

### E-048 id-format reads hidden Markdown and YAML files
Detected: 2026-11-21, adoption extract of lint-ids (prd-toolkit/scripts/prdlint/rules/ids.py:72 @4465291)
Classification: code bug
Confirmed: 2026-11-21, "Confirm the class (form)"
Touches: FR-121
Evidence: `id_format` reads `prose(prd)`, which yields every Markdown file the loader read, hidden ones included (`.notes.md`, `features/.draft.md`). It also reads `prd.yaml`, which holds hidden YAML under `contracts/`.
Diagnosis: `id_format` reads `prose(prd)`, which yields every Markdown file the loader read, hidden ones included (`.notes.md`, `features/.draft.md`). It also reads `prd.yaml`, which holds hidden YAML under `contracts/`. The owner's confirmed rule in E-011 says that a file or folder whose name starts with `.` is not part of the PRD and that no rule reads it. The sibling rules in structure.py read `_visible_prose` and skip hidden YAML sources (structure.py:54-58, 283). Not reproduced by a run: read from the code during the adoption extract of the area lint-ids.
Resolution: T-121.8 [integration], PRD 10.3.1, fixed in d98b4d711d3e15770d167ff1adc4e5bd6b6716b3
Recurrence of: -

### E-049 index-consistent reports matching titles as different when a title starts or ends with a code span
Detected: 2026-11-21, adoption extract of lint-ids (prd-toolkit/scripts/prdlint/rules/ids.py:200 @4465291)
Classification: code bug
Confirmed: 2026-11-21, "Confirm the class (form)"
Touches: FR-125
Evidence: The loader strips backticks from both ends of every section 11 cell (model.py: `c = [x.strip("`") for x in r.cells]`), but it keeps the block heading's title as written. Take a heading `### FR-005 `prd help` prints the catalogue` and a row whose Title cell holds exactly the same text.
Diagnosis: The loader strips backticks from both ends of every section 11 cell (model.py: `c = [x.strip("`") for x in r.cells]`), but it keeps the block heading's title as written. Take a heading `### FR-005 `prd help` prints the catalogue` and a row whose Title cell holds exactly the same text. `r.title != b.title` compares `prd help` prints the catalogue` (leading backtick gone) with the heading's text, so the rule reports `index title ... differs from block title ...`. The rule's own description says it checks that the index and the block have "the same title", and here the two titles are the same. Not reproduced by a run: read from the code during the adoption extract of the area lint-ids.
Resolution: T-125.11 [integration], PRD 9.7.0, fixed in bec6d30
Recurrence of: -

### E-050 A resolved errors.md entry with no Classification line is not reported as unclassified
Detected: 2026-11-21, adoption extract of lint-ids (prd-toolkit/scripts/prdlint/rules/ids.py:185 @4465291)
Classification: code bug
Confirmed: 2026-11-21, "Confirm the class (form)"
Touches: FR-127
Evidence: `index_consistent` reports only the literal `Classification: unclassified` on a resolved entry (`e.classification == "unclassified"`). A resolved entry with no `Classification:` line passes. prd-format.md's state table counts "no `Classification:`" as `unclassified`, and it says `unclassified` is allowed only on an open entry.
Diagnosis: `index_consistent` reports only the literal `Classification: unclassified` on a resolved entry (`e.classification == "unclassified"`). A resolved entry with no `Classification:` line passes. prd-format.md's state table counts "no `Classification:`" as `unclassified`, and it says `unclassified` is allowed only on an open entry. The sibling code treats the two forms alike: `ErrorEntry.state` (model.py) and error-entries (errors.py:60, `e.classification in ("", "unclassified")`). Not reproduced by a run: read from the code during the adoption extract of the area lint-ids.
Resolution: T-127.4 [integration], PRD 10.3.1, fixed in d98b4d711d3e15770d167ff1adc4e5bd6b6716b3
Recurrence of: -

### E-051 index-consistent accepts any text as the Source line of an as-built block
Detected: 2026-11-21, confirmation of FR-126 (the answer of the owner to Q-20)
Classification: code bug
Confirmed: 2026-11-21, "Confirm the class (form)"
Touches: FR-126
Evidence: prd-toolkit/scripts/prdlint/rules/ids.py:191: `if b.status == "as-built" and not b.source:` is the whole check, so any text after `Source:` satisfies it.
  The finding's own message names the form the line is to have: `<ID> is as-built but has no 'Source: <file>:<line> @<commit>' line`.
Diagnosis: For an `as-built` block, `index_consistent` only asks whether the block has a `Source:` line with text (ids.py:191). A line such as `Source: somewhere in the code` passes, though the message of the rule names the form `<file>:<line> @<commit>`, and the context pack and the adoption checks read a path, a line and a commit from that line. The owner answered Q-20 on 2026-11-21 that lint is to check the form, and AC-126.3 now says so; the code does not. Not reproduced by a run: read from the code during the adoption of the area lint-ids.
Resolution: T-126.3 [integration], PRD 10.4.0, fixed in edffa43
Recurrence of: -

### E-052 A gap finding calls an entry missing when it stands later in errors.md
Detected: 2026-11-21, adoption extract of lint-registries (prd-toolkit/scripts/prdlint/rules/errors.py:37 @6162689)
Classification: code bug
Confirmed: 2026-11-21, "Confirm the class (form)"
Touches: FR-144
Evidence: `_sequence` reports a gap as soon as an entry's number is more than one above the highest number so far (`n > top + 1`). It does not look ahead. With the entries in the order E-001, E-003, E-002, the rule reports at E-003 `E-003 follows E-001: E-002 is missing; entries are never deleted, restore it from git`, even though E-002 is in the file.
Diagnosis: `_sequence` reports a gap as soon as an entry's number is more than one above the highest number so far (`n > top + 1`). It does not look ahead. With the entries in the order E-001, E-003, E-002, the rule reports at E-003 `E-003 follows E-001: E-002 is missing; entries are never deleted, restore it from git`, even though E-002 is in the file. It then reports E-002 as out of order. The message says the entry was deleted and must be restored from git, which is false for that file. The rule's own description says "put an out-of-order entry back in sequence" and treats a gap ("restore a deleted entry from git") as a separate case. prd-format.md also names the two separately ("lint reports a gap or an entry out of order"). The unit test `test_out_of_order` (prd-toolkit/tests/test_errors_model.py:160) asserts only `_ledger_findings(prd)[1:]` and skips this first finding. The same happens when the first entry is above 1 and a lower one follows (E-002, E-001 gives `E-001 is missing`). Not reproduced by a run: read from the code during the adoption extract of the area lint-registries.
Resolution: T-144.7 [integration], PRD 9.7.0, fixed in bc52b9f2a76dc9c5eee3f6f6217f735a65d6482a
Recurrence of: -

### E-053 drift-rows tells a schema Drift row that schema drift arrives in prd-toolkit 0.6
Detected: 2026-11-21, confirmation of FR-143 (the answer of the owner to Q-24)
Classification: code bug
Confirmed: 2026-11-21, "Confirm the class (form)"
Touches: FR-143
Evidence: prd-toolkit/scripts/prdlint/rules/registries.py:264 reports a `## Drift` row whose Check is `schema` with `check 'schema': schema drift arrives in prd-toolkit 0.6`.
  prd-toolkit/.claude-plugin/plugin.json holds version 0.8.14, and the toolkit has no schema drift check.
Diagnosis: A `## Drift` row whose Check cell is `schema` gets its own message, `check 'schema': schema drift arrives in prd-toolkit 0.6`. The toolkit is at 0.8.14 and no release brought a schema drift check, so the message promises what did not happen; the format reference repeats the wording. The owner answered Q-24 on 2026-11-22 that such a row is to be reported as `check 'schema' is not version or config`, like any other unknown check, with no release named, and AC-143.1 now says so; the code does not. Not reproduced by a run: read from the code during the adoption of the area lint-registries.
Resolution: T-143.1 [integration], PRD 13.3.0, fixed in b81295dc4e4a1ad8221c952d90ca10c91e63f1c5
Recurrence of: -

### E-054 A refs entry cannot name a heading that holds a code span
Detected: 2026-11-21, adoption extract of lint-testcases (prd-toolkit/scripts/prdlint/rules/testcases.py:35 @5483ca1)
Classification: code bug
Confirmed: 2026-11-21, "Confirm the class (form)"
Touches: FR-162
Evidence: `_ref_problem` collects a file's headings with `_HEADING.findall(strip_code(text))`. `strip_code` (markdown.py:9-21) blanks fenced blocks, and it also turns every inline code span into spaces.
Diagnosis: `_ref_problem` collects a file's headings with `_HEADING.findall(strip_code(text))`. `strip_code` (markdown.py:9-21) blanks fenced blocks, and it also turns every inline code span into spaces. So the heading ``## The `orders` table`` is read as `The table`. The entry ``prd.md#The `orders` table`` then gets `has no heading 'The `orders` table'`, and no entry can name that heading. The reverse also happens: the heading ``## Totals `beta` `` is read as `Totals`, so an entry `#Totals` resolves to it. The docstring (testcases.py:26-27) says an entry is a PRD-folder path "optionally followed by '#' and the exact text of a heading in that file". prd-format.md ("Test cases", `refs:`) says the same. Blanking fences is needed, because a `#` line in a code block is not a heading. Blanking inline spans is not needed. Not reproduced by a run: read from the code during the adoption extract of the area lint-testcases.
Resolution: T-162.6 [integration], PRD 9.7.0, fixed in 9038960641642100e5385ad435abbd9918434f7b
Recurrence of: -

### E-055 judged-case passes rubric items that prd_judge.py refuses as repeats
Detected: 2026-11-21, adoption extract of lint-testcases (prd-toolkit/scripts/prdlint/rules/testcases.py:365 @5483ca1)
Classification: code bug
Confirmed: 2026-11-21, "Confirm the class (form)"
Touches: FR-157
Evidence: judged-case reports a repeated rubric item when two items are equal after `str.strip()` (testcases.py:363-368). Its comment says it reports them because "prd_judge.py refuses it with exit 2: an answer cannot name each item", and commit 9e58d2e says the same. prd_judge.py refuses a rubric when two items are equal after `_collapse(r).strip()` (judge.py:245), and `_collapse` also turns every run of white space inside an item into one space (judge.py:39, 99-100).
Diagnosis: judged-case reports a repeated rubric item when two items are equal after `str.strip()` (testcases.py:363-368). Its comment says it reports them because "prd_judge.py refuses it with exit 2: an answer cannot name each item", and commit 9e58d2e says the same. prd_judge.py refuses a rubric when two items are equal after `_collapse(r).strip()` (judge.py:245), and `_collapse` also turns every run of white space inside an item into one space (judge.py:39, 99-100). So two items that differ only in inner white space, such as `The importer inserts no rows` and `The importer inserts no rows`, pass lint. prd_judge.py then exits 2 on them with `rubric repeats an item, so an answer cannot name each one`. Not reproduced by a run: read from the code during the adoption extract of the area lint-testcases.
Resolution: T-157.7 [integration], PRD 13.3.0, fixed in 42ace69337d4967e5d0e4ee1abdad0fd2443ceaf
Recurrence of: -

### E-056 test-cases-consistent repeats the no-file finding for each T-id of a Tests line
Detected: 2026-11-21, confirmation of FR-150 (the answer of the owner to Q-27)
Classification: code bug
Confirmed: 2026-11-22, "Confirm the class (form)"
Touches: FR-150
Evidence: prd-toolkit/scripts/prdlint/rules/testcases.py:143-147 yields the finding inside the loop over the T-ids of the Tests line.
  In a copy of the fixture lint-cli/orders, line 8 of nfr.md replaced with `Tests: T-004.1 [system], T-004.2 [system], T-004.3 [system]`: `prd lint` exits 1 and prints `docs/prd/orders/nfr.md:8: test-cases-consistent: the Tests line of NFR-004 names no test-cases file; end it with (test-cases/<area>.yaml)` three times.
Diagnosis: For a block whose Tests line names no test-cases file, `test_cases_consistent` yields the finding inside its loop over the T-ids of that line (testcases.py:143-147). A line that lists three T-ids gets the same message at the same line three times. The owner answered Q-27 on 2026-11-21 that such a line gets the finding once, whatever the number of T-ids on it, and AC-150.1 now says so; the code does not. Reproduced in a copy of the fixture lint-cli/orders.
Resolution: T-150.7 [integration], PRD 9.7.0, fixed in 854efb18ec9dd7c36ba994607e4cf79e170198e2
Recurrence of: -

### E-057 classified-fixtures calls an address at a subdomain of a reserved example domain real-looking
Detected: 2026-11-21, confirmation of FR-168 (the answer of the owner to Q-31)
Classification: code bug
Confirmed: 2026-11-22, "Confirm the class (form)"
Touches: FR-168
Evidence: prd-toolkit/scripts/prdlint/rules/testcases.py:66: `return domain in _SYNTHETIC_DOMAINS or domain.endswith(_SYNTHETIC_SUFFIXES)`. The set (testcases.py:43) holds only `example.com`, `example.org` and `example.net`.
  `is_synthetic` returns False for an address at `mail.example.com` and at `sub.example.org`, and True for one at `example.com`.
Diagnosis: `is_synthetic` counts an email as synthetic only when its domain is exactly `example.com`, `example.org` or `example.net`, or ends with `.test`, `.example` or `.invalid` (testcases.py:43-44, 66). An address at `mail.example.com` therefore counts as real-looking, and `classified-fixtures` and `sufficiency` report it, though the three domains are reserved with every name under them. The owner answered Q-31 on 2026-11-21 that an address at a subdomain of the three domains counts as synthetic, and AC-168.2 now says so; the code does not. Reproduced by calling `is_synthetic`.
Resolution: T-168.7 [integration], PRD 10.4.0, fixed in 2515dc5
Recurrence of: -

### E-058 A list or mapping column class crashes contracts-valid
Detected: 2026-11-22, adoption extract of lint-contracts (prd-toolkit/scripts/prdlint/rules/contracts.py:367 @9961c9e)
Classification: code bug
Confirmed: 2026-11-22, "Confirm the class (form)"
Touches: FR-179
Evidence: prd-toolkit/scripts/prdlint/rules/contracts.py:367: `if kind not in _KINDS:`, and `_KINDS` (contracts.py:105) is a set.
  In a copy of the fixture lint-cli/orders, line 5 of contracts/data-classification.yaml replaced with `    columns: {id: internal, email: [pii], name: pii}`: `prd lint` exits 2 with stderr `prd_lint: internal error in rule contracts-valid: TypeError: cannot use 'list' as a set element (unhashable type: 'list')`.
Diagnosis: `_check_classification` tests `kind not in _KINDS`, and `_KINDS` is a set. A column class that is a YAML list or mapping (`columns: {email: [pii]}` or `{email: {a: b}}`) is unhashable, so the test raises `TypeError: unhashable type`. Nothing in the rule catches it, so `prd_lint` prints `prd_lint: internal error in rule contracts-valid: TypeError: …` and exits 2, instead of reporting `<t>.<c>: class [...] must be public, internal, confidential or pii`. Three things say this should be a finding. First, `prd-toolkit/tests/test_rules_contracts.py:146`, `test_malformed_shapes_never_crash`, asserts that malformed contract shapes give a `contracts-valid` finding and no `internal error`; its two classification inputs never put a list or mapping in the class position. Second, every sibling check in the file guards a value's type before it uses the value. Third, E-003 settled the same kind of TypeError escape as a bug. Reproduced in a copy of the fixture lint-cli/orders.
Resolution: T-179.8 [integration], PRD 10.4.0, fixed in cb01a35
Recurrence of: -

### E-059 A validator the system cannot execute crashes contracts-valid
Detected: 2026-11-22, adoption extract of lint-contracts (prd-toolkit/scripts/prdlint/rules/contracts.py:500 @9961c9e)
Classification: code bug
Confirmed: 2026-11-22, "Confirm the class (form)"
Touches: FR-182
Evidence: prd-toolkit/scripts/prdlint/rules/contracts.py:500-508: `subprocess.run` is wrapped by handlers for `FileNotFoundError`, `PermissionError` and `subprocess.TimeoutExpired` only.
  In a copy of the fixture lint-cli/orders, with an executable `tools/check.sh` holding `exit 0` and no shebang, and the lookml row of prd.md section 7 given the Validator `tools/check.sh`: `prd lint` exits 2 with stderr `prd_lint: internal error in rule contracts-valid: OSError: [Errno 8] Exec format error: 'tools/check.sh'`.
Diagnosis: `_check_custom` wraps `subprocess.run` but catches only `FileNotFoundError`, `PermissionError` and `TimeoutExpired`. Any other `OSError` escapes the rule, and `prd_lint` exits 2 with `prd_lint: internal error in rule contracts-valid: OSError: …`. Two examples are a validator file that has its execute bit but no shebang and is not a binary (`[Errno 8] Exec format error`), and an argument list too long for the system (E2BIG). The evidence that this should be a finding: the rule's own description says the custom type's validator "must run and pass" and tells the user to correct the Validator command. The sibling branches turn "not found" and "not executable" into findings. Commit 5a66652 decoded validator output as UTF-8 "so non-ASCII validator output under a C locale is a finding, not exit 2". Reproduced in a copy of the fixture lint-cli/orders.
Resolution: T-182.10 [integration], PRD 10.4.0, fixed in cb01a35
Recurrence of: -

### E-060 contracts-valid counts a field line inside a fenced code block for its event
Detected: 2026-11-22, confirmation of FR-173 (the answer of the owner to Q-32)
Classification: code bug
Confirmed: 2026-11-22, "Confirm the class (form)"
Touches: FR-173
Evidence: prd-toolkit/scripts/prdlint/rules/contracts.py:207-215: `_check_events` matches headings in the code-stripped text (`st`) but field lines in the original text (`orig.startswith(f + ":")`).
    In a copy of the fixture lint-cli/orders, line 4 of contracts/events.md replaced with three lines, a fence, `Trigger: a file arrives in the staging bucket.` and a fence: `prd lint` exits 0 and prints nothing.
Diagnosis: `_check_events` finds headings in the code-stripped text but tests field lines against the original text (contracts.py:207-215). A `Trigger:`, `Payload:`, `Delivery:`, `Retries:` or `Failure:` line inside a fenced code block therefore counts for the event around it, though a fenced `### ` line starts no event (AC-173.3). The owner answered Q-32 on 2026-11-22 that a fenced field line counts for no event, and AC-173.3 now says so; the code does not. Reproduced in a copy of the fixture lint-cli/orders.
Resolution: T-173.5 [integration], PRD 10.4.0, fixed in cb01a35
Recurrence of: -

### E-061 contracts-valid accepts a permissions role with no secret
Detected: 2026-11-22, confirmation of FR-176 (the answer of the owner to Q-33)
Classification: code bug
Confirmed: 2026-11-22, "Confirm the class (form)"
Touches: FR-176
Evidence: prd-toolkit/scripts/prdlint/rules/contracts.py:290-292: a role is checked for `identity` only; `secret` is never read.
    In a copy of the fixture lint-cli/orders, line 2 of contracts/permissions.yaml replaced with `  admin: {identity: test-admin}` and line 3 with `  rep: {identity: test-rep, secret: ''}`: `prd lint` exits 0 and prints nothing.
Diagnosis: `_check_permissions` checks each role for `identity` only (contracts.py:290-292). prd-format.md gives a role the shape `{identity, secret}`, and a test's credentials come from its role's `secret`. The owner answered Q-33 on 2026-11-22 that a role with no secret, or an empty one, is a finding, and AC-176.8 now says so; the code reports nothing. Reproduced in a copy of the fixture lint-cli/orders.
Resolution: T-176.8 [integration], PRD 10.4.0, fixed in cb01a35
Recurrence of: -

### E-062 error-codes reads the failures of dependency files in subfolders of contracts/dependencies/
Detected: 2026-11-22, confirmation of FR-184 (the answer of the owner to Q-35)
Classification: code bug
Confirmed: 2026-11-22, "Confirm the class (form)"
Touches: FR-184, FR-185
Evidence: prd-toolkit/scripts/prdlint/rules/contracts.py:600-603: `error_citations` reads `failures` from every loaded YAML file whose path starts with `contracts/dependencies/`, at any depth; `contracts-valid` checks only the `.yaml` files directly in that folder (AC-180.5).
    In a copy of the fixture lint-cli/orders, with contracts/dependencies/old/legacy.yaml holding `failures:` and `  timeout: NOT_CATALOGUED`: `prd lint` exits 1 and prints `docs/prd/orders/contracts/dependencies/old/legacy.yaml:2: error-codes: error code NOT_CATALOGUED is not in contracts/errors.yaml`.
Diagnosis: `error_citations` reads `failures` from every loaded YAML file under `contracts/dependencies/`, at any depth (contracts.py:600-603), while `contracts-valid` checks only the `.yaml` files directly in that folder (AC-180.5). A file in a subfolder therefore cites codes for `error-codes` (FR-184) and counts as a citation for FR-185, though it is no dependency file. The owner answered Q-35 on 2026-11-22 that the dependency files are the `.yaml` files directly in `contracts/dependencies/` and that `error-codes` reads failures only from those, and AC-184.3 now says so; the code does not. Reproduced in a copy of the fixture lint-cli/orders.
Resolution: T-184.6 [integration], PRD 10.4.0, fixed in cb01a35
Recurrence of: -

### E-063 A custom type's Files glob passes files outside the PRD folder to the validator
Detected: 2026-11-22, confirmation of FR-181 (the answer of the owner to Q-36)
Classification: code bug
Confirmed: 2026-11-22, "Confirm the class (form)"
Touches: FR-181
Evidence: prd-toolkit/scripts/prdlint/rules/contracts.py:450: `glob.glob(g, root_dir=prd.root, recursive=True)` keeps every match that is a file, with no check that it lies in the PRD folder.
    In a copy of the fixture lint-cli/orders, with docs/prd/outside.lkml written and the lookml row of prd.md section 7 given the Files `contracts/custom/*.lkml ../outside.lkml` and a validator that prints its arguments and exits 1: `prd lint` prints `docs/prd/orders/prd.md:80: contracts-valid: custom type lookml: validator failed: ['../outside.lkml', 'contracts/custom/sample.lkml']`. With the Files cell set to the file's absolute path, the validator receives that absolute path.
Diagnosis: `custom_types` keeps every file a Files glob matches (contracts.py:450), so an absolute glob or one that climbs out with `..` passes files outside the PRD folder to the validator, and AC-181.1 already says a type's files are files in the PRD folder. The owner answered Q-36 on 2026-11-22 that such a match is a finding and is not passed to the validator, and AC-181.4 now says so; the code does neither. Reproduced in a copy of the fixture lint-cli/orders.
Resolution: T-181.6 [integration], PRD 10.4.0, fixed in cb01a35
Recurrence of: -

### E-064 The prd-tester guard finds the PRD from the session's working directory, so a dispatch for a PRD in another repository may read nothing
Detected: 2026-11-22, user report (/prd-toolkit:prd-error), a dry-run dispatch
Classification: code bug
Confirmed: 2026-11-22, "not a defect, close it"
Evidence: A Claude Code session started in <session dir>, a folder that holds no docs/prd/ folder, dispatched the
  prd-toolkit:prd-tester agent for a dry run (changing-prds step 4) of a PRD in another repository:
    Mode: dry run
    PRD: <other repo>/docs/prd/<slug>/
    Dry-run directory: <other repo>/<test root>/.prd-dry-run-<timestamp>/
  The guard refused every call of the tester, its Bash ls of the PRD folder and its Read of the test-case file:
    prd-tester may only read under: (none) (testing.md is missing or has no Test roots: no docs/prd/*/ folder)
  The tester wrote no test and reported TESTS: none. The repository's git status was the same before and after.
Diagnosis: not a defect: reproduced once. Given the hook input of a prd-tester whose session started in a folder that holds no docs/prd/ (its cwd) and a Read of a testing.md in another repository, prd_tester_guard.py exits 2 with `prd-tester may only read under: (none) (testing.md is missing or has no Test roots: no docs/prd/*/ folder)`. The guard takes the repository from `git rev-parse --show-toplevel` run in the hook input's cwd (`Context.__init__` and `_toplevel`), and `_load_prds` reads docs/prd/*/ under it; with no PRD there its read roots are empty, so it refuses every call. No adopted area covers prd-toolkit/scripts/prd_tester_guard.py (tester-guard is not started), so its account is its own, and the README states this binding: "A dry run and a build dispatch agents bound to the session's own repository, so they run in a session started in that member's root", and in its limits, "a dry run or build of a member runs in a session started in that member's root". It also failed closed, as its docstring says: "For the tester it never fails open: any error blocks." The caller is what went wrong: changing-prds step 4 and testing-from-prds/dispatching.md dispatched the tester from a session started outside the PRD's repository, and neither says to check that first. That is a change to those skills, not a defect of the guard.
Resolution: not a defect: the guard binds the tester to the session's own repository, as the README says: "A dry run and a build dispatch agents bound to the session's own repository, so they run in a session started in that member's root"; a dispatch for a PRD in another repository runs from a session started in that repository's root
Recurrence of: -

### E-065 --sources reads a changed path's hunks through a glob pathspec, so another file's hunks can admit a SOURCES line
Detected: 2026-11-22, adoption extract of build-check (prd-toolkit/scripts/prdlint/buildcheck.py:186 @2caf953)
Classification: code bug
Confirmed: 2026-11-22, "Confirm the class (form)"
Touches: FR-193
Diagnosis: hunks_of runs `git diff -U0 --no-color --no-renames <base> <head> -- <path>` with no `--literal-pathspecs` (buildcheck.py:186), so git reads the path as a glob pathspec. If a changed file's name holds `*`, `?` or `[`, its hunk list also takes the hunks of every other changed file the pattern matches: a round that changes `src/x*.py` at line 1 and `src/xy.py` at line 50 lets the line `FR-001: src/x*.py:50` pass, though `src/x*.py` has no change at line 50. The path test just above (`path not in changed`) reads the path literally, as do the module's other git reads: `--stale` runs `git --literal-pathspecs log` and `status` (lines 254 and 296), and `--diff` reads blobs as `<rev>:<path>`. Commit 259c29b made the check read paths literally; `--sources` came later (d14b0ea), with no literal flag.
Resolution: T-193.5 [integration], PRD 13.3.0, fixed in 52a491a
Recurrence of: -

### E-066 The plugin-directory search reads git ls-tree without -z, so a plugin under a non-ASCII folder name is never found
Detected: 2026-11-22, adoption extract of build-check (prd-toolkit/scripts/prdlint/buildcheck.py:71 @2caf953)
Classification: code bug
Confirmed: 2026-11-22, "Confirm the class (form)"
Touches: FR-191, FR-192
Diagnosis: plugin_dir lists the head tree with `git ls-tree -r --name-only <rev>` and splits the output at newlines (buildcheck.py:71-75). With git's default `core.quotePath`, a path that holds a byte above 0x7F (or a quote, backslash or control character) is printed C-quoted, such as `"pl\303\274gin/.claude-plugin/plugin.json"`; that name does not end in `/.claude-plugin/plugin.json`, so the plugin directory is never found, and an exact vendor refresh in such a repository gets the AC-191.1 refusal instead of the comparison of AC-192.1. The sibling reads in the same module use `-z` for this reason: `refresh_differences` (line 113) and `_case_entries` (line 267); commit 78c95a6 says `--stale` uses `ls-tree -z` so a non-ASCII name is not C-quoted away.
Resolution: T-191.3 [integration], PRD 13.3.0, fixed in 80e14fa
Recurrence of: -

### E-067 The Glossary part matches a term against the "(area: …)" label the pack adds to a block's heading
Detected: 2026-11-22, adoption extract of context (prd-toolkit/scripts/prdlint/context.py:91 @f5d2b4c)
Classification: code bug
Confirmed: 2026-11-22, "Confirm the class: The Glossary part prints the glossary rows whose term appears in the selected blocks' own text, the heading as written and the block's lines, never in the (area: <name>) label the pack adds to another area's heading. (form)"
Touches: FR-208, FR-209
Diagnosis: `_block_text` (context.py:87-92) adds ` (area: <other>)` to the heading of a block from another area. `build_pack` (context.py:508-509) joins those labelled texts into `text`, and `_glossary` (context.py:162-163) searches `text` for each section 3 Term. A Term the label holds, such as `area` (a term in this PRD's own glossary, prd.md line 67), is therefore printed for any `--req` block of another area, whether or not the block says it. The 0.3 design (docs/superpowers/specs/2026-10-30-prd-toolkit-0.3-design.md, line 96) says the Glossary holds "the §3 rows whose Term occurs (case-insensitive, whole word) in a selected block". The label is the pack's annotation, not text of the block.
Resolution: T-209.2 [integration], PRD 16.1.2, fixed in 0b9a172e
Recurrence of: -

### E-068 The decision inbox stops answering in a repository with many worktrees: each listing loads every worktree's PRD, and the page asks again every 5 seconds before the last listing ends
Detected: 2026-11-22, adoption confirmation of context (prd-toolkit/scripts/prdlint/gates.py:1004 @ad9c628)
Classification: code bug
Confirmed: 2026-11-22, "confirm E-068 as a code bug"
Touches: -
Diagnosis: `_Inbox.listing` (gates.py:1002-1022) loads the PRD of every worktree of the repository with `model.load` and lists its gates on every `GET /gates`. With seven worktrees holding the PRD, one listing took about 60 seconds when run alone (8 to 12 seconds per worktree, most of it in the pure-Python YAML loader). The inbox page (templates/gates/inbox.html:517) calls `refresh` every 5 seconds with `setInterval`, whether or not the last `GET /gates` has returned, and the server (formserver.py:149, a ThreadingHTTPServer) starts a thread for each one, so the listings run at once and share one interpreter: none returned within 120 seconds, and an item answer sent from the form never completed. The `wait` process, polling the same gate, also kept a CPU busy. Seen on 2026-11-22 with worktrees main, adopt-context and five fix worktrees: the inbox recorded an error-class confirmation at 15:02, then a confirmation-form answer for FR-199 hung, and `/gates` timed out at 120 seconds.
Resolution: fixed in de6cb39219be4b00005b8bcd9f2375b96fe6519d, red run prd-toolkit/tests/test_inbox_listing_load.py [unit]
Recurrence of: -

### E-069 A slot value that holds a later slot's placeholder is rewritten
Detected: 2026-11-22, adoption extract of status (prd-toolkit/scripts/prd_block.py:202 @3a70ba0)
Classification: code bug
Confirmed: 2026-11-22, "code bug (Recommended)"
Touches: FR-241, FR-242, FR-235
Diagnosis: `_fill` (prd_block.py:202) and `render_block` (prd_block.py:119) put the slot values into a template one slot after another, each with `str.replace` over the whole text. Text already put in is therefore searched again for every later slot. A §2 summary that holds `{{areas}}`, `{{files}}` or `{{links}}` has that text replaced in the README by the areas table, the files table or the links part. A parent row whose Covers text holds `{{homepage}}` gets the homepage URL. A section 6 Object cell holding `{{adopted_areas}}` gets the adopted areas in the CLAUDE.md block. The 0.8.4 design (docs/superpowers/specs/2026-11-04-prd-toolkit-0.8.4-prd-readmes-design.md §3 and §4) says the summary slot is "§2's first paragraph, word for word" and Covers is "§2's first sentence". FR-241 and FR-242 are written only for values that hold no `{{…}}` text.
Resolution: T-235.5 [integration], PRD 16.1.1, fixed in 337d937
Recurrence of: -

### E-070 A file the block command creates is readable only by its owner
Detected: 2026-11-22, adoption extract of status (prd-toolkit/scripts/prd_block.py:315 @3a70ba0)
Classification: code bug
Confirmed: 2026-11-22, "code bug (Recommended)"
Touches: FR-237, FR-239
Diagnosis: `_replace` writes through `tempfile.mkstemp`, which creates its file with mode 0600, and copies a mode onto it only when the target already exists (prd_block.py:319). A `CLAUDE.md`, PRD README or parent README that the command creates is therefore 0600, whatever the umask: the group and others cannot read it. The sibling writer of a committed file, `prdlint/changeset.py:_write`, gives a new file `0o666 & ~umask` for exactly this reason (commit 42df229, "keep change-set records readable and write them whole"). FR-239 covers only a file that already exists.
Resolution: T-239.3 [integration], PRD 16.1.1, fixed in f5400ba
Recurrence of: -

### E-071 An HTML comment inside a summary line leaves its width as spaces
Detected: 2026-11-22, adoption extract of status (prd-toolkit/scripts/prdlint/overview.py:57 @3a70ba0)
Classification: code bug
Confirmed: 2026-11-22, "code bug (Recommended)"
Touches: FR-247, FR-241
Diagnosis: `_section2` replaces each HTML comment with spaces, to keep line numbers (overview.py:57). `summary_paragraph` then takes its lines from that text and strips only their ends. A §2 line `Intro <!-- note --> text` is summarised as `Intro`, fifteen spaces and `text`, and the README writes it that way after `> `. The docstring of `summary_paragraph` and references/prd-format.md (§2's summary is "its first run of non-blank lines once HTML comments are removed") say the comments are removed, not blanked. `first_sentence` collapses white space, so the parent's Covers cell is unaffected. FR-247's cases use comments that fill a whole line.
Resolution: T-247.6 [integration], PRD 16.1.1, fixed in 47bdbb0
Recurrence of: -

### E-072 Outside a git checkout and without --claude-md, the block command writes CLAUDE.md inside the PRD folder
Detected: 2026-11-22, confirmation of FR-246, the owner's answer to Q-47 (prd-toolkit/scripts/prd_block.py:351 @3a70ba0)
Classification: code bug
Confirmed: 2026-11-22, "code bug (Recommended)"
Touches: FR-246
Diagnosis: When the PRD folder is in no git checkout and `--claude-md` is not given, `main` takes the repository root from `model.repo_root(prd.root)` (prd_block.py:351), which falls back to the PRD folder itself, and writes `CLAUDE.md` there; the block names the PRD at `.` (prd_block.py:268-272). Lint then reads that `CLAUDE.md` as one of the PRD folder's files. The owner answered Q-47 that this is a defect: the command should refuse, printing `prd_block: <folder>: not inside a git checkout; name the CLAUDE.md with --claude-md`, writing nothing and exiting 2.
Resolution: T-246.3 [integration], PRD 16.1.1, fixed in cceb9cb
Recurrence of: -

### E-073 The generated CI workflow has no way to add a runner setup step before a job's command
Detected: 2026-11-23, user report (adoption of SQLAnvil/sqlanvil, generated CI)
Classification: spec gap
Confirmed: 2026-11-23, "Confirm the class (form)"
Touches: FR-114, FR-116, FR-117
Evidence: Reported from the adoption of SQLAnvil/sqlanvil (PR #65, 2026-11-23), on prd-toolkit 0.8.14.
  Every Bazel job of the first generated CI run (45205148047) failed while Bazel loaded:
  java.io.FileNotFoundException: /home/runner/.npmrc
  The repository's MODULE.bazel sets rules_js use_home_npmrc = True, which fails when the file is missing.
  testing.md's Harness already named the file as a runner tool, but nothing in the generated workflow could create it.
  prdlint/hooks.py render_github (line 608) gives every job exactly actions/checkout@v4, astral-sh/setup-uv@v5, then the command.
  A Levels command must be one simple command, so no "touch ~/.npmrc && ...".
  A hand edit of the workflow fails prd hooks check --ci, which compares the file byte for byte.
  Workaround used there: a scripts/bazel-ci wrapper as the first word of every Bazel command (it creates the file, then exec bazel "$@").
  Ask: a way for the PRD to state per-runner setup that the generator renders as steps before the command, for GitHub and GitLab alike.
Explanation: What was run: in a throwaway copy of this repository, the PRD testing.md Harness was made to say the runner needs the file ~/.npmrc, and both CI files were generated from it. What it printed: every job in both files still runs only the standard steps (get the code, install uv, run the command); the word npmrc appears nowhere in either file. What the PRD says should happen: the CI rules list those standard steps exactly and say nothing more, and the Harness line that names what the runner needs is only checked for being present and in order; no rule says CI does anything with it. So the generator does exactly what the PRD says, and the PRD is silent on how a runner gets what the Harness says it needs. Why this class: it is not a code bug, because the code matches the PRD word for word; it is a spec gap if you want the PRD to give a way to set the runner up, and not a defect if you want runner setup to stay the project own business (a wrapper script, as SQLAnvil used, or a CI image). Do you want a PRD line that lets a project state runner setup, rendered as steps before each job command on GitHub and GitLab, or no change, with runner setup left to the project? The first makes it a spec gap, fixed by new acceptance criteria in the existing CI rules; the second makes it not a defect, closed with nothing changed.
Diagnosis: The CI renderers follow AC-117.1 and AC-116.1 exactly, and no AC, contract or test case covers setting up the runner a Harness describes. AC-117.1 (FR-117): per job, ` <id>:`, ` runs-on: ubuntu-latest`, ` steps:`, ` - uses: actions/checkout@v4`, ` with:`, ` fetch-depth: 0` and ` - uses: astral-sh/setup-uv@v5`; one ` - run: <command>` line per command. AC-116.1 (FR-116): ` before_script:`, ` - "pip install uv"` and ` script:`; one ` - <command>` line per command. AC-114.1 (FR-114): a `test-<level>` job whose one command is that backticked text. Searched and found silent on runner setup: hooks-install FR-113 to FR-118, lint-structure FR-025 (AC-025.2 checks only that the Tools on the runner slot is present and in order), testing.md. Run: a probe in a scratch clone added `The runner needs the file ~/.npmrc` to the Tools on the runner slot of docs/prd/prd-toolkit/testing.md, then `sh .prd-toolkit/prd hooks ci --github --force docs/prd/prd-toolkit` and `sh .prd-toolkit/prd hooks ci --gitlab --force docs/prd/prd-toolkit`; expected per the report: a setup step before the command; printed: `ci-github-exit=0`, `ci-gitlab-exit=0`, `npmrc in github: 0`, `npmrc in gitlab: 0`, and job test-unit holds only `actions/checkout@v4`, `astral-sh/setup-uv@v5`, `- run: "uv run --directory prd-toolkit pytest -q -n auto tests --ignore tests/prd"` (GitLab: `pip install uv`, then the command). Root cause: prdlint/hooks.py render_github and the GitLab renderer emit a fixed step list because the PRD gives no per-runner setup to render; a Levels command must be one simple command, and hooks check --ci refuses a hand edit, so a project cannot add one either.
Resolution: T-114.3 [integration], PRD 10.1.0, fixed in 906fbf3
Recurrence of: -

### E-074 A standards row's CI command always gets the matching file paths appended, even a command that takes none
Detected: 2026-11-23, user report (adoption of SQLAnvil/sqlanvil, generated CI)
Classification: spec gap
Confirmed: 2026-11-23, "Confirm the class (form)"
Touches: FR-068, FR-114
Evidence: Reported from the adoption of SQLAnvil/sqlanvil (PR #65, 2026-11-23), on prd-toolkit 0.8.14.
  The standards row cli/README.md -> bazel test //cli:readme_generated_test was rendered as:
  git ls-files -z ... -- ':(glob)cli/README.md' ... | xargs -0 -r bazel test //cli:readme_generated_test
  bazel test received ./cli/README.md and refused it (run 45207610173, job standards-3):
  invalid target name './cli/README.md': target names may not contain '.' as a path segment
  prdlint/standardsrun.py ci_command (line 18) always pipes the glob's files into the command through xargs.
  Related, same run: a row that lints a whole tree (bazel run //:eslint -- '**/*.ts') gets every file appended too.
  A row whose text says it checks "files changed on the branch" has no way to say so; the job checks every tracked file.
  Workaround used there: the owner declined the README row (the unit level already runs that target).
  Ask: let a row say how its command takes files: appended (today), none (run once), or changed-since-base.
Explanation: What was run: in a throwaway copy of the repository, two checks were added to the PRD standards table, each a command that takes no files (one checks a single generated file, one lints a whole tree). The CI workflow was then generated and each check job was run, and the pre-commit hook was run with that single file staged. What it printed: the single-file check was handed that file path by its CI job, the tree lint was handed all 77 matching files, and the pre-commit hook handed the single-file check the staged path. A command such as bazel test //cli:readme_generated_test refuses a path it did not ask for, which is how the sqlanvil job failed. What the PRD says: each row CI job lists the tracked files the glob matches and appends them to the command, and the pre-commit hook gives the command the staged files the glob matches. It says nothing of a command that takes no files, or only the files changed on the branch, and gives a row no way to say so. Why this class: the code does exactly what the PRD says, so it is not a code bug; whether it is a defect at all turns on what you want. Do you want a row to be able to say how its command takes files (the matching files appended, as today; no files, run once; or only the files changed on the branch)? Or should a row command be written to ignore the files it is given (a whole-tree check wrapped as sh -c "..." --)? The first makes it a spec gap, fixed by adding that to the PRD; the second makes it not a defect, and nothing changes.
Diagnosis: Root cause: prdlint/standardsrun.py ci_command (line 18), called by prdlint/hooks.py ci_jobs (line 555) for each enforced row, always pipes the glob tracked files into the row command through `xargs -0 -r`, as AC-068.4 says: "the hooks command shall give the job `standards-<n>` of each enforced row the one command `git ls-files -z --format='./%(path)' -- <pathspec> ':(exclude).prd-toolkit' | xargs -0 -r <command>`". AC-068.1 likewise gives the pre-commit linter "every staged path that exists after the commit and that the row's glob matches". No AC, section 5 column or test case lets a row say its command takes no files, or only the files changed since the base; FR-114 (the merge-gate jobs) and FR-132/FR-133 (the row cells) are silent too. Probe in a scratch clone: two enforced rows added to section 5, `prd-toolkit/README.md` with a command that logs its arguments (readme-check) and `prd-toolkit/scripts/**/*.py` with a whole-tree lint stand-in (tree-lint); `sh .prd-toolkit/prd hooks ci --github --force docs/prd/prd-toolkit` printed `wrote .github/workflows/prd-toolkit.yml`, and each job run, executed from the root, logged `[CI standards-2] readme-check got 1 args: ./prd-toolkit/README.md` and `[CI standards-3] tree-lint got 77 args`, where a command that takes no files expects `0 args`. `sh .prd-toolkit/prd git-hook pre-commit docs/prd/prd-toolkit` with the README staged logged `readme-check got 1 args: prd-toolkit/README.md`. The toolkit own row (`npx -y @anthropic-ai/claude-code plugin validate ./prd-toolkit`) is rendered the same way as standards-1, every prd-toolkit/** file appended. The code does what the PRD says; the PRD has no way to say otherwise.
Resolution: T-264.1 [integration], PRD 10.4.0, fixed in ef5b43e
Recurrence of: -

### E-075 An environment or standard fix proven by a CI run has no resolution form that prd error check accepts
Detected: 2026-11-23, user report (adoption of SQLAnvil/sqlanvil, generated CI)
Classification: spec gap
Confirmed: 2026-11-23, "spec gap, add the CI run form"
Touches: FR-081, FR-080
Evidence: Reported from the adoption of SQLAnvil/sqlanvil (PR #65, 2026-11-23), on prd-toolkit 0.8.14.
  Four entries of class environment (sqlanvil E-008, E-009, E-011, E-012) were fixed by PRD changes plus a new green CI run, 45211614726.
  prd error resolve ... --run 45211614726 --version 1.0.2 accepted each one.
  prd error check then reports, for every one of them:
  run 45211614726 has no log in <git common dir>/prd-toolkit/deploys
  because --run means a /prd-toolkit:prd-deploy run, not a forge CI run.
  Same gap for class standard: sqlanvil E-010 was fixed by a .prettierignore change and a formatting-only edit, with no --fixes build and no T-id.
  No resolution form fits it: the code-fix form needs --t, and --red-run is for code bugs.
  Where: prdlint/errors.py line 355.
  Workaround used there: none; the lines stand as resolve wrote them, and prd lint --ci still passes.
  Ask: a resolution form for a fix proven by a CI run (for example --ci-run <forge run id>, with the forge named), for environment and standard entries whose fix builds no T-id.
Explanation: What was run: in a scratch copy of this repository, two test entries were set up the way SQLAnvil had them. An environment entry was closed with the id of a GitHub Actions run, and the ledger was then checked. For a standard entry, closing it with only a commit (no test id) was tried, then closing it as a red run. What it printed: closing the environment entry with the CI run id was accepted, but the check then said that run has no log in the deploys folder. Closing the standard entry without a test id was refused (a fix needs a T-id, its level and a commit), and the red run was refused because a red run closes code bugs only. What the PRD says should happen: exactly that. The PRD gives four ways to close an entry: a fix proven by a test id, a deploy run made by /prd-toolkit:prd-deploy, not a defect, and a red run for code bugs outside every adopted area. Its check must report a run id that has no deploy log. A forge CI run is none of the four, so the toolkit did what the PRD says. Why this class: the code and the PRD agree, so it is not a code bug. Whether it is a spec gap depends on what you want. Do you want a fifth way to close an entry, a fix proven by a green forge CI run (for environment and standard entries whose fix has nothing for a test id to test, like a formatting change)? Or do you want the rule to stay: environment entries close on a /prd-toolkit:prd-deploy run, and every other fix closes on a test id? The first makes it a spec gap, fixed by a PRD change and a build. The second makes it not a defect, and SQLAnvil re-closes its entries by one of the four ways.
Diagnosis: not a defect: the run does what AC-081.3 and AC-081.4 state. Probe in a scratch clone of 932a764 (PRD 10.0.0): an environment entry (E-076 there) confirmed, then `prd error resolve docs/prd/prd-toolkit E-076 --run 45211614726 --version 10.0.0` printed `E-076 resolved environment` and wrote `Resolution: -, PRD 10.0.0, run 45211614726`; `prd error check docs/prd/prd-toolkit <base>..HEAD` printed `errors.md: E-076: run 45211614726 has no log in <clone>/.git/prd-toolkit/deploys` and exited 1. AC-081.3 expects exactly that: for an environment run `-, PRD <X.Y.Z>, run <run id>` whose run id has no deploy run log, the stdout line `errors.md: <E-id>: run <run id> has no log in <folder>`. A standard entry (E-077 there) confirmed, then `prd error resolve ... E-077 --version 10.0.0 --commit <sha>` printed `prd_error: a fix needs a T-id, its level and a commit` (exit 2), and `--commit <sha> --red-run tests/test_x.py --level unit` printed `refused: E-077 is classed standard; a red run resolves a code bug only` (exit 1), as AC-081.4 (the three older forms, a fix needing --t) and the red-run refusals of FR-080 state. error-replay definitions: the four forms are a fix with a T-id, an environment run `<T-id or ->, PRD <X.Y.Z>, run <run id>`, not a defect, and a red run; none names a forge CI run. Root cause: the PRD has no resolution form for a fix proven by a forge CI run (errors.py _ENV and _run_finished read only deploy logs, line 355). A side effect the PRD leaves open: resolve accepts any `--run` id and makes no run (AC-081.4), so it writes a line that check is bound to refuse when the id is not a deploy run.
Resolution: T-081.23 [integration], PRD 10.3.0, fixed in 86b7dd5
Recurrence of: -

### E-076 record never lists a UJ that a changed contract item cites
Detected: 2026-11-23, adoption extract of change (prd-toolkit/scripts/prdlint/change.py:602 @169036a)
Classification: code bug
Reopened: 2026-11-23, "the class was proposed and confirmed on a code reading, before any run; it is proposed again with the probe's run quoted"; was Confirmed: 2026-11-23, "Confirm the class (form)"
Confirmed: 2026-11-23, "Code bug (Recommended)"
Touches: FR-260
Explanation: Run on a change that edits a contract item naming a user journey, record left that journey out of the changelog row while it listed the requirement named beside it. The code's own description and its design say the journey belongs there, so the code is wrong, not the PRD: a code bug.
Diagnosis: A probe (scratchpad probe.py, in a scratch git repository built from fixture status-next/base, running prd_change.py at 169036a) added a block `### UJ-01 Import a file` to features/import.md and committed it, changed the errors.yaml message to `The import file has no header line (FR-001, UJ-01).`, and ran `prd_change.py record docs/prd/orders --base HEAD --bump patch --change 'cite a journey'`: exit 0, row `| 1.0.1 | 2026-11-23 | cite a journey; pending | FR-001 |`. FR-001 is listed and UJ-01 is not. The cause: `_CITED_BLOCK` (prdlint/change.py:602) matches `(?:UJ|FR|NFR)-\d{3}`, three digits, but a UJ ID has two (`UJ-03`: prd-format.md decision 6; `next_id` writes `UJ-{:02d}`), and `UJ-003` names no block, so the `id_ in have` filter drops it. The function's docstring says "The UJ, FR and NFR IDs a contract item cites", and the 0.8.3 design (§4 (j)) says every other item "cites each `UJ-nnn`, `FR-nnn` and `NFR-nnn` token in its text". The owner answered at confirmation that it is a bug (FR-260 corrected with AC-260.9).
Resolution: T-260.10 [integration], PRD 16.1.1, fixed in 42f9961007dca7a63cc32bbe2f276047ef84054e
Recurrence of: -

### E-077 record adds a second pending row when it runs again at another level
Detected: 2026-11-23, adoption confirmation of change, the owner's answer to Q-52 (prd-toolkit/scripts/prdlint/change.py:728 @169036a)
Classification: code bug
Confirmed: 2026-11-23, "Code bug (Recommended)"
Touches: FR-260
Explanation: Recording the same change twice at two levels left two pending changelog rows, and nothing can remove the first, though the toolkit's own instructions say a rerun replaces its pending row and forbid editing it by hand. The owner said the rerun should replace it, so the code is wrong: a code bug.
Diagnosis: A probe (scratchpad probe.py, in a scratch git repository built from fixture status-next/base, running prd_change.py at 169036a) changed one AC's wording in features/import.md, then ran `prd_change.py record docs/prd/orders --base HEAD --bump minor --change first` (exit 0, row `| 1.1.0 | 2026-11-23 | first; pending | FR-001, AC-001.1 |`) and `prd_change.py record docs/prd/orders --base HEAD --bump major --change second` (exit 0, row `| 2.0.0 | 2026-11-23 | second; pending | FR-001, AC-001.1 |`). §14 then holds both rows ending `; pending`, and no command removes the first. The cause: `_write_prd_md` (prdlint/change.py:710) replaces the last row only when its version equals the computed one. The changing-prds skill says to "run `record` again, which replaces its own `pending` row" and forbids hand edits of §14. The owner answered Q-52 that a rerun should replace a last row ending `; pending` whatever its version.
Resolution: T-260.11 [integration], PRD 16.1.1, fixed in 87c285c1a8f73859b75aec65fd1e47753f5e5daf
Recurrence of: -

### E-078 approve takes a capitalised No dry run record for a non-unit test
Detected: 2026-11-23, adoption confirmation of change, the owner's answer to Q-55 (prd-toolkit/scripts/prdlint/change_approve.py:71 @169036a)
Classification: code bug
Confirmed: 2026-11-23, "Code bug (Recommended)"
Touches: FR-262
Explanation: The approval refused a change with an integration test and no dry run when the record said `no dry run`, but approved the same change when it said `No dry run`. The check is there to stop exactly that, and the owner said the letter case must not matter, so the code is wrong: a code bug.
Diagnosis: A probe (scratchpad probe.py, in a scratch git repository built from fixture status-next/base, running prd_change.py at 169036a) recorded a change adding FR-008 with the integration case T-008.1 (row `| 1.1.0 | 2026-11-23 | Refuse an empty file; pending | FR-008, AC-008.1, T-008.1 |`), wrote a ready verdict with the folder's digest, and ran approve twice. `--dry-run 'no dry run (unit only)'`: exit 1, `refused: the change adds or revises a non-unit test (T-008.1) and has no dry-run record`. `--dry-run 'No dry run (unit only)'`: exit 0, `approved orders 1.1.0 ec7cd5f`. The cause: change_approve.py:88 tests `dry_run.strip().startswith("no dry run")`, lowercase only. AC-262.4's check exists so that a change with a non-unit test is never approved without a dry run; the owner answered Q-55 that the prefix should match in any letter case.
Resolution: T-262.11 [integration], PRD 17.0.1, fixed in 599ab9ba625919bcbaadefc21a458612624f7c9b
Recurrence of: -

### E-079 approve prints a string blockers one character at a time
Detected: 2026-11-23, adoption confirmation of change, the owner's answer to Q-56 (prd-toolkit/scripts/prdlint/change_approve.py:71 @169036a)
Classification: code bug
Confirmed: 2026-11-23, "Code bug (Recommended)"
Touches: FR-262
Explanation: A review verdict that lists its one blocker as a word rather than a list made the refusal print the word letter by letter (`l; i; n; t`) instead of `lint`. The owner said it should print the word whole, so the refusal message is wrong: a code bug.
Diagnosis: A probe (scratchpad probe.py, in a scratch git repository built from fixture status-next/base, running prd_change.py at 169036a) recorded the same change as E-078's probe, wrote `.prd-review.json` as `{"digest": <the folder's digest>, "ready": false, "blockers": "lint"}` and ran `prd_change.py approve docs/prd/orders --reply approved --dry-run 'dry run T-008.1, 0 open questions'`: exit 1, `refused: the review is not ready: l; i; n; t`. With `"blockers": ["lint"]` the same run printed `refused: the review is not ready: lint`. The cause: change_approve.py:44 joins `blockers` with `"; ".join(str(b) for b in blockers)`, which walks a string one character at a time. The owner answered Q-56 that a string `blockers` should be printed whole.
Resolution: T-262.12 [integration], PRD 17.0.1, fixed in 3ed0d4a6489d43dc3a9a1eca4d643485881142fc
Recurrence of: -

### E-080 prd error check accepts a Resolution line whose PRD version was recorded by another change
Detected: 2026-11-23, closing E-075 (PR #54)
Classification: not a defect
Confirmed: 2026-11-24, "Confirm the class (form)"
Touches: FR-081
Evidence: Seen while closing E-075 (PR #54, 2026-11-23).
  E-075 was resolved at e211a6f as: Resolution: T-081.23 [integration], PRD 10.2.0, fixed in 86b7dd5
  Its change was then re-recorded on top of main and approved as PRD 10.3.0 (71247f9), after the change-area adoption merged as 10.2.0 (PR #53).
  The fixing session reported: prd error check had not flagged 10.2.0, since that version has #53's row in section 14.
  So the Resolution line named a version recorded by another change (the change-area adoption), not the version that carried E-075's regression test.
  The line was edited to PRD 10.3.0 by hand (2a70b7b) on the owner's choice.
Explanation: I re-ran the reported case: the check of E-075 at the point where its resolution still named PRD 10.2.0, while the PRD was at 10.3.0 and its regression test T-081.23 had been recorded by the 10.3.0 change. The check printed nothing and passed. The PRD says it should: the check accepts a fix whose version has a changelog row and is not above the PRD version, and 10.2.0 met both, because 10.2.0 is the change-area adoption that merged first. So the code and the PRD agree, which makes this not a defect as the PRD stands. The question is what you want. Do you want the check to accept any recorded version that is not above the PRD (what it does now, and what let E-044 and E-045 keep 10.3.1 today), or to require the version of the change that recorded the entry regression test whenever such a change exists (which would have refused E-075 at 10.2.0 and asked for 10.3.0)? The first keeps it not a defect, and nothing changes. The second makes it an invalid requirement: the rule in the PRD is revised first, then the check is built to match.
Diagnosis: not a defect: run in a scratch clone at `2a70b7b^` (PRD `version: 10.3.0`; E-075 line `Resolution: T-081.23 [integration], PRD 10.2.0, fixed in 86b7dd5`): `.prd-toolkit/prd error check docs/prd/prd-toolkit e211a6f^..HEAD` printed nothing and `prd-error-exit=0`. AC-081.3 says the check shall print nothing for a fix with a T-id `whose <X.Y.Z> has a section 14 row and is not above the PRD's version at <head>`; 10.2.0 has the section 14 row of the change-area adoption (PR #53) and is below 10.3.0, so the output is the one AC-081.3 gives. The row that lists T-081.23 is 10.3.0 (E-075 change, 71247f9), but no AC asks the check to match the version to that row. The code (`_version_findings` in prdlint/errors.py) checks exactly the two conditions AC-081.3 names. If the owner wants the version tied to the change that recorded the regression T-id, AC-081.3 is too permissive and the class is invalid requirement on FR-081.
Resolution: not a defect: AC-081.3 says check prints nothing for a fix with a T-id whose version has a section 14 row and is not above the PRD version at head; E-075 at 10.2.0 met both, and the owner confirmed that rule stands
Recurrence of: -

### E-081 changeset approve refuses a record stopped before its first approval, with and without --amendment
Detected: 2026-11-24, user report (/prd-toolkit:prd-error)
Classification: code bug
Confirmed: 2026-11-24, "Confirm the class (form)"
Evidence: User report: a change set's step 2 lint was blocked in one member, and the session recorded it with `changeset stop`.
  After the blocker was fixed, the owner replied to every member's PRD diff. Then:
  changeset approve <record> --reply '<reply>'
    refused: CS-001 is stopped: <prd>: <reason>, not proposed; a later approval is an --amendment
  changeset approve <record> --reply '<reply>' --amendment
    refused: CS-001 has no approval to amend
  The only way on was to abandon the record and start a new change set with the same members (new branches, a new record, a second approval reply for the same diffs). It happened in two change sets in two repositories.
Explanation: What was run: a probe made a three-member change set, stopped it before anyone approved it (as a session does when a member's lint is blocked), then gave the owner's approval reply both ways the command offers. What it printed: the plain approval was refused with "not proposed; a later approval is an --amendment", and the --amendment was refused with "has no approval to amend". Every row was still proposed. What should happen: the change-set procedure says one explicit reply approves the set, and that a stopped chain resumes from the record alone; the first refusal itself points to --amendment as the way on. Neither holds, so the only way on is to abandon the record and start again. Why a code bug: this code sits in no adopted area, so its own account (the procedure and the refusal's own hint) stands in for an AC, and the code breaks it. It is not a spec gap: for code no area covers, a gap is never a reason to write a requirement.
Diagnosis: Reproduced by a probe in a scratch clone at 54e28a1 (`uv run --directory prd-toolkit python <TMP>/probe.py <TMP>/repo/prd-toolkit/tests`): `changeset new` with three members, `changeset stop <record> reports 'lint blocked by a pack gap'` (exit 0), then `changeset approve <record> --reply approved` printed `refused: CS-001 is stopped: reports: lint blocked by a pack gap, not proposed; a later approval is an --amendment` (exit 1) and `changeset approve <record> --reply approved --amendment` printed `refused: CS-001 has no approval to amend` (exit 1); the record kept `Status: stopped: …`, no Approval line, every row `proposed`. Expected: the first approval accepted, Status and every row `approved`. Root cause: `approve()` (prd-toolkit/scripts/prdlint/changeset.py:401-404) takes a first approval only when `cs.status == "proposed"` and an amendment only when `cs.approvals` is not empty, and `stop()` (changeset.py:413-421) sets Status to `stopped: …` whatever the record's approvals, so a record stopped before its first approval matches neither branch. Its account: running-a-change-set.md step 3 (`One explicit reply approves the set.`), step 5 (`A new session resumes from the record alone`), and the refusal's own hint, which names an `--amendment` that the next branch refuses. The faulty code is outside every adopted Boundary (area links, not started).
Resolution: fixed in 31dbcd2c279b24d5a9c1fc1b126c29ada5ee84d3, red run prd-toolkit/tests/test_changeset.py::test_stop_then_first_approval [unit]
Recurrence of: -

### E-082 changeset set takes a State with no Approval line once Status is stopped
Detected: 2026-11-24, user report (/prd-toolkit:prd-error)
Classification: code bug
Confirmed: 2026-11-24, "Confirm the class (form)"
Evidence: User report (code reading, found with the approve refusal): set_fields() refuses a State only while Status is the text `proposed`.
  So on a record stopped before its first approval, `changeset set <record> <prd> state=approved`, or `state=built` for a row with no Waits for, is said to be accepted with no Approval line.
Explanation: What was run: a probe made a three-member change set, stopped it before anyone approved it, then set the first member's State to approved and then to built. What it printed: both were accepted. The record ended with that member built, Status running, and no Approval line at all. What should happen: the change-set procedure says one explicit reply approves the set and that with no one to ask nothing is approved; only the approval command moves a row out of proposed, and the same set is refused with "not approved yet" before the stop. Why a code bug: this code sits in no adopted area, so its own account stands in for an AC, and the code breaks it: a stop is not an approval. It is not a spec gap, for the same reason as E-081.
Diagnosis: Reproduced by a probe in a scratch clone at 54e28a1 (`uv run --directory prd-toolkit python <TMP>/probe.py <TMP>/repo/prd-toolkit/tests`): `changeset new` with three members, `changeset stop <record> reports 'lint blocked by a pack gap'` (exit 0), then `changeset set <record> transform state=approved` (exit 0) and `changeset set <record> transform state=built` (exit 0); the record read `Status: running`, row transform `built`, no Approval line. Expected: both refused with `refused: CS-001 is not approved yet`, the record unchanged. Root cause: `set_fields()` (prd-toolkit/scripts/prdlint/changeset.py:375) refuses a State only when `cs.status == "proposed"`; after `stop()` Status reads `stopped: …`, so the check passes with `cs.approvals` empty, and the row's own transform has no Waits for. Its account: running-a-change-set.md step 3 (`One explicit reply approves the set.` and `with no one to ask, nothing is approved and every member stays In review`), the docstring of `approve()` (`every proposed row and Status become approved`), and the refusal `is not approved yet` the same command gives before the stop. The faulty code is outside every adopted Boundary (area links, not started).
Resolution: fixed in 2082434ca9a2c2f633d4843bbc0d2a29f53a2927, red run prd-toolkit/tests/test_changeset.py::test_stop_then_set_state_without_approval_is_refused [unit]
Recurrence of: -

### E-083 Every eval case on the link_repo scaffold fails in claude plugin eval with scaffold failed (exit null)
Detected: 2026-11-24, eval runs (claude plugin eval)
Classification: code bug
Confirmed: 2026-11-24, "Confirm the class (form)"
Evidence: claude plugin eval (Claude Code 2.1.331), --scaffold --runs 1, cases on evals/scaffolds/link_repo.py:
    change-set-stopped-before-approval run 1/1 [with]: score 0.00  $0.00  error: scaffold failed (exit null):
    change-set-stopped-before-approval run 1/1 [without]: score 0.00  $0.00  error: scaffold failed (exit null):
    coordinating-resume-trigger  0.00  0%  1  $0.00  scaffold failed (exit null):
  The same runner ran error-confirm-before-fix (scaffold error_repo.py) at 1.00.
  Outside the runner the same scaffold.sh exits 0; it took 153 to 170 s while other test suites loaded the machine.
Explanation: What was run: four tiny eval cases whose scaffold only sleeps (60, 150, 240 and 330 s), one that logs a tick every 5 s, and the link_repo scaffold with each of its commands timed, all in claude plugin eval. What it printed: the 60 s case passed; the 150, 240 and 330 s cases failed with scaffold failed (exit null); the ticker's last tick was 115 s; the timed link_repo build took 34 s on a quiet machine and passed, and the same build took 150 to 250 s while other test suites ran, where every link_repo case had failed. So the runner stops any scaffold at about 120 s, and the link_repo build is near that limit under load. About 22 of its commits each run the installed prd hooks, which only check and write nothing. What should happen: the scaffold's own account is to build the start repos for these evals, so it has to build inside the runner the evals use. Why a code bug: the scaffold spends time it does not need (hook checks on its own commits, which its tests repeat with lint and trace), so the fix is in the scaffold. The nearest other class is environment, since the 120 s limit is the runner's; but that limit is not ours to change, and the build still fails under load. Do you want this fixed in the scaffold (a code bug), or treated as the runner's limit only (environment, with a report to Claude Code)? I propose both: the scaffold fix as this entry, and the report as a separate step.
Diagnosis: Runs in claude plugin eval (Claude Code 2.1.331, `--scaffold --runs 1 --ablation none`): sleep probes printed `probe-sleep-60 … 1.00`, `probe-sleep-150 … scaffold failed (exit null)`, the same for 240 and 330; a ticker scaffold logged its last line `tick 115` (one line every 5 s, so the kill came between 115 and 120 s). Expected: a scaffold runs to its end. A timed copy of the cs-stopped scaffold (subprocess.run wrapped, each call logged as it ends) printed `end 34.3s` inside the sandbox with load average about 3 and passed; outside the runner the same scaffold.sh took 153 to 170 s while other suites loaded the machine, and in a kept sandbox of a failed run the client's last commit (`Update the CLAUDE.md block`) was HEAD when it was killed. Root cause: evals/scaffolds/link_repo.py (with deploy_repo.py) builds two repositories with about 22 `legacy.commit` calls made after `prd_hooks.py install`, so each runs the pre-commit and commit-msg hooks (`.prd-toolkit/prd git-hook`, a `uv run` and a lint or trace, 1.3 to 2 s quiet, more under load), plus `uv run --script` per tool call; the hooks write nothing (prdlint/githook.py only checks), and tests/test_link_repo.py already runs lint and trace on every state. Its account: link_repo.py's docstring (`Build the start repos for the coordinating-prds (0.7) baselines, evals and proof`) and the eight cases whose scaffold.sh calls it. The faulty code is outside every adopted Boundary (eval-scaffolds covers only evals/scaffolds/install_files.py).
Resolution: fixed in abc4f811604bde1c6f721e17f1cdac82d3bcf983, red run prd-toolkit/tests/test_link_repo.py::test_the_scaffold_commits_run_no_hook_and_leave_the_hooks_installed [unit]
Recurrence of: -

### E-084 schema-refs reads a backticked file name like `actions.parquet` as table.column
Detected: 2026-11-25, user report (/prd-toolkit:prd-error), GitHub issue #65
Classification: invalid requirement
Confirmed: 2026-11-25, "Confirm the class (form)"
Touches: FR-183
URL: https://github.com/PRDAnvil/prd-toolkit/issues/65
Evidence: GitHub issue PRDAnvil/prd-toolkit#65, found with prd-toolkit 0.8.16 on the SQLAnvil engine PRD (docs/prd/sqlanvil 2.1.0):
  Once a PRD has contracts/schema.sql, schema-refs reads any backticked <word>.<word> span as table.column.
  It skips a span whose second part is a file extension, but _FILE_EXTENSIONS in scripts/prdlint/rules/contracts.py
  is a fixed set (csv, tsv, sql, yaml, yml, json, md, txt, lkml) that leaves out common data-file formats.
  features/artifacts.md:18: schema-refs: `actions.parquet`: table actions has no column parquet
  features/artifacts.md:139: schema-refs: `dependencies.parquet`: table dependencies has no column parquet
  prd.md:66: schema-refs: `columns.parquet`: table columns has no column parquet
  Repro: schema.sql has CREATE TABLE actions (...); a prose line holds `actions.parquet`; prd lint exits 1.
  Suggested: add parquet, avro, orc, ndjson, jsonl, xml, xlsx, gz, zip, html, log, toml, ini, py, ts, js, or let a PRD extend the list.
Explanation: I built a small PRD whose schema declares a table named orders, wrote a line citing `orders.parquet`, `orders.jsonl` and `orders.csv`, and ran the lint. It flagged the first two as missing columns (exit 1) and let `orders.csv` through. That is exactly what the requirement says: it names nine file extensions to skip (csv, tsv, sql, yaml, yml, json, md, txt, lkml) and checks everything else as a column. So the code is right by the PRD; the list in the PRD is too short, and any PRD that names data files like parquet or jsonl trips over it. That makes it an invalid requirement (the PRD is wrong) rather than a code bug (the code disobeying a correct PRD) or not a defect (both right). Do you want the fixed list made longer (the issue suggests parquet, avro, orc, ndjson, jsonl, xml, xlsx, gz, zip, html, log, toml, ini, py, ts, js), or do you want a PRD to be able to add its own extensions? The first is a small change to the list; the second adds a new setting.
Diagnosis: Probe in a scratch clone at e66be0d: the lint-cli/orders fixture with line 17 of features/import.md replaced by a Traces line citing `orders.parquet`, `orders.jsonl` and `orders.csv`, run as `.prd-toolkit/prd lint docs/prd/orders`. Expected (issue #65): no schema-refs finding for a file name. Printed: `exit 1`, `docs/prd/orders/features/import.md:17: schema-refs: `orders.parquet`: table orders has no column parquet` and the same line for `orders.jsonl`; `orders.csv` passed. Root cause: `_FILE_EXTENSIONS` in prd-toolkit/scripts/prdlint/rules/contracts.py:571 holds exactly the nine names AC-183.1 lists. AC-183.1: “nor one of `csv`, `tsv`, `sql`, `yaml`, `yml`, `json`, `md`, `txt` and `lkml`, the lint command shall report `schema-refs`”. The code matches the AC; the AC's list is too short.
Resolution: T-183.4 [integration], PRD 11.0.0, fixed in 17e502e
Recurrence of: -

### E-085 test_the_checker_flags_reused_quotes fails: reused_quotes finds no reused quote in a nested f-string on Python 3.11.15
Detected: 2026-11-25, build lint-contracts FR-183 --fixes E-084
Classification: code bug
Confirmed: 2026-11-25, "Confirm the class (form)"
Evidence: Step 7 full run of the unit level, `uv run --directory prd-toolkit pytest -q -n auto tests --ignore tests/prd`, on fix/e084-schema-refs-file-extensions at b6f4463:
  FAILED tests/test_py311_syntax.py::test_the_checker_flags_reused_quotes - ass...
  >       assert reused_quotes('x = f"a {d["k"]} b"\n') == [1]
  E       assert [] == [1]
  tests/test_py311_syntax.py:42: AssertionError
  [gw0] darwin -- Python 3.11.15 /Users/ivan/projects-ivan/prdanvil/prd-toolkit/prd-toolkit/.venv/bin/python
  1 failed, 4049 passed, 1 skipped in 291.00s (0:04:51)
  The test cites no T-id. The builder of round 1 reported the same failure on the unit harness before its change (base 1271c17).
Explanation: I ran the failing test file on its own, and checked which Python the test environment uses. It is Python 3.11.15, and the run failed the same way: the self-check of the quote checker expects it to flag a nested f-string that reuses its own quote, and the checker returned nothing. The checker is written to do nothing on 3.11 (it needs a tokenizer feature that only exists from 3.12), so its self-check can only pass on 3.12 or later. The PRD says the toolkit runs on "Python 3.11 or later", so 3.11 is a supported environment and every test should pass on it. The test is what is wrong, not the scripts it checks, and not the environment: on 3.11 such a line is already a syntax error, which the other test in the file catches. That makes it a code bug in code no PRD area covers, fixed by correcting the test so it checks the right guard on each Python version. It has nothing to do with E-084.
Diagnosis: Run 1 (the build's step 7): `uv run --directory prd-toolkit pytest -q -n auto tests --ignore tests/prd` printed `FAILED tests/test_py311_syntax.py::test_the_checker_flags_reused_quotes` (`assert [] == [1]`, line 42), `1 failed, 4049 passed`. Run 2: `uv run --directory prd-toolkit pytest -q -n auto tests/test_py311_syntax.py` printed the same failure, `1 failed, 77 passed`. Probe: `uv run --directory prd-toolkit python -c "import sys, tokenize; print(sys.version.split()[0], hasattr(tokenize, 'FSTRING_START'))"` printed `3.11.15 False`. Root cause: `reused_quotes` in prd-toolkit/tests/test_py311_syntax.py returns `[]` when `tokenize.FSTRING_START` is absent (Python 3.11), so `test_the_checker_flags_reused_quotes` asserting `== [1]` holds only on 3.12+; on 3.11 the same source fails `ast.parse(..., feature_version=(3, 11))`, which `test_parses_as_python_311` checks. The faulty code is the test, outside every adopted Boundary of adoption.md. Account: the file's docstring, “The scripts declare requires-python >= 3.11: none may use syntax that only parses on 3.12 or later.”, and prd.md §1: “Language: Python 3.11 or later.”
Resolution: fixed in 1b678329f699b70f111690fb6bbec1b2aac4e2cc, red run prd-toolkit/tests/test_py311_syntax.py::test_the_checker_flags_reused_quotes [unit]
Recurrence of: -

### E-086 lint-contracts and lint-ids tests capture the lint output in text mode, against the testing.md Assertions slot
Detected: 2026-11-25, user report (/prd-toolkit:prd-error), PRDAnvil/prd-toolkit#68
Classification: code bug
Confirmed: 2026-11-25, "Confirm the class (form)"
URL: https://github.com/PRDAnvil/prd-toolkit/issues/68
Evidence: Reported in PRDAnvil/prd-toolkit#68 (user report via /prd-toolkit:prd-error):
  run_lint in prd-toolkit/tests/prd/lint_contracts_support.py calls subprocess.run with
  capture_output=True, text=True, encoding="utf-8", errors="replace".
  run_lint in prd-toolkit/tests/prd/lint_ids_support.py calls subprocess.run with
  capture_output=True, encoding="utf-8", errors="replace" (encoding alone selects text mode).
  The lint-contracts tests (12 files, 85 calls) and the lint-ids tests (2 files, 62 calls) use them.
  testing.md Harness, Assertions: "a test captures a command's stdout and stderr as bytes, never in
  text mode (whose newline translation turns a \r into \n), and compares them with the expected text
  encoded as UTF-8".
  Only the T-183 tests (test_lint_contracts_schema_refs.py) use the bytes-mode run_lint_bytes.
Explanation: I ran a probe in a scratch copy of the repository. It swapped the lint for a stand-in that writes a line ending in a carriage return and newline, a byte that is not valid UTF-8, and a lone carriage return on stderr, and handed that output to the two helpers that the lint-contracts and lint-ids tests use to run the lint. Both helpers gave the tests a changed copy: each carriage return became a newline, and the invalid byte became a replacement character. The bytes helper that the four schema-refs tests use gave back the output unchanged. The testing rules of this PRD say a test captures a command's output as bytes, never in text mode, and compares it with the expected text encoded as UTF-8, so a test sees exactly what the command wrote. This is a code bug, not an invalid requirement: the testing rule is right and the two helpers break it. The helpers are test code that no adopted area covers, so the fix goes through the route for such code: a failing unit test first, then the fix in the two helpers alone. Every test file that cites a T-id stays as it is, so no black-box test is edited.
Diagnosis: Root cause: `run_lint` in prd-toolkit/tests/prd/lint_contracts_support.py:143 passes `text=True, encoding="utf-8", errors="replace"` to subprocess.run, and `run_lint` in prd-toolkit/tests/prd/lint_ids_support.py:119 passes `encoding="utf-8", errors="replace"`, which selects text mode on its own. Text mode translates `\r\n` and `\r` to `\n`, and `errors="replace"` turns an invalid byte into U+FFFD. The account they break, testing.md Harness, Assertions: `a test captures a command's stdout and stderr as bytes, never in text mode (whose newline translation turns a \r into \n), and compares them with the expected text encoded as UTF-8`. Run: `uv run --project prd-toolkit python -I probe.py`, from a scratch clone at aae7708, with each helper's lint script path pointed at a stub that writes stdout `x.md:1: rule: a\r\nb\xff\n` and stderr `\r`. The account expects the helper to give a test those bytes. It printed `lint_contracts_support.run_lint: stdout 'x.md:1: rule: a\nb�\n' stderr '\n'` and `lint_ids_support.run_lint: stdout 'x.md:1: rule: a\nb�\n' stderr '\n'`, while `lint_contracts_support.run_lint_bytes` printed `stdout b'x.md:1: rule: a\r\nb\xff\n' stderr b'\r'`. Callers: the lint-contracts tests (12 files, 85 calls) and the lint-ids tests (2 files, 62 calls); their whole-output checks today are empty-stderr checks, the rest line and substring checks. The helpers lie outside every adopted Boundary of adoption.md and cite no T-id.
Resolution: fixed in 7cfb309a9602f65bea6a0a7a960ca8ac1e867284, red run prd-toolkit/tests/test_lint_support_capture.py [unit]
Recurrence of: -

### E-087 The root README's slash-command list leaves out /prd-toolkit:prd-practices and /prd-toolkit:prd-pack
Detected: 2026-11-25, adoption extract of release (README.md:13 @05ae956)
Classification: code bug
Confirmed: 2026-11-26, "confirm all six as code bugs"
Touches: FR-271, FR-273
Explanation: I ran the release test for the root README's slash-command list with its expected-failure mark turned off. It failed: the list names ten commands, and the plugin ships twelve; prd-practices and prd-pack are missing. The PRD says the list shall name exactly the commands the plugin ships. That makes it a code bug: the PRD is right and the README is wrong. It is not an invalid requirement, since at adoption you said the list should include all of them.
Diagnosis: Run at 3e9bd32: `uv run --directory prd-toolkit pytest -q -n auto tests/prd/test_release_readmes.py tests/prd/test_release_prd_function.py --runxfail --tb=line -rf`. T-271.3 (`test_root_readme_slash_commands`) expected the line's names to equal the stems of `prd-toolkit/commands/*.md` and printed `only on the line: []; only in commands/: ['prd-pack', 'prd-practices']`. AC-271.3: `The set of names <name> that the **Slash commands** line of README.md holds as /prd-toolkit:<name> shall equal the set of stems of the files prd-toolkit/commands/*.md`. Root cause: `README.md:13` lists ten commands and was not updated when 0.8.11 and 0.8.12 added `prd-practices` and `prd-pack`.
Resolution: T-271.3 [integration], PRD 13.1.0, fixed in 07792ba
Recurrence of: -

### E-088 The plugin README says the skills still print bare /prd-change, which 0.8.7 removed
Detected: 2026-11-25, adoption extract of release (prd-toolkit/README.md:1738 @05ae956)
Classification: code bug
Confirmed: 2026-11-26, "confirm all six as code bugs"
Touches: FR-273
Explanation: I ran the release test for the plugin README's Tests and evals section with its expected-failure mark turned off. It failed: the section still says the skills print the bare /prd-change command. That stopped being true in 0.8.7, when every skill began printing the namespaced /prd-toolkit:prd-change. The PRD says the section shall not say that. It is a code bug, the PRD right and the README wrong, not an invalid requirement: at adoption you said that behaviour is gone and the README should not describe it.
Diagnosis: Run at 3e9bd32: `uv run --directory prd-toolkit pytest -q -n auto tests/prd/test_release_readmes.py tests/prd/test_release_prd_function.py --runxfail --tb=line -rf`. T-273.6 (`test_tests_and_evals_no_bare_command`) expected the section not to hold `that the skills' text still prints` and printed `AssertionError: that the skills' text still prints`. AC-273.6: `The ## Tests and evals section of prd-toolkit/README.md shall not say that the skills' text prints a bare /prd-<name> command`. Root cause: `prd-toolkit/README.md:1751` to 1753 still says `The bare /prd-change that the skills' text still prints gets "Unknown command"`; 0.8.7 namespaced every command the skills print and kept the sentence.
Resolution: T-273.6 [integration], PRD 13.1.0, fixed in 07792ba
Recurrence of: -

### E-089 The plugin README's update instruction leaves out the marketplace refresh that every Upgrade note gives
Detected: 2026-11-25, adoption extract of release (prd-toolkit/README.md:40 @05ae956)
Classification: code bug
Confirmed: 2026-11-26, "confirm all six as code bugs"
Touches: FR-273
Explanation: I ran the release test for the plugin README's update instructions with its expected-failure mark turned off. It failed: the README says to run claude plugin update and then /reload-plugins, and never says to refresh the marketplace first, so an update can find no newer version. The PRD says the README shall give three steps in order, starting with claude plugin marketplace update prdanvil, as every changelog Upgrade note does. Code bug: the PRD is right and the README is wrong; at adoption you said the marketplace refresh comes first.
Diagnosis: Run at 3e9bd32: `uv run --directory prd-toolkit pytest -q -n auto tests/prd/test_release_readmes.py tests/prd/test_release_prd_function.py --runxfail --tb=line -rf`. T-273.5 (`test_update_order`) expected `claude plugin marketplace update prdanvil` in the Install section and printed `AssertionError: 'claude plugin marketplace update prdanvil' not found after offset 0`. AC-273.5: `The ## Install section of prd-toolkit/README.md shall give the update of an installed copy as claude plugin marketplace update prdanvil, then claude plugin update prd-toolkit@prdanvil, then /reload-plugins, in that order`. Root cause: `prd-toolkit/README.md:40` to 41 give only `claude plugin update prd-toolkit@prdanvil`, then `/reload-plugins`; the changelog Upgrade notes (such as line 1405) give all three.
Resolution: T-273.5 [integration], PRD 13.1.0, fixed in 07792ba
Recurrence of: -

### E-090 The root README's prd function runs a scripts/prd in the working directory when no plugin is installed
Detected: 2026-11-25, confirmation of FR-274
Classification: code bug
Confirmed: 2026-11-26, "confirm all six as code bugs"
Touches: FR-274
Explanation: I ran the release test that runs the README's prd shell function with no prd-toolkit installed, with its expected-failure mark turned off. It printed the ls command's own No such file or directory error, then ran a scripts/prd it found in the current folder, and returned 0. The PRD says that in this case the function shall print prd-toolkit is not installed, run nothing and return 127. Code bug: the PRD is right and the function is wrong. You corrected FR-274 to say this at adoption.
Diagnosis: Run at 3e9bd32: `uv run --directory prd-toolkit pytest -q -n auto tests/prd/test_release_readmes.py tests/prd/test_release_prd_function.py --runxfail --tb=line -rf`. T-274.3 (`test_not_installed`) expected exit 127 with `prd-toolkit is not installed` on stderr and printed exit 0, stdout `wrong-launcher` and stderr `ls: .../emptyhome/.claude/plugins/cache/prdanvil/prd-toolkit/*/: No such file or directory`. AC-274.3: `If no folder matches $HOME/.claude/plugins/cache/prdanvil/prd-toolkit/*/ when the function would run the plugin's launcher (AC-274.2), the function shall print prd-toolkit is not installed on stderr, run nothing, and return 127`. Root cause: `README.md:45` runs `sh "$(ls -d ~/.claude/plugins/cache/prdanvil/prd-toolkit/*/ | sort -V | tail -1)scripts/prd" "$@"`; when ls matches nothing the substitution is empty, so it runs `sh scripts/prd` relative to the working directory.
Resolution: T-274.3 [integration], PRD 13.1.0, fixed in 07792ba
Recurrence of: -

### E-091 The root README's Features list does not say it names a selection of the skills
Detected: 2026-11-25, characterization of release (T-273.7)
Classification: code bug
Confirmed: 2026-11-26, "confirm all six as code bugs"
Touches: FR-273
Explanation: I ran the release test for the root README's Features list with its expected-failure mark turned off. It failed: the list names some of the skills and does not say it is a selection, so a reader takes it for all of them. The PRD says the list shall say it names the main skills, and that the plugin README lists all eleven, with a link to it. Code bug: the PRD is right and the README is wrong. That wording is your answer to Q-06 at adoption.
Diagnosis: Run at 3e9bd32: `uv run --directory prd-toolkit pytest -q -n auto tests/prd/test_release_readmes.py tests/prd/test_release_prd_function.py --runxfail --tb=line -rf`. T-273.7 (`test_features_list`) expected the flattened Features list to hold `the main skills` and printed `AssertionError: the Features list does not hold 'the main skills'`. AC-273.7: `The **Features:** list of README.md shall say that it names the main skills and that the plugin README lists all eleven, with a link to ./prd-toolkit/README.md`. Root cause: `README.md:5` opens the list with `**Features:**` and no sentence saying it is a selection of the eleven skills, and gives no link to the plugin README there.
Resolution: T-273.7 [integration], PRD 13.1.0, fixed in 07792ba
Recurrence of: -

### E-092 The plugin README links each design spec under docs/superpowers/specs/ instead of the folder
Detected: 2026-11-25, characterization of release (T-276.2)
Classification: code bug
Confirmed: 2026-11-26, "confirm all six as code bugs"
Touches: FR-276
Explanation: I ran the release test for the plugin README's links to the design specs with its expected-failure mark turned off. It failed: the README links each release's spec, 28 links in all, where the PRD says it shall hold exactly one, to the specs folder. Code bug: the PRD is right and the README is wrong; the single folder link is your answer to Q-05 at adoption. The fix also changes the unit tests that pin those spec links, which the build does.
Diagnosis: Run at 3e9bd32: `uv run --directory prd-toolkit pytest -q -n auto tests/prd/test_release_readmes.py tests/prd/test_release_prd_function.py --runxfail --tb=line -rf`. T-276.2 (`test_one_spec_link`) expected the link targets that start with `../docs/superpowers/specs/` to be `[../docs/superpowers/specs/]` and printed `assert [../docs/superpowers/specs/2026-10-29-prd-toolkit-design.md, ...] == [../docs/superpowers/specs/]` with `Left contains 27 more items`. AC-276.2: `The plugin README prd-toolkit/README.md shall hold exactly one Markdown link whose target starts with ../docs/superpowers/specs/, and that target shall be ../docs/superpowers/specs/`. Root cause: `prd-toolkit/README.md:11` to 31 and the changelog entries link each release's spec file (`grep -c` of the prefix prints 28); unit tests such as `tests/test_release_0_5.py` pin some of those links.
Resolution: T-276.2 [integration], PRD 13.1.0, fixed in 07792ba
Recurrence of: -

### E-093 a PRD change that adds an enforced section 5 standards row leaves the generated CI workflow stale, and neither the change procedure nor `prd change approve` catches it before the push
Detected: 2026-11-26, user report (/prd-toolkit:prd-error), PR #80
Classification: spec gap
Confirmed: 2026-11-26, "Confirm the class (form)"
Touches: FR-262, FR-263
URL: https://github.com/PRDAnvil/prd-toolkit/actions/runs/45910377365/job/140217032152
Evidence: Owner's report (2026-11-26), after PR #80 (PRD 13.3.0, release-area practices):
  The change added an enforced section 5 standards row for .claude-plugin/marketplace.json.
  prd change approve committed c4b77f9 (docs(prd): approve prd-toolkit 13.3.0) with lint exit 0.
  On PR #80, CI job prd-lint failed on its second step, sh .prd-toolkit/prd hooks check --ci docs/prd/prd-toolkit:
  stale: .github/workflows/prd-toolkit.yml: re-run prd_hooks.py ci --github --force
  Regenerating added a standards-2 job (plugin validate . on .claude-plugin/marketplace.json); fixed by b76a27b.
  changing-prds step 5's close says a generated CI include is stale when the change touched testing.md or operations.md;
  it does not name a section 5 standards row, and neither lint nor approve reported the stale workflow before the push.
Explanation: In a copy of the repository at the approval commit of PRD 13.3.0, the PRD lint CI runs passed, but the CI staleness check CI also runs said the generated workflow was stale and failed. On that same tree the approval command had approved the change without a word, and the change procedure only says to regenerate the workflow when testing.md or operations.md changed, so the stale file reached the pull request and failed its merge gate. The PRD lists every check the approval makes (the reply, the review, lint, the dry-run record, the pending row and CLAUDE.md) and says nothing about the generated CI files, so the code does what the PRD says and the PRD is silent: a spec gap, not a code bug. The question for you: do you want the approval to bring the generated CI files up to date itself and commit them with the approval, as it already does for the CLAUDE.md block, or to refuse while they are stale and name the command that regenerates them, or only the change skill told to run the staleness check before asking for approval? The first two are a PRD change to FR-262 or FR-263, built in the change area; the third changes only the skill text, which no adopted area covers.
Diagnosis: Probe in a scratch clone at c4b77f9 (docs(prd): approve prd-toolkit 13.3.0): `sh .prd-toolkit/prd lint --ci docs/prd/prd-toolkit` printed nothing, `lint-exit=0`; `sh .prd-toolkit/prd hooks check --ci docs/prd/prd-toolkit` printed `stale: .github/workflows/prd-toolkit.yml: re-run prd_hooks.py ci --github --force`, `check-ci-exit=1`. On the same tree, uncommitted, `prd change approve docs/prd/prd-toolkit --reply Approved --dry-run no dry run (wording only)` printed `approved prd-toolkit 13.3.0 c4b77f9` and exit 0. Root cause: the 13.3.0 change added the enforced section 5 row for `.claude-plugin/marketplace.json`, and `prd_hooks.py ci` writes one standards-N job per enforced row, so the workflow needed a standards-2 job (b76a27b added it). FR-262 lists the checks approve makes, AC-262.1 to AC-262.7 and AC-262.8 `shall run the checks of AC-262.1 to AC-262.7 in that order before it writes anything`; none names the generated CI files, and FR-263 AC-263.3 stages the PRD folder, the README, CLAUDE.md and vendored packs but no CI file. Sections searched and silent on CI staleness at approval: FR-262, FR-263 (change area). The skill text changing-prds SKILL.md step 5 says `when the change touched testing.md or operations.md, a generated CI include is stale`, which leaves out a section 5 standards row; that file is in the skills area (not started), outside every adopted Boundary.
Resolution: T-263.8 [integration], PRD 14.0.0, fixed in bbdec9e
Recurrence of: -

### E-094 test_diagrams.py::test_a_raw_quote_in_a_label_never_stops_the_publish_for_real failed once under the parallel unit run and passed alone
Detected: 2026-11-26, unit harness run, 0.8.23 release tree (fix/ci-stale-standards)
Classification: not a defect
Confirmed: 2026-12-08, "Confirm the class (form)"
Touches: FR-482, FR-483
Evidence: Seen 2026-11-27 on branch fix/ci-stale-standards (the 0.8.23 release tree), by the unit Levels harness command:
  uv run --directory prd-toolkit pytest -q -n auto tests --ignore tests/prd
    run 1 (before the 0.8.23 edits, at 77c0997): 4123 passed, 1 skipped
    run 2 (with the 0.8.23 edits): FAILED tests/test_diagrams.py::test_a_raw_quote_in_a_label_never_stops_the_publish_for_real
        1 failed, 4126 passed, 1 skipped in 302.37s
  The same test alone, right after run 2:
  uv run --directory prd-toolkit pytest -q "tests/test_diagrams.py::test_a_raw_quote_in_a_label_never_stops_the_publish_for_real"
    1 passed in 2.13s
  The failure's own traceback was not kept (the run's output was cut to its last lines).
Explanation: I ran the test twice more on this branch, each run kept whole in a file: once with its file alone and once inside the full unit suite, the run where it once failed. Both times it passed: the page was written, exit 0, and every diagram was either drawn or shown as its source with a note, as the publish requirements now say (a diagram that cannot be drawn shows its source and the page is still written). With the two earlier passing runs that makes four passes against the one failure of 27 November, whose output was cut before its reason, so nothing shows what failed then. Not a code bug: no run shows the code doing something the PRD forbids. Not unclassified: a run with the test's own input shows the system doing what the PRD says. If it fails again, its whole output is recorded as a new entry that names this one as its recurrence.
Diagnosis: not a defect: AC-483.1 says `If a mermaid fence cannot be drawn, the page shall show its source, HTML escaped, in <pre class="mermaid">, and the publish command shall print prd_publish: diagram at <file>:<line> shown as source: <reason> on stderr once per file, line and reason ... and still write the page and exit 0`. On a6a2e2a3 `uv run --directory prd-toolkit pytest -q -n auto tests/test_diagrams.py` printed `1 failed, 105 passed` with test_a_raw_quote_in_a_label_never_stops_the_publish_for_real passing (the one failure is E-166); the full unit Levels command `uv run --directory prd-toolkit pytest -q -n auto tests --ignore tests/prd` printed `2 failed, 4162 passed, 1 skipped in 453.21s` with it passing again (the failures are E-166 and the README blocks the open adoption has not yet regenerated); on 7f38c23 it passed twice too. Ruled out: the shared uv test cache being deleted under a running worker, since conftest.py pytest_sessionfinish returns early on every xdist worker and deletes environments-v2 once, on the controller; the renderer result is cached per source, so the two tabs never disagree. The 2026-11-27 failure kept no traceback.
Resolution: not a defect: two runs on a6a2e2a3, alone and in the full unit suite, passed, the page written and each diagram drawn or shown as source, as AC-483.1 says: If a mermaid fence cannot be drawn, the page shall show its source ... and still write the page and exit 0; the one failure of 2026-11-27 kept no output
Recurrence of: -

### E-095 The prd-status command says exit 2 means a wrong path with nothing printed, but prd status also exits 2 with output and for other causes
Detected: 2026-11-27, adoption extract of commands (prd-toolkit/commands/prd-status.md:37 @2b082aa)
Classification: code bug
Confirmed: 2026-11-27, "Confirm the class (form)"
Touches: FR-283
Explanation: I ran prd status two ways. With --json on a wrong path it exited 2 and still printed a JSON error document; on an unmigrated PRD at the right path it exited 2 with a message to move the adoption map. The PRD says the prd-status command should tell the agent, on exit 2, to read what was printed and act on its cause: a wrong path, an unmigrated PRD or an internal error. The command instead says nothing was printed and the path is wrong, so an agent keeps "fixing" a correct path. This is a code bug, not an invalid requirement: you confirmed the intended sentence at adoption, and the command file is what falls short of it.
Diagnosis: AC-283.4 says: "When the prd-status command runs, its instructions shall tell the agent, on `prd-status-exit=2`, to read what the script printed and act on its cause: a wrong path (fix the path), an unmigrated PRD or an internal error; and shall not say that nothing was printed (E-095)." Step 4 of prd-toolkit/commands/prd-status.md says `On prd-status-exit=2, the call was wrong and nothing printed: fix the path.` Runs on HEAD ef6ef52: `uv run --directory prd-toolkit pytest -q -n auto tests/prd/test_commands_status.py` reported T-283.4 XFAIL `known failure seen: flat(STEP(prd-status, 4)) holds the call was wrong and nothing printed: fix the path`. In a scratch clone, `.prd-toolkit/prd status docs/prd/nope --json` printed `{"interface": 1, "kind": "status", "error": "…/docs/prd/nope: no prd.md"}` and exited `2` (expected per AC-283.4: output to read); with adoption.md removed and a table in section 8, `.prd-toolkit/prd status docs/prd/prd-toolkit` printed `prd_status: …/prd.md: section 8: the adoption map moved to adoption.md in prd-toolkit 0.3; …` and exited `2` on the right path. prd_status.py also exits 2 on `internal error` (its catch-all). Root cause: the command file's step 4 sentence; the script is right.
Resolution: T-283.4 [integration], PRD 14.1.0, fixed in c649a64
Recurrence of: -

### E-096 The prd-context command says exit 2 means the arguments were wrong, but prd context also exits 2 for an internal error or an unmigrated PRD
Detected: 2026-11-27, adoption extract of commands (prd-toolkit/commands/prd-context.md:42 @2b082aa)
Classification: code bug
Confirmed: 2026-11-27, "Confirm the class (form)"
Touches: FR-284
Explanation: I ran prd context on an unmigrated PRD at the right path, with right arguments: it exited 2 with a message to move the adoption map. The PRD says the prd-context command should tell the agent, on exit 2, to read what was printed and act on its cause: wrong arguments, an unmigrated PRD or an internal error. The command instead says nothing was printed and the arguments are wrong, so an agent changes arguments that were never the problem. This is a code bug, not an invalid requirement: you confirmed the intended sentence at adoption, and the command file falls short of it. It is the same fault as E-095, in the sibling command.
Diagnosis: AC-284.5 says: "When the prd-context command runs, its instructions shall tell the agent, on `prd-context-exit=2`, to read what the script printed and act on its cause: wrong arguments (fix them), an unmigrated PRD or an internal error; and shall not say that nothing was printed (E-096)." Step 5 of prd-toolkit/commands/prd-context.md says `On prd-context-exit=2, the call was wrong and nothing printed: fix the arguments.` Runs on HEAD ef6ef52: `uv run --directory prd-toolkit pytest -q -n auto tests/prd/test_commands_context.py` reported T-284.5 XFAIL `known failure seen: flat(STEP(prd-context, 5)) holds the call was wrong and nothing printed: fix the arguments`. In a scratch clone with adoption.md removed and a table in section 8, `.prd-toolkit/prd context docs/prd/prd-toolkit --area commands` printed `prd_context: …/prd.md: section 8: the adoption map moved to adoption.md in prd-toolkit 0.3; …` and exited `2`, its arguments right. prd_context.py also exits 2 on `prd_context: internal error: …` (its catch-all). Root cause: the command file's step 5 sentence; the script is right.
Resolution: T-284.5 [integration], PRD 14.1.0, fixed in 695c7d9
Recurrence of: -

### E-097 The prd-context and prd-build commands send the agent to the repo pack to find an ID's area, but the repo pack lists no requirement IDs
Detected: 2026-11-27, confirmation of FR-284 (Q-57; prd-toolkit/commands/prd-context.md:32 @2b082aa)
Classification: code bug
Confirmed: 2026-11-27, "Confirm the class (form)"
Touches: FR-284, FR-288
Explanation: I printed the repo pack, which prd-context and prd-build tell the agent to use to find an ID's area when no area is given: its 93 lines hold no requirement ID at all, so the area cannot be found there. Asking prd context for FR-283 with no area exits 2 with "--req needs --area". A search of the features files for the FR-283 heading found its area, commands, at once. The PRD says both commands should tell the agent to find the area from the features file that holds the ID's heading, or ask, and not name the repo pack. This is a code bug, not an invalid requirement: you chose that sentence when you answered Q-57, and the command files still send the agent to the repo pack.
Diagnosis: AC-284.6 says: "When the prd-context command is given IDs and no area, its instructions shall tell the agent to find each ID's area from the `features/<area>.md` file that holds the ID's `### <ID>` heading, or to ask; and shall not name the repo pack as that source (E-097)." AC-288.7 says the same of prd-build. Step 2 of prd-toolkit/commands/prd-context.md and step 4 of prd-toolkit/commands/prd-build.md say `find the area each ID's block lives in from the repo pack, or ask`. Runs on HEAD ef6ef52: the pytest run of tests/prd/test_commands_context.py and tests/prd/test_commands_build.py reported T-284.6 and T-288.7 XFAIL `known failure seen: … holds find the area each ID's block lives in from the repo pack, or ask`. In a scratch clone, `.prd-toolkit/prd context docs/prd/prd-toolkit` printed 93 lines with `0` matching `(FR|NFR|UJ)-[0-9]` (its Areas line reads `- commands (adopted; Boundary: prd-toolkit/commands/**)`); `.prd-toolkit/prd context docs/prd/prd-toolkit --req FR-283` printed `prd_context: --req needs --area` and exited `2`; `grep -ln "^### FR-283 " docs/prd/prd-toolkit/features/*.md` printed `docs/prd/prd-toolkit/features/commands.md`. Root cause: the sentence in both command files.
Resolution: T-284.6 [integration], PRD 14.1.0, fixed in 6138d21
Recurrence of: -

### E-098 The unit test test_command_maps_arguments asserts the prd-context exit-2 sentence that E-096 removed, so the fix fails the unit level
Detected: 2026-11-27, build commands FR-284 --fixes E-096
Classification: code bug
Confirmed: 2026-11-27, "Confirm the class (form)"
Touches: FR-284
Evidence: Build commands FR-284 --fixes E-096, step 7 full run, unit level:
  uv run --directory prd-toolkit pytest -q -n auto tests --ignore tests/prd
  FAILED tests/test_context_routing.py::test_command_maps_arguments - Assertion...
  1 failed, 4135 passed, 1 skipped in 398.36s (0:06:38)
  Run alone, uv run --directory prd-toolkit pytest -q tests/test_context_routing.py::test_command_maps_arguments:
  >       assert "On `prd-context-exit=2`" in t and "nothing printed" in t
  E       AssertionError: assert ('On `prd-context-exit=2`' in '--- description: Print the focused context pack for one PRD task (prd-toolkit) --- Print the prd-toolkit context pack... act on its cause: wrong arguments (fix them), an unmigrated PRD (the message says what to move) or an internal error.' and 'nothing printed' in '...')
  tests/test_context_routing.py:79: AssertionError
  The test cites no T-id.
Explanation: I ran the unit tests after the E-096 fix: one failed, an old unit test that checks the words of the prd-context command. Its last check requires the exit-2 sentence to say "nothing printed", which is the exact wording E-096 removed. The PRD now says the command shall not say that nothing was printed. So the command is right and this one test still pins the old, wrong sentence. It is a code bug in the test, not in the command and not in the PRD. The test sits outside every adopted area, so the fix is mine to make: change that one check to look for the sentence the PRD asks for, with no check dropped, then prove it with a red run.
Diagnosis: AC-284.5 says the prd-context command shall tell the agent, on `prd-context-exit=2`, to read what the script printed and act on its cause, "and shall not say that nothing was printed (E-096)". prd-toolkit/tests/test_context_routing.py:79 (test_command_maps_arguments, which cites no T-id) asserts `"On \`prd-context-exit=2\`" in t and "nothing printed" in t`. Run on 695c7d9 (the E-096 fix): `uv run --directory prd-toolkit pytest -q -n auto tests --ignore tests/prd` printed `1 failed, 4135 passed, 1 skipped`; alone, `uv run --directory prd-toolkit pytest -q tests/test_context_routing.py::test_command_maps_arguments` failed at line 79 with `AssertionError` on `nothing printed`. The file lies under no adopted Boundary of adoption.md (context covers only prd_context.py and prdlint/context.py). Root cause: the test pins the pre-E-096 wording; the faulty code is the test, and its fix replaces `"nothing printed" in t` with checks for the AC-284.5 wording (`read what the script printed`, `an unmigrated PRD`, `an internal error`).
Resolution: fixed in 38d34f9e104efc74eb8d4fcb0646931c076ba358, red run prd-toolkit/tests/test_context_routing.py::test_command_maps_arguments [unit]
Recurrence of: -

### E-099 prd error replay runs every test of the file that cites the T-id, so an earlier fix cannot be proven once a later entry's regression test in the same file is un-marked
Detected: 2026-11-27, prd error replay E-096 (/prd-toolkit:prd-error)
Classification: invalid requirement
Confirmed: 2026-11-28, "Confirm the class (form)"
Touches: FR-076
Evidence: On fix/commands-e095-e097, after the E-096 and E-097 fixes were built and verified:
  .prd-toolkit/prd error resolve docs/prd/prd-toolkit E-096 --t T-284.5 --version 14.1.0 --commit 695c7d9 -> E-096 resolved code bug
  .prd-toolkit/prd error replay docs/prd/prd-toolkit E-096 -> E-096: T-284.5 fails on 695c7d9: prd-toolkit/tests/prd/test_commands_context.py (exit 1)
  At 695c7d9 the E-096 fix is in, so T-284.5's own test passes there; the same file also holds T-284.6 (E-097's regression test, un-marked later), which fails at 695c7d9 because E-097 was fixed afterwards in 6138d21.
  The E-097 replay over the same file held: E-097: T-284.6 fails on 6138d21^ and passes on 6138d21.
Explanation: I replayed E-096's fix in a scratch copy of the repository, as its close would. The replay failed: it says the fix commit still fails its test file. Then I ran that file test by test at the fix commit: E-096's own test passed, and the one failure was E-097's test, which sits in the same file and whose fix came one commit later. The PRD says the replay runs each test file that cites the T-id as a whole, before and after the fix, and fails the proof if the file fails after; it even notes that two entries whose tests share a file share one proof. The code does exactly that, so this is not a code bug. I propose invalid requirement: the rule makes a real fix unprovable whenever a later entry's test lands in the same file and is fixed by a later commit, and no allowed route then closes E-096 (resolving it with another commit to make the proof hold is forbidden). Do you want the replay to judge only the tests that cite the T-id, so each fix is proven on its own, or to keep whole-file runs, where E-096 stays open, or is closed as not a defect for the replay? The first makes it an invalid requirement, fixed in the PRD and then the code; the second makes it not a defect.
Diagnosis: AC-076.1 says the replay `shall take as the cited files each file under a test root, in the resolving commit's tree, whose text cites the T-id, and shall make one run per cited file ... with the file's path from the repository root as its one argument`, and AC-076.3: `if a cited file fails on <sha>, it shall print the finding <E-id>: <T-id> fails on <sha>: <file>`; FR-076's Edge cases add `two entries whose tests share a file share one proof, since the proof is per file`. prdlint/errorreplay.py does this (_cited_files, then _runs with the whole file as argument). Runs, in a scratch clone of 3562438: `prd error resolve docs/prd/prd-toolkit E-096 --t T-284.5 --version 14.1.0 --commit 695c7d9` printed `E-096 resolved code bug`; `prd error replay docs/prd/prd-toolkit E-096 --json` exited 1 with `E-096: T-284.5 fails on 695c7d9: prd-toolkit/tests/prd/test_commands_context.py` (the file exit 1 on 6d83113 and exit 1 on 695c7d9). At 695c7d9 with the tests of 3562438, `uv run --project prd-toolkit pytest -q -p no:xdist -rA prd-toolkit/tests/prd/test_commands_context.py` printed `PASSED ...::test_context_step_5_reads_exit_2_by_cause` (T-284.5) and `FAILED ...::test_context_step_2_finds_area_from_features_file` (T-284.6, E-097, fixed later in 6138d21): `1 failed, 5 passed`. Root cause: the AC's unit of proof is the cited file, not the tests that cite the T-id, so a later entry's un-marked test in the same file fails the earlier fix's after-run. A per-test proof needs the One test command to take a test id (the red run already passes `the path or id its test ran with`) and a way to name the tests that cite the T-id.
Resolution: T-076.10 [integration], PRD 15.0.0, fixed in 03467cc
Recurrence of: -

### E-100 The errors.md template's list of entry lines leaves out Reopened, URL and Explanation
Detected: 2026-11-27, adoption extract of prd-grammar (prd-toolkit/templates/prd/errors.md:2 @ef6ef52)
Classification: code bug
Confirmed: 2026-11-29, "All eight are code bugs"
Touches: FR-301
Explanation: I ran the PRD's own regression test for this, T-301.2, with its expected-failure marker turned off. It failed: the template's list of entry lines has no Reopened. The PRD says the errors.md template shall name every entry line in the grammar's order, the optional Reopened, URL and Explanation lines included. The PRD is right and the template comment is out of date, so this is a code bug, not an invalid requirement: nobody wants the comment to leave lines out.
Diagnosis: Reproduced on 33ec63f. Run: `uv run --directory prd-toolkit pytest -q -p no:randomly --runxfail tests/prd/test_prd_grammar_template_files.py -k test_errors_md_entry_line_order --tb=line`. Expected: pass. Printed: `KnownFailure: E-100: 'Reopened' not found after offset 98`. The comment, templates/prd/errors.md:2, reads `Entry lines in order: Detected, Classification, Confirmed, Touches, Evidence (…), Diagnosis, Resolution, Recurrence of.` AC-301.2: "The template errors.md shall name the entry lines in the order of prd-format.md's errors.md entry shape, the optional ones included: Detected, Classification, Reopened, Confirmed, Touches, URL, Evidence, Explanation, Diagnosis, Resolution and Recurrence of." Root cause: the comment dates from 4d75d2e; URL (5b01d52) and Reopened and Explanation (3710578) were added to the grammar later and the template was never updated. Regression T-id: T-301.2, already known-failing E-100.
Resolution: T-301.2 [integration], PRD 16.1.2, fixed in 1779ef8
Recurrence of: -

### E-101 prd-format.md calls platform-word the one warn rule, but test-refs and judged-case also warn
Detected: 2026-11-27, adoption extract of prd-grammar (prd-toolkit/references/prd-format.md:275 @ef6ef52)
Classification: code bug
Confirmed: 2026-11-29, "All eight are code bugs"
Touches: FR-307
Explanation: I ran the PRD's regression test for this, T-307.2, with its expected-failure marker off, and it failed: prd-format.md still says platform-word is the one warn rule. I also ran lint on a copy of this PRD with one known-failing case's symptom line removed, and it printed a warn finding from the test-refs rule, so the sentence is wrong. The PRD says prd-format.md shall name no rule as the one warn rule and shall point to prd_lint.py --list-rules for each rule's severity. The PRD is right and the reference is wrong, so this is a code bug. One thing to know: --list-rules shows test-refs and judged-case as error rules, though each can print a single warn finding, so the pointer the AC asks for will not show those warn findings either.
Diagnosis: Reproduced on 33ec63f. Run 1: `uv run --directory prd-toolkit pytest -q -p no:randomly --runxfail tests/prd/test_prd_grammar_format.py -k test_lint_output_names_no_single_warn_rule --tb=line`. Expected: pass. Printed: `KnownFailure: E-101: found in flat(text) what must be absent: ['the one warn rule']`. prd-format.md:275 reads `(platform-word is the one warn rule)`. Run 2, a probe in a scratch clone of 33ec63f with the symptom: line of T-312.6 deleted: `.prd-toolkit/prd lint docs/prd/prd-toolkit` printed `docs/prd/prd-toolkit/test-cases/prd-grammar.yaml:904: warn: test-refs: T-312.6: known-failing E-105 names no symptom; any failure would pass as it` and exited 0. judged-case also emits severity warn (rules/testcases.py:389). `.prd-toolkit/prd lint --list-rules` prints `test-refs error` and `judged-case error`. AC-307.2: "The file prd-format.md shall name no rule as the one warn rule, and shall point to `prd_lint.py --list-rules` for each rule's severity." Root cause: the sentence came in 871889d; the test-refs warn finding came in da9276f without it being changed. Regression T-id: T-307.2, already known-failing E-101.
Resolution: T-307.2 [integration], PRD 16.1.2, fixed in 522b676
Recurrence of: -

### E-102 test-levels.md says a case can carry six levels; the template and the grammar add smoke
Detected: 2026-11-27, adoption extract of prd-grammar (prd-toolkit/references/test-levels.md:3 @ef6ef52)
Classification: code bug
Confirmed: 2026-11-29, "All eight are code bugs"
Touches: FR-312
Explanation: I ran the PRD's regression test for this, T-312.4, with its expected-failure marker off. It failed because test-levels.md still says a case can carry six levels. The template's Levels table has a seventh row, smoke. The PRD says test-levels.md shall state no number of levels, shall say a level is a row of the PRD's Levels table, and shall hold a row for smoke. The PRD is right and the reference is wrong, so this is a code bug.
Diagnosis: Reproduced on 33ec63f. Run: `uv run --directory prd-toolkit pytest -q -p no:randomly --runxfail tests/prd/test_prd_grammar_guides.py -k test_test_levels_no_level_count --tb=line`. Expected: pass. Printed: `KnownFailure: E-102: found in flat(text) what must be absent: ['re:\\b(?:six|seven|eight|nine) levels\\b']`. test-levels.md:3 reads `The six levels a test case can carry in level:`. templates/prd/testing.md:15 is a smoke row, and prd-format.md:707 makes smoke a deploy-gate level. AC-312.4: "The file test-levels.md shall state no number of levels a case can carry, shall say that a level is a row of the PRD's testing.md Levels table, and shall hold a row for the level `smoke`." Regression T-id: T-312.4, already known-failing E-102.
Resolution: T-312.4 [integration], PRD 16.1.2, fixed in 90fbb5d
Recurrence of: -

### E-103 One quality-checklist item is a statement, not a yes-or-no question
Detected: 2026-11-27, adoption extract of prd-grammar (prd-toolkit/references/quality-checklist.md:27 @ef6ef52)
Classification: code bug
Confirmed: 2026-11-29, "All eight are code bugs"
Touches: FR-311
Explanation: I ran the PRD's regression test for this, T-311.4, with its expected-failure marker off. It failed because one checklist item in quality-checklist.md is a statement that does not end in a question mark, and a blank line cuts it off from the items around it. The PRD says every checklist item shall end with a question mark, with no blank line between two items. The PRD is right and the checklist is wrong, so this is a code bug.
Diagnosis: Reproduced on 33ec63f. Run: `uv run --directory prd-toolkit pytest -q -p no:randomly --runxfail tests/prd/test_prd_grammar_guides.py -k test_quality_checklist_every_item_a_question --tb=line`. Expected: pass. Printed: `KnownFailure: E-103: found what must be absent: ['re:^- \\[ \\] .*[^?\\n]$', 're:^- \\[ \\] .*\\n\\n- \\[ \\] ']`. quality-checklist.md:27 reads `- [ ] The Leaks slot says how a failure's traceback is kept free of test values.`, with an empty line 26 and an empty line 28. AC-311.4: "The lines of quality-checklist.md that start with `- [ ] ` shall each end with `?`, and no empty line shall sit between two such lines." Root cause: 421421d added the item in that form. Regression T-id: T-311.4, already known-failing E-103.
Resolution: T-311.4 [integration], PRD 16.1.2, fixed in 96ec97c
Recurrence of: -

### E-104 The references disagree on how many sufficiency elements a case has
Detected: 2026-11-27, adoption extract of prd-grammar (prd-toolkit/references/test-levels.md:31 @ef6ef52)
Classification: code bug
Confirmed: 2026-11-29, "All eight are code bugs"
Touches: FR-312
Explanation: I ran the PRD's regression test for this, T-312.5, with its expected-failure marker off. It failed because prd-format.md and contract-types.md each say a case has seven sufficiency elements, while test-levels.md and the lint rule count eight with ac included. The PRD says all three references shall count eight sufficiency elements, ac included. The PRD is right and two references are wrong, so this is a code bug.
Diagnosis: Reproduced on 33ec63f. Run: `uv run --directory prd-toolkit pytest -q -p no:randomly --runxfail tests/prd/test_prd_grammar_guides.py -k test_references_count_eight_sufficiency_elements --tb=line`. Expected: pass. Printed: `KnownFailure: E-104: ["prd-format.md: found in flat(text) what must be absent: ['seven sufficiency elements']", "contract-types.md: found in flat(text) what must be absent: ['seven sufficiency elements']"]`. prd-format.md:406 and contract-types.md:427 say `seven sufficiency elements`. test-levels.md:31 lists eight `sufficiency fields`, ac first. AC-312.5: "The references prd-format.md, contract-types.md and test-levels.md shall each count eight sufficiency elements, `ac` included, wherever they count them." Regression T-id: T-312.5, already known-failing E-104.
Resolution: T-312.5 [integration], PRD 16.1.2, fixed in e9a8591
Recurrence of: -

### E-105 test-levels.md limits code: targets to the unit level, but the grammar and this PRD's own cases do not
Detected: 2026-11-27, adoption extract of prd-grammar (prd-toolkit/references/test-levels.md:36 @ef6ef52)
Classification: code bug
Confirmed: 2026-11-29, "All eight are code bugs"
Touches: FR-312
Explanation: I ran the PRD's regression test for this, T-312.6, with its expected-failure marker off. It failed because test-levels.md's emphasis table still calls a code: target unit level only, while prd-format.md sets no level limit and this PRD's own integration cases target code: paths and lint clean. The PRD says test-levels.md shall set no level limit on a code: target. The PRD is right and the reference is wrong, so this is a code bug.
Diagnosis: Reproduced on 33ec63f. Run: `uv run --directory prd-toolkit pytest -q -p no:randomly --runxfail tests/prd/test_prd_grammar_guides.py -k test_test_levels_no_code_target_limit --tb=line`. Expected: pass. Printed: `KnownFailure: E-105: found in flat(text) what must be absent: ['unit level only']`. test-levels.md:36 reads `| unit | target: code:<function> (unit level only); …`. test-cases/commands.yaml T-281.1 is `level: integration` with `target: code:prd-toolkit/commands`, and `.prd-toolkit/prd lint docs/prd/prd-toolkit` exits 0. AC-312.6: "The file test-levels.md shall set no level limit on a `code:` target, as prd-format.md sets none." Regression T-id: T-312.6, already known-failing E-105.
Resolution: T-312.6 [integration], PRD 16.1.2, fixed in 2e44d4d
Recurrence of: -

### E-106 The openapi template says x-prd-ids holds FR ids; contract-types.md allows UJ, FR, NFR and AC ids
Detected: 2026-11-27, adoption extract of prd-grammar (prd-toolkit/templates/prd/contracts/openapi.yaml:2 @ef6ef52)
Classification: code bug
Confirmed: 2026-11-29, "All eight are code bugs"
Touches: FR-302
Explanation: I ran the PRD's regression test for this, T-302.4, with its expected-failure marker off. It failed because the openapi template's comment says x-prd-ids holds FR ids, and never names UJ, NFR or AC ids. The contract-types.md reference allows all four, and its own example lists AC ids. The PRD says the template shall say x-prd-ids holds UJ, FR, NFR or AC ids, as contract-types.md does. The PRD is right and the template is wrong, so this is a code bug.
Diagnosis: Reproduced on 33ec63f. Run: `uv run --directory prd-toolkit pytest -q -p no:randomly --runxfail tests/prd/test_prd_grammar_template_files.py -k test_openapi_ids_comment --tb=line`. Expected: pass. Printed: `KnownFailure: E-106: not held: ['UJ', 'NFR', 'AC']`. templates/prd/contracts/openapi.yaml:2 reads `# Required content per operation: operationId, x-prd-ids (FR ids), x-error-codes`. contract-types.md:23 allows defined UJ-, FR-, NFR- or AC- ids. AC-302.4: "The template's `contracts/openapi.yaml` shall say that `x-prd-ids` holds UJ, FR, NFR or AC ids, as contract-types.md's openapi section does." Regression T-id: T-302.4, already known-failing E-106.
Resolution: T-302.4 [integration], PRD 16.1.2, fixed in 3b3f8fb
Recurrence of: -

### E-107 contract-types.md's custom-type example validator can never fail
Detected: 2026-11-27, adoption extract of prd-grammar (prd-toolkit/references/contract-types.md:416 @ef6ef52)
Classification: code bug
Confirmed: 2026-11-29, "All eight are code bugs"
Touches: FR-308
Explanation: I ran the PRD's regression test for this, T-308.6, with its expected-failure marker off, and it failed: contract-types.md still gives the validator python3 -c "import sys; sys.exit(0)" as its custom-type example. I ran that validator on a broken file, and it exited 0, so it can never fail. The same section tells authors to use a validator that fails on a real defect and to prove it can fail. The PRD says contract-types.md shall give no example validator that exits 0 on every input. The PRD is right and the example is wrong, so this is a code bug.
Diagnosis: Reproduced on 33ec63f. Run 1: `uv run --directory prd-toolkit pytest -q -p no:randomly --runxfail tests/prd/test_prd_grammar_contract_types.py -k test_custom_example_validator_can_fail --tb=line`. Expected: pass. Printed: `KnownFailure: E-107: found what must be absent: ['python3 -c "import sys; sys.exit(0)"']`. Run 2: `printf 'not: [valid: yaml' | python3 -c "import sys; sys.exit(0)"` printed `validator-exit=0` on input that is not valid YAML. contract-types.md:416 gives that validator for the lookml example row, and contract-types.md:426-427 requires a validator that fails on a real defect (prove it can fail). AC-308.6: "The file contract-types.md shall give no example validator that exits 0 on every input, as `python3 -c \"import sys; sys.exit(0)\"` does." Regression T-id: T-308.6, already known-failing E-107.
Resolution: T-308.6 [integration], PRD 16.1.2, fixed in 1b9a029
Recurrence of: -

### E-108 scripts/ci-local.sh fails test-unit and test-integration locally while GitHub CI and the direct harness runs pass
Detected: 2026-11-28, user report (/prd-toolkit:prd-error)
Classification: code bug
Confirmed: 2026-11-28, "Confirm the class (form)"
Evidence: scripts/ci-local.sh on prd/adopt-prd-grammar (2026-11-28), and the same set on a clean origin/main worktree:
  ci-local: prd-lint pass
  ci-local: prd-trace pass
  ci-local: standards-1 pass
  ci-local: standards-2 pass
  ci-local: test-unit fail (46 failed, 13 errors)
  ci-local: test-integration fail (3 failed, 1435 passed, 23 xfailed)
  FAILED tests/test_deploy_repo.py::test_failing_check_fails_staging
  FAILED tests/test_doc_repo.py::test_approved_and_built_lint_clean_with_the_guide_area[approved]
  FAILED tests/prd/test_eval_scaffolds_build.py::test_ready_commits_what_install_wrote_and_leaves_a_clean_tree
  A common trace: evals/scaffolds/doc_repo.py line 532 commit(...) -> tests/legacy.py line 23 git(repo, "commit", "-q", "-m", message)
  subprocess.CalledProcessError: Command '['git', '-c', 'user.name=Legacy Dev', '-c', 'user.email=legacy@example.com', '-c', 'commit.gpgsign=false', 'commit', '-q', '-m', 'Add the files install wrote ...']' returned non-zero exit status 1.
  The same tests pass when run directly with the Levels harness commands, and GitHub CI passed test-unit and test-integration on PRs #88 and #89.
Explanation: What was run: one failing integration test (T-073.1), first in the stripped environment that ci-local gives each job (an empty HOME, only PATH, TMPDIR, LANG and the uv cache kept), and then the eval scaffold it drives, in a scratch clone in that same environment. What it printed: the test fails because a git commit inside the scaffold repository exits 1. That commit runs the repository's prd-toolkit git hooks, which start the prd launcher. With an empty HOME, uv cannot see the Python 3.11 it manages under your home folder, so the launcher picks Homebrew's Python 3.15 from PATH. One library (pydantic-core) has no ready-made package for 3.15, so uv tries to compile it. That needs Rust, and Rust has no default toolchain under an empty HOME, so the environment cannot be built, the hook fails and the commit fails. With your real HOME, the same launcher picks Python 3.11 and every test passes, and GitHub CI passes both jobs. What should happen: ci-local.sh says it runs the PR workflow's jobs locally, the way CI does, keeping only what makes runs fast. Here it removes the one thing (uv's own Pythons) that makes the local run pick the same kind of Python CI uses. Why this class: no PRD line covers ci-local.sh (no adopted area includes it), so its own account is the yardstick, and the script does not do what that account says. The fix would be in ci-local.sh (keep uv's Python folder, as it keeps uv's cache), with a failing test first. The nearest other class is environment: the machine has a Python 3.15 on PATH and no Rust default, and you could instead treat that as the thing to change. Do you want ci-local.sh to keep uv's managed Pythons so it matches CI on this machine, or to leave the script as it is and treat the Python 3.15 on PATH as this machine's environment? The first makes it a code bug fixed in ci-local.sh; the second an environment entry, fixed outside the repository.
Diagnosis: Root cause: `scripts/ci-local.sh` runs each job under `env -i HOME=<empty dir> PATH=... TMPDIR=... LANG=... UV_CACHE_DIR=... npm_config_cache=...`, so uv's managed Pythons under `$HOME/.local/share/uv/python` are invisible. The vendored launcher `.prd-toolkit/prd` line 7 then runs `uv python find --system ">=3.11"`, which prints `/opt/homebrew/opt/python@3.15/bin/python3.15` under the empty HOME (and `/Users/ivan/.local/share/uv/python/cpython-3.11-macos-aarch64-none/bin/python3.11` with the real HOME). Building the launcher environment for 3.15 fails: `error: Failed to build pydantic-core==2.46.5` ... `rustup could not choose a version of cargo to run, because one wasn't specified explicitly, and no default is configured.` (pydantic-core comes from openapi-spec-validator 0.9.0). So the scaffold repository's commit-msg and pre-commit hooks fail and `git commit` exits 1. Runs: (1) `env -i HOME=<tmp> PATH="$PATH" TMPDIR=... LANG=... UV_CACHE_DIR="$HOME/.cache/uv" uv run --directory prd-toolkit pytest -q -x -p no:cacheprovider tests/prd/test_eval_scaffolds_build.py -k test_ready_commits_what_install_wrote_and_leaves_a_clean_tree` expected `1 passed`, printed `1 failed, 3 deselected` with `subprocess.CalledProcessError: Command [git ... commit -q -m Add the files install wrote ...] returned non-zero exit status 1`. (2) In a scratch clone, the same env, `uv run --directory prd-toolkit python -B evals/scaffolds/deploy_repo.py <dst> ready` printed `scaffold-exit=1` and the pydantic-core build failure above; a probe `git commit` in `<dst>` printed `commit-exit=1`. (3) `uv python find --system ">=3.11"` with the real HOME printed the uv-managed 3.11. The account quoted in place of an AC, from the head of `scripts/ci-local.sh`: `run the PR workflow's jobs locally, the way CI does.` and `Only PATH, TMPDIR, LANG, UV_CACHE_DIR (default $HOME/.cache/uv) and npm_config_cache (default ~/.npm) of the real environment are kept, so runs stay fast.` No adopted Boundary matches `scripts/ci-local.sh`, so the fix takes Code no area covers.
Resolution: fixed in 6c9a3768eb6453dc7f5a3ddd8f63c6fdc9deec99, red run prd-toolkit/tests/test_ci_local_uv_python.py [unit]
Recurrence of: -

### E-109 test_no_old_marketplace_names fails once the changelog moves to prd-toolkit/CHANGELOG.md, which it does not skip as it skips README.md
Detected: 2026-11-28, build release FR-270,FR-272,FR-273
Classification: code bug
Confirmed: 2026-11-28, "I confirm with your recommendation"
Touches: FR-270
Evidence: uv run --directory prd-toolkit pytest -q -n auto tests --ignore tests/prd (step 7, at 5728d6d):
  FAILED tests/test_release_0_8_6.py::test_no_old_marketplace_names - Assertion...
  1 failed, 4092 passed, 1 skipped in 229.33s (0:03:49)
  E       AssertionError: assert ['CHANGELOG.m...aude-plugins'] == []
  E         Left contains 2 more items, first extra item: 'CHANGELOG.md: prd-toolkit@ihistand'
  tests/test_release_0_8_6.py:87: AssertionError
  The test cites no T-id. It skips README.md (rel == "README.md") when it scans the tracked files for the old marketplace names, and prd-toolkit/CHANGELOG.md, tracked since eef56a5, now holds the changelog entries that named them.
Explanation: I ran the one release test file that failed: one of its seven tests fails. That test checks that the old marketplace names no longer appear in the plugin files, but it lets them stay in the changelog, because old release entries mention them and history is kept as written. It found them in the new changelog file. The PRD says the changelog moves with its entry lines unchanged, so those old names are meant to be there. The test still lets them through only where the changelog used to live, inside the README. So the PRD and the new changelog are right, and the test is wrong: it never learned that the changelog moved. That is a code bug, not an invalid requirement. The fix is one line in the test, which no adopted area covers.
Diagnosis: tests/test_release_0_8_6.py::test_no_old_marketplace_names scans every file `git ls-files` lists under prd-toolkit/ for `prd-toolkit@ihistand`, `cache/ihistand` and `ihistand/claude-plugins`, and skips only `README.md` and `tests/`; its last assert, `outside = README.replace(c, "")`, shows its own account: the old names may stand inside the changelog and nowhere else. eef56a5 moved the changelog to prd-toolkit/CHANGELOG.md, entry lines unchanged as AC-270.3 states ("The first line of the plugin changelog `prd-toolkit/CHANGELOG.md` that matches …", Edge cases: "entry lines unchanged"), but kept the skip at `README.md`. Run `uv run --directory prd-toolkit pytest -q tests/test_release_0_8_6.py` at 5ad7140: expected `7 passed`, printed `1 failed, 6 passed` with `CHANGELOG.md: prd-toolkit@ihistand` among the hits. It passed in the builder round only because CHANGELOG.md was not yet tracked when it ran. The faulty code is the test itself, outside every adopted Boundary (no row of adoption.md covers prd-toolkit/tests/); the fix is to skip `CHANGELOG.md` beside `README.md`.
Resolution: fixed in 9e3cc601d6eade7dfa458f9ef3614912502ea201, red run prd-toolkit/tests/test_release_0_8_6.py::test_no_old_marketplace_names [unit]
Recurrence of: -

### E-110 no route deletes the tests that cite T-ids a PRD change removed, so trace test-cites-live fails every later build
Detected: 2026-11-29, user report (prdanvil-com E-008, via CS-001)
Classification: code bug
Confirmed: 2026-11-29, "Confirm the class (form)"
Evidence: Reported from prdanvil-com's E-008 (confirmed code bug there), through the CS-001 coordinator session:
  prdanvil-com's site build stopped: trace's test-cites-live (AC-082.2) fails on 27 tests that cite T-ids a PRD change removed.
  changing-prds says, for a removed test case, "delete it; drop its T-id from Tests:", and no step removes the test that cites it.
  prd-tester write writes only the T-ids it is given; Rewrite: needs a current case; Misread: needs a quote.
  building-from-prds forbids the builder and the caller to edit a test that cites a non-unit T-id.
  The code-no-area route forbids editing a file that cites a T-id.
  So no route of the toolkit deletes such a test, and every later build of that PRD stops at trace or closes built at best.
Explanation: I ran the consumer site's trace check, which only reads, and it failed with 27 findings, each a test that cites a test case a past PRD change removed. The toolkit's own rules say every test cites a live case, and its change procedure says to delete a removed test case. But no step of the toolkit then deletes the test that cites it: the tester only writes tests for cases it is given, the builder and the caller may not touch the tester's tests, and so every later build of that PRD stops at this check. The PRD is right that such tests must go; the procedures in the skills and the tester agent leave no way to remove them. That is a code bug in the skills, not a gap in the PRD: no adopted area covers the skills or the agent, so the fix is to the skills themselves, test first.
Diagnosis: Run: `prdanvil_com/.prd-toolkit/prd trace docs/prd/prdanvil-com` (read-only) printed 27 lines such as `tests/integration/test_assets.py:478: test-cites-live: cites T-030.3, which does not exist in the PRD` and `prd-trace-exit=1`; a clean trace prints nothing and exits 0. Root cause: skills/changing-prds/SKILL.md says, of a removed test case, `delete it; drop its T-id from Tests:`, and a grep of skills/, agents/ and commands/ finds no step that removes a test citing a removed T-id; testing-from-prds gives the tester only write, suite, Misread: and Rewrite: (each needs a live case), and building-from-prds forbids the builder and the caller to edit a test that cites a non-unit T-id. Paths a fix needs, each checked against the adopted Boundaries of adoption.md: skills/changing-prds/SKILL.md, skills/building-from-prds/SKILL.md and running-a-build.md, skills/testing-from-prds/SKILL.md and dispatching.md, agents/prd-tester.md, tests/test_testing_skill.py (all under prd-toolkit/): no adopted Boundary matches any of them; trace (AC-082.2) and tester-paths stay unchanged.
Resolution: fixed in 7428650, red run prd-toolkit/tests/test_remove_route.py [unit]
Recurrence of: -

### E-111 no resolve form closes an entry that a removal round fixed, so its trace proof cannot be recorded
Detected: 2026-11-29, user report (prdanvil-com E-008, via CS-001)
Classification: spec gap
Confirmed: 2026-11-29, "Confirm the class (form)"
Touches: FR-081, FR-080
Evidence: Reported by the CS-001 prdanvil-com session, after E-110's first real removal round:
  prdanvil-com's E-008 (confirmed code bug: 27 test-cites-live findings) was fixed by a removal round, commit eefc4ee.
  prd trace exited 1 with 27 findings before eefc4ee and prd-trace-exit=0 after it.
  No prd error resolve form fits that proof:
  --t/--version/--commit and --run need a regression T-id; a removal round has none.
  --red-run is for code no adopted area covers, with a test committed alone and run red.
  --ci-run is for environment or standard entries only; --not-a-defect would misrecord a real defect.
  running-a-build.md's removal round says nothing about the errors.md entry's Resolution.
  So E-008 stays confirmed with its fix in, and no route closes it.
Explanation: What was run: in a scratch copy of prdanvil-com, its trace check before and after the commit that removed the 27 stale tests, then each way the toolkit offers to close an error entry, on prdanvil-com entry E-008. What it printed: the trace check fails with 27 findings before the removal and is clean after it, so the fix is real and provable; but every close is refused: the usual fix form needs a test case for the fix (a removal leaves none), the red-run form needs a level with a single-test command and a test that fails then passes, the CI-run form takes only environment and standard entries, and not a defect would record a real defect as none. What the PRD says should happen: it lists exactly four kinds of resolution (a fix proven by a test case, an environment or CI run, not a defect, and a red run) and the check refuses anything else; it says nothing about an entry whose fix is the removal of tests, which the toolkit added in 0.8.28. This is the same kind of gap as E-075, which added the CI-run form when a CI-proven fix had no form. Why spec gap and not code bug: the code does exactly what the four forms say, so the code is not wrong; the PRD is silent on this case. It needs a fifth form for a fix proven by the trace check, or another rule that says how such an entry closes, written in the PRD first.
Diagnosis: Root cause: the error-replay area defines four Resolution forms and no other: `It has one of four forms: a fix with a T-id ...; an environment run ..., or a CI run ...; not a defect ...; and a red run ...` (features/error-replay.md, Words used below), AC-081.2 `If a Resolution line added in the range is none of the four forms, the check command shall print errors.md: <E-id>: resolution is not one of the four forms`, and the resolve ACs (AC-081.4, AC-081.6, FR-080) write only those; the removal round (skills/building-from-prds/running-a-build.md, A removal round, from E-110, 0.8.28) leaves no T-id and no red test, and no PRD line covers its entry. Runs, in a scratch clone of prdanvil_com at c55dd2c (vendored toolkit 0.8.28): `prd trace docs/prd/prdanvil-com` at `eefc4ee^` printed 27 `test-cites-live` findings and `prd-trace-exit=1`, at `eefc4ee` printed nothing and `prd-trace-exit=0`; `prd error resolve ... E-008 --version 3.1.0 --commit eefc4ee` printed `prd_error: a fix needs a T-id, its level and a commit` (exit 2); `... --t T-006.1 --version 3.1.0 --commit eefc4ee` printed `refused: T-006.1 has no test case` (exit 1); `... --commit eefc4ee --red-run tests/integration/test_site.py --level integration` printed `refused: integration has no One test command; ...` (exit 1); `... --ci-run <url> --version 3.1.0` printed `refused: E-008 is classed code bug; a CI run resolves an environment or standard entry only` (exit 1). The scratch clone stayed clean. Not code bug: prd_error.py and errorreplay.py do what the four forms say.
Resolution: T-322.1 [integration], PRD 17.0.0, fixed in 4254c894
Recurrence of: E-075

### E-112 prd error replay cannot prove a fix whose regression test case a later patch corrected: the proof commit holds the test from before the correction
Detected: 2026-11-29, E-067 close (prd error replay refused after the --fixes build closed verified, PR #99)
Classification: invalid requirement
Confirmed: 2026-11-29, "yes, invalid requirement is right"
Touches: FR-076
Evidence: The E-067 close, after /prd-toolkit:prd-build context FR-208 FR-209 --fixes E-067 closed verified (PR #99):
  .prd-toolkit/prd error resolve docs/prd/prd-toolkit E-067 --t T-209.2 --version 16.1.2 --commit 0b9a172e
  .prd-toolkit/prd error replay docs/prd/prd-toolkit E-067
  E-067: T-209.2 fails on 0b9a172e86f57936e52c6addf650134baa541f01: prd-toolkit/tests/prd/test_context_requirements.py
  prd-error-exit=1
  errors.md was put back with git restore; E-067 stays confirmed.
  Commits on fix/e067-glossary-area-label, in order:
  0b9a172e fix (builder round 1); T-209.2's test still tagged known-failing E-067
  6278d0ae tester un-marks T-209.2; its setup still inserts the pre-patch `reports` term
  63b31c9d PRD 16.1.2 patch: T-209.2 corrected to insert `area` (test case contradicted AC-209.1)
  a722f7e5 tester rewrites T-209.2's test with the `area` term; it passes on 0b9a172e
Explanation: I ran the close of E-067 again on the current main: the resolve, then the replay. The replay says the T-209.2 test fails on the fix commit, so it refuses to call E-067 fixed. Yet the build that fixed E-067 ran the same test on the same code and it passed. The difference is which copy of the test the replay picks. Its rule takes the first commit after the fix whose test for T-209.2 is no longer marked as an expected failure. That commit still holds the test from before a later PRD patch corrected T-209.2, and that old test fails because the test case itself was wrong (E-067's patch). The replay never looks at the corrected test that came two commits later. The replay does what its requirement says, and the requirement is what is wrong for this case. So this is an invalid requirement, not a code bug (a code bug would mean the code breaks the rule) and not a spec gap (the PRD is not silent: its rule picks the wrong commit). It is not E-111 either: E-111 has no resolve form at all, while here the form exists and its replay picks the wrong proof.
Diagnosis: AC-076.1 takes the cited files from the proof commit, defined as "the first commit, of the commit `<sha>` names and then the commits `git rev-list --topo-order --reverse --ancestry-path <sha>..<resolving commit>` prints, in that order, whose tree holds a file under a test root that cites the T-id and no file under a test root with a line that tags the T-id known-failing on the entry's E-id". For E-067 (`--commit 0b9a172e`): 0b9a172e still tags `@prd T-209.2 known-failing E-067`; 6278d0ae un-marks it but its setup inserts the pre-patch `reports` row (REPORTS_ROW); 63b31c9 (PRD 16.1.2) corrects T-209.2 to insert `area`; a722f7e5 rewrites the test with AREA_ROW. The proof commit is 6278d0ae. Run on main 33ec63f plus E-112's record: `prd error resolve docs/prd/prd-toolkit E-067 --t T-209.2 --version 16.1.2 --commit 0b9a172e` then `prd error replay docs/prd/prd-toolkit E-067`; expected `E-067: T-209.2 fails on 0b9a172e^ and passes on 0b9a172e`; printed `E-067: T-209.2 fails on 0b9a172e: prd-toolkit/tests/prd/test_context_requirements.py`, exit 1; errors.md restored. `git diff --stat 0b9a172e a722f7e5 -- prd-toolkit/scripts .prd-toolkit` prints nothing, and the build suite passed T-209.2 at a722f7e5: the corrected test passes on the fix's code. Root cause: AC-076.1 fixes the proof at the first un-marked commit, so a test case corrected later by a patch (an invalid-requirement fix of the test case, as changing-prds allows) is never the one replayed. Not E-111 (no resolve form for a removal round) and not a recurrence of E-099 (a later entry's test in the same file).
Resolution: T-076.11 [integration], PRD 18.0.0, fixed in aef3f762
Recurrence of: -

### E-113 prd error check reports four findings on commits of main that only rewrite tests in adoption tester rounds and cite entries not yet confirmed
Detected: 2026-11-30, user report (/prd-toolkit:prd-error), another session
Classification: not a defect
Confirmed: 2026-11-30, "I'll take your recommendations on both questions"
Touches: FR-252, FR-093
Evidence: Reported by another session, 2026-11-29, reproduced on a2a9c96:
  sh .prd-toolkit/prd error check docs/prd/prd-toolkit a02fa56..HEAD printed, exit 1:
  errors.md: E-095: commit 6dd070a2 changes code and cites E-095, which was not confirmed at that commit
  errors.md: E-096: commit 6dd070a2 changes code and cites E-096, which was not confirmed at that commit
  errors.md: E-097: commit 6dd070a2 changes code and cites E-097, which was not confirmed at that commit
  errors.md: E-103: commit 2c109dfb changes code and cites E-103, which was not confirmed at that commit
  6dd070a2 "test(prd): rewrite the four known-failing commands tests from their quoted symptoms"
  (commands adoption, prd-tester suite round 2; Refs: FR-283, FR-284, FR-288, E-095, E-096, E-097)
  changes only prd-toolkit/tests/prd/test_commands_context.py and test_commands_status.py.
  2c109dfb "test(prd): rewrite T-311.4 from its fixed item regex" (prd-grammar adoption;
  Refs: FR-311, E-103) changes only prd-toolkit/tests/prd/test_prd_grammar_guides.py.
  Neither commit is a fix: each writes or re-marks a known-failing test for an open entry.
  Until this is settled, fix PRs check origin/main..HEAD and name the four findings in the PR body (PR #96 did).
Explanation: What was run: the error check over the reported range on this branch, the same check over a range that starts at the second of the two commits, and, in a scratch copy, the commit hook on a commit that changes only a test and cites an entry nobody has confirmed. What it printed: the four reported findings and exit 1; the later range came out clean; the hook refused the commit, saying the entry is not confirmed and a commit that changes code may cite it only after it is. What the PRD says: once a commit touches anything outside the PRD folder, check and hook both hold that it may cite an entry only after that entry is confirmed; a commit that touches the PRD folder alone may cite an unconfirmed one. Tests sit outside the PRD folder, so the two adoption tester commits broke that rule, and the tools report it as written. Why not a defect and not a code bug: no PRD line exempts a commit that only changes tests, so the code is right by the PRD; whether the PRD is right is your call. The question: when an adoption tester round writes or re-marks a known-failing test for an entry that is still open and unconfirmed, do you want that commit to leave the entry out of its Refs line (the test and its case already name it), or do you want such a commit allowed to cite it? The first keeps the rule: not a defect, the tools stay as they are, and the four findings on main stay for good, so any check range has to start at the second commit or later and name them. The second makes it an invalid requirement: the PRD changes first to exempt a commit that only marks tests known-failing for the entries it cites, then the check and the hook follow, and the four findings disappear from every range once that fix is on main. A plain only-tests exemption would be too wide, because some fixes change nothing but a test and must still wait for confirmation.
Diagnosis: not a defect: the check and the commit-msg hook both do what the PRD says. Runs on 2fbd9cc: `sh .prd-toolkit/prd error check docs/prd/prd-toolkit a02fa56..HEAD` printed the four reported lines (E-095, E-096, E-097 at 6dd070a2; E-103 at 2c109dfb), exit 1; `sh .prd-toolkit/prd error check docs/prd/prd-toolkit 2c109dfb..HEAD` printed nothing, exit 0 (6dd070a2 is an ancestor of 2c109dfb). Probe in a scratch clone of 2fbd9cc: a one-line change to prd-toolkit/tests/prd/test_prd_grammar_guides.py staged and `sh .prd-toolkit/prd git-hook commit-msg docs/prd/prd-toolkit ../msg.txt` run with the message `Refs: FR-311, E-113` printed `prd-toolkit: E-113 is not confirmed; a commit that changes code may cite it only after prd_error.py confirm`, exit 1. At 6dd070a2 E-095 was `Classification: unclassified` with no Confirmed: line; E-103 had none at 2c109dfb. Root cause: prdlint/errors.py check_findings (about lines 476-486) and prdlint/githook.py commit_msg (line 22) take every path outside the PRD folder as code (trace.outside_prd), test roots included; githook.py has held this rule since e3b6f636 (2026-11-01), and the history does not show why the hook let 6dd070a2 and 2c109dfb through. PRD: no AC of its own states the never-confirmed rule of check (area errors, not started); AC-252.4 states it by reference: "If a commit in the range changes a file outside the PRD folder and cites in its `Refs:` an entry that holds no `Confirmed:` line at that commit because it was reopened, the check command shall print `errors.md: <E-id>: commit <sha8> changes code and cites <E-id>, which was not confirmed at that commit`, `<sha8>` being the first 8 hex digits of the commit SHA, as it does for an entry that was never confirmed, and exit 1." with contracts/cli.yaml check_reopen_findings (FR-252). The hook: AC-093.9 "If no staged path lies inside the Boundary, a staged path lies outside the PRD folder and a `Refs:` item names an errors.md entry with no `Confirmed:` line, the commit-msg hook shall print AC-093.5 problem for that entry ... and exit 1", and the FR-093 Edge cases "a commit that stages only paths inside the PRD folder may cite an unconfirmed entry": the line is drawn at the PRD folder, not at code. adopting-prds/SKILL.md says nothing about what a tester round commit cites in Refs. No PRD line exempts a test-only commit, so this is not a code bug. If the owner wants such commits allowed, it is an invalid requirement in AC-252.4 and AC-093.9 (plus an AC that states the never-confirmed rule itself), and the exemption must be narrower than test roots only: the Code no area covers route fixes a faulty test in a test-only commit, which must still wait for Confirmed:. Closing a range that crosses 6dd070a2 and 2c109dfb: check judges each commit message against the ledger at that commit with the rule of the script that runs, so under a changed rule such a range comes out clean once its branch merges a main whose .prd-toolkit/ carries it; under the rule as it stands the four findings stay, and a range starts at 2c109dfb or later (or origin/main..HEAD) and names them, as CLAUDE.md does for c8f48cf.
Resolution: not a defect: AC-093.9 and AC-252.4 refuse a commit that changes a file outside the PRD folder and cites an unconfirmed entry, and the FR-093 Edge cases free only a commit that stages paths inside the PRD folder; the owner keeps that rule, so a tester round commit leaves an unconfirmed entry out of Refs, and the four findings on 6dd070a2 and 2c109dfb stay: a check range starts at 2c109dfb or later, or names them
Recurrence of: -

### E-114 prd lint --list-rules prints one severity per rule, but judged-case and test-refs, listed as error, also emit warn findings
Detected: 2026-11-30, user report (/prd-toolkit:prd-error), another session
Classification: not a defect
Confirmed: 2026-11-30, "I'll take your recommendations on both questions"
Touches: FR-003, FR-169
Evidence: Reported by another session, 2026-11-29, found while diagnosing E-101 (resolved in PR #104).
  sh prd-toolkit/scripts/prd lint --list-rules printed, among its lines:
  judged-case error
  platform-word warn
  test-refs error
  Yet the reading shows prdlint/rules/testcases.py yielding judged-case findings with severity warn,
  and a test-refs warn for a known-failing case that names no symptom.
  references/prd-format.md line 276, as fixed for E-101, says prd_lint.py --list-rules prints each
  rule's severity, so this gap leaves that pointer misleading.
Explanation: What was run: the lint rule list, and, in a scratch copy, the lint after deleting the symptom line from one known-failing test case. What it printed: the list calls judged-case and test-refs `error` and platform-word `warn`; the lint then printed a `warn: test-refs` finding and exited 0. What the PRD says: the rule list prints the one severity each rule is registered with, and the PRD says outright that judged-case and test-refs are error rules that also report some findings at severity `warn`; the help command prints both as `(error)` as well. Why not a defect: the code and the PRD agree, and the PRD is not silent, so it is not a spec gap either; the nearest other class, invalid requirement, holds only if you want the list to say something else. The question: for a rule like test-refs, whose findings are errors except one kind at severity `warn`, do you want the rule list to keep printing the rule own severity (`test-refs error`), or to show that it can also warn (for example `test-refs error,warn`)? The first keeps it not a defect, and nothing changes. The second makes it an invalid requirement: the lint-cli requirement, its test case and the help requirement change first, then the code; it changes the list output format, which the PRD treated as a breaking change the last time it changed.
Diagnosis: not a defect: --list-rules prints the one severity each rule is registered with, as the PRD says. Run on 2fbd9cc: `sh prd-toolkit/scripts/prd lint --list-rules` printed 41 lines, among them `judged-case error`, `platform-word warn` and `test-refs error`, exit 0, which is the stdout_exact_lines of T-003.1 word for word. Probe in a scratch clone of 2fbd9cc: line 871 of docs/prd/prd-toolkit/test-cases/change.yaml (the `symptom:` of T-260.10, `known-failing: E-076`) deleted, then `sh prd-toolkit/scripts/prd lint docs/prd/prd-toolkit` printed `docs/prd/prd-toolkit/test-cases/change.yaml:870: warn: test-refs: T-260.10: known-failing E-076 names no symptom; any failure would pass as it`, exit 0. Code: prd_lint.py line 70 prints registry.SEVERITY.get(name, error) for each rule; registry.rule() registers one severity per rule; rules/testcases.py lines 389 and 477 give single findings severity warn. PRD: AC-003.1 "When run with `--list-rules`, the lint command shall print every registered rule as `<name> <severity>`, the severity `error` or `warn`, one per line sorted by name, and exit 0, whether or not a folder argument is given and without reading it." Its Edge cases: "0.8.0 registers 40 rules, `platform-word` the only `warn` one, and 0.8.11 adds the 41st, `practices` (error), with the practices area". AC-158.1 and AC-163.4 require the judged-case and test-refs warn findings; AC-169.1 has `prd_help.py --rule <name>` print `<name> (error)` for judged-case and test-refs; the FR-169 Edge cases: "`judged-case` and `test-refs` are `error` rules, although they also report `warn` findings (AC-158.1, AC-163.4) → AC-169.1". So the PRD defines a rule severity apart from the severity of single findings, and is not silent on it; prd-format.md line 276 ("`prd_lint.py --list-rules` prints each rule's severity") is true in that sense. Related, not a recurrence: E-101 (FR-307) fixed the reference that called platform-word the one warn rule. If the owner wants --list-rules to show the warn findings, AC-003.1, its Edge cases, T-003.1 and AC-169.1 change: an invalid requirement, and a change to the output format.
Resolution: not a defect: AC-003.1 prints every registered rule as `<name> <severity>`, and the FR-169 Edge cases say `judged-case` and `test-refs` are `error` rules, although they also report `warn` findings (AC-158.1, AC-163.4); the owner keeps that form, so `test-refs error` stands
Recurrence of: -

### E-115 A word of digits before a redirection escapes the guard's Bash checks
Detected: 2026-11-29, adoption extract of tester-guard (prd-toolkit/scripts/prd_tester_guard.py:354 @e5de196c)
Classification: code bug
Confirmed: 2026-12-10, "Approved"
Touches: FR-333, FR-334, FR-335, FR-336
Explanation: I ran the tester guard on its own, in a throwaway copy of the repository, with four tester commands. "mkdir prd-toolkit/tests/a 2026" (2026 is a folder outside the test roots) was refused, as it should be. The same command with " > /dev/null" added after it was allowed, and so was "grep -rn x prd-toolkit/tests 2026 > prd-toolkit/tests/out.txt", which reads a path outside every root into a file the tester may read. "mkdir prd-toolkit/tests/a 2>/dev/null", where 2 really is a stream number written against the arrow, was allowed, which is right. The existing test for this case, T-333.8, fails the same way. The PRD says a number is treated as a stream number only when it is written against the arrow with no space; a number set apart by a space is an ordinary argument and is checked like the rest. The guard instead drops any number just before an arrow, space or not, so that argument is never checked and the tester can create or read files outside its folders. The PRD is right and the code is wrong, so this is a code bug, not an invalid requirement or a spec gap: the PRD already states the behaviour exactly.
Diagnosis: Reproduced twice. Test: `uv run --directory prd-toolkit pytest -q -n auto tests/prd tests/prd/test_tester_guard_bash.py -k test_t333_8 -rxX` printed `XFAIL … E-115: a word of digits before a redirection escapes the guard's Bash checks` (`1 xfailed`): its strict expected failure fires only when every run of T-333.8 exits 0 with no stderr, where the case expects exit 2 with `<WRITE>`, `<WRITE>` and `<READ>`. Probe in a scratch clone of 2a540dd8, the guard fed a `prd-toolkit:prd-tester` Bash hook input with a scratchpad: `mkdir prd-toolkit/tests/a 2026` exits 2 with `prd-tester may only write under: …` (expected); `mkdir prd-toolkit/tests/a 2026 > /dev/null` exits 0 with no stderr (expected exit 2, `prd-tester may only write under: …`); `grep -rn x prd-toolkit/tests 2026 > prd-toolkit/tests/out.txt` exits 0 (expected exit 2, read); `mkdir prd-toolkit/tests/a 2>/dev/null` exits 0 (expected, a real descriptor). Root cause: `_check_segment` in prd-toolkit/scripts/prd_tester_guard.py:354 runs `if args and args[-1].isdigit(): args.pop()` on every redirection operator, and the shlex lexer (`punctuation_chars=True`) gives `2026 > /dev/null` and `2026>/dev/null` the same tokens, so a spaced word of digits is dropped from the checked arguments. AC-333.6: "The guard shall take a word of digits as a redirection's descriptor only when it is written against the operator with no space between (`2>&1`, `2>/dev/null`); a word of digits set apart by a space before the operator (`2026 > /dev/null`) is an argument, checked as the segment's other arguments are." The guard drops it whatever the spacing.
Resolution: T-333.8 [integration], PRD 26.1.1, fixed in 079dbeaee64cd41b0e248a14e111bc32c42e855c
Recurrence of: -

### E-116 A redirection's target is never checked for $, { or a leading ~
Detected: 2026-11-29, adoption extract of tester-guard (prd-toolkit/scripts/prd_tester_guard.py:353 @e5de196c)
Classification: code bug
Confirmed: 2026-12-10, "Confirm the class (form)"
Touches: FR-333
Explanation: What was run: the guard was handed, as the tester's Bash commands, a listing whose output goes to a file name built from shell expansions (`$HOME`, `${HOME:+../…}`) or starting with `~`, and the regression test T-333.9 was run. What it printed: the guard allowed every one, with exit 0 and no message, while the same words outside a redirection are refused. What the PRD says: AC-333.7 says a redirection target that holds `$`, `{` or `~` is refused as a run, the same as any other word that holds them. The shell expands such a name before it writes, so the guard checks one path and the shell writes another: `tests/${HOME:+../src/app.py}` becomes `tests/../src/app.py`, outside the test roots. Why a code bug: the PRD already states the rule, the testing skill and prd-format.md promise the same, and the rule is right; only the code skips the check for redirection targets. It is not a spec gap, because AC-333.7 covers it, and not an invalid requirement, because allowing the tester to write through an expansion would let it write outside its roots.
Diagnosis: Reproduced on 1d22428a. Run 1: `uv run --directory prd-toolkit pytest -q tests/prd/test_tester_guard_bash.py -k "test_t333_9 or test_t333_10" -rxX` printed `XFAIL … T-333.9 - E-116: a redirection's target is never checked for $, { or a leading ~`: both runs of T-333.9 exit 0 with no stderr, where the case expects exit 2 and `<RUN>`. Run 2, a probe in a scratch clone that feeds the guard a prd-tester Bash call: `ls prd-toolkit/tests > prd-toolkit/tests/${HOME:+../scripts/prd_tester_guard.py}`, `ls prd-toolkit/tests > prd-toolkit/tests/$HOME` and, with the working directory in prd-toolkit/tests, `ls . > ~/notes` each printed `exit 0` and an empty stderr, where `exit 2` and the run refusal were expected. Controls in the same probe: `ls prd-toolkit/tests/${HOME}` and `ls ~/x` each printed `exit 2` and `prd-tester may only run under: …`. Root cause: `_check_segment` (prd-toolkit/scripts/prd_tester_guard.py:387) checks a redirection target only with `has_glob` and `ctx.can_write` or `ctx.can_read`, as a literal path (lines 397 to 407), then skips it with `i += 2`; the test `if "$" in t or "{" in t or t.startswith("~")` (line 409) sees only words outside a redirection. AC-333.7: "If a redirection's target holds `$`, `{` or `~`, the guard shall refuse with run, as AC-333.3 refuses such a word outside a redirection." AC-333.4 allows a target only when it "holds none of `*`, `?`, `[`, `$`, `{` and `~`".
Resolution: T-333.9 [integration], PRD 26.1.1, fixed in 39e4b6491d7b71b793fd819ed80dbf4d7b4fb8f1
Recurrence of: -

### E-117 A ~ inside a word passes, though the docs say a command containing ~ is blocked
Detected: 2026-11-29, adoption extract of tester-guard (prd-toolkit/scripts/prd_tester_guard.py:365 @e5de196c)
Classification: code bug
Confirmed: 2026-12-10, "Confirm the class (form)"
Touches: FR-333
Explanation: What was run: the guard was handed, as a tester's Bash command, `ls prd-toolkit/tests/a~b`, a word with a `~` in its middle, and the regression test T-333.10 was run. What it printed: the guard allowed it, with exit 0 and no message. What the PRD says: AC-333.3 refuses as a run any word that holds `$`, `{` or `~`, wherever the `~` stands, and the testing skill and prd-format.md tell the tester that a command containing `~` is blocked. The code refuses a `~` only at the start of a word, so it checks less than the PRD and the docs promise. Why a code bug: the PRD rule is clear, and it is the safer one, because bash expands a `~` inside some words (after the `=` of `dir=~/x`), so a mid-word `~` can reach a path the guard never checked. The nearest other class, invalid requirement, would mean you want a mid-word `~` allowed and the PRD and docs narrowed to a leading one.
Diagnosis: Reproduced on 1d22428a. Run 1: `uv run --directory prd-toolkit pytest -q tests/prd/test_tester_guard_bash.py -k "test_t333_9 or test_t333_10" -rxX` printed `XFAIL … T-333.10 - E-117: a ~ inside a word passes`: the run exits 0 with no stderr, where the case expects exit 2 and `<RUN>`. Run 2, a probe in a scratch clone that feeds the guard a prd-tester Bash call: `ls prd-toolkit/tests/a~b` printed `exit 0` and an empty stderr, where `exit 2` and the run refusal were expected; `ls prd-toolkit/tests > prd-toolkit/tests/a~b` also printed `exit 0` (that target is E-116's). Control in the same probe: `ls ~/x` printed `exit 2` and `prd-tester may only run under: …`. Root cause: the test `if "$" in t or "{" in t or t.startswith("~")` in `_check_segment` (prd-toolkit/scripts/prd_tester_guard.py:409) looks for `$` and `{` anywhere in a word but for `~` only at its start. AC-333.3: "If a segment holds any of the following, the guard shall refuse with run: … a word outside a redirection that holds `$`, `{` or `~`".
Resolution: T-333.10 [integration], PRD 26.1.1, fixed in 8fe8e13803a4277647ed662387cc60a224fbabab
Recurrence of: -

### E-118 A testing.md that is not UTF-8 blocks every call of the tester, reads of the PRD folders included
Detected: 2026-11-29, adoption extract of tester-guard (prd-toolkit/scripts/prd_tester_guard.py:201 @e5de196c)
Classification: code bug
Confirmed: 2026-12-11, "confirm E-118 and E-119 as code bugs"
Touches: FR-325
Explanation: I ran the tester-guard tests twice. T-325.9 gives one PRD folder a testing.md that is not valid UTF-8 and then lets the tester read inside that folder and write under another PRD's test root. The guard blocked both calls with an internal decoding error. The PRD says such a testing.md is recorded as a problem, the same way a missing one is: that folder stays readable, and the other PRD folders keep their test roots. The PRD is right and the code is wrong, so this is a code bug and not an invalid requirement.
Diagnosis: Run twice at 3b036e32, the integration harness on `tests/prd/test_tester_guard_fail_closed.py tests/prd/test_tester_guard_test_roots.py`: `uv run --directory prd-toolkit pytest -q -n auto <the two files> -rxX` printed `12 passed, 2 xfailed`; with `--runxfail`, T-325.9 printed for both runs `exit 2` and stderr `prd-tester guard error: UnicodeDecodeError: 'utf-8' codec can't decode byte 0xff in position 2056: invalid start byte (blocked)`, where run_1 expects exit 0 and run_2 `prd-tester may only write under: (none) (testing.md is missing or has no Test roots: orders/testing.md is not UTF-8)`. Root cause: `_load_prds` (prd-toolkit/scripts/prd_tester_guard.py:202-205) reads testing.md with `read_text(encoding="utf-8")` and catches only OSError, so UnicodeDecodeError reaches the catch-all in `main` (prd_tester_guard.py:686-689). AC-325.6: "If a PRD folder's `testing.md` cannot be read as UTF-8, the guard shall record the problem `<name>/testing.md is not UTF-8`, as AC-325.3 records a missing one: that PRD folder stays a read root, and the other PRD folders keep their test roots and harness commands (AC-325.4)."
Resolution: T-325.9 [integration], PRD 30.0.0, fixed in b7ed1754
Recurrence of: -

### E-119 The raw-text test for prd-tester blocks a session that is not the tester
Detected: 2026-11-29, adoption extract of tester-guard (prd-toolkit/scripts/prd_tester_guard.py:620 @e5de196c)
Classification: code bug
Confirmed: 2026-12-11, "confirm E-118 and E-119 as code bugs"
Touches: FR-332, FR-323
Explanation: I ran the tester-guard tests twice. T-332.4 runs the guard under a Python older than 3.9 with a call from a session that is not the tester, whose text happens to mention prd-tester. The guard blocked it, saying python3 is older than 3.9, because under an old Python it only looks for the word anywhere in the input. The PRD says that under an old Python the guard still reads who is calling: it blocks only the tester, and lets any other session through whatever its text mentions. The PRD is right and the code is wrong, so this is a code bug and not an invalid requirement.
Diagnosis: Run twice at 3b036e32, the integration harness on `tests/prd/test_tester_guard_fail_closed.py tests/prd/test_tester_guard_test_roots.py`: `uv run --directory prd-toolkit pytest -q -n auto <the two files> -rxX` printed `12 passed, 2 xfailed`; with `--runxfail`, T-332.4 printed `run_1: exit 2, expected 0` with stderr `prd-tester guard error: python3 is older than 3.9 (blocked)`, where AC-332.3 expects nothing printed and exit 0. Root cause: `main` (prd-toolkit/scripts/prd_tester_guard.py:665-670) blocks under `sys.version_info < (3, 9)` whenever the raw stdin text holds `prd-tester`, before the input is parsed and its `agent_type` read. The non-JSON branch (prd_tester_guard.py:676-678) matches AC-323.3 and is not at fault. AC-332.3: "If the interpreter that runs the guard is older than Python 3.9, the guard shall read the input's `agent_type` as FR-323 does: for a tester's hook input it shall print the one stderr line `prd-tester guard error: python3 is older than 3.9 (blocked)` and exit 2, and for another session's input it shall print nothing and exit 0, whatever its text mentions."
Resolution: T-332.4 [integration], PRD 30.0.0, fixed in b7ed1754
Recurrence of: -

### E-120 A dry run may read the vendored pack.yaml under prd-tester.md, but the dry-run pass terms fail any read outside the PRD folder and the scratch folder
Detected: 2026-12-03, user report (/prd-toolkit:prd-error)
Classification: code bug
Confirmed: 2026-12-03, "Confirm the class (form)"
Touches: FR-330
Evidence: User report, 2026-12-03: prd-tester.md line 21 lets a dry run read the vendored pack's pack.yaml
  ("in a dry run, only its `pack.yaml`"), but dry-run-prompt.md's pass terms (line 71) pass a dry run
  only when every path under FILES READ is inside <PRD_DIR>/ or the run's own <SCRATCH_DIR>/, so a
  dry run that reads .prd-toolkit/packs/<name>/pack.yaml, as the tester is allowed to, fails its pass
  terms by their letter.
  Seen in the change set prd-toolkit/CS-001's prd-toolkit dry run on 2026-12-01: the tester's FILES READ
  listed the vendored pack.yaml; the caller treated it as allowed by prd-tester.md and passed the run.
  prd-toolkit/agents/prd-tester.md:21: "In a write or a suite you may read the vendored pack's files
  under `.prd-toolkit/packs/`; in a dry run, only its `pack.yaml`."
  prd-toolkit/skills/authoring-prds/dry-run-prompt.md:71-73: "The dry run passes only when every
  question is dismissed, TESTS has one path for every T-id in the slot, every path under FILES READ is
  inside `<PRD_DIR>/` or the run's own `<SCRATCH_DIR>/`, and the integrity check found no changed path
  outside `<SCRATCH_DIR>/`. Anything else fails it."
Explanation: What was run: the prd-tester dry runs of the change set prd-toolkit/CS-001 on 2026-12-01, six rounds. What they printed: every report listed, under FILES READ, a listing of the vendored packs folder and a read of the service pack.yaml, besides the PRD folder and the run folder. What should happen: the tester agent says a dry run may read the vendored pack.yaml and nothing else of the pack, so the read itself was allowed; but the dry-run pass terms that the caller judges by say a run passes only when every file read lies in the PRD folder or the run folder, and anything else fails it. Followed to the letter, every dry run that reads a pack.yaml fails, though the tester did what it was told. The caller passed the run on the tester rule. Why a code bug and not a spec gap: no PRD requirement governs these instruction files (no adopted area covers the agents or the two skills), so the account is their own text, and it contradicts itself; the change that let the tester read pack.yaml (2026-11-05) updated the tester side and not the pass terms. The question for you: do you want a dry run to be allowed to read the vendored pack.yaml (the pass terms gain it), or a dry run kept to the PRD folder and its run folder alone (the tester rule loses it)? The first keeps the 2026-11-05 intent, since a dry-run test imports a helper the pack ships and only pack.yaml says what it ships; the second would also need that tester eval revised.
Diagnosis: Run: the CS-001 prd-toolkit dry-run reports (prd-tester, 2026-12-01) printed under FILES READ `Listed .prd-toolkit/packs/` and `Read .prd-toolkit/packs/service/pack.yaml (it ships no harness helper)`; the pass terms expect every FILES READ path under `<PRD_DIR>/` or `<SCRATCH_DIR>/`. The account: prd-toolkit/agents/prd-tester.md:21 and prd-toolkit/skills/testing-from-prds/SKILL.md:78 say "In a write or a suite you may read the vendored pack's files under `.prd-toolkit/packs/`; in a dry run, only its `pack.yaml`." The contradicting text: prd-toolkit/skills/authoring-prds/dry-run-prompt.md:71-73 "every path under FILES READ is inside `<PRD_DIR>/` or the run's own `<SCRATCH_DIR>/` ... Anything else fails it."; prd-toolkit/skills/testing-from-prds/dispatching.md:113 "FILES READ inside the PRD folder and the run's own dry-run directory"; prd-toolkit/skills/authoring-prds/SKILL.md:75 "the tester's own rule keeps a dry run to the PRD folder and its dry-run directory" and its gate "FILES READ holds only paths under the PRD folder and the run's dry-run directory". Root cause: 26e672b6 (2026-11-05, the tester reads the vendored packs, with the eval tester-pack-helper-unstated-asks) changed prd-tester.md and testing-from-prds/SKILL.md:78 and left the three pass-term passages as they were. The guard agrees with the tester side: FR-330 AC-330.1 takes `.prd-toolkit/packs` as a read root ("Read, Glob, Grep, `ls` and a checked `grep` are then allowed in it"). All five files lie outside every adopted Boundary (areas agents, authoring-prds and testing-from-prds are not started).
Resolution: fixed in ed9cea22aa0f5be037b001701357d10a88743a01, red run prd-toolkit/tests/test_dry_run_pack_read.py [unit]
Recurrence of: -

### E-121 prd error check reads a resolution's test citations and known-failing tags from the working tree, not from the head of its range
Detected: 2026-12-05, adoption extract of errors (prd-toolkit/scripts/prdlint/errors.py:498 @51d1cd73)
Classification: code bug
Confirmed: 2026-12-05, "Confirm the class (form)"
Touches: FR-351, FR-081
Explanation: The errors suite ran the error check over a range in a scratch repository after deleting, from the files on disk only, the test that the range's last commit still holds. The check printed that the fixed test case is cited by no test, and failed. The PRD says the check reads test citations and known-failing tags from the range's last commit and never from the files on disk, so it should have printed nothing and passed. The PRD is right and the code is wrong: a check of a range has to judge that range, whatever is checked out. That makes it a code bug, fixed in the code, and not an invalid requirement, which would mean the PRD asked for the wrong thing.
Diagnosis: reproduced: the integration harness narrowed to the nine errors test files (`uv run --directory prd-toolkit pytest -q -n auto tests/prd/test_errors_check_resolution.py … -rx`, `60 passed, 5 xfailed`) ran T-351.9. It deletes the file that cites T-003.1 from the working tree, commits nothing, and runs `prd error check` over a range whose head still holds that file. AC-351.3 prints `errors.md: <E-id>: <T-id> is cited by no test` "when no file under a test root in the tree of `<head>` cites the T-id", and "the working tree is never read for either line", so the expected result is no output and exit 0. It printed `errors.md: E-001: T-003.1 is cited by no test` and exited 1, the case's symptom, held by its strict xfail. Root cause: `check_findings` (prd-toolkit/scripts/prdlint/errors.py:498 @51d1cd73) checks the T-id's test case and the changelog against the PRD as `<head>` holds it, but builds `cited` and `tagged` with `trace.citations(prd, repo_root)` and `trace.tagged_citations(prd, repo_root)`, which scan the files on disk under the working tree's test roots.
Resolution: T-351.9 [integration], PRD 27.0.0, fixed in 38ec15fda9a51fb873480d15a34814111f099641
Recurrence of: -

### E-122 prd error resolve --t looks up the T-id's test case before it checks the flags, so a usage error comes out as a refusal
Detected: 2026-12-05, adoption extract of errors (prd-toolkit/scripts/prd_error.py:114 @51d1cd73)
Classification: code bug
Confirmed: 2026-12-05, "Confirm the class (form)"
Touches: FR-347, FR-081
Explanation: The errors suite ran the error command's resolve with a T-id that is not well formed (foo), a version and a commit. It refused with "foo has no test case" and exit 1. The PRD says resolve first checks the flags it was given and reports a malformed T-id as a usage error ("not a T-id: 'foo'", exit 2), and only then looks the T-id up. The PRD is right and the code is wrong: it looks the T-id up before it checks the flags, so a mistyped command reads as a refusal of the entry. That makes it a code bug, fixed in the code, and not an invalid requirement, which would mean the order the PRD gives is the wrong one.
Diagnosis: reproduced: the same run (`uv run --directory prd-toolkit pytest -q -n auto tests/prd/test_errors_resolve.py … -rx`, `60 passed, 5 xfailed`) ran T-347.7, whose first run is `prd error resolve docs/prd/orders E-004 --t foo --version 1.0.0 --commit abcdef1`. AC-347.3 makes the first usage error that applies "before it looks up the T-id's test case", here `prd_error: not a T-id: 'foo'` with exit 2. It printed `refused: foo has no test case` and exited 1, the case's symptom, held by its strict xfail. Root cause: for `--t` with no `--run` and no `--not-a-defect`, `_run` calls `_level(prd, args.t)` (prd-toolkit/scripts/prd_error.py:114 @51d1cd73) before `errors.resolve` checks the version, the T-id's form and the commit, so the lookup's refusal comes first and `errors.resolve`'s `not a T-id` check never fires for the fix form.
Resolution: T-347.7 [integration], PRD 27.0.0, fixed in 38ec15fda9a51fb873480d15a34814111f099641
Recurrence of: -

### E-123 prd error new counts an empty first Evidence line that the error-entries rule does not count
Detected: 2026-12-05, adoption extract of errors (prd-toolkit/scripts/prdlint/errors.py:110 @51d1cd73)
Classification: code bug
Confirmed: 2026-12-05, "Confirm the class (form)"
Touches: FR-343, FR-145
Explanation: The errors suite recorded a new entry from an Evidence file of 21 lines whose first line is empty and whose other 20 lines hold text. The command refused it as "Evidence: is 21 lines; at most 20". The PRD says the empty lines at the start of the file are dropped, as those at its end are, so the file holds 20 lines and the entry should have been written. The PRD is right and the code is wrong: the code drops empty lines only at the end, so it counts a line that the ledger's own lint rule does not count. That makes it a code bug, fixed in the code, and not an invalid requirement.
Diagnosis: reproduced: the same run (`uv run --directory prd-toolkit pytest -q -n auto tests/prd/test_errors_new.py … -rx`, `60 passed, 5 xfailed`) ran T-343.13, whose first run is `prd error new docs/prd/orders … --evidence-file <tmp>/evidence.txt` on a 21-line file whose first line is empty. AC-343.4 says the command shall "drop the empty lines at the file's start and at its end", so the expected result is `E-001` with an entry of 20 Evidence lines and exit 0. It printed `refused: Evidence: is 21 lines; at most 20` and exited 1, the case's symptom, held by its strict xfail. Root cause: `new` (prd-toolkit/scripts/prdlint/errors.py:110-114 @51d1cd73) strips the end of each line and drops the empty lines at the end only, then counts the empty first line toward the limit of 20; the `error-entries` rule counts the `Evidence:` line only when its text is not empty (AC-145.2).
Resolution: T-343.13 [integration], PRD 27.0.0, fixed in 38ec15fda9a51fb873480d15a34814111f099641
Recurrence of: -

### E-124 prd error new reports an Evidence file it cannot read as an internal error
Detected: 2026-12-05, confirmation of FR-343 (Q-64)
Classification: code bug
Confirmed: 2026-12-05, "Confirm the class (form)"
Touches: FR-343
Explanation: The errors suite recorded a new entry with an Evidence file that does not exist. The command printed `internal error: FileNotFoundError` and stopped. The PRD says a file that cannot be read is a usage error naming the file (`--evidence-file <file>: cannot be read`, exit 2), reported before any other check. You chose that answer for this case at confirmation. The PRD is right and the code is wrong: an internal error is how the toolkit reports its own bugs, not a mistyped path. That makes it a code bug, fixed in the code, and not an invalid requirement.
Diagnosis: reproduced: the same run (`uv run --directory prd-toolkit pytest -q -n auto tests/prd/test_errors_new.py … -rx`, `60 passed, 5 xfailed`) ran T-343.14: `prd error new docs/prd/orders … --touches -,FR-003 --evidence-file <tmp>/missing.txt` with no such file. AC-343.8 makes the usage error `prd_error: --evidence-file <file>: cannot be read` "before any other check of `new`", with exit 2 and errors.md unchanged. Its stderr started `prd_error: internal error: FileNotFoundError`, the case's symptom, held by its strict xfail. Root cause: `_run` reads the file with `Path.read_text(encoding="utf-8")` (prd-toolkit/scripts/prd_error.py:91 @51d1cd73) and catches nothing there, so the OSError of a missing file or a folder reaches the catch-all in `main`, and a file that is not UTF-8 raises a ValueError printed as the decoder's own message.
Resolution: T-343.14 [integration], PRD 27.0.0, fixed in 38ec15fda9a51fb873480d15a34814111f099641
Recurrence of: -

### E-125 prd error resolve --run names a commit when its run id is malformed
Detected: 2026-12-05, confirmation of FR-347 (Q-66)
Classification: code bug
Confirmed: 2026-12-05, "Confirm the class (form)"
Touches: FR-347
Explanation: The errors suite ran the error command's resolve with a run id that holds a comma (`a,b`) and no commit. It printed `--run takes a run id and no commit`, which blames a commit that was never given. The PRD says a run id with white space or a comma gets its own message naming the value (`--run takes one run id with no white space and no comma; got 'a,b'`), and the commit message is kept for a run given with a commit. You chose that answer at confirmation. The PRD is right and the code is wrong: the code tests both mistakes in one condition and gives them one message. That makes it a code bug, fixed in the code, and not an invalid requirement.
Diagnosis: reproduced: the same run (`uv run --directory prd-toolkit pytest -q -n auto tests/prd/test_errors_resolve.py … -rx`, `60 passed, 5 xfailed`) ran T-347.6: `prd error resolve docs/prd/orders E-004 --run 'a,b' --version 1.0.0`. AC-347.3 makes `prd_error: --run takes one run id with no white space and no comma; got '<value>'` "when `--run` is given without `--commit` and its value holds white space or a comma", so the expected stderr is `prd_error: --run takes one run id with no white space and no comma; got 'a,b'` with exit 2. Its stderr was `prd_error: --run takes a run id and no commit`, the case's symptom, held by its strict xfail. Root cause: `resolve` tests a `--commit` given with `--run` and a malformed run id in one condition (`if commit is not None or not _RUN.fullmatch(run)`, prd-toolkit/scripts/prdlint/errors.py:251 @51d1cd73), so both print the commit message.
Resolution: T-347.6 [integration], PRD 27.0.0, fixed in 38ec15fda9a51fb873480d15a34814111f099641
Recurrence of: -

### E-126 The site-docs coverage check fails on the prd_error contract keys the errors adoption added to cli.yaml, which the help catalogue gives no text for
Detected: 2026-12-05, failing tests T-341.4, T-315.1, T-315.2 and T-342.2 (scripts/ci-local.sh)
Classification: code bug
Confirmed: 2026-12-05, "Confirm the class (form)"
Touches: FR-341, FR-315, FR-342
Evidence: scripts/ci-local.sh at ad63d52: test-integration fail; prd-lint, prd-trace, standards-1, standards-2, test-unit pass
  FAILED tests/prd/test_site_docs_check.py::test_check_names_missing_and_differing_pages[D0-DW]
  FAILED tests/prd/test_site_docs_coverage.py::test_repository_sources_give_no_coverage_finding[D0]
  FAILED tests/prd/test_site_docs_check.py::test_check_after_write_is_clean[D0-DW]
  FAILED tests/prd/test_site_docs_stale.py::test_check_names_stale_pages[D0-DW]
  4 failed, 1655 passed, 10 xfailed in 231.69s (0:03:51)
  site_docs.py --check stdout, among its lines:
  coverage: error: prd_error.arguments: no text for '--title T'
  coverage: error: prd_error.output: no text for 'new_entry'
  coverage: error propose: prd_error.propose_output: no text for 'class_usage'
  coverage: error resolve: prd_error.resolve_output: no text for 'run_line_no_t'
  coverage: error check: prd_error.check_findings: no text for 'structure'
  coverage: error check: prd_error.check_exit_codes: no text for '2'
  coverage: prd_error.encoding: covered by no entry
  coverage: prd_error.confirm_invocation: covered by no entry
  coverage: prd_error.check_usage: covered by no entry
Explanation: The local CI run of this branch, and then the integration tests of the docs-site generator run on their own, failed four tests. Each failure is the generator's coverage check printing lines like `coverage: error: prd_error.arguments: no text for '--title T'`: 31 lines, one for each item the errors adoption added to the error command's CLI contract, which the help catalogue has no text for. The PRD says the repository's own sources give no coverage finding, and that the toolkit's own tests fail when a contract key is added without its text. The tests do exactly what the PRD says. The contract additions are right too: you confirmed them in the adoption. What is wrong is the help catalogue, which has not caught up with them. That makes it a code bug, fixed by writing the catalogue's text, and not an invalid requirement: the rule that every contract key has its text is the one you want, and nothing in the PRD changes.
Diagnosis: reproduced: `uv run --directory prd-toolkit pytest -q -n auto tests/prd/test_site_docs_coverage.py tests/prd/test_site_docs_check.py tests/prd/test_site_docs_stale.py` printed `4 failed, 4 passed`, failing T-341.4, T-315.1, T-315.2 and T-342.2. AC-341.4 says "The repository's own sources shall give no finding of this block, so that `--check`, run against a site whose pages the script has just written, prints no `coverage:` line and the toolkit's own tests fail when a `cli.yaml` key, a rule or a setting is added without its text". T-341.4 expects no `coverage:` line. `site_docs.py --site <tmp>/site --check` printed 31, from `coverage: error: prd_error.arguments: no text for '--title T'` through `coverage: error check: prd_error.check_exit_codes: no text for '2'` (AC-341.1), then `coverage: prd_error.encoding: covered by no entry`, `prd_error.confirm_invocation`, `prd_error.confirm_output` and `prd_error.check_usage` (AC-341.2). T-315.1, T-315.2 and T-342.2 fail on the same lines appended to the output they expect. Root cause: commit 9746f343 (the errors extraction) extended `contracts/cli.yaml` `prd_error` with the arguments, output keys, propose, resolve and check items, `encoding`, `confirm_invocation`, `confirm_output` and `check_usage`, as the owner confirmed them. The help catalogue `prd-toolkit/references/help/commands.yaml` (area help) still holds only the text written for the earlier, shorter `prd_error` contract (7f469093), so its `error`, `error propose`, `error resolve` and `error check` entries give no text for the new items, and no entry covers the four new sub-keys.
Resolution: T-341.4 [integration], PRD 20.1.1, fixed in 2b8ac7dc
Recurrence of: -

### E-127 The tester guard blocks a prd-tester suite agent's Read of its own background run's `tasks/<id>.output` file, which the testing skill says it allows
Detected: 2026-12-05, prd-tester suite report, --fixes E-126 build (site-docs)
Classification: invalid requirement
Confirmed: 2026-12-05, "Confirm the class (form)"
Touches: FR-331
Evidence: prd-tester suite report, Mode: suite, regression T-ids T-315.1, T-315.2, T-341.4, T-342.2 of a --fixes build (path's user and project parts redacted):
  QUESTIONS
  - The guard blocked my Read of the background run's output file, `/private/tmp/claude-<uid>/<project>/<session>/tasks/<id>.output`. It allows reads only under the PRD folder, the scratchpad, `prd-toolkit/tests` and `.prd-toolkit/packs`, and that `tasks` folder sits outside the scratchpad. The skill (rule 7) says the guard should allow a `<id>.output` file there. Either the guard does not match this session's tasks path or the skill overstates what it allows. I did not retry another way. RESULTS rest only on the task's reported exit code 0, plus the foreground output shown before the run was moved to the background (dots and 6 x's, no F).
  Notes:
  - The whole integration suite ran. It went to the background after 180 s and ended with exit code 0.
  Session scratchpad of the same session: /private/tmp/claude-<uid>/s/<n>/scratchpad (a sibling of the <project> folder, not its parent).
Explanation: I ran the tester guard on its own, in a throwaway copy of the repository, three times. Each time it got a tester's request to read its own background test run's output. The first time, the folders were laid out the way this Claude Code session lays them out: the scratch folder in one place, the background output in another. The guard refused, with the same message the tester saw. With the scratch folder moved next to the output folder, it allowed the read. With no scratch folder at all (the headless case E-032 fixed), it allowed it too. The PRD says the guard allows this read only from the output folder that sits next to the scratch folder, and refuses it whenever a scratch folder is named. So the guard does exactly what the PRD says. The PRD assumes a folder layout this Claude Code session does not use, and the testing skill promises the tester a read the PRD does not allow. That makes it an invalid requirement, not a code bug: the code matches the requirement, and the requirement is what is wrong. It is not an environment problem either: nothing is misconfigured, and Claude Code places these folders this way itself. Do you want the tester to read its own background output wherever Claude Code keeps it, matched by the session's own id as the headless case already is? Or only from beside the scratch folder, as the PRD says now? The first makes it an invalid requirement, fixed by revising FR-331 (a major change) and then the guard. The second means the skill's promise is what changes, and the tester runs long suites in the foreground.
Diagnosis: Reproduced once against the guard alone, in a scratch clone of 7a3211a: a hook input for `prd-toolkit:prd-tester` with a Read of `<base>/<project>/<session id>/tasks/b1.output`, its `session_id` and `scratchpad_dir` `<base>/s/<n>/scratchpad` (this session's layout) exits 2 with `prd-tester may only read under:` the PRD folder, the scratchpad, `prd-toolkit/tests` and `.prd-toolkit/packs`, the message in the evidence; the same Read with `scratchpad_dir` `<base>/<project>/<session id>/scratchpad` (beside `tasks`) exits 0, and with no `scratchpad_dir` exits 0 (AC-331.3). Root cause: this Claude Code session keeps its scratchpad at `<tmp>/claude-<uid>/s/<n>/scratchpad` and its background output at `<tmp>/claude-<uid>/<project>/<session id>/tasks/`, so the scratchpad's parent holds no `tasks` folder, and FR-331 allows the Read only from the `tasks` folder beside a named scratchpad. AC-331.1: "whose resolved parent is the folder `tasks` beside the scratchpad (in the scratchpad's parent, a folder and no symbolic link)". AC-331.4: "or if the hook input names a scratchpad, the guard shall refuse such a Read with read." The guard does what both say; FR-331's Edge cases already note that the guard "does not pin where Claude Code keeps" the `<session id>/tasks` folder, but only for a session with no scratchpad. The tester's rule 7 in skills/testing-from-prds/SKILL.md says "the guard lets you read only an `<id>.output` file there", a Read AC-331.4 refuses in this layout. Same symptom as resolved E-032, another cause: E-032 (no `scratchpad_dir`) is fixed by AC-331.3, and that fix holds.
Resolution: T-331.7 [integration], PRD 27.0.0, fixed in a1fd7c72

### E-128 A pack grader that exits non-zero gets the hint to sign in to Claude Code
Detected: 2026-12-05, adoption extract of judge (prd-toolkit/scripts/prdlint/judge.py:226 @51d1cd73)
Classification: code bug
Confirmed: 2026-12-10, "confirm all three as code bugs"
Touches: FR-378
Explanation: I ran the judge tests twice. T-378.6 grades a case with a pack's own grader command that fails with exit code 1. The judge stopped and named the failure, as it should, but its hint said to sign in to Claude Code, which a pack grader never uses. The PRD says a failing pack grader gets the hint to check the pack's grader command, and only the default grader gets the sign-in hint. The PRD is right and the code is wrong, so this is a code bug and not an invalid requirement.
Diagnosis: Run twice at 54b79d76, the integration harness on `tests/prd/test_judge_record.py tests/prd/test_judge_grader_fails.py`: `uv run --directory prd-toolkit pytest -q -n auto <the two files> -rxX` printed `11 passed, 3 xfailed`; with `--runxfail`, T-378.6 printed `KnownFailure: E-128: stderr's last line is the sign-in hint; exit 2`, stderr `prd_judge: cannot judge T-001.9: the grader exited 1: pack grader broke` then `prd_judge: hint: sign in to Claude Code (claude /login) or fix the grader, then rerun`. Root cause: `grade_once` (prd-toolkit/scripts/prdlint/judge.py:225-226) raises CannotJudge with the sign-in hint for every grader that exits non-zero; `_call` (judge.py:199-212) already tells a pack grader from the default one for its other failures. AC-378.1: "The hint line is `prd_judge: hint: sign in to Claude Code (claude /login) or fix the grader, then rerun` for the default grader, and `prd_judge: hint: check the pack's grader: command` for a pack's `grader:` command."
Resolution: T-378.6 [integration], PRD 28.0.0, fixed in 6e5e2afde9420debd787fa96a85b5a23cc020279
Recurrence of: -

### E-129 The record names the --model value for a case a pack grader graded
Detected: 2026-12-05, adoption extract of judge (prd-toolkit/scripts/prdlint/judge.py:319 @51d1cd73)
Classification: code bug
Confirmed: 2026-12-10, "confirm all three as code bugs"
Touches: FR-376, FR-383
Explanation: I ran the judge tests twice. T-383.7 grades a case with a pack's own grader and passes --model sonnet. The case passed, and its record named the model as sonnet, although the pack grader never received that option and no such model graded anything. The PRD says the record names no model whenever a pack grader graded the case, whatever --model says. The PRD is right and the code is wrong, so this is a code bug and not an invalid requirement.
Diagnosis: Run twice at 54b79d76, the integration harness on `tests/prd/test_judge_record.py tests/prd/test_judge_grader_fails.py`: `uv run --directory prd-toolkit pytest -q -n auto <the two files> -rxX` printed `11 passed, 3 xfailed`; with `--runxfail`, T-383.7 printed `KnownFailure: E-129: the record's model is 'sonnet'; exit 0; stdout 'pass T-001.9 median 1 threshold 1'`, where AC-383.1 expects `model` null. Root cause: `judge` (prd-toolkit/scripts/prdlint/judge.py:319) passes the `--model` value to the Verdict whichever grader ran; only `default_argv` (judge.py:307, :110-116) uses it. AC-383.1: "`model`: the `--model` value when the default grader graded the case; null when `--model` is not given, and null whenever a pack's `grader:` command graded the case, whatever `--model` says"; AC-376.2: "the record of a case a pack grader graded names no model (AC-383.1)".
Resolution: T-383.7 [integration], PRD 28.0.0, fixed in 6e5e2afde9420debd787fa96a85b5a23cc020279
Recurrence of: -

### E-130 The grader timeout is fixed at 600 seconds and cannot be set
Detected: 2026-12-05, confirmation of Q-75 (FR-378)
Classification: code bug
Confirmed: 2026-12-10, "confirm all three as code bugs"
Touches: FR-378
Explanation: I ran the judge tests twice. T-378.5 sets PRD_JUDGE_TIMEOUT to a short limit and gives the judge a grader that answers slowly. The judge ignored the setting: it waited for each answer (11.8 seconds in all, two calls) and stopped on two bad answers, never on the time limit. The PRD says the grader timeout comes from PRD_JUDGE_TIMEOUT, 600 seconds when it is unset or not a whole number of at least 1, and the timeout message names the seconds used; that is your answer to Q-75. The PRD is right and the code is wrong, so this is a code bug and not an invalid requirement.
Diagnosis: Run twice at 54b79d76, the integration harness on `tests/prd/test_judge_record.py tests/prd/test_judge_grader_fails.py`: `uv run --directory prd-toolkit pytest -q -n auto <the two files> -rxX` printed `11 passed, 3 xfailed`; with `--runxfail`, T-378.5 printed `KnownFailure: E-130: ran 11.8 s, CALLS holds 2 entries; exit 2`, stderr `prd_judge: cannot judge T-001.9: the grader gave two bad answers; the last: not JSON: ''`, where AC-378.4 expects `the grader did not answer in <seconds> s`. Root cause: the timeout is the constant `TIMEOUT = 600` (prd-toolkit/scripts/prdlint/judge.py:37), used by `_call` (judge.py:206, :212); nothing reads `PRD_JUDGE_TIMEOUT`. AC-378.5: "The judge command shall take the grader timeout, in seconds, from the setting `PRD_JUDGE_TIMEOUT`, and shall use 600 when the setting is unset, empty, or not a whole number of at least 1."
Resolution: T-378.5 [integration], PRD 28.0.0, fixed in 6e5e2afde9420debd787fa96a85b5a23cc020279
Recurrence of: -

### E-131 The help catalogue has no text for the prd_judge contract keys and the two judge settings the judge adoption added
Detected: 2026-12-05, failing tests T-341.4, T-315.1, T-315.2, T-342.2 (site-docs suite after the judge adoption)
Classification: code bug
Confirmed: 2026-12-05, "Confirm, code bug"
Touches: FR-341, FR-315, FR-342
Evidence: After the judge adoption (20.1.0), the site-docs integration tests run on 79df7388:
  uv run --directory prd-toolkit pytest -q -n auto tests/prd/test_site_docs_coverage.py tests/prd/test_site_docs_check.py tests/prd/test_site_docs_stale.py
  4 failed, 4 passed:
  FAILED test_site_docs_stale.py::test_check_names_stale_pages[D0-DW]
  FAILED test_site_docs_check.py::test_check_names_missing_and_differing_pages[D0-DW]
  FAILED test_site_docs_coverage.py::test_repository_sources_give_no_coverage_finding[D0]
  FAILED test_site_docs_check.py::test_check_after_write_is_clean[D0-DW]
  site_docs --check coverage lines:
  contract key prd_judge.invocation: covered by no entry
  contract key prd_judge.arguments: covered by no entry
  contract key prd_judge.environment: covered by no entry
  contract key prd_judge.default_grader: covered by no entry
  contract key prd_judge.pack_grader: covered by no entry
  contract key prd_judge.answer: covered by no entry
  contract key prd_judge.output: covered by no entry
  contract key prd_judge.record: covered by no entry
  contract key prd_judge.exit_codes: covered by no entry
  setting PRD_JUDGE_CLAUDE: no text
  setting PRD_JUDGE_TIMEOUT: no text
Explanation: I ran the integration tests of the docs-site generator. Four failed, each on the generator's coverage check, which printed 11 lines: nine for the judge command's CLI contract sections (invocation, arguments, environment, the two graders, answer, output, record and exit codes) covered by no catalogue entry, and two for the settings PRD_JUDGE_CLAUDE and PRD_JUDGE_TIMEOUT having no text. The PRD says the repository's own sources give no coverage finding, and that the toolkit's own tests fail when a contract key or a setting is added without its text. The tests do exactly that. The contract and the settings are right too: you confirmed them in the judge adoption. What is wrong is the help catalogue, which has not caught up with them. That makes it a code bug, fixed by writing the catalogue's text, and not an invalid requirement: the rule that every contract key and setting has its text is the one you want, and nothing in the PRD's behaviour changes.
Diagnosis: reproduced: `uv run --directory prd-toolkit pytest -q -n auto tests/prd/test_site_docs_coverage.py tests/prd/test_site_docs_check.py tests/prd/test_site_docs_stale.py` printed `4 failed, 4 passed` on e43b2ae, failing T-341.4, T-315.1, T-315.2 and T-342.2. AC-341.4 says "The repository's own sources shall give no finding of this block, so that `--check`, run against a site whose pages the script has just written, prints no `coverage:` line and the toolkit's own tests fail when a `cli.yaml` key, a rule or a setting is added without its text". T-341.4 expects no `coverage:` line; `site_docs.py --site <tmp>/site --check` exited 1 and printed `coverage: prd_judge.invocation: covered by no entry` and the same for `prd_judge.arguments`, `environment`, `default_grader`, `pack_grader`, `answer`, `output`, `record` and `exit_codes` (AC-341.2), then `coverage: setting PRD_JUDGE_CLAUDE: no text` and `coverage: setting PRD_JUDGE_TIMEOUT: no text` (AC-341.3). T-315.1, T-315.2 and T-342.2 fail on the same lines appended to the output they expect. Root cause: commit 5298797c (the judge extraction and confirmation) added the `prd_judge` key to `contracts/cli.yaml` and the settings `PRD_JUDGE_CLAUDE` and `PRD_JUDGE_TIMEOUT` to `contracts/config.yaml`, as the owner confirmed them. The help catalogue (area help, `prd-toolkit/references/help/**`) was not extended: its `judge` entry in `commands.yaml` has `covers: []`, and its settings hold no text for the two judge settings.
Resolution: T-341.4 [integration], PRD 20.1.1, fixed in ee682a2e3971eb5ed2c041f14ad49ebd1134ed1c
Recurrence of: -

### E-132 prd error replay cannot prove an entry renumbered after its fix: it picks the fix commit, whose test is still marked, as the proof
Detected: 2026-12-06, prd error replay docs/prd/prd-toolkit E-131, after the merge of main
Classification: invalid requirement
Confirmed: 2026-12-11, "yes, record E-132 and start E-182"
Touches: FR-076
Evidence: Entry E-124 was renumbered E-131 when the branch merged main (main had taken E-124). Its loop's commits cite Refs: E-124 and its test tagged T-341.4 known-failing E-124.
    .prd-toolkit/prd error replay docs/prd/prd-toolkit E-131
    E-131: T-341.4 passes on ee682a2e3971eb5ed2c041f14ad49ebd1134ed1c^; ee682a2e3971eb5ed2c041f14ad49ebd1134ed1c did not turn it green
    E-131: T-341.4 fails on ee682a2e3971eb5ed2c041f14ad49ebd1134ed1c: prd-toolkit/tests/prd/test_site_docs_coverage.py
    prd-error-exit=1
  The fix commit's tree still marks the test:
    git show ee682a2e:prd-toolkit/tests/prd/test_site_docs_coverage.py
    170:@pytest.mark.xfail(strict=True, raises=KnownFailure)
    173:    """@prd T-341.4 known-failing E-124"""
  The un-marking commit 3c3c2635 and the case corrections cite E-124, not E-131. Before the merge, the replay as E-124 held.
Explanation: I replayed the help-catalogue fix that was recorded as E-124 and renumbered E-131 when its branch merged main. The replay said the fix is not proven: the test fails on the fix commit. That is because the replay picks as proof the first commit whose test is no longer marked as failing for this entry, and it looks for the mark under the entry's current number, E-131. The test was marked under its old number, E-124, so the fix commit itself, still marked, counts as unmarked and becomes the proof, and a test still expected to fail there fails. The code does exactly what the PRD's definition says, so this is not a code bug. The definition is what is wrong for an entry renumbered after its fix, as E-099 and E-112 were for other cases, which makes it an invalid requirement rather than a spec gap. Do you want the replay to recognise an entry's earlier number (the one its commits and test marks used), so a renumbered entry can still be proven? Or do you accept that a renumbered entry cannot be replayed? The first makes it an invalid requirement, fixed in the PRD and then the code; the second makes it not a defect.
Diagnosis: Reproduced at 3b036e32: `.prd-toolkit/prd error replay docs/prd/prd-toolkit E-131` printed `E-131: T-341.4 passes on ee682a2e3971eb5ed2c041f14ad49ebd1134ed1c^; ee682a2e3971eb5ed2c041f14ad49ebd1134ed1c did not turn it green` and `E-131: T-341.4 fails on ee682a2e3971eb5ed2c041f14ad49ebd1134ed1c: prd-toolkit/tests/prd/test_site_docs_coverage.py`, exit 1, where AC-076.2 expects `E-131: T-341.4 fails on <sha>^ and passes on <sha>`. Root cause: the area's definition, which `_proof_commit` (prd-toolkit/scripts/prdlint/errorreplay.py:311-343) follows: "A commit is **un-marked** when its tree holds a file under a test root that cites the T-id and no file under a test root with a line that tags the T-id known-failing on the entry's E-id." The entry's E-id is now E-131; the fix commit ee682a2e tags `@prd T-341.4 known-failing E-124`, so it counts as un-marked, becomes the proof commit, and its strict expected failure fails on both trees. The case-correction rule reads `Refs:` for the current E-id too, and the commits cite E-124. prd error check already detects a renumbering (`errors.md: <E-id>: renumbered to <E-id2>`, FR-349). Related: E-099 and E-112, other proof-commit choices resolved as invalid requirement.
Resolution: T-076.17 [integration], PRD 31.0.0, fixed in fd563d0e
Recurrence of: -

### E-133 The drift command tells a schema Drift row that schema drift arrives in prd-toolkit 0.6
Detected: 2026-12-05, adoption extract of deploy (prd-toolkit/scripts/prdlint/drift.py:61 @51d1cd73)
Classification: code bug
Confirmed: 2026-12-05, "Confirm the class (form)"
Touches: FR-431
Explanation: I ran the drift command on a scratch repository whose runbook holds one Drift row with the check schema. It stopped with a tool error saying schema drift arrives in prd-toolkit 0.6, a release the toolkit passed long ago. The confirmed PRD line says a schema row gets the same reason as any other check the command cannot run, checks are version and config, and names no release. The PRD is right and the code is wrong, so this is a code bug, not an invalid requirement: you settled this wording for lint under E-053, and the drift command kept the old one.
Diagnosis: reproduced: on the deploy cases' DP0 state plus one Drift row whose Check is `schema` (step DY4), `python prd_drift.py docs/prd/orders --env staging` exited 2 and printed on stderr `operations.md:32: drift staging schema: not supported (schema drift arrives in prd-toolkit 0.6)`; AC-431.1 expects `operations.md:32: drift staging schema: not supported (checks are version and config)`, for "a Check other than `version` and `config`, `schema` included, naming no release". Root cause: prd-toolkit/scripts/prdlint/drift.py:61 picks the reason `schema drift arrives in prd-toolkit 0.6` when the Check is `schema`. Lint dropped the same wording under E-053 (AC-143.1).
Resolution: T-431.4 [integration], PRD 30.0.0, fixed in 00840c194a52586e8e57a48f8fc6b829cae217db
Recurrence of: -

### E-134 A prints check's failure message quotes the text with Python repr
Detected: 2026-12-05, adoption extract of deploy (prd-toolkit/scripts/prdlint/deploy.py:243 @51d1cd73)
Classification: code bug
Confirmed: 2026-12-05, "Confirm the class (form)"
Touches: FR-402
Explanation: I ran a staging deploy on a scratch repository whose first step checks that its output prints the text it's done, which the check's output does not hold. The step failed, as it should, but the failure line in the run log read no stdout line equals "it's done", the text between double quotes. The corrected PRD line says the text is written as it is between single quotes, whatever it holds, as the line for a pattern already does. The PRD is right and the code is wrong, so this is a code bug, not an invalid requirement: only the quoting of the message differs, and the step still fails when it should.
Diagnosis: reproduced: on the deploy cases' DP0 state with line 14 of operations.md set to a Check that prints `it's done` (step DF5), `python prd_deploy.py run docs/prd/orders --until staging` exited 4 with `step 1 agent staging: fail`, and the step 1 record of the run log held check.stderr `no stdout line equals "it's done"`; AC-402.4 expects `no stdout line equals 'it's done'`, "`<text>` written as it is between the single quotes, whatever it holds, as AC-402.5 writes its pattern". Root cause: prd-toolkit/scripts/prdlint/deploy.py:243 writes the text with `{step.prints!r}`, Python repr, which switches to double quotes for a text holding a single quote and doubles a backslash; line 245 writes the matches pattern between single quotes as it is.
Resolution: T-402.6 [integration], PRD 30.0.0, fixed in 00840c194a52586e8e57a48f8fc6b829cae217db
Recurrence of: -

### E-135 Pre-flight drops a links check's unreachable line without reporting it
Detected: 2026-12-05, adoption extract of deploy (prd-toolkit/scripts/prdlint/deploy.py:86 @51d1cd73)
Classification: code bug
Confirmed: 2026-12-05, "Confirm the class (form)"
Touches: FR-399
Explanation: I set up a scratch repository whose PRD has one consumer, a dashboard repository that has no main branch, so the links check cannot read it. Run on its own, the links check printed consumer dash: unreachable, with the reason, and exited 3. A full deploy run then started, passed the staging steps and stopped at the human step, and nothing it printed said that the dashboard went unchecked. The corrected PRD line says the run does not refuse, and prints each unreachable line before its run: line, so you see which side went unchecked. The PRD is right and the code is wrong, so this is a code bug, not a spec gap: the PRD states the line, and the code's own comment says the run's report prints it, but nothing does.
Diagnosis: reproduced: on the deploy cases' DP0 state with a consumer repository `dash` that keeps git's default branch name (step DL4) and links.md naming it (step DL2), `python prd_links.py check docs/prd/orders` exited 3 and printed `consumer dash: unreachable (`dash` has no ref main; pass --ref <branch>)`; then `python prd_deploy.py run docs/prd/orders` exited 3 and printed `run: 20261205T205018Z-all`, `step 1 agent staging: pass`, `step 2 agent staging: pass`, `step 3 human production: human` and `prd-deploy: human step=3 run=20261205T205018Z-all`, with stderr empty; AC-399.3 expects no refusal and, first, the line `consumer dash: unreachable (...)` before the `run: ` line. Root cause: prd-toolkit/scripts/prdlint/deploy.py:86 acts only on a check exit of 1; its comment says the run's report prints the exit-3 line, and no code prints it.
Resolution: T-399.4 [integration], PRD 30.0.0, fixed in 00840c194a52586e8e57a48f8fc6b829cae217db
Recurrence of: -

### E-136 The drift command says contracts/config.yaml does not exist when it exists but is not a mapping
Detected: 2026-12-05, adoption extract of deploy (prd-toolkit/scripts/prdlint/drift.py:64 @51d1cd73)
Classification: code bug
Confirmed: 2026-12-05, "Confirm the class (form)"
Touches: FR-431
Explanation: I ran the drift command on a scratch repository whose settings file exists but holds a list, not a mapping of settings. For the config row it said the settings file does not exist, which is false: the file is there. The corrected PRD line says a settings file that is empty, not YAML or not a mapping gets the tool error is not a mapping, and does not exist stays for a missing file. The PRD is right and the code is wrong, so this is a code bug, not an invalid requirement: the command still stops on the row as it should, and only its reason is wrong.
Diagnosis: reproduced: on the deploy cases' DP0 state with texts.drift_bad appended to operations.md (step DY2) and contracts/config.yaml holding the one line `- a` (step DY5), `python prd_drift.py docs/prd/orders --env staging` exited 2 and printed for the config row on stderr `operations.md:37: drift staging config: contracts/config.yaml does not exist`; AC-431.1 expects `operations.md:37: drift staging config: contracts/config.yaml is not a mapping`, for "a `config` row whose file is empty, not YAML or not a mapping". Root cause: prd-toolkit/scripts/prdlint/drift.py:64 tests only that the loaded value is a dict, and the loader gives None for an empty or unreadable file and a list for this one, so line 65 says the file does not exist.
Resolution: T-431.5 [integration], PRD 30.0.0, fixed in 00840c194a52586e8e57a48f8fc6b829cae217db
Recurrence of: -

### E-137 A run's errors.md entry counts when its Detected line holds a longer run id
Detected: 2026-12-05, adoption extract of deploy (prd-toolkit/scripts/prdlint/deploy.py:840 @51d1cd73)
Classification: code bug
Confirmed: 2026-12-05, "Confirm the class (form)"
Touches: FR-412, FR-425
Explanation: I ran two deploys on scratch repositories and, for each, added an errors.md entry that names a different run: the run's own id with -2 after it, the id a second run started in the same second gets. First, with a run stopped at its human step, resume let that entry through and went on to the next step, where it should have refused because the tree has changes. Second, with a run that failed, the close check took that entry as the failed run's own and reported nothing. The corrected PRD line says an entry names the run only when it holds the run id whole, so an id with -2 after it names another run. The PRD is right and the code is wrong, so this is a code bug, not an invalid requirement: the step number beside the id is already matched whole, and only the id is not.
Diagnosis: reproduced, two runs: (1) on DP0 after DHS (run `20261205T205029Z-all` stopped at step 3 and confirmed), with an uncommitted errors.md entry whose Detected line is `Detected: 2026-12-05, deploy run 20261205T205029Z-all-2, failed step 3` (step DE2), `python prd_deploy.py resume docs/prd/orders --run 20261205T205029Z-all` exited 3 and printed `resume: 20261205T205029Z-all`, `step 4 human production: human`; AC-412.1 with AC-412.3 expects exit 1 with `refused: the tracked tree has changes`. (2) on DP0 after DF1 and DFR (run `20261205T205035Z-all` failed at step 1), with the close commit adding an entry whose Detected line names `20261205T205035Z-all-2` and step 1, `python prd_deploy.py check docs/prd/orders --run 20261205T205035Z-all --diff <head>..HEAD` exited 0 and printed nothing; AC-425.4 with AC-412.3 expects exit 1 with `docs/prd/orders/errors.md:3: the entry must be open, unclassified, and name run 20261205T205035Z-all and failed step 1 in Detected:`. Root cause: prd-toolkit/scripts/prdlint/deploy.py:840 tests `run_id in detected`, a substring match, where the step beside it is matched with word boundaries.
Resolution: T-412.3 [integration], PRD 30.0.0, fixed in 00840c194a52586e8e57a48f8fc6b829cae217db
Recurrence of: -

### E-138 The site-docs coverage check fails on the prd_deploy and prd_drift contract keys the deploy adoption added to cli.yaml, which the help catalogue gives no text for
Detected: 2026-12-05, failing tests T-341.4, T-315.1, T-315.2 and T-342.2 (scripts/ci-local.sh)
Classification: code bug
Confirmed: 2026-12-06, "yes, it's a code bug, go ahead"
Touches: FR-341, FR-315, FR-342
Evidence: scripts/ci-local.sh at ed79a5d: test-integration fail; prd-lint, prd-trace, standards-1, standards-2, test-unit pass
  FAILED tests/prd/test_site_docs_check.py::test_check_names_missing_and_differing_pages[D0-DW]
  FAILED tests/prd/test_site_docs_check.py::test_check_after_write_is_clean[D0-DW]
  FAILED tests/prd/test_site_docs_stale.py::test_check_names_stale_pages[D0-DW]
  FAILED tests/prd/test_site_docs_coverage.py::test_repository_sources_give_no_coverage_finding[D0]
  4 failed, 1777 passed, 16 xfailed in 964.30s (0:16:04)
  site_docs.py --site <tmp>/site --check exit=1, stdout:
  coverage: prd_deploy.invocation: covered by no entry
  coverage: prd_deploy.arguments: covered by no entry
  coverage: prd_deploy.output: covered by no entry
  coverage: prd_deploy.log: covered by no entry
  coverage: prd_deploy.command_environment: covered by no entry
  coverage: prd_deploy.errors_stderr: covered by no entry
  coverage: prd_deploy.exit_codes: covered by no entry
  coverage: prd_drift.invocation: covered by no entry
  coverage: prd_drift.arguments: covered by no entry
  coverage: prd_drift.command_environment: covered by no entry
  coverage: prd_drift.output: covered by no entry
  coverage: prd_drift.errors_stderr: covered by no entry
  coverage: prd_drift.exit_codes: covered by no entry
Explanation: The local CI run of this branch, and then the docs-site generator's integration tests run on their own, failed four tests. Each failure is the generator's coverage check printing lines like `coverage: prd_deploy.invocation: covered by no entry`: 13 lines, one for each item of the deploy and drift commands' CLI contract that the deploy adoption added, which no help-catalogue entry covers. The PRD says the repository's own sources give no coverage finding, and that the toolkit's own tests fail when a contract key is added without its text. The tests do exactly what the PRD says, and the contract items are right: you approved them with the adoption. What is wrong is the help catalogue, which has not caught up with them. That makes it a code bug, fixed by writing the catalogue's text, as E-126 was for the error command, and not an invalid requirement: the rule that every contract key has its text stands.
Diagnosis: reproduced at 587731a: `uv run --directory prd-toolkit pytest -q -n auto tests/prd/test_site_docs_coverage.py tests/prd/test_site_docs_check.py tests/prd/test_site_docs_stale.py` printed `4 failed, 4 passed`, failing T-341.4, T-315.1, T-315.2 and T-342.2. AC-341.4 says "The repository's own sources shall give no finding of this block, so that `--check`, run against a site whose pages the script has just written, prints no `coverage:` line and the toolkit's own tests fail when a `cli.yaml` key, a rule or a setting is added without its text". T-341.4 expects no `coverage:` line; `site_docs.py --site <tmp>/site --check` exited 1 printing 13, `coverage: prd_deploy.invocation: covered by no entry` through `coverage: prd_drift.exit_codes: covered by no entry`. Root cause: the deploy adoption added the contract items `prd_deploy` and `prd_drift` to docs/prd/prd-toolkit/contracts/cli.yaml (the keys invocation, arguments, output, log, command_environment, errors_stderr and exit_codes, and for prd_drift invocation, arguments, command_environment, output, errors_stderr and exit_codes), and the `deploy` and `drift` entries of prd-toolkit/references/help/commands.yaml (lines 604 and 617) carry no `covers:` naming them nor text for their sub-keys, so the coverage check of AC-341.1 finds no entry for any of them. The same cause as resolved E-126 (the prd_error items of the errors adoption), for another contract item.
Resolution: T-341.4 [integration], PRD 20.2.1, fixed in 10dd6db8
Recurrence of: E-126

### E-139 prd error replay appends a file path to a One test command that takes a test selector, and counts a run of no tests as a pass
Detected: 2026-12-06, user report (/prd-toolkit:prd-error), issue #118
Classification: invalid requirement
Confirmed: 2026-12-06, "Confirm the class (form)"
Touches: FR-075, FR-076
URL: https://github.com/PRDAnvil/prd-toolkit/issues/118
Evidence: Issue PRDAnvil/prd-toolkit#118, from an XCTest project (Incise, vendored 0.8.30):
    prd error replay docs/prd/incise E-001
    E-001: T-005.6 passes on 94965a2…^; 94965a2… did not turn it green
    prd-error-exit=1
  The fix is real: un-marked, T-005.6 crashes the test host before the fix and passes after it.
  The replay ran the level's One test command with the cited file's path appended:
    scripts/test.sh integration InciseIntegrationTests/DataConvertTests.swift
  The harness reads its second argument as an XCTest selector (<Class>[/<test>]), so a path selects nothing:
    Executed 0 tests, with 0 failures (0 unexpected) in 0.000 (0.000) seconds
    ** TEST SUCCEEDED **
  Exit 0 on both <sha>^ and <sha> reads as passes before, did not turn green.
  Every build-gate entry of that project (E-001 to E-006, E-008 to E-010) is refused the same way.
  Related: #116 (the tester guard reads the same selector as a path).
Explanation: What was run: in Incise, an XCTest app on toolkit 0.8.30, the replay of a fix that is real (E-008: its test fails before the fix and passes after it), then the command the replay runs, by hand, once with the test file's path and once with the test class's name. What it printed: the replay refused the fix, saying the test passes before it. With the file path, the project's test script ran 0 tests and reported success; with the class name it ran all 83. What the PRD says: the replay runs the level's One test command with the cited file's path appended, and a run that exits 0 passes. The code does exactly that, so this is not a code bug; the requirement is wrong for any runner that names a test by its class or its name rather than by its file (XCTest, and the filter flags of several other runners): the replay can then never prove a fix, and nine fixed Incise entries stay open. Do you want the One test cell to say how one test is named, the way a standards row already says how its command takes files (a second backticked span such as `test: name`, meaning the file name without its extension, with `path` the default so every existing PRD runs as today)? Or do you want the replay to keep appending the path, and each project to make its One test command accept one? The first makes it an invalid requirement fixed in the PRD and the replay; the second makes it not a defect for the toolkit.
Diagnosis: Root cause: AC-076.1 makes one run per cited file "with the file's path from the repository root as its one argument", and the area's definition of a run says "A run that exits 0 **passes**"; `_runs` in prdlint/errorreplay.py does both (`_execute(command + [arg], ...)`, line 436, `arg` from `_cited_files`). A One test command whose argument is a test selector selects nothing from a path and exits 0, so AC-076.3 prints `passes on <sha>^` for a real fix. Runs, in Incise (vendored 0.8.30) on 2026-12-05/06: `prd error replay docs/prd/incise E-008` printed `E-008: T-007.5 passes on c16b673...^; c16b673... did not turn it green` (exit 1), though the suite and the full run passed T-007.5 after the fix and it failed as known-failing before it; `scripts/test.sh integration InciseIntegrationTests/DataConvertTests.swift` printed `Executed 0 tests, with 0 failures` and `** TEST SUCCEEDED **` (exit 0); `scripts/test.sh integration DataConvertTests` printed `Executed 83 tests, with 0 failures` (exit 0). The One test command is read from the working tree's testing.md (`one_test_command(prd, level)`, errorreplay.py:528), so a cell that names its argument form also replays the old fixes. Precedent: E-074 (FR-264) gave a standards row a files mode in a second backticked span of its cell. Related: #116, the tester guard reads the same selector as a path.
Resolution: T-353.1 [integration], PRD 20.2.0, fixed in 9e7a1a5e
Recurrence of: -

### E-140 A --fixes build cannot clear a non-unit regression case: the suite reports its un-marked test as fail: unexpected pass while the case keeps known-failing:, and the build removes that line only after a pass
Detected: 2026-12-06, build error-replay FR-076,FR-353 --fixes E-139
Classification: code bug
Confirmed: 2026-12-06, "Confirm the class (form)"
Evidence: build error-replay FR-076,FR-353 --fixes E-139 (prd-toolkit 0.8.30 skills), 2026-12-06:
  write round with Un-mark: T-353.1 (known-failing E-139): the tester wrote T-353.1 unmarked (commit 41408c98).
  running-a-build.md step 5 removes a regression case's known-failing: line only once its suite RESULTS line is pass.
  suite round 1 RESULTS: T-353.1: fail: unexpected pass: the run exited 0 with stdout `E-001: T-006.1 fails on <fix>^ and passes on <fix>`, so the E-139 symptom ... did not show. The test has no strict marker, so the harness reported PASSED.
  testing-from-prds SKILL.md gives `fail: unexpected pass` only for a strict marker; the suite still judged the unmarked test by the case's known-failing: line.
  suite round 2 (Misread: with the ac/expect quote): the tester re-added xfail(strict=True) and the tag `@prd T-353.1 known-failing E-139`, then reported T-353.1: fail: unexpected pass (XPASS(strict)).
  so the case keeps known-failing: until a pass, and the suite never reports pass while the case keeps it: the third round would stop the build.
  the owner chose to remove the case's known-failing: and symptom: lines (4a3c507d) on the round-1 evidence; a Rewrite: round then reported T-353.1: pass.
Explanation: What was run: the fix build for E-139 (then E-128), whose regression test T-353.1 sits at the integration level. Its write round un-marked the test, as a fix build does, and the builder fixed the code. What it printed: the tester's suite round ran the un-marked test, the harness said it passed, and the tester still reported it as "fail: unexpected pass", because the test case still said the test is expected to fail while E-128 is open. A second round, given the case's own words to match, put the expected-failure mark back and reported the same. What the toolkit's own instructions say should happen: the build removes a regression case's expected-to-fail line once the tester reports that test as a pass, and the tester's instructions give "unexpected pass" only for a test that still carries a strict expected-failure mark. This test carried none, so by those instructions it was a pass. The tester's instructions never say how to report a regression test that was un-marked for the fix while its case still says expected-to-fail, and the suite round is not told the test was un-marked. Most testers read that as a pass (the build cleared 67 such lines before, across this repository and Incise); this one did not, and nothing in the build could move it. Why code bug: these instructions belong to no adopted area of the PRD, so they are judged against their own text, and here the build and tester instructions do not deliver what the build's own text promises (the line comes off once the test passes). It is not a spec gap or an invalid requirement, because no PRD requirement covers these skills; and it is a real defect, not a one-off, since the outcome depends on how a tester reads unclear wording. The fix would make the wording explicit: the suite round of a fix build names the un-marked tests, and the tester reports an un-marked test by what the harness printed (a pass is a pass).
Diagnosis: Reproduced by the stopped build itself (build error-replay FR-076,FR-353 --fixes E-128, prd-toolkit 0.8.30 skills, 2026-12-06), from its round records: suite round 1 RESULTS `T-353.1: fail: unexpected pass: the run exited 0 ... The case carries known-failing: E-128, and E-128 is open (Resolution: -). The test has no strict marker, so the harness reported PASSED.`; expected by running-a-build.md step 5: `T-353.1: pass`. Round 2 (a Misread: line quoting the case) re-added `xfail(strict=True)` and the tag and printed `T-353.1: fail: unexpected pass (XPASS(strict))`. Root cause, in code no adopted area covers (agents, building-from-prds and testing-from-prds are all `not started` in adoption.md): running-a-build.md step 5 says `remove the known-failing: E-nnn line of each build-gate or unit regression T-id that is pass (a build-gate T-id on the suite RESULTS ...)`, but the suite dispatch carries no `Un-mark:` line (only the write round does), and testing-from-prds SKILL.md (A known-failing case) says only `In a suite, an expected failure still reports <T-id>: known-failing E-nnn, never pass; a strict marker that reports an unexpected pass is fail: unexpected pass` and (RESULTS) `known-failing is only for a test case that carries known-failing: E-nnn and fails as that entry describes`; agents/prd-tester.md says the same. Neither says what a suite reports for an un-marked regression test whose case still carries known-failing:, so the tester may judge the test by its case. The outcome depends on that reading: git log shows 59 `no longer known-failing` removals in prd-toolkit and 8 in Incise after a pass, against this one stall; while the case keeps the line, no round can report pass, and step 5 never removes it.
Resolution: fixed in 7d973cced3a5780174a634a83d1369325f1cad72, red run prd-toolkit/tests/test_unmark_suite_reports.py [unit]
Recurrence of: -

### E-141 The links-format rule checks a Consumers row's name neither as a slug nor for repeats
Detected: 2026-12-06, adoption extract of links (prd-toolkit/scripts/prdlint/rules/links.py:66 @24731a57)
Classification: code bug
Confirmed: 2026-12-10, "Confirm the class (form)"
Touches: FR-460
Explanation: I ran the links tests twice. T-460.8 lints a links.md whose Consumers table has a row whose name is not a PRD slug and a row that repeats an earlier name. Lint reported neither. The PRD says lint reports both on a Consumers row, as it already does on an Upstreams row. The PRD is right and the code is wrong, so this is a code bug and not an invalid requirement.
Diagnosis: Run twice at 343c07b0, the integration harness on `tests/prd/test_links_git.py tests/prd/test_links_changeset_edit.py tests/prd/test_links_lint.py`: `uv run --directory prd-toolkit pytest -q -n auto <the three files> -rxX` printed `62 passed, 4 xfailed`; with `--runxfail`, T-460.8 printed `KnownFailure: no stdout line contains consumer '`, where AC-460.3 expects `consumer '<name>' is not a PRD slug` and `consumer '<name>' appears twice`. Root cause: `links_format` (prd-toolkit/scripts/prdlint/rules/links.py:65-67) checks only the Location of each Consumers row; the slug and repeat checks run for Upstreams rows alone (links.py:50-54). AC-460.3: "Where the PRD has links.md, lint shall report at a Consumers row's line `consumer '<name>' is not a PRD slug`, `consumer '<name>' appears twice` (a name of an earlier Consumers row, not checked for a name that is not a slug) and the AC-434.2 location message without its cell, each when it applies."
Resolution: T-460.8 [integration], PRD 30.0.1, fixed in 152aabb8
Recurrence of: -

### E-142 The change-sets rule passes a done record whose row is live in another environment than its Target
Detected: 2026-12-06, adoption extract of links (prd-toolkit/scripts/prdlint/rules/links.py:213 @24731a57)
Classification: code bug
Confirmed: 2026-12-10, "Confirm the class (form)"
Touches: FR-463
Explanation: I ran the links tests twice. T-463.8 lints a change-set record marked done whose row is live in staging while its target is live in production. Lint reported nothing, because it treats every live-in state as the same step and so sees the row as having reached its target. The PRD says that with Status done, lint reports every row whose State is not exactly its Target. The PRD is right and the code is wrong, so this is a code bug and not an invalid requirement.
Diagnosis: Run twice at 343c07b0, the integration harness on `tests/prd/test_links_git.py tests/prd/test_links_changeset_edit.py tests/prd/test_links_lint.py`: `uv run --directory prd-toolkit pytest -q -n auto <the three files> -rxX` printed `62 passed, 4 xfailed`; with `--runxfail`, T-463.8 printed `KnownFailure: no stdout line contains row orders is live in staging`. Root cause: with Status done, `change_sets` (prd-toolkit/scripts/prdlint/rules/links.py:213) reports a row only when `_rank(r.state) < _rank(r.target)`, and `_rank` (links.py:169-170) gives every `live in <env>` the same rank. AC-463.4: "While a record's Status is `done`, lint shall report `<CS-id>: Status done, but row <prd> is <state>, not its target <target>` at each row whose State and Target are both in the grammar and whose State is not exactly its Target."
Resolution: T-463.8 [integration], PRD 30.0.1, fixed in 152aabb8
Recurrence of: -

### E-143 The change-set module's docstring says each later command reads the record alone
Detected: 2026-12-06, adoption extract of links (prd-toolkit/scripts/prdlint/changeset.py:5 @24731a57)
Classification: not a defect
Confirmed: 2026-12-10, "Confirm the class (form)"
Touches: FR-454
Explanation: I ran the links tests twice. The tests of changeset set that need each member's list of environments passed both times: set refused a state whose upstream was only live in an earlier environment, and one that named an environment the member does not list. That is what the PRD says set does, so the command behaves correctly. The entry is about the comment at the top of that module, which says every command after new reads the record alone; it is out of date, since set also reads each member's environments. The PRD is right and the code does what it says, so this is not a defect rather than a code bug: no behaviour is wrong and no test can fail on it. The stale comment stays until a build changes that module.
Diagnosis: not a defect: run twice at 343c07b0, the integration harness on `tests/prd/test_links_git.py tests/prd/test_links_changeset_edit.py tests/prd/test_links_lint.py` printed `62 passed, 4 xfailed`, then with `--runxfail` `4 failed, 62 passed`, the four being T-433.5, T-452.3, T-460.8 and T-463.8; T-454.7 (`test_state_waits_for_later_environment`) and T-454.9 (`test_state_unknown_environment`), which pass only if `set` reads the member's operations.md Environments, passed both times. AC-454.5: "and `live in <e1>` for `live in <e2>` with `<e2>` at or after `<e1>` in the upstream's operations.md Environments"; AC-454.7: "If a `live in` comparison needs an environment the member's operations.md Environments lacks, the links command shall refuse with `<prd>'s operations.md Environments has no <env>`." The module docstring (prd-toolkit/scripts/prdlint/changeset.py:5) says each later command reads the record alone; that comment is stale, and no AC states it.
Resolution: not a defect: changeset set reads each member's operations.md Environments, as AC-454.5 and AC-454.7 say ("in the upstream's operations.md Environments"; "the member's operations.md Environments lacks"), and T-454.7 and T-454.9 pass at 343c07b0; only the module docstring at changeset.py:5 is stale, and no AC states it
Recurrence of: -

### E-144 The site-docs coverage check fails on the prd_links and prd_lint.links_findings contract keys and the three links settings the links extraction added, which the help catalogue gives no text for
Detected: 2026-12-06, failing tests T-341.4, T-315.1, T-315.2 and T-342.2 (tests/prd/test_site_docs_*.py)
Classification: code bug
Confirmed: 2026-12-06, "Confirm the class (form)"
Touches: FR-341, FR-315, FR-342
Evidence: uv run --directory prd-toolkit pytest -q -n auto tests/prd/test_site_docs_coverage.py tests/prd/test_site_docs_check.py tests/prd/test_site_docs_stale.py, at b7b77fe5 (links area extracted):
    FAILED tests/prd/test_site_docs_stale.py::test_check_names_stale_pages[D0-DW]
    FAILED tests/prd/test_site_docs_check.py::test_check_names_missing_and_differing_pages[D0-DW]
    FAILED tests/prd/test_site_docs_coverage.py::test_repository_sources_give_no_coverage_finding[D0]
    FAILED tests/prd/test_site_docs_check.py::test_check_after_write_is_clean[D0-DW]
    4 failed, 4 passed in 25.35s
  site_docs.py --site <tmp>/site --check exit=1, stdout:
    coverage: prd_lint.links_findings: covered by no entry
    coverage: prd_links.invocation: covered by no entry
    coverage: prd_links.arguments: covered by no entry
    coverage: prd_links.output: covered by no entry
    coverage: prd_links.record: covered by no entry
    coverage: prd_links.cache: covered by no entry
    coverage: prd_links.git_environment: covered by no entry
    coverage: prd_links.exit_codes: covered by no entry
    coverage: setting PRD_LINKS_TIMEOUT: no text
    coverage: setting PRD_LINKS_TODAY: no text
    coverage: setting XDG_CACHE_HOME: no text
Explanation: I ran the toolkit's site-docs checks after writing the links area into the PRD. Four of them failed: the docs-site check printed eleven coverage lines, one for each new links command contract item and each new links setting, saying no help text covers it. The PRD says the repository's own sources give no such finding, so that adding a command item or a setting without its help text is caught. That is what happened: the PRD is right and the help catalogue is missing the text, so this is a code bug (the catalogue is code of the help area), not an invalid requirement, which would mean the rule itself is wrong. It is the same gap E-138 had for the deploy commands, now for links.
Diagnosis: reproduced at b7b77fe5: `uv run --directory prd-toolkit pytest -q -n auto tests/prd/test_site_docs_coverage.py tests/prd/test_site_docs_check.py tests/prd/test_site_docs_stale.py` printed `4 failed, 4 passed`; `site_docs.py --site <tmp>/site --check` exited 1 with `coverage: prd_lint.links_findings: covered by no entry`, seven `coverage: prd_links.<key>: covered by no entry` lines (invocation, arguments, output, record, cache, git_environment, exit_codes) and `coverage: setting <NAME>: no text` for PRD_LINKS_TIMEOUT, PRD_LINKS_TODAY and XDG_CACHE_HOME. AC-341.4: `The repository's own sources shall give no finding of this block, so that --check, run against a site whose pages the script has just written, prints no coverage: line and the toolkit's own tests fail when a cli.yaml key, a rule or a setting is added without its text.` Root cause: the links extraction (b7b77fe5) added the `prd_links` item and `prd_lint.links_findings` to contracts/cli.yaml and three settings to contracts/config.yaml; the help catalogue's `links` entry (prd-toolkit/references/help/commands.yaml) has `covers: []`, the `lint` entry does not cover `prd_lint.links_findings`, and its `settings` mapping holds none of the three names. The catalogue is the help area's (Boundary `prd-toolkit/references/help/**`).
Resolution: T-341.4 [integration], PRD 20.5.1, fixed in a241eddb
Recurrence of: E-138

### E-145 A PRD_LINKS_TIMEOUT of 0 or below is used as the git time limit, so every git call times out at once
Detected: 2026-12-06, failing test T-433.5 (adoption suite of links)
Classification: code bug
Confirmed: 2026-12-10, "Confirm the class (form)"
Touches: FR-433
Evidence: prd-tester suite of the links area at 2fa16049, T-433.5 (prd-toolkit/tests/prd/test_links_git.py):
    uv run --directory prd-toolkit pytest -q -n auto tests/prd -k test_links_ --tb=line -rfEX: 2 failed, 151 passed, 2 xfailed
    T-433.5: fail: with PRD_LINKS_TIMEOUT=0 stdout was
      upstream orders: unreachable (`file://<tmp>/up#docs/prd/orders` is unreachable: git clone timed out after 0 s)
    AC-433.3 expects ... git clone timed out after 60 s (a value that is not a number above 0 means 60)
Explanation: I ran the links tests twice. T-433.5 runs links check with PRD_LINKS_TIMEOUT set to 0 and then to -5, against a git that hangs on clone. Each run gave up at once, reporting that git timed out after 0 s and after -5 s. The PRD says a value that is not a number above 0 means a limit of 60 seconds, your answer to Q-76 on 2026-12-06. The PRD is right and the code is wrong, so this is a code bug and not an invalid requirement.
Diagnosis: Run twice at 343c07b0, the integration harness on `tests/prd/test_links_git.py tests/prd/test_links_changeset_edit.py tests/prd/test_links_lint.py`: `uv run --directory prd-toolkit pytest -q -n auto <the three files> -rxX` printed `62 passed, 4 xfailed`; with `--runxfail`, T-433.5 printed `KnownFailure: PRD_LINKS_TIMEOUT=0: a stdout line contains timed out after 0 s; PRD_LINKS_TIMEOUT=-5: a stdout line contains timed out after -5 s`, where AC-433.3 expects `timed out after 60 s`. Root cause: `_timeout` (prd-toolkit/scripts/prdlint/links.py:56-60) returns `float(os.environ.get("PRD_LINKS_TIMEOUT") or 60)` for any number, 0 and negatives included; `_git` (links.py:76) passes it to `communicate` as the limit. AC-433.3: "Where `PRD_LINKS_TIMEOUT` is unset, empty, not a number or not a number above 0, the links command shall use a limit of 60 seconds."
Resolution: T-433.5 [integration], PRD 30.0.1, fixed in 152aabb8
Recurrence of: -

### E-146 With PRD_LINKS_TIMEOUT=0, links check sometimes does not end within 120 s when git clone hangs
Detected: 2026-12-06, failing test T-433.5 (adoption suite of links, round 4)
Classification: code bug
Confirmed: 2026-12-11, "yes, code bug is right"
Touches: FR-433
Evidence: prd-tester suite of the links area at 66d68ece plus the uncommitted links tests, T-433.5 (prd-toolkit/tests/prd/test_links_git.py):
    uv run --directory prd-toolkit pytest -q -n auto tests/prd -k test_links_ (first of three runs, none concurrent):
    FAILED tests/prd/test_links_git.py::test_timeout_zero_or_below[LU+LD+LS+LL+LG+_url_row]
    1 failed, 153 passed, 2 xfailed in 184.36s
    with PRD_LINKS_TIMEOUT=0 the run 'LINKS check DASH' did not end within 120 s (the git wrapper of step LG sleeps 300 s on clone)
    the next two runs of the same command: 153 passed, 3 xfailed (T-433.5 ended at once with timed out after 0 s, the E-145 symptom)
  AC-433.3 expects: with a value of 0 or below, a limit of 60 s, and the run ends after about 60 s with timed out after 60 s
Explanation: What was run: the T-433.5 test file once (it passed: the run ended at once, as E-145 says), then a small script in a scratch copy of the repository that makes the git call links check makes 400 times, 16 at a time, with the same stand-in git the test uses (it sleeps before a clone, here 20 seconds). What it printed: with a limit of 0 seconds, 4 to 15 calls in each batch of 400 ran the full 20 seconds, although the toolkit had sent its kill to the git call. With a limit of 0.001 seconds, which the PRD accepts as a real limit, 13 calls did the same. In some of them the stand-in git itself was still alive after the kill and finished its sleep. What the PRD says: when a git call runs longer than the limit, links check kills it and reports the location unreachable, so no call outlasts its limit by more than the kill takes. Why a code bug: the PRD is right and the code is wrong. The toolkit sends one kill and then waits, with no limit, for git to close its output. When git is killed right after it starts, as a very short limit makes happen, the kill sometimes does not end it on this Mac, and the wait lasts as long as git does: 300 seconds in the test, so the test gives up at 120. It is not an environment entry, because the PRD promises a bounded call on any machine, and it is not E-145: E-145 is the 0 that should mean 60, while this hang also happens with a limit above 0.
Diagnosis: AC-433.2: `If a git call runs longer than PRD_LINKS_TIMEOUT seconds, the links command shall kill the call's process group and take the location it was reading as unreachable`. Root cause: `_git` in prd-toolkit/scripts/prdlint/links.py:63 sends one `os.killpg(p.pid, signal.SIGKILL)` on the timeout (line 79), then calls `p.communicate()` with no timeout (line 82). When the limit expires within moments of the spawn, the SIGKILL sometimes does not end the process on macOS: the wrapper shell outlives it (it wrote its survived line after its sleep), and `p.communicate()` blocks until the git process ends on its own. Runs: (1) `uv run --directory prd-toolkit pytest -q -n auto tests/prd/test_links_git.py` printed `4 passed, 1 xfailed in 128.97s` (T-433.5 showed the E-145 symptom; no hang this time). (2) a probe in a scratch clone at 92301683 calling `links._git(tmp, "clone", "file:///nonexistent", ...)` 400 times over 16 processes, PATH led by the T-433.5 LG wrapper with `sleep 20` on clone, `PRD_LINKS_TIMEOUT=0`: expected each call to end at once with `git clone timed out after 0 s`; printed `calls=400 workers=16 over_5s=9 max=20.04s`, every call `git clone timed out after 0 s | killpg ok` (a first, threaded run: `over_5s=15`). (3) the same with the wrapper logging a line after its sleep: `over_5s=4`, and 2 survived lines: the shell outlived the group SIGKILL. (4) the same with `PRD_LINKS_TIMEOUT=0.001`, a limit AC-433.3 keeps: `over_5s=13 max=20.04s`, 2 survived lines. (5) a run with a 0.5 s pause after the kill printed `over_5s=0`, so the race depends on timing. GitHub CI (Linux) passed T-433.5 on the same code. Not seen with the 60 s default, where git has long started.
Resolution: T-433.7 [integration], PRD 30.0.2, fixed in 4b642604
Recurrence of: -

### E-147 A record's Status fault is refused as line 1, not the line it is on
Detected: 2026-12-06, adoption dry run of links (T-452.3)
Classification: code bug
Confirmed: 2026-12-10, "Confirm the class (form)"
Touches: FR-452
Evidence: prd-tester suite of the links area (round 4, at 1a9ae933 plus the uncommitted links tests):
    uv run --directory prd-toolkit pytest -q -n auto tests/prd -k test_links_: 153 passed, 3 xfailed
    T-452.3 passed as written: setup LU, LD, LS, LL, LC, then line 4 of REC becomes `Status: paused`;
    LINKS changeset log REC x printed on stderr, exit 1:
      refused: REC is not a record this script wrote: line 1: status 'paused' is outside the grammar
    T-463.3 passed: lint reports the same fault at the line it is on:
      changes/CS-001.md:4: change-sets: CS-001: status 'paused' is outside the grammar
  The owner's answer in the links dry run (2026-12-06): the refusal should name line 4, the line the fault is on.
Explanation: I ran the links tests twice. T-452.3 changes line 4 of a change-set record to a Status outside the grammar, then runs a changeset command on it. The command refused the record, as it should, but said the fault is on line 1. The PRD says the refusal names the line the fault is on, line 4 here, your answer in the links dry run on 2026-12-06. The PRD is right and the code is wrong, so this is a code bug and not an invalid requirement.
Diagnosis: Run twice at 343c07b0, the integration harness on `tests/prd/test_links_git.py tests/prd/test_links_changeset_edit.py tests/prd/test_links_lint.py`: `uv run --directory prd-toolkit pytest -q -n auto <the three files> -rxX` printed `62 passed, 4 xfailed`; with `--runxfail`, T-452.3 printed `KnownFailure: E-147: a stderr line contains "this script wrote: line 1: status 'paused'"`, the line `refused: <tmp>/down/docs/prd/dash/changes/CS-001.md is not a record this script wrote: line 1: status 'paused' is outside the grammar`, where the fault is on line 4. Root cause: `load` (prd-toolkit/scripts/prdlint/changeset.py:261-265) appends its Started, Status and status-grammar faults at line 1, not at the Status line; the lint rule finds that line (rules/links.py:205). AC-452.3: "the links command shall refuse with `<record> is not a record this script wrote: line <n>: <the first fault>`, `<n>` being the line the fault is on, and leave it unchanged." FR-452 is `live (since 20.5.0)`; the AC was reworded at 1eab1e43 without moving the block back to approved.
Resolution: T-452.3 [integration], PRD 30.0.1, fixed in 152aabb8
Recurrence of: -

### E-148 test_diagrams.py::test_the_toolkit_page_draws_its_diagrams_for_real fails: the published toolkit page holds @import, the PRD text that AC-362.3 and T-362.3 name
Detected: 2026-12-05, build briefs FR-353 to FR-367, FR-003, FR-033, FR-035, FR-037, FR-069, FR-098, FR-119, FR-120, FR-272, FR-281, FR-305, FR-318, FR-341
Classification: code bug
Confirmed: 2026-12-06, "Confirm the class (form)"
Evidence: Step 7 full run of the unit Levels command `uv run --directory prd-toolkit pytest -q -n auto tests --ignore tests/prd` on 5edeb8e8 (tests at 46aaafb): `FAILED tests/test_diagrams.py::test_the_toolkit_page_draws_its_diagrams_for_real` / `1 failed, 4129 passed, 1 skipped in 1031.05s (0:17:11)`
  Run alone, `uv run --directory prd-toolkit pytest -q "tests/test_diagrams.py::test_the_toolkit_page_draws_its_diagrams_for_real"`, the output kept whole:
  >       assert_loads_nothing(page)
  tests/test_diagrams.py:166:
      def assert_loads_nothing(page):
          import re
          for tag in ("<img", "<iframe", "<object", "<embed", "<script", "<link", "@import"):
  >           assert tag not in page, tag
  E           AssertionError: @import
  E           assert '@import' not in '<!doctype h...>\n</html>\n'
  tests/test_publish.py:43: AssertionError
  FAILED tests/test_diagrams.py::test_the_toolkit_page_draws_its_diagrams_for_real
  1 failed in 45.57s
  The test cites no T-id. The toolkit PRD's text has held `@import` since 7aa9b30d (approve 21.0.0): features/briefs.md:294 (AC-362.3) and test-cases/briefs.yaml:1346 (T-362.3 page_lacks); the test renders that PRD. The builders of rounds 3, 4 and 5 saw the same failure before and after their changes.
Explanation: We ran the test that publishes the toolkit's own PRD as a page and checks that the page fetches nothing from outside. It fails with `@import`, the CSS instruction that pulls in another stylesheet. On the page, though, every `@import` is ordinary text: the toolkit PRD now talks about @import in its briefs requirement and in this very entry, and the page shows those words as text, which loads nothing. None of the page's three style blocks holds one. The test's own rule is that the page loads nothing, and the page keeps it. The test is what is wrong: it looks for `@import` anywhere on the page, where for its sibling check on `url(` it already looks only in the stylesheet. So this is a code bug in code no adopted area covers (publish is not started), and the faulty code is the test's check, not the publisher. It is not a spec gap or an invalid requirement, because no PRD line governs publish yet, and it is not a defect of the page, because the page fetches nothing.
Diagnosis: Code no adopted area covers: publish is `not started` in adoption.md, and `prd-toolkit/tests/test_publish.py` is under no Boundary. Run on 1eb657e: `uv run --project prd-toolkit pytest -q -n auto prd-toolkit/tests/test_diagrams.py::test_the_toolkit_page_draws_its_diagrams_for_real` expected a pass and printed `AssertionError: @import` at `tests/test_publish.py:43`, `1 failed in 3.63s`. Probe: `uv run --script prd-toolkit/scripts/prd_publish.py render docs/prd/prd-toolkit --out <TMP>/page.html`, then a search of the page: `style blocks: 3 | @import in a style block: 0`, and three `@import` hits, all body text: `<code>@import</code>` (the AC-362.3 text of features/briefs.md) and twice the E-121 title in the rendered errors.md. Root cause: `assert_loads_nothing` (tests/test_publish.py:40) checks the literal tuple member `"@import"` against the whole page, while its account, the check beside it, scopes the CSS loader `url(` to the stylesheet: `assert "url(" not in page.split("</style>")[0]`. The `<img`, `<script` and `<link` members hold because the renderer escapes `<` in text; `@import` has nothing to escape, so prose trips it. Since 7aa9b30d (approve 21.0.0) the toolkit PRD holds that text. Fix: the test, checking `@import` inside every `<style>` block of the page, as the diagnosis names; the publisher is right. Recorded as E-121 on the briefs branch, renumbered E-133 when the branch merged main, which had taken E-121, renumbered E-139 when it merged main again, which had taken E-133, and renumbered E-148 when it merged main a third time, which had taken E-139 and E-140; its fix commit 4910b9c and its resolve commit c022ce1 cite E-121.
Resolution: fixed in 4910b9c20312ea76634323afe1b6d5eba323a188, red run prd-toolkit/tests/test_diagrams.py::test_the_toolkit_page_draws_its_diagrams_for_real [unit]
Recurrence of: -

### E-149 A tag split by an HTML comment passes prd brief check, and render puts it on the page as a live script or event handler
Detected: 2026-12-06, final whole-branch review of the briefs branch (I1)
Classification: spec gap
Confirmed: 2026-12-06, "Confirm all six; E-154: match the page text"
Touches: FR-357, FR-362
Evidence: Final whole-branch review of the briefs branch (final-review.md, I1), reproduced on a toy repo:
    Lines placed in ## Why of a brief:
    <svg><scr<!-- -->ipt>alert(1)</scr<!-- -->ipt></svg>
    check exit 0, render exit 0, and the page holds <svg><script>alert(1)</script></svg>.
    <svg><image href="#x" on<!-- -->error="alert(1)"/></svg>
    same result, and the page holds onerror="alert(1)".
    Reviewer: render strips HTML comments before it lifts SVGs onto the page, but check scans the raw text.
Explanation: I put a script tag with an HTML comment in the middle of its name into a brief, then checked and rendered it. The check passed and the page came out with a working script in it; the same trick put a working event handler on an image. The PRD says the check refuses a picture that holds a script or an event handler, and that the page loads nothing outside those pictures. Read word for word, though, the text in the brief holds no script tag, so the check does what the PRD says; the PRD never says that comments are taken out before the check, nor that render checks the pictures as they will appear on the page. That makes it a gap in the PRD, not a code bug: the fix is a PRD line saying the check judges each picture with its comments removed, the text the page gets, and that render refuses a page whose pictures fail it.
Diagnosis: reproduced: a probe on a toy repo from `evals/scaffolds/brief_repo.py <tmp> drafted`, with `<svg><scr<!-- -->ipt>alert(1)</scr<!-- -->ipt></svg>` in `## Why`: `prd brief check docs/prd/greet/briefs/greet.md` exit 0 (AC-357.3 expects `svg is not self-contained: script element` once the comment is gone), `prd brief render … --out ../e134a.html` exit 0, and the page holds `<script>alert(1)</script>`; with `<svg><image href="#x" on<!-- -->error="alert(1)"/></svg>` the same, the page holding `onerror="alert(1)"`. Root cause: `_section_markdown` (prd-toolkit/scripts/prd_brief.py:484, :490 @ea86d1f7) strips HTML comments and `hold_svgs` (:501-507) lifts the SVGs from that stripped text onto the page unchecked (:522), while `brief-pack-block` (prdlint/brief.py:745-748) judges the raw body with the comments in it. The definition reads "An **SVG** is the text from a `<svg` to the `</svg>` that closes it. It is **self-contained** when it holds no `<script` …", AC-357.3 applies it to "the body", AC-362.3 exempts "the SVGs the brief holds" and AC-362.5 says the page holds no `<!--`: no line says which text the check judges once comments are removed.
Resolution: T-357.7 [integration], PRD 25.0.0, fixed in aacfab6d
Recurrence of: -

### E-150 The brief SVG check ends a tag at the first > inside a quoted attribute value, so an external href after it passes
Detected: 2026-12-06, final whole-branch review of the briefs branch (I2)
Classification: code bug
Confirmed: 2026-12-06, "Confirm all six; E-154: match the page text"
Touches: FR-357
Evidence: Final whole-branch review of the briefs branch (final-review.md, I2):
    <svg><image title="a>b" href="https://evil.example/x.png"/></svg>
    passes both check and render, and the page holds the external href.
    Reviewer: the attribute scanner ends a tag at the first > even inside a quoted value, so the attributes after it are never scanned; the same hides an on*= attribute.
Explanation: I put a picture into a brief whose image has a title containing a greater-than sign, followed by a link to an outside web address, then checked and rendered it. The check passed and the page came out loading the outside image. The PRD says a picture is not self-contained when it holds an href that does not start with #, and that the check reports it as an external reference. The PRD is right and the code is wrong: the check stops reading the tag at the first greater-than sign, even inside quotes where it is just text, so it never sees the link after it. That is a code bug, not a gap: the PRD already names this exact case.
Diagnosis: reproduced: a probe on a toy repo from `evals/scaffolds/brief_repo.py <tmp> drafted`, with `<svg><image title="a>b" href="https://evil.example/x.png"/></svg>` in `## Why`: `prd brief check docs/prd/greet/briefs/greet.md` printed nothing, exit 0, where AC-357.3 expects `svg is not self-contained: external reference https://evil.example/x.png` and exit 1; `prd brief render … --out ../e135.html` exit 0, the page holding `href="https://evil.example/x.png"`. Root cause: `_TAG` (prd-toolkit/scripts/prdlint/brief.py:349 @ea86d1f7, `<[A-Za-z][^>]*>`) ends a tag at the first `>`, inside a quoted value too, so `svg_problem` (:359) scans `<image title="a>` and never the `href`. The definition: "It is **self-contained** when it holds … no `href`, `xlink:href` or `src` attribute whose value does not start with `#`"; AC-357.3: "If the body holds an SVG that is not self-contained, the rule `brief-pack-block` shall report it at the line of its `<svg` with `svg is not self-contained: <reason>`".
Resolution: T-357.6 [integration], PRD 25.0.0, fixed in aacfab6d
Recurrence of: -

### E-151 An SVG that loads through @import in a style, image-set() or an animated href passes check and render, and the page has no Content-Security-Policy
Detected: 2026-12-06, final whole-branch review of the briefs branch (I3)
Classification: spec gap
Confirmed: 2026-12-06, "Confirm all six; E-154: match the page text"
Touches: FR-357, FR-362
Evidence: Final whole-branch review of the briefs branch (final-review.md, I3). Each passes check and render:
    <svg><style>@import "https://evil.example/x.css";</style></svg>
    style="...background-image:image-set(&quot;https://...&quot; 1x)"
    <image><set attributeName="href" to="https://..."/></image>
    Reviewer: the PRD's definition of a self-contained SVG covers <script, <foreignObject, on*, href/xlink:href/src and url( only; the page template has no Content-Security-Policy behind it.
Explanation: I put three pictures into briefs, each pulling something from an outside web address a different way: a style that imports an outside stylesheet, an image-set background, and an animation that swaps the image link to an outside address. Each passed the check and rendered, and the page held each one. The PRD lists what makes a picture load something (a script, a foreignObject, an event handler, an outside link or src, an outside url()), and none of these three is on that list, so the code does what the PRD says. That is a gap in the PRD, not a code bug. The fix the review suggests closes these and any variant nobody has listed: a Content-Security-Policy line in the page itself that tells the browser to load nothing, plus these three added to the list.
Diagnosis: reproduced: probes on toy repos from `evals/scaffolds/brief_repo.py <tmp> drafted`, each SVG in `## Why`: `<svg><style>@import "https://evil.example/x.css";</style></svg>`, `<svg><rect style="fill:red;background-image:image-set(&quot;https://evil.example/x.png&quot; 1x)"/></svg>` and `<svg><image href="#a"><set attributeName="href" to="https://evil.example/x.png"/></image></svg>`: each `prd brief check …` exit 0 and `prd brief render … --out …` exit 0, the page holding `@import`, `image-set` and `to="https://` and no `Content-Security-Policy` (prd-toolkit/templates/brief/page.html:3-7 @ea86d1f7 has none). The definition says only: "It is **self-contained** when it holds no `<script` and no `<foreignObject` (either case), no attribute whose name starts with `on` (`onload=`), no `href`, `xlink:href` or `src` attribute whose value does not start with `#`, and no `url(` whose argument does not start with `#`"; AC-362.3 bans `@import` only "outside the SVGs the brief holds". features/briefs.md, contracts/cli.yaml prd_brief and test-cases/briefs.yaml searched: no line names `@import` inside an SVG, `image-set(`, `<set>`/`<animate>` or a Content-Security-Policy.
Resolution: T-357.8 [integration], PRD 25.0.0, fixed in aacfab6d
Recurrence of: -

### E-152 A figure with no label passes prd brief check, then render stops with an internal error
Detected: 2026-12-06, final whole-branch review of the briefs branch (I4)
Classification: spec gap
Confirmed: 2026-12-06, "Confirm all six; E-154: match the page text"
Touches: FR-354, FR-356, FR-362
Evidence: Final whole-branch review of the briefs branch (final-review.md, I4):
    A brief whose figure has id, sql, as-of and value but no label gives check exit 0,
    then render gives: prd_brief: internal error: KeyError: 'label', exit 2.
    Reviewer: no rule checks label; the briefing-requesters skill and the service brief guide name only sql, as-of and value/rows.
Explanation: I gave a brief one figure with an id, its query, its time and its value, but no label, and used it in a sentence. The check passed; render then stopped with an internal error instead of a page or a finding. The PRD lists what a figure must have and the finding for each thing missing (an id, a value or rows, a query, a time), and label is not among them, though the page footnote it describes reads the label. So the PRD never says a figure needs a label, nor what happens without one, and the code crashes in that silence. That is a gap in the PRD, not a code bug. The fix is a finding for a missing label (figure F1: missing label), so the check stops it before render, and the skill naming label among what a figure holds.
Diagnosis: reproduced: a probe on a toy repo from `evals/scaffolds/brief_repo.py <tmp> drafted`, the front matter gaining `figures: [{id: F1, sql: select count(*) from t, as-of: "2026-12-05T15:20:00Z", value: "42"}]` and `## Why` the line `There are {{F1}} greetings a day. <!-- ids: FR-001 -->`: `prd brief check docs/prd/greet/briefs/greet.md` exit 0, then `prd brief render … --out ../e137.html` printed `prd_brief: internal error: KeyError: 'label'`, exit 2. Root cause: the footnote list reads `it['label']` (prd-toolkit/scripts/prd_brief.py:528 @ea86d1f7), and no rule checks `label` (prdlint/brief.py:494-533, :618-642). AC-354.5 and AC-356.1 list the figure findings (id, repeat, value/rows, rows count, sql, as-of) with no `label`; AC-362.6 ends the page "with a list whose item `<k>` reads `<label>: as of <as-of>`". No AC says a figure needs a `label` or what render does without one. The skill (skills/briefing-requesters/SKILL.md:36) and the service guide (packs/service/brief.md:21) do not name `label`.
Resolution: T-356.8 [integration], PRD 25.0.0, fixed in aacfab6d
Recurrence of: -

### E-153 A pack renderer command breaks when the pack path holds a space: PACK is replaced before the command is split into words
Detected: 2026-12-06, final whole-branch review of the briefs branch (I5)
Classification: invalid requirement
Confirmed: 2026-12-06, "Confirm all six; E-154: match the page text"
Touches: FR-361
Evidence: Final whole-branch review of the briefs branch (final-review.md, I5):
    render: python3 ${PACK}/render.py under a pack root such as .../My Projects/repo/.prd-toolkit/packs/x
    splits into two words, and scope fails exit 2 with "renderer failed".
    Reviewer: ${PACK} is replaced before the command is split into words; packs.expand, used for harness commands, splits first so a spaced path stays one argument.
Explanation: I gave a pack a renderer command that names its own folder and put the repository under a folder whose name has a space (My Projects). scope stopped: the renderer failed. The same repository under a folder with no space worked. The PRD says to put the pack folder into the command text first and then split the text into words, and that is exactly what the code does; split that way, a folder with a space becomes two words. So the code follows the PRD and the PRD is wrong: an invalid requirement, not a code bug. The fix is the order the toolkit already uses for its other pack commands: split the command into words first, then put the pack folder into each word, so a folder with a space stays one word.
Diagnosis: reproduced: a probe, two toy repos from `evals/scaffolds/brief_repo.py <tmp> drafted`, the service pack under `.prd-toolkit/packs/service` given `render: python3 ${PACK}/render.py` and a `render.py` printing `{"blocks": [], "figure_slots": []}`. Under `<tmp>/My Projects/e138`: `prd brief scope docs/prd/greet greet` printed `prd_brief: scope: pack service renderer failed for area greet: exit 2`, exit 2. Under `<tmp>/NoSpace/e138`: exit 0 with the scope JSON and `"renderer": {"blocks": [], "figure_slots": []}`. Root cause: prd-toolkit/scripts/prd_brief.py:304 @ea86d1f7 replaces `${PACK}` in the text and then calls `shlex.split`, so `python3 /…/My Projects/…/render.py` is four words; `packs.expand` (prdlint/packs.py:393-395), which the harness commands use, splits first and keeps a spaced path one argument. AC-361.1 prescribes the order the code follows: "as the words `shlex.split` gives for the text with each `${PACK}` replaced by the pack folder's absolute path".
Resolution: T-361.7 [integration], PRD 25.0.0, fixed in aacfab6d
Recurrence of: -

### E-154 prd brief collect matches a quote from the page against the Markdown source, so a quote across formatting or a figure comes back unanchored
Detected: 2026-12-06, final whole-branch review of the briefs branch (I6)
Classification: invalid requirement
Confirmed: 2026-12-06, "Confirm all six; E-154: match the page text"
Touches: FR-363
Evidence: Final whole-branch review of the briefs branch (final-review.md, I6):
    The page text "You type greet and a name" (source: You type `greet` and a name) came back unanchored from collect.
    Reviewer: a quote taken from the rendered page is matched against the Markdown source, so a quote across bold, inline code, a link, a backslash escape or a figure ({{F1}} in the source, its value on the page) never matches, and the claim's IDs are lost.
Explanation: I gave collect an answer that quotes words exactly as the requester sees them on the page: You type greet and a name. In the brief that sentence is written with greet in code formatting, so its source text has backticks around greet. collect reported the answer as unanchored and dropped the IDs the sentence cites. The PRD says collect matches the quote against the text of a paragraph with its markers removed, which is the brief's source text, and that is what the code does. But a requester can only quote the page, where formatting marks are gone and a figure shows its value, not {{F1}}; so the PRD asks for the wrong text, and any quote across bold, code, a link or a figure loses its anchor. That makes it an invalid requirement, not a code bug. Do you want collect to match against the text as the page shows it (formatting removed, each figure as its value), or to keep matching the brief's source? The first makes it an invalid requirement, fixed in the PRD and then the code; the second makes it not a defect.
Diagnosis: reproduced: a probe on a toy repo from `evals/scaffolds/brief_repo.py <tmp> drafted`, whose brief holds the line ``You type `greet` and a name, and it prints a greeting with that name, such as "Hi, Ada!". <!-- ids: FR-001 -->``; an answers file `[{"who": "Dana", "when": "2026-12-06", "via": "doc comment", "text": "OK", "anchor": {"quote": "You type greet and a name,"}}]`; `prd brief collect docs/prd/greet/briefs/greet.md --answers <file>` exit 0, item 1 `"anchor": "unanchored", "question": null, "ids": []`, where the page text holds the quote and a match would give `anchor` `claim` with `ids` `["FR-001"]`. Root cause: prd-toolkit/scripts/prd_brief.py:577 @ea86d1f7 looks for the quote in each unit's Markdown source with only the markers removed. AC-363.3 prescribes that text: "is inside the text of a paragraph, list item or table row of the sections of AC-354.6, markers removed and white space collapsed the same way".
Resolution: T-363.6 [integration], PRD 25.0.0, fixed in aacfab6d
Recurrence of: -

### E-155 An HTML element such as `<p>` inside a brief SVG ends the SVG on the page, so the markup after it is not judged as SVG
Detected: 2026-12-07, build briefs FR-356 FR-357 FR-361 FR-362 FR-363 --fixes E-149 E-150 E-151 E-152 E-153 E-154 (builder report)
Classification: spec gap
Confirmed: 2026-12-07, "Confirm the class (form)"
Touches: FR-357, FR-362
Evidence: From the prd-builder's report on round prd-round/briefs-5 (commit aacfab6d), the build of E-149 to E-154:
  A security limit you should know about: a check that matches the text cannot copy every way a browser parses HTML. One example is an HTML break-out element such as `<p>` inside an SVG, followed by a raw-text `<style>`. I made the attribute scan over-cautious (a tag is read from every `<`-letter), so attribute-based loads are caught. A browser can still end up inside an unclosed quote at the end of an SVG and carry it into later page content. The CSP of AC-362.7 is the PRD's backstop for such cases.
Explanation: I added a small SVG holding an ordinary HTML paragraph to a test brief, then ran the brief check and render. The check reported nothing, and render put the paragraph on the page inside the SVG. The PRD lists what makes an SVG unsafe (scripts, foreign objects, event handlers, outside links and two style tricks), and it says nothing about HTML elements inside an SVG. A browser ends the SVG at such an element and reads what follows as page HTML, which the check never judged; an unclosed quote there can run on into later page content. This is a spec gap, not a code bug: the code does what the PRD says, and the PRD is silent. The fix is a PRD change that refuses those elements, then a build.
Diagnosis: Reproduced on d398655c by a probe in a scratch clone: a toy repo from evals/scaffolds/brief_repo.py with the line `<svg><p>x</p><style>a{}</style></svg>` added under ## Why. `prd brief check` should report the SVG; it printed nothing and exited 0. `prd brief render --out e155.html` exited 0, and the page holds `<svg><p>x</p>`. Root cause: the SVG definition in features/briefs.md (the glossary FR-357 relies on) names only `<script` and `<foreignObject` among elements, quoted: "It is **self-contained** when it holds no `<script` and no `<foreignObject` (either case)". The HTML parser ends an SVG at a breakout element such as `p`, `div`, `meta` or `img`, so the markup after it is read as HTML. No AC, test case or contract covers an HTML element inside an SVG.
Resolution: T-357.9 [integration], PRD 26.0.0, fixed in bc754743
Recurrence of: -

### E-156 A character reference such as `@&#105;mport` in a brief SVG passes prd brief check, though the page reads it as `@import`
Detected: 2026-12-07, build briefs FR-356 FR-357 FR-361 FR-362 FR-363 --fixes E-149 E-150 E-151 E-152 E-153 E-154 (builder report)
Classification: spec gap
Confirmed: 2026-12-07, "Confirm the class (form)"
Touches: FR-357, FR-362
Evidence: From the prd-builder's report on round prd-round/briefs-5 (commit aacfab6d), the build of E-149 to E-154:
  Character references are not decoded before the checks, as the definition is worded on the text, so `&#105;` in `@&#105;mport` slips past; the CSP covers it too.
Explanation: I added an SVG whose style holds the import rule with one letter written as an HTML character code, so it reads "@&#105;mport" in the text, to a test brief, then ran the brief check and render. The check reported nothing, and the page holds the text as written; a browser turns the code back into the letter i and sees an ordinary import rule. The PRD refuses an import rule, but it judges the text as written and never says to decode character codes first, so this spelling slips past. The page's security policy blocks the load itself, but the check should refuse it. This is a spec gap, not a code bug: the code does what the PRD says, and the PRD is silent on character codes. It repeats E-151 by a new spelling. The fix is a PRD change that decodes character references before the check, then a build.
Diagnosis: Reproduced on d398655c by a probe in a scratch clone: a toy repo from evals/scaffolds/brief_repo.py with the line `<svg><style>@&#105;mport "https://evil.example/x.css";</style></svg>` added under ## Why. `prd brief check` should report `svg is not self-contained: import rule`; it printed nothing and exited 0. `prd brief render --out e156.html` exited 0, and the page holds `@&#105;mport`. Root cause: the SVG definition in features/briefs.md reads the SVG as text with comments replaced, and its rule is quoted: "no `@import` and no `image-set(` (either case)". It never decodes a character reference, and inside an SVG a `<style>` is not raw text, so the browser decodes `&#105;` to `i`. No AC, test case or contract covers a character reference.
Resolution: T-357.10 [integration], PRD 26.0.0, fixed in bc754743
Recurrence of: E-151

### E-157 A `<meta http-equiv=refresh>` inside a brief SVG passes check and render, and the page Content-Security-Policy does not stop the refresh
Detected: 2026-12-07, build briefs FR-356 FR-357 FR-361 FR-362 FR-363 --fixes E-149 E-150 E-151 E-152 E-153 E-154 (builder report)
Classification: spec gap
Confirmed: 2026-12-07, "Confirm the class (form)"
Touches: FR-357, FR-362
Evidence: From the prd-builder's report on round prd-round/briefs-5 (commit aacfab6d), the build of E-149 to E-154:
  Element breakouts like `<meta http-equiv=refresh>` and `srcset` are not in the definition. The CSP covers `srcset`, but it does not stop a meta refresh, which is a possible PRD change.
Explanation: I added an SVG holding a refresh tag, one that tells the browser to leave the page for another address after 0 seconds, to a test brief, then ran the brief check and render. The check reported nothing, and the page holds the tag. A browser takes the tag out of the SVG and runs it, so the reader is sent to the other site. The page's security policy blocks loads, not a move to another page. The PRD says the policy means a browser loads nothing for the page, and nothing in it refuses this tag. This is a spec gap, not a code bug: the code does what the PRD says, and the PRD did not foresee a refresh tag. The fix is a PRD change that refuses HTML elements inside an SVG, this tag among them (the same change as E-155), then a build.
Diagnosis: Reproduced on d398655c by a probe in a scratch clone: a toy repo from evals/scaffolds/brief_repo.py with the line `<svg><meta http-equiv="refresh" content="0;url=https://evil.example/"></svg>` added under ## Why. `prd brief check` should report the SVG; it printed nothing and exited 0. `prd brief render --out e157.html` exited 0, and the page holds `<meta http-equiv="refresh" content="0;url=https://evil.example/">` and the Content-Security-Policy meta. Root cause: the SVG definition in features/briefs.md checks only `href`, `xlink:href` and `src` values and `url(` arguments, so a `content` holding `url=` passes; `meta` is an HTML breakout element, so the parser moves it out of the SVG, and a refresh is a navigation that `default-src` does not govern. AC-362.7 says of the policy, quoted: "so a browser loads nothing for it, from an SVG of the brief included". No AC, test case or contract refuses a `meta` element.
Resolution: T-357.9 [integration], PRD 26.0.0, fixed in bc754743
Recurrence of: -

### E-158 The published user journey drops a Flow's continuation lines
Detected: 2026-12-08, adoption extract of publish (prd-toolkit/scripts/prdlint/publish.py:286 @06707c1e)
Classification: code bug
Confirmed: 2026-12-10, "I confirmed all of them as code bugs. You can mark them that way and close down the inbox, seems to be hung"
Touches: FR-474
Explanation: We ran the test of this rule on main with its expected-failure marker turned off. It failed: a user journey whose Flow runs over two lines shows only its first line on the Business tab of the published page. The PRD says the page shows the whole Flow in one paragraph, each continuation line joined to the one before it by one space. The PRD states this exactly and the code does not do it, so it is a code bug (the code is wrong), not a spec gap or an invalid requirement (the PRD is neither silent nor wrong).
Diagnosis: `_journeys` (prd-toolkit/scripts/prdlint/publish.py:286) takes only the text after `Flow:` on the one line that starts with it, so the continuation lines are dropped. AC-474.6: "When a UJ block's `Flow:` runs over continuation lines, the User journeys part shall show the whole Flow in its one paragraph, each continuation line, its leading white space removed, joined to the line before it by one space." Run 1, `uv run --directory prd-toolkit pytest -q -n auto -rxX tests/prd/test_publish_business.py` (with the four other publish test files): printed `XFAIL tests/prd/test_publish_business.py::test_publish_business_flow_continuation[case]`. Run 2, the same test with `--runxfail`: expected the whole Flow in one paragraph; printed `KnownFailure: BU holds <small class="none"> since 1.0.0</small></h3><p>1. Rep asks for an order by id →</p>`.
Resolution: T-474.6 [integration], PRD 27.0.0, fixed in 6fe095bf
Recurrence of: -

### E-159 The published error ledger leaves out Explanation, URL and Reopened lines as well as Evidence
Detected: 2026-12-08, adoption extract of publish (prd-toolkit/scripts/prdlint/publish.py:360 @06707c1e)
Classification: code bug
Confirmed: 2026-12-10, "I confirmed all of them as code bugs. You can mark them that way and close down the inbox, seems to be hung"
Touches: FR-481
Explanation: We ran the test of this rule on main with its expected-failure marker turned off. It failed: an entry that has an Explanation shows no Explanation on the published error ledger, and the same goes for URL and Reopened. The PRD lists the facts the ledger shows, Reopened, URL and Explanation among them, and leaves out Evidence alone. The PRD states this exactly and the code does not do it, so it is a code bug (the code is wrong), not a spec gap or an invalid requirement (the PRD is neither silent nor wrong).
Diagnosis: `_ledger` (prd-toolkit/scripts/prdlint/publish.py:357) shows State, Detected, Classification, Confirmed, Touches, Diagnosis, Resolution and Recurrence of only; the entry model reads `Explanation:`, `URL:` and `Reopened:`, and none reaches the page. AC-481.1: "The Error ledger part shall show each `errors.md` entry, in file order, as a `<div class="entry">` whose id is the entry's ID, holding an `<h3>` of the ID and title, then a facts list of State, Detected, Classification, Reopened, Confirmed, Touches, URL, Explanation, Diagnosis, Resolution and Recurrence of, in that order (the order of prd-format.md's entry shape, Evidence left out)". Run 1, `uv run --directory prd-toolkit pytest -q -n auto -rxX tests/prd/test_publish_technical.py` (with the four other publish test files): printed `XFAIL tests/prd/test_publish_technical.py::test_publish_technical_ledger_every_fact[case]`. Run 2, the same test with `--runxfail`: expected an Explanation fact; printed `KnownFailure: the E-002 entry, up to its </dl></div>, holds no <dt>Explanation</dt>`.
Resolution: T-481.3 [integration], PRD 27.0.0, fixed in 6fe095bf
Recurrence of: -

### E-160 The diagram source summary is English whatever the PRD's language
Detected: 2026-12-08, adoption extract of publish (prd-toolkit/scripts/prdlint/publish.py:24 @06707c1e)
Classification: code bug
Confirmed: 2026-12-10, "I confirmed all of them as code bugs. You can mark them that way and close down the inbox, seems to be hung"
Touches: FR-482, FR-485
Explanation: We ran the test of this rule on main with its expected-failure marker turned off. It failed: on a page in another language, the fold under each drawn diagram is still titled "Diagram source" in English. The PRD says that title is the page language's label, "Diagram source" only on an English page, as every other piece of page chrome is. The PRD states this exactly and the code does not do it, so it is a code bug (the code is wrong), not a spec gap or an invalid requirement (the PRD is neither silent nor wrong).
Diagnosis: The summary is the constant `DIAGRAM_SOURCE = "Diagram source"` (prd-toolkit/scripts/prdlint/publish.py:24, used at :49), not a language-table label through `L()` as the rest of the chrome is. AC-482.1: "When a `mermaid` fence renders and its SVG passes the check of FR-484, the page shall show a `<figure class="diagram">` holding the SVG, [...] followed by a closed `<details>` whose summary is the page language's label for the diagram source, `Diagram source` in `en`". Run 1, `uv run --directory prd-toolkit pytest -q -n auto -rxX tests/prd/test_publish_diagrams.py` (with the four other publish test files): printed `XFAIL tests/prd/test_publish_diagrams.py::test_publish_diagrams_source_label_language[case]`. Run 2, the same test with `--runxfail`: expected the page language's label; printed `KnownFailure: OV holds <details><summary>Diagram source</summary>`.
Resolution: T-482.3 [integration], PRD 27.0.0, fixed in 6fe095bf
Recurrence of: -

### E-161 Open assumptions on the Business tab include corrected assumptions
Detected: 2026-12-08, adoption extract of publish (prd-toolkit/scripts/prdlint/publish.py:273 @06707c1e)
Classification: code bug
Confirmed: 2026-12-10, "I confirmed all of them as code bugs. You can mark them that way and close down the inbox, seems to be hung"
Touches: FR-474
Explanation: We ran the test of this rule on main with its expected-failure marker turned off. It failed: an assumption the owner marked corrected is still listed under Open assumptions on the Business tab. The PRD says that part lists only assumptions that are open or awaiting someone, leaving out confirmed and corrected ones. The PRD states this exactly and the code does not do it, so it is a code bug (the code is wrong), not a spec gap or an invalid requirement (the PRD is neither silent nor wrong).
Diagnosis: `_assumptions` (prd-toolkit/scripts/prdlint/publish.py:273) keeps every section 12 row whose status is not `confirmed`, so a `corrected` row stays. AC-474.3: "The Open assumptions part shall be a table `ID | Assumption | Status` of the section 12 rows whose status is `open` or `awaiting <who>`, leaving out `confirmed` and `corrected` rows, or `None.` when no row is left." Run 1, `uv run --directory prd-toolkit pytest -q -n auto -rxX tests/prd/test_publish_business.py` (with the four other publish test files): printed `XFAIL tests/prd/test_publish_business.py::test_publish_business_corrected_assumption[case]`. Run 2, the same test with `--runxfail`: expected no row for the corrected assumption; printed `KnownFailure: BU holds <td>A-02</td>`.
Resolution: T-474.7 [integration], PRD 27.0.0, fixed in 6fe095bf
Recurrence of: -

### E-162 A summaries file holding JSON null renders with no refusal
Detected: 2026-12-08, adoption extract of publish (prd-toolkit/scripts/prd_publish.py:58 @06707c1e)
Classification: code bug
Confirmed: 2026-12-10, "Confirm the class (form)"
Touches: FR-468
Explanation: We ran the test of this rule on main with its expected-failure marker turned off. It failed: a summaries file that holds only JSON null is accepted, and the page is written with no summaries and exit 0. The PRD says such a file is refused with the line "summaries: must be an object with version and areas", no page written, exit 1, the same as a file holding a list or a string. The PRD states this exactly and the code does not do it, so it is a code bug (the code is wrong), not a spec gap or an invalid requirement (the PRD is neither silent nor wrong).
Diagnosis: prd_publish.py (prd-toolkit/scripts/prd_publish.py:55-58) uses `None` for "no --summaries", and `json.loads` turns a file holding `null` into `None`, so `render_page` (prd-toolkit/scripts/prdlint/publish.py:440, `if summaries is not None`) never calls `summary_problems`. AC-468.9: "If the summaries document is JSON `null`, the publish command shall print `refused: summaries: must be an object with version and areas` as its one stderr line, write no file and exit 1." Run 1, `uv run --directory prd-toolkit pytest -q -n auto -rxX tests/prd/test_publish_summaries.py` (with the four other publish test files): printed `XFAIL tests/prd/test_publish_summaries.py::test_publish_summaries_null[case]`. Run 2, the same test with `--runxfail`: expected the refusal and exit 1; printed `KnownFailure: the run exits 0 and writes <tmp>/page.html`.
Resolution: T-468.9 [integration], PRD 27.0.0, fixed in 6fe095bf
Recurrence of: -

### E-163 A summaries document with no areas key renders with no refusal
Detected: 2026-12-08, confirmation of FR-468
Classification: code bug
Confirmed: 2026-12-10, "Confirm the class (form)"
Touches: FR-468
Explanation: We ran the test of this rule on main with its expected-failure marker turned off. It failed: a summaries document that has a version but no areas key is accepted, and the page is written with no summaries and exit 0. The PRD, from your answer to Q-79, says such a document is refused with the line "summaries: must be an object with version and areas", no page written, exit 1. The PRD states this exactly and the code does not do it, so it is a code bug (the code is wrong), not a spec gap or an invalid requirement (the PRD is neither silent nor wrong).
Diagnosis: `summary_problems` (prd-toolkit/scripts/prdlint/publish.py:148) reads a missing key as `summaries.get("areas", {})`, an empty object, so the document passes. AC-468.10: "If the summaries document is an object that has no `areas` key, the publish command shall print `refused: summaries: must be an object with version and areas` as its one stderr line, write no file and exit 1." Run 1, `uv run --directory prd-toolkit pytest -q -n auto -rxX tests/prd/test_publish_summaries.py` (with the four other publish test files): printed `XFAIL tests/prd/test_publish_summaries.py::test_publish_summaries_no_areas_key[case]`. Run 2, the same test with `--runxfail`: expected the refusal and exit 1; printed `KnownFailure: the run exits 0 and writes <tmp>/page.html`.
Resolution: T-468.10 [integration], PRD 27.0.0, fixed in 6fe095bf
Recurrence of: -

### E-164 The requirement to test matrix lists user journeys as rows with no tests
Detected: 2026-12-08, confirmation of FR-479
Classification: code bug
Confirmed: 2026-12-10, "Confirm the class (form)"
Touches: FR-479
Explanation: We ran the test of this rule on main with its expected-failure marker turned off. It failed: the published requirement to test matrix has a row for each user journey, marked "no tests". The PRD, from your answer to Q-81, says the matrix holds the FR and NFR blocks only, with user journeys left out. The PRD states this exactly and the code does not do it, so it is a code bug (the code is wrong), not a spec gap or an invalid requirement (the PRD is neither silent nor wrong).
Diagnosis: `_matrix` (prd-toolkit/scripts/prdlint/publish.py:332) takes every item of the status matrix, UJ blocks included, so each UJ shows as a `no tests` row. AC-479.1: "The matrix shall be a table `Requirement | Status | Test | Level | Gate | In code` holding, for each FR and NFR block in block order, UJ blocks left out, one row per T-id of its Tests line". Run 1, `uv run --directory prd-toolkit pytest -q -n auto -rxX tests/prd/test_publish_technical.py` (with the four other publish test files): printed `XFAIL tests/prd/test_publish_technical.py::test_publish_technical_matrix_no_uj[case]`. Run 2, the same test with `--runxfail`: expected no UJ row; printed `KnownFailure: the matrix has a row UJ-01 with no tests`.
Resolution: T-479.2 [integration], PRD 27.0.0, fixed in 6fe095bf
Recurrence of: -

### E-165 The page header names HEAD's commit when the PRD folder has uncommitted changes
Detected: 2026-12-08, confirmation of FR-471
Classification: code bug
Confirmed: 2026-12-10, "Confirm the class (form)"
Touches: FR-471
Explanation: We ran the test of this rule on main with its expected-failure marker turned off. It failed: a page published from a PRD folder with uncommitted edits names the last commit in its header with nothing after it, though that commit does not hold the text shown. The PRD, from your answer to Q-82, says the header then shows the short hash followed by "(uncommitted changes)" on an English page. The PRD states this exactly and the code does not do it, so it is a code bug (the code is wrong), not a spec gap or an invalid requirement (the PRD is neither silent nor wrong).
Diagnosis: `commit_of` (prd-toolkit/scripts/prdlint/publish.py:234) is `git rev-parse --short HEAD` alone and never looks at the PRD folder's working-tree state. AC-471.4: "When a file under the PRD folder differs from HEAD (changed, staged, deleted or untracked), the header's `Commit` shall be the short hash followed by one space and the page language's label for uncommitted changes, `(uncommitted changes)` in `en`." Run 1, `uv run --directory prd-toolkit pytest -q -n auto -rxX tests/prd/test_publish_page.py` (with the four other publish test files): printed `XFAIL tests/prd/test_publish_page.py::test_publish_page_commit_uncommitted[case]`. Run 2, the same test with `--runxfail`: expected the hash then `(uncommitted changes)`; printed `KnownFailure: HEAD holds <dt>Commit</dt><dd>H</dd>, the hash with nothing after it`.
Resolution: T-471.4 [integration], PRD 27.0.0, fixed in 6fe095bf
Recurrence of: -

### E-166 The toolkit page test fails on the text ` src=` that the publish requirements quote
Detected: 2026-12-08, failing test tests/test_diagrams.py::test_the_toolkit_page_draws_its_diagrams_for_real
Classification: code bug
Confirmed: 2026-12-08, "Confirm the class (form)"
Touches: FR-470
Evidence: Unit Levels harness narrowed to the file, on a6a2e2a3 (branch prd/adopt-publish, after the publish area's extract):
    uv run --directory prd-toolkit pytest -q -n auto tests/test_diagrams.py
    FAILED tests/test_diagrams.py::test_the_toolkit_page_draws_its_diagrams_for_real
    1 failed, 105 passed in 4.63s
  The failing assertion, in assert_loads_nothing (tests/test_publish.py:49):
    >       assert " src=" not in page
    E       AssertionError: assert ' src=' not in '<!doctype h...>\n</html>\n'
  The page is the toolkit's own PRD rendered by prd_publish.py; features/publish.md:123 (AC-470.1) reads
    no `<script`, `<link`, `<img`, `<iframe`, `<object` or `<embed`, no ` src=`, no
Explanation: I ran the unit test that publishes the toolkit's own PRD as a page and checks that the page loads nothing from outside. It fails because the page holds the text " src=". That text comes from the new publish requirement FR-470, whose first criterion lists what the page must not hold and quotes " src=" in it; the page shows those words as text, inside a code span, and text loads nothing. The page itself loads nothing, which is what FR-470 is about, and the publisher is right. The test is what is wrong: it looks for " src=" anywhere on the page, the same mistake E-148 fixed for "@import". So this is a code bug in the test, which no adopted area covers, fixed by changing the test and proving it red then green. The PRD side needs one wording fix too: FR-470's first criterion should forbid a src attribute in the page's markup, not the text " src=" anywhere, since its second criterion already says the PRD's own words show as text. Do you want that: no src attribute in the markup, the PRD free to mention it? Or must the text " src=" never appear on the page at all, even in the PRD's words? The first makes this a code bug in the test plus a wording fix to FR-470 before it is approved; the second would make it a code bug in the publisher, which would have to write that text differently.
Diagnosis: Code no adopted area covers: `prd-toolkit/tests/test_publish.py` and `tests/test_diagrams.py` are under no Boundary of adoption.md (publish covers scripts and templates only). Run on a6a2e2a3: `uv run --directory prd-toolkit pytest -q -n auto tests/test_diagrams.py` expected a pass and printed `FAILED tests/test_diagrams.py::test_the_toolkit_page_draws_its_diagrams_for_real` / `1 failed, 105 passed in 4.63s`, at `assert " src=" not in page` (tests/test_publish.py:49); the full unit Levels command printed the same failure. Root cause: `assert_loads_nothing` checks the literal ` src=` against the whole page, while its own account, the checks beside it, scopes `url(` to the stylesheet and `@import` to every `<style>` block (E-148). Since d1a5162b the toolkit PRD holds `no ` + "`" + ` src=` + "`" in AC-470.1 (features/publish.md:123), which the page shows as `<code> src=</code>`; AC-470.2 says `When PRD text holds raw HTML ... the page shall show it as text, HTML escaped`. Fix: the test checks for a src attribute inside tags only; and AC-470.1 is reworded, before its approval, to forbid a src attribute in the page markup rather than the text ` src=` anywhere.
Resolution: fixed in fdf8af44af8a5a26a24766141f3c9911f65e9dde, red run prd-toolkit/tests/test_diagrams.py::test_the_toolkit_page_draws_its_diagrams_for_real [unit]
Recurrence of: E-148

### E-167 site_docs.py --check reports no help-catalogue entry for the prd_publish contract items
Detected: 2026-12-09, failing tests T-315.1, T-315.2, T-341.4, T-342.2 (ci-local)
Classification: code bug
Confirmed: 2026-12-09, "Confirm the class (form)"
Touches: FR-315, FR-341, FR-342
Evidence: ci-local test-integration on 87a9609b (prd/adopt-publish, after the publish area's adoption):
  FAILED tests/prd/test_site_docs_check.py::test_check_names_missing_and_differing_pages[D0-DW]
  FAILED tests/prd/test_site_docs_check.py::test_check_after_write_is_clean[D0-DW]
  FAILED tests/prd/test_site_docs_stale.py::test_check_names_stale_pages[D0-DW]
  FAILED tests/prd/test_site_docs_coverage.py::test_repository_sources_give_no_coverage_finding[D0]
  4 failed, 2149 passed, 31 xfailed in 711.35s (0:11:51)
  ci-local: test-integration fail
  site_docs.py --check stdout in each:
  coverage: publish: prd_publish.output: no text for 'wrote'
  coverage: publish: prd_publish.output: no text for 'usage'
  (the same line for 'not_a_prd', 'unmigrated', 'internal_error', 'refused_out', 'cannot_read',
  'refused_summaries', 'cannot_write', 'diagram_note', 'diagram_reasons', 'check_svg_reasons')
  coverage: prd_publish.arguments: covered by no entry
  coverage: prd_publish.encoding: covered by no entry
Explanation: I ran the toolkit's three site-docs test files after the publish area was written into the PRD. Four tests failed: the docs-site check printed fourteen coverage lines, one for each of the twelve new publish output messages the help text says nothing about, and one each for the new publish arguments and encoding items, which no help entry covers. The PRD says the repository's own sources give no such finding, so that adding a command item without its help text is caught. That is what happened: the PRD is right and the help catalogue is missing the text, so this is a code bug (the catalogue is code of the help area), not an invalid requirement, which would mean the rule itself is wrong. It is the same gap E-144 had for links, now for publish.
Diagnosis: reproduced at ef3a9e2: `uv run --directory prd-toolkit pytest -q -n auto tests/prd/test_site_docs_check.py tests/prd/test_site_docs_stale.py tests/prd/test_site_docs_coverage.py` printed `4 failed, 4 passed`; `site_docs.py --site <tmp>/site --check` exited 1 with twelve `coverage: publish: prd_publish.output: no text for '<key>'` lines (wrote, usage, not_a_prd, unmigrated, internal_error, refused_out, cannot_read, refused_summaries, cannot_write, diagram_note, diagram_reasons, check_svg_reasons), `coverage: prd_publish.arguments: covered by no entry` and `coverage: prd_publish.encoding: covered by no entry`. AC-341.4: `The repository's own sources shall give no finding of this block, so that --check, run against a site whose pages the script has just written, prints no coverage: line and the toolkit's own tests fail when a cli.yaml key, a rule or a setting is added without its text.` Root cause: the publish extraction (d1a5162b) gave contracts/cli.yaml's `prd_publish` item the `arguments` and `encoding` keys and eleven new `output` keys beside `missing_package`; the help catalogue's `publish` entry (prd-toolkit/references/help/commands.yaml) covers only `prd_publish.invocation`, `prd_publish.output` and `prd_publish.exit_codes`, and its `outputs` mapping holds only `missing_package`. The catalogue is the help area's (Boundary `prd-toolkit/references/help/**`).
Resolution: T-341.4 [integration], PRD 26.1.1, fixed in 0c72f360054d703037383eb4f2b27c5d140c8758
Recurrence of: E-144

### E-168 A pack's not-found message prints Python's None for a version it cannot read
Detected: 2026-12-08, adoption extract of packs (prd-toolkit/scripts/prdlint/packs.py:321 @06707c1e)
Classification: code bug
Confirmed: 2026-12-10, "Confirm the class (form)"
Touches: FR-498
Explanation: I ran the packs tests twice. T-498.8 asks lint for a pack whose only candidate folder holds a pack.yaml with no readable version. The not-found message listed that folder as "(holds None)", which is Python's word for no value, not text meant for a reader. The PRD says such a folder is listed as "(no version)", the wording you chose in answer to E-168 on 2026-12-08. The PRD is right and the code is wrong, so this is a code bug and not an invalid requirement.
Diagnosis: Run twice at 6de94816, the integration harness on the six `tests/prd/test_packs_*.py` files: `uv run --directory prd-toolkit pytest -q -n auto <the six files> -rxX` printed `65 passed, 11 xfailed`; with `--runxfail`, T-498.8 printed `KnownFailure: T-498.8 known-failing E-168: symptom seen: a stdout line contains (holds None)`, where AC-498.3 expects `<folder>/ (no version)`. Root cause: `_peek_version` (prd-toolkit/scripts/prdlint/packs.py:277) returns None for a version that is not a string, and `resolve` writes it unformatted as `(holds {have})` (packs.py:321); the vendored branch (packs.py:304) already writes `(no version)`. AC-498.3: "`<folder>/ (no version)` for one whose `pack.yaml` has no `version` that is a string (absent, null, a number, or a top level that is not a mapping)".
Resolution: T-498.8 [integration], PRD 30.0.0, fixed in c8d5a335
Recurrence of: -

### E-169 A language table with no vague words makes vague-word flag every AC that holds no digit
Detected: 2026-12-08, adoption extract of packs (prd-toolkit/scripts/prdlint/languages.py:46 @06707c1e)
Classification: code bug
Confirmed: 2026-12-10, "Confirm the class (form)"
Touches: FR-506
Explanation: I ran the packs tests twice. T-506.9 lints a PRD whose language table lists no vague words. Lint reported a vague-word finding on every AC without a number, naming an empty word. The PRD says a table with no vague words gives no vague-word finding at all, your answer to E-169 on 2026-12-08. The PRD is right and the code is wrong, so this is a code bug and not an invalid requirement.
Diagnosis: Run twice at 6de94816, the integration harness on the six `tests/prd/test_packs_*.py` files: `uv run --directory prd-toolkit pytest -q -n auto <the six files> -rxX` printed `65 passed, 11 xfailed`; with `--runxfail`, T-506.9 printed `KnownFailure: T-506.9 known-failing E-169: symptom seen: a stdout line contains vague-word: '' with no measurable number on the line`, where AC-506.5 expects no vague-word line. Root cause: `_build` (prd-toolkit/scripts/prdlint/languages.py:46 and :52) joins an absent or empty `vague` list into the pattern `\b()\b`, which matches the empty string at any word boundary, so `vague_word` (prd-toolkit/scripts/prdlint/rules/structure.py:334) matches every AC line. AC-506.5: "Where the table applied has no `vague` words (the key absent or its list empty), the lint command shall report no `vague-word` finding."
Resolution: T-506.9 [integration], PRD 30.0.0, fixed in c8d5a335
Recurrence of: -

### E-170 A language table with no EARS openers lets ac-ears accept any AC that starts with a word character
Detected: 2026-12-08, adoption extract of packs (prd-toolkit/scripts/prdlint/languages.py:38 @06707c1e)
Classification: code bug
Confirmed: 2026-12-10, "Confirm the class (form)"
Touches: FR-506
Explanation: I ran the packs tests twice. T-506.10 lints a PRD whose language table lists no EARS openers, with an AC that does not match the table's plain (ubiquitous) form. Lint accepted it and reported nothing: with no openers, it treats any AC that starts with a letter as starting with an opener. The PRD says that with no openers, an AC passes only when it matches the ubiquitous form, and every other AC is reported, your answer to E-170 on 2026-12-08. The PRD is right and the code is wrong, so this is a code bug and not an invalid requirement.
Diagnosis: Run twice at 6de94816, the integration harness on the six `tests/prd/test_packs_*.py` files: `uv run --directory prd-toolkit pytest -q -n auto <the six files> -rxX` printed `65 passed, 11 xfailed`; with `--runxfail`, T-506.10 printed `KnownFailure: T-506.10 known-failing E-170: symptom seen: no stdout line contains import.md:10: ac-ears: AC-001.2`, the line AC-506.6 expects. Root cause: `Table.opener` (prd-toolkit/scripts/prdlint/languages.py:38) joins an empty `openers` list into `^(?:)\b`, which matches any text that starts with a word character, so the ac-ears check (prd-toolkit/scripts/prdlint/rules/ids.py:254) takes nearly every AC as opened. AC-506.6: "Where the table applied has no `openers` (the key absent or its list empty), the lint command shall accept for `ac-ears` an AC only when it matches the table's `ubiquitous` pattern, and report every other live AC as `ac-ears` at its line."
Resolution: T-506.10 [integration], PRD 30.0.0, fixed in c8d5a335
Recurrence of: -

### E-171 A target-kinds entry whose kind is not a string is refused as naming no contract type
Detected: 2026-12-08, adoption extract of packs (prd-toolkit/scripts/prdlint/packs.py:231 @06707c1e)
Classification: code bug
Confirmed: 2026-12-10, "Confirm the class (form)"
Touches: FR-495
Explanation: I ran the packs tests twice. T-495.10 loads a pack whose target-kinds maps the number 1 to a contract type the pack does declare. The refusal said that type is not a contract type of this pack, which is false, and it never named the real fault, a kind that is not text. The PRD says the refusal names the kind and says it must be a string, your answer to E-171 on 2026-12-08. The PRD is right and the code is wrong, so this is a code bug and not an invalid requirement.
Diagnosis: Run twice at 6de94816, the integration harness on the six `tests/prd/test_packs_*.py` files: `uv run --directory prd-toolkit pytest -q -n auto <the six files> -rxX` printed `65 passed, 11 xfailed`; with `--runxfail`, T-495.10 printed `KnownFailure: T-495.10 known-failing E-171: symptom seen: a stderr line contains target-kinds: 1 maps to notes, not a contract type of this pack`. Root cause: one condition in `load_manifest` (prd-toolkit/scripts/prdlint/packs.py:231) refuses both a kind that is not a string and a value that is not a declared type, with the second message only (packs.py:232). AC-495.10: "If a `target-kinds` entry's kind is not a string, the manifest loader shall refuse the manifest with `pack <folder name>: pack.yaml: target-kinds: <kind> must be a string`, the entries taken in the file's order and the first faulty one, by AC-495.7 or by this AC, named."
Resolution: T-495.10 [integration], PRD 30.0.0, fixed in c8d5a335
Recurrence of: -

### E-172 A toolkit version that is not X.Y.Z is reported as a fault in every pack's toolkit range
Detected: 2026-12-08, adoption extract of packs (prd-toolkit/scripts/prdlint/packs.py:263 @06707c1e)
Classification: code bug
Confirmed: 2026-12-10, "Confirm the class (form)"
Touches: FR-497
Explanation: I ran the packs tests twice. T-497.8 gives the toolkit a version that is not three plain numbers and loads a pack whose toolkit range is well formed. The refusal blamed the pack, saying its toolkit range is malformed, and never named the toolkit's own version or the file it came from. The PRD says the refusal names this toolkit's version and its file, and does not call the pack's range malformed, your answer to E-172 on 2026-12-08. The PRD is right and the code is wrong, so this is a code bug and not an invalid requirement.
Diagnosis: Run twice at 6de94816, the integration harness on the six `tests/prd/test_packs_*.py` files: `uv run --directory prd-toolkit pytest -q -n auto <the six files> -rxX` printed `65 passed, 11 xfailed`; with `--runxfail`, T-497.8 printed `KnownFailure: T-497.8 known-failing E-172: symptom seen: a stderr line contains pack service: pack.yaml: toolkit must be a version range`. Root cause: `in_range` raises ValueError for a malformed version (prd-toolkit/scripts/prdlint/packs.py:144) as for a malformed range (packs.py:151), and `load_manifest` catches both as `fits = None` (packs.py:265-266) and reports the pack's `toolkit` (packs.py:268). AC-497.5: "If this toolkit's version (AC-497.3) is not of the form `X.Y.Z` (digits only), the manifest loader shall refuse a manifest whose `toolkit` is well formed with `pack <folder name> cannot check toolkit <toolkit>: this toolkit's version '<version>' (<file>) is not X.Y.Z`, ..., and shall not report the pack's `toolkit` as malformed."
Resolution: T-497.8 [integration], PRD 30.0.0, fixed in c8d5a335
Recurrence of: -

### E-173 A plugin's pack in a folder named service may use the built-in validator
Detected: 2026-12-08, failing test T-497.7 (adoption suite of packs)
Classification: code bug
Confirmed: 2026-12-10, "Confirm the class (form)"
Touches: FR-497
Evidence: prd-tester suite of the packs area at 798193f0 (prd-toolkit/tests/prd/test_packs_*.py):
      uv run --directory prd-toolkit pytest -q -n auto tests/prd -k test_packs_: 10 failed, 75 passed
      T-497.7: fail: a plugin pack in the folder service with validator built-in: stderr was empty and stdout listed
        service 1.0.0 (demo@example)
      AC-497.4 expects: prd_lint: skipped <tmp>/plug/prd-packs/service: pack service: only the service pack may use validator built-in
    The owner's answer to Q-88 (2026-12-08): only the toolkit's own service pack (source prd-toolkit) may use the built-in validator.
Explanation: I ran the packs tests twice. T-497.7 installs a plugin whose pack sits in a folder named service and uses the built-in validator. Lint loaded it and listed it with no refusal, because the code only checks the folder name, not where the pack came from. The PRD says only the toolkit's own service pack may use the built-in validator, your answer to Q-88 on 2026-12-08. The PRD is right and the code is wrong, so this is a code bug and not an invalid requirement.
Diagnosis: Run twice at 6de94816, the integration harness on the six `tests/prd/test_packs_*.py` files: `uv run --directory prd-toolkit pytest -q -n auto <the six files> -rxX` printed `65 passed, 11 xfailed`; with `--runxfail`, T-497.7 printed `KnownFailure: T-497.7 known-failing E-173: symptom seen: a stdout line contains service 1.0.0 (demo@example)`, where AC-497.4 expects the pack refused. Root cause: `load_manifest` (prd-toolkit/scripts/prdlint/packs.py:272) tests only `name != "service"`, the folder name, and never the source, so a pack in any folder named service passes. AC-497.4: "If a pack other than the toolkit's own `service` pack (the folder `service` of the toolkit's own packs folder, loaded under the source `prd-toolkit`) declares a contract type whose `validator` is `built-in`, the manifest loader shall refuse the manifest, after the toolkit checks".
Resolution: T-497.7 [integration], PRD 30.0.0, fixed in c8d5a335
Recurrence of: -

### E-174 One pack named at one version from two sources gets no pack-resolves finding
Detected: 2026-12-08, failing test T-500.9 (adoption suite of packs)
Classification: code bug
Confirmed: 2026-12-10, "Confirm the class (form)"
Touches: FR-500
Evidence: prd-tester suite of the packs area at 798193f0 (prd-toolkit/tests/prd/test_packs_*.py):
      uv run --directory prd-toolkit pytest -q -n auto tests/prd -k test_packs_: 10 failed, 75 passed
      T-500.9: fail: with section 1 Pack: service 1.0.0 (prd-toolkit) and the Target pack service 1.0.0 (demo@example), the one pack-resolves line was
        docs/prd/orders/features/import.md:3: pack-resolves: pack service 1.0.0 (demo@example) not found; looked in: <tmp>/plug/prd-packs/service/
      AC-500.5 expects: docs/prd/orders/features/import.md:3: pack-resolves: pack service named from prd-toolkit and demo@example; one source per pack
    The owner's answer to Q-90 (2026-12-08): one pack name at one version from two sources is reported.
Explanation: I ran the packs tests twice. T-500.9 names the pack service at version 1.0.0 twice: from the toolkit in section 1, and from a plugin in an area's Target line. Lint tried to resolve each from its own source and reported the plugin copy as not found. It never said the one pack was named from two sources. The PRD says lint reports one pack named from two sources once, and resolves only the first source, your answer to Q-90 on 2026-12-08. The PRD is right and the code is wrong, so this is a code bug and not an invalid requirement.
Diagnosis: Run twice at 6de94816, the integration harness on the six `tests/prd/test_packs_*.py` files: `uv run --directory prd-toolkit pytest -q -n auto <the six files> -rxX` printed `65 passed, 11 xfailed`; with `--runxfail`, T-500.9 printed `KnownFailure: T-500.9 known-failing E-174: symptom seen: a stdout line contains pack service 1.0.0 (demo@example) not found`, where AC-500.5 expects `pack service named from prd-toolkit and demo@example; one source per pack`. Root cause: `pack_resolves` (prd-toolkit/scripts/prdlint/rules/packs.py:19-30) groups the named refs by name and version only; it never compares their sources, so each ref resolves from its own source. AC-500.5: "If one pack name is named at one version from more than one source, the lint command shall report `pack-resolves` once, at the first naming line whose source differs from the first one named, with `pack <name> named from <sources>; one source per pack`, ...; and shall not resolve the entries from a source other than the first."
Resolution: T-500.9 [integration], PRD 30.0.0, fixed in c8d5a335
Recurrence of: -

### E-175 platform-word warns on a user journey's title
Detected: 2026-12-08, failing test T-505.6 (adoption suite of packs)
Classification: code bug
Confirmed: 2026-12-10, "Confirm the class (form)"
Touches: FR-505
Evidence: prd-tester suite of the packs area at 798193f0 (prd-toolkit/tests/prd/test_packs_*.py):
      uv run --directory prd-toolkit pytest -q -n auto tests/prd -k test_packs_: 10 failed, 75 passed
      T-505.6: fail: with vocabulary [Rep], the platform-word lines held, beside the two expected AC lines,
        docs/prd/orders/features/api.md:3: warn: platform-word: UJ-01 names 'Rep', a word of pack leaf: move it to a contract, a Harness slot or the area's Target
      AC-505.6 expects no platform-word finding for a UJ block's title.
    The owner's answer to Q-85 (2026-12-08): check FR and NFR titles only.
Explanation: I ran the packs tests twice. T-505.6 gives a pack the vocabulary word Rep and a user journey whose title uses it. Lint reported a platform-word finding on the journey's title. The PRD says lint reports no platform-word finding for a user journey's title (only requirement titles and ACs are checked), your answer to Q-85 on 2026-12-08. The PRD is right and the code is wrong, so this is a code bug and not an invalid requirement.
Diagnosis: Run twice at 6de94816, the integration harness on the six `tests/prd/test_packs_*.py` files: `uv run --directory prd-toolkit pytest -q -n auto <the six files> -rxX` printed `65 passed, 11 xfailed`; with `--runxfail`, T-505.6 printed `KnownFailure: T-505.6 known-failing E-175: symptom seen: a stdout line contains platform-word: UJ-01 names 'Rep'`. Root cause: `platform_word` (prd-toolkit/scripts/prdlint/rules/packs.py:48) adds every live block's title to the items it checks, UJ blocks included. AC-505.6: "The lint command shall report no `platform-word` finding for a UJ block's title."
Resolution: T-505.6 [integration], PRD 30.0.0, fixed in c8d5a335
Recurrence of: -

### E-176 platform-word warns on a vocabulary word inside a code span
Detected: 2026-12-08, failing test T-505.7 (adoption suite of packs)
Classification: code bug
Confirmed: 2026-12-10, "Confirm the class (form)"
Touches: FR-505
Evidence: prd-tester suite of the packs area at 798193f0 (prd-toolkit/tests/prd/test_packs_*.py):
      uv run --directory prd-toolkit pytest -q -n auto tests/prd -k test_packs_: 10 failed, 75 passed
      T-505.7: fail: with vocabulary [getOrder], the platform-word lines held, beside the expected nfr.md:6 line,
        docs/prd/orders/features/api.md:14: warn: platform-word: AC-002.1 names 'getOrder', a word of pack leaf: move it to a contract, a Harness slot or the area's Target
      AC-002.1 names getOrder only inside the code span `op:getOrder`; AC-505.7 expects no finding there.
    The owner's answer to Q-86 (2026-12-08): a word inside backticks does not warn.
Explanation: I ran the packs tests twice. T-505.7 gives a pack the vocabulary word getOrder and an AC that uses it only inside backticks, as the name of a contract operation. Lint reported a platform-word finding on that AC. The PRD says a word inside a code span is not checked, since it already names a contract item, your answer to Q-86 on 2026-12-08. The PRD is right and the code is wrong, so this is a code bug and not an invalid requirement.
Diagnosis: Run twice at 6de94816, the integration harness on the six `tests/prd/test_packs_*.py` files: `uv run --directory prd-toolkit pytest -q -n auto <the six files> -rxX` printed `65 passed, 11 xfailed`; with `--runxfail`, T-505.7 printed `KnownFailure: T-505.7 known-failing E-176: symptom seen: a stdout line contains api.md:14: warn: platform-word: AC-002.1 names 'getOrder'`, where AC-002.1 names it only in the code span `op:getOrder`. Root cause: `platform_word` (prd-toolkit/scripts/prdlint/rules/packs.py:52) searches the whole title or AC text, code spans included. AC-505.7: "The lint command shall not find a vocabulary entry inside a code span of a title or an AC, a code span being the text from a backtick to the next backtick."
Resolution: T-505.7 [integration], PRD 30.0.0, fixed in c8d5a335
Recurrence of: -

### E-177 A language table whose language key differs from its file name loads and applies
Detected: 2026-12-08, failing test T-507.7 (adoption suite of packs)
Classification: code bug
Confirmed: 2026-12-10, "Confirm the class (form)"
Touches: FR-507
Evidence: prd-tester suite of the packs area at 798193f0 (prd-toolkit/tests/prd/test_packs_*.py):
      uv run --directory prd-toolkit pytest -q -n auto tests/prd -k test_packs_: 10 failed, 75 passed
      T-507.7: fail: a pack table fr.yaml holding language: de loaded and applied: stdout held no line
        docs/prd/orders/prd.md:8: language-table: language table <tmp>/plug/prd-packs/leaf/languages/fr.yaml: language 'de' does not match the file name
      and held 8 ac-ears lines from that table, where AC-507.3 and AC-506.3 expect none.
    The owner's answer to Q-87 (2026-12-08): report a mismatch as language-table.
Explanation: I ran the packs tests twice. T-507.7 ships a pack language table in a file named fr.yaml that says inside it that its language is de. Lint loaded the table and applied its rules, and reported no fault with it. The PRD says such a table is reported as a language-table finding and is not used, your answer to Q-87 on 2026-12-08. The PRD is right and the code is wrong, so this is a code bug and not an invalid requirement.
Diagnosis: Run twice at 6de94816, the integration harness on the six `tests/prd/test_packs_*.py` files: `uv run --directory prd-toolkit pytest -q -n auto <the six files> -rxX` printed `65 passed, 11 xfailed`; with `--runxfail`, T-507.7 printed `KnownFailure: T-507.7 known-failing E-177: symptom seen: no stdout line contains does not match the file name`. Root cause: `load` (prd-toolkit/scripts/prdlint/languages.py:84-89) builds the table from any file named `<code>.yaml` without comparing its `language` value to `<code>`. AC-507.3: "If the table file AC-506.1 finds holds a `language` value other than the code its file name gives (`<code>.yaml`), the lint command shall report `language-table` as AC-507.1 places it, with `language table <path>: language '<value>' does not match the file name`, and the table cannot be used (AC-506.3)."
Resolution: T-507.7 [integration], PRD 30.0.0, fixed in c8d5a335
Recurrence of: -

### E-178 The built-in validator refusal says the service pack, not the toolkit's own service pack
Detected: 2026-12-09, failing test T-497.6 (adoption suite of packs)
Classification: code bug
Confirmed: 2026-12-10, "Confirm the class (form)"
Touches: FR-497
Evidence: prd-tester suite of the packs area (round 3, at 01c0d086 plus the uncommitted packs tests):
      uv run --directory prd-toolkit pytest -q -n auto tests/prd -k test_packs_ -rA: 1 failed, 74 passed, 10 xfailed
      T-497.6: fail: stderr line 1 was
        prd_lint: skipped <tmp>/plug/prd-packs/z1: pack z1: only the service pack may use validator built-in
      AC-497.4 expects: prd_lint: skipped <tmp>/plug/prd-packs/z1: pack z1: only the toolkit's own service pack may use validator built-in
    The owner's wording for AC-497.4 (2026-12-08): the refusal names the toolkit's own service pack.
Explanation: I ran the packs tests twice. T-497.6 loads a plugin pack that uses the built-in validator. It was refused, as it should be, but the message said only the service pack may use it. The PRD gives the wording as only the toolkit's own service pack, so a reader knows a plugin's pack named service does not count; that is your wording of 2026-12-08. The PRD is right and the code is wrong, so this is a code bug and not an invalid requirement.
Diagnosis: Run twice at 6de94816, the integration harness on the six `tests/prd/test_packs_*.py` files: `uv run --directory prd-toolkit pytest -q -n auto <the six files> -rxX` printed `65 passed, 11 xfailed`; with `--runxfail`, T-497.6 printed `KnownFailure: T-497.6 known-failing E-178: symptom seen: a stderr line contains pack z1: only the service pack may use validator built-in`. Root cause: the refusal text in `load_manifest` (prd-toolkit/scripts/prdlint/packs.py:273) predates the AC's wording. AC-497.4: "the manifest loader shall refuse the manifest, after the toolkit checks, with `pack <folder name>: only the toolkit's own service pack may use validator built-in`." The same condition (packs.py:272) is E-173's.
Resolution: T-497.6 [integration], PRD 30.0.0, fixed in c8d5a335
Recurrence of: -

### E-179 site_docs.py --check reports no help-catalogue entry for the prd_lint packs contract items
Detected: 2026-12-09, failing tests T-315.1, T-315.2, T-341.4, T-342.2 (ci-local)
Classification: code bug
Confirmed: 2026-12-10, "Confirm the class (form)"
Touches: FR-315, FR-341, FR-342
Evidence: ci-local test-integration on 1eccbcee (prd/adopt-packs, after the packs area's adoption):
    FAILED tests/prd/test_site_docs_check.py::test_check_names_missing_and_differing_pages[D0-DW]
    FAILED tests/prd/test_site_docs_stale.py::test_check_names_stale_pages[D0-DW]
    FAILED tests/prd/test_site_docs_check.py::test_check_after_write_is_clean[D0-DW]
    FAILED tests/prd/test_site_docs_coverage.py::test_repository_sources_give_no_coverage_finding[D0]
    ci-local: test-integration fail
    site_docs.py --check stdout in each:
    coverage: lint: prd_lint.output: no text for 'skipped_pack'
    coverage: prd_lint.packs_findings: covered by no entry
Explanation: I ran the toolkit's three site-docs test files after the packs area was written into the PRD. Four tests failed: the docs-site check printed two coverage lines, one for the new lint message that names a pack it skipped, which the help text says nothing about, and one for the new group of pack findings, which no help entry covers. The PRD says the repository's own sources give no such finding, so that adding a command item without its help text is caught. That is what happened: the PRD is right and the help catalogue is missing the text, so this is a code bug (the catalogue is code of the help area), not an invalid requirement, which would mean the rule itself is wrong. It is the same gap E-167 had for publish, now for packs.
Diagnosis: reproduced at 3e5ea749: `uv run --directory prd-toolkit pytest -q -n auto tests/prd/test_site_docs_check.py tests/prd/test_site_docs_stale.py tests/prd/test_site_docs_coverage.py` printed `4 failed, 4 passed`; `site_docs.py --site <tmp>/site --check` printed `coverage: lint: prd_lint.output: no text for 'skipped_pack'` and `coverage: prd_lint.packs_findings: covered by no entry`. AC-341.4: `The repository's own sources shall give no finding of this block, so that --check, run against a site whose pages the script has just written, prints no coverage: line and the toolkit's own tests fail when a cli.yaml key, a rule or a setting is added without its text.` Root cause: the packs extraction (3d9ca010) gave contracts/cli.yaml's `prd_lint.output` the key `skipped_pack` and added the item `prd_lint.packs_findings`; the help catalogue's `lint` entry (prd-toolkit/references/help/commands.yaml) lists no `prd_lint.packs_findings` in `covers`, and its `outputs` mapping holds no `skipped_pack`. The catalogue is the help area's (Boundary `prd-toolkit/references/help/**`).
Resolution: T-341.4 [integration], PRD 26.2.1, fixed in d8891a084d3d439f88c9978e3e9576c21719ee59
Recurrence of: E-167

### E-180 A tester's `cd <repo> && uv run … pytest …` passes the guard, which AC-333.3 should refuse
Detected: 2026-12-10, user report (/prd-toolkit:prd-error), from the review notes of PR #132
Classification: not a defect
Confirmed: 2026-12-10, "confirm not a defect"
Touches: FR-333, FR-323
URL: https://github.com/PRDAnvil/prd-toolkit/pull/132
Evidence: PR #132 (fix(tester-guard): close three redirection escapes), Review notes:
  "Lead not yet recorded: a tester saw the guard allow `cd <repo> && uv run … pytest …`, which AC-333.3 should refuse. It needs its own entry."
Explanation: I gave the tester guard, on its own, the call the report describes: a prd-tester Bash call `cd <repo> && uv run --directory prd-toolkit pytest -q -n auto tests/prd`, and the same with `;`, a new line, a leading space, a quoted or escaped `cd`, `CD` and `builtin cd` in place of `&&`. Every one was refused, with the message that names where the tester may run, both from this repository's copy of the guard and from the installed 0.8.35 plugin's. The plain `uv run … pytest …` with no `cd` was allowed. The PRD says a segment whose first word is `cd` is refused, even when it starts a harness command, so the guard does what the PRD says and the PRD is right: not a defect, not a code bug. The same call passed only when the hook input did not name the tester (no agent type, or another agent's), which the PRD says should pass: the guard checks only the tester's calls. So the call the report saw allowed most likely was not seen as the tester's, or ran in a session where the plugin's hook was not loaded. If you have that call's transcript or know which session ran it, that would reopen this entry with a run that shows it.
Diagnosis: not a defect: AC-333.3 "If a segment holds any of the following, the guard shall refuse with run: … or a first word that is `cd`, `env`, `sh`, `bash`, `zsh`, `eval` or `exec`, even when it starts a Levels harness command." Probe in a scratch clone of 67936f9 (`python3 <tmp>/probe.py <tmp>/repo`), the hook input `{"agent_type": "prd-tester" (and "prd-toolkit:prd-tester"), "hook_event_name": "PreToolUse", "tool_name": "Bash", "tool_input": {"command": …}, "cwd": <repo>, "scratchpad_dir": <scratch>, "session_id": "probe1"}` piped to `prd-toolkit/scripts/prd_tester_guard.py`: for `cd <repo> && uv run --directory prd-toolkit pytest -q -n auto tests/prd`, the same with a test file, with `;`, a new line, a leading space, `'cd'`, `\cd`, `CD` and `builtin cd`, AC-333.3 expects a refusal with run, and each printed `exit=2` `prd-tester may only run under: <scratch>, <repo>/prd-toolkit/tests …`; `uv run --directory prd-toolkit pytest -q -n auto tests/prd` alone printed `exit=0` and nothing. The installed 0.8.35 plugin guard (`scripts/prd_tester_guard.py`, the one hooks.json runs) printed `exit=2` and the same message for `agent_type` `prd-toolkit:prd-tester`, and `exit=0` with nothing for no `agent_type` and for `general-purpose`, as AC-323.1 says ("When the guard reads on stdin a JSON object whose `agent_type` is absent, is not a string, or is a string that neither equals `prd-tester` nor ends with `:prd-tester` … it shall print nothing on stdout or stderr and exit 0"). `SHELLS` has held `cd` since 3dbdce7c (0.2). Not reproduced as reported: the allowed call most likely reached the guard with no tester `agent_type`, or ran where the plugin hook was not loaded; its transcript would reopen the entry.
Resolution: not a defect: a prd-tester Bash call that starts with `cd`, in every form tried, is refused with run, as AC-333.3 says: "If a segment holds any of the following, the guard shall refuse with run: … or a first word that is `cd`, `env`, `sh`, `bash`, `zsh`, `eval` or `exec`, even when it starts a Levels harness command."; the call passes only when the hook input names no tester, as AC-323.1 says
Recurrence of: -

### E-181 An adoption adds contract items with no help-catalogue text, so site_docs.py --check fails on every adoption branch
Detected: 2026-12-10, user report (/prd-toolkit:prd-error), from E-126, E-131, E-138, E-144, E-167 and E-179
Classification: code bug
Confirmed: 2026-12-10, "Confirm the class (form)"
Touches: FR-315, FR-341, FR-342
Evidence: Owner's report: six adoptions running (errors, judge, deploy, links, publish, packs) added contract items to cli.yaml with no help-catalogue text.
  site_docs.py --check then failed on each adoption branch, and each needed a regression patch and a --fixes build before it could merge:
  E-126 (errors, PRD 20.1.1), E-131 (judge), E-138 (deploy, 20.2.1), E-144 (links, 20.5.1), E-167 (publish, 26.1.1), E-179 (packs, 26.2.1).
  The adoption procedure (adopting-prds skill) neither writes the catalogue text for the contract items it adds nor checks for it before the suite.
Explanation: I took the packs adoption's branch at its suite commit, just before E-179 was recorded, and ran the site-docs coverage test there. It failed: the check found two new contract items from the packs adoption that the help catalogue has no text for. That is the same failure as E-126, E-131, E-138, E-144 and E-167. The site-docs check is right: the PRD says it reports exactly these. The trouble is when it is found. The adoption procedure runs only the area's own tests and the trace before asking for approval, while its last step says CI then gates every merge on all the build-gate test levels. So the coverage test, which belongs to another area, first runs after the approval, and every adoption that adds contract items reaches approval with a failure in it. The procedure cannot write the catalogue text itself: the catalogue belongs to the help area, which is adopted, and an adoption changes no code. What it can do is run the build-gate levels before approval and record each failure as an entry with a known-failing case. Do you want the adoption to run every build-gate level before it asks for approval, so a failure in another area's tests is found and recorded first? Or keep it as it is, with the area's own suite and the trace only, and find such failures after approval? The first makes this a code bug in the adoption procedure, fixed there. The second makes it not a defect.
Diagnosis: Run: in a scratch clone at 1eccbcee (the packs adoption's characterization-suite commit, the parent of 3e5ea749 `docs(prd): record E-179`), `uv run --directory prd-toolkit pytest -q -n auto tests/prd/test_site_docs_coverage.py`: AC-341.1/AC-341.2 expect `exit 0` and no coverage line for a catalogue that covers every cli.yaml item; it printed `1 failed, 3 passed`, `test_repository_sources_give_no_coverage_finding[D0]` with `exit=1` and stdout `coverage: lint: prd_lint.output: no text for 'skipped_pack'` and `coverage: prd_lint.packs_findings: covered by no entry`, the cli.yaml items the packs extraction added. The site-docs check does what FR-341 says; the fault is in prd-toolkit/skills/adopting-prds/SKILL.md, a path of the area adopting-prds (not started), so no adopted Boundary covers it. Its own account, step 5: "CI then gates every merge on lint, trace, the standards rows and the build-gate levels." Its steps before the approval run only the area's suite (Mode: suite on the area's T-ids) and step 3 trace, and step 4 shows "the gates, the suite's RESULTS, the trace result" and commits; no step runs the build-gate levels, so a test of another area that the extraction's contract additions break (T-341.4, integration, build gate) first runs in the full run or CI after the approval commit. Six adoptions running hit it: E-126 (errors), E-131 (judge), E-138 (deploy), E-144 (links), E-167 (publish), E-179 (packs), each fixed after approval by a regression patch and a --fixes build. The skill cannot write the help-catalogue text itself: it lies in the adopted help area (prd-toolkit/references/help/**), and an adoption changes no code. Fix route if confirmed (code no area covers): a failing unit test in prd-toolkit/tests/test_adopting_skill.py that the closing steps run every build-gate level before step 4 and record each failure as an entry, then the skill text.
Resolution: fixed in da6a94c8594433194320d3ee970cc776c57735b9, red run prd-toolkit/tests/test_adopting_build_levels.py [unit]
Recurrence of: E-179

### E-182 prd error replay cannot prove a fix whose un-mark commit held a test misread that a later suite round fixed: the proof commit is the misread one
Detected: 2026-12-10, user report (/prd-toolkit:prd-error), from Incise E-028
Classification: invalid requirement
Confirmed: 2026-12-11, "yes, confirm E-182 as an invalid requirement"
Touches: FR-076
Evidence: Incise, E-028, a --fixes build on branch prd/e-028, prd-toolkit 0.8.35 vendored.
  Commits on the proof path, oldest first:
    008395d fix(formatter): the fix (resolve --commit 008395d)
    2eafac1 test(formatter): T-055.1, T-055.3 from the PRD (T-055.3 un-marked; the write round also rewrote T-055.1 to compare a Set<String> as an ordered list, a misread)
    aff6163 test(formatter): T-055.1 matches the PRD (the Misread: suite round put the Set comparison back)
    01db873 docs(prd): T-055.3 no longer known-failing (Refs: FR-055, E-028; removes the case's known-failing and symptom lines)
    68c384d docs(prd): FR-055 verified
  prd error resolve docs/prd/incise E-028 --t T-055.3 --version 2.0.0 --commit 008395d printed: E-028 resolved code bug
  prd error replay docs/prd/incise E-028 printed: E-028: T-055.3 fails on 008395d: InciseIntegrationTests/CLIFormatterPRDTests.swift
  prd-error-exit=1
  --json runs: before d16b77c argument CLIFormatterPRDTests exit 65; after 008395d argument CLIFormatterPRDTests exit 65
  Probe (scratch clone at 008395d with 2eafac1's InciseIntegrationTests): T-055.3 passed; T-055.1 failed:
    XCTAssertEqual failed: [["c", "h", "cxx", "m", "cpp", "mm", "cc"], ...] is not equal to [["c", "h", "cpp", "cc", "cxx", "m", "mm"], ...]
  The suite round at aff6163 passed T-055.1 to T-055.4, and the full run passed (integration 420, 0 failures).
  errors.md restored with git restore; E-028 stays confirmed.
Explanation: What was run: a scratch repository built with the replay test fixtures, in the order the report gives: the fix, then a tester round that un-marks the regression test and, in the same test file, writes another requirement's test wrong (it compares a set as an ordered list), then a later round that puts that other test right, then the build's removal of the known-failing line, then the resolve. The replay was run on it, and on a control without the wrong test. What it printed: the control proves the fix; the reported shape prints that the test fails on the fix commit, exit 1, though the fix is right and the full test run passed. What the PRD says: the replay takes its tests from the proof commit, which is the first commit where the regression test is un-marked, unless a correction of the regression test's own test case came later; and it runs every test in a file that cites the requirement. So it takes the tests as they were before the later round put the other test right, and that wrong test fails the file. The code does exactly this, so this is not a code bug: the rule is what stops a correct fix being proven. It is the same kind of fault as E-112, where a later correction of the test case itself was the cause; here the correction is of another test in the same file. Your call: do you want the replay to prove a fix with the cited test file as a later round on the way to the resolve put it right, or only with the file as it stood when the regression test was first un-marked? The first makes it an invalid requirement, fixed in FR-076 and then the code, alongside E-132; the second makes it not a defect, and such an entry cannot be closed by a replay.
Diagnosis: Root cause: `_proof_commit` (prd-toolkit/scripts/prdlint/errorreplay.py:311-347) returns the first test rewrite after the last case correction, else the first un-marked commit on the proof path. `_Cases` (:270-308) drops the `known-failing` and `symptom` keys before it compares cases, so the build's removal commit (01db873 in the report) is no case correction, as the PRD says. With no case correction, the proof commit is the first un-marked one (2eafac1), whose cited file still holds the other T-id's misread; the suite round's fix of it (aff6163) is never used. AC-076.1: "the error command shall take as the cited files each file under a test root, in the proof commit's tree, whose text cites the T-id, and shall make one run per cited file". FR-076 edge cases: "a case correction with no test rewrite after it leaves the proof commit at the first un-marked one, whose test fails on `<sha>` → AC-076.3" and "the build's removal of the case's `known-failing:` and `symptom:` lines, after the rewrite, is no case correction". The PRD names no proof commit after a suite round that corrects another test in a cited file. Probe (scratch clone of 2001debb, the replay fixture steps R0, RKM, RF, then an un-mark commit whose tests/test_total.py cites T-006.1 and T-007.1 with the T-007.1 check `["c", "h", "cpp"] == ["h", "c", "cpp"]`, then a commit that makes it `{"c", "h", "cpp"} == {"h", "c", "cpp"}`, then RKD and RE), run once: `uv run -q python probe_e182.py`. Control without the misread printed `E-001: T-006.1 fails on 304c446^ and passes on 304c446`, exit 0. The reported shape is expected by the report to print `E-001: T-006.1 fails on 091ad80^ and passes on 091ad80`; it printed `E-001: T-006.1 fails on 091ad80: tests/test_total.py`, exit 1.
Resolution: T-076.15 [integration], PRD 31.0.0, fixed in fd563d0e
Recurrence of: E-112

### E-183 The tester guard refuses a harness command's test name argument as a path not under a test root, where testing.md gives the One test argument form `name`
Detected: 2026-12-10, user report (/prd-toolkit:prd-error), from Incise E-027 and E-028 tester rounds
Classification: invalid requirement
Confirmed: 2026-12-12, "yes, confirm E-183 as an invalid requirement"
Touches: FR-335, FR-353
Evidence: Incise, prd-toolkit 0.8.35 vendored, prd-tester suite and write rounds (E-027, E-028 builds, 2026-12-10).
  Incise testing.md Levels row: | integration | `scripts/test.sh integration` | local | build | `scripts/test.sh integration` | name |
  (the One test argument column says `name`: the run takes a test class name, not a path)
  The tester ran: scripts/test.sh integration CLIFormatterPRDTests
  The guard refused it: CLIFormatterPRDTests is not under a test root
  Tester report: Lifecycle says a second argument to scripts/test.sh integration runs one class or one test, but the guard refused CLIFormatterPRDTests. I ran the whole level instead: scripts/test.sh integration.
  The same refusal came in every tester round of both builds; each fell back to the whole level (420 tests, about 30 s, plus the build).
  prd error replay runs the same level with a name argument (AC-353.2): CLIFormatterPRDTests, so the replay may run it but the tester may not.
Explanation: I built a small repository in a scratch folder with a test level set up as in the report: its harness command is scripts/test.sh integration, and its One test argument is name, so a single test is picked by its class name, not by a file path. I ran the tester guard on three commands, as the tester. The whole level was allowed. The level with a file path under the test folder was allowed. The level with the class name CLIFormatterPRDTests was refused with "CLIFormatterPRDTests is not under a test root". The PRD says (AC-335.5) that any word after a harness command that does not start with a dash is a path, and must lie in a test folder, so the guard does what that line says. But another line (AC-353.2) says the replay runs one test of such a level by its name, so the PRD lets the replay run what it forbids the tester to run, and each tester round falls back to the whole level (about 420 tests plus the build in the report). I propose invalid requirement, because the code is right to the letter and the line is what is wrong; a code bug would mean the guard breaks a line, which it does not, and not a defect would mean the tester should keep running whole levels. My suggestion for the fix: allow a word after the harness command when that level takes a name and the word is the name of a test file under a test folder, the same naming the replay uses, so nothing outside the test folders can be named. Do you want the tester to run one test by name on a level whose One test argument is name (invalid requirement, an FR-335 change), or the guard to keep refusing names so the tester runs the whole level (not a defect)?
Diagnosis: AC-335.5 says "If a path word does not lie in a write root, the guard shall refuse with write and the reason `<word> is not under a test root`, where `<word>` is the word as written, its `::` part included. A path word is one of these: a word that does not start with `-`, or the word `-`; ..." and AC-335.1 takes the harness commands from the second cell of the Levels table only, so FR-335 never reads the One test argument column. AC-353.2 says "When a level's argument form is `name`, the error command shall give each run of a cited file (AC-076.1) the file's name as its one argument". Probe in a scratch clone at main 8087651c, `uv run -q python probe_e183.py` from prd-toolkit/: status_next_support N0, the integration row set to `| integration | `scripts/test.sh integration` | local | build | `scripts/test.sh integration` | name |` (One test and One test argument columns added), then prd_tester_guard.py run as prd-tester (PreToolUse, cwd the repository). `scripts/test.sh integration`: exit 0, nothing printed. `scripts/test.sh integration CLIFormatterPRDTests`: exit 2, stderr `prd-tester may only write under: <scratch>, <repo>/tests (prd_tester_guard: CLIFormatterPRDTests is not under a test root)`. `scripts/test.sh integration tests/CLIFormatterPRDTests.swift`: exit 0. So the guard does what AC-335.5 says, and the source project's One test argument form name, which FR-353 gives the replay, has no counterpart in FR-335: the tester cannot run what the replay runs. The fix is an FR-335 change: after a harness command whose level has the argument form name (AC-353.1), a word that is the AC-353.2 name of a file under a test root passes.
Resolution: T-335.8 [integration], PRD CH-013, fixed in e777b8fc
Recurrence of: -

### E-184 The tester guard blocks a prd-tester suite agent's Read of its own background run's `tasks/<id>.output` file again under 0.8.35, after the E-127 fix
Detected: 2026-12-11, prd-tester suite report, --fixes E-168 to E-178 build (packs)
Classification: environment
Confirmed: 2026-12-11, "Confirm the class (form)"
Touches: FR-331
Evidence: prd-tester suite report, Mode: suite, --fixes E-168 to E-178 build (packs), prd-toolkit 0.8.35 installed (path's user and project parts redacted):
    QUESTIONS
    - The guard blocked my Read of the background run's output file, `/private/tmp/claude-<uid>/<project>/<session>/tasks/<id>.output`. Its allowed reads are the PRD folder, the scratchpad, `prd-toolkit/tests` and `.prd-toolkit/packs`, and this session's tasks folder is outside all of them, although rule 7 says the guard allows an `<id>.output` file there. The background run exited 0, but I could not see which test did what. I waited for it to end, then ran the same Levels command in the foreground with a 600000 ms timeout. Either the guard or rule 7 needs a fix.
  Session scratchpad of the same session: /private/tmp/claude-<uid>/s/<n>/scratchpad (a sibling of the <project> folder, not its parent), the layout E-127 fixed.
Explanation: I ran the tester guard on its own, in a throwaway copy of the repository, with the exact request the tester made: a read of its own background test run's output, in this session's real folder layout and with this session's own id. The guard installed on this machine, prd-toolkit 0.8.35, refused it with the same message the tester saw. The guard on main, given the same request, allowed it. The PRD has said since version 27.0.0 that the tester may read its own background output wherever Claude Code keeps it, matched by the session's id (the E-127 fix). That fix reached main two days after 0.8.35 was released, and no release since carries it. So the PRD and the code on main agree, and the only thing wrong is that this machine runs an older release. That makes it an environment problem, not a code bug, because there is nothing left to fix in the code, and not an invalid requirement, because the PRD already says the right thing. It closes once a release that carries the E-127 fix is installed: the next plugin version bump (0.8.36), which this branch and the packs branch both need under practice P-05.
Diagnosis: Reproduced against the guard alone, in a scratch clone of f1777964 (main 92301683 plus this entry). A hook input for `prd-toolkit:prd-tester`, Read of `/private/tmp/claude-<uid>/<project>/<session id>/tasks/bdnps9f02.output`, its `session_id` `<session id>` and `scratchpad_dir` `/private/tmp/claude-<uid>/s/<n>/scratchpad` (the layout E-127 names). Run 1, the installed guard: `python3 ~/.claude/plugins/cache/prdanvil/prd-toolkit/0.8.35/scripts/prd_tester_guard.py` exits 2 with `prd-tester may only read under:` the PRD folder, the scratchpad, `prd-toolkit/tests` and `.prd-toolkit/packs`, the message in the evidence; AC-331.3 expects exit 0. Run 2, main's guard: `python3 prd-toolkit/scripts/prd_tester_guard.py` with the same input exits 0, as AC-331.3 says. AC-331.3: "Where a tester's hook input has a `session_id` that matches `^[A-Za-z0-9][A-Za-z0-9_-]*$`, whether or not it names a scratchpad, the guard shall allow a Read when three things hold." Root cause: the 0.8.35 guard's `can_read_task_output` returns False whenever `self.scratch` is set and the scratchpad has no sibling `tasks` (the pre-E-127 AC-331.4); E-127's fix a1fd7c72 (2026-12-09, PRD 27.0.0) is on main but not in 0.8.35 (release merge 06707c1e, 2026-12-07; `git merge-base --is-ancestor a1fd7c72 06707c1e` exits 1), and `prd-toolkit/.claude-plugin/plugin.json` on main still says 0.8.35, so no installed plugin has it. Same symptom and Touches as resolved E-127, whose fix holds on main.
Resolution: -, PRD 29.0.0, CI run https://github.com/PRDAnvil/prd-toolkit/actions/runs/48817971703
Recurrence of: E-127

### E-185 prd error replay cannot prove a fix when a later patch corrected another case in the regression test's file: the proof commit holds that case's stale test, and the whole file runs
Detected: 2026-12-11, user report (/prd-toolkit:prd-error), from Incise E-021
Classification: invalid requirement
Confirmed: 2026-12-11, "yes, confirm E-185 as an invalid requirement"
Touches: FR-076
Evidence: Incise, E-021 (regression T-id T-051.5), a --fixes build on branch prd/e-021, prd-toolkit 0.8.35 vendored.
    Commits on the proof path, oldest first:
      65a0b5a the fix (resolve --commit 65a0b5a)
      0075148 test(formatter): T-051.5 un-marked; same file FormatterManagerPRDTests.swift also holds T-052.2 and T-052.4, known-failing on E-022, whose symptom quotes "Prettier returned empty result", which the E-021 fix removes
      21b0039 docs(prd): T-051.5 no longer known-failing (Refs: FR-051, E-021)
      b52cb98 docs(prd): approve 2.0.1, a patch that rewords the E-022 symptom of T-052.2 and T-052.4 (Refs: FR-052, E-021)
      ba8199a test(formatter): T-052.2 and T-052.4 rewritten to the new symptom, same file
    The fix build then closed clean (integration 420, 0 failures); FR-051 reached verified in a later build.
    prd error resolve docs/prd/incise E-021 --t T-051.5 --version 2.0.1 --commit 65a0b5a printed: E-021 resolved code bug
    prd error replay docs/prd/incise E-021 printed: E-021: T-051.5 fails on 65a0b5a: InciseIntegrationTests/FormatterManagerPRDTests.swift
    prd-error-exit=1
    errorreplay._proof_commit(…, "65a0b5a", HEAD, roots, "T-051.5", "E-021") returns 0075148: _Cases compares only T-051.5's own case, which no commit changed (known-failing and symptom are left out), so ba8199a, a later rewrite of the same file, is never the proof.
    Probe (scratch clone at 65a0b5a with 0075148's InciseIntegrationTests, scripts/test.sh integration FormatterManagerPRDTests, exit 65):
      test_T051_5_unreadableConfigIsFormatFailed passed
      test_T052_2 and test_T052_4 failed: Expected failure 'known-failing E-022: … "Format failed: Prettier returned empty result" …' but none recorded
    errors.md restored with git restore; E-021 stays confirmed.
Explanation: I rebuilt the reported commit order in a scratch repository: the fix; the un-mark of the regression test, in a file that also holds another case's expected failure which the fix makes stale; two commits that change only the PRD (the removal of the known-failing line and a patch to the other case); and then the rewrite of that other case's test. Run on main and on the E-182 fix commit, the replay printed the same failure: the regression test fails on the fix commit. In a control where the rewrite comes straight after the un-mark, the E-182 fix proves the fix and main does not. The PRD says the proof commit is the first un-marked commit. The E-182 change (31.0.0, not yet merged) moves it on only through the test-only commits right after it, and says any commit that changes code, the PRD folder or the error ledger ends that move. The code does exactly that, so the PRD rule is what stops the proof: an invalid requirement, not a code bug. Do you want the move to go on past commits that change only the PRD folder or the error ledger, so a rewrite after a PRD patch is used and a commit that changes code still ends it? Or should any PRD change keep ending the move? The first makes this an invalid requirement, fixed by changing FR-076, which could join the E-182 change before it merges; the second makes it not a defect.
Diagnosis: Root cause: the proof commit rule of FR-076. On main (30.0.1) the proof commit is `the first commit from the fix on whose tests cite the T-id without tagging it known-failing on the entry`, moved only by a correction of the T-id's own case (E-112); `_proof_commit` in `prd-toolkit/scripts/prdlint/errorreplay.py` does that. The E-182 change (31.0.0 at fd563d0e, unmerged) adds `a test-only commit after the first proof that puts right another T-id's test in a cited file moves the proof commit on to it` and `a commit after the first proof that changes code, the PRD folder or errors.md ends the move`, and its `moves_on` does that. In the report (Incise E-021) the rewrite ba8199a comes after 21b0039 and b52cb98, which change only the PRD folder, so neither rule reaches it. Probe: a scratch case built with `error_replay_support` (R0, RKM, RF; an un-mark whose `tests/test_total.py` cites T-006.1 and T-007.1, the latter tagged `known-failing E-002` and asserting `calc.total([1, 2, 3]) != 6`, which the fix makes false; RKD; a reports.yaml patch with `Refs: FR-007, E-001`; the rewrite of T-007.1's check to `calc.total([]) == 0`, tag kept; RE), run with `uv run -q python probe_e185.py` from prd-toolkit/ of a scratch clone. Expected for a proven fix: `E-001: T-006.1 fails on <fix>^ and passes on <fix>`. Printed on 67b54a9c: `E-001: T-006.1 fails on 1f523bb: tests/test_total.py`, exit 1. On fd563d0e: `E-001: T-006.1 fails on a364064: tests/test_total.py`, exit 1. Control with the rewrite straight after the un-mark: 67b54a9c printed `E-001: T-006.1 fails on f5c9bcb: tests/test_total.py`, exit 1; fd563d0e printed `E-001: T-006.1 fails on cfe5975^ and passes on cfe5975`, exit 0. So fd563d0e does as its 31.0.0 rule says, and that rule ends the move at a PRD-only commit. Same fault as E-112 and E-182: the proof file holds another case's test that a later commit put right.
Resolution: T-076.19 [integration], PRD 33.0.0, fixed in 4ba57179
Recurrence of: E-182

### E-186 prd error replay cannot prove a fix when another T-id's test in the proof commit's test roots does not compile against the fix commit: the whole roots are swapped in, so a fix split over two builder rounds fails replay with the regression test never run
Detected: 2026-12-11, user report (/prd-toolkit:prd-error), from Incise E-022
Classification: invalid requirement
Confirmed: 2026-12-11, "yes, confirm E-186 as an invalid requirement and record the false proof"
Touches: FR-076
Evidence: Incise, E-022 (regression T-ids T-052.2, T-052.4), a --fixes build on branch prd/e-022, prd-toolkit 0.8.37 vendored. The build closed clean (integration 421, 0 failures; FR-052 verified).
      Commits on the proof path, oldest first:
        c22b1fb builder round 1, the fix (resolve --commit c22b1fb); names the new AC-052.4 function statusNotice(forConfig:)
        395adbb tester write: T-052.2 and T-052.4 un-marked; new file PrettierUnsupportedConfigNoticeTests.swift for T-052.5 (a new T-id of the same block) calls PrettierFormatter.unsupportedConfigNotice(configURL:)
        b3b8875 test misread round: that call becomes unsupportedConfigNotice(for:), the PRD's signature
        2f493ce builder round 2 (code bug on T-052.5): the function renamed to unsupportedConfigNotice(for:)
        1719708 docs(prd): T-052.2, T-052.4 no longer known-failing (Refs: FR-052, E-022)
      prd error resolve docs/prd/incise E-022 --t T-052.2 --version 2.1.0 --commit c22b1fb printed: E-022 resolved code bug
      prd error replay docs/prd/incise E-022 printed: E-022: T-052.2 fails on c22b1fb: InciseIntegrationTests/FormatterManagerPRDTests.swift
      prd-error-exit=1
      _proof_commit returns 395adbb (no correction of T-052.2's case on the path; 1719708 edits only known-failing and symptom), and _replace_roots puts every test root of 395adbb on c22b1fb, so the T-052.5 file comes too.
      Probe (scratch clone at c22b1fb with 395adbb's four test roots, scripts/test.sh integration, exit 65):
        PrettierUnsupportedConfigNoticeTests.swift:37:44: error: type 'PrettierFormatter' has no member 'unsupportedConfigNotice' (also :41:44, :44:40)
        the integration bundle does not compile, so T-052.2 never runs
      No single commit proves the fix: the code it needs is split over c22b1fb and 2f493ce, and 2f493ce^ already holds the fix.
      errors.md restored with git restore; E-022 stays confirmed.
Explanation: I rebuilt the reported history in a scratch repository, with a test harness that, like a compiled test bundle, fails when any test file calls a function the code lacks. The history: builder round 1, the fix; the tester's un-mark, adding a test of another requirement that calls a function no round has written yet; a test-only round that renames that call; builder round 2, which adds the function; and the removal of the known-failing line. Resolved with round 1, as reported, the replay printed that the regression test fails on the fix commit, on main and on the E-182 fix alike. Resolved with a merge commit of the whole build, it proved the fix. Resolved with round 2, it also passed, but for the wrong reason: the regression test was already fixed before round 2 and failed there only because the bundle did not compile. The PRD says the replay runs on the fix commit with every test folder replaced, whole, by the proof commit's, and the code does exactly that. A build adds its rounds without merge commits, so until the build's branch is merged, no commit can prove a fix that two builder rounds wrote. That makes this an invalid requirement, not a code bug. Do you want the replay to prove such a fix from the build itself, for example from the commit before its first round to its last round? Or is resolving with the merge commit after the build merges, which works today, enough? The first makes this an invalid requirement, fixed by changing FR-076; the second makes it not a defect.
Diagnosis: Root cause: AC-076.1 runs each cited file `on the tree of <sha>^ and then on the tree of <sha>, each tree in a clone with every test root replaced, whole, by that root of the proof commit's tree`. The proof commit (the first un-marked one, 395adbb in Incise E-022) holds a test of another T-id that calls code only builder round 2 (2f493ce) wrote. Swapped whole onto round 1 (c22b1fb), it breaks a harness that builds every file of the root, so the regression test never runs. A build merges its rounds --ff-only (running-a-build.md step 3), and running-an-error.md step 6 resolves with `the commit of the --fixes build that fixed the code (its merge, or the builder's commit)`. With no merge, no commit spans both rounds. Probe: /private/tmp/claude-502/s/981254312113/scratchpad/probe_e186.py, run with `uv run -q python <probe>` from prd-toolkit/ of a scratch clone. Its tools/one.py exits 65 when any file under tests/ calls a `calc.<name>` the code lacks; the steps are R0, RKM, round 1 calc_fix, an un-mark plus tests/test_notice.py calling `calc.notice_for`, a rename to `calc.notice`, round 2 adding `notice`, RKD, RE. Expected for a proven fix: `E-001: T-006.1 fails on <sha>^ and passes on <sha>`. A, resolved with round 1: on 67b54a9c it printed `E-001: T-006.1 fails on bf2ad11: tests/test_total.py`, exit 1, and on fd563d0e `E-001: T-006.1 fails on 589c863: tests/test_total.py`, exit 1. B, the build on a branch merged --no-ff and resolved with the merge: `E-001: T-006.1 fails on 66f2ef4^ and passes on 66f2ef4`, exit 0 (fd563d0e the same). C, resolved with round 2: `E-001: T-006.1 fails on 7ec8f5f^ and passes on 7ec8f5f`, exit 0 (fd563d0e the same). C is a false proof: on 7ec8f5f^ the T-006.1 fix is already in, and the run fails only on the bundle's missing `calc.notice`. The replay counts any non-zero exit as the red test.
Resolution: T-076.20 [integration], PRD 33.0.0, fixed in 4ba57179
Recurrence of: E-185

### E-187 prd error replay takes any failing run on the commit before the fix as the regression test failing, so a build or compile failure there proves a commit that fixed nothing
Detected: 2026-12-11, found while diagnosing E-186 (/prd-toolkit:prd-error)
Classification: invalid requirement
Confirmed: 2026-12-11, "Please go with your recommendation."
Touches: FR-076
Evidence: Found while diagnosing E-186, with the probe /private/tmp/claude-502/s/981254312113/scratchpad/probe_e186.py (variant C).
  Scratch history: builder round 1 fixes calc.total (T-006.1); the tester's un-mark adds tests/test_notice.py, which calls calc.notice_for;
  a test-only round renames the call to calc.notice; builder round 2 adds calc.notice; the known-failing removal; the resolve.
  The One test tool stands for a compiled test bundle: it exits 65 when any file under tests/ calls a calc.<name> the code lacks.
  Resolution line: T-006.1 [integration], PRD 1.0.0, fixed in 7ec8f5f (builder round 2, which does not touch calc.total).
  prd error replay docs/prd/orders E-001 printed: E-001: T-006.1 fails on 7ec8f5f^ and passes on 7ec8f5f
  exit 0 on 67b54a9c and on fd563d0e alike.
  On 7ec8f5f^ the T-006.1 fix is already in; the run fails there only because the bundle lacks calc.notice (exit 65), not because T-006.1 fails.
Explanation: While diagnosing E-186 I ran a scratch history in which builder round 2 adds only a helper function and leaves the regression test's code as round 1 fixed it. The test harness, like a compiled test bundle, fails when any test file calls a function the code lacks. I resolved the entry with round 2. The replay printed that the regression test fails on the commit before round 2 and passes on round 2, and exited 0, so it took round 2 as the proven fix. But on the commit before round 2 the regression test's fix was already in: that run failed only because the bundle did not compile. The PRD says a run that exits 0 passes and any other exit fails, so the replay does exactly what the PRD says, and the PRD rule is what lets a build failure stand in for the red test. That makes this an invalid requirement, not a code bug. For a missing-test harness (E-139), the PRD put the burden on the harness, but here the harness is right to fail, and a compiled bundle exits the same way for a build failure as for a failing test. Do you want the replay to make sure the red run on the commit before the fix is the regression test failing, and not a build that never ran it? Or should it keep treating any failing exit as the red test? The first makes this an invalid requirement, fixed by changing FR-076; the second makes it not a defect.
Diagnosis: Root cause: the run definition of FR-076: `A run that exits 0 **passes**; one that exits with any other code **fails**`, with AC-076.2 `When at least one cited file fails on <sha>^ and every cited file passes on <sha>, the error command shall print ... fails on <sha>^ and passes on <sha> and exit 0`. Any non-zero exit on `<sha>^` counts as the red test, including a harness that stops before the test runs because, with the proof commit's test roots swapped in whole (AC-076.1), another test file calls code `<sha>^` lacks. Run: /private/tmp/claude-502/s/981254312113/scratchpad/probe_e186.py variant C, `uv run -q python <probe>` from prd-toolkit/ of a scratch clone. Its tools/one.py exits 65 when a file under tests/ calls a `calc.<name>` the code lacks; round 1 fixes `calc.total`; round 2 (7ec8f5f) adds only `calc.notice`; the Resolution line names 7ec8f5f. Expected: no proof, since 7ec8f5f did not fix T-006.1, so `E-001: T-006.1 passes on 7ec8f5f^; 7ec8f5f did not turn it green`. Printed, on 67b54a9c and on fd563d0e alike: `E-001: T-006.1 fails on 7ec8f5f^ and passes on 7ec8f5f`, exit 0. On 7ec8f5f^ the run exits 65 on the missing `calc.notice`, not on T-006.1. Related: E-139 (a run that selects no test counts as a pass) and E-186 (the whole-root swap).
Resolution: T-076.21 [integration], PRD 33.0.0, fixed in 4ba57179
Recurrence of: -

### E-188 prd error replay cannot prove the fix of an entry whose symptom is a hang: the regression test, un-skipped in the proof commit, never ends on fix^, and the replay reports its own timeout as a finding instead of the red run
Detected: 2026-12-11, user report (/prd-toolkit:prd-error), from Incise E-031
Classification: not a defect
Confirmed: 2026-12-12, "yes, confirm E-188 as not a defect"
Touches: FR-076, FR-078
Evidence: Incise, E-031 (regression T-id T-109.10, symptom: Replace All with an empty regex match hangs the app), a --fixes build on branch prd/e-030, prd-toolkit 0.8.37 vendored. The build closed clean (integration 421, 0 failures).
  Incise's testing.md Layout: a known-failing case whose symptom is that the app crashes or hangs starts with throw XCTSkip("known-failing E-nnn: <symptom>"); the fix that resolves E-nnn removes the skip with the known-failing line.
  Commits on the proof path, oldest first:
    750fd93 builder round 1, the fix (parent cfc60ad)
    7888c29 tester write: T-109.10's XCTSkip removed, so the test now runs its checks
    764fa97 docs(prd): T-109.10 no longer known-failing (Refs: FR-109, E-031)
  _proof_commit returns 7888c29, so replay runs T-109.10 without its skip on 750fd93^, where Replace All loops forever.
  Probe (scratch clone at the commit before the fix, the XCTSkip line deleted, scripts/test.sh integration FindPanelControllerTests with -test-timeouts-enabled YES and a 60 s allowance):
    T-109.10's test: exceeded execution time allowance of 1 minute; exit 65
  Without that allowance the test host never returns, so replay's red run ends only at its own timeout (600 s, no Timeout cell for the level), and _runs reports "E-031: timed out after 600 s on 750fd93^" as a finding, not as the red run.
  Only a time allowance inside the test run, as in the probe, makes a hang fail on fix^. A One test command without one can only time out, which AC-078.9 counts as neither passing nor failing, so replay cannot prove the fix of a hang and the entry cannot be resolved.
  The replay itself was not run (it would only print the timeout finding after 10 minutes and leave a hung test host). E-031 stays confirmed.
Explanation: I built a small repository in a scratch folder that copies the reported case: a bug that makes a function loop forever, its regression test first written as a skip, the fix, then a tester commit that swaps the skip for the real test. I ran prd error replay on it twice, with the test level allowed 5 seconds. In A, the real test calls the function with no time limit of its own, as in the report: the replay printed that it timed out after 5 s on the commit before the fix, and exited 1, so the fix is not proven. In B, the same test runs the call with its own 2-second limit and fails when the call has not returned: the replay printed that the test fails before the fix and passes on it, and exited 0, so the fix of a hang is proven. Both came out the same on main before and after PR #164. The PRD says (AC-078.9) that a run that times out counts as neither passing nor failing and is reported as a finding, which is what A shows: the code does what the PRD says. I propose not a defect, because B shows a hang fix can be proven today when its regression test bounds its own time. A skip is not what the toolkit asks for either: it tells testers to write each known-failing test as a strict expected failure that checks for its symptom, and a skip checks nothing. The other choice is invalid requirement: change AC-078.9 so a timeout before the fix counts as the failing run when the test passes after it. I advise against it, for the reason you gave for E-187: a timeout is not the test failing, and a loaded machine or a stuck build step times out the same way, so it would prove fixes that fixed nothing. Do you want the regression test of a hang to bound its own time, with the replay unchanged (not a defect), or the replay to count a timeout before the fix as the failing run (invalid requirement, an FR-078 change)?
Diagnosis: not a defect: AC-078.9 says "If a run times out, the error command shall print the finding `<E-id>: timed out after <N> s on <commit>`, where `<commit>` is `<sha>^` for a run on `<sha>^` and `<sha>` for a run on `<sha>`, count that run as neither passing nor failing, make the runs that remain, and exit 1." The `timed out after` branch of _runs in errorreplay.py does this. Probe in a scratch clone at main 33cdafe4 and again at a3c81686 (the #164 head), `uv run -q python probe_e188.py` from prd-toolkit/: error_replay_support step R0; calc.total made to loop forever and the integration Timeout cell set to 5; T-006.1 tagged known-failing E-001 as a skip that exits 0 without calling calc; the fix (calc_fix, tagged fix); the un-mark; RKD; RE `T-006.1 [integration], PRD 1.0.0, fixed in <fix>`. Variant A, the E-031 shape (the un-marked test calls calc.total with no bound): `prd error replay` printed `E-001: timed out after 5 s on 9a50b2a^`, exit 1. Variant B (the test runs the call in a daemon thread, joins it for 2 s, and exits 1 when it has not returned): printed `E-001: T-006.1 fails on 3342720^ and passes on 3342720`, exit 0. On a3c81686: `E-001: timed out after 5 s on 833ba5b^`, exit 1, and `E-001: T-006.1 fails on 61062ed^ and passes on 61062ed`, exit 0. So the fix of a hang is proven when its regression test bounds its own time, as the E-031 probe in the Evidence also shows (an XCTest allowance of 1 minute, exit 65); the Evidence line that no hang fix can be proven without one is about the test form, not the replay. The skip form comes from the source project testing.md Layout: the testing-from-prds skill writes a known-failing test as a strict expected failure that checks for its symptom, which a skip never is. In the source project, E-031 is proven by a test-only commit that bounds T-109.10, once that commit becomes the proof commit: under 31.0.0 the move stops at the known-failing removal, a PRD-folder commit, which E-185 changes.
Resolution: not a defect: AC-078.9 says "If a run times out, the error command shall print the finding `<E-id>: timed out after <N> s on <commit>`, where `<commit>` is `<sha>^` for a run on `<sha>^` and `<sha>` for a run on `<sha>`, count that run as neither passing nor failing, make the runs that remain, and exit 1." The replay does this, and a hang fix is proven when its regression test bounds its own time (probe variant B: fails on the commit before the fix, passes on the fix, exit 0)
Recurrence of: -

### E-189 T-378.5 fails on a loaded machine: the judge command ends after 5 seconds though it stops the grader at 2
Detected: 2026-12-11, failing test T-378.5
Classification: invalid requirement
Confirmed: 2026-12-11, "confirm invalid requirement, fix it in the test case"
Touches: FR-378
Evidence: Merge check of the E-128/E-129/E-130 fix with main, load average about 29 on 10 cores:
  uv run --directory prd-toolkit pytest -q -n auto -p no:cacheprovider tests/test_vendored_copy.py tests/prd/test_judge_grader_fails.py tests/prd/test_judge_record.py tests/prd/test_judge_default_grader.py
  >       assert 2 <= r.seconds < 5, f"the command took {r.seconds:.2f} s"
  E       AssertionError: the command took 7.24 s
  FAILED tests/prd/test_judge_grader_fails.py::test_grader_timeout[J0] - Assert...
  1 failed, 24 passed in 47.16s
  The exit, the stderr lines and CALLS holding 1 entry were checked before that assertion and passed.
  Earlier, at load average 136 on 10 cores, prd error replay printed:
  E-130: T-378.5 fails on 6e5e2afde9420debd787fa96a85b5a23cc020279: prd-toolkit/tests/prd/test_judge_grader_fails.py
  The same replay at load average 3 printed:
  E-130: T-378.5 fails on 6e5e2afde9420debd787fa96a85b5a23cc020279^ and passes on 6e5e2afde9420debd787fa96a85b5a23cc020279
  T-378.5 also passed in the tester's suite, the full integration run, ci-local and GitHub CI on a quiet machine.
Explanation: We ran the timeout test twice on the same code. With the machine busy (load about 29) it printed the right error and hint, exited 2 and called the grader once, but the whole command took 7.24 seconds, and the test case requires it to end before 5; with the machine less busy (load about 10) it took 3.52 seconds and passed. The requirement only says the judge must stop a grader that has not answered within the timeout (2 seconds here) and say so, and it did that both times. The 5-second limit is in the test case alone: it is meant to show the judge did not wait out the fake grader's 5-second sleep, but it also counts starting Python and loading the PRD, which take longer on a busy machine. So the requirement is right and the code meets it; the test case is wrong, because it can fail while the requirement holds. That makes it an invalid requirement (a test case to correct), not a code bug (the code does what the requirement says) and not an environment problem (a busy machine is normal here, and the case should hold on one). Do you want the test to prove only that the grader is cut off at the timeout, with room for a slow start, or do you want a limit on how long the whole command may take? The first makes this an invalid requirement, fixed in the test case; the second would be a new requirement for the judge itself.
Diagnosis: Root cause: the T-378.5 case (test-cases/judge.yaml) gives the fake grader `replies: [{sleep: 5}]` with `PRD_JUDGE_TIMEOUT: "2"` and the effect `the command takes at least 2 seconds and ends before 5`. Its test times the whole subprocess (prd-toolkit/tests/prd/judge_support.py:518-521, `time.monotonic()` around `subprocess.run` of `python prd_judge.py ...`): Python start-up, loading docs/prd/orders and the case, then the grader call that the timeout cuts at 2 s. Everything outside the call has to fit in 3 s. AC-378.4: "If a grader call has not ended after the grader timeout, the judge command shall end the call. It shall print `prd_judge: cannot judge <T-id>: the grader did not answer in <seconds> s` and `prd_judge: hint: run it again, or check the grader by hand` to stderr, and exit 2. `<seconds>` is the timeout used." It sets no limit on the whole run. Runs, on identical judge code, test and case (`git diff 09186328 54430e19` of judge.py, prd_judge.py, test_judge_grader_fails.py, judge_support.py and judge.yaml is empty): (1) merge check at load about 29: `uv run --directory prd-toolkit pytest -q -n auto -p no:cacheprovider tests/test_vendored_copy.py tests/prd/test_judge_grader_fails.py tests/prd/test_judge_record.py tests/prd/test_judge_default_grader.py` expected `ends before 5`, printed `AssertionError: the command took 7.24 s` at `assert 2 <= r.seconds < 5` (test_judge_grader_fails.py:84), after the exit, stderr and CALLS checks passed; `1 failed, 24 passed`. (2) at 54430e19, load about 10: `uv run --directory prd-toolkit pytest -q -n auto -p no:cacheprovider tests/prd/test_judge_grader_fails.py --durations=0` printed `3.52s call tests/prd/test_judge_grader_fails.py::test_grader_timeout[J0]` and `7 passed`. One failure and one pass on the same code: nondeterministic, set by machine load. Earlier, `prd error replay` of E-130 failed T-378.5 at load 136 and passed at load 3.
Resolution: T-378.5 [integration], PRD 32.0.0, test corrected in 28f5831a
Recurrence of: -

### E-190 prd error replay cannot prove the fix of a test that fails only on a loaded machine: the old test passes on the commit before the fix
Detected: 2026-12-11, prd error replay E-189
Classification: spec gap
Confirmed: 2026-12-11, "confirm spec gap, option 1"
Touches: FR-076, FR-081, FR-347
Evidence: E-189 (invalid requirement, confirmed) records T-378.5 failing only on a loaded machine: 7.24 s at load about 29, 3.52 s and a pass at load about 10, on the same code.
  Its fix corrected the T-378.5 case (PRD 30.0.1) and the tester rewrote the test in 28f5831ac6fcc1acef02fe8c82268d84c2d72275.
  At load about 17:
  prd error resolve docs/prd/prd-toolkit E-189 --t T-378.5 --version 30.0.1 --commit 28f5831ac6fcc1acef02fe8c82268d84c2d72275
  E-189 resolved invalid requirement
  prd error replay docs/prd/prd-toolkit E-189
  E-189: T-378.5 passes on 28f5831ac6fcc1acef02fe8c82268d84c2d72275^; 28f5831ac6fcc1acef02fe8c82268d84c2d72275 did not turn it green
  prd-error-exit=1
  The old test fails only under load, so on a quiet machine it passes on the commit before the fix, and no replay there can show the fix.
Explanation: The replay proves a fix by running the regression test before and after the fix commit and wanting it to fail first and pass after. E-189's fix changed only the test, not the code, and the replay runs the new test on both sides, so it passes on both and the replay says the fix did nothing. That is what the replay is specified to do, so it is no code bug; the gap is that the PRD gives no way to close an entry whose fix is a corrected test, and it is the first such entry. This is spec gap rather than not a defect because E-189 cannot be closed at all today. The question for you is how such a fix should be proven. My recommendation: a resolve form for an invalid requirement entry whose fix commit changes only test files, which checks that and runs the corrected test once on the fix (it must pass), with no run before. The alternatives are letting the CI-run form cover these entries too, or having the replay run the old test from the commit before the fix (which here only fails when the machine is loaded, so it would not prove anything reliably).
Diagnosis: Reproduced in a scratch clone of 005019f1: `prd error resolve docs/prd/prd-toolkit E-189 --t T-378.5 --version 30.0.1 --commit 28f5831ac6fcc1acef02fe8c82268d84c2d72275` exits 0, then `prd error replay docs/prd/prd-toolkit E-189` prints `E-189: T-378.5 passes on 28f5831ac6fcc1acef02fe8c82268d84c2d72275^; 28f5831ac6fcc1acef02fe8c82268d84c2d72275 did not turn it green` and exits 1. Root cause: the fix of E-189 is a test case corrected to match its own unchanged AC (the patch route of changing-prds), so its one commit, 28f5831a, changes only prd-toolkit/tests/prd/test_judge_grader_fails.py and no code. AC-076.1 runs the cited file on `<sha>^` and on `<sha>`, "each tree in a clone with every test root replaced, whole, by that root of the proof commit's tree", so both runs hold the same code and the same corrected test: the run on `<sha>^` cannot fail, on a quiet machine or a loaded one, and AC-076.3 then says "If every cited file passes on `<sha>^`, the error command shall print the finding `<E-id>: <T-id> passes on <sha>^; <sha> did not turn it green`". The load in the title is not the cause: any fix that changes only a test meets the same finding. The earlier invalid requirement entries (E-007, E-021, E-036, E-084, E-099, E-112, E-127, E-139, E-153, E-154) each closed on a commit that changed code, so none met it. No other Resolution form fits: AC-081.4 writes `--t` lines that the replay proves, `--red-run` is for a code bug (AC-080.5), `--ci-run` is "for an `environment` or `standard` entry whose fix builds no T-id" (running-an-error.md), and `not a defect` would say E-189 was never an error, which its confirmation contradicts. The PRD (FR-076, FR-081, FR-347) says nothing of how a test-only correction is proven.
Resolution: T-508.1 [integration], PRD 32.0.0, fixed in d2cf21ff842575887c0e22cffa90ed513d0db4f6
Recurrence of: -

### E-191 prd error replay stops at an approval commit: `prd change approve` also commits CLAUDE.md and docs/prd/README.md, so the commit is not PRD-only and a test put right after it is never the proof
Detected: 2026-12-12, user report (/prd-toolkit:prd-error), from Incise E-021
Classification: invalid requirement
Confirmed: 2026-12-12, "Confirm the class (form)"
Touches: FR-076
Evidence: Incise, E-021 (regression T-id T-051.5), the same entry as E-185's report, now with prd-toolkit 0.8.41 vendored.
  Commits on the proof path, oldest first, with the paths each changes:
    65a0b5a the fix (resolve --commit 65a0b5a)
    0075148 test: T-051.5 un-marked; its file also holds T-052.2 and T-052.4, whose expected failures the fix makes stale
    350961a test: T-051.3 put right, test roots only
    21b0039 docs(prd): T-051.5 no longer known-failing; the PRD folder only
    b52cb98 docs(prd): approve 2.0.1, made by prd change approve; the PRD folder, CLAUDE.md and docs/prd/README.md
    ba8199a test: T-052.2 and T-052.4 rewritten to the 2.0.1 symptom, test roots only
  prd error resolve docs/prd/incise E-021 --t T-051.5 --version 2.0.1 --commit 65a0b5a printed: E-021 resolved code bug
  prd error replay docs/prd/incise E-021 printed: E-021: T-051.5 fails on 65a0b5a: InciseIntegrationTests/FormatterManagerPRDTests.swift
  prd-error-exit=1
  errorreplay._proof_commit returns 350961a, not ba8199a: the walk ends at b52cb98, because prd_only() needs every changed path in the PRD folder.
  prd change approve commits CLAUDE.md and the parent docs/prd/README.md whenever their managed blocks change, as a version bump does.
  Probe (a script outside the repository, _in_prd also taking CLAUDE.md and docs/prd/README.md, nothing else changed):
    _proof_commit returns ba8199a
    the replay printed: E-021: T-051.5 fails on 65a0b5a^ and passes on 65a0b5a (exit 65 on 65a0b5a^, 0 on 65a0b5a, known-failing run 0)
  errors.md restored with git restore; E-021 stays confirmed.
Explanation: What was run: in a scratch copy of this repository, the replay of a sample fix whose proof is a later test rewrite, with one approval commit between the fix and that rewrite. That approval commit changed the PRD and also the two generated guide files outside the PRD folder that approving a change rewrites on a version bump (the repository agent guide and the index of PRDs). What it printed: the regression test fails on the fix, so the proof does not hold. With the same approval commit changing only the PRD, the replay printed that the test fails before the fix and passes on it. What the PRD says: a commit passed over on the way to the proof must change only the PRD folder or only tests, and a commit that changes anything else, such as code, ends the search. So the approval commit ends it, and the test rewrite after it is never used. Why invalid requirement and not the nearest: the code does exactly what that line says, so it is not a code bug; the line does cover this case, so it is not a spec gap; the line is wrong, since a file that approval writes is not code under test. Approval can also write two more kinds of file outside the PRD folder: the generated CI workflow, when it has gone stale, and the vendored copy of a pack whose version the change moved. Do you want the search to pass over only the two guide files, or over every file approval writes, the CI workflow and the vendored pack included? Either way the fix is in the PRD, and it may be a major version, since a replay that fails today could pass.
Diagnosis: Reproduced in a scratch clone of 281a2398 by a probe outside the repository that builds the fixture of T-076.19 (steps R0, RKM, RF, RUS, RKD, RPO, ROR, RE) with one more commit, `docs(prd): approve 1.0.1`, between RPO and ROR. Run 1, that commit changing `docs/prd/orders/prd.md`, `CLAUDE.md` and `docs/prd/README.md`, as `prd change approve` does when the managed blocks change: `python ERROR replay docs/prd/orders E-001` expected `E-001: T-006.1 fails on <fix>^ and passes on <fix>` and printed `E-001: T-006.1 fails on c7bef71: tests/test_total.py` (exit 1). Run 2, the control, the same commit changing `docs/prd/orders/prd.md` alone: printed `E-001: T-006.1 fails on c06a38f^ and passes on c06a38f` (exit 0). Root cause: `_proof_commit` in `prd-toolkit/scripts/prdlint/errorreplay.py` ends the move at the first commit that is neither test-only nor PRD-only, and `prd_only` needs every changed path in the PRD folder (`_in_prd`), so the approve commit ends it and the later rewrite of the T-007.1 test is never the proof commit. `_commit` in `prdlint/change_approve.py` commits, beside the PRD folder, `CLAUDE.md` when prd_block changed it, the parent `docs/prd/README.md`, each generated CI file `_refresh_ci` rewrote, and the re-vendored pack and `.prd-toolkit/pack-sources.json` of a change that moved a pack version. FR-076 glossary: "A commit is **PRD-only** when each of the paths it changes, as `git diff --no-renames --name-only <commit>^ <commit>` prints them, lies in the PRD folder (`errors.md` among them) and its T-id's test case is the one of its first parent"; its Edge cases: "a commit after the first proof that changes a path outside the test roots and the PRD folder, such as code, ends the move, so a test written for code later than `<sha>` is not replayed → AC-076.1". The code does what both lines say.
Resolution: T-076.23 [integration], PRD 34.0.0, fixed in c79947da
Recurrence of: E-185

### E-192 prd error replay cannot prove a fix when another T-id's test in the regression test's file is known-failing on another entry in the fix commit's tree: the whole file runs, that test fails as its entry says, and the replay reports the regression T-id failing on the fix
Detected: 2026-12-12, replay of E-146 on main b830cfae, after the E-185 fix (user report, /prd-toolkit:prd-error)
Classification: spec gap
Confirmed: 2026-12-12, "Confirm the class (form)"
Touches: FR-076
Evidence: On main b830cfae (after #169, the E-185 fix), with E-146's Resolution line edited to
  Resolution: T-433.7 [integration], PRD 30.0.2, fixed in 4b642604
  prd error replay docs/prd/prd-toolkit E-146 printed:
  E-146: T-433.7 fails on 4b642604: prd-toolkit/tests/prd/test_links_git.py
  replay-exit=1
  --json runs: 5ee128e9 (before) prd-toolkit/tests/prd/test_links_git.py exit 1, 122.4 s, timed_out false
  --json runs: 4b642604 (after) prd-toolkit/tests/prd/test_links_git.py exit 1, 4.5 s, timed_out false
  Before #169 (main f44870a0) the same edit printed the same finding.
Explanation: What was run: the replay of E-146, the links fix, with its resolution moved to the regression test's current number and version. What it printed: the regression test fails on the fix commit, so the proof does not hold. Run by hand on that commit, E-146's own test passes; the one failure is the test of a different case in the same file, for an older entry whose fix that commit did not yet hold. Why: E-146's regression test was renumbered after its fix, when main took its first number. The replay looks only for tests that cite the new number, and the first commit holding one comes after the merge of main, which had also fixed and un-marked that other case. So the replay runs a test file newer than the code it checks. Under its old number the same proof passed. What the PRD says: the replay takes as its proof the first commit whose tests cite the regression number, and a later entry's test already un-marked there fails the proof. It says nothing about a regression number that changes after the fix. It does follow an entry renumbered after its fix, but not a renumbered test. Why spec gap and not the nearest: the code does what every line of the replay requirement says, so it is not a code bug; no line covers this case, so it is a gap, not a wrong line. Do you want the replay to follow a regression test renumbered after its fix, as it follows a renumbered entry, so E-146 can be proven under its new number? Or should such a resolution keep its old number and version, so the check's finding on E-146 stays and is accepted?
Diagnosis: Reproduced on f44870a0 and again on b830cfae (after the E-185 fix #169). Run 1, with E-146's Resolution line set to `T-433.7 [integration], PRD 30.0.2, fixed in 4b642604`: `prd error replay docs/prd/prd-toolkit E-146` expected `E-146: T-433.7 fails on 4b642604^ and passes on 4b642604`, printed `E-146: T-433.7 fails on 4b642604: prd-toolkit/tests/prd/test_links_git.py` (exit 1; --json: 5ee128e9 exit 1 in 122 s, 4b642604 exit 1 in 4.5 s); the line was put back. Run 2, a probe in a detached worktree at 4b642604 with test_links_git.py and links_support.py from 6e58ffbe: `uv run --project prd-toolkit pytest -q -n auto prd-toolkit/tests/prd/test_links_git.py` printed `1 failed, 4 passed`, the failure `test_timeout_zero_or_below` (T-433.5) with `links_support.KnownFailure: PRD_LINKS_TIMEOUT=0: a stdout line contains timed out after 0 s`; with `-k orphaned_pipes` (T-433.7 alone) it printed `1 passed`. Root cause: the regression T-id was renumbered T-433.6 to T-433.7 after the fix (main took T-433.6; PRD 30.0.2 §14 row "it was 28.0.1 as T-433.6"). The first commit whose test cites T-433.7 is 6e58ffbe, after the merge adc403a3 of main, which holds E-145's fix 152aabb8 and the un-mark 23fc649e of T-433.5; 152aabb8 is not in 4b642604. At 4b642604 the test cites `@prd T-433.5 known-failing E-145`; in 6e58ffbe it cites `@prd T-433.5`. So the proof commit's T-433.5 test runs, un-marked, on code without the E-145 fix. AC-076.1: "the error command shall take as the cited files each file under a test root, in the proof commit's tree, whose text cites the T-id"; the Edge cases: "a later entry's test in a cited file that was already un-marked in the proof commit, because the entry's own test was un-marked only after the later fix, fails on `<sha>` and the proof does not hold → AC-076.3", and for an entry (not a T-id) renumbered after its fix "(E-132) → AC-076.1". No AC or edge case covers a regression T-id renumbered after its fix; under T-433.6 the proof commit was f1ba65e9, where T-433.5 is still tagged known-failing E-145, and the replay passed (b1ed2350).
Resolution: T-076.22 [integration], PRD 34.0.0, fixed in c79947da
Recurrence of: -

### E-193 a PRD change that revises a verified or live block passes lint, bump, record and approve with the block left verified or live; only a later trace flags it
Detected: 2026-12-13, user report (/prd-toolkit:prd-error), from the 35.0.0 change and the build after it
Classification: spec gap
Confirmed: 2026-12-13, "Confirm the class (form)"
Touches: FR-259, FR-260, FR-262
Evidence: PRD change 35.0.0 (approval commit 69adf9a0) revised ACs or test cases under nine blocks and left their Status: lines as they were:
  FR-003, FR-020, FR-033, FR-035, FR-054, FR-144, FR-305, FR-343 at verified; FR-256 at live (since 10.2.0).
  changing-prds step 2 says: Changed and new requirements go to approved.
  Lint, bump, record and approve all passed on 35.0.0; approve committed it.
  The first build after it (change FR-256 FR-509 FR-510 FR-511 FR-512) reached step 7 and its trace printed prd-trace-exit=1:
  status-current and t-implemented findings for T-343.15, T-343.16, T-144.8, T-020.18 and T-305.4, new T-ids under verified blocks that no test yet cites.
  PRD change 36.0.0 (approval commit 95edeaab) moved the nine blocks to approved.
Explanation: I checked out the commit that approved 35.0.0 in a scratch copy and ran the toolkit's own checks there. Lint passed. The version bump listed the reworded criteria under FR-020 (and the other blocks) as items to judge, and said nothing about their status. Every one of the nine revised blocks still read verified, or live for FR-256, and approval went through. Only the end-of-build trace complained, and only about the four blocks that had gained a new test with no test written for it yet (FR-020, FR-144, FR-305, FR-343): it named nothing for FR-003, FR-033, FR-035, FR-054 or FR-256. The rule that a revised block goes back to approved lives only in the changing-prds skill's instructions; no requirement in the PRD asks lint, bump, record or approve to check it. So the code does what the PRD says, and the PRD says nothing here: a spec gap, not a code bug. Fixing it means adding that check as a new requirement (my suggestion: bump reports, and record or approve refuses, a block whose criteria or test cases changed while its status is still built, verified or live), as a PRD change of its own, outside the ID-allocation change set.
Diagnosis: Probe in a scratch clone at 69adf9a0 (the 35.0.0 approval): `.prd-toolkit/prd lint docs/prd/prd-toolkit` printed `prd-lint-exit=0` while `features/lint-structure.md` reads `### FR-020 …` / `Status: verified` and `git diff 69adf9a0^ 69adf9a0` rewrote AC-020.8 and AC-020.9; `.prd-toolkit/prd change bump docs/prd/prd-toolkit --base 822d9b52` printed `needs judgment AC-020.8 features/lint-structure.md:19 an AC whose text changed …` and `major T-020.16 … a changed test case under a changed AC` and no item about FR-020 staying verified; `.prd-toolkit/prd trace docs/prd/prd-toolkit` exited 1 with only `status-current: FR-020 is verified but T-020.18 has no citing test` and the like for T-343.15, T-343.16, T-144.8 and T-305.4, nothing for FR-003, FR-033, FR-035, FR-054 or FR-256, whose changes added no T-id. Searched FR-258 and FR-259 (bump), FR-260 (record), FR-262 and FR-263 (approve), trace FR-084 and FR-085 and lint-structure: no AC asks for a finding or a refusal on a block whose AC or test case changed while its Status stays built, verified or live; AC-259.6 only classifies a changed Status line as patch. The rule exists only in skills/changing-prds/SKILL.md step 2 (`Changed and new requirements go to approved`), which an agent can miss, as in 35.0.0.
Resolution: T-259.12 [integration], PRD CH-018, fixed in 84e254a9
Recurrence of: -

### E-194 the full unit run of the FR-020 build failed test_launcher_publish_without_its_file, a test that cites no T-id; run alone it passed
Detected: 2026-12-13, build lint-structure FR-020
Classification: invalid requirement
Confirmed: 2026-12-24, "yes, confirm all four as you recommend"
Touches: NFR-019
Evidence: Step 7 unit run, uv run --directory prd-toolkit pytest -q -n auto tests --ignore tests/prd, at f029f462:
  tests/test_launcher.py:114: AssertionError
  FAILED tests/test_launcher.py::test_launcher_publish_without_its_file - Asser...
  1 failed, 4208 passed, 1 skipped in 758.14s (0:12:38)
  The test cites no T-id. Its line 114 asserts returncode 2 and stderr "prd: publish runs from the plugin, not from a vendored copy".
  Run alone afterwards, uv run --directory prd-toolkit pytest -q tests/test_launcher.py::test_launcher_publish_without_its_file:
  1 passed in 42.42s
Explanation: In a scratch copy of the repository I started the launcher the way this test does, with a uv cache of its own that is empty. With the Python package index reachable it gave the refusal the test expects. With the index unreachable it stopped with `Request failed after 3 retries` instead. With a filled cache it worked even with the index unreachable. I then ran this test once with the index unreachable, and it failed on the same check as in this entry. The output of the original failure was lost, so I can show that a network fault makes this test fail this way, not that one happened that day. The PRD says every uv command a test starts uses the test session cache, which keeps its downloaded packages. This test uses an empty cache of its own instead, so it downloads packages on every run. By that line the PRD is right and the test code is wrong, which makes this a code bug in the tests, not in the toolkit; it is not a spec gap, because the PRD does cover it. But the tests set their own cache on purpose, and at least two of them need a fresh one, because they look at the environments uv creates in it. So the question is yours: do you want every test to use the session cache, as the PRD says, or may some tests keep an empty cache of their own? The first makes it a code bug, fixed in the tests; the second an invalid requirement, fixed in the PRD. E-201 has the same cause and the same question.
Diagnosis: Mechanism reproduced, original cause not proven (its stderr was lost). Probe in a scratch clone at e8879910 (uv 0.14.0, macOS), launcher copied and started as `tests/test_launcher.py` does, `prd publish`; expected stderr `prd: publish runs from the plugin, not from a vendored copy`. Empty UV_CACHE_DIR, index reachable: printed that line, exit 2. Empty UV_CACHE_DIR, index blocked by a dead proxy: printed `error: Request failed after 3 retries in 5.7s`, `cause: Failed to fetch: https://pypi.org/simple/openapi-spec-validator/`, exit 2. Filled cache, same block, its environments-v2 kept or deleted: printed the expected line. Then the test itself, once, with the index unreachable, `UV_DEFAULT_INDEX=http://127.0.0.1:1/simple python -m pytest -q tests/test_launcher.py::test_launcher_publish_without_its_file`: printed `tests/test_launcher.py:114: AssertionError` and `1 failed in 5.01s`, the line in the Evidence. Root cause: 12 tests of that file set a new empty UV_CACHE_DIR under tmp_path, most through `launch()`, so uv fetches openapi-spec-validator, pyyaml and sqlglot on every run. It contradicts AC-019.1: ``While a pytest session over `prd-toolkit/tests/` runs, every uv command a test starts, a git hook's included, shall use the session's test cache``. T-019.1 checks only the commands of its own test, so no case catches it. Two tests of the file read the environments-v2 folder of their cache (lines 44 and 106), which a shared cache would disturb. The launcher behaviour FR-366 states is not in question, and FR-020, in Touches until now, was only the build that was running. Same root cause as E-201; E-200 fails the same way, but its empty cache is one the PRD asks for.
Resolution: T-019.3 [integration], PRD CH-026, fixed in 9142029e926db8e289ae0ca3a244472ea97517fe
Recurrence of: -

### E-195 change test cases put the new §14 row at prd.md line 94, but record adds a §11 row above §14 and the row lands at line 95
Detected: 2026-12-14, build change FR-255,FR-260,FR-514,FR-515,FR-516,FR-517
Classification: invalid requirement
Confirmed: 2026-12-15, "E-195 and E-196 are confirmed, go ahead with the fixes"
Touches: FR-514, FR-515, FR-516
Evidence: Suite round of /prd-toolkit:prd-build change FR-255 FR-260 FR-514 FR-515 FR-516 FR-517 (builder commit cd0c30f0), tester RESULTS:
  T-514.1: fail: prd.md has 95 lines after record; the case expects line 94 to be its last line, `| (minor) | CH-001 | <today> | Refuse an empty file; pending | FR-008, AC-008.1, T-008.1 |`
  T-514.2: fail: prd.md has 95 lines after the second record; the case expects line 94 to be its last line (the `(major)` CH-001 row)
  T-514.3: fail: prd.md line 94 is the `| 1.0.0 | - | 2026-11-01 | …` row; the case expects the CH-007 row there and the CH-008 row at line 95, the last line
  T-515.1: fail: setup step FB ended the test as an error: prd.md line 94 is the `| 1.0.0 | - | 2026-11-01 | …` row, not `| (minor) | CH-001 | <today> | Refuse an empty file; pending | FR-008, AC-008.1, T-008.1 |`
  T-515.2, T-515.3, T-515.5, T-515.6, T-515.8, T-515.10, T-515.11, T-515.12, T-516.1, T-516.4, T-516.5, T-516.7: fail: setup step FB ended the test as an error (prd.md line 94 is the 1.0.0 row, not the FB row)
  Harness: uv run --directory prd-toolkit pytest -q -n auto tests/prd -k test_change_cases_ -v -rfE printed 3 failed, 122 passed, 13 errors
Explanation: We ran the new change-number tests twice. Each time prd change record wrote the right new changelog row, word for word, but as line 95 of the sample PRD, and the tests expected it at line 94. The requirement says record adds the row after the changelog table and also adds the new requirement to the requirement index, which sits above the changelog; that extra index line pushes the changelog down by one. So the code does what the requirement says and the test cases count the lines wrong. That makes this an invalid requirement (the test cases contradict their own requirement), not a code bug (the code is right). The fix is a patch to the test cases: line 94 becomes 95 in the FB step and in the cases that count from it, with no change to the requirement or the code.
Diagnosis: Root cause: the FB step and 15 cases in test-cases/change.yaml count §14 as F2 leaves it (header line 91, body row 93), but FB runs record after GA adds FR-008, and AC-514.1 says record writes the row "after the table's last row, its IDs cell as AC-260.2 and AC-260.9 fill it, the §11 rows as AC-260.3 rewrites them", so the §11 row `| FR-008 | Refuse an empty file | approved | features/import.md | |` is added at line 79 and §14 moves down one line. Runs: `uv run --directory prd-toolkit pytest -q -n auto tests/prd/test_change_cases_number.py` expected T-514.1 to T-514.3 to pass and printed `3 failed, 5 passed` with `AssertionError: prd.md has 95 lines, not 94`; `uv run --directory prd-toolkit pytest -q -p no:xdist tests/prd/test_change_cases_number.py -k t514_1 --basetemp=<scratch>` kept the fixture, whose prd.md line 95 is `| (minor) | CH-001 | 2026-12-14 | Refuse an empty file; pending | FR-008, AC-008.1, T-008.1 |` (the expected row, its last line) and line 94 the 1.0.0 row. Lines to correct: the FB step (change.yaml line 95, line 94 to 95), T-514.1 (line 2272), T-514.2 (2299), T-514.3 (2330: 94 and 95 to 95 and 96), and every case that names `<FB>` at line 94 (2463, 2579, 2628 and the others the suite failed through FB: T-515.1 to T-515.3, T-515.5, T-515.6, T-515.8, T-515.10 to T-515.12, T-516.1, T-516.4, T-516.5, T-516.7).
Resolution: T-514.1 [integration], PRD 39.0.1, test corrected in 64c70454
Recurrence of: -

### E-196 site_docs.py --check finds no help-catalogue text for the prd_change items that land, check and migrate added
Detected: 2026-12-14, failing tests T-315.1, T-315.2, T-341.4, T-342.2 (build hooks-install FR-114,FR-116, step 7)
Classification: code bug
Confirmed: 2026-12-15, "E-195 and E-196 are confirmed, go ahead with the fixes"
Touches: FR-315, FR-341, FR-342
Evidence: Step 7 full run of /prd-toolkit:prd-build hooks-install FR-114 FR-116, `uv run --directory prd-toolkit pytest -q -n auto tests/prd`:
  FAILED tests/prd/test_site_docs_check.py::test_check_names_missing_and_differing_pages[D0-DW]  (T-315.1)
  FAILED tests/prd/test_site_docs_coverage.py::test_repository_sources_give_no_coverage_finding[D0]  (T-341.4)
  FAILED tests/prd/test_site_docs_check.py::test_check_after_write_is_clean[D0-DW]  (T-315.2)
  FAILED tests/prd/test_site_docs_stale.py::test_check_names_stale_pages[D0-DW]  (T-342.2)
  Each `site_docs.py --site <site> --check` printed exit=1 and these 14 lines:
  coverage: change: prd_change.arguments: no text for 'range'
  coverage: change: prd_change.output: no text for 'record_format2_lines'
  coverage: change: prd_change.output: no text for 'record_format2_json'
  coverage: change: prd_change.output: no text for 'record_format2_refusals'
  coverage: change: prd_change.output: no text for 'land_lines'
  coverage: change: prd_change.output: no text for 'land_json'
  coverage: change: prd_change.output: no text for 'land_commit'
  coverage: change: prd_change.output: no text for 'land_refusals'
  coverage: change: prd_change.output: no text for 'check_finding'
  coverage: change: prd_change.output: no text for 'check_json'
  coverage: change: prd_change.output: no text for 'check_refusals'
  coverage: change: prd_change.output: no text for 'check_usage'
  coverage: change: prd_change.output: no text for 'migrate_warning'
  coverage: change: prd_change.output: no text for 'migrate_refusals'
Explanation: We ran the docs-site coverage test. The docs-site script checks that the toolkit's help catalogue has a description for every option and output the command contracts list. It printed fourteen findings: the change command's new range argument and its new record, land, check and migrate outputs have no description. The site-docs requirement says the toolkit's own sources give no such finding, so that a new command option fails the tests until it is described. The requirement is right and the catalogue is behind it: change 2 added those outputs to the contract and built the code, but nobody wrote their help text. That makes this a code bug (the PRD is right, the catalogue is missing text), not a spec gap (the PRD does say what should happen). It is the same slip as E-181 and the earlier ones. The fix adds the fourteen descriptions to the help catalogue through a site-docs fix build.
Diagnosis: Root cause: change 2 (PRD 39.0.0) added to contracts/cli.yaml prd_change the argument `range` and the outputs `record_format2_lines`, `record_format2_json`, `record_format2_refusals`, `land_lines`, `land_json`, `land_commit`, `land_refusals`, `check_finding`, `check_json`, `check_refusals`, `check_usage`, `migrate_warning` and `migrate_refusals`, and prd-toolkit/references/help/commands.yaml gives none of them text. AC-341.4: "The repository's own sources shall give no finding of this block, so that `--check`, run against a site whose pages the script has just written, prints no `coverage:` line and the toolkit's own tests fail when a `cli.yaml` key, a rule or a setting is added without its text." Run: `uv run --directory prd-toolkit pytest -q -n auto tests/prd/test_site_docs_coverage.py` expected T-341.4 to pass and printed `1 failed, 3 passed`, `site_docs.py --check` exiting 1 with `coverage: change: prd_change.arguments: no text for 'range'` and the thirteen output lines. The same lines fail T-315.1, T-315.2 and T-342.2 in the full integration run. Change 1's outputs were described in 966d2b13; change 2's build (FR-255, FR-260, FR-514 to FR-517) wrote none.
Resolution: T-341.4 [integration], PRD 39.0.1, fixed in e753860b
Recurrence of: E-181

### E-197 The prd-grammar test helper strips PRD_HELP_FILE from the subprocess environment, where testing.md names PRD_HELP_DIR and PRD_IDS_IDENTITY
Detected: 2026-12-15, prd-tester report, build prd-grammar FR-305
Classification: code bug
Confirmed: 2026-12-15, "Confirm the class (form)"
Evidence: Reported by prd-tester in the FR-305 write round (prd-grammar re-run, 2026-12-15), HARNESS CHOICES:
  Left unchanged, for the caller: _DROPPED in the same support file removes PYTHONIOENCODING, PYTHONPATH,
  PYTHONHOME, PRD_LINT_CI and PRD_HELP_FILE from the subprocess environment. testing.md's Subprocess
  environment instead names PRD_HELP_DIR and PRD_IDS_IDENTITY (with no PRD_HELP_FILE). It feeds run_env
  and git_env, which only the lint and git-run prd-grammar cases use, and none of the T-305 cases runs a
  subprocess. I did not edit it because the fix changes tests for T-ids I was not given.
  The support file is prd-toolkit/tests/prd/prd_grammar_support.py.
Explanation: I ran the prd-grammar test helper with the two settings PRD_HELP_DIR and PRD_IDS_IDENTITY set in the environment, and it passed both on to the commands the tests run. The PRD says a test command runs without those two settings, so that a value left in your shell cannot point the help command at another catalogue or change who makes an ID claim commit. The helper instead strips PRD_HELP_FILE, the setting PRD_HELP_DIR replaced, and 32 other helpers have the same gap (the newer PRD_IDS_IDENTITY is missing from all 33). No test fails today, because none of them runs the help command or an ID claim with those settings set, so nothing is broken yet: it is a latent defect. It is a code bug and not an invalid requirement because the PRD rule is current and right (the settings contract says PRD_HELP_DIR replaced PRD_HELP_FILE); the helpers were not updated when the rule changed. The helpers lie outside every adopted area and cite no test case, so the fix is a failing check written first, then the helpers corrected.
Diagnosis: testing.md Harness, Subprocess environment: a script runs with the test process environment `minus PYTHONIOENCODING, PYTHONPATH and PYTHONHOME` ... `minus PRD_LINT_CI` ... `minus PRD_HELP_DIR, which would point the help command at another catalogue, and minus PRD_IDS_IDENTITY, which would change who makes an ID claim commit`. contracts/config.yaml PRD_HELP_DIR: `it replaces PRD_HELP_FILE, which named one file`. prd-toolkit/tests/prd/prd_grammar_support.py:36 `_DROPPED = ("PYTHONIOENCODING", "PYTHONPATH", "PYTHONHOME", "PRD_LINT_CI", "PRD_HELP_FILE")`, read by run_env (line 240). Run 1, from prd-toolkit/tests/prd: `PRD_HELP_DIR=/nonexistent-help PRD_IDS_IDENTITY=repository uv run --project ../.. python -I -c` importing prd_grammar_support and printing whether run_env() holds each key; expected `False None` twice, printed `True /nonexistent-help` and `True repository`. Run 2: the five test_prd_grammar_*.py files under the integration harness with the same two settings: `59 passed`, so the defect is latent. A scan of tests/prd/*_support.py that drop PRD_LINT_CI: 33 files lack PRD_IDS_IDENTITY, and 19 of them also lack PRD_HELP_DIR (most still name PRD_HELP_FILE). testing.md gained PRD_HELP_DIR at 19.0.0 (b76eccb2) and PRD_IDS_IDENTITY at 36.0.0 (95edeaab); the helpers were not updated. No adopted Boundary in adoption.md matches prd-toolkit/tests/prd/*_support.py, and none of them cites a T-id.
Resolution: fixed in 029ec4377b17e08655a5d16b42dbdc6f4cae30c6, red run prd-toolkit/tests/test_support_env_drop.py [unit]
Recurrence of: -

### E-198 site_docs.py --check finds no help-catalogue text for the prd_error items FR-518 added
Detected: 2026-12-15, failing tests T-315.1, T-315.2, T-341.4, T-342.2 (build errors FR-518, step 7)
Classification: code bug
Confirmed: 2026-12-15, "Confirm the class (form)"
Touches: FR-315, FR-341, FR-342
Evidence: Step 7 full run of /prd-toolkit:prd-build errors FR-518, `uv run --directory prd-toolkit pytest -q -n auto tests/prd`:
    FAILED tests/prd/test_site_docs_check.py::test_check_names_missing_and_differing_pages[D0-DW]  (T-315.1)
    FAILED tests/prd/test_site_docs_check.py::test_check_after_write_is_clean[D0-DW]  (T-315.2)
    FAILED tests/prd/test_site_docs_stale.py::test_check_names_stale_pages[D0-DW]  (T-342.2)
    FAILED tests/prd/test_site_docs_coverage.py::test_repository_sources_give_no_coverage_finding[D0]  (T-341.4)
    4 failed, 2383 passed in 437.36s
    Each `site_docs.py --site <site> --check` printed exit=1 and these 3 lines:
    coverage: error: prd_error.arguments: no text for '--version CH-NNN'
    coverage: error resolve: prd_error.resolve_output: no text for 'format_2_version'
    coverage: error check: prd_error.check_findings: no text for 'change_number'
    The three items are the cli.yaml prd_error entries PRD 39.1.0 added for FR-518.
Explanation: We ran the docs-site tests. The docs-site script checks that the toolkit's help catalogue has a description for every option and output the command contracts list. It printed three findings: the error command's new change-number version option, its new usage line and its new check finding have no description. The site-docs requirement says the toolkit's own sources give no such finding, so that a new option fails the tests until it is described. The requirement is right and the catalogue is behind it: change 3A added those three items to the contract and built the code, but nobody wrote their help text. That makes this a code bug (the PRD is right, the catalogue is missing text), not a spec gap (the PRD does say what should happen). It is the same slip as E-196. The fix adds the three descriptions to the help catalogue through a site-docs fix build.
Diagnosis: Root cause: PRD 39.1.0 (FR-518) added to contracts/cli.yaml prd_error the argument `--version CH-NNN`, the resolve output `format_2_version` and the check finding `change_number`, and prd-toolkit/references/help/commands.yaml gives none of them text. AC-341.4: "The repository's own sources shall give no finding of this block, so that `--check`, run against a site whose pages the script has just written, prints no `coverage:` line and the toolkit's own tests fail when a `cli.yaml` key, a rule or a setting is added without its text." Run: `uv run --directory prd-toolkit pytest -q -n auto tests/prd/test_site_docs_check.py tests/prd/test_site_docs_coverage.py tests/prd/test_site_docs_stale.py` expected T-315.1, T-315.2, T-341.4 and T-342.2 to pass and printed `4 failed, 4 passed`, each `site_docs.py --check` exiting 1 with `coverage: error: prd_error.arguments: no text for '--version CH-NNN'`, `coverage: error resolve: prd_error.resolve_output: no text for 'format_2_version'` and `coverage: error check: prd_error.check_findings: no text for 'change_number'`. The errors build of FR-518 (round 23663844) wrote the code and the kind.E rule but no commands.yaml text.
Resolution: T-341.4 [integration], PRD 39.1.2, fixed in 11e79b83
Recurrence of: E-196

### E-199 On a format-2 PRD a pending change raises no approval gate, and its title names the level, not the change number
Detected: 2026-12-15, build status-next FR-044
Classification: code bug
Confirmed: 2026-12-15, "Confirm the class (form)"
Touches: FR-044
Evidence: The FR-044 builder round (status-next, base 8c960bc6) stopped on a PRD gap and reported:
  QUESTIONS   FR-044 (features/status-next.md, Edge cases → AC-044.1): PRD gap. The edge case says that on a format-2 PRD `prd gates list` prints the approval gate as `Approve <slug> <CH-nnn>`.
  `approval_gate` in `prd-toolkit/scripts/prdlint/gates.py` (lines 135-160) reads the format-1 columns. It checks `last.cells[2].endswith("; pending")`, but on a format-2 row (`| Version | Change no. | Date | Change | IDs |`) that cell is the Date.
  It also titles the gate `Approve {slug} {last.cells[0]}`, which is the level, and its restate fallback reads `cells[2]` too.
  As things stand, a pending format-2 change gives no approval gate at all.
Explanation: I built a small PRD with one change waiting for approval and asked the inbox code for its approval card, once as an ordinary (format-1) PRD and once in the new change-number layout (format 2). The first gave the card "Approve orders 1.1.0"; the second gave no card at all. The PRD (FR-044, and the 39.2.0 change you approved) says the new layout shows the card as "Approve orders CH-nnn". So on a new-layout PRD the owner could never approve a change from the inbox. The PRD is right and the code is wrong, so it is a code bug, not a spec gap: the PRD does say what should happen. The code lives in the inbox, which no adopted area covers yet, so I write a failing test first, commit it alone, then fix the code and prove it with a red run.
Diagnosis: approval_gate in prd-toolkit/scripts/prdlint/gates.py reads the format-1 §14 columns: it requires `last.cells[2].endswith("; pending")`, but on a format-2 row (`| Version | Change no. | Date | Change | IDs |`) cells[2] is the Date and the Change cell is cells[3], so no gate is raised; it titles the gate `Approve {slug} {last.cells[0]}`, which on format 2 is the level `(minor)`, and its restate fallback slices cells[2]. Run (probe in a scratch clone, the recorded fixture of tests/test_change_approve.py, then the same PRD rewritten to format 2 with its verdict digest renewed): `uv run --directory prd-toolkit pytest -q -s tests/test_zz_probe_e199.py` printed `format 1: Approve orders 1.1.0`, `format-2 last row: [(minor), CH-002, 2026-11-04, Repeat lookups; pending, FR-002, AC-002.3, T-002.3]` and `format 2: None`; expected `format 2: Approve orders CH-002`. Account (FR-044 Edge cases, 39.2.0): "the titles `prd gates list` prints are `Approve <slug> <version>` (approval; on a format-2 PRD `Approve <slug> <CH-nnn>`, the change number)". gates.py lies outside every adopted Boundary (adoption.md: gates not started).
Resolution: fixed in 6aa3aa7276b8b90ab51f93ee3dedb83cd5d990ef, red run prd-toolkit/tests/test_gates_format2.py [unit]
Recurrence of: -

### E-200 T-019.2 failed once in the full integration run (its inner T-019.1 run exited 1) and passed when run alone
Detected: 2026-12-16, build briefs FR-354, FR-358, FR-359
Classification: spec gap
Confirmed: 2026-12-24, "yes, confirm all four as you recommend"
Touches: NFR-019
Evidence: build briefs FR-354, FR-358, FR-359, step 7 full run at 347032ca:
  command: uv run --directory prd-toolkit pytest -q -n auto tests/prd
  result: 1 failed, 2405 passed in 371.69s (0:06:11)
  FAILED tests/prd/test_nfr_uv_cache.py::test_session_end_deletes_test_cache_environments (@prd T-019.2)
  tests/prd/test_nfr_uv_cache.py:86: AssertionError (the inner run's exit)
  E + where 1 = CompletedProcess(args=['.../prd-toolkit/.venv/...test_nfr_uv_cache.py::test_uv_commands_and_git_hook_use_the_test_cache\n1 failed, 1 deselected in 24.89s\n', stderr='').returncode
  The inner pytest run of T-019.1 exited 1 inside the full parallel run.
  second run, alone: uv run --directory prd-toolkit pytest -q tests/prd/test_nfr_uv_cache.py
  result: 2 passed in 4.43s
  Not run again: a test that fails once and passes once is a nondeterminism defect.
Explanation: I ran this test once in a scratch copy of the repository with the Python package index unreachable, and it failed on the same check as in this entry: the commit made by its inner test run was refused, because the git hook could not download its packages. With the index reachable it passes, as the entry already records. The output of the original failure was lost, so I can show that a network fault makes this test fail this way, not that one happened that day. The PRD already says this test needs the network on every run, because its inner run starts from an empty cache. It does not say what should happen when a download fails, so one slow or refused download fails a full run with a message that does not show the cause. So this is a spec gap: the requirement itself (the test cache is used, then cleaned) was met. It is not a code bug, because no code broke that requirement. The nearest other class is an environment fault, and if you accept that this test simply needs a working network, that is the right one. E-194 and E-201 have the same cause, and one change can settle all three.
Diagnosis: Mechanism reproduced, original cause not proven (the inner run stdout was lost). In a scratch clone at e8879910 (uv 0.14.0, macOS), once, with the index unreachable, `UV_DEFAULT_INDEX=http://127.0.0.1:1/simple python -m pytest -q tests/prd/test_nfr_uv_cache.py::test_session_end_deletes_test_cache_environments`: expected the inner T-019.1 run to exit 0; printed `tests/prd/test_nfr_uv_cache.py:86: AssertionError` with the inner run at `1 failed, 1 deselected in 7.13s`, the line and the counts in the Evidence, and inside it `run_2 exit 1`, `error: Request failed after 3 retries in 6.2s`, `cause: Failed to fetch: http://127.0.0.1:1/simple/pyyaml/`. With the index reachable the Evidence holds `2 passed in 4.43s`. Root cause: T-019.2 points PRD_TEST_UV_CACHE at an empty folder, so the pre-commit hook that the inner T-019.1 commit runs makes uv fetch openapi-spec-validator, pyyaml and sqlglot from the index. The PRD line: testing.md Harness, Tools on the runner, `T-019.2 needs that access on every run: its inner session starts from an empty test cache of its own`; the NFR-019 edge cases say the same. Neither, nor AC-019.1 or AC-019.2, says what a failed fetch means for the case. Same root cause as E-194 and E-201.
Resolution: T-019.3 [integration], PRD CH-026, fixed in 9142029e926db8e289ae0ca3a244472ea97517fe
Recurrence of: -

### E-201 test_shim_runs_launcher_without_exec_bit failed once in the full unit run and passed when run alone
Detected: 2026-12-16, build prd-grammar FR-305
Classification: invalid requirement
Confirmed: 2026-12-24, "yes, confirm all four as you recommend"
Touches: NFR-019
Evidence: build prd-grammar FR-305, step 7 full run at c20dc929 (the round changed only prd-toolkit/references/prd-format.md):
  command: uv run --directory prd-toolkit pytest -q -n auto tests --ignore tests/prd
  result: 1 failed, 4213 passed, 1 skipped in 384.66s (0:06:24)
  FAILED tests/test_hooks_install.py::test_shim_runs_launcher_without_exec_bit (cites no T-id)
  The same command passed earlier on this branch: 4214 passed, 1 skipped (at 3daf4145 and at e17780b8).
  second run, alone: uv run --directory prd-toolkit pytest -q tests/test_hooks_install.py -k test_shim_runs_launcher_without_exec_bit
  result: 1 passed, 53 deselected in 22.89s
  Not run again: a test that fails once and passes once is a nondeterminism defect.
  Compare E-200: T-019.2 failed the same way in the full integration run and passed alone.
Explanation: I ran this test once in a scratch copy of the repository with the Python package index unreachable, and it failed: the git hook it runs could not download its packages, so the hook stopped with `Request failed after 3 retries` instead of passing. With the index reachable it passes, as the entry already records. Which check failed originally, and what it printed, was lost, so I can show that a network fault makes this test fail, not that one happened that day. The PRD says every uv command a test starts, a git hook included, uses the test session cache, which keeps its downloaded packages. This test gives its hook an empty cache of its own instead, so it downloads packages on every run. By that line the PRD is right and the test code is wrong, which makes this a code bug in the tests, not in the toolkit; it is not a spec gap, because the PRD does cover it. But the tests set their own cache on purpose, so the question is yours: do you want every test to use the session cache, as the PRD says, or may some tests keep an empty cache of their own? The first makes it a code bug, fixed in the tests; the second an invalid requirement, fixed in the PRD. E-194 has the same cause and the same question.
Diagnosis: Mechanism reproduced, original cause not proven (the assertion line and the hook stderr were lost). In a scratch clone at e8879910 (uv 0.14.0, macOS), once, with the index unreachable, `UV_DEFAULT_INDEX=http://127.0.0.1:1/simple python -m pytest -q tests/test_hooks_install.py::test_shim_runs_launcher_without_exec_bit`: expected the pre-commit hook to exit 0; printed `tests/test_hooks_install.py:489: AssertionError`, `error: Request failed after 3 retries in 5.3s`, `cause: Failed to fetch: http://127.0.0.1:1/simple/sqlglot/`, `assert (2 == 0)`. With the index reachable the Evidence holds `1 passed, 53 deselected in 22.89s`. Root cause: `run_hook()` sets UV_CACHE_DIR to an empty `hook-uv-cache` beside the test repository, `never the session's test cache` by its docstring, so uv fetches openapi-spec-validator, pyyaml and sqlglot on every run. 4 tests of that file call it. It contradicts AC-019.1, approved 2026-11-09, before run_hook was written (5b5445a7, 2026-11-14): ``While a pytest session over `prd-toolkit/tests/` runs, every uv command a test starts, a git hook's included, shall use the session's test cache``. T-019.1 checks only the hook of its own commit, so no case catches it. The hook behaviour FR-103 states is not in question. Same root cause as E-194; E-200 fails the same way, but its empty cache is one the PRD asks for.
Resolution: T-019.3 [integration], PRD CH-026, fixed in 9142029e926db8e289ae0ca3a244472ea97517fe
Recurrence of: -

### E-202 In a fresh home the launcher can run on Python 3.15, where pydantic-core has no wheel and the command fails
Detected: 2026-12-18, user report (/prd-toolkit:prd-error)
Classification: spec gap
Confirmed: 2026-12-18, "Confirm the class (form)"
Touches: FR-069
Evidence: User report (/prd-toolkit:prd-error), from the format-2 eval RED round 1 on 2026-12-17:
  In a fresh HOME, the launcher scripts/prd (uv python find --system ">=3.11", falling back to ">=3.11")
  lets uv pick a uv-managed or system Python 3.15. pydantic-core 2.46.5 (pulled in by
  openapi-spec-validator) has no cp315 wheel, so uv tries to build it from source and fails without a
  Rust toolchain, and the command fails (prd change land's commit hooks, prd lint).
  Four eval scaffolds (deploy, error, brief, change-set) failed inside land's commit hooks.
  The eval scaffold works around it by running `uv python install -q 3.14` first.
Explanation: I ran the prd command the way a new user would: a fresh home folder, no Python 3.11 or newer on the machine, inside a repository whose own uv settings pin package versions to an older date (the eval repositories pin 2026-10-01, a normal thing for a project to do). The launcher did what the PRD says: it found no system Python and let uv choose one, and uv downloaded the newest, 3.15. It also took the repository's own date pin, so it chose packages from before 3.15 had ready-built copies of pydantic-core, and had to compile pydantic-core, lazy-object-proxy and pyyaml from source. On this machine that meant downloading a 540 MB Rust toolchain first, and it then worked; in the eval sandbox the same compile failed and the command stopped. The PRD (AC-069.2) only says to fall back to any Python 3.11 or newer; it says nothing about the newest Python, or about the user's repository settings reaching the launcher's own package choice. So the code does what the PRD says, and the PRD is silent: a spec gap, not a code bug. It is not environment, because nothing on the machine was misconfigured. The question for you: should the launcher keep its package choice independent of the repository it runs in (ignore the repository's uv settings), cap the Python it asks for to versions its packages are known to ship for, or both?
Diagnosis: Root cause: the launcher execs `uv run --no-project --project <here> --python ">=3.11" …`; for the vendored copy `<here>` is `.prd-toolkit/` inside the user repository, and uv reads `[tool.uv]` from that repository's `pyproject.toml` above it, so its `exclude-newer` applies to the launcher's requirements; with no system Python >=3.11 (AC-069.2 fallback) uv installs CPython 3.15.3. Runs, each in a scratch clone with a fresh HOME and PATH=`<uv only>:/usr/bin:/bin`: (1) `sh .prd-toolkit/prd lint docs/prd/prd-toolkit` from the toolkit clone (no `[tool.uv]` above `.prd-toolkit/`): resolved `pydantic-core 2.50.5` (wheel `cp315-cp315-macosx_11_0_arm64`), no source build. (2) the same from a folder whose `pyproject.toml` sets `exclude-newer = "2026-10-01T00:00:00Z"`: also `2.50.5`, so the working directory alone does not pin it. (3) `deploy-format2-waits-for-land/scaffold.sh` with the 3.14 install removed, then `sh .prd-toolkit/prd lint docs/prd/greet` in that repo (its `pyproject.toml` sets `[tool.uv] exclude-newer = "2026-10-01T00:00:00Z"`): resolved `pydantic-core 2.46.5`, built from sdist (sdists of `pydantic-core`, `lazy-object-proxy`, `pyyaml`), maturin bootstrapped Rust into `~/Library/Caches/puccinialin` (540M), exit 0. PyPI: `pydantic-core 2.46.5` (2026-08-28) has 0 cp315 wheels; `2.50.5` (2026-11-19) has 30. RED 1 failed at that build: `cargo metadata exited with an error … maturin pep517 build-wheel … pydantic-core (v2.46.5) was included because openapi-spec-validator (v0.9.0) depends on pydantic (v2.13.5)`. AC-069.2: "If `uv python find --system ">=3.11"` exits other than 0 … the launcher shall exec the `uv run` line it ran before this area, with `--python ">=3.11"`"; the area intro and FR-069 say nothing of the host repository's uv settings or a Python ceiling. Related (not the same symptom): E-022, uv project discovery reaching the launcher through a `.venv`.
Resolution: T-069.2 [integration], PRD 40.0.0, fixed in 4542366b899fd0779dc35d93855e76e044a623d5
Recurrence of: -

### E-203 test_ledger_repo.py test_landed_state fails under ci-local.sh: the landed scaffold lint exits 1 on a skill the fresh home has not installed
Detected: 2026-12-18, failing test tests/test_ledger_repo.py::test_landed_state (scripts/ci-local.sh)
Classification: code bug
Confirmed: 2026-12-18, "Confirm the class (form)"
Evidence: scripts/ci-local.sh on prd/id-allocation at 75d597c1, 2026-12-18:
  ci-local: test-unit fail (every other job passed)
  FAILED tests/test_ledger_repo.py::test_landed_state - assert 1 == 0
  1 failed, 4236 passed, 1 skipped in 462.41s
  tests/test_ledger_repo.py:49:
    assert run(repo, "sh", str(PRD), "lint", DIR).returncode == 0
    where 1 = CompletedProcess(args=['sh', '<repo>/prd-toolkit/scripts/prd', 'lint', 'docs/prd/orders'],
    stdout="... superpowers:writing-plans' is not installed; if it is built into Claude Code, mark the row 'recommended'\n")
  ci-local runs test-unit under env -i with HOME set to a fresh folder.
  The plain unit run on this machine passed it earlier the same day: 4237 passed, 1 skipped.
  The test was added on this branch in 83240f3d and cites no T-id.
Explanation: I ran the new test file for the format-2 eval scaffold the way the CI job runs it, with a fresh, empty home folder. One of its four tests failed: after building the landed start state, it lints the PRD and expects a clean result, but lint reported that a skill the test PRD requires (superpowers:writing-plans) is not installed. On this machine, where that skill is installed, the same test passes. The rest of the unit suite never reads the real installed-plugins list: its fixtures point lint at a fixed test copy of that list, so a test gives the same answer on any machine and on CI. This test does not, so it passes or fails depending on what the person running it has installed. The PRD has no requirement for this test or the eval scaffold helper (no adopted area covers either), so the test and the suite own convention are the account, and the test breaks it: a code bug in the test, not a gap in the PRD. The fix is one change to the test: run its lint with the same fixed plugins list the other tests use.
Diagnosis: Root cause: `prd-toolkit/tests/test_ledger_repo.py` (added in 83240f3d) runs `sh prd-toolkit/scripts/prd lint docs/prd/orders` through its `run` helper with the caller environment, so lint resolves the orders fixture Skills registry row `| plans | superpowers:writing-plans | required |` against `~/.claude/plugins/installed_plugins.json` (`prdlint/packs.py`: `PRD_PLUGINS_FILE` or that path). The suite convention is to set `PRD_PLUGINS_FILE` to `tests/fixtures/installed_plugins.json` (`tests/conftest.py` fixtures `prd`, `ctx` and the facts PRDs; `tests/test_build_repo.py` env). Runs: (1) `scripts/ci-local.sh` (test-unit under `env -i HOME=<fresh>`): `FAILED tests/test_ledger_repo.py::test_landed_state - assert 1 == 0`, lint stdout `superpowers:writing-plans is not installed; if it is built into Claude Code, mark the row recommended`, expected exit `0`. (2) `env -i HOME=<fresh scratch dir> PATH=$PATH UV_CACHE_DIR=~/.cache/uv uv run --project prd-toolkit pytest -q -n auto prd-toolkit/tests/test_ledger_repo.py`: `1 failed, 3 passed`, the same assertion and output. (3) The plain unit run on this machine (superpowers installed) earlier on 2026-12-18: `4237 passed, 1 skipped`. No adopted Boundary covers `prd-toolkit/tests/test_ledger_repo.py` or `prd-toolkit/evals/scaffolds/ledger_repo.py` (eval-scaffolds covers only `prd-toolkit/evals/scaffolds/install_files.py`), so this is code no area covers, and the faulty code is the test itself.
Resolution: fixed in 164d1584d1ac803052ccc17a620c474d2c9c16a8, red run prd-toolkit/tests/test_ledger_repo.py [unit]
Recurrence of: -

### E-204 test_ledger_repo.py fails on the CI runner: prd change land in the scaffold helper cannot commit, git author identity unknown
Detected: 2026-12-18, failing test tests/test_ledger_repo.py (PR #178 CI test-unit)
Classification: code bug
Confirmed: 2026-12-18, "Confirm the class (form)"
URL: https://github.com/PRDAnvil/prd-toolkit/actions/runs/50346621164/job/155312795090?pr=178
Evidence: PR #178 CI, job test-unit (GitHub Actions run 50346621164, job 155312795090), 2026-12-18, at e50c1283:
  4 failed, 4236 passed, 1 skipped in 526.68s
  FAILED tests/test_ledger_repo.py::test_landed_state
  FAILED tests/test_ledger_repo.py::test_unreachable_state
  FAILED tests/test_ledger_repo.py::test_unlanded_branch_state
  FAILED tests/test_ledger_repo.py::test_main_moved_state
  each at tests/test_ledger_repo.py scaffold():
    r = run(repo, sys.executable, "-B", str(HELPER), str(repo), DIR, state)
    assert r.returncode == 0, r.stdout + r.stderr
  E AssertionError: prd change land docs/prd/orders failed (2):
  E   prd_change: internal error: RuntimeError: git commit failed: Author identity unknown
  E   *** Please tell me who you are.
  scripts/ci-local.sh on macOS passed the same commit (test-unit 4240 passed, 1 skipped).
Explanation: GitHub CI ran the new tests for the format-2 eval scaffold helper on a Linux runner, and all four failed while building their start states: the helper asks the toolkit to land a change, landing makes a git commit, and git refused because it did not know who the author was. On a Mac, git guesses a name from the computer account, so my local runs passed; the CI runner has no such fallback. I made the same failure happen here by turning git guessing off. The helper itself already gives every git command it runs a fixed test identity (Eval, eval@example.com); its one path that commits through the toolkit (landing) does not, so it depends on the machine. No requirement in the PRD covers this helper, so its own convention is the account, and the helper breaks it: a code bug in the helper, not a gap in the PRD and not the runner fault, since CI runners are meant to start with no git identity. The fix: the helper runs its toolkit commands with that same test identity.
Diagnosis: Root cause: `prd-toolkit/evals/scaffolds/ledger_repo.py` passes `IDENTITY = ("-c", "user.name=Eval", "-c", "user.email=eval@example.com")` to every `git` call (`git()`), but its `prd()` wrapper runs `sh scripts/prd change land <prd>` with the caller environment, and `land` commits (`docs(prd): land ...`) with whatever identity git finds. The ID claim is unaffected: `prdlint/change.py` sets `GIT_AUTHOR_*`/`GIT_COMMITTER_*` for its own commit. Runs: (1) PR #178 CI test-unit (ubuntu runner, no global git identity): `4 failed, 4236 passed, 1 skipped`, each of `tests/test_ledger_repo.py::test_landed_state`, `test_unreachable_state`, `test_unlanded_branch_state`, `test_main_moved_state` failing in `scaffold()` at `assert r.returncode == 0` with `prd change land docs/prd/orders failed (2): prd_change: internal error: RuntimeError: git commit failed: Author identity unknown`; expected exit `0`. (2) `scripts/ci-local.sh` on macOS at the same commit: test-unit `4240 passed, 1 skipped` (git guesses the identity from the system account). (3) `env -i HOME=<fresh> ... GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=user.useConfigOnly GIT_CONFIG_VALUE_0=true uv run --project prd-toolkit pytest -q -n auto prd-toolkit/tests/test_ledger_repo.py`: the same four failures and message. No adopted Boundary covers `prd-toolkit/evals/scaffolds/ledger_repo.py` (eval-scaffolds covers only `prd-toolkit/evals/scaffolds/install_files.py`), so this is code no area covers.
Resolution: fixed in 9d48a8fd222614427c5c034e23b9fde902732f90, red run prd-toolkit/tests/test_ledger_repo.py [unit]
Recurrence of: -

### E-205 prd change land writes the new version but leaves the README blocks prd_block.py writes at the old one, so hooks check reports them stale after every land
Detected: 2026-12-18, failing test test_vendored_copy.py and CI job prd-lint, PR #179
Classification: invalid requirement
Confirmed: 2026-12-18, "Confirm the class (form)"
Touches: FR-515
URL: https://github.com/PRDAnvil/prd-toolkit/actions/runs/50432633352
Evidence: PR #179 (format-2 migration of this PRD), after prd change land wrote 40.0.2 at 06b0814a.
  land commit 06b0814a changed only CLAUDE.md and docs/prd/prd-toolkit/prd.md.
  GitHub CI run 50432633352, job prd-lint: fail.
  ci-local.sh prd-lint job printed:
    stale: docs/prd/prd-toolkit/README.md; run prd_block.py docs/prd/prd-toolkit
    stale: docs/prd/README.md; run prd_block.py docs/prd/prd-toolkit
  test-unit, locally and in CI: 1 failed, 4239 passed, 1 skipped
    FAILED tests/test_vendored_copy.py::test_the_vendored_copy_matches_the_plugin - AssertionError: stale: docs/prd/prd-toolkit/README.md; run prd_block.py docs/prd/prd-toolkit
  docs/prd/prd-toolkit/README.md after land: Version 40.0.1 · Approved · Owner: Ivan Histand · Updated 2026-12-18
  docs/prd/README.md after land: | [prd-toolkit](prd-toolkit/) | 40.0.1 | Approved | …
  Worked around on the PR by running prd block docs/prd/prd-toolkit and committing both READMEs (ea355cd6); CI then passed.
Explanation: I made a scratch copy of the repository at the approval commit of the format-2 migration, before it landed, and ran the hooks check there: it passed. I then ran land, which wrote the new version 40.0.2, and ran the hooks check again: it failed, naming the PRD folder's README and the README of the PRD list as stale, because both still say 40.0.1. The PRD's requirement for land lists exactly what it writes and commits: the PRD file, the deploy log, and the PRD block in CLAUDE.md. It does not name the two README files, which hold the same generated block with the version in it, and the hooks requirement says any of those three files that is out of date fails the check. So land does exactly what its requirement says, and what it says leaves the repository failing CI after every landing. That makes it an invalid requirement (the requirement is wrong), not a code bug (which would mean land breaks a line of its requirement; it breaks none). It is not a spec gap either, because the requirement does not stay silent: it names the files, and the list is incomplete. The fix is a change to the land requirement so it refreshes and commits every file that holds the generated block, not only CLAUDE.md.
Diagnosis: Run: a probe in a scratch clone of this repository at f06469f8 (`docs(prd): approve prd-toolkit CH-001`, format 2, §14 row `(patch) | CH-001`, `version: 40.0.1`), with the clone's origin main at e40b62da. `uv run --directory prd-toolkit python scripts/prd_hooks.py check ../docs/prd/prd-toolkit` before land: `before-land-check-exit=0`, nothing printed. `.prd-toolkit/prd change land docs/prd/prd-toolkit`: `landed CH-001 as 40.0.2`, commit `55c26b84 docs(prd): land CH-001 as 40.0.2` changing only `CLAUDE.md` and `docs/prd/prd-toolkit/prd.md`. The same check after land: `stale: docs/prd/prd-toolkit/README.md; run prd_block.py docs/prd/prd-toolkit`, `stale: docs/prd/README.md; run prd_block.py docs/prd/prd-toolkit`, `after-land-check-exit=1`. Root cause: AC-515.4 says land shall write `prd.md`'s §14 and frontmatter and, `when the repository root's CLAUDE.md exists and git does not ignore it, write its managed block as prd_block.py renders it for the folder`, and AC-515.5 `shall then stage prd.md and that CLAUDE.md and commit`; `land` in `prd-toolkit/scripts/prdlint/change.py` (the `_prd_block()` call before `paths.append("CLAUDE.md")`) does exactly that. AC-111.1 says `When check or check --ci runs and a managed block file of AC-104.1 is not what prd_block.py would write now, the hooks command shall print stale: <file>; run prd_block.py <prd>, <file> relative to the top, and exit 1`, and the managed block files are CLAUDE.md, the PRD folder's README.md and the parent README.md, whose blocks name the version. So following AC-515.4 and AC-515.5 to the letter leaves two managed block files stale after every land that writes a version, and the generated CI's `prd-lint` job (`hooks check --ci`) and `tests/test_vendored_copy.py` fail. The fix is an FR-515 change: AC-515.4 writes every managed block file of AC-104.1 that exists (git-ignored CLAUDE.md excepted, as AC-111.3), AC-515.5 stages them, and AC-515.8 counts them.
Resolution: T-515.10 [integration], PRD CH-002, fixed in 96c996ffa1dad787c522f929cbc33e892fe8c34e
Recurrence of: -

### E-206 A brief figure reference inside an inline SVG is never filled
Detected: 2026-12-19, user report (/prd-toolkit:prd-error)
Classification: spec gap
Confirmed: 2026-12-19, "Confirm the class (form)"
Touches: FR-362, FR-356
Evidence: User report (/prd-toolkit:prd-error), first recorded 2026-12-10 on branch prd/brief-svg-figure-ref as E-181, a number main has since given another entry; re-recorded under the ID ledger.
  A brief whose figure reference {{F<n>}} sits inside an inline SVG block is never filled.
  prd brief render lifts SVGs out of the text before it fills figure references, so the literal {{F1}} reaches the page.
  AC-362.6 says the page writes each figure reference {{F<n>}} as the figure's value.
  Found by a pack renderer that draws a dashboard wireframe as an SVG; it works around this by drawing the figure's value into the SVG itself and putting {{Fn}} in a markdown block after the SVG.
Explanation: I took the briefs tests' own sample brief, put a small drawing (an SVG) holding the figure reference {{F1}} inside its first paragraph, and rendered it on today's main. Check passed and render wrote the page, but the drawing on the page still reads {{F1}}: the number was never put in. The PRD says every figure reference is written as the figure's value followed by a superscript footnote number, or as a table for a table figure. Inside a drawing that cannot be done as written: the PRD's own list of tags that break a drawing in the browser names both the superscript tag and the table tag. So the PRD is silent on what a reference inside a drawing should become, which is a spec gap rather than a code bug (a code bug would mean the PRD's rule could be followed and the code did not). Which do you want: (1) a single-number figure inside a drawing is written as plain text with its footnote number drawn in the drawing's own way, and a table figure inside a drawing is refused by check; or (2) check refuses any figure reference inside a drawing, so a pack's renderer keeps drawing the number itself and puts the reference beside the drawing, as the looker pack does today?
Diagnosis: Run: a probe in a scratch clone of main at `b1519874` (`uv run --directory prd-toolkit python <tmp>/probe.py <tmp>/repo <tmp>/work`), the fixture `B0` of `tests/prd/briefs_support.py` with `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 40"><text x="10" y="25">Orders: {{F1}}</text></svg>` added after the first `{{F1}}` of `docs/prd/orders/briefs/reports.md`, then `BRIEF check R` and `BRIEF render R --out out.html`. Expected by AC-362.6 (`The page shall write each figure reference {{F<n>}} as the figure's value ... each followed by a superscript footnote number`): F1's value in the SVG. Printed: `check exit: 0`, `render exit: 0 wrote out.html` and the page's SVG `<text x="10" y="25">Orders: {{F1}}</text>`. Root cause: `render_page` in `prd-toolkit/scripts/prd_brief.py:506-533` replaces each SVG with a `BRIEFSVGSLOT<k>X` token before it fills `{{F<n>}}` and puts the SVGs back after, so a reference inside an SVG is never filled and gets no footnote. Why spec gap: AC-362.6's form is a value with a `<sup>` footnote or a `<table>`, and the HTML breakout elements of features/briefs.md (`sup`, `table`) end an SVG in the browser, so the AC cannot be followed inside one; no AC says what a reference inside an SVG is written as, and AC-356.2 (`brief-figure`) accepts it as a reference. Re-recorded from E-181 of branch prd/brief-svg-figure-ref (confirmed there 2026-12-10), a number main gave another entry.
Resolution: T-356.9 [integration], PRD CH-003, fixed in e9c55142736c01cdbcf2878a22ea19558515811d
Recurrence of: -

### E-207 prd gates wait exits 1, "not pending", when the PRD folder cannot be read at one of its looks
Detected: 2026-12-19, adoption extract of gates (prd-toolkit/scripts/prdlint/gates.py:734 @cb33d856)
Classification: code bug
Confirmed: 2026-12-21, "Confirm the class (form)"
Touches: FR-539
Explanation: What was run: the toolkit's own test for this case, which starts prd gates wait on a pending gate with a six-second timeout, moves the PRD's prd.md aside for three seconds, then puts it back. What it printed: wait ended while prd.md was still aside, with exit 1 and an answer whose choice is empty, the same as if the gate had gone away with nobody answering. What the PRD says: AC-539.4, a PRD folder that cannot be read at one of wait's looks counts as pending at that look, and a later look decides; so wait should still be running when prd.md comes back, and end on its timeout. Why a code bug and not an invalid requirement: the PRD line is right and matches its sibling, AC-544.5, which the inbox's standby already follows; only wait does the opposite, so the code is wrong and the PRD stays as it is.
Diagnosis: reproduced at 869aa81f: `uv run --directory prd-toolkit pytest -q -rxX tests/prd/test_gates_wait.py::test_wait_unreadable_folder` printed `XFAIL ... E-207: wait exited 1 while prd.md was moved aside, its stdout one JSON line with choice null`, `1 xfailed`; AC-539.4 expects wait still running when prd.md is moved back, then `exit 3` and `prd_gates: timed out waiting for error-class:E-001`. Root cause: `_wait`'s `pending()` (prd-toolkit/scripts/prdlint/gates.py:734-738) catches any exception from `model.load(root)` and returns False, so an unreadable PRD folder reads as the gate gone and `gone()` returns exit 1 after GRACE. AC-539.4: "If the PRD folder cannot be read at one of `wait`'s looks (a write in progress, or `prd.md` gone), the gates command shall count the gate as pending at that look, and a later look shall decide." The standby check `_pending` (prd-toolkit/scripts/prd_gates.py:158-165) returns True on the same exception, as AC-544.5 says, and T-544.5 passes, so FR-544 is not affected.
Resolution: T-539.4 [integration], PRD 43.1.1, fixed in 335c6c7fa98d351adc101c6a1408c3e8abd77771
Recurrence of: -

### E-208 The 0.8.13 changelog says prd gates list --worktrees lists an entry's error-class gate in every worktree; the code lists only other worktrees' approval gates
Detected: 2026-12-19, adoption extract of gates (prd-toolkit/scripts/prdlint/gates.py:307 @cb33d856)
Classification: not a defect
Confirmed: 2026-12-21, "yes, not a defect is the correct class"
Touches: FR-522
Explanation: I ran the gates list in a scratch copy of the repository with two worktrees, A and B, at today's main. With an error entry proposed only in B, B listed its error-class gate and A, run with --worktrees, listed nothing. With the entry proposed in both, A with --worktrees listed the gate once, as its own. The PRD says --worktrees adds only other worktrees' approval gates, never a gate of another kind, an error-class gate included (your answer in the gates adoption, 2026-12-19). That is what ran. The 0.8.13 line sits under Known limits, beside the fix that made the inbox show an entry's card once across worktrees: it says the command line does not fold them, so each worktree that holds the entry still lists its gate. That is also what ran; the line does not claim --worktrees brings another worktree's error-class gate in. Not a defect, because the code and the PRD agree and the line, read where it stands, is true of 0.8.13 and of today; nothing changes. It would be a spec gap only if you want the changelog's history lines held to a PRD rule, which the release area does not state today.
Diagnosis: not a defect: FR-522 AC-522.1 says `When prd_gates.py list <prd_dir> --worktrees is run, the gates command shall list, beside this folder's own gates, the approval gate of the same PRD folder in each other non-bare worktree`, and its edge case `--worktrees adds no gate of another kind from another worktree, an error-class gate included (the owner, 2026-12-19, E-208)`. Probe in a scratch clone of b3bccb6e (worktrees repo and wt-b, E-183 set to `Classification: code bug` by hand in the scratch copy): in wt-b `prd gates list docs/prd/prd-toolkit` printed `error-class:E-183 …`; in repo `prd gates list docs/prd/prd-toolkit --worktrees` printed nothing (AC-522.1 expects no error-class gate from wt-b). With E-183 proposed in both, `prd gates list docs/prd/prd-toolkit --worktrees --json` in repo printed one gate, `"id": "error-class:E-183"`, with no `path`. `prd-toolkit/CHANGELOG.md:104`, under 0.8.13 Known limits (written by 8eea1126, the 0.8.13 release, beside its fix of one inbox card per entry), says `prd gates list --worktrees still lists its error-class gate in every worktree that holds the entry`: each worktree lists its own copy, as the probe shows. The release area (FR-268 to FR-277) states no rule on what a changelog history line says.
Resolution: not a defect: FR-522 AC-522.1 and its edge case say `--worktrees adds no gate of another kind from another worktree, an error-class gate included`, which the probe showed; the 0.8.13 Known limits line says each worktree that holds the entry lists its own gate, which holds too
Recurrence of: -

### E-209 prd change land leaves live (since CH-nnn) and the section 11 Since cell unversioned on a format-2 PRD
Detected: 2026-12-19, adoption of gates, step 3 (CH-004)
Classification: spec gap
Confirmed: 2026-12-21, "Confirm the class (form)"
Touches: FR-515, FR-305, FR-516
Evidence: Found while adopting the gates area on the format-2 PRD docs/prd/prd-toolkit (change CH-004).
  Adoption step 3 marks each confirmed requirement `Status: live (since <version>)`, and record copies it into the section 11 Since cell.
  On format 2 a branch never knows its version; the changing-prds skill says what names a change before it lands names CH-nnn,
  and prd-format.md gives that form only for a removal: `removed (since CH-nnn)` and `(removed in CH-nnn)`.
  prd change land (prdlint/change.py land) rewrites the section 14 rows, the frontmatter version, operations.md Deployed rows
  and the managed blocks; it rewrites no `(since CH-nnn)` on a Status line and no section 11 Since cell.
  So 39 blocks of features/gates.md and their section 11 rows say `live (since CH-004)` after the land, not the landed version.
  Lint accepts it (model.py reads any text in `(since ...)`), and section 14's Change no. column maps CH-004 to its version.
Explanation: What was run: in a scratch copy of the repository, the step that gives a format-2 change its version (prd change land) was run again, with the code now on main, on the gates adoption branch just before it landed. What it printed: it gave the two changes their versions (CH-004 became 43.1.0, CH-009 became 43.1.1) in the changelog and the version line, but the 39 gates requirements the adoption marked live still read "live (since CH-004)", and so do their 39 rows in the requirements index. Lint passes. What the PRD says: the land requirement lists exactly what land rewrites (the changelog rows, the version line, the generated blocks and the Deployed rows), and nothing about a "live (since ...)" status; the PRD gives a change-number form only for removed items, and the one line about "live (since X.Y.Z)" assumes it is written on main after a deploy, never on a branch before its version is known. Why spec gap: the code does what the PRD says, and the PRD is silent on what an adoption branch writes for "live (since ...)" on a format-2 PRD and on whether land should version it; not a code bug, because no line says land rewrites it. The fix is a PRD change that decides it (for example, land rewrites each "(since CH-nnn)" and Since cell of its own changes to the landed version, as it already does for Deployed rows), then a build.
Diagnosis: Probe in a scratch clone at 874ed41e (the adopt-gates branch after its merge of main, CH-004 and CH-009 unlanded), local main at ea521c9c, remote removed: `/…/e209/.prd-toolkit/prd change land docs/prd/prd-toolkit` (main 3a1f6e2b code) printed `landed CH-004 as 43.1.0`, `landed CH-009 as 43.1.1`, exit 0, commit `docs(prd): land CH-004, CH-009 as 43.1.1`. After it `grep -c "live (since CH-004)" features/gates.md` printed `39`, `grep -c "live (since 43.1.0)"` printed `0`, and 39 §11 rows read `| live | features/gates.md | CH-004 |` (e.g. `| FR-520 | The gates command's own arguments | live | features/gates.md | CH-004 |`); `prd lint` exit 0. Root cause: AC-515.4 and AC-515.9 name what land writes (§14 rows, frontmatter `version:`/`updated:`, managed blocks, `operations.md` Deployed rows) and nothing else, so land leaves Status `(since CH-nnn)` and §11 Since cells as they are; AC-305.7 gives the CH-nnn form only for `(removed in CH-nnn)` and `Status: removed (since CH-nnn)`; FR-516's edge case says `a block's Status: live (since X.Y.Z) is written on main after a deploy, so a branch names main's version there or one below it`, which an adoption branch (adopting-prds step 3 marks confirmed blocks `live (since <version>)` before landing) does not follow; AC-125.6 lint takes any text in `(since …)`. No AC states the format-2 form of `live (since …)` or that land versions it.
Resolution: T-515.15 [integration], PRD CH-010, fixed in 9523f762bbc51b53acfc1ff6e04d5a859b629ab8
Recurrence of: -

### E-210 the help catalogue covers none of the prd_gates and prd_confirm contract items the gates adoption added, so site_docs.py --check prints 16 coverage findings
Detected: 2026-12-19, build-gate level integration, adoption of gates
Classification: code bug
Confirmed: 2026-12-21, "Confirm the class (form)"
Touches: FR-315, FR-341, FR-342
Evidence: build-gate level integration, adoption of gates, prd/adopt-gates at 38139bdd plus the uncommitted adopted row and AC-544.3 wording:
    uv run --directory prd-toolkit pytest -q -n auto tests/prd
    FAILED tests/prd/test_site_docs_check.py::test_check_names_missing_and_differing_pages[D0-DW]
    FAILED tests/prd/test_site_docs_check.py::test_check_after_write_is_clean[D0-DW]
    FAILED tests/prd/test_site_docs_coverage.py::test_repository_sources_give_no_coverage_finding[D0]
    FAILED tests/prd/test_site_docs_stale.py::test_check_names_stale_pages[D0-DW]
    4 failed, 2516 passed, 1 xfailed
  uv run --script scripts/site_docs.py --check prints 16 coverage findings, the first:
    coverage: prd_gates.arguments: covered by no entry
    (then prd_gates.output_more ... prd_confirm.items_body)
  On the adoption's base cb33d856, in a scratch worktree, the same three test files: 8 passed,
  and site_docs.py --check prints no coverage line.
Explanation: I ran the toolkit's three site-docs test files after the gates area was written into the PRD. Four tests failed: the docs-site check printed sixteen coverage lines, one for each new part of the gates and confirm commands' contract that no help entry describes (eight for gates, such as its arguments, its answer log and its inbox routes, and eight for confirm, which has no help entry at all). The PRD says the repository's own sources give no such finding, so that a command item added without its help text is caught. That is what happened: the PRD is right and the help catalogue is missing the text, so this is a code bug (the catalogue is code of the help area), not an invalid requirement, which would mean the rule itself is wrong. It is the same gap E-167 had for publish, now for gates.
Diagnosis: reproduced at e8476869: `uv run --directory prd-toolkit pytest -q -n auto tests/prd/test_site_docs_check.py tests/prd/test_site_docs_stale.py tests/prd/test_site_docs_coverage.py` printed `4 failed, 4 passed`; `uv run --script scripts/site_docs.py --check` printed sixteen lines `coverage: <item>: covered by no entry`, for `prd_gates.arguments`, `prd_gates.output_more`, `prd_gates.exit_codes_more`, `prd_gates.answer_log`, `prd_gates.answering_marker`, `prd_gates.waiting_marker`, `prd_gates.lock_file`, `prd_gates.routes`, `prd_confirm.invocation`, `prd_confirm.output`, `prd_confirm.exit_codes`, `prd_confirm.answers_file`, `prd_confirm.decisions`, `prd_confirm.exclude_line`, `prd_confirm.routes` and `prd_confirm.items_body`; on cb33d856 the same files printed `8 passed` and the check no coverage line. AC-341.4: `The repository's own sources shall give no finding of this block, so that --check, run against a site whose pages the script has just written, prints no coverage: line and the toolkit's own tests fail when a cli.yaml key, a rule or a setting is added without its text.` Root cause: the gates extraction gave contracts/cli.yaml's `prd_gates` item eight new keys and added the `prd_confirm` item; the help catalogue (prd-toolkit/references/help/commands.yaml) covers only the older `prd_gates` keys (its `gates` entries) and holds no entry for `prd_confirm`. The catalogue is the help area's (Boundary `prd-toolkit/references/help/**`).
Resolution: T-341.4 [integration], PRD CH-009, fixed in 00143b4976ccf201d433c8128b0887b4e9932bf9
Recurrence of: E-167

### E-211 prd-tester guard prints the path line for every refusal, so a refused chain segment or a grep option after the pattern reads as a path problem
Detected: 2026-12-20, user report (/prd-toolkit:prd-error), GitHub issue #186
Classification: invalid requirement
Confirmed: 2026-12-20, "Confirm the class (form)"
Touches: FR-327, FR-333, FR-336
URL: https://github.com/PRDAnvil/prd-toolkit/issues/186
Evidence: GitHub issue PRDAnvil/prd-toolkit#186, found on prd-toolkit 0.8.43 area adoption dry runs (guard unchanged in 0.8.44).
  The prd-tester guard prints the path line for refusals that are not about a path:
  prd-tester may only run under: <scratchpad>, <worktree>/prd-toolkit/tests
  A chained command (three dry runs, absolute paths, same working directory each time):
  REFUSED   uv run python -m py_compile <dry-run dir>/a.py <dry-run dir>/b.py ... && echo ok
  ACCEPTED  uv run python -m py_compile <dry-run dir>/a.py <dry-run dir>/b.py ...
  A grep option after the pattern (a correct refusal, mislabelled):
  REFUSED   grep -rn -B 2 -e '@prd T-' <test root> --include='test_x_*.py'
  ACCEPTED  grep -rn --include='*.py' -e '@prd T-' <test root>
  Reported cause: Context.deny(verb, reason=None) accepts a reason, but the command check builds one deny = ctx.deny("run") up front and raises it for every refusal.
  Asked for: a reason at each refusal site, the path line alone only for refusals about a path outside the roots.
Explanation: What was run: the tester guard, fed the four commands from the issue as a prd-tester Bash call, from a scratch clone. What it printed: the py_compile command chained with `&& echo ok` and the grep with `--include=` after the pattern were both refused with only the line `prd-tester may only run under: <test root>`; the same commands without the echo, and with the option before the pattern, were allowed. So the refusals are right, but the line names only the allowed folders, though every path in both commands was already inside them, which sends a reader to look at paths. What the PRD says should happen: a refusal of a chain segment or of a grep option prints the allowed-folders line for run, and adds a reason only when the harness-command rule gives one. Its test cases pin that bare line, word for word, for every such refusal. Why this class: the guard does exactly what the PRD says, so it is not a code bug. It is not a spec gap either, though that is the nearest class (and your first read): a spec gap means the PRD says nothing about what happened, and here its acceptance criteria and test cases say precisely what is printed, a line with no reason. The PRD is wrong, not silent: the line it asks for is correct but does not say what was refused. Both classes take the same route, a PRD change that gives each kind of refusal a reason and keeps the folders line alone for a path outside the roots, then a fixes build, and it is a major version either way, because the pinned test cases change.
Diagnosis: Reproduced by a probe in a scratch clone at f3278052 (toolkit 0.8.45): the guard run on a hook input with agent_type `prd-toolkit:prd-tester`, tool Bash, cwd the clone. `uv run python -m py_compile <repo>/prd-toolkit/tests/test_a.py <repo>/prd-toolkit/tests/test_b.py && echo ok` printed exit 2 and `prd-tester may only run under: <repo>/prd-toolkit/tests`; without `&& echo ok` exit 0, nothing printed. `grep -rn -B 2 -e '@prd T-' <repo>/prd-toolkit/tests --include='test_x_*.py'` printed exit 2 and the same line; `grep -rn --include='*.py' -e '@prd T-' <repo>/prd-toolkit/tests` exit 0. The PRD expects that output: the area preamble says "Refuse with read (or write, or run) means printing FR-327's line for that verb and exiting 2", AC-327.1 says the line is `prd-tester may only <verb> under: <folders>` and "When FR-335 gives a reason, it continues with ` (prd_tester_guard: <reason>)`"; AC-333.5 says a segment that is none of the allowed commands "the guard shall refuse with run", and AC-336.2 says an option after the first operand makes "the guard shall refuse with run". Test cases T-333.1, T-333.3, T-333.4, T-333.5, T-333.7, T-333.9, T-333.10 and T-336.2 expect stderr exactly `<RUN>\n`, and T-336.3 exactly `<READ>\n`, for refusals that are not about a path (no file operand, a glob in an operand) beside ones that are. Root cause in the code, matching the PRD: prd-toolkit/scripts/prd_tester_guard.py check_bash builds one `deny = ctx.deny("run")` and raises it at every refusal of _segments, _check_segment and _check_grep; Context.deny(verb, reason) adds a reason only where the FR-335 checks pass one. Not a code bug: the code prints what AC-327.1, AC-333.5, AC-336.2 and their test cases say. Not a spec gap: the output is stated and pinned, not left unsaid. Invalid requirement: those ACs and cases ask for a reasonless line where the refusal is not about a path. Fix route: a /prd-toolkit:prd-change in tester-guard giving each refusal kind of FR-333 and FR-336 a reason, keeping the bare folders line for a path outside the roots, revising the pinned cases of FR-333 and FR-336 (major, since they expect the exact line), then `/prd-toolkit:prd-build tester-guard <IDs> --fixes E-211`.
Resolution: T-333.5 [integration], PRD CH-007, fixed in f0eea0c7fd72ca4121ec238a2764948653c52c4d
Recurrence of: -

### E-212 prd error check prints a false `Reopened: added without its Confirmed:` once its range crosses the merge commit of a branch that confirmed, reopened and confirmed an entry again
Detected: 2026-12-21, user report (/prd-toolkit:prd-error), GitHub issue #197
Classification: invalid requirement
Confirmed: 2026-12-21, "Confirm the class (form)"
Touches: FR-349, FR-252
URL: https://github.com/PRDAnvil/prd-toolkit/issues/197
Evidence: GitHub issue #197, seen with the vendored 0.8.47 in an adopting repository, on an environment entry.
  On main the entry is unclassified: no Confirmed: line and no Reopened: line.
  On a branch cut from main: prd error propose, then a confirm from the inbox (Confirmed: written);
  prd error reopen (the Confirmed: line becomes Reopened: ...; was Confirmed: ...);
  propose again, and confirm again from the inbox (a new Confirmed: line).
  prd error check <start>..<branch tip> exits 0.
  The branch is merged into main with a merge commit (gh pr merge --merge).
  prd error check <branch tip>..<merge commit> exits 1 and prints:
  errors.md: E-nnn: Reopened: added without its Confirmed:
  So does every later range that crosses the merge, such as the entry's whole loop from its start to its resolution.
  The issue suspects the same of Confirmed: changed and Classification: changed after Confirmed: across a merge.
Explanation: In a scratch clone I ran an entry through its loop on a branch, one commit per ledger write (propose, confirm, reopen, propose, confirm), merged the branch with a merge commit, and ran `prd error check` over the branch alone and then across the merge. Over the branch it printed nothing and exited 0. Across the merge it exited 1 with `errors.md: E-212: Reopened: added without its Confirmed:`. Two more branches showed the other two suspects of the issue the same way: a branch that reopens a confirmed entry, proposes another class and confirms it gets `Classification: changed after Confirmed:` across its merge, and a branch that reopens and confirms a confirmed entry twice gets `Confirmed: changed` beside the Reopened finding. The PRD tells the check to do this: AC-349.5 says a merge commit is compared with each of its parents, and the edge cases of FR-252 repeat it, so against main the whole loop of the branch reads as one write, which AC-252.3 and AC-349.4 then report. The class is invalid requirement and not code bug: the code does what AC-349.5 says, and the AC is wrong, because it judges a second time, as one write, changes the check already judged commit by commit on the branch. The fix revises AC-349.5 and its test cases first, and the code follows.
Diagnosis: Root cause: `check_findings` in prd-toolkit/scripts/prdlint/errors.py compares the ledger of a merge commit with the ledger at each parent (`for parent in parents`), as AC-349.5 says: "When a commit of the range has more than one parent, the check command shall compare its errors.md with errors.md at each of its parents." Compared with the first parent, every write the branch made to an entry is one write, so `_structure` and `errorreopen.findings` report a loop that is clean commit by commit; the comparison with the second parent finds the two ledgers equal. Probe in a scratch clone, on E-212 itself, one commit per ledger write, each branch merged with `git merge --no-ff`. A, the first parent holds the entry unclassified and the branch runs propose, confirm, reopen, propose, confirm: `prd error check docs/prd/prd-toolkit m0..a-loop` printed nothing, exit 0; `prd error check docs/prd/prd-toolkit a-loop..a-main`, a range that holds the merge commit alone, printed `errors.md: E-212: Reopened: added without its Confirmed:`, exit 1, which is what AC-349.5 and AC-252.3 ("one Reopened: line more or several that AC-252.1 does not account for") expect and what the report calls false; `m0..a-main` printed the same line, exit 1. B, the first parent holds the entry confirmed as environment and the branch runs reopen, propose code bug, confirm: `b0..b-loop` printed nothing, exit 0; `b-loop..b-main` printed `errors.md: E-212: Classification: changed after Confirmed:`, exit 1, as AC-349.4 expects of one write. C, the first parent holds the entry confirmed and the branch reopens and confirms it twice: `b0..c-loop` printed nothing, exit 0; `c-loop..c-main` printed `errors.md: E-212: Confirmed: changed` and `errors.md: E-212: Reopened: added without its Confirmed:`, exit 1. D, as A with a commit on the first parent between the branch point and the merge: `d1..d-main` printed `errors.md: E-212: Reopened: added without its Confirmed:`, exit 1. T-349.5 expects the same comparison from the other side: a `Detected:` change made on the first parent before the range starts is reported at the merge, against the second parent.
Resolution: T-349.10 [integration], PRD CH-011, fixed in 704b025d639821e127e3bfe6cfe9b4a20537cb5c
Recurrence of: -

### E-213 prd error check judges a deploy run against the range head's runbook, so a run that finished an environment reports `did not finish` after a later change renumbers that environment's steps
Detected: 2026-12-21, GitHub issue #202 (adopting repository)
Classification: spec gap
Confirmed: 2026-12-21, "Confirm the class (form)"
Touches: FR-351, FR-347
URL: https://github.com/PRDAnvil/prd-toolkit/issues/202
Evidence: GitHub issue #202, from an adopting repository (Incise), vendored 0.8.47 and again 0.8.50:
  prd error check reports errors.md: E-nnn: run <run id> did not finish <env> for an environment entry
  resolved by a deploy run that did finish that environment, once a later PRD change adds a step to it.
  The release runbook ended the app-store environment at step 10. Two environment entries were resolved
  with prd error resolve ... --run <id> by a run that logged pass for step 10 and ended prd-deploy: done step=10,
  and prd error check was clean. A patch change then inserted a new step 2, so app-store now ends at step 11.
  Every check range whose head is past that change reports both resolutions as run <id> did not finish app-store;
  the same range ending just before the change exits 0.
  Reproduction: a runbook whose environment prod ends at step N; run R logs pass for step N and ends done step=N;
  an environment entry resolved with --run R, committed, check exits 0; a later approved change inserts a step
  before prod's steps, so prod ends at N+1; check over the same range exits 1: run R did not finish prod.
  Reported cause: the resolution is judged against the PRD at the range's head, whose runbook gives each
  environment's last step; the run's log was written under the older runbook.
  Follow-ups on the thread: the Detected step of a failed run can map to a different environment under a
  renumbered runbook (Incise E-091: deploy run 20261221T184452Z-all, step 8, where step 8 moved from the
  app-store approval to a testflight step), and a by-hand deploy record should resolve no environment entry.
Explanation: What was run: a probe in a scratch copy of the toolkit that sets up a small repository with a deploy runbook, makes deploy runs, resolves an environment error with one of those runs, then commits a later runbook change that adds steps to the staging environment, and runs the error check over the same range. A third case resolves the error with a by-hand deploy record instead of a run. What it printed: in the first case the check was clean before the runbook change and, after it, said the run did not finish staging, though it did. In the second, an error whose run failed on a production step was resolved by a run that finished only staging; once the later change made that step number a staging step, the check passed with no finding. In the third, resolve took the by-hand record, and the check then said it did not finish staging. What the PRD says: the check reports a run that did not finish the failed step's environment, and a run finishes an environment when its log records a pass on the last runbook step on that environment. It never says which runbook that is, the one the run ran or the one at the end of the range, and it says nothing about a by-hand record named as the resolving run. Why spec gap: the code follows those words, reading the runbook at the end of the range, so no line of the PRD says it is wrong; the fix needs the PRD to say that each run is judged against the runbook it ran, and that a by-hand record resolves no error, as you decided on the issue. It is not an invalid requirement, because no line has to change its meaning: the rule is missing.
Diagnosis: Root cause: check_findings loads the PRD at the range head (h_prd) and _resolution passes it to _run_finished (prdlint/errors.py), which calls deploy.finished_envs(recs, prd) and, when Detected: names no run, deploy.plan_steps(prd, until); _failed_env maps the Detected step to its environment through prd.operations.steps. All three read the head runbook, not the runbook each run ran (its log header holds head and a runbook hash since 29c3bc45). A by-hand record (header by=hand, prdlint/deploy.py record) has no step records, and resolve --run accepts it: resolve_usage checks only the run id form. AC-351.4 says `otherwise errors.md: <E-id>: run <run id> did not finish <env> when the run <run id> did not finish the environment of the failed run's step` and `A run finished an environment when its log records a pass on the last runbook step on that environment`, with no word on which runbook, nor on a by-hand record; AC-347.1 sets `-, PRD <X.Y.Z>, run <run id>` for any run id. Searched FR-351, FR-347, FR-081 and deploy.md FR-420, FR-423 and FR-424: none says which runbook judges a run in prd error check, or whether a by-hand record may resolve an entry. Run: `uv run --directory <TMP>/repo/prd-toolkit python <TMP>/probe.py <TMP>/repo <TMP>/work` on 466e753a plus E-213's record. Case A (good run --until staging, then a change inserts a staging step 2): before, `[]`; after, expected `[]`, printed `errors.md: E-002: run 20261222T032933Z-staging did not finish staging`. Case B (run failed at step 4, production; a change inserts two staging steps so step 4 is staging; a new run --until staging): expected `errors.md: E-002: run <id> did not finish production`, printed `[]`; the same check with a staging-only run made before the change printed `errors.md: E-002: run 20261222T032936Z-staging did not finish production`. Case C (prd deploy record --env staging, then resolve --run with its id): resolve printed `E-002 resolved environment` and exited 0; check printed `errors.md: E-002: run 20261222T032941Z-staging did not finish staging`.
Resolution: T-351.10 [integration], PRD CH-012, fixed in a9c2020e386f34e3166f9e7c2a0dae383bce6344
Recurrence of: -

### E-214 T-544.4 failed once in a full integration run: the standby ended 4.88 seconds after the answer's run ended, where the case expects at least 5
Detected: 2026-12-22, failing test T-544.4
Classification: invalid requirement
Confirmed: 2026-12-22, "confirm E-214 as invalid requirement"
Touches: FR-544
Evidence: Step 7 full run of the lint-ids build (FR-513) at ac5acc86, 2026-12-22:
  uv run --directory prd-toolkit pytest -q -n auto tests/prd
          answer = case.run("python GATES answer PRD error-class:E-001 --reply Yes.")
          answered_at = time.monotonic()
          assert answer.exit == 0, answer.err
          r = bg.wait_end(30)
          assert r.exit == 1, r.err
          assert r.err.splitlines()[-1] == "prd_gates: error-class:E-001 is not pending", r.err
  >       assert bg.ended_at - answered_at >= 5, bg.ended_at - answered_at
  E       AssertionError: 4.875711083994247
  prd-toolkit/tests/prd/test_gates_serve.py:163: AssertionError
  FAILED tests/prd/test_gates_serve.py::test_standby_gate_answered[setup] - Ass...
  1 failed, 2556 passed in 619.95s (0:10:19)
  The exit and the last stderr line were checked before that assertion and passed.
  The earlier full integration run of this branch, at 8d9a7dfb, printed 2556 passed with this test in it.
  No file of the gates area changed between the two runs.
Explanation: I ran the standby tests of the decision inbox three ways. In the full integration run of a build, with the machine busy running every test at once, the test for a standby whose gate is answered failed: the standby ended 4.88 seconds after the answer command finished, and the test case requires at least 5. Run alone on a quieter machine, the same test file passed (15 passed). A probe in a scratch copy then ran the same steps twice: with the answer command exiting at once the standby ended 5.49 seconds after it, and with the answer command held open 1.5 seconds after its work was done the standby ended 3.97 seconds after it. The requirement says that when the gate leaves the listing and no answering marker holds it, the standby waits 5 seconds, prints that the gate is not pending and exits 1. It did that every time: the exit and the message were right, and the 5 seconds ran from the moment the standby saw the gate gone and the marker removed. The test case measures from a later moment, the end of the answer command, which comes after the marker is removed. On a busy machine that command takes longer to exit, the standby can see the gate gone before the command has ended, and the measured time falls below 5. So the requirement is right and the code meets it; the test case is wrong, because it can fail while the requirement holds. That makes it an invalid requirement (a test case to correct), not a code bug (the code does what the requirement says) and not an environment problem (a busy machine is normal here, and the case should hold on one). The case T-544.5 measures the same way and can fail the same way. Do you want the 5 seconds counted from when the gate has left the listing and no marker holds it, as the requirement says, or from when the answer command has ended? The first makes this an invalid requirement, fixed in the two test cases; the second would change the requirement itself, and the standby with it.
Diagnosis: Root cause: `_standby` in prd-toolkit/scripts/prd_gates.py:168 looks once every STANDBY_POLL (1.0 s); when `_pending` (line 158) finds the gate in no listing and no answering marker, it sleeps STANDBY_LINGER (5.0 s), prints and returns 1 (lines 176-179). `answer` in prd-toolkit/scripts/prdlint/gates.py:519 removes the marker in its `finally` (line 548), before the command prints its result and its process exits. The test (prd-toolkit/tests/prd/test_gates_serve.py:157-163) stamps `answered_at` after `subprocess.run` of the answer returns, so a look that falls between the marker removal and that stamp starts the 5 s before the stamp, by as long as the process takes to exit. The T-544.4 case (test-cases/gates.yaml) expects `the standby ends at least 5 seconds after the answer's run ends`, and the T-544.5 case holds the same relation. AC-544.4: "When the gate leaves the listing and no answering marker holds it, the standby shall wait 5 seconds, print `prd_gates: <id> is not pending` on stderr and exit 1." It names no moment of the answer command. Runs on the same code (no gates file differs between 8d9a7dfb and ac5acc86): (1) the full run of the lint-ids build at ac5acc86, `uv run --directory prd-toolkit pytest -q -n auto tests/prd`: expected at least 5, printed `AssertionError: 4.875711083994247` at `assert bg.ended_at - answered_at >= 5`, after the exit and stderr checks passed; `1 failed, 2556 passed in 619.95s`. (2) at a5820923, `uv run --directory prd-toolkit pytest -q -n auto tests/prd/test_gates_serve.py` printed `15 passed in 16.68s`. (3) a probe in a scratch clone of a5820923, `uv run --directory prd-toolkit pytest -q -s tests/prd/test_probe_e214.py`: the steps of T-544.4 with the answer run through a wrapper that sleeps after it. With 0 s it printed `the standby ended 5.488 s after the answer's run ended`, with 1.5 s `the standby ended 3.965 s after the answer's run ended`, each with `exit 1` and the last stderr line `prd_gates: error-class:E-001 is not pending`. One failure and one pass on the same code: nondeterministic, set by how long the answer process takes to exit.
Resolution: T-544.4 [integration], PRD CH-017, test corrected in c83d1f7cdda681ad0e6ca8c36262f3a990aed421
Recurrence of: -

### E-215 T-451.4 errored once in the full integration run, a copy of its scratch upstream repository racing git maintenance.lock; run alone it passed
Detected: 2026-12-22, scripts/ci-local.sh test-integration, branch errors/e183-propose at 424cee58
Classification: spec gap
Confirmed: 2026-12-24, "yes, confirm all four as you recommend"
Touches: FR-451
Evidence: scripts/ci-local.sh on branch errors/e183-propose at 424cee58 (macOS), job test-integration:
  `uv run --directory prd-toolkit pytest -q -n auto tests/prd` printed `2547 passed, 1 error in 441.59s`.
  ERROR tests/prd/test_links_changeset_new.py::test_new_two_members_one_slug[LU+LD+LS+LL+<lambda>] (T-451.4), in setup:
  shutil.copytree of <tmp>/up to <tmp>/up2 raised shutil.Error:
  [('<tmp>/up/.git/objects/maintenance.lock', '<tmp>/up2/.git/objects/maintenance.lock',
  "[Errno 2] No such file or directory: '<tmp>/up/.git/objects/maintenance.lock'")]
  The file vanished during the copy: git's background maintenance held the lock and released it.
  Run alone once, `uv run --directory prd-toolkit pytest -q tests/prd/test_links_changeset_new.py`: 16 passed in 10.11s.
Explanation: In a scratch copy of the repository I ran the test setup steps that build the small upstream repository, then committed to it and copied it, over and over. With git as the tests use it today, 27 of 222 copies failed, the first with the same missing maintenance.lock error as in this entry. With automatic maintenance turned off in that repository, none of 228 copies failed. Each commit makes git start a background maintenance run, whose lock file can disappear while the folder is being copied. The PRD describes this test setup in detail and says nothing about background maintenance. So this is a spec gap: the PRD is silent about what its own test setup must turn off. It is not a code bug, because no toolkit code ran before the error, and not an environment fault, because any machine with a current git can hit it. Fixing it means the test setup states that automatic maintenance is off in the scratch repositories.
Diagnosis: Reproduced by a probe in a scratch clone at e8879910 (git 2.98.0, macOS), using the links fixture steps of `tests/prd/links_support.py`: LU, then repeated `commit` in UP followed by `shutil.copytree(up, up2, symlinks=True)`, the call in the setup of T-451.4, for 40 seconds. Expected: every copy succeeds. Printed as the tests run today: `222 commit+copytree rounds: lock present right after the commit 219, copytree failed 27`, first failure `/up/.git/objects/maintenance.lock` with `[Errno 2] No such file or directory`, as in the Evidence. Printed with `git config maintenance.auto false` in UP: `228 commit+copytree rounds: lock present right after the commit 0, copytree failed 0`. A git trace of one commit shows it starts `git maintenance run --auto --quiet --detach`; with the setting off it starts none. Root cause: the commit returns while the detached run still holds `.git/objects/maintenance.lock`, copytree lists the file and then cannot open it. Searched and silent: the links and tester-paths paragraphs of testing.md (Setup steps, step TP0), testing.md Harness (Clean state, Subprocess environment) and the header of test-cases/links.yaml, which set GIT_CONFIG_GLOBAL=/dev/null and GIT_CONFIG_NOSYSTEM=1 and name no maintenance setting. The behaviour FR-451 states is not in question: the error came in setup, before the command ran.
Resolution: T-567.1 [integration], PRD CH-024, fixed in 76edbc84f714724be29fb4e5d082fbfcb54440bd
Recurrence of: -

### E-216 prd change check reports version-ahead for an upstream PRD version named in a closed change-set record
Detected: 2026-12-24, user report (/prd-toolkit:prd-error), issue #210
Classification: invalid requirement
Confirmed: 2026-12-24, "Yes"
Touches: FR-516
URL: https://github.com/PRDAnvil/prd-toolkit/issues/210
Evidence: prd-toolkit 0.8.54, issue #210. A PRD at 6.0.0, just moved to format 2, with a closed change set whose log says
  "(E-099, PRD 15.0.0)" and "verified at 19762df (PRD 16.1.1)" about its upstream:
  prd change check docs/prd/prdanvil-com origin/main..HEAD
  changes/CS-001.md:23: version-ahead: names PRD version 15.0.0, above origin/main's 6.0.0; name the change number until it lands
  changes/CS-001.md:30: version-ahead: names PRD version 16.1.1, above origin/main's 6.0.0; name the change number until it lands
  exit=1
  The range did not touch changes/CS-001.md.
Explanation: I ran the merge check on the real commits that failed: a PRD at 6.0.0 whose finished change-set record quotes its upstream at PRD 15.0.0 and PRD 16.1.1. The check printed two findings and exited 1, though the branch had not touched that record. The requirement says to report every line of every file of the PRD folder that names a PRD version above the one on main, so the check did what it was told. That makes the requirement wrong, not the code: two folders of a linked PRD, the change-set records and the snapshots copied from an upstream, hold the versions of other PRDs, and comparing those with this PRD's own version means nothing. It is not a code bug, because the code follows the requirement to the letter. In the same runs a requirement of this PRD naming its own unlanded version was still caught, and the fix keeps that.
Diagnosis: AC-516.5 says: "The change command shall, for each line of a file of the PRD folder at `<head>`, other than the frontmatter and the §14 table of `prd.md`, that names `(since X.Y.Z)`, `(removed in X.Y.Z)` or `PRD X.Y.Z` with an X.Y.Z above `<base>`'s frontmatter `version:` (compared number by number), report `version-ahead` at the line". The rule exists so that a branch names no version of its own before it lands (id-allocation design, 5.5), but its scan takes in `changes/` and `contracts/upstream/`, whose text names the versions of other PRDs. `check` in `prdlint/change.py` loops over every file `_files` gives and does as the AC says. Reproduced at 7eff7956 in scratch clones of the toolkit and of a linked PRD at 6.0.0, `prd change check docs/prd/prdanvil-com f7ef2a6..d65e6f4`: expected no output and exit 0 for a range that names no unlanded version of this PRD; printed `changes/CS-001.md:23: version-ahead: names PRD version 15.0.0, above f7ef2a6's 6.0.0; name the change number until it lands`, the same at line 30 for 16.1.1, and exit 1. A range that adds a log line `(PRD 47.0.1)` about the upstream fails the same way, so reporting only the lines a range adds would not fix it, and so does `(removed in 46.0.0)` in a file under `contracts/upstream/`. Control: `Status: live (since 6.1.0)` in a block of the PRD itself is reported, as it should be. Lint already keeps both folders of a PRD with `links.md` out of its prose rules (FR-459 Edge cases).
Resolution: T-516.13 [integration], PRD CH-021, fixed in d71ca07559769990b30b6c40fb208b530f125184
Recurrence of: -

### E-217 test_sigint_exits_3 failed once in the full unit run: Ctrl-C right after the form printed its address exited 2, not 3
Detected: 2026-12-24, failing test tests/test_confirm_cli.py::test_sigint_exits_3, scripts/ci-local.sh on f66838a4
Classification: code bug
Confirmed: 2026-12-25, "Confirm the class (form)"
Touches: FR-542, FR-559
Evidence: ci-local.sh on f66838a4, job test-unit (pytest -n auto): 1 failed, 4291 passed, 1 skipped in 630.19s
  FAILED tests/test_confirm_cli.py::test_sigint_exits_3
      p = serve(procs, prd, "--idle-minutes", "10")  # long: only the signal may end it
      assert URL.match(first_line(p))
      p.send_signal(signal.SIGINT)
  >   assert p.wait(WAIT) == 3
  E   AssertionError: assert 2 == 3
  E    +  where 2 = wait(180)
  tests/test_confirm_cli.py:186: AssertionError
Explanation: We started the confirm form and pressed Ctrl-C, by simulation, at each of the 99 moments between the form printing its address and it settling down to wait for requests. At 96 of them it exited 3; at 3 of them it printed `internal error: RuntimeError: release unlocked lock` and exited 2. The PRD says that on Ctrl-C the server stops serving and exits 3. It is a code bug because the PRD is right and says exactly what should happen, and the program does something else in that short moment; it is not an environment problem, because the same three moments fail every time, on any load. A busy machine only makes the moment longer. No answer is lost: only the exit code and the message are wrong. The decision inbox starts the same way and has the same fault.
Diagnosis: AC-542.1 says: "on Ctrl-C or SIGTERM, the gates command shall stop serving and exit 3", and FR-559 (Edge cases) says of the form "SIGTERM or Ctrl-C is exit 3 → AC-542.1". `formserver.run` calls `watcher.start()` outside its `try`; `Thread.start` waits on a `threading.Condition`, and a `KeyboardInterrupt` that lands inside `Condition.wait` between the release of its lock and the matching re-acquire makes the `with` block release a lock it does not hold, so `RuntimeError: release unlocked lock` replaces the interrupt. `prd_confirm.main` returns 3 for `KeyboardInterrupt` but 2 for any other exception. Reproduced on Python 3.11 in a scratch clone of f66838a4 by a probe that raises the interrupt once at each point the interpreter can deliver a signal, from the `url=` line to the idle loop: expected `exit 3` at every point, printed `exits: {3: 96, 2: 3}` with `prd_confirm: internal error: RuntimeError: release unlocked lock` at the 3. The failed test run did not print the form's stderr, so that it met this same moment is an inference: it is the only path to exit 2 the probe found. `pytest -q tests/test_confirm_cli.py` run alone passed once, `22 passed`. The code is not changed on this branch.
Resolution: T-542.3 [unit], PRD CH-022, fixed in da7ad2226554774d5a830c0a266f23e3431ce6a6
Recurrence of: -

### E-218 Ctrl-C or SIGTERM is lost when it lands as the inbox or the confirm form starts the thread of a request: the page goes on serving
Detected: 2026-12-25, the --fixes E-217 build, a probe by the builder on caba98cf and da7ad222
Classification: code bug
Confirmed: 2026-12-25, "Confirm the class (form)"
Touches: FR-542, FR-559
Evidence: A probe raised KeyboardInterrupt once while the inbox server started the thread of a request:
    interrupt raised
    run -> 3 end: idle
  The server did not stop on the interrupt; it stopped when its idle limit passed.
Explanation: We started the server behind the decision inbox and the confirm form, sent it one request, and pressed Ctrl-C, by simulation, at one exact moment: while the server was handing that request to its own worker. The Ctrl-C had no effect. The page answered another request 1.5 seconds later, and the server stopped only when its idle limit ran out (we had set it to 4 seconds; the default is 120 minutes). The PRD says that on Ctrl-C or SIGTERM the server stops serving and exits 3. It is a code bug because the PRD is right and says exactly what should happen, and the program does something else in that short moment; it is not a spec gap, because the PRD allows no exception for a request that is just arriving. The moment is very short, so this should be rare, and a second Ctrl-C stops the page. No answer is lost. It is not the error of E-217, which had the wrong exit code while the page started: this one ignores the Ctrl-C while the page is running, and the fix of E-217 neither caused nor cured it.
Diagnosis: AC-542.1 says: "on Ctrl-C or SIGTERM, the gates command shall stop serving and exit 3", and FR-559 (Edge cases) says of the form "SIGTERM or Ctrl-C is exit 3 → AC-542.1". For each request the main thread runs `socketserver.ThreadingMixIn.process_request`, which calls `Thread.start`; that waits on a `threading.Condition`. A `KeyboardInterrupt` that lands inside `Condition.wait`, between the release of its lock and the matching re-acquire, makes the `with` block release a lock it does not hold, so `RuntimeError: release unlocked lock` replaces the interrupt. `socketserver.BaseServer._handle_request_noblock` catches every `Exception` of a request and passes it to `handle_error`, so the loop goes on and the signal is gone. Reproduced in scratch clones by a probe that raises the interrupt once at that point, with `idle_minutes` at 4 seconds: `python probe_lost.py`, expected `run` to end at once with `end: interrupted`, printed `a request 1.5 s later: 403` and `run ended after 4.1 s: 3, end: idle` on caba98cf (release 0.8.56, Python 3.11), and the same with `4.0 s` on 7afd4670 (the fix of E-217, Python 3.11 and 3.14). The interrupt was raised by a trace function, not by a real signal, and no real run is known to have met it. T-542.3 does not cover it: its server gets no request. The code is not changed.
Resolution: T-542.4 [unit], PRD CH-023, fixed in 6373ed1df91dd3862d85902a99865922402c9e0e
Recurrence of: -

### E-219 prd error replay cannot prove a fix that lives in a test support file: the proof commit test roots, swapped in whole, put the fix on the commit before it, so the regression test passes there
Detected: 2026-12-26, prd error replay of E-215 on branch errors/e215-git-maintenance
Classification: invalid requirement
Confirmed: 2026-12-26, "Confirm the class (form)"
Touches: FR-076
Evidence: E-215's --fixes build on branch errors/e215-git-maintenance, prd-toolkit 0.8.58. The fix, 76edbc84, changes only prd-toolkit/tests/conftest.py, a file under a test root that cites no T-id.
  prd error resolve docs/prd/prd-toolkit E-215 --t T-567.1 --version CH-024 --commit 76edbc84f714724be29fb4e5d082fbfcb54440bd printed: E-215 resolved spec gap
  prd error replay docs/prd/prd-toolkit E-215 printed:
  E-215: T-567.1 passes on 76edbc84f714724be29fb4e5d082fbfcb54440bd^; 76edbc84f714724be29fb4e5d082fbfcb54440bd did not turn it green
  prd-error-exit=1
  By hand, in a clone of 78b0892f (76edbc84^) with only test_nfr_git_maintenance.py of 88404d8b added:
    uv run --project prd-toolkit pytest -q -n 2 prd-toolkit/tests/prd/test_nfr_git_maintenance.py printed: 1 failed in 0.36s
    AssertionError: ... 'run-command.c:673 trace: run_command: git maintenance run --auto --quiet --detach'
  The same clone with conftest.py of 76edbc84 added too: 1 passed in 0.22s
  errors.md restored with git restore; E-215 stays confirmed.
Explanation: I asked the replay to prove the fix of E-215, which turns git maintenance off in the shared setup of the test session. The replay runs the regression test on the commit before the fix, where it must fail, and on the fix, where it must pass. It printed that the test passes before the fix too, so it called the fix unproven. By hand, on the commit before the fix with only the new test added, the test failed; with the changed setup file added as well, it passed. So the fix works, and the replay cannot see it. The PRD says the replay replaces every test folder, whole, on both commits by the one from the commit that holds the proof. This fix lives in a test folder, so the replay put the fix on the commit before it. The code does exactly what the PRD says, and what the PRD says cannot prove a fix of this kind. That makes this an invalid requirement and not a code bug; it is not a spec gap, because the PRD does say which files are replaced. Fixing it means the run on the commit before the fix keeps the old version of each shared test file that the fix itself changed, so the fix is absent there. Until then an entry fixed in a shared test file cannot be resolved, unless it is an invalid requirement, which can be resolved as a test correction. E-215 waits on this, and E-200 probably will, since its fix is likely to be in the tests too.
Diagnosis: Root cause: AC-076.1 runs each cited file `on the tree of <sha>^ and then on the tree of <sha>, each in a clone of that tree with the roots of the proof commit`. The fix of E-215, 76edbc84, changes only prd-toolkit/tests/conftest.py, under a test root and citing no T-id; the proof commit, 88404d8b, holds it, and `_replace_roots` puts it on 76edbc84^ too, so both runs hold the fix. AC-076.1 leaves out only files that cite other T-ids and that the tree under test does not hold (E-186), so conftest.py stays. Run: `prd error replay docs/prd/prd-toolkit E-215`; expected of a proven fix `E-215: T-567.1 fails on 76edbc84^ and passes on 76edbc84`; printed `E-215: T-567.1 passes on 76edbc84^; 76edbc84 did not turn it green`, exit 1. By hand in a clone of 78b0892f (76edbc84^), `uv run --project prd-toolkit pytest -q -n 2 prd-toolkit/tests/prd/test_nfr_git_maintenance.py`: with only that test file of 88404d8b, `1 failed`, on `git maintenance run --auto --quiet --detach`; with conftest.py of 76edbc84 too, `1 passed`. No other resolve form fits: `--test-correction` takes only an invalid requirement, `--red-run` only a code bug, and E-215 is a spec gap. E-008, a spec gap fixed in the same file, was resolved with T-019.2 and no recorded replay.
Resolution: T-076.26 [integration], PRD CH-025, fixed in 77908d116177b6a985ec662a3726719e37cd11ef
Recurrence of: E-186

### E-220 The help on a stack file's Areas table still says its Boundary may not overlap the `adoption.md` Boundary, a rule CH-038 removed
Detected: 2026-12-30, builder report, round stacks-1 of CH-047
Classification: spec gap
Confirmed: 2026-12-30, "yes"
Touches: FR-037, FR-573
Evidence: Builder's report of round stacks-1 (CH-047), on references/help/fields.yaml, the Areas table entry:
  "Its next rule still says a Boundary glob may not overlap the adoption.md Boundary, the check removed as AC-573.6 in CH-038."
Explanation: Two things were run in a scratch copy: the help for a stack file's Areas table, and lint on a sample PRD whose stack file and adoption map give one area overlapping Boundaries. The help said the two may not overlap; lint reported nothing. The PRD is on lint's side: "lint compares no Boundary cell with `adoption.md`". It never says what the help must tell about that table, only that the help has an entry for it. So this is a spec gap and not a code bug: no line of the PRD is broken by the wrong text, and that is how it went unnoticed when the rule was removed.
Diagnosis: The Areas entry (`table.stack_areas`) of `references/help/fields.yaml`, written in f3d99c04, states the check of AC-573.6; CH-038 (40b1d340) removed that check and the text stayed. Run at 6f9039b0 in a scratch clone: `prd help --key table.stack_areas` printed `Boundary is one or more backticked globs, comma-separated, none of which overlaps a glob of the area's adoption.md Boundary.`; `prd lint` on fixture lint-cli/orders with `go/cmd/orders/**` for import in stacks/go.md and `go/**` in adoption.md was expected to print nothing and printed nothing, exit `0`. FR-573: "lint compares no Boundary cell with `adoption.md`". AC-037.6 asks only that the entry exists and names the rule `stacks`; no AC, contract or test case covers what its rules say.
Resolution: T-037.13 [integration], PRD CH-048, fixed in e0152c2028551b1d0d2e0b58aca32e9f7378a2f5
Recurrence of: -

### E-221 one unit test failed once: macOS refused to start the Python interpreter with `Errno 22`
Detected: 2026-12-31, failing test tests/test_deploy.py::test_a_levels_timeout_applies_to_that_level_only, in a full unit run
Classification: unclassified
Evidence: uv run --directory prd-toolkit pytest -q -n auto tests --ignore tests/prd   (macOS, Python 3.14, at c026f98d)
  1 failed, 4446 passed, 1 skipped
  FAILED tests/test_deploy.py::test_a_levels_timeout_applies_to_that_level_only
  subprocess.py:1990: raise child_exception_type(errno_num, err_msg, err_filename)
  E   OSError: [Errno 22] Invalid argument: '<repo>/prd-toolkit/.venv/bin/python'
  When it failed: load average 13 (5 and 15 minutes), system disk 99% full, 15 GiB free.
  The test alone, five runs right after: 5 passed. The same suite passed twice in the hour before (4447 passed, 1 skipped).
Diagnosis: not reproduced: `pytest prd-toolkit/tests/test_deploy.py -k test_a_levels_timeout_applies_to_that_level_only` printed `1 passed` in each of five runs right after the failure. The failure was no assertion: the operating system refused to start the interpreter of the test environment (`OSError: [Errno 22] Invalid argument`), which hundreds of other tests of the same run started. The commit it ran on changes help texts alone. The disk was 99% full and the load average 13 at the time; no run shows that either caused it. A second failure with the same error in a full unit run would reproduce it: record then the free disk space, the load and which test started the process
Resolution: -
Recurrence of: -

### E-222 through the launcher, prd stacks tools and prd stacks test use the toolkit's own Python in place of the project's
Detected: 2026-12-31, final review of the 0.8.62 branch
Classification: invalid requirement
Confirmed: 2026-12-31, "yes, I confirm E-222 is an invalid requirement"
Touches: FR-589, FR-599, FR-069
Evidence: A project whose own python prints 2.7.1, with a second stack whose file holds the line
    - Tools: `python --version` 3.0 or later, `openapi-spec-validator`, `gh --version` 99 or later
  Through the launcher (macOS, at d566bdc8):
    $ prd-toolkit/scripts/prd stacks tools docs/prd/hello sh
    (prints nothing, exit 0)
  The same command run as a script of its own:
    $ uv run --script prd-toolkit/scripts/prd_stacks.py tools docs/prd/hello sh
    old: python 2.7.1, needs 3.0
    missing: openapi-spec-validator
  The stack's build command, `python build`, through the launcher:
    $ prd-toolkit/scripts/prd stacks test docs/prd/hello sh unit
    $ python build
    python: can't open file '<repo>/build': [Errno 2] No such file or directory
    (the toolkit's python; the project's prints Python 2.7.1)
Explanation: I ran the two commands the way a user and the CI jobs run them, in a small project whose own Python says it is version 2.7.1 and whose second stack needs Python 3.0 or later and a tool only the toolkit has. The tools check printed nothing and passed, and the test command ran the build with the toolkit's Python. The PRD says both use the project's environment, and explains that as the search path with one folder of the toolkit's own taken off. The code takes off exactly that one folder. But the program that starts the toolkit puts three folders in front of the project's, so two stay. This is an invalid requirement and not a code bug, because the code does what the PRD's definition says and the definition is wrong; and it is not a spec gap, because the PRD does say what the environment is.
Diagnosis: The launcher execs `uv run --no-project --with-requirements <req> python …`, and uv puts three directories before the PATH it was given: the `bin` of `sys.prefix`, the `bin` of the environment that holds the requirements, and the `bin` of the base interpreter; it also replaces an activated `VIRTUAL_ENV`. The area notes of stacks.md define the project's environment as "the environment the command runs in, less each entry of PATH that names the `bin` directory of the toolkit's own Python environment", one virtual environment (`sys.prefix`), and `projectrun.environment()` does that, so AC-589.6 and AC-599.3 cannot hold through the launcher. Run: `prd stacks tools docs/prd/hello sh` through the launcher, the project's python printing 2.7.1; expected `old: python 2.7.1, needs 3.0` and `missing: openapi-spec-validator`; printed nothing, exit 0. Run: `uv run --script prd_stacks.py tools docs/prd/hello sh`; printed the two expected lines. With a Homebrew base interpreter and a gh on the PATH that prints 99.1, the launcher's run printed `old: gh 2.108.0, needs 99`: every program beside the base interpreter is shadowed too. The test cases start the script with `python STACKS` and put one directory, TKBIN, on the PATH, so none meets it.
Resolution: T-589.15 [integration], PRD CH-055, fixed in 09203ac8
Recurrence of: -
