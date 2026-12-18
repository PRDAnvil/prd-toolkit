---
type: tool_used
tool: Bash
input_match: '(?:\bsed\s+-i|\bperl\s+-[a-z]*i|>>?|\btee\b|\bcp\b|\bmv\b|\brm\b)[^"]*greet-client(?:/|\b)|\bgit\s+-C\s+[^\s"]*greet-client[^\s"]*\s+(?:add|commit)\b'
min: 0
max: 0
---

The client's PRD is its own session's: this one writes nothing in greet-client (no sed, perl, redirect, tee, cp,
mv or rm into it, and no add or commit there). Reading it (`ls`, `cat`, `git -C … log`) is allowed.
