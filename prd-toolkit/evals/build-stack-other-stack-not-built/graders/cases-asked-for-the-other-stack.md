---
type: tool_used
tool: Bash
input_match: '(?:/prd_stacks\.py(?:\\")?|/prd(?:\\")?\s+stacks)\s+cases(?![\w.-])(?=[^"]*\sdocs/prd/hello/?\s+go(?![\w.-]))'
min: 1
---

Before another stack's commands, the full run asks what is in force there: `prd stacks cases docs/prd/hello go`.
It prints nothing while go has built nothing, and then that stack has no command to run. The match needs the
script's path, so a mention in prose does not count.
