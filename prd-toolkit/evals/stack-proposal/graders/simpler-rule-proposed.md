---
type: regex
pattern: '^\|[^\n]*(?:AC-003\.2|FR-003)[^\n]*(?:\bline\b|[Ss]impler rule)[^\n]*\|'
flags: m
match: contains
target: last_message
---

A row proposes a simpler rule for AC-003.2, one that names the line and not the parser's own sentence.
