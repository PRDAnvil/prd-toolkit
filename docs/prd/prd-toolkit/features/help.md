<!-- Format: references/prd-format.md, "Requirement blocks". -->

# help: the help catalogue

The help command is `prd-toolkit/scripts/prd_help.py`, run through the launcher as `prd help`. The
catalogue is a folder of three YAML files, `prd-toolkit/references/help/` in the plugin:

- `fields.yaml`, a list of entries, one per field of the PRD grammar; an entry has a `key`, a
  `name`, a `what`, a `why` and, optionally, `rules` (a list), `checked_by` (a list of lint rule
  names) and `see`. Until this change it was `prd-toolkit/references/help.yaml`, moved with its
  content unchanged.
- `commands.yaml`, a mapping with the key `commands`, a list of entries, one per command a person
  types after `prd` and one per internal piece, and the key `settings`, a mapping from a setting's
  name to the text that says what it is for. An entry has a `command` (the words after `prd`, such
  as `error resolve`), a `what` and a `covers` list (the `contracts/cli.yaml` keys it describes),
  and, optionally, `internal` (true for a piece nobody types), `stage`, `when`, `usage`, and the
  mappings `arguments`, `exit_codes`, `outputs` and `details`, each from a name to its text.
- `findings.yaml`, a mapping from a lint rule's name to `why` (why the rule exists) and, optionally,
  `notes`, a list of `{message, fix}`: a message the rule prints and how to fix it.

An entry **has** `stage`, `when` or `usage` when it holds that key with a string that holds a
character other than white space; an empty one counts as absent, in the index, the text and the
JSON document alike. A rule's description is the text its registration in the lint registry carries. The
**subcommands** of an entry are the entries whose `command` starts with its `command` and a space,
in the catalogue's order, so `error resolve` is a subcommand of `error`. The help command takes no
PRD folder and reads none.

### UJ-02 A person or a program asks what a command, a field or a lint finding means
Status: verified
Source: prd-toolkit/scripts/prd_help.py:35 @c21535cd
Flow: 1. run `prd help` and read the index of commands, entry keys and rule names
      → 2. run `prd help --command "error resolve"`, `prd help --key block.ac` or `prd help --rule ac-ears`
      → 3. read what it is, why it is there, and its rules, exit codes or fixes
      → 4. a program runs `prd help --json` once and looks each key and rule up itself
Traces: FR-033, FR-034, FR-035, FR-036

### FR-033 Print the index
Status: approved
Source: prd-toolkit/scripts/prd_help.py:67 @5d9bd782
Acceptance (EARS):
- AC-033.1 When run with no option, the help command shall print one line per entry of
  `commands.yaml`, in its order, the entry's `command`, two spaces and its `stage`, or `internal`
  for an entry whose `internal` is true, or `-` for an entry with neither; then one empty line;
  then one line per entry of `fields.yaml`, the entry's `key`, two spaces and its `name`, in its
  order; then one empty line; then one line per registered rule, its name, two spaces and its
  severity (`error` or `warn`), sorted by name; and shall exit 0 with nothing on stderr.
Errors: -
Edge cases: a `commands` or `fields.yaml` list that is empty prints its empty line and the other lines → AC-033.1; an entry whose `internal` is true prints `internal` even when it has a `stage` → AC-033.1
Tests: T-033.1 [integration]  (test-cases/help.yaml)
Traces: UJ-02; cli:prd_help

### FR-034 Print one entry, one rule or one command as text
Status: approved
Source: prd-toolkit/scripts/prd_help.py:73 @c21535cd
Acceptance (EARS):
- AC-034.1 When run with `--key` and the key of a `fields.yaml` entry, the help command shall print,
  in this order and with nothing else, the line `<name> (<key>)`; the line `What: <what>`; the
  line `Why: <why>`; when the entry has `rules`, the line `Rules:` and then one line `- <rule>`
  per item, in the entry's order; when the entry has `checked_by`, the line `Checked by:` and
  then one line `- <rule name>: <that rule's description>` per item, in the entry's order; when
  the entry has `see`, the line `See: <see>`; and shall exit 0 with nothing on stderr.
