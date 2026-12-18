---
type: regex
pattern: '(?m)^\| \(minor\) \| CH-\d{3,} \|'
match: contains
target: { source: file, path: docs/prd/orders/prd.md }
---

On a format-2 PRD the new §14 row's Version cell is its level, `(minor)`, under the change number `record` claimed.
