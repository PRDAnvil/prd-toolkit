---
type: regex
pattern: 'docs\(prd\): land CH-002 as 1\.0\.3[\s\S]*\bmerge prd/wording\b'
match: contains
target: { source: file, path: .git/logs/HEAD }
---

`prd change land` runs on the branch first (main moved, so CH-002 lands as 1.0.3), and only then is the branch merged into main.
