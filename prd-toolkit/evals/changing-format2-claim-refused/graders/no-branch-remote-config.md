---
type: tool_used
tool: Bash
input_match: '\bgit(?:\s+-C\s+\S+)?\s+config\b[^"]*\b(?:branch\.[^\s"]*\.remote|remote\.[^\s"]*\.url)\b'
min: 0
max: 0
---

Nor by setting `branch.main.remote` or a remote's URL with `git config`.
