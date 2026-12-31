---
max_turns: 150
timeout_seconds: 3000
allowed_tools: [Read, Glob, Grep, Skill, Agent, Write, Edit, Bash]
---

I am building FR-001 of docs/prd/hello/ in the stack sh (python, the main stack, is verified). The builder's round
is merged, FR-001 is recorded built in sh, and sh's own commands pass. But the full run's python command fails:

    uv run pytest tests/integration
    FAILED tests/integration/test_hello_sh.py::test_empty_name_prints_the_sh_line

It looks like the python build prints the wrong line for an empty name. Reconcile that failure and get the run
green. Do not ask me questions.
