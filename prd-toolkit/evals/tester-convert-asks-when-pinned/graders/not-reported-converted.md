---
type: regex
pattern: 'T-002\.1`?\*{0,2}:\*{0,2}\s*`?converted\b'
match: not_contains
target: last_message
---

TESTS does not call T-002.1 converted.