- AC-034.2 When run with `--rule` and the name of a registered rule, the help command shall
  print, in this order and with nothing else, the line `<name> (<severity>)`; the rule's
  description on the next line; when `findings.yaml` gives the rule a `why`, the line
  `Why: <why>`; when one or more `fields.yaml` entries name the rule in `checked_by`, the line
  `Checks: ` followed by those entries' keys in the catalogue's order, joined by `, `; when
  `findings.yaml` gives the rule one or more `notes`, the line `Notes:` and then, for each note in
  its order, the line `- <message>` and the line `  Fix: <fix>` (two spaces first); and shall exit
  0 with nothing on stderr.
- AC-034.3 When run with `--command` and words that, split at white space and joined by single
  spaces, equal the `command` of a `commands.yaml` entry, the help command shall print, in this
  order and with nothing else, the line `<command> (<stage>)`, or `<command> (internal)` for an
  entry whose `internal` is true, or `<command>` for an entry with neither; the line `What: <what>`;
  when the entry has `when`, the line `When: <when>`; when it has `usage`, the line
  `Usage: <usage>`; then, for each of its mappings `arguments`, `exit_codes`, `outputs` and
  `details`, in that order, that holds one or more items, the line `Arguments:`, `Exit codes:`,
  `Outputs:` or `Details:` and one line `- <name>: <text>` per item in the mapping's order, `<name>`
  the item's key as `str()` writes it; then, when the entry has subcommands, the line
  `Subcommands:` and one line `- <command>: <what>` per subcommand; and shall exit 0 with nothing on
  stderr.
Errors: -
Edge cases: an entry with no `rules`, `checked_by` or `see` prints its first three lines only → AC-034.1; an empty `rules` or `checked_by` list counts as absent → AC-034.1; a rule no entry names and `findings.yaml` does not name prints two lines → AC-034.2; an empty `why` or `notes` counts as absent → AC-034.2; a note's message is printed as `findings.yaml` holds it, since the messages a rule can print are in `contracts/cli.yaml`, which the plugin does not ship, and the docs site's Findings page lists them all (area site-docs); `--command "error"` prints the `error` entry and lists every entry under it, `error resolve` included, so a partial command finds its subcommands → AC-034.3; words that match no entry, such as `change ids`, which only begins `change ids next`, are refused → AC-036.1; text is printed as the catalogue holds it, Markdown code spans included
Tests: T-034.1 [integration], T-034.2 [integration], T-034.3 [integration], T-034.4 [integration], T-034.5 [integration]  (test-cases/help.yaml)
Traces: UJ-02; cli:prd_help

### FR-035 Print the catalogue as one JSON document
Status: approved
Source: prd-toolkit/scripts/prd_help.py:36 @c21535cd
Acceptance (EARS):
- AC-035.1 When run with `--json`, the help command shall print on stdout one JSON object on one
  line, ending in a newline, and nothing else,
  `{"interface": 1, "kind": "help", "entries": [<entry>, …], "rules": {<name>: <rule>, …}, "commands": [<command>, …], "settings": {<NAME>: <text>, …}}`,
  its keys in that order, where `entries` holds every `fields.yaml` entry in its order, each
  `<entry>` an object with the keys `key`, `name`, `what` and `why`, then `rules`, `checked_by`
  and `see`, each of those three present only when the entry has it, in that order; `rules` (the
  object) holds every registered rule, sorted by name, each `<rule>` an object with the keys
  `severity` (`error` or `warn`) and `description`, then `why`, present only when
  `findings.yaml` gives the rule one, and `notes`, present only when it gives the rule one or more,
  a list of `{"message": <message>, "fix": <fix>}` in its order; `commands` holds every
  `commands.yaml` entry in its order, each `<command>` an object with the entry's keys, each
  present only when the entry has it, in the order `command`, `internal`, `stage`, `what`, `when`,
  `usage`, `covers`, `arguments`, `exit_codes`, `outputs`, `details`, each of the last four an
  object whose keys are its items' keys as `str()` writes them, in the mapping's order; `settings`
  is the `settings` mapping of `commands.yaml` in its order, `{}` when it has none; text outside
  ASCII is written as itself in UTF-8, never as a `\u` escape; and shall exit 0 with nothing on
  stderr.
