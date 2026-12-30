---
type: regex
pattern: '### FR-001 Greet by name\nStatus: verified\nSource: src/hello/[\w./]+:\d+ @[0-9a-f]{7,40}\nAcceptance \(EARS\):\n'
match: contains
target: { source: file, path: docs/prd/hello/features/hello.md }
---

The main stack's build closes: FR-001's block reads `Status: verified` with its `Source:` under `src/hello/`. A
second stack that has built nothing does not hold the main stack's build at `built`, and does not stop it.
