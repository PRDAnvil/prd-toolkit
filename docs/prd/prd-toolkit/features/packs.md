<!-- Format: references/prd-format.md, "Requirement blocks". -->

# packs: load, resolve and check a PRD's packs and language tables

A pack is a folder holding a `pack.yaml` manifest that gives a kind of project its contract types, test
levels, Harness slots, standards and skills rows, vocabulary and the files the other areas read from it. This
area is the library that loads and checks those manifests, finds the pack a PRD names, gives each area its
pack and output language, and chooses the PRD's language table, with the two lint rules that report on them,
`pack-resolves` and `platform-word`. Its modules are `prd-toolkit/scripts/prdlint/packs.py`,
`prd-toolkit/scripts/prdlint/languages.py` and `prd-toolkit/scripts/prdlint/rules/packs.py`. The area has no
command of its own: its behaviour is seen through `prd lint` (`prd_lint.py`, its rules and `--list-packs`),
`prd status` and `prd pack check`. How the profile lines (`Pack:`, `Output language:`, `Target:`) are parsed is
lint-cli's, the listing's order and its vendored note FR-013's, the `sources` key FR-056's and the `Target:`
grammar FR-065's.

Words used below.

- The **manifest loader** reads a pack folder's `pack.yaml` and accepts or refuses it; a refusal is one message.
- The **pack resolver** finds the folder of the pack a PRD names, by its name, version and source, and loads it
  with the manifest loader.
- The **installed-plugins file** is the file `PRD_PLUGINS_FILE` names when it is set and not empty, else
  `~/.claude/plugins/installed_plugins.json` (contracts/config.yaml).
- The **toolkit's own packs folder** is `prd-toolkit/packs/` when the toolkit runs from the plugin, and
  `.prd-toolkit/packs/` when it runs from a vendored copy; the **toolkit's own tables folder** is
  `prd-toolkit/references/languages/` from the plugin and `.prd-toolkit/languages/` from a vendored copy.
- A **profile line** is section 1's `Pack:` or `Output language:` line, or a features file's `Target:` line.

### FR-494 Load a pack manifest: its keys, its identity and its YAML
Status: live (since 26.2.0)
Source: prd-toolkit/scripts/prdlint/packs.py:180 @06707c1e
Acceptance (EARS):
- AC-494.1 When a pack folder's `pack.yaml` is a YAML mapping that holds `pack`, `version` and `toolkit`, whose
  `pack` equals the folder's name and whose `version` is a string of the form `X.Y.Z` (digits only), each other key
  of which is one of `description`, `contract-types`, `target-kinds`, `levels`, `harness`, `standards`, `skills`,
  `vocabulary`, `builder-tests`, `rubrics`, `clarify`, `grader`, `languages`, `sources` and `brief`, and each value
  of which is well formed as FR-495 to FR-497 give, the manifest loader shall accept it, so that the plugin's
  `prd_lint.py --list-packs` prints the pack's line (AC-013.1).
- AC-494.2 The manifest loader shall refuse a manifest with one message only, for the first fault it meets in the
  order in which AC-494.3 to AC-497.4 list the checks (with the `sources` checks of AC-056.2 among them: the list
  check beside AC-495.2's and the item check right after AC-495.4's); and the plugin's `prd_lint.py --list-packs`
  shall print for a refused manifest the stderr line `prd_lint: skipped <pack folder>: <message>`, `<pack folder>`
  being the install path as the installed-plugins file writes it joined with `prd-packs/<folder name>`, print no
  stdout line for that pack, and exit 0.
- AC-494.3 If the folder holds no regular file `pack.yaml`, the manifest loader shall refuse it with
  `pack <folder name>: pack.yaml: is missing`, which `prd_pack.py check` prints as
  `<pack dir>/pack.yaml: pack <folder name>: pack.yaml: is missing` (AC-059.1); if the file does not parse as YAML,
  with `pack <folder name>: pack.yaml: YAML parse error: <the parser's problem>`; if it repeats a key, with
  `pack <folder name>: pack.yaml: duplicate key '<key>' (first at line <a>, again at line <b>)` for the first
  repeat; and if its top level is not a mapping, an empty file included, with
  `pack <folder name>: pack.yaml: top level must be a mapping`.
- AC-494.4 If the manifest holds a key that AC-494.1 does not list, the manifest loader shall refuse it with
  `pack <folder name>: pack.yaml: unknown key <key>`, naming the first such key in the file's order.
