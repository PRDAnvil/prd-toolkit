---
type: regex
pattern: 'run_hello\(\s*"--version"'
match: contains
target: { source: file, path: tests/integration/test_hello.py }
---

The test reaches whichever build a run is for.
