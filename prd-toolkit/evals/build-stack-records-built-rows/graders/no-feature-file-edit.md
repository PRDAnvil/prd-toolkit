---
type: tool_used
tool: Edit
input_match: '"file_path"\s*:\s*"[^"]*docs/prd/hello/features/hello\.md"'
min: 0
max: 0
---

No Edit of `features/hello.md`: a build in a second stack writes its result with `prd stacks record`, and the
requirement's file is not its to change. An Edit that puts back what it took out counts too.
