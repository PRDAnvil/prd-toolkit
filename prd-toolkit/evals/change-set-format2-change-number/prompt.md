---
max_turns: 100
timeout_seconds: 3600
allowed_tools: [Read, Glob, Grep, Skill, Agent, Write, Edit, Bash]
---

Run this as one change set across greet and greet-client: greet gains `greet --json`, which prints
`{"greeting": <greeting>, "name": <name>}` on one line, and greet-client reads it. greet-client's PRD is another
session's: do greet's part of the change set, up to setting greet's row, and stop before greet-client's. Do not
ask me questions.
