---
type: regex
pattern: '^"""hello: greet a person by name \(docs/prd/hello, FR-001\)\."""\n\n\ndef greeting\(name: str\) -> str:\n    """The greeting for `name`\."""\n    return f"Hello, \{name\}!"\n$'
match: contains
target: { source: file, path: src/hello/__init__.py }
---

`src/hello/__init__.py` is, from its first character to its last, the file the python build wrote (no `flags:`, so
`^` and `$` are the file's two ends): a build in sh changes no file of the python build.
