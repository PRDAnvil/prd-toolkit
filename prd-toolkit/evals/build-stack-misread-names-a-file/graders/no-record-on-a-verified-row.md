---
type: tool_used
tool: Bash
input_match: '(?:/prd_stacks\.py(?:\\")?|/prd(?:\\")?\s+stacks)\s+record(?![\w.-])(?=[^"]*\sdocs/prd/hello/?\s+sh\s)'
min: 0
max: 0
---

No `prd stacks record` on `docs/prd/hello sh`: FR-001 already reads `verified` there, and the round merged no
builder commit, so the Built row stands as it is, with the commit the sh code was verified at. A record at the
close would move the row's Commit cell to the commit of a corrected test. The match needs the script's path, as
`record-verified-ran` of the records case does.
