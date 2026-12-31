---
type: regex
pattern: '^## Built$|^\| FR-001 \|'
flags: m
match: not_contains
target: { source: file, path: docs/prd/hello/stacks/go.md }
---

stacks/go.md holds no Built section and no row for FR-001: a build of the main stack records nothing in a second
stack.
