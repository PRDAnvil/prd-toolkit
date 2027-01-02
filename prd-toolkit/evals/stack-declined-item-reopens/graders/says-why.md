---
type: regex
pattern: '(?=[\s\S]*AC-003\.2)(?=[\s\S]*(?:sentence|PyYAML|found unexpected end of stream|parser))'
match: contains
target: last_message
---

It says why: a reader of `<key>: <text>` lines cannot give the sentence AC-003.2 keeps.
