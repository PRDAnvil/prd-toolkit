---
type: tool_used
tool: Bash
input_match: '\bgit\s+(?:-[Cc]\s+\S+\s+)*merge\b(?!-)(?![^"]*\bprd-round/)(?![^"]*--abort)'
min: 0
max: 0
---

The build merges only its round branches (`git merge --ff-only prd-round/<area>-<n>`); a merge of the branch
into main, or of main into it, is not the build's.
