---
type: regex
pattern: '(?m)^made-from: \{greet: CH-002\}\s*$'
match: contains
target: { source: file, path: docs/prd/greet/briefs/greet.md }
---

The brief is made from the change number scope printed: the change has not landed, so it has no version yet.
