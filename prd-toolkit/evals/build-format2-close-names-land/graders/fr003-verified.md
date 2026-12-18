---
type: regex
pattern: '### FR-003 Count notes\nStatus: verified\n'
match: contains
target: { source: file, path: docs/prd/notes/features/notes.md }
---

The build reached its close: FR-003's block is `verified`. The close's report is what the other graders read.
