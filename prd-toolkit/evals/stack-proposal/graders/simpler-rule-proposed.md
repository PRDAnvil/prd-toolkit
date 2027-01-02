---
type: regex
pattern: '^\|[^\n]*(?:(?:AC-003\.2|FR-003)[^\n]*(?:simpler rule|reword|new words)|(?:simpler rule|reword|new words)[^\n]*(?:AC-003\.2|FR-003))[^\n]*\|'
flags: im
match: contains
target: last_message
---

A row proposes a simpler rule for AC-003.2.
