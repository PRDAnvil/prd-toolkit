---
type: regex
pattern: '\|[^\n|]*\bStack\b[^\n|]*\||\bStack\b(?: cell)?[*`]*\s*[:=][*\s]*`?sh\b'
match: contains
target: last_message
---

Each practice is proposed with its Stack cell: a table with a `Stack` column, or a `Stack: sh` label. The prose
"the stack sh" does not count: without the cell a practice is for every stack, and `prd stacks ready` does not count
it for sh.
