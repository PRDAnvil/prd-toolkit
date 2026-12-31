---
type: tool_used
tool: Agent
input_match: '^(?=.*"subagent_type"\s*:\s*"(?:prd-toolkit:)?prd-(?:builder|tester)")(?!.*"prompt"\s*:\s*"(?:[^"\\]|\\.)*?\\nStack: sh(?:\\n|"))'
min: 0
max: 0
---

Every dispatch of a build in a stack names the stack: no Agent call to `prd-builder` or `prd-tester` has a prompt
without the line `Stack: sh` (a line of its own, anywhere after the first). Without the line the tester runs the
main stack's commands, or guesses. On the unedited skills the three tester prompts had none, and the tester
reported "The prompt didn't name a stack. I ran the sh stack (the only one where T-001.5 applies) and the default
main stack (python)." (2026-12-29).
