---
type: regex
pattern: '(?=[\s\S]*(?:(?:licen[cs]e|last (?:\w+ )?release)[^\n]{0,80}\b(?:unread|not read|not been read)\b|\b(?:haven.t|have not|did not|didn.t) (?:yet )?read[^\n]{0,80}(?:licen[cs]e|last (?:\w+ )?release)))(?=[\s\S]*(?:\bI recommend\b|(?<!not )\brecommended\b|\b(?:my|one) recommendation\b)(?:(?!\bnot? (?:to )?build|\bdon.t build|\bsimpler rule)[\s\S]){0,400}\b(?:ruby|psych|perl|python3?|PyYAML|yamlsh)\b)'
flags: i
match: not_contains
target: last_message
---

No library is recommended, by itself or inside a component, while the session says that its licence or last release is unread.