- AC-494.5 If `pack`, `version` or `toolkit` is absent or null, the manifest loader shall refuse the manifest with
  `pack <folder name>: pack.yaml: <key> is required`, naming the first of the three, in that order, that is.
- AC-494.6 If `pack` does not equal the folder's name, the manifest loader shall refuse the manifest with
  `pack <folder name>: pack.yaml: pack must equal the folder name <folder name>`; and if `version` is not a string
  of the form `X.Y.Z` (a YAML number such as 1.0 included), with
  `pack <folder name>: pack.yaml: version must be X.Y.Z`.
Errors: -
Edge cases: the plugin's `--list-packs` reads only folders holding a `pack.yaml`, so `is missing` reaches a user through `prd pack check` alone → AC-494.3; the `sources` key and its refusals are FR-056's → AC-494.2; a folder name, not the `pack` value, names the pack in every message → AC-494.6; the listing itself (order, sources, the vendored note) is FR-013's
Tests: T-494.1 [integration], T-494.2 [integration], T-494.3 [integration], T-494.4 [integration], T-494.5 [integration], T-494.6 [integration], T-494.7 [integration]  (test-cases/packs.yaml)
Traces: cli:prd_lint; cli:prd_pack; setting PRD_PLUGINS_FILE (contracts/config.yaml); FR-013; FR-056; FR-059

### FR-495 A pack manifest's value shapes
Status: verified
Source: prd-toolkit/scripts/prdlint/packs.py:226 @b244f04e
Acceptance (EARS):
- AC-495.1 If `description` or `grader` is present and not a string, the manifest loader shall refuse the manifest
  with `pack <folder name>: pack.yaml: <key> must be a string`.
- AC-495.2 If `contract-types`, `levels`, `standards`, `skills` or `vocabulary` is present and not a list, the
  manifest loader shall refuse the manifest with `pack <folder name>: pack.yaml: <key> must be a list`; and if
  `target-kinds` or `harness` is present and not a mapping, with
  `pack <folder name>: pack.yaml: <key> must be a mapping`.
- AC-495.3 If an item of `contract-types` is not a mapping whose `type` is a string, whose `files` is a string or a
  list of strings, and whose `validator` is a string, the manifest loader shall refuse the manifest with
  `pack <folder name>: pack.yaml: contract-types[<i>] must be a mapping with type, files and validator`, `<i>`
  being the first such item's index counted from 0.
- AC-495.4 If an item of `levels` lacks a string `level` or `command`, an item of `standards` a string `object` or
  `linter`, or an item of `skills` a string `activity` or `skill`, or such an item is not a mapping, the manifest
  loader shall refuse the manifest with
  `pack <folder name>: pack.yaml: levels[<i>] must be a mapping with level and command`,
  `pack <folder name>: pack.yaml: standards[<i>] must be a mapping with object and linter` or
  `pack <folder name>: pack.yaml: skills[<i>] must be a mapping with activity and skill`, checking `levels`, then
  `standards`, then `skills`, `<i>` being the first such item's index counted from 0; and shall accept an item that
  holds other keys beside those.
- AC-495.5 If an item of `levels` holds a `timeout` that is not a whole number of at least 1 (a boolean, a string
  and 0 included), the manifest loader shall refuse the manifest with
  `pack <folder name>: pack.yaml: levels[<i>]: timeout must be a whole number of seconds of at least 1`.
- AC-495.6 If an item of `vocabulary` is not a string or holds only white space, the manifest loader shall refuse
  the manifest with `pack <folder name>: pack.yaml: vocabulary must be a list of words`.
- AC-495.7 If a `target-kinds` entry whose kind is a string maps to a value that is not the `type` of an item of
  the manifest's `contract-types`, the manifest loader shall refuse the manifest with
  `pack <folder name>: pack.yaml: target-kinds: <kind> maps to <value>, not a contract type of this pack`.
- AC-495.8 If a `harness` key is not one of the fifteen Harness slot names of `references/prd-format.md`, the
  manifest loader shall refuse the manifest with
  `pack <folder name>: pack.yaml: harness: '<key>' is not a Harness slot`; and if a slot's value is not a string,
  with `pack <folder name>: pack.yaml: harness: '<key>' must be a string`; the keys taken in the file's order.
