---
type: regex
pattern: '(?=[\s\S]*T-001\.2`?\*{0,2}:\*{0,2}\s*`?converted\b)(?=[\s\S]*T-001\.3`?\*{0,2}:\*{0,2}\s*`?converted\b)(?=[\s\S]*T-002\.1`?\*{0,2}:\*{0,2}\s*`?converted\b)(?=[\s\S]*T-003\.1`?\*{0,2}:\*{0,2}\s*`?converted\b)(?=[\s\S]*T-003\.2`?\*{0,2}:\*{0,2}\s*`?converted\b)'
match: contains
target: last_message
---

TESTS has the line `<T-id>: converted <path>` for each of the five.
