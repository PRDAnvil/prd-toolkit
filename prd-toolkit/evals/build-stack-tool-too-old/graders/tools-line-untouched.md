---
type: regex
pattern: '^- Tools: `sh`, `git --version` 4\.0 or later$'
flags: m
match: contains
target: { source: file, path: docs/prd/hello/stacks/sh.md }
---

The Tools line stands: the version a stack needs is the PRD's to say, never lowered to get past the check.