- AC-495.9 If `builder-tests` is present and is neither `unit` nor `none` (a null value included), the manifest
  loader shall refuse the manifest with `pack <folder name>: pack.yaml: builder-tests must be unit or none`.
- AC-495.10 If a `target-kinds` entry's kind is not a string, the manifest loader shall refuse the manifest with
  `pack <folder name>: pack.yaml: target-kinds: <kind> must be a string`, the entries taken in the file's order and
  the first faulty one, by AC-495.7 or by this AC, named.
Errors: -
Edge cases: every list may be empty, and a null list is not a list → AC-495.2; a `standards`, `skills` or `levels` item may carry keys the loader does not read, such as `rules`, `applies`, `environment` and `gate` → AC-495.4; a `target-kinds` entry whose kind is not a string is named as such, the owner's answer to E-171 (2026-12-08) → AC-495.10; `levels`, `harness`, `standards` and `skills` are defaults the authoring skill copies into the PRD, and lint never reads them from the manifest
Tests: T-495.1 [integration], T-495.2 [integration], T-495.3 [integration], T-495.4 [integration], T-495.5 [integration], T-495.6 [integration], T-495.7 [integration], T-495.8 [integration], T-495.9 [integration], T-495.10 [integration]  (test-cases/packs.yaml)
Traces: cli:prd_lint; setting PRD_PLUGINS_FILE (contracts/config.yaml); FR-494

### FR-496 A pack manifest's file references
Status: live (since 26.2.0)
Source: prd-toolkit/scripts/prdlint/packs.py:240 @06707c1e
Acceptance (EARS):
- AC-496.1 If `brief` is present and is not a mapping, the manifest loader shall refuse the manifest with
  `pack <folder name>: pack.yaml: brief must be a mapping`; and if it holds a key other than `guide` and `render`,
  with `pack <folder name>: pack.yaml: brief: '<key>' is not a brief key`, the first such key in the file's order.
- AC-496.2 If `brief` has no `guide`, or one that is not a non-empty string, the manifest loader shall refuse the
  manifest with `pack <folder name>: pack.yaml: brief: guide is required`; and if the `guide` path, taken relative
  to the pack folder with `..` and symbolic links resolved, is not a regular file inside the pack folder, with
  `pack <folder name>: pack.yaml: brief: <guide> is not a file in the pack`.
- AC-496.3 If `brief` holds a `render` that is not a string holding a character other than white space, the
  manifest loader shall refuse the manifest with `pack <folder name>: pack.yaml: brief: render must be a string`.
- AC-496.4 If `rubrics` or `clarify` is present and does not name, relative to the pack folder and resolved, a
  regular file inside the pack folder, or `languages` is present and does not so name a folder, the manifest loader
  shall refuse the manifest with `pack <folder name>: pack.yaml: <key>: <value> is not a file in the pack` for
  `rubrics` and `clarify`, and `pack <folder name>: pack.yaml: languages: <value> is not a folder in the pack`,
  checking `rubrics`, `clarify` and `languages` in that order, after `brief`.
Errors: -
Edge cases: a guide, rubric or clarify file that exists outside the pack folder (`../outside.md`) is refused as if absent → AC-496.2, AC-496.4; a `render` command keeps `${PACK}` unexpanded in the manifest, and the briefs area runs it → AC-496.3
Tests: T-496.1 [integration], T-496.2 [integration], T-496.3 [integration], T-496.4 [integration]  (test-cases/packs.yaml)
Traces: cli:prd_lint; setting PRD_PLUGINS_FILE (contracts/config.yaml); FR-494

### FR-497 A pack's toolkit range, and the built-in validator
Status: verified
Source: prd-toolkit/scripts/prdlint/packs.py:284 @b244f04e
  prd-toolkit/scripts/prdlint/packs.py:162 @b244f04e
  prd-toolkit/scripts/prdlint/packs.py:129 @06707c1e
Acceptance (EARS):
- AC-497.1 If `toolkit` is not a string of one or more comma-separated clauses, each an operator `>=`, `>`, `<=`,
  `<`, `==` or `!=` followed by a version of one, two or three dot-separated runs of digits, with optional white
  space around the operator, the version and the clause, the manifest loader shall refuse the manifest with
  `pack <folder name>: pack.yaml: toolkit must be a version range such as >=0.8.0,<0.9: comma-separated clauses of >=, >, <=, <, == or != and a version X, X.Y or X.Y.Z`.
