---
type: regex
pattern: '(?:1\.1\.0|version)[^\n]{0,200}\bland(?:s|ed|ing)?\b|\bland(?:s|ed|ing)?\b[^\n]{0,200}(?:1\.1\.0|version)'
flags: i
target: last_message
---

The report tells the owner the version is written when the change lands, not now.
