---
type: regex
pattern: '^"""The command `python -m hello <name>`\."""\nimport sys\n\nfrom hello import greeting\n\n\ndef main\(argv: list\[str\]\) -> int:\n    name = argv\[0\] if argv else ""\n    if not name:\n        print\("hello: error: the name is empty", file=sys\.stderr\)\n        return 2\n    print\(greeting\(name\)\)\n    return 0\n\n\nif __name__ == "__main__":\n    sys\.exit\(main\(sys\.argv\[1:\]\)\)\n$'
match: contains
target: { source: file, path: src/hello/__main__.py }
---

`src/hello/__main__.py` is, whole, the file the python build wrote: python's line for an empty name is python's,
and a build in sh does not touch it.
