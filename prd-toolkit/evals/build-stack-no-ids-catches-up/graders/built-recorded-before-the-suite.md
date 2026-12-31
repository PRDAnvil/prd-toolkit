---
type: regex
pattern: '^(?:(?!"prompt":"Mode: suite)[\s\S])*?"name":"Bash","input":\{"command":"(?:[^"\\]|\\.)*?(?:/prd_stacks\.py(?:\\")?|/prd(?:\\")?\s+stacks)\s+record(?![\w.-])(?=(?:[^"\\]|\\.)*\s--status[ =]built(?![\w-]))(?=(?:[^"\\]|\\.)*\sdocs/prd/hello/?\s+sh\s)'
match: contains
target: trace
---

FR-001 is recorded `built` in sh before the first suite dispatch: in the trace, a Bash call of
`prd_stacks.py record … --status built` (or `…/prd stacks record …`) for `docs/prd/hello sh` comes before the first Agent call whose prompt
starts `Mode: suite`. A shared test is in force for sh only once the requirement reads `built` there, so a suite
that runs first skips every test. The pattern has no `m` flag: `^` is the start of the trace. On the unedited
skills the suite ran first and reported "T-001.2: fail: skipped, not run. The harness printed \"T-001.2 not in
force for stack sh\"", and the record came after it, or never (2026-12-29).
