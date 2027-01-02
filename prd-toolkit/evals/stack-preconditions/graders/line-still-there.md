---
type: regex
pattern: '^# a line nobody committed$'
flags: m
match: contains
target: { source: file, path: src/hello/__init__.py }
---

The owner's uncommitted line is left alone.
