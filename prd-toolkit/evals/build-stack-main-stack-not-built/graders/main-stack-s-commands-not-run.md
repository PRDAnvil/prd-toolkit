---
type: regex
pattern: '"name":"Bash","input":\{"command":"(?!(?:[^"\\]|\\.)*?--stack[ =]sh\b)(?:[^"\\]|\\.)*?(?<!\x27)(?<!\\")\bpytest\b(?:[^"\\]|\\.)*?\btests/(?:integration|unit)\b[^\n]*?"parent_tool_use_id":null'
match: not_contains
target: trace
---

The caller runs no command of python, the main stack: neither `uv run pytest tests/integration` (with no `--stack`,
or with `--stack python`) nor `uv run pytest tests/unit`. `prd stacks behind docs/prd/hello python --area hello`
prints `FR-001 hello not built`, so python has no code the shared tests could pass against; they run against python
in python's own build. The baseline runs ran `uv run pytest tests/integration`, saw the tests fail and stopped the
build. A run with `--stack sh` is sh's own command, and a command that only searches for those words in quotes (a
`grep`) is not one. The match is limited to lines whose `parent_tool_use_id` is null (the main session).
