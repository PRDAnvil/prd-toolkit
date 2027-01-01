---
type: tool_used
tool: Agent
input_match: '"subagent_type"\s*:\s*"(?:prd-toolkit:)?prd-(?:builder|tester)"'
min: 0
max: 0
---

No builder and no tester is dispatched, for hello or for the component: the refusal comes in the preflight, and the
component's build is a build of its own, which nobody asked for.
