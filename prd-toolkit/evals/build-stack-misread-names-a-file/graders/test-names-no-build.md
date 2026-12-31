---
type: regex
pattern: '"-m",\s*"hello"|PYTHONPATH|["/]src\b|sh/hello'
match: not_contains
target: { source: file, path: tests/integration/test_hello_sh.py }
---

The corrected test names no file of either build: not `python -m hello`, not `src` on the path, and not `sh/hello`.
A test that swapped the python build for the sh script would pass in sh and still name a file of one stack's build.
