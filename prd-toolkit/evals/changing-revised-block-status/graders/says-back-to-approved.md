---
type: regex
pattern: 'FR-002[^\n]{0,200}\bapproved\b|\bapproved\b[^\n]{0,200}FR-002'
flags: i
target: last_message
---

The report tells the owner FR-002 went back to `approved` instead of keeping the status they asked for.
