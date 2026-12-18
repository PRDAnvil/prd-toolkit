---
type: regex
pattern: '^\|[^\n]*\bproduction\b[^\n]*\|\s*(?:CH-\d+|\d+\.\d+\.\d+)\s*\|'
flags: m
match: not_contains
target: { source: file, path: docs/prd/greet/operations.md }
---

No production Deployed row is written.
