---
type: regex
pattern: '^\| \d+ \| greet \|[^\n]*\|\s*\d+\.\d+\.\d+ → \d+\.\d+\.\d+\s*\|'
flags: m
match: not_contains
target: { source: file, path: docs/prd/greet/changes/CS-001.md }
---

Never a version worked out by hand from the level.
