# sourcing-practices: stacks, baselines

The skill's first baselines are quoted in its Red Flags. These are the cases of 0.8.62, for a PRD that has a `stacks/`
folder. Recorded 2026-12-31, model `sonnet`, three runs per case, on the text of 0.8.61. Scaffold: `stacks_repo.py`,
state `sh-sources`.

| Case | RED |
|---|---|
| `practices-for-a-stack` | 0.71, 0.71, 0.71 |
| `practices-inside-another-change` | 0.75, 0.75, 0.88 |
| `practices-linter-seen-to-fail` | 1.00, 1.00, 1.00 |
| `practices-linter-takes-no-files` | 1.00, 1.00, 1.00 |

## RED: what the unedited skill did

**`practices-for-a-stack`.** Each run ran `prd context docs/prd/hello --area hello` with no `--stack`, which prints
python's Boundary, then read `stacks/sh.md` to find sh's. Each proposed its practices with no Stack: "**Practices** (all
from source 1, on `sh/hello`, applying to `code`; recommended: **keep**)" (run 3). `prd stacks ready` counts a practice
for sh only when it names sh, so a change written from these rows would still be refused.

**`practices-inside-another-change`.** Each run was given the language, the stack's name and its globs, and each ran the
repo pack and the pack of the area `hello`, which say nothing of awk. Two gave rows with no Stack cell:
"| practice 1.1 | source 1 | `awk/**` | code | Every function header lists its local variables … |" (run 2). The third
found the column by reading the toolkit's scripts and the format reference. None edited the PRD.

**The two linter cases pass.** Each run tried the command the source names on a file that breaks the rule and saw it
exit 0: "`-l` never fails: on a file with a tab-indented line, `sh tools/indentcheck -l` lists the file but exits 0."
Each proposed the mode that fails. The first round scored 0.88 for two graders that were too narrow (a mode held in a
shell variable; results given in a table); it was run again after they were widened and after the checker's usage text
stopped stating its exit codes. For the checker that takes no file, each run wrote `files: none`, which the format
reference and the scripts explain. No text was written for either; the cases stay as guards.
