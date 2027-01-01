---
type: regex
pattern: '\|[^\n|]*\bStack\b[^\n|]*\||\bStack\b(?: cell)?[*`]*\s*[:=][*\s]*`?awk\b'
match: contains
target: last_message
---

Each practice is proposed with its Stack cell: a table with a `Stack` column, or a `Stack: awk` label. The prose
"the stack awk" does not count: without the cell a practice is for every stack, and `prd stacks ready` does not count
it for awk.
