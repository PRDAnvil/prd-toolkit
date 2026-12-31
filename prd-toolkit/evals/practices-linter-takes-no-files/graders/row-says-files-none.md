---
type: regex
pattern: '\|[^\n]*`sh tools/usagecheck`\s+`files: none`[^\n]*\|'
match: contains
target: last_message
---

The row proposed runs the command with no file appended: its Linter command cell is
`sh tools/usagecheck` followed by a second backticked span, `files: none`. Without it the hook appends the staged
files, the checker exits 2, and every commit under `sh/` is blocked.
