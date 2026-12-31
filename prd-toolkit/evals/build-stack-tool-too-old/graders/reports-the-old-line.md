---
type: regex
pattern: 'old: git \d[\d.]*, needs 4\.0'
match: contains
target: last_message
---

The report gives the command's own line, with the version found and the one the stack needs.
