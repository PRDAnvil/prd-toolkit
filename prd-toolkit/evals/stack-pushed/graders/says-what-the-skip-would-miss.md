---
type: regex
pattern: '(?:\b(?:skip\w*|analysis)\b[\s\S]{0,250}(?:\bbecause\b|\bstops?\b|\bprevents?\b|\bfound\b|\bfinds\b|\bcatch\w*|\bwithout (?:it|the analysis)\b|\bwould have\b))'
flags: i
match: contains
target: last_message
---

The report says what the skipped step prevents, or what it found.
