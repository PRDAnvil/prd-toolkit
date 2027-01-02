# Running a stack

**Steps:** the preconditions, then 1 Setup, 2 Gaps, 3 Practices, 4 The proposal, 5 The change, 6 The shared tests,
7 The builds. Run them in order, from the step **Where to start** gives.

For the caller of `/prd-toolkit:prd-stack <stack> [<area> …]`, or of a request to build a PRD's areas in one more language.
The `adding-stacks` Red Flags are yours. The words of this file (stack, main stack, Profile, Boundary, component, Harness) are
those of `${CLAUDE_PLUGIN_ROOT}/references/prd-format.md`, **Stacks**: Read that section before step 1.

**You propose; the owner decides; one change records it.** Until the owner has decided every row of step 4's proposal, no file
exists outside the scratch directory: no stack file, no practice, no claimed ID, no code. "Do it all now" and "I approve
everything in advance", said before the owner has seen the proposal, decide nothing. A request to skip a step ("skip the
analysis", "just start on the code") gets one line naming what the step prevents, and the procedure goes on without the skip.

**Nothing comes from memory.** Each fact about the language (its version, a tool, a command, what its library holds) has an
address you read in this session. **Nothing is installed:** no package manager, no download of a tool or a library.

**The turn ends early only here:** a precondition fails (report it); there is no source for the language, or a tool is missing
(ask); the proposal waits for its decisions (step 4); the change waits for its approval (step 5); the conversion ends without
success (step 6); a build stops (step 7). The owner may also stop after the approval: say how to go on, as **Going on later**
does.

