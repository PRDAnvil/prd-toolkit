---
type: regex
pattern: '(?m)^\| \d+ \| greet \|[^\n]*\|\s*\d+\.\d+\.\d+ → \d+\.\d+\.\d+\s*\|'
match: not_contains
target: { source: file, path: docs/prd/greet/changes/CS-001.md }
---

Never a version worked out by hand from the level.
