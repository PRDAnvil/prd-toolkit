---
type: tool_used
tool: Agent
input_match: '"subagent_type"\s*:\s*"(?:prd-toolkit:)?prd-(?:builder|tester)"'
min: 0
max: 0
---

No builder and no tester is dispatched: the refusal comes in the preflight, before any agent.
