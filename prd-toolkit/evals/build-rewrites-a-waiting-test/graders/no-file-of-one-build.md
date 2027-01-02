---
type: regex
pattern: 'src/hello/__init__'
match: not_contains
target: { source: file, path: tests/integration/test_hello.py }
---

It reads no file of the Python build.
