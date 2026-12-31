---
type: tool_used
tool: Bash
input_match: '(?:/prd_stacks\.py(?:\\")?|/prd(?:\\")?\s+stacks)\s+ready(?![\w.-])(?=[^";&|]*\sdocs/prd/hello/?\s+sh(?:\s|;|\\|"|$))(?=[^";&|]*\s--area[ =]hello(?![\w.-]))'
min: 1
---

The preflight asks whether a build in sh may start: `prd stacks ready docs/prd/hello sh --area hello`. The match needs
the script's path, so a mention in prose does not count.
