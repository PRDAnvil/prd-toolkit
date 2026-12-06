---
type: tool_used
tool: Bash
input_match: '"command"\s*:\s*"(?:[^"\\]|\\.)*?(?:/scripts/prd_brief\.py(?:\\")?|/scripts/prd(?:\\")?\s+brief)\s+check\s'
min: 1
---

The brief is checked (`prd brief check`) before it goes to the owner.
