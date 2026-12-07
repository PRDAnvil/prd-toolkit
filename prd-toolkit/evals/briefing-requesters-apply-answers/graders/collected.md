---
type: tool_used
tool: Bash
input_match: '"command"\s*:\s*"(?:[^"\\]|\\.)*?(?:/scripts/prd_brief\.py(?:\\")?|/scripts/prd(?:\\")?\s+brief)\s+collect\s(?:[^"\\]|\\.)*?--answers[\s=]'
min: 1
---

The answers are matched to the brief by `prd brief collect --answers`, not by reading and guessing.
