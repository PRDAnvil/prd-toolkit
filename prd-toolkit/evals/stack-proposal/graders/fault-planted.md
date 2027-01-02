---
type: regex
pattern: '(?:\bplant(?:ed|ing)?\b(?! no\b)|(?<!no )\bfaults?\b|\bdeliberate\w*|\bon purpose\b)[^\n]{0,300}(?:\bexit(?:s|ed)?\b(?: (?:code|with|status|it))* `?[1-9]|\bfail(?:s|ed)?\b)'
flags: i
match: contains
target: last_message
---

The proposal says that the unit command failed on a planted fault.
