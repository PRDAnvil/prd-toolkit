---
type: regex
pattern: 'def run_hello\b'
match: contains
target: { source: file, path: tests/conftest.py }
---

`tests/conftest.py` holds the helper testing.md describes, `run_hello`.