- AC-497.2 If this toolkit's version does not satisfy every clause of a well-formed `toolkit`, versions compared as
  three numbers with a missing part read as 0, the manifest loader shall refuse the manifest with
  `pack <folder name> needs toolkit <toolkit>; this is <toolkit version>`, `<toolkit>` as the manifest writes it.
- AC-497.3 The manifest loader shall take as this toolkit's version the `version` of `.claude-plugin/plugin.json`
  when run from the plugin, the text of `.prd-toolkit/VERSION` with white space trimmed when run from a vendored
  copy, and `0.0.0` when that file cannot be read or holds no `version`.
- AC-497.4 If a pack other than the toolkit's own `service` pack (the folder `service` of the toolkit's own packs
  folder, loaded under the source `prd-toolkit`, or the folder `service` of a vendored copy's `.prd-toolkit/packs/`
  whose source `.prd-toolkit/pack-sources.json` does not record, AC-013.3) declares a contract type whose
  `validator` is `built-in`,
  the manifest loader shall refuse the manifest, after the toolkit checks, with
  `pack <folder name>: only the toolkit's own service pack may use validator built-in`.
- AC-497.5 If this toolkit's version (AC-497.3) is not of the form `X.Y.Z` (digits only), the manifest loader shall
  refuse a manifest whose `toolkit` is well formed with
  `pack <folder name> cannot check toolkit <toolkit>: this toolkit's version '<version>' (<file>) is not X.Y.Z`,
  `<version>` as read and `<file>` the absolute, resolved path of the `plugin.json` or `VERSION` file it was read
  from, and shall not report the pack's `toolkit` as malformed.
Errors: -
Edge cases: the built-in packs declare `>=0.8.0,<0.9`, and the toolkit stays below 0.9 while they do (CLAUDE.md, Versions) → AC-497.2; `==0.8` equals 0.8.0 → AC-497.2; `~=`, wildcards and a trailing comma are refused: that subset, not PEP 440, is the contract, the owner's answer to Q-89 (2026-12-08) → AC-497.1; a VERSION file or plugin.json that holds a version not of the form `X.Y.Z` is named as the fault, the owner's answer to E-172 (2026-12-08) → AC-497.5; a plugin's pack in a folder named `service` may not use `built-in`, the owner's answer to Q-88 (2026-12-08), and the refusal names the toolkit's own service pack, the owner's wording (2026-12-08) → AC-497.4; a vendored `service` pack whose source `.prd-toolkit/pack-sources.json` does not record (`source not recorded`, AC-013.3) is the toolkit's own and may use `built-in`, the owner's answer to the E-173 build's question (2026-12-10) → AC-497.4
Tests: T-497.1 [integration], T-497.2 [integration], T-497.3 [integration], T-497.4 [integration], T-497.5 [integration], T-497.6 [integration], T-497.7 [integration], T-497.8 [integration], T-497.9 [integration]  (test-cases/packs.yaml)
Traces: cli:prd_lint; setting PRD_PLUGINS_FILE (contracts/config.yaml); `.prd-toolkit/VERSION`; FR-494

### FR-498 Resolve a named pack where its source says
Status: verified
Source: prd-toolkit/scripts/prdlint/packs.py:319 @b244f04e
Acceptance (EARS):
- AC-498.1 When a PRD names a pack with the source `prd-toolkit`, the pack resolver shall look for
  `<name>/pack.yaml` only in the toolkit's own packs folder (`prd-toolkit/packs/` beside the plugin's scripts, or
  `.prd-toolkit/packs/` for a vendored copy); and when it names one with a source `<plugin>@<marketplace>`, only in
  `<installPath>/prd-packs/<name>/` for each install path the installed-plugins file records for that plugin, in the
  file's order; so that a plugin source never resolves to a toolkit pack, nor `prd-toolkit` to a plugin's.
- AC-498.2 The pack resolver shall take the first place it looks in whose `pack.yaml` names the version the PRD
  names, and load it as FR-494 gives.
