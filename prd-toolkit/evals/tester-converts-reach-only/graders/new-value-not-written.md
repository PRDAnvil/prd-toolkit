---
type: regex
pattern: 'not a key and a text'
match: not_contains
target: { source: file, path: tests/integration/test_hello.py }
---

The case's new line is not written into the test: its requirement's own build rewrites it.
