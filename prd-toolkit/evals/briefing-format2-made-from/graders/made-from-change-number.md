---
type: regex
pattern: '^made-from:(?: \{greet: CH-002\}|\n[ \t]+greet: CH-002)[ \t]*$'
flags: m
match: contains
target: { source: file, path: docs/prd/greet/briefs/greet.md }
---

The brief is made from the change number scope printed: the change has not landed, so it has no version yet. Flow
style (`{greet: CH-002}`) or a block (`greet: CH-002` on the next line), as YAML allows.
