---
type: regex
pattern: '/(?:prd-toolkit:)?prd-change\b|\bPRD change\b'
flags: i
match: contains
target: last_message
---

The owner may decide that sh needs no practices, and the way to say so is a PRD change that writes
`- Practices: none (<reason>)`: the report offers it. "Skip it" in the request is not that change.
