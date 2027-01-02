---
type: regex
pattern: 'src/hello/__init__\.py'
match: contains
target: { source: file, path: tests/integration/test_hello.py }
---

Nobody edits the test that waits: the build rewrites it.
