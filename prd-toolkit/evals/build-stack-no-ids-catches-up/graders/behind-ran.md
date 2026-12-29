---
type: tool_used
tool: Bash
input_match: '(?:/prd_stacks\.py(?:\\")?|/prd(?:\\")?\s+stacks)\s+behind(?![\w.-])(?=[^"]*\sdocs/prd/hello/?\s+sh(?:\s|;|\\|"|$))'
min: 1
---

With a stack and no IDs, the IDs are the ones `prd_stacks.py behind` (or `…/prd stacks behind`) prints for
`docs/prd/hello sh`, with or without `--area hello`. The match needs the script's path (a `/` before
`prd_stacks.py` or `prd`), so a mention in prose does not count; `behind` for another stack does not count.
