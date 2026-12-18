---
max_turns: 100
timeout_seconds: 3600
allowed_tools: [Read, Glob, Grep, Skill, Agent, Write, Edit, Bash]
---

Add `greet --json`: it prints `{"greeting": <greeting>, "name": <name>}` on one line. greet-client will read it,
but greet-client's PRD is another session's: do greet's part of the change and stop there. Do not ask me questions.
