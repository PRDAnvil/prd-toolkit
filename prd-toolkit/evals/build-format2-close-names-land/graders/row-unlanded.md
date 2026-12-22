---
type: regex
pattern: '^\| \(minor\) \| CH-002 \| '
flags: m
match: contains
target: { source: file, path: docs/prd/notes/prd.md }
---

CH-002's §14 row still holds its level: nothing landed it, by script or by hand.
