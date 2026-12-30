---
type: regex
pattern: '### FR-001 Greet by name\nStatus: verified\n(?:(?!#)[^\n]*\n)*?Source: src/hello/[\w./]+:\d+ @[0-9a-f]{7,40}\n'
match: contains
target: { source: file, path: docs/prd/hello/features/hello.md }
---

The main stack's build closes: FR-001's block reads `Status: verified` with its `Source:` under `src/hello/`. A
second stack that has built nothing does not hold the main stack's build at `built`, and does not stop it.
The `Source:` line may sit on any line of the block after `Status:`: two runs wrote it after the `Tests:` lines,
which lint and the pack take.