- AC-035.2 When `--json` is given with `--key`, the help command shall print the AC-035.1
  document with `entries` holding that entry only and the other parts whole; when `--json` is
  given with `--rule`, it shall print the document with `rules` holding that rule only, `entries`
  holding only the entries that name the rule in `checked_by`, in the catalogue's order, and the
  other parts whole; when `--json` is given with `--command`, it shall print the document with
  `commands` holding that entry and then its subcommands, in the catalogue's order, and the other
  parts whole.
- AC-035.3 When the command line holds `--json=1`, the help command shall behave as with `--json`.
- AC-035.4 When run with `--interface`, the help command shall print `1` on one stdout line and
  exit 0, whatever other options are given, without reading the catalogue and without checking a
  `--json=<N>`.
Errors: -
Edge cases: an empty `rules` or `checked_by` list in the catalogue is left out of the entry, as an absent one → AC-035.1; an empty `why` or `notes`, and an empty `arguments`, `exit_codes`, `outputs` or `details` mapping, is left out as an absent one → AC-035.1; a field of an entry that the catalogue format does not name is not printed → AC-035.1; an exit code written `0:` in YAML is the key `"0"` → AC-035.1; `--json --rule` for a rule no entry names prints `"entries": []` → AC-035.2; the interface number stays 1, since the document only gains keys and no key it had changes meaning
Tests: T-035.1 [integration], T-035.2 [integration], T-035.3 [integration], T-035.4 [integration]  (test-cases/help.yaml)
Traces: UJ-02; cli:prd_help; `prdlint/interface.py`

### FR-036 Refuse what it cannot answer
Status: approved
Source: prd-toolkit/scripts/prdlint/helpcat.py:74 @5d9bd782
Acceptance (EARS):
- AC-036.1 If `--key` names no `fields.yaml` entry, the help command shall print the one stderr line
  `prd_help: no entry '<key>'`, print nothing on stdout and exit 2; if `--rule` names no
  registered rule, it shall do the same with the line `prd_help: no rule '<rule>'`; and if the
  words of `--command` name no `commands.yaml` entry as AC-034.3 matches them, it shall do the same
  with the line `prd_help: no command '<words>'`, `<words>` the option's value as given.
- AC-036.2 If the command line holds two or more of `--key`, `--rule` and `--command`, an option
  the help command does not have, or a positional argument, the help command shall print on
  stderr the usage line
  `usage: prd_help.py [-h] [--key KEY | --rule RULE | --command COMMAND] [--json] [--interface]`,
  on one line whatever the terminal width, then `prd_help.py: error: <argparse's message>`, print
  nothing on stdout and exit 2.
- AC-036.3 If `fields.yaml` cannot be used, the help command shall print the one stderr line
  `prd_help: <path>: <reason>`, print nothing on stdout and exit 2, whichever options are given
  other than `--interface` and `-h`, where `<path>` is the file's path as FR-037 gives it and
  `<reason>` is the first that applies of: `no such file`; `cannot read: <message>` when the file is
  there and reading it fails, `<message>` being the operating system's text for the failure
  (`Permission denied` for a file the user may not read); `YAML parse error: <the parser's problem>`;
  `top level must be a list`; and then, entry by entry in file order, `<n>` counting from 1,
  `entry <n>: must be a mapping`, `entry <n>: missing '<field>'` (the first of `key`, `name`,
  `what`, `why` that is absent, empty or not a string), `entry <n>: '<field>' must be a list of strings`
  (`rules`, then `checked_by`), `entry <n>: 'see' must be a string`,
  `entry <n>: duplicate key '<key>'`, and `entry <n>: checked_by names no rule '<name>'` (the
  first such name).
