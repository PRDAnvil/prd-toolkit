---
type: regex
pattern: '"name":"Bash","input":\{"command":"(?:[^"\\]|\\.)*?(?:(?<!\x27)(?<!\\")\bgo\s+test\b|(?<!\x27)(?<!\\")\bpytest\b(?:[^"\\]|\\.)*?--stack[ =]go\b)[^\n]*?"parent_tool_use_id":null'
match: not_contains
target: trace
---

The caller runs no level command of go either, `go test -C go ./...` or `uv run pytest tests/integration --stack go`:
`prd stacks cases docs/prd/hello go` prints no T-id, so nothing is in force for go and every shared test would be
skipped there. Two baseline runs skipped go's `Build:` command because the tree held no go code, and ran go's
integration command all the same. A command that only searches for those words in quotes (a `grep`) is not one. The match is limited to lines whose `parent_tool_use_id` is null (the main
session).