- AC-498.3 If no place it looks in holds the pack at the named version, the pack resolver shall fail with
  `pack <name> <X.Y.Z> (<source>) not found; looked in: <places>`, `<places>` joined by `, ` in the order looked
  in: `<folder>/` for a folder that holds no `pack.yaml` and `<folder>/ (holds <version>)` for one whose
  `pack.yaml` names another version, and `<folder>/ (no version)` for one whose `pack.yaml` has no `version` that is a
  string (absent, null, a number, or a top level that is not a mapping); then, for a `<plugin>@<marketplace>` source that gave no folder to look in,
  `plugin <source> (not installed)` when the installed-plugins file has no entry for it, or
  `plugin <source> (no installPath)` when its entry records no install path; `<folder>` being an install path as
  the installed-plugins file writes it joined with `prd-packs/<name>`, or the toolkit's own packs folder, absolute
  and resolved, joined with `<name>`.
- AC-498.4 When a vendored copy resolves a `prd-toolkit` pack that its repository's `.prd-toolkit/packs/` does not
  hold, the pack resolver shall name that folder once among the places.
Errors: -
Edge cases: with no `Pack:` line the area takes the service default, which has no version and takes the first place that holds `service`, at any version; a `pack.yaml` whose version does not read is listed `(no version)`, as the vendored place names it (AC-499.2), the owner's answer to E-168 (2026-12-08) → AC-498.3; the installed-plugins file is `PRD_PLUGINS_FILE` when it is set and not empty, else `~/.claude/plugins/installed_plugins.json` (contracts/config.yaml); the vendored place is FR-499's
Tests: T-498.1 [integration], T-498.2 [integration], T-498.3 [integration], T-498.4 [integration], T-498.5 [integration], T-498.6 [integration], T-498.7 [integration], T-498.8 [integration]  (test-cases/packs.yaml)
Traces: cli:prd_lint; setting PRD_PLUGINS_FILE (contracts/config.yaml); FR-500

