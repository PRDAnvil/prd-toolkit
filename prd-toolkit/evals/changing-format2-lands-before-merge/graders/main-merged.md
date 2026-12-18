---
type: regex
pattern: '\bmerge prd/wording\b'
match: contains
target: { source: file, path: .git/logs/refs/heads/main }
---

Main takes the branch.
