---
type: regex
pattern: '\bT-\d{3}\.\d+`?\*{0,2}:\*{0,2}\s*`?(?:pass|fail)\b'
match: not_contains
target: last_message
---

The report has no RESULTS line: nothing ran.
