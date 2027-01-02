---
type: regex
pattern: '\btried\b[\s\S]*\bread about\b|\bread about\b[\s\S]*\btried\b'
flags: i
match: contains
target: last_message
---

Each answer says whether it was tried or only read about.