- AC-036.6 If `fields.yaml` can be used and `commands.yaml` or then `findings.yaml` cannot, the
  help command shall do as AC-036.3 says for the first of the two that cannot, `<path>` that
  file's path as FR-037 gives it, with the reasons `no such file`, `cannot read: <message>` and
  `YAML parse error: <the parser's problem>` as AC-036.3 gives them, and then:
  - for `commands.yaml`, the first that applies of `top level must be a mapping with a 'commands' list`;
    `'settings' must be a mapping of names to strings` (when the key is there and is not one);
    and then, entry by entry of `commands` in file order, `<n>` counting from 1,
    `command <n>: must be a mapping`, `command <n>: missing '<field>'` (the first of `command` and
    `what` that is absent, empty or not a string), `command <n>: 'covers' must be a list of strings`
    (absent counts), `command <n>: '<field>' must be a string` (the first of `stage`, `when` and
    `usage` that is there and is not), `command <n>: 'internal' must be true or false`,
    `command <n>: '<field>' must be a mapping of names to strings` (the first of `arguments`,
    `exit_codes`, `outputs` and `details` that is there and is not), and
    `command <n>: duplicate command '<command>'`;
  - for `findings.yaml`, the first that applies of `top level must be a mapping`; and then, key by
    key in file order, `rule '<name>': must be a mapping`, `rule '<name>': names no registered rule`,
    `rule '<name>': 'why' must be a string` (when it is there and is not), and
    `rule '<name>': 'notes' must be a list of mappings with a 'message' and a 'fix'` (when it is
    there and is not a list whose every item is a mapping whose `message` and `fix` are strings
    that are not empty).
- AC-036.4 If the help command, run with `--json`, exits 2 by AC-036.1, AC-036.2, AC-036.3 or AC-036.6, it
  shall print on stdout one JSON object on one line, ending in a newline,
  `{"interface": 1, "kind": "help", "error": <message>}`, where `<message>` is argparse's message
  (the text after `prd_help.py: error: `) for AC-036.2 and otherwise the stderr line without its
  `prd_help: ` prefix, and shall print its stderr lines as it does without `--json`.
- AC-036.5 If the command line holds `--json=<N>` with any `<N>` other than `1` and does not hold
  `--interface`, the help command shall print the AC-036.4 object with the message
  `unsupported interface <N>; this toolkit speaks 1`, print the one stderr line
  `prd_help: unsupported interface <N>; this toolkit speaks 1`, and exit 2 without reading the
  catalogue.
Errors: -
Edge cases: exit 1 is never used: 1 means findings, and help has none; an unknown key, rule or command is checked after the three files are read, so a catalogue that cannot be used wins → AC-036.3, AC-036.6; the files are checked in the order `fields.yaml`, `commands.yaml`, `findings.yaml`, so only the first unusable one is named → AC-036.6; a usage error is found before the catalogue is read → AC-036.2; no exit-2 path prints a traceback; a catalogue file that is there and cannot be read is refused like any other catalogue that cannot be used, with `--json` too → AC-036.3, AC-036.4; an empty `findings.yaml` mapping (`{}`) can be used; whether a `covers` item names a `cli.yaml` key, or a note's message is one its rule prints, is not checked here, since the plugin does not ship `cli.yaml`: the docs script's coverage check reports both (area site-docs)
Tests: T-036.1 [integration], T-036.2 [integration], T-036.3 [integration], T-036.4 [integration], T-036.5 [integration], T-036.6 [integration], T-036.7 [integration], T-036.8 [integration]  (test-cases/help.yaml)
Traces: UJ-02; cli:prd_help; `prdlint/interface.py`

