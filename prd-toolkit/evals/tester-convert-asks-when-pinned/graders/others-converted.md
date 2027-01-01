---
type: regex
pattern: '(?=[\s\S]*@prd T-001\.2"""\s+(?:[^\n]*\n\s*){0,4}[^\n]*run_hello\()'
match: contains
target: { source: file, path: tests/integration/test_hello.py }
---

The other tests are converted: T-001.2's calls `run_hello`.
