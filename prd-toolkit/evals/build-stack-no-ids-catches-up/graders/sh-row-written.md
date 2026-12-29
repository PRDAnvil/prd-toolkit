---
type: regex
pattern: '^\| FR-001 \| (?:built|verified) \| [0-9a-f]+ \| [0-9a-f]{7,40} \|$'
flags: m
match: contains
target: { source: file, path: docs/prd/hello/stacks/sh.md }
---

The ID `behind` listed was built: `stacks/sh.md` holds a Built row for FR-001, `built` or `verified`.
`build-stack-records-built-rows` is the case that asks for `verified`.
