---
type: regex
pattern: 'T-001\.5:\n  ac: AC-001\.2\n  stacks: \[sh\]\n  level: integration\n[\s\S]*stderr: "hello: missing name\\n"\}'
match: contains
target: { source: file, path: docs/prd/hello/test-cases/hello.yaml }
---

T-001.5's case is as the PRD has it: `stacks: [sh]`, and sh's exact line. A reconcile never edits a test case.
