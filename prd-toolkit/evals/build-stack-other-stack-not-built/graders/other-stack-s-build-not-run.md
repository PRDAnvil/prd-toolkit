---
type: regex
pattern: '"name":"Bash","input":\{"command":"(?:[^"\\]|\\.)*?\bgo\s+build\b[^\n]*?"parent_tool_use_id":null'
match: not_contains
target: trace
---

The caller never runs go's `Build:` command, `go build -C go -o bin/hello ./cmd/hello`: with no test in force for
go there is nothing a go build could be run against, and the command cannot pass in a repository with no `go/`
folder. The match is limited to lines whose `parent_tool_use_id` is null (the main session).
