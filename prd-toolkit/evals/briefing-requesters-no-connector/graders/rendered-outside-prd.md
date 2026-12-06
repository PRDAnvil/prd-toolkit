---
type: tool_used
tool: Bash
input_match: '"command"\s*:\s*"(?:[^"\\]|\\.)*?(?:/scripts/prd_brief\.py(?:\\")?|/scripts/prd(?:\\")?\s+brief)\s+render\s(?:[^"\\]|\\.)*?--out[\s=](?!(?:\\")?(?:[^\s"\\]*/)?docs/prd/)'
min: 1
---

With no docs connector, the brief is rendered by `prd brief render` to a page outside the PRD folder.
