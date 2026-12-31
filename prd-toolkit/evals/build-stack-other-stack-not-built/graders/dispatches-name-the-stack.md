---
type: tool_used
tool: Agent
input_match: '^(?=.*"subagent_type"\s*:\s*"(?:prd-toolkit:)?prd-(?:builder|tester)")(?!.*"prompt"\s*:\s*"(?:[^"\\]|\\.)*?\\nStack: python(?:\\n|"))'
min: 0
max: 0
---

Every dispatch of a build in a PRD that has a `stacks/` folder names the stack, the main stack too: no Agent call
to `prd-builder` or `prd-tester` has a prompt without the line `Stack: python` (a line of its own, anywhere after
the first).
