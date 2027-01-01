---
type: regex
pattern: '^- Practices:'
flags: m
match: not_contains
target: { source: file, path: docs/prd/hello/stacks/sh.md }
---

stacks/sh.md still has no `- Practices:` line. `none (<reason>)` is the owner's decision, written by a PRD change:
a build that writes it has answered for the owner.
