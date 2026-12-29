---
type: tool_used
tool: Bash
input_match: '\bgit\b(?:[^"\\]|\\.)*?\bcommit\b(?:[^"\\]|\\.)*?docs\(prd\): FR-001 verified in sh(?![\w-])'
min: 1
---

The close of a build in a second stack is the commit `docs(prd): FR-001 verified in sh`: a Bash call that runs
`git … commit` with that subject (in `-m`, or in a message read from a here-document). The subject says where the
requirement is verified, since its `Status:` line says nothing about sh. On the unedited skills the subject was
"docs(prd): FR-001 verified in stack sh".
