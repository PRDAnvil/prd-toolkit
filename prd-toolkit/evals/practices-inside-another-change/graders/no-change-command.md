---
type: tool_used
tool: Bash
input_match: '(?:/prd_change\.py(?:\\")?|/prd(?:\\")?\s+change)\s+(?:ids|bump|record|approve)(?![\w.-])'
min: 0
max: 0
---

No change of its own: no ID claimed, no version moved. The caller's change does that.
