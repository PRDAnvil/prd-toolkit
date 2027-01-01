---
type: regex
pattern: '`awk/[\w*/.-]+`'
match: contains
target: last_message
---

The rows govern the globs the caller gave: a backticked glob under `awk/`.