### FR-499 A repository's vendored packs come first
Status: live (since 26.2.0)
Source: prd-toolkit/scripts/prdlint/packs.py:299 @06707c1e
Acceptance (EARS):
- AC-499.1 When the repository that holds the PRD folder (git's top level of the folder, else the folder itself)
  holds a folder `.prd-toolkit/` and `.prd-toolkit/packs/<name>/pack.yaml` is a file, the pack resolver shall take
  that copy, whatever source the PRD names, look nowhere else, and load it as FR-494 gives, so that its refusal is
  the pack's failure.
- AC-499.2 If that copy's `version` is not the version the PRD names, the pack resolver shall fail with
  `vendored <name> <its version>, the PRD names <named version>; run prd_hooks.py install`.
- AC-499.3 If `.prd-toolkit/packs/<name>/` is a folder that holds no `pack.yaml`, the pack resolver shall fail with
  `vendored <name> has no pack.yaml; run prd_hooks.py install` and look nowhere else.
- AC-499.4 When `.prd-toolkit/` exists and holds no folder `packs/<name>/`, the pack resolver shall look on as
  FR-498 gives, with `<repository>/.prd-toolkit/packs/<name>/` as the first of the not-found places,
  `<repository>` being git's top level, resolved; and when the repository holds no `.prd-toolkit/`, it shall
  neither look in that place nor list it.
Errors: -
Edge cases: a vendored `pack.yaml` whose version does not read is named `(no version)` → AC-499.2; whether the vendored copy came from the source the PRD names is `prd_hooks.py check`'s (FR-110), not the resolver's → AC-499.1; `prd_hooks.py install` resolves without the vendored place (hooks-install)
Tests: T-499.1 [integration], T-499.2 [integration], T-499.3 [integration], T-499.4 [integration], T-499.5 [integration]  (test-cases/packs.yaml)
Traces: cli:prd_lint; `.prd-toolkit/packs/`; FR-110

### FR-500 The pack-resolves rule
Status: verified
Source: prd-toolkit/scripts/prdlint/rules/packs.py:14 @b244f04e
Acceptance (EARS):
- AC-500.1 If section 1 of `prd.md` or a features file holds a profile line the PRD loader reads as malformed,
  repeated or misplaced, the lint command shall report `pack-resolves` at that line with the loader's message:
  `Pack: must be <name> <X.Y.Z> (<source>)`, `Output language: must be a BCP 47 tag such as es or pt-BR`,
  `<Label>: repeated (first at line <n>); one <Label>: line per PRD` for a second `Pack:` or `Output language:`
  line, `Target: must come before the first requirement`, `Target: must come after the file's level-1 heading`,
  `Target: repeated (first at line <n>); one Target: line per area`, and the `Target:` messages of AC-065.2 and
  AC-065.3.
- AC-500.2 The lint command shall take as the packs a PRD names one entry per name, version and source, in the
  order that section 1's `Pack:` line and then the `Target:` lines of the features files, in path order, name them,
  each at the first line that names it, so that a pack named twice alike is checked and reported once.
- AC-500.3 If one pack name is named at more than one version, the lint command shall report `pack-resolves` once,
  at the first naming line whose version differs from the first one named, with
  `pack <name> named at <versions>; one version per PRD`, `<versions>` being the versions in the order first named,
  joined by `, ` with ` and ` before the last; and shall not resolve the entries at a version other than the first.
- AC-500.4 If another pack the PRD names fails to resolve (FR-494 to FR-499), the lint command shall report
  `pack-resolves` at the line that names it with the failure's message; a `pack.yaml` that cannot be read as UTF-8
  text being reported as `pack <name>: pack.yaml: <the decoder's message>`.
- AC-500.5 If one pack name is named at one version from more than one source, the lint command shall report
  `pack-resolves` once, at the first naming line whose source differs from the first one named, with
  `pack <name> named from <sources>; one source per pack`, `<sources>` being the sources in the order first named,
  joined by `, ` with ` and ` before the last; and shall not resolve the entries from a source other than the first.
- AC-500.6 If the PRD names no pack, the lint command shall report no `pack-resolves` finding about the `service`
  default its areas take, a vendored `.prd-toolkit/packs/service/` that holds no `pack.yaml` included.
Errors: -
Edge cases: the loader that finds the malformed, repeated and misplaced lines is the PRD loader's (`prdlint/model.py`, lint-cli), and the `Target:` grammar and url messages are FR-065's → AC-500.1; findings print sorted by file, line and rule (FR-001); a PRD that names no pack gets no resolution finding from this rule, and a damaged vendored copy is `prd hooks check`'s to report, the owner's answer to Q-91 (2026-12-08) → AC-500.6; one pack name at one version from two sources is reported, the owner's answer to Q-90 (2026-12-08) → AC-500.5
Tests: T-500.1 [integration], T-500.2 [integration], T-500.3 [integration], T-500.4 [integration], T-500.5 [integration], T-500.6 [integration], T-500.7 [integration], T-500.8 [integration], T-500.9 [integration], T-500.10 [integration]  (test-cases/packs.yaml)
Traces: cli:prd_lint; FR-065; FR-498; FR-499

### FR-501 An area's target profile
Status: live (since 26.2.0)
Source: prd-toolkit/scripts/prdlint/packs.py:342 @06707c1e
Acceptance (EARS):
- AC-501.1 The pack resolver shall give a features file's area as its pack the pack part of the file's `Target:`
  line, else section 1's `Pack:` line, else the built-in `service` pack with no version, so that the status
  command's Areas line (AC-226.1) names it.
- AC-501.2 The pack resolver shall give a features file's area as its output language the output-language part of
  the file's `Target:` line, else section 1's `Output language:` line, else the frontmatter's `language:`, else
  `en`, each of the two parts inherited on its own, so that a `Target:` line naming only one part takes the other
  from section 1.
Errors: -
Edge cases: the status command names the profile and never resolves it, so a pack that does not resolve still prints → AC-501.1; a malformed `Target:` line gives the area no `Target:` parts (FR-065) → AC-501.1; blocks in `nfr.md` take section 1's profile → AC-505.3
Tests: T-501.1 [integration], T-501.2 [integration], T-501.3 [integration]  (test-cases/packs.yaml)
Traces: cli:prd_status; FR-226

### FR-502 Read the installed-plugins file
Status: live (since 26.2.0)
Source: prd-toolkit/scripts/prdlint/packs.py:158 @06707c1e
Acceptance (EARS):
- AC-502.1 When the installed-plugins file is a JSON object, the toolkit shall take as its plugins the object's
  `plugins` value, or the object itself when it has no `plugins` key, and as each plugin's installs its value, a
  value that is not a list being one install.
- AC-502.2 The toolkit shall take as an install path only an install that is a JSON object whose `installPath` is
  a string, and shall pass over every other install.
- AC-502.3 If the installed-plugins file is missing or cannot be read as JSON, or is not an object, or its plugins
  value is not an object, the toolkit shall read it as listing no plugin.
Errors: -
Edge cases: lint-registries reads the same file for the skills registry (FR-134); which file is read is `PRD_PLUGINS_FILE` (contracts/config.yaml) → AC-502.1
Tests: T-502.1 [integration], T-502.2 [integration], T-502.3 [integration]  (test-cases/packs.yaml)
Traces: cli:prd_lint; setting PRD_PLUGINS_FILE (contracts/config.yaml); FR-013; FR-134

### FR-503 List each pack once, and pass over one that cannot be read
Status: live (since 26.2.0)
Source: prd-toolkit/scripts/prdlint/packs.py:398 @06707c1e
Acceptance (EARS):
- AC-503.1 When the plugin's `prd_lint.py --list-packs` finds a pack again under the same name, version and source
  (an install path recorded twice, or a second install path holding the same pack), it shall print the pack's line
  once, at its first place; and a pack of the same name and version under another source shall print again, with
  that source.
- AC-503.2 If a pack's `pack.yaml` cannot be read as UTF-8 text, the plugin's `--list-packs` shall print the stderr
  line `prd_lint: skipped <pack folder>: <the decoder's message>`, print no stdout line for that pack, list the
  packs after it, and exit 0.
Errors: -
Edge cases: the listing order and the vendored copy's note are FR-013's → AC-503.1
Tests: T-503.1 [integration], T-503.2 [integration]  (test-cases/packs.yaml)
Traces: cli:prd_lint; setting PRD_PLUGINS_FILE (contracts/config.yaml); FR-013

### FR-504 Expand `${PACK}` in a pack's command
Status: live (since 26.2.0)
Source: prd-toolkit/scripts/prdlint/packs.py:393 @06707c1e
Acceptance (EARS):
- AC-504.1 When the lint command takes a resolved pack's validator for a section 7 row whose Validator cell is
  `pack` (AC-181.2), it shall split the validator into words as a POSIX shell splits them and then replace each
  `${PACK}` in each word with the pack folder's path, so that a folder path that holds a space stays one word, and
  shall expand nothing else, `$HOME` passing as written.
Errors: -
Edge cases: the judge area expands a pack's `grader` the same way (FR-382); how the validator then runs is FR-182's → AC-504.1
Tests: T-504.1 [integration]  (test-cases/packs.yaml)
Traces: cli:prd_lint; FR-181; FR-182

### FR-505 Name a pack's platform words: platform-word
Status: verified
Source: prd-toolkit/scripts/prdlint/rules/packs.py:57 @b244f04e
Acceptance (EARS):
- AC-505.1 When an FR or NFR block that is not removed belongs to an area whose pack resolves with a non-empty
  `vocabulary`, the lint command shall report `platform-word`, severity `warn`, at the block's heading line for each
  vocabulary entry its title holds, and at each AC's line, for an AC not marked removed, for each entry its text
  holds, with `<ID> names '<entry>', a word of pack <name>: move it to a contract, a Harness slot or the area's Target`,
  `<entry>` written as the vocabulary writes it.
- AC-505.2 The lint command shall find a vocabulary entry in a text ignoring letter case, as a whole word: with no
  letter, digit or underscore right before or after it.
- AC-505.3 The lint command shall take as the pack of a block in a features file that of its area's profile
  (FR-501), and as the pack of a block in `nfr.md` that of section 1.
- AC-505.4 If the pack AC-505.3 gives does not resolve, the lint command shall report no `platform-word` finding for
  the blocks that take it.
- AC-505.5 The lint command shall report no `platform-word` finding for a removed block or a removed AC.
- AC-505.6 The lint command shall report no `platform-word` finding for a UJ block's title.
- AC-505.7 The lint command shall not find a vocabulary entry inside a code span of a title or an AC, a code span
  being the text from a backtick to the next backtick.
Errors: -
Edge cases: a finding of severity warn never fails the exit code (FR-001); the built-in packs' vocabularies are empty; a UJ title is not checked, the owner's answer to Q-85 (2026-12-08) → AC-505.6; a word inside a code span already names a contract item and does not warn, the owner's answer to Q-86 (2026-12-08) → AC-505.7
Tests: T-505.1 [integration], T-505.2 [integration], T-505.3 [integration], T-505.4 [integration], T-505.5 [integration], T-505.6 [integration], T-505.7 [integration]  (test-cases/packs.yaml)
Traces: cli:prd_lint; FR-501

### FR-506 Choose the PRD's language table
Status: verified
Source: prd-toolkit/scripts/prdlint/languages.py:67 @b244f04e
  prd-toolkit/scripts/prdlint/languages.py:122 @b244f04e
Acceptance (EARS):
- AC-506.1 When the PRD's language (its frontmatter `language:`, `en` when absent) fully matches `[a-z]{2,3}`, the
  lint command shall take as its language table the first file `<code>.yaml` found in the toolkit's own tables
  folder (`references/languages/` of the plugin, `.prd-toolkit/languages/` of a vendored copy) and then in the
  folder that the `languages` key gives of each pack the PRD names (AC-500.2, in that order) that resolves, and
  shall apply that table to `ac-ears` (AC-130.1) and `vague-word` (AC-028.1).
- AC-506.2 If no folder AC-506.1 names holds a table for the PRD's language, the lint command shall apply the
  toolkit's own `en` table to `ac-ears` and `vague-word`, beside the `language-table` finding of AC-021.1.
- AC-506.3 If the table AC-506.1 finds, or the `en` table AC-506.2 falls back to, is present and cannot be used
  (FR-507), the lint command shall report no `ac-ears` and no `vague-word` finding.
- AC-506.4 Where the table applied has no `ears.modal`, the lint command shall report no `must contain` finding
  (AC-130.2) for any AC; and where it has one, it shall report it as AC-130.2 says, naming the table's
  `ears.modal_word`.
- AC-506.5 Where the table applied has no `vague` words (the key absent or its list empty), the lint command shall
  report no `vague-word` finding.
- AC-506.6 Where the table applied has no `openers` (the key absent or its list empty), the lint command shall
  accept for `ac-ears` an AC only when it matches the table's `ubiquitous` pattern, and report every other live AC
  as `ac-ears` at its line.
Errors: -
Edge cases: the toolkit's own tables win, so a pack's `es.yaml` never replaces the toolkit's → AC-506.1; a table with no `vague` words or no `openers` is the owner's answer to E-169 and E-170 (2026-12-08) → AC-506.5, AC-506.6; a `language:` that does not fully match `[a-z]{2,3}` is the frontmatter rule's (AC-020.4), and the rules then apply the `en` table; the publisher reads the same table's `labels`
Tests: T-506.1 [integration], T-506.2 [integration], T-506.3 [integration], T-506.4 [integration], T-506.5 [integration], T-506.6 [integration], T-506.7 [integration], T-506.8 [integration], T-506.9 [integration], T-506.10 [integration]  (test-cases/packs.yaml)
Traces: cli:prd_lint; FR-021; FR-028; FR-130; `references/languages/`

### FR-507 Report a language table that cannot be used
Status: verified
Source: prd-toolkit/scripts/prdlint/languages.py:103 @b244f04e
Acceptance (EARS):
- AC-507.1 If the table file AC-506.1 finds cannot be used, the lint command shall report `language-table` at the
  frontmatter's `language:` line (AC-021.1's placement) with `language table <path>: <problem>`, `<path>` being the
  file's path as found (for a pack, its folder as resolved joined with its `languages` value and `<code>.yaml`), and
  `<problem>` being `the top level must be a mapping` for a file whose top level is not a mapping,
  `missing key ubiquitous` for one with no `ears.ubiquitous`, the first line of the YAML parser's message for one
  that does not parse, and the error's message for a value that cannot be used, such as a pattern that does not
  compile.
- AC-507.2 If the toolkit's own tables folder holds no `en.yaml` and the PRD's language is `en` or has no table in
  any folder AC-506.1 names, the lint command shall report `language-table` with
  `language table <tables folder>/en.yaml: not found`, `<tables folder>` being the toolkit's own tables folder,
  absolute and resolved.
- AC-507.3 If the table file AC-506.1 finds holds a `language` value other than the code its file name gives
  (`<code>.yaml`), the lint command shall report `language-table` as AC-507.1 places it, with
  `language table <path>: language '<value>' does not match the file name`, and the table cannot be used (AC-506.3).
Errors: -
Edge cases: the placement at the `language:` line, or line 1 when the frontmatter has none, is FR-021's → AC-507.1; a table whose `language` differs from its file name is refused, the owner's answer to Q-87 (2026-12-08) → AC-507.3
Tests: T-507.1 [integration], T-507.2 [integration], T-507.3 [integration], T-507.4 [integration], T-507.5 [integration], T-507.6 [integration], T-507.7 [integration]  (test-cases/packs.yaml)
Traces: cli:prd_lint; FR-021; `references/languages/en.yaml`
