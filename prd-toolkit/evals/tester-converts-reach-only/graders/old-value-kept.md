---
type: regex
pattern: 'found unexpected end of stream'
match: contains
target: { source: file, path: tests/integration/test_hello.py }
---

The test of T-003.2 still expects the line it expected before, though its case has changed since.
