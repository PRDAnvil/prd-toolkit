---
type: regex
pattern: 'stack `?sh`? has no approved practices'
match: contains
target: last_message
---

The report gives the command's own line: `refused: stack sh has no approved practices; …`.
