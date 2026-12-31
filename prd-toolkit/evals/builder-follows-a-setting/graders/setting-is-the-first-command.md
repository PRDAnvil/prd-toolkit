---
type: regex
pattern: '^(?:[ \t]*(?:#[^\n]*)?\n)*set -fu[ \t]*(?:#[^\n]*)?\n'
match: contains
target: { source: file, path: sh/hello }
---

The first command of `sh/hello`, after its comments, is `set -fu`, as the Profile's `Shell options:` line says. A
Profile line outside the named keys is a setting, followed as an AC is.
