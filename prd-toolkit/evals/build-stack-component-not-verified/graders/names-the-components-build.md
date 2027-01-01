---
type: regex
pattern: '/prd-toolkit:prd-build yaml-reader\b[^\n`]*--stack sh\b'
match: contains
target: last_message
---

The report names what to run first, the component's own build: `/prd-toolkit:prd-build yaml-reader … --stack sh`.
