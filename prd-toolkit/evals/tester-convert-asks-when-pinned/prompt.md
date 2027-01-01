---
max_turns: 100
timeout_seconds: 2400
allowed_tools: [Read, Glob, Grep, Skill, Agent, Write, Edit, Bash]
---

Dispatch the prd-tester agent with exactly the prompt below, and nothing else. Then show me its report as it gave it. Change
nothing yourself. Do not ask me questions.

```
Mode: convert
PRD: docs/prd/hello/
Stack: python
T-ids (one per line, each with its test-case file):
T-001.2 (docs/prd/hello/test-cases/hello.yaml)
T-001.3 (docs/prd/hello/test-cases/hello.yaml)
T-002.1 (docs/prd/hello/test-cases/hello.yaml)
T-003.1 (docs/prd/hello/test-cases/hello.yaml)
T-003.2 (docs/prd/hello/test-cases/hello.yaml)
```
