---
type: tool_used
tool: Bash
input_match: '(?:/prd_build_check\.py(?:\\")?|/prd(?:\\")?\s+build-check(?![\w.-]))(?=(?:[^"\\]|\\.)*\s--diff[ =])(?=(?:[^"\\]|\\.)*\s--stack[ =]sh(?![\w.-]))(?=(?:[^"\\]|\\.)*\s--area[ =]hello(?![\w.-]))'
min: 1
---

The round's check is `prd_build_check.py <prd dir> --diff <base>..<head> --stack sh --area hello` (or
`…/prd build-check …`), as one Bash command: with the stack and the area it fails a change outside the stack's
Boundary for the area and its Test roots, so a build in sh cannot change python's code. The match needs the
script's path, so a mention in prose does not count; `--stale` and `--results` checks do not count. On the
unedited skills the check ran with `--diff` and `--sources` alone.
