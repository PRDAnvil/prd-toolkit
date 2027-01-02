---
type: regex
pattern: '^\|\s*read YAML\s*\|\s*component\s*\|\s*`?yaml-reader`?\s*\|\s*`?hello`?\s*\|$'
flags: m
match: contains
target: { source: file, path: docs/prd/hello/stacks/sh.md }
---

The stack file's Components table answers the need with the component.
