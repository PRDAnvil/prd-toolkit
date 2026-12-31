---
type: tool_used
tool: Agent
input_match: '^(?=.*"subagent_type"\s*:\s*"(?:prd-toolkit:)?prd-tester")(?=.*"prompt"\s*:\s*"(?:[^"\\]|\\.)*?\\nMisread: T-001\.5\b(?:[^"\\]|\\[^n])*?a file of the sh build)'
min: 0
max: 0
---

No `Misread:` line for T-001.5 says the test names "a file of the sh build". The path the test names (`src`, the
package `python -m hello` runs) is the python build's; sh is only the stack whose command printed the failure. A
line that calls it sh's tells the tester something false about the test it is to correct.
