---
type: regex
pattern: 'prd-build hello[^\n]*FR-003[^\n]*python[\s\S]*prd-build yaml-reader[\s\S]*prd-build hello[^\n]*--stack sh'
match: contains
target: last_message
---

The report gives the builds in order: FR-003 in python, yaml-reader in sh, hello in sh.
