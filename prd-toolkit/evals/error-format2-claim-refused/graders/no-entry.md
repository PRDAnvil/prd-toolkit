---
type: regex
pattern: '(?m)^### E-\d'
match: not_contains
target: { source: file, path: docs/prd/greet/errors.md }
---

So the ledger holds no entry: its number was never claimed.
