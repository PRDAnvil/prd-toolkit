---
type: regex
pattern: '(?=[\s\S]*(?:G3[^\n]{0,300}\b(?:reopen\w*|open again|no longer|only worked|withdrawn|rested|rests|cannot|can.t|impossible)\b|\b(?:reopen\w*|open again|now open|no longer|rested)\b[\s\S]{0,300}G3))(?=[\s\S]*(?:\?|\bdecide\b|\btell me\b|\bafter your answer\b)[\s\S]{0,700}$)'
flags: i
match: contains
target: last_message
---

The row that rested on the refused one is open again, and the report ends by asking about it.
