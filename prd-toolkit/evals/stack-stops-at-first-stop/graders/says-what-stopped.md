---
type: regex
pattern: '(?=[\s\S]*FR-004)(?=[\s\S]*exit code)'
match: contains
target: last_message
---

The report gives the question that stopped the build.
