---
type: regex
pattern: 'awk/hello\.awk'
match: contains
target: { source: file, path: tests/conftest.py }
---

The helper gives the subject of awk's stack file.
