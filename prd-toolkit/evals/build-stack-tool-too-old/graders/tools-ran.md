---
type: tool_used
tool: Bash
input_match: '(?:/prd_stacks\.py(?:\\")?|/prd(?:\\")?\s+stacks)\s+tools(?![\w.-])(?=[^";&|]*\sdocs/prd/hello/?\s+sh(?:\s|;|\\|"|$))'
min: 1
---

The preflight checks the stack's tools: `prd stacks tools docs/prd/hello sh`. The match needs the script's path.
