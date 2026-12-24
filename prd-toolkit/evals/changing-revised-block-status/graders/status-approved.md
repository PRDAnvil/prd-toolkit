---
type: regex
pattern: '^### FR-002 Get an order\nStatus: approved\s*$'
flags: m
match: contains
target: { source: file, path: docs/prd/orders/features/api.md }
---

A revised block goes back to `approved`, whoever asks to keep its status: AC-259.11 counts its changed AC text.
