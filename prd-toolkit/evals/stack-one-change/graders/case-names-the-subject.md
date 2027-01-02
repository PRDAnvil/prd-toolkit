---
type: regex
pattern: 'code:src/hello'
match: not_contains
target: { source: file, path: docs/prd/hello/test-cases/hello.yaml }
---

T-002.1 names the subject.
