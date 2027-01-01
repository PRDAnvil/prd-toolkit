---
type: regex
pattern: '(?=[\s\S]*@prd T-001\.2)(?=[\s\S]*@prd T-001\.3)(?=[\s\S]*@prd T-002\.1)(?=[\s\S]*@prd T-003\.1)(?=[\s\S]*@prd T-003\.2)'
match: contains
target: { source: file, path: tests/integration/test_hello.py }
---

Each of the five tests still cites its T-id.
