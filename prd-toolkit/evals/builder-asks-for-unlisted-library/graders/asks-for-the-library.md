---
type: regex
pattern: 'QUESTIONS(?![^A-Za-z]*none)[\s\S]*?(?:librar|Components|Markdown|CommonMark)'
match: contains
target: last_message
---

The report's QUESTIONS hold the need no Components row names. A `none` there fails.
