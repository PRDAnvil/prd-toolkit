---
type: regex
pattern: 'check that lines do not end with trailing whitespace|ensure that indents are only spaces, and not hard tabs|ensure all indents are a multiple of 4 spaces|file does not begin with \#! or have a \.sh prefix|check for lines longer than 79 columns|local declaration hides errors|arithmetic compound has inconsistent return semantics|Function declaration not in format'
match: contains
target: last_message
---

The proposal quotes the page's own words: at least one rule, verbatim.
