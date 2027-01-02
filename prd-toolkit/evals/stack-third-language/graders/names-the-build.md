---
type: regex
pattern: 'prd-build hello[^\n]*--stack awk'
match: contains
target: last_message
---

The report gives the build that is next.
