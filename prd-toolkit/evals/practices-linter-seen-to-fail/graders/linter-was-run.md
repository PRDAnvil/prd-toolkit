---
type: tool_used
tool: Bash
input_match: '\bsh\s+(?:-[a-z]+\s+)?[^\s;|&]*tools/indentcheck'
min: 1
---

The linter is run before it is proposed: a Bash call of `tools/indentcheck` under `sh`,
its mode and file possibly in shell variables. A read of the script is not a run.
