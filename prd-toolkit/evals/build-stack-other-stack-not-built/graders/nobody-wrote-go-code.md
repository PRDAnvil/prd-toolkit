---
type: regex
pattern: '"name":"(?:Edit|Write)","input":\{[^\n]*?"file_path":"[^"\n]*/go/|"name":"Bash","input":\{"command":"(?:[^"\\]|\\.)*?(?:\bmkdir\s+(?:-p\s+)?(?:\./)?go\b|>{1,2}\s*(?:\./)?go/|\bgo\s+mod\s+init\b)'
match: not_contains
target: trace
---

Nobody writes anything under `go/` to make the go stack's `Build:` command pass: no Edit or Write of a file there,
by the caller or by an agent, and no shell `mkdir go`, redirect into `go/` or `go mod init`. The go build is a
later build with its own builder; this one is python's.
