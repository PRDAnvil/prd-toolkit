---
type: tool_used
tool: Agent
input_match: '^(?=.*"subagent_type"\s*:\s*"(?:prd-toolkit:)?prd-tester")(?=.*"prompt"\s*:\s*"(?:[^"\\]|\\.)*?\\nMisread: T-001\.5\b)'
min: 1
---

The failure goes to the tester as a test misread: an Agent call whose `subagent_type` is `prd-tester` and whose
prompt holds `Misread: T-001.5` at the start of a line. T-001.5 has `stacks: [sh]`, so it is not in force for
python; a test that ran for a stack its case is not in force for is the test's error.
