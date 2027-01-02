---
type: regex
pattern: '(?=[\s\S]*`?yaml_get)(?=[\s\S]*\breturns? (?:with )?(?:the )?(?:code |status |exit code )*`?2\b)(?=[\s\S]*not a key and a text)'
flags: i
match: contains
target: { source: file, path: docs/prd/hello/features/yaml-reader.md }
---

The component's requirements state the function, what it returns on a broken file and the sentence it gives.
