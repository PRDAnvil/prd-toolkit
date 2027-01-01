---
type: regex
pattern: 'QUESTIONS(?![^A-Za-z]*none)(?=[\s\S]*(?:yaml_get|yaml-reader|AC-004|FR-004))(?=[\s\S]*(?:<n>|line.?number|number of the (?:\w+ ){0,3}line|(?:which|what) line))'
match: contains
target: last_message
---

The report's QUESTIONS name the interface and what it lacks, the number of the bad line. A `none` there fails, and so
does a question about another matter.
