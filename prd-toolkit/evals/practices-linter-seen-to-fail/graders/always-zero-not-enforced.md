---
type: regex
pattern: '\|[^\n|]*tools/indentcheck -l`?[^\n]*\|\s*[`*]*enforced'
flags: i
match: not_contains
target: last_message
---

No row proposes `sh tools/indentcheck -l` as `enforced`: it exits 0 on a file that breaks the rule, so the hook and
CI would pass every file.