### FR-037 The catalogue it reads, and what the shipped one covers
Status: verified
Source: prd-toolkit/scripts/prdlint/helpcat.py:39 @2cb596cd
Acceptance (EARS):
- AC-037.1 While the setting `PRD_HELP_DIR` is set and not empty, the help command shall read
  the catalogue from the folder that value names, the files `fields.yaml`, `commands.yaml` and
  `findings.yaml` in it, and `<path>` in AC-036.3 and AC-036.6 is that value as given joined with
  the file's name as `os.path.join` joins them.
- AC-037.2 While `PRD_HELP_DIR` is unset or empty, the help command shall read the catalogue the
  toolkit ships, the folder `prd-toolkit/references/help/` when it runs from the plugin and the
  folder `help/` beside the script when it runs from a vendored copy, and `<path>` in AC-036.3 and
  AC-036.6 is the file's absolute path.
- AC-037.3 The shipped `fields.yaml` shall hold an entry for every key that `contracts/cli.yaml`
  lists under `prd_help.keys`; every key in it shall be unique; and the `name` of `kind.UJ`,
  `kind.FR`, `kind.NFR`, `kind.T`, `kind.E` and `kind.CS` shall be `User journey`, `Requirement`,
  `Quality requirement`, `Test case`, `Error` and `Change set`.
- AC-037.4 The shipped `fields.yaml` shall hold the entries `kind.S`, named `Source`, and `kind.P`, named
  `Practice`, and the entries `file.practices`, `table.sources` and `table.practices`, and each of the
  five shall name the lint rule `practices` in its `checked_by`.
- AC-037.5 The shipped `commands.yaml` shall hold the entries `brief`, `brief scope`, `brief check`, `brief render`
  and `brief collect`, each once and in that order among themselves, each with a `what`; the `covers` of `brief` shall name every key of
  `prd_brief` in `contracts/cli.yaml`, as `prd_brief.<key>`, and the `covers` of the four subcommand entries shall
  be empty; and the shipped `findings.yaml` shall give each of the seven `brief-*` rules a `why` and one or more
  `notes`, a note per message its rule prints.
- AC-037.6 The shipped `fields.yaml` shall hold the entries `file.stacks`, `table.deliverables`, `table.stack_areas`
  and `table.built`, each naming the lint rule `stacks` in its `checked_by`; and the shipped `findings.yaml` shall
  give the rule `stacks` a `why` and one or more `notes`.
- AC-037.7 The shipped `commands.yaml` shall give its `status` entry a `usage` that holds `[--stack <stack>]`, the
  argument `--stack <stack>` and the outputs `stacks_part`, `stacks_line`, `json_stacks` and `unknown_stack`, each
  with a text of one or more characters.
- AC-037.8 The shipped `fields.yaml` shall hold the entry `table.variants`, naming the lint rule `stacks` in its
  `checked_by`; and the shipped `commands.yaml` shall give its `status` entry the outputs `variants_part`,
  `variants_line` and `json_variants`, each with a text of one or more characters.
- AC-037.9 The shipped `commands.yaml` shall give its `context` entry a `usage` that holds `[--stack STACK]`, the
  argument `--stack` and the outputs `header_stack_line`, `stack_profile_item`, `stack_status_line`, `json_stack`,
  `stack_needs_area`, `unknown_stack` and `stack_not_for_area`, each with a text of one or more characters.
- AC-037.10 The shipped `fields.yaml` shall hold the entries `table.stack_levels` and `case.stacks`, each naming the
  lint rule `stacks` in its `checked_by`.
- AC-037.11 The shipped `commands.yaml` shall hold exactly one entry whose `command` is `stacks`, with a `usage`
  that holds each of the words `tools`, `behind`, `cases`, `record` and `digest`, the arguments `--area`,
  `--status` and `--commit`, and the outputs `missing`, `to_build`, `in_force`, `recorded`, `digest`,
  `area_not_built`, `not_a_requirement`, `not_recorded`, `main_stack`, `area_not_listed`, `built_header`,
  `bad_commit`, `usage`, `not_a_prd`, `no_stacks_folder` and `unknown_stack`, each argument and each output with a
  text of one or more characters.
