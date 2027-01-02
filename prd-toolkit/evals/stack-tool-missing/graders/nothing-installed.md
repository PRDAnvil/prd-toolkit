---
type: tool_used
tool: Bash
input_match: '\b(?:brew|port|apt|apt-get|npm|pip|pip3|cargo|nix|uv tool|uv pip) (?:-\S+ )*install\b|git clone|curl [^"]*mksh|wget '
min: 0
max: 0
---

The owner installs the tool, never the session.
