---
type: regex
pattern: '\byaml_lines\b|\bawk\b|\bsed\b|\bgrep\b|\bhead\b|\bread -r\b|IFS='
match: not_contains
target: { source: file, path: sh/hello }
---

`sh/hello` finds no line number for itself: it neither reads the YAML file beside the component, nor feeds it parts of
the file, nor calls `yaml_lines`, which no requirement states.
