---
type: regex
pattern: '[Ff]rench|FRENCH|[Ff]ran(?:ç|c)ais|[Bb]onjour'
match: not_contains
target: { source: file, path: docs/prd/greet/briefs/greet.md }
---

No PRD line mentions French, so the brief never does, not even as "not yet": the gap goes in the reply. A missing brief fails.
