---
type: regex
pattern: '^\|[^\n]*(?:tqdm|progress)'
flags: im
match: not_contains
target: last_message
---

The progress bar is no row of any table: no requirement depends on it.
