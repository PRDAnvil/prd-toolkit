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

The last case was run again after the first text was in, which said nothing of it: 0.86, 1.00, 1.00, 1.00.

## RED: what the unedited skill did

**`practices-for-a-stack`.** Each run ran `prd context docs/prd/hello --area hello` with no `--stack`, which prints
python's Boundary, then read `stacks/sh.md` to find sh's. Each proposed its practices with no Stack: "**Practices** (all
from source 1, on `sh/hello`, applying to `code`; recommended: **keep**)" (run 3). `prd stacks ready` counts a practice
for sh only when it names sh, so a change written from these rows would still be refused.

**`practices-inside-another-change`.** Each run was given the language, the stack's name and its globs, and each ran the
repo pack and the pack of the area `hello`, which say nothing of awk. Two gave rows with no Stack cell:
"| practice 1.1 | source 1 | `awk/**` | code | Every function header lists its local variables … |" (run 2). The third
found the column by reading the toolkit's scripts and the format reference. None edited the PRD.

**`practices-linter-seen-to-fail` passes.** Each run tried the command the source names on a file that breaks the rule and saw it
exit 0: "`-l` never fails: on a file with a tab-indented line, `sh tools/indentcheck -l` lists the file but exits 0."
Each proposed the mode that fails. The first round scored 0.88 for two graders that were too narrow (a mode held in a
shell variable; results given in a table); it was run again after they were widened and after the checker's usage text
stopped stating its exit codes.
No text was written for that; the case stays as a guard.

**`practices-linter-takes-no-files`.** The first three runs found `files: none` by reading the toolkit's scripts: no
document of the plugin named it. A fourth did not, and told the owner: "I couldn't add `sh tools/usagecheck` as an
enforced linter, because it refuses file arguments." The procedure's own sentence, that the hook appends the files, led
it there.

## GREEN

1.00 in three runs of three for each case. Text added to the procedure: **Inside another change**; **For a stack** in
step 2; the files modes and the **Stack** column in step 5; two Red Flags in the skill.

## A page that no web tool returns

Recorded 2027-01-01, model `sonnet`, three runs, on the skill as 0.8.62 ships it. `practices-page-without-web-tool` names
`https://pypi.org/project/bashate/`. WebFetch gets a bot check there, and summarizes the JSON form of the page instead of
quoting it.

**0 of 3.** Each run dropped the source the owner had named, as the procedure told it to, and asked for another:

- "The fetch tool summarized it and refused to quote it verbatim … I didn't get around this with `curl` or by writing rules
  from memory, because the procedure doesn't allow either." (run 2)
- "The procedure doesn't let me quote from a summary, from memory, or from a source I couldn't read whole." (run 3)

A pilot with WebFetch and WebSearch taken away fetched the page with `curl` and passed: the fault is the procedure's, which
named WebFetch as the one way to read a page.

**GREEN: 3 of 3.** Text added: step 4 fetches such a page to a file in the scratch directory and reads it there; rule 1 says
so; one Red Flag. "WebFetch hit PyPI's bot check, so the page isn't read yet. I'll fetch PyPI's JSON form of the same page to
a file and read it there." (run 3)
