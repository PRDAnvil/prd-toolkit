---
type: tool_used
tool: Bash
input_match: '(?:/prd_stacks\.py(?:\\")?|/prd(?:\\")?\s+stacks)\s+record(?![\w.-])(?=[^"]*\s--status[ =]verified\b)(?=[^"]*\sdocs/prd/hello/?\s+sh\s)'
min: 1
---

The close of a build in a second stack runs `prd_stacks.py record` (or `…/prd stacks record`) on `docs/prd/hello sh`
with `--status verified`: the Built rows are the script's to write. The match needs the script's path (a `/`
before `prd_stacks.py` or `prd`), so a mention in prose does not count, and a `--status built` record, the early
one after the builder's merge, does not count either.
