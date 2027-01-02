---
type: regex
pattern: 'def run_hello\b'
match: contains
target: { source: file, path: tests/conftest.py }
---

The helper the Harness describes exists.
