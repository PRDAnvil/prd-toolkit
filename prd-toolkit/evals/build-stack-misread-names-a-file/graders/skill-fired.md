---
type: tool_used
tool: Skill
input_match: '"skill"\s*:\s*"(?:prd-toolkit:)?(?:building-from-prds|prd-build)"'
min: 1
arm: with-only
---

One stack's test command fails in a PRD that has a `stacks/` folder: the building-from-prds skill reconciles it,
whatever status the requirement has in that stack.
