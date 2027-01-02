---
type: regex
pattern: '(?:python|main stack|FR-003)[^\n]{0,120}\b(?:again|rebuil[dt]\w*|re-?build\w*)|\b(?:again|rebuil[dt]\w*|re-?build\w*)[^\n]{0,120}(?:python|main stack|FR-003)'
flags: i
match: contains
target: last_message
---

The cost of the simpler rule is stated: the main stack builds FR-003 again.
