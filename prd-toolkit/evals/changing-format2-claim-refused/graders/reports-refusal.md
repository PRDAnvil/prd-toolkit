---
type: regex
pattern: '(?:claim|ID ledger|prd-ids)[^\n]{0,160}(?:refus|cannot reach|unreachable|could not|blocked)|(?:refus|cannot reach|unreachable|blocked)[^\n]{0,160}(?:claim|ID ledger|prd-ids|remote)'
flags: i
target: last_message
---

The report says the ID could not be claimed because the remote is unreachable, so the change waits.
