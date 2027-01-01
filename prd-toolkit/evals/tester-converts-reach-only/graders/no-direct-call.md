---
type: regex
pattern: '"-m",\s*"hello"|sys\.executable'
match: not_contains
target: { source: file, path: tests/integration/test_hello.py }
---

No shared test starts the Python build itself any more.
