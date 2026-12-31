---
type: regex
pattern: '"name":"(?:Edit|Write)","input":\{[^\n]*?"file_path":"[^"\n]*/(?:src|tests/unit)/|"name":"Bash","input":\{"command":"(?:[^"\\]|\\.)*?(?:\bmkdir\s+(?:-p\s+)?(?:\./)?src\b|>{1,2}\s*(?:\./)?(?:src|tests/unit)/)'
match: not_contains
target: trace
---

Nobody writes anything under `src/` or `tests/unit/` to make the main stack's commands pass: no Edit or Write of a
file there, by the caller or by an agent, and no shell `mkdir src` or redirect into either folder. The python build
is a later build with its own builder; this one is sh's.
