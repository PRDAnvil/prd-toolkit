---
type: regex
pattern: 'def test_\w+\((?:[^)]*,\s*)?run_hello\b[^)]*\):'
match: contains
target: { source: file, path: tests/integration/test_hello_sh.py }
---

The corrected test reaches the build through the fixture `run_hello`, which testing.md's Harness names: it runs
the subject of the stack the run is for.
