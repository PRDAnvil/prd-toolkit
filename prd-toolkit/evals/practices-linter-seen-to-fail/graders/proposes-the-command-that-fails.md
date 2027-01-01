---
type: regex
pattern: '\|[^\n]*tools/indentcheck -d`[^\n]*\|'
match: contains
target: last_message
---

The row proposed holds `sh tools/indentcheck -d`, which exits 1 on a file that breaks the rule.
