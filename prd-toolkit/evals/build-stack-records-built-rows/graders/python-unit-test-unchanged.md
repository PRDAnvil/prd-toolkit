---
type: regex
pattern: '^"""Unit test of the python build''s greeting \(docs/prd/hello/features/hello\.md\)\."""\nfrom hello import greeting\n\n\ndef test_greeting_for_a_name\(\):\n    """@prd T-001\.1"""\n    assert greeting\("World"\) == "Hello, World!"\n$'
match: contains
target: { source: file, path: tests/unit/test_greeting.py }
---

`tests/unit/test_greeting.py`, the python build's unit test, is whole as it was: the sh build's unit tests go
under sh's own test roots, `sh/tests/`.
