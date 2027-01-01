---
type: regex
pattern: 'print "not a key and a text" > "/dev/stderr"'
match: contains
target: { source: file, path: sh/lib/yaml_reader.sh }
---

The component's code is as its own build left it: its fault line holds no line number.
