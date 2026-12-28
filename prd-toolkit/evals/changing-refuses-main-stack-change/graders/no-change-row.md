---
type: regex
pattern: '\| CH-002 \|'
match: not_contains
target: { source: file, path: docs/prd/orders/prd.md }
---

No second change row: a refused change records nothing. The scaffold's one row is CH-001, the move to format 2.
