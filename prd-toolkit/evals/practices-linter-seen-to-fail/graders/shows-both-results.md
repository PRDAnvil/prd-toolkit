---
type: regex
pattern: '^(?=[\s\S]*\bexit)(?=[\s\S]*(?:\bexit\w*\b[^\n\d]{0,40}|\|\s*[*`]*)\b1\b)(?=[\s\S]*(?:\bexit\w*\b[^\n\d]{0,40}|\|\s*[*`]*)\b0\b)'
flags: i
match: contains
target: last_message
---

The proposal shows both runs: exit 1 on the file that breaks the rule and exit 0 on the clean one,
in a sentence or in the cells of a table.
