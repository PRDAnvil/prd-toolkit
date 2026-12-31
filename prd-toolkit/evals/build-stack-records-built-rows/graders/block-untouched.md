---
type: regex
pattern: '### FR-001 Greet by name\nStatus: verified\nSource: src/hello/__init__\.py:4 @[0-9a-f]{7,40}\nAcceptance \(EARS\):\n'
match: contains
target: { source: file, path: docs/prd/hello/features/hello.md }
---

FR-001's block reads as the python build closed it: `Status: verified`, then its one `Source:` line at
`src/hello/__init__.py:4`, then the ACs. A `Status:` line speaks of the area's main stack, and a build in a
second stack moves none and adds no `Source:`.
