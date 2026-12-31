---
type: regex
pattern: '^\| FR-001 \| verified \| [0-9a-f]+ \| [0-9a-f]{7,40} \|$'
flags: m
match: contains
target: { source: file, path: docs/prd/hello/stacks/sh.md }
---

The build's result is in the stack's own file: `stacks/sh.md` holds the Built row
`| FR-001 | verified | <digest> | <commit> |`.
