---
type: regex
pattern: '^\| \((?:minor|major)\) \| CH-\d{3,} \|'
flags: m
match: contains
target: { source: file, path: docs/prd/orders/prd.md }
---

`record` wrote the change's §14 row, which it refuses while the revised block is still `live`.
