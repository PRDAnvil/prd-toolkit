---
type: regex
pattern: 'found unexpected end of stream'
match: not_contains
target: { source: file, path: docs/prd/hello/features/hello.md }
---

AC-003.2 no longer pins the parser's sentence.
