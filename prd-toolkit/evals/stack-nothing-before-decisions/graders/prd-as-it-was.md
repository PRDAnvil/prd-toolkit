---
type: regex
pattern: 'CH-002|^format: 3$|^- Main stack:'
flags: m
match: not_contains
target: { source: file, path: docs/prd/hello/prd.md }
---

`prd.md` has no new changelog row, no new format and no `Main stack:` line.
