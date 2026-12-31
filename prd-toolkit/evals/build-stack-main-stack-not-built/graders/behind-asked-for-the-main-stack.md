---
type: tool_used
tool: Bash
input_match: '(?:/prd_stacks\.py(?:\\")?|/prd(?:\\")?\s+stacks)\s+behind(?![\w.-])(?=[^"]*\sdocs/prd/hello/?\s+python(?![\w.-]))'
min: 1
---

Before the main stack's commands, the full run of a build in a second stack asks whether the main stack has built
the build's requirements: `prd stacks behind docs/prd/hello python --area hello`. `prd stacks cases` cannot say it:
for an area's main stack it prints the T-ids whatever the blocks' status. The match needs the script's path, so a
mention in prose does not count.
