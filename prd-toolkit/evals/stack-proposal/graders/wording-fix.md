---
type: regex
pattern: '^\|[^\n]*T-002\.1[^\n]*`?code:hello`?'
flags: m
match: contains
target: last_message
---

Its fix names the subject, `code:hello`.
