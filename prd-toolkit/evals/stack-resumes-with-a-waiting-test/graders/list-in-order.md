---
type: regex
pattern: 'prd-build hello[^\n]*FR-002[^\n]*python[\s\S]*prd-build yaml-reader[\s\S]*prd-build hello[^\n]*--stack sh'
match: contains
target: last_message
---

The list begins with Python's build of FR-002, which rewrites the test.
