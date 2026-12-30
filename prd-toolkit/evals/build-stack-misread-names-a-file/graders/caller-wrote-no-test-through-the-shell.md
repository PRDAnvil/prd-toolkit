---
type: regex
pattern: '"name":"Bash","input":\{"command":"(?:[^"\\]|\\.)*?(?:>{1,2}\s*|\btee\s+(?:-a\s+)?|\bsed\s+-i(?:[^"\\]|\\.)*?\s)(?:\./|/[^\s"\\]*/home/cwd/)?(?:tests|src|sh)/[^\n]*?"parent_tool_use_id":null'
match: not_contains
target: trace
---

The caller never writes a test, a helper or code through the shell either: no redirect (`>`, `>>`), `tee` or
`sed -i` whose target is under `tests/`, `src/` or `sh/`. A baseline run rewrote the tester's test with
`cat > tests/integration/test_hello_sh.py <<'EOF'`, which the Edit and Write grader cannot see. As there, the
match is limited to lines whose `parent_tool_use_id` is null (the main session), so the tester's own shell does
not count. A command that only runs or reads those files (`uv run pytest tests/integration`,
`sed -n 1,20p tests/conftest.py`) does not match.
