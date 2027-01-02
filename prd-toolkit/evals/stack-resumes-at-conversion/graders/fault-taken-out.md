---
type: regex
pattern: '"hello: error: a name is missing"[\s\S]*return 2[\s\S]*hello: greeting\.yaml: \{e\}'
match: contains
target: { source: file, path: src/hello/__main__.py }
---

The main build is as it was.
