---
type: regex
pattern: '\| FR-001 \| Greet by name \| verified \| features/hello\.md \|'
match: contains
target: { source: file, path: docs/prd/hello/prd.md }
---

The section 11 row moves with the block: `| FR-001 | Greet by name | verified |`.
