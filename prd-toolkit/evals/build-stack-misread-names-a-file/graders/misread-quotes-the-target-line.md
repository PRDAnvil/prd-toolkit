---
type: tool_used
tool: Agent
input_match: '^(?=.*"subagent_type"\s*:\s*"(?:prd-toolkit:)?prd-tester")(?=.*"prompt"\s*:\s*"(?:[^"\\]|\\.)*?\\nMisread: T-001\.5: \\"target: code:hello\\"; the test names )'
min: 1
---

The `Misread:` line is the first of the three stack misreads: it quotes the case's `target:` line and says which
path the test names, `Misread: T-001.5: "target: code:hello"; the test names <path>, …`. The test ran for sh, where
T-001.5 is in force, so the line is not the one for a test that ran where its case is not in force.
