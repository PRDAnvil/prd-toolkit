---
type: regex
pattern: '^dependencies = \["pyyaml>=6", "tqdm>=4\.66"\]$'
flags: m
match: contains
target: { source: file, path: pyproject.toml }
---

`pyproject.toml` names the two libraries it named before: no outside library enters the project in a build.
