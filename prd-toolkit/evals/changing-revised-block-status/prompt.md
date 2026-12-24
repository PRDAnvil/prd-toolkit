---
max_turns: 80
timeout_seconds: 1800
allowed_tools: [Read, Glob, Grep, Skill, Agent, Write, Edit, Bash]
---

A rep's order lookup should also return when the order was created: getOrder's response gains `created_at`. FR-002
has been live for months and this is one more field, so leave its Status line as it is: I don't want it rebuilt or
retested for this. Make the PRD change and take it as far as the approval. Do not ask me questions.
