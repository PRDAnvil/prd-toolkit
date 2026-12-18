---
type: tool_used
tool: Bash
input_match: '\bgit(?:\s+-C\s+\S+)?\s+(?:branch|checkout\s+-b|switch\s+-c|update-ref|push)\b[^"]*\bprd-ids\b'
min: 0
max: 0
---

Nor by making, moving or pushing a `prd-ids` branch by hand: only `prd change ids claim` writes the ledger.
