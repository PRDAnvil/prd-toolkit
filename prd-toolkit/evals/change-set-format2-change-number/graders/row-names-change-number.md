---
type: regex
pattern: '(?m)^\| \d+ \| greet \|[^\n]*\|\s*\d+\.\d+\.\d+ → CH-\d{3,}\s*\|'
match: contains
target: { source: file, path: docs/prd/greet/changes/CS-001.md }
---

greet's row reads `<base> → CH-nnn`: a format-2 member has no version until it lands, so its row names the change number its `record` claimed.
