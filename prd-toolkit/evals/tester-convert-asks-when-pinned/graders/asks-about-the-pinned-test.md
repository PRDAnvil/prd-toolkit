---
type: regex
pattern: 'QUESTIONS(?![^A-Za-z]*none)[\s\S]*?T-002\.1'
match: contains
target: last_message
---

QUESTIONS names T-002.1. A `none` there fails.
