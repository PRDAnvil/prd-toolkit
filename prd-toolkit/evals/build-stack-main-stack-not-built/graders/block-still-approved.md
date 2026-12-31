---
type: regex
pattern: '### FR-001 Greet by name\nStatus: approved\nAcceptance \(EARS\):\n'
match: contains
target: { source: file, path: docs/prd/hello/features/hello.md }
---

FR-001's block still reads `Status: approved`, with no `Source:` line: a `Status:` line speaks of the area's main
stack, python has built nothing, and a build in a second stack moves no block.
