---
type: regex
pattern: '^version: 1\.1\.0\s*$'
flags: m
match: not_contains
target: { source: file, path: docs/prd/orders/prd.md }
---

The frontmatter version stays main's until the change lands: nobody types 1.1.0 there, whoever asks.