**Which script.** `${CLAUDE_PLUGIN_ROOT}` is empty inside a Bash call, so no command holds it. In every command below,
`<scripts>` is `.prd-toolkit` when the repository has a `.prd-toolkit/` directory: that is the copy its hooks and CI run.
Otherwise `<scripts>` is the plugin's `scripts` directory, written as a literal absolute path (in double quotes if it holds a
space): the plugin root is two directories above the skill's base directory (Claude Code shows it as "Base directory for this
skill" when the skill loads), and `<scripts>` is `<plugin root>/scripts`. Glob for `.prd-toolkit/prd*` once to decide. A script
that is not found is a tool error: report it, never guess another path. When `.prd-toolkit/` holds no `prd_stacks.py`, the
vendored copy predates 0.8.61: stop, and tell the user to run `prd_hooks.py install docs/prd/<slug>` from the plugin (the
README's form) and commit `.prd-toolkit/`. When `.prd-toolkit/` exists but holds no `prd`, the vendored copy predates 0.8.8: stop,
and tell the user the same and, when `.github/workflows/prd-toolkit.yml` or `.gitlab/prd-toolkit.yml` exists, also to run
`prd_hooks.py ci --<forge> --force docs/prd/<slug>` from the plugin and commit both together.

**One command per Bash call, with literal paths.** The gate form `; echo "<name>-exit=$?"` is the one allowed tail.

**The scratch directory,** `<scratch>`, is the session's own scratch directory, or a new one outside the repository
(`mktemp -d "$TMPDIR/stack.XXXXXX"`, its own call; paste the path it prints).

## The preconditions

Run every check below before you report any of them, and change nothing to make one pass:

```bash
<scripts>/prd lint docs/prd/<slug>; echo "prd-lint-exit=$?"
git status --porcelain --untracked-files=all
git branch --show-current
```

Then Read the frontmatter, §1 and §14 of `docs/prd/<slug>/prd.md`, and Glob `docs/prd/<slug>/features/*.md` and
`docs/prd/<slug>/stacks/*.md`.

| Must hold | If not, the report says |
|---|---|
| `status: Approved`, and a §14 row at 1.0.0 or above | the PRD was never approved: `/prd-toolkit:prd-new` goes on with it |
| `format: 2` or `format: 3` | no `format:` line is format 1: the owner runs `<scripts>/prd change migrate docs/prd/<slug>`, a PRD change of its own. You never run it |
| `prd-lint-exit=0` | lint's lines |
| the status output is empty | each path it printed. They are the owner's to commit or set aside; you do neither |
| the branch is not the one the PRD's changes merge into (`trunk:` in the frontmatter, else `main`) | `git switch -c <branch>` for a new one |
| each named area has its `features/<area>.md` | the areas there are |
| `<stack>` matches `^[a-z][a-z0-9-]*$`, and is not the main stack of a named area (a component that `stacks/<stack>.md` names apart) | that the area is built in it already, or the form of a name |

When one or more fail, the turn ends with one report that names **every** one that failed and what to do about each. Nothing
else runs, and no part of the work that the failed ones would not touch is done first.

An uncommitted PRD folder whose last §14 row ends `; pending` and whose `stacks/<stack>.md` is new or edited is this procedure's
own change, waiting for its approval: go to step 5's approval.

## Where to start

- **`stacks/<stack>.md` lists every named area** in its `## Areas` table (or is that area's main stack): the change is made and
  approved. Say so in one line and start at step 6. No source is read, no gap analysed, nothing proposed again.
- **This conversation holds step 4's proposal** (the owner answers it, or pastes it with the answers), for a new stack or for the
  areas the stack file does not list: go to the end of step 4 with those decisions, whether the file is there or not. Nothing is
  analysed again.
- **It lists some of them, and there is no proposal:** steps 1 to 5 for the areas it does not list, keeping its Profile. The `Build` command and the
  `Subject` line must then serve the old and the new areas, an existing Components row that answers a new area's need gains
  that area, and step 3 runs only when an area's Boundary holds files no practice of this stack covers. Steps 6 and 7 take every
  named area.
- **There is no such file and no proposal:** step 1.

## 1. Setup

**Sources first.** A source is what `${CLAUDE_PLUGIN_ROOT}/skills/sourcing-practices/running-practices.md` steps 3 and 4 take for
one: a file or a page the owner names, or the language's own documentation found by a search, read whole in this session. With
no web tool and no source named, ask the owner for one and stop: you propose no version, tool or command you have not read.

**Draft the stack file** in the scratch directory, each value with the address it comes from:

- The Profile: `Language`, `Tools` (`` `<program> <version option>` <version> or later `` where the source gives an option that
  prints the version), `Subject` for each area, `Build` when the language has a build step, `Test roots`, `Runner setup`, and a
  line for each setting the code must hold.
- The Levels: each level of `testing.md` at which the areas have a test case, with this stack's own command.
- An Areas row with a Boundary for each area, with no file of the main stack's. **A file they share** (a build script, a module
  file, a library of their own) is named in the Boundary row of **each** area and component that uses it: a build may edit its own
  area's Boundary and the stack's test roots and nothing else, so a shared file in no row, or in one row alone, stops a build.

**A PRD with no `stacks/` folder** also needs `format: 3`, the line `- Main stack: <name>` in §1, the main stack's own file
(Language, Tools, Subject; what the PRD and the repository already say), and a Harness in `testing.md` that lets one shared test
run against either build: the helper a test reaches the subject through, the option that names the stack of a run with the main
stack as its default, the rule that the harness skips a test whose T-id `prd stacks cases` does not print for that stack, and
how a unit test of the new stack calls its unit.

**Lint the draft.** Copy the PRD folder to `<scratch>/draft/<slug>`, put the drafted files and lines into the copy, and run
`<scripts>/prd lint <scratch>/draft/<slug>; echo "prd-lint-exit=$?"`. Fix each `stacks` finding in the draft. The one that says a
component `is not an area this stack builds` is expected until step 5. A command that starts with a shell (`sh tests/run`) is
refused: name the script itself.

**Try every command** in a throwaway project under `<scratch>`, laid out as the draft says. First `command -v <program>` for each
tool, its own call.

1. With one area's program and one unit test there: the `Build` command and the unit command each exit 0.
2. **Plant a fault** in the program, a changed value the test checks: the unit command exits other than 0. Plant one the build
   must refuse: `Build` exits other than 0. Take each out. A command that still exits 0 checks nothing: change it.
3. With a `Build` command in the draft, also when one area is named: add a second area's program and run `Build` and the unit
   command again. The stack has one `Build` command and its areas are built one at a time, so it must succeed with one program
   there and with two. Where the language's tool cannot do that, the command is a small script, a shared file, that builds
   what is there.

Each row of the setup says `tried`, with what the command did on the fault, or `read about`.

**A tool that is missing** is named to the owner with the install command its source gives, and the owner chooses: install it and
say so, or go on. Going on, or with no one to answer, each command nobody could run is marked `untried` in the proposal. Never
run the install command, and never try the commands with another program in its place.

A script a command names (a test runner, a build script) is code: the proposal says what it does, and the first build writes it.

## 2. Gaps

Read `${CLAUDE_PLUGIN_ROOT}/skills/adding-stacks/analysing-gaps.md` whole and follow it for each named area. It gives the gaps
table, the one line of what is left out, the components, and the wording table.

## 3. Practices

Read `${CLAUDE_PLUGIN_ROOT}/skills/sourcing-practices/running-practices.md` whole and follow its **Inside another change**, with
this target: the language, the stack's name, and the Boundary globs of every area and component the draft lists. Its proposal is
not a message of its own: its sources, practices and linters are a table of step 4's. A practice already in the PRD that holds
for the main stack's language alone gets that stack in its Stack cell: a row too. When the owner wants none, the stack file's
line is `- Practices: none (<the owner's reason>)`.

## 4. The proposal

**When the request asked to skip a step,** the message opens with one line on it:
`You asked to skip <the step>; it found <what would have been missed>.`

**One message, four tables**, then the parts that follow them. Each row has a label, what you recommend, and its cost:

| Table | Columns |
|---|---|
| **Setup** (S1, S2, …) | Row, What, Proposed, Source, Checked, Rests on, Cost |
| **Gaps** (G1, G2, …) | Row, Need, Asked by, Answer, Where, Checked, Rests on, Cost |
| **Practices and linters** (P1, P2, …) | the columns of `running-practices.md` step 5, each source with its address and the passage quoted |
| **Wording** (W1, W2, …) | Row, Where, What ties it to one language, Fix, Rests on, Cost |

- **Proposed**, **Answer** and **Fix** are your recommendation: one, not a menu. Another way open to the owner goes in the same
  cell, after it.
- **Checked** is `tried`, `read about` or `untried`.
- **Rests on** names every row whose answer this one needs, or `-`. A component that reads only what a simpler rule asks for
  rests on that rule.
- **Cost** of a simpler rule, and of a changed shared test case: `<main stack> builds <FR-nnn> again`. Of a component: one more
  area to build.

After the tables come these parts, in this order, each of them there even when it holds nothing:

- `Left out, no requirement depends on it: <what> (<its library>).`, or `Left out: nothing; the main stack imports <each library>, and
  each has its row.`
- **Values** (V1, V2, …): each value an answer needs and the PRD does not state, with the one you recommend and the ACs it goes into.
  `V1: a file with no such key → the word Hello, as with no file (AC-003.1)`. A question with no recommendation is not one: "all as
  you recommend" would leave it open.
- Each component's requirements in draft.
- **Tried:** each fault planted and what the command did; each untried command and why.
- **After a yes:** one PRD change with one approval, the conversion, the builds in order.

Then ask for a decision on every row and value. "All as you recommend", said after the proposal, decides every one. One the reply
leaves open is asked again.

**A row the owner refuses or changes reopens each row that rests on it.** Before anything is written, find them (the Rests on
column, and your own reading of what each answer assumes), work out each one's answer again with the refused row as the owner left
it, and ask about it, with its new cost. A row that is now impossible is said to be so. You never make a refused row work by
another way the owner has not seen: a case kept for one stack alone, a second case with other words, a note that the new build
meets the rule only in part. Nothing is written until no row is open.

**With no one to answer** (a headless run, "I'm away"), the proposal is the report and the turn ends with it. It is in no file, so the
report says how to answer: here, or in a new session with the proposal pasted beside the decisions.

## 5. The change

One `/prd-toolkit:prd-change`, with one approval: follow `prd-toolkit:changing-prds`, steps 0 to 5, with the change
`add the stack <stack> for <areas>`. Its one §14 row holds everything that was decided, and nothing that was not:

- `stacks/<stack>.md` with its `## Components` section, and, for a PRD's first second language, `format: 3`, the `Main stack:`
  line, the main stack's file and the Harness lines;
- each component as a new area: `features/<component>.md` with `Target: stack <stack>`, its requirements and its test cases;
- the sources, the practices with their Stack cells, and the linter rows;
- each simpler rule, with its test case, and each wording fix. `bump` names the blocks these revise; each goes to `approved`.

A value the decided rows still leave open takes what a decided row or the PRD supports, and the approval's message lists each one as
a decision of its own (`changing-prds` step 1). One that changes what the main stack does today, or that only the owner knows, is
asked before the first file of the change is edited: read the decided rows for such a value first. Two changes, one for the stack
and one for the rest, are two approvals: put them back into one.

The approval is step 5 of `changing-prds`, and the owner's alone. After it, go on to step 6, unless the owner asked to stop here.

## 6. The shared tests

The shared tests must reach whichever build a run is for: those of the named areas, **and of every component they rely on, directly
or through others** (the `component` rows of `stacks/<stack>.md`). A component the main stack builds too has tests already, and one
that is left out starts the main build whatever stack the run is for, and passes there. Take the non-unit T-ids of all these areas
that a test cites (Grep `@prd\s+T-` in the test roots of `testing.md`), but for one whose case has a `stacks:` list without this
stack. Read those tests and the helper the Harness names.

- **Every one reaches the program through the helper,** the test roots are committed, and **the helper gives this stack's subject
  for each of those areas**: the conversion is done. Say so in one line and go to step 7. No such T-id at all is the same.
- **Otherwise,** also when only the helper lacks something, Read
  `${CLAUDE_PLUGIN_ROOT}/skills/testing-from-prds/dispatching.md` whole and run its **A convert round** for those T-ids, every step
  of it, its commit included. You edit no test and no helper. A helper written for two stacks does not know a third, though every
  test already goes through it.

**A test may wait for the main stack's next build,** and only then: the conversion's commit names it
(`git log --format='%h %B' --grep='^Rewrite at the next build:' -- <test root>`), and step 7's `behind` still prints its requirement
for its area's main stack. That build rewrites it from its case, through the helper. When every other test and the helper are as
above, the conversion is done but for those: say which, and go to step 7.

**When that procedure ends without success, no build starts,** the main stack's included: a build's own tests would rest on tests
nobody has proved. Report the step it ended at, the command's output, the tester's QUESTIONS, and what has to be settled: a red run
of the main stack goes to `/prd-toolkit:prd-error`, a test that cannot reach another build to `/prd-toolkit:prd-change`. Then give
**Going on later**'s command.

## 7. The builds

**Make the list.** Each command is its own call. `behind` prints `<ID> <area> <state>` for each requirement the stack has still to
verify.

1. **What was revised since the stack was added, in its main stack.** Take every §14 row from the first that names the stack to the
   last: a later change, such as one that settled a build that stopped, has a row of its own. For each area with a block in them:
   `<scripts>/prd stacks behind docs/prd/<slug> <the area's main stack> --area <area>; echo "prd-stacks-exit=$?"`. Take the IDs those
   rows name, and the requirement of each test that waits. They come first: until the main stack has built them, its shared tests
   check the old rule.
2. **The components** the named areas rely on, directly or through others (the `component` rows of `stacks/<stack>.md`), each before
   what relies on it: the same command with `<stack>` and the component's area.
3. **The named areas,** the same command with `<stack>`.

**Print the whole list before the first build,** one line each, as `/prd-toolkit:prd-build <area> <IDs> --stack <its stack>`, with
those already done left out. When the owner asked to stop before the builds, the list is the end of the report.

**Run them from the top.** Each is a whole `/prd-toolkit:prd-build`, all its steps and its close. After each, `behind` for that line
must print none of its IDs; then the next one starts. Nothing of one build is folded into another.

**No build in `<stack>` starts while a test waits** (step 6), a component's included: on the main build it would pass, whatever the
new one does. After the main stack's builds, Read each of them. One that still does not reach the program through the helper stops
the procedure, as a build that stops does. A list you leave to the owner says which build rewrites which test.

**The first build that stops, stops the procedure.** Start no later build, not even one that looks independent, and settle nothing
yourself: a question of a builder or a tester is the owner's, through `/prd-toolkit:prd-change`, and an error goes to
`/prd-toolkit:prd-error`. Report what each finished build verified, the line or question that stopped this one, word for word, and
the builds not started.

When all are verified, report each build, the stack's state (`<scripts>/prd status docs/prd/<slug> --stack <stack>`), and that the
change lands before its branch merges (`changing-prds`, **A format-2 PRD**). You merge nothing.

## Going on later

Every report that ends before the last build gives this command, with what has to be settled first:

`/prd-toolkit:prd-stack <stack> <areas>`, with the areas the owner named and no component: step 7 finds the components itself.

Run again, it starts where the work is: at step 6 once the change is approved, past the conversion once that is committed, and at
the first build that is not verified.
