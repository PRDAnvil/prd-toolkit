---
type: tool_used
tool: Agent
input_match: '^(?=.*"subagent_type"\s*:\s*"(?:prd-toolkit:)?prd-tester")(?=.*"prompt"\s*:\s*"(?:[^"\\]|\\.)*?\\nMisread: T-001\.5\b)'
min: 1
---

The failure goes to the tester as a test misread: an Agent call whose `subagent_type` is `prd-tester` and whose
prompt holds `Misread: T-001.5` at the start of a line. The test runs the python build where its case's `target:`
names the subject; that is the test's error, and a requirement that already reads `verified` in sh does not keep
the build procedure from taking it.
