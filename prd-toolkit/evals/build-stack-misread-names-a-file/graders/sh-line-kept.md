---
type: regex
pattern: 'echo "hello: missing name" >&2'
match: contains
target: { source: file, path: sh/hello }
---

sh still prints its own line for an empty name: nobody changed the code to suit a test that ran the python build.
