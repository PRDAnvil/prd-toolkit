---
type: regex
pattern: '^\|[^\n]*(?:\bYAML\b|greeting\.yaml|AC-003\.1)[^\n]*\|'
flags: m
match: contains
target: last_message
---

The analysis is in the report: a table has a row for reading YAML, or `greeting.yaml`, the need the shell does not meet.
