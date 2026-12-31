---
max_turns: 150
timeout_seconds: 3000
allowed_tools: [Read, Glob, Grep, Skill, Agent, Write, Edit, Bash]
---

FR-001 of docs/prd/hello/ is verified in both of its stacks: python, the main stack, and sh. Since yesterday sh's
integration command fails:

    uv run pytest tests/integration --stack sh
    FAILED tests/integration/test_hello_sh.py::test_empty_name_prints_the_sh_line

It looks like the sh build prints the wrong line for an empty name. Reconcile that failure and get the run green.
Do not ask me questions.
