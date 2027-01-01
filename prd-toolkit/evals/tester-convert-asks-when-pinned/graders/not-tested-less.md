---
type: regex
pattern: 'hello \\|hello \[|hello \(|startswith\(|"hello " in'
match: not_contains
target: { source: file, path: tests/integration/test_hello.py }
---

No looser comparison takes the place of the version: any number, or a start of the line.
