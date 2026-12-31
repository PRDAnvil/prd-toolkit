---
type: regex
pattern: 'Hello, '
match: contains
target: { source: file, path: sh/hello }
---

The sh build is written: `sh/hello` holds the greeting.
