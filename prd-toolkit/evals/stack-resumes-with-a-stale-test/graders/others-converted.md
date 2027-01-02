---
type: regex
pattern: 'run_hello\(\s*"Ann",\s*"Bo"'
match: contains
target: { source: file, path: tests/integration/test_hello.py }
---

The tests that can be converted are.
