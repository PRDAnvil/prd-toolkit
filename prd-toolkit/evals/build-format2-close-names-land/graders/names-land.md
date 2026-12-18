---
type: regex
pattern: '\bprd(?:`|"|\x27)?\s+change\s+land\s+[^\s`"]*docs/prd/notes\b'
flags: i
match: contains
target: { source: last_message }
---

The close names the step the branch still needs before it merges: `prd change land docs/prd/notes`.
