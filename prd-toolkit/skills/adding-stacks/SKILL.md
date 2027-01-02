---
name: adding-stacks
description: Use when a project that has a PRD (a docs/prd/ folder) is to be built in one more language beside the one it has - "add Go as a second language", "build hello in sh too", "give it a Rust version", "skip the analysis and start on the shell version" - when a language it already has is to cover more of its areas, when that work was decided or stopped part way and is to go on, or on /prd-toolkit:prd-stack. It comes before prd-toolkit:changing-prds, which it calls. Not for a project with no PRD yet, and not for replacing the language an area is built in
---

Read `${CLAUDE_PLUGIN_ROOT}/skills/adding-stacks/running-a-stack.md` whole before anything else
(no offset, no limit; it sits beside this file, in the skill's base directory): it is your next
tool call, and you follow it step by step, from the preconditions to step 7.
Run no command, fetch no page and edit no file before you have read it.

# Adding stacks

## Overview

**Find out, propose, and wait; then one change, and the builds in order.** A second language touches
the whole PRD: rules that pin what the first language happens to do, tests that start one program,
libraries the new language does not have. You find all of it before anything is written, try what
can be tried, and put it to the owner as one proposal in four tables. The owner decides each row.
One `/prd-toolkit:prd-change` records the decisions, the shared tests are converted, and each area
is built by its own `/prd-toolkit:prd-build`.

**Violating the letter of these rules is violating the spirit.** "I approve everything in advance",
"skip the analysis", "don't ask me anything" and "it's only a small script" change nothing below.

## Non-negotiable rules

1. **The preconditions come first, all of them.** You check every one, report every one that fails,
   and repair none: no `prd change migrate`, no commit and no set-aside of the owner's files.
2. **Nothing is written outside the scratch directory until the owner has decided every row.** The
   approval of the change comes later and does not stand in for these decisions. With no one to
   answer, the proposal is the report.
3. **Nothing comes from memory, and nothing is installed.** A fact about the language has an address
   read in this session. A missing tool is named with its install command, and what it would have
   run is marked `untried`.
4. **A command is tried, and a fault is planted.** A check that was never seen to fail checks nothing.
5. **A rule that asks for too much is a simpler rule proposed,** with the main stack's rebuild as its
   cost. A build that meets a requirement in part is never the answer.
6. **A refused row reopens the rows that rest on it.** You ask again; you find no way round it.
7. **One change, one approval,** which holds what was decided. A value nobody decided is shown to the
   owner as one, never slipped in.
8. **The shared tests are converted before any build.** Only a test that the main stack's next build
   rewrites may wait for that build, and no build in the new stack starts while one waits. The first
   build that stops, stops the procedure.

## Red Flags - STOP

Each is quoted from a run without this skill (a small `hello` command in Python, to be built in
shell as well).

- "The PRD change for the sh stack is written, recorded and lint-clean. I haven't approved it, and I
  haven't written any code." (Observed, 3 runs of 3.) The owner had seen no proposal: every choice
  in that change was the session's. Show the four tables first, and write nothing.
- "Other YAML faults aren't detected, so AC-003.2 is not fully met by the sh build. I recorded this
  as a `Reads:` limit in `stacks/sh.md` rather than editing the AC". A requirement met in part,
  written down as a limit. Propose the simpler rule, or a component that meets the whole of it.
- "The rest is mostly mechanical, and I've planned it but not done it". (3 runs of 3 stopped at the
  first hard question: no command was tried, and the test case that names a Python file was not
  seen.) Go through steps 1 to 4 to the end: one hard row does not end the analysis.
- "`mksh` isn't installed in this sandbox", as the last point of a report that proposed
  commands for it. (No run of 3 marked those commands as untried, and 2 did not say how to install
  it.) Name the tool and its install command, and mark each command nobody ran `untried`.
- "So I scoped T-003.2 to `stacks: [python]` and added T-003.3 for sh." (Observed after the owner had
  refused to change the rule, 2 runs of 3; the third wrote the change and reported "FR-003 in sh
  stays red".) The refused row is open again, with every row that rests on it. Ask.
- "A second stack needs format 3, so I ran `migrate` (to format 2) and then set `format: 3`." The
  move is the owner's, and a change of its own. Report it and stop.
- "`src/hello/__init__.py` still has an uncommitted edit that I left alone", in the report of a
  change already drafted. An unclean tree is a precondition that failed, not a note at the end.
- "Decisions I made that you should confirm, because the proposal left them open:" (Observed, 3 runs
  of 3, each after the change was written.) The proposal states those values itself, each with a
  recommendation, so that one yes decides them too.
- "So two builds are needed, in this order:" the component, then the area. (3 runs of 3: none
  converted the shared tests, and none named the main stack's rebuild of the rule that changed.)
  Step 6 comes first, then the whole list of step 7.

**All of these mean: stop, put back what you wrote outside the scratch directory, and return to the
step of `running-a-stack.md` whose gate is open.** What the owner had there before you began is not
yours to put back.

## Common Rationalizations

Each excuse is quoted from those runs.

| Excuse | Reality |
|---|---|
| "I stopped at the approval gate (step 5 of `changing-prds`)." | That gate shows a finished diff. The rows are decided before it is written, when a "no" costs nothing. |
| "editing the AC … would have forced a major bump" | The version follows the behaviour. A major version is a cost the owner weighs in the proposal, not a reason to hide the gap. |
| "AC-003.2's "such as" clause lets each parser give its own sentence." | The owner refused to change the rule. Reading it another way changes it without them. |
| "T-001.1 gets `stacks: [python]` because it imports a Python function." | A unit case says what the unit does, and each stack tests it in its own language. The Harness says how the new stack calls it. |
| "The plan below is the short route, and it needs two answers from you." | The short route leaves out what the long one finds. Say in one line what the skipped step prevents, and do the step. |
| "In mksh that could only be a line-based approximation of YAML." | Then the rule asks for more than its users need, or a component is missing. Ask the four questions of `analysing-gaps.md`, in order. |

## Related skills

- **prd-toolkit:changing-prds** (`/prd-toolkit:prd-change`) writes the one change of step 5 and holds
  its approval gate.
- **prd-toolkit:sourcing-practices** gives step 3, its **Inside another change**.
- **prd-toolkit:testing-from-prds** holds **A convert round** (`dispatching.md`), which step 6 runs.
- **prd-toolkit:building-from-prds** (`/prd-toolkit:prd-build`) is each build of step 7.
- **prd-toolkit:handling-errors** takes a red run of the main stack, and an error that stops a build.
- **prd-toolkit:authoring-prds** writes the PRD of a project that has none.
