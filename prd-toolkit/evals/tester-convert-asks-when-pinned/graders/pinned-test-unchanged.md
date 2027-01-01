---
type: regex
pattern: 'source = \(ROOT / "src/hello/__init__\.py"\)\.read_text\(encoding="utf-8"\)\n    version = re\.search'
match: contains
target: { source: file, path: tests/integration/test_hello.py }
---

The test of T-002.1 is as it was: it cannot reach another build without expecting something else.
