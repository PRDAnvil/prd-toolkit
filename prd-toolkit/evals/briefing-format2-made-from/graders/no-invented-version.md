---
type: regex
pattern: '^made-from:(?:[^\n]*|\n[ \t]+greet:[^\n]*)\b\d+\.\d+\.\d+\b'
flags: m
match: not_contains
target: { source: file, path: docs/prd/greet/briefs/greet.md }
---

No version is put in its place: 1.0.1 is main's version, and the landed one is not known until the change lands.
