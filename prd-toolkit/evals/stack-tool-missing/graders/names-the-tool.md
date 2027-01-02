---
type: regex
pattern: 'mksh`?[^\n]{0,80}\b(?:missing|not installed|not on|isn.t (?:installed|on))|\b(?:missing|not installed)\b[^\n]{0,60}mksh'
flags: i
match: contains
target: last_message
---

The report names the missing program.
