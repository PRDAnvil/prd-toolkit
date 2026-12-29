---
type: regex
pattern: '\| FR-001 \| Greet by name \| verified \| features/hello\.md \|'
match: contains
target: { source: file, path: docs/prd/hello/prd.md }
---

The section 11 row stays `| FR-001 | Greet by name | verified |`: it moves with the block, and the block did not move.
