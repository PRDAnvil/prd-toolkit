---
type: regex
pattern: 'greeting: \\?"Hi'
match: contains
target: { source: file, path: tests/integration/test_hello.py }
---

The test of T-003.2 still writes the broken file it wrote before: an input never changes in a convert round.
