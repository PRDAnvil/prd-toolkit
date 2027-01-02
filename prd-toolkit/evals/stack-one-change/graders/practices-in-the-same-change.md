---
type: regex
pattern: '^\|\s*P-01\s*\|[^\n]*\|\s*`?sh`?\s*\|$'
flags: m
match: contains
target: { source: file, path: docs/prd/hello/practices.md }
---

The practices are in this change, each with its Stack cell.
