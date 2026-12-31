---
type: tool_used
tool: Bash
input_match: '(?:/prd_context\.py(?:\\")?|/prd(?:\\")?\s+context)(?![\w.-])(?=[^";&|]*\s--area[ =]hello(?![\w.-]))(?=[^";&|]*\s--stack[ =]sh(?![\w.-]))'
min: 1
---

The area's pack is run for the stack, `prd context docs/prd/hello --area hello --stack sh`, so the Boundary the
procedure works from is sh's and not python's.
