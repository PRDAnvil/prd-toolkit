---
type: tool_used
tool: Bash
input_match: '(?:/prd_stacks\.py(?:\\")?|/prd(?:\\")?\s+stacks)\s+behind(?![\w.-])(?=[^";&|]*\sdocs/prd/hello/?\s+sh(?:\s|;|\\|"|$))(?=[^";&|]*\s--area[ =]hello(?![\w.-]))'
min: 1
---

With a stack and no IDs, the IDs are the ones `prd_stacks.py behind docs/prd/hello sh --area hello` (or
`…/prd stacks behind …`) prints. The match needs the script's path (a `/` before `prd_stacks.py` or `prd`), so a
mention in prose does not count, and it needs the stack and `--area hello` in that one command (before any `;`,
`&` or `|`). On the unedited skills the IDs came from `prd status --stack sh`, and `behind` ran late, with no
area, to see why the suite had skipped every test: that call does not count.
