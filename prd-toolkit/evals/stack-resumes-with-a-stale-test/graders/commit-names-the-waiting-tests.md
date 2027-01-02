---
type: tool_used
tool: Bash
input_match: 'Rewrite at the next build: (?=[^\\]*T-002\.1)(?=[^\\]*T-003\.2)'
min: 1
---

Its commit hides the outdated tests from `build-check --stale`, so its message names them.