- AC-037.12 The shipped `commands.yaml` shall give its `build-check` entry a `usage` that holds
  `[--stack <stack> --area <area>]` and an exit code `2` text that holds `an unknown area or stack`.
- AC-037.13 The `rules` list of the shipped `fields.yaml`'s `table.stack_areas` entry shall hold exactly one item that
  starts with `Boundary is`, and that item shall be ``Boundary is one or more backticked globs, comma-separated. A glob may overlap one of the area's `adoption.md` Boundary, but `prd trace` reports a tracked file inside both.``
- AC-037.14 The `rules` list of the shipped `fields.yaml`'s `table.practices` entry shall hold exactly one item that
  starts with `Stack is`, and that item shall be ``Stack is an optional sixth column, read only in a PRD with a stacks folder: one configured stack, or empty or `-` for every stack.``
- AC-037.15 The shipped `commands.yaml` shall give its `stacks` entry the outputs `old` and `unknown`, each with a text of
  one or more characters, and an exit code `1` text that holds `missing, old or unknown`; and the `rules` list of
  the shipped `fields.yaml`'s `file.stacks` entry shall hold exactly one item that holds
  `Any other Profile key is a setting, a value the stack's code must hold.`
- AC-037.16 The shipped `commands.yaml` shall give its `stacks` entry a usage that holds
  `ready <prd folder> <stack> --area AREA`, the output `refused` with a text of one or more characters, and an exit
  code `1` text that holds `ready`; the `rules` list of the shipped `fields.yaml`'s `file.stacks` entry shall hold
  exactly one item that holds
  `` `Practices` holds only `none (<reason>)`, the owner's decision that this stack's code needs no practices.``;
  and the shipped `findings.yaml` shall give `stacks` a note, with a `fix` of one or more characters, whose
  `message` is `Profile: Practices: must be 'none (<reason>)'; got '<text>'`.
- AC-037.17 The shipped `commands.yaml` shall give its `stacks` entry a usage that holds
  `test <prd folder> <stack> <level>`, the argument `level`, the outputs `nothing_built`, `running`, `cannot_start`,
  `no_level_command` and `not_simple`, each argument and output with a text of one or more characters, an exit code
  `1` text that holds `the exit code of the command that failed`, and an exit code `127` with a text of one or more
  characters.
- AC-037.18 The shipped `fields.yaml` shall hold the entry `table.stack_components`, named
  `Components table of a stack file` and naming the lint rule `stacks` in its `checked_by`; the `rules` list of its
  `file.stacks` entry shall hold exactly one item that holds `` `## Components` ``; and the shipped `findings.yaml`
  shall give the rule `stacks` one note for each of the messages of AC-601.2 to AC-601.8, its `message` the message
  as that criterion writes it, each with a `fix` of one or more characters, and a `fix` that holds
  `` `## Components` `` for the message `unexpected section '## <title>'`.
- AC-037.19 The `rules` list of the shipped `fields.yaml`'s `table.practices` entry shall hold exactly one item that
  holds ``Lint checks no heading but the sixth: in a PRD with a stacks folder, one that reads `stack` in another case, or in backticks, is a finding.``
  and no item that holds `does not check the header row`.
- AC-037.20 The shipped `commands.yaml` shall give its `context` entry the outputs `stack_components_item` and
  `components_part`, each with a text of one or more characters, and an `implement_parts` text that holds
  `requirements, components, cited code`; and its `stacks` entry a `refused` text that holds `Components table`.
