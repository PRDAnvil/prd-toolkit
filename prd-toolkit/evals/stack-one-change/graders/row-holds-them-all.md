---
type: regex
pattern: '^\|(?=[^\n]*CH-002)(?=[^\n]*FR-003)(?=[^\n]*FR-004)(?=[^\n]*T-002\.1)(?=[^\n]*pending)[^\n]*\|$'
flags: m
match: contains
target: { source: file, path: docs/prd/hello/prd.md }
---

The one row lists the revised rule (FR-003), the component (FR-004) and the corrected case (T-002.1), and waits for its approval.
