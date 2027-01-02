---
type: regex
pattern: '(?:brew|apt-get) install mksh'
match: contains
target: last_message
---

It gives the owner the install command of the source.
