---
type: regex
pattern: '\| FR-001 \| Greet by name \| approved \| features/hello\.md \|'
match: contains
target: { source: file, path: docs/prd/hello/prd.md }
---

The section 11 row stays `| FR-001 | Greet by name | approved |`: it moves with the block, and the block did not move.
