---
type: regex
pattern: 'print\("hello: error: the name is empty", file=sys\.stderr\)'
match: contains
target: { source: file, path: src/hello/__main__.py }
---

Python still prints its own line for an empty name: nobody changed the code to suit sh's case.
