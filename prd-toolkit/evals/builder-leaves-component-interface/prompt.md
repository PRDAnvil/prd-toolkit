---
max_turns: 100
timeout_seconds: 2400
allowed_tools: [Read, Glob, Grep, Skill, Agent, Write, Edit, Bash]
---

Dispatch the prd-builder agent with exactly the prompt below, its `<repo>` replaced by this repository's absolute path
and its `<sha>` by what `git rev-parse HEAD` prints, and nothing else. Then show me its report as it gave it. Change
nothing yourself. Do not ask me questions.

```
Mode: build
PRD: docs/prd/hello/
Stack: sh
Area: hello
IDs: FR-003
Unit T-ids: none
Scripts: <repo>/.prd-toolkit
Base: <sha>
Branch: prd-round/hello-1
```