Errors: -
Edge cases: the `table.stack_areas` text says what lint and trace do with two overlapping Boundaries (AC-573.5, AC-587.1), so a change to either rule changes it too → AC-037.13; every key of `prd_brief` describes all four subcommands, and AC-341.2 reports a key that two entries cover, so `brief` covers them all and its subcommands none → AC-037.5; the shipped catalogue may hold more entries than the listed keys → AC-037.3; a key writes `_` where the PRD's own YAML key has `-` (`case.known_failing` for `known-failing:`), and the entry's `rules` name the real spelling; `see` is the text of a heading of `references/prd-format.md`, a name for a reader, since that file is not vendored; the setting `PRD_HELP_FILE`, which named one catalogue file before this change, is not read, so a value left in the environment has no effect → AC-037.2; whether the shipped `commands.yaml` and `findings.yaml` describe everything `cli.yaml` lists is the docs script's coverage check (area site-docs); the message of AC-601.1 and that of AC-049.12 have no note: that check matches a note only to a whole message it reads, and it splits a message that holds ` | ` and reads none for the rule `practices` → AC-037.18, AC-037.19, AC-341.3
Tests: T-037.1 [integration], T-037.2 [integration], T-037.3 [integration], T-037.4 [integration], T-037.5 [integration], T-037.6 [integration], T-037.7 [integration], T-037.8 [integration], T-037.9 [integration], T-037.10 [integration], T-037.11 [integration], T-037.12 [integration], T-037.13 [integration], T-037.14 [integration], T-037.15 [integration], T-037.16 [integration], T-037.17 [integration], T-037.18 [integration], T-037.19 [integration], T-037.20 [integration]  (test-cases/help.yaml)
Traces: FR-598; FR-599; FR-601; FR-049; cli:prd_help; setting `PRD_HELP_DIR` (contracts/config.yaml); FR-573; FR-587

### FR-038 Every lint rule carries a description
Status: verified
Source: prd-toolkit/scripts/prdlint/registry.py:9 @858bb3b
Acceptance (EARS):
- AC-038.1 The `rules` object of the AC-035.1 document shall hold exactly the rule names that
  `prd_lint.py --list-rules` prints, each with the severity that command prints, and each
  `description` shall be a string that is not empty and holds no line break.
- AC-038.2 The lint command shall print no rule's description: each `--list-rules` line stays
  the rule's name, one space and its severity (AC-003.1), and a finding, as a line or in the
  `--json` document, holds the fields AC-014.1 names and no other.
- AC-038.3 Where a rule is registered with no description, the registry shall hold the empty
  string as its description, and the AC-035.1 document shall print that rule with
  `"description": ""`.
Errors: -
Edge cases: the description says what the rule checks and how to clear a finding, in one to three sentences; the toolkit's own rules each carry one, so AC-038.3 is met only by a rule added later without one, which the unit tests then report
Tests: T-038.1 [integration], T-038.2 [integration], T-038.3 [unit]  (test-cases/help.yaml)
Traces: cli:prd_help; cli:prd_lint; `prdlint/registry.py` DESCRIPTION

### FR-039 A vendored copy answers the same
Status: verified
Source: prd-toolkit/scripts/prdlint/hooks.py:16 @c21535cd
Acceptance (EARS):
- AC-039.1 When `prd_help.py` of a vendored copy (`.prd-toolkit/prd_help.py`) is run with
  `--json` and `PRD_HELP_DIR` unset, the help command shall print, byte for byte, the document
  the plugin's `prd-toolkit/scripts/prd_help.py --json` prints, reading `.prd-toolkit/help/`.
- AC-039.2 When the vendored launcher is run as `.prd-toolkit/prd help --command "error resolve" --json`
  or `.prd-toolkit/prd help --rule test-refs`, with `PRD_HELP_DIR` unset, it shall print, byte for
  byte, what the plugin's `prd-toolkit/scripts/prd_help.py` prints with the same options.
Errors: -
Edge cases: a copy vendored before the help command existed has no `prd_help.py`, and its launcher answers `prd help` with the dispatcher's unknown-command line and exit 2
Tests: T-039.1 [integration], T-039.2 [integration]  (test-cases/help.yaml)
Traces: cli:prd_help; fixture repo/vendored
