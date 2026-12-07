---
type: regex
pattern: '\bunanchored\b|\b(?:is not|isn''t|not) (?:in|anywhere in|part of|found in) the brief|\b(?:does not|doesn''t) (?:appear|match|exist)'
flags: i
match: contains
target: last_message
---

The reply says the quoted text is in no paragraph of the brief, never matching it to the nearest one.
