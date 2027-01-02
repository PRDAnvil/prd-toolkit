#!/usr/bin/env bash
# Start state: greeting_repo.py's hello repo in the state reader-verified (python and sh are built, and every shared test goes
# through the helper), on the branch add-awk, with an approved change that adds a third stack, awk. The helper knows two stacks.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
python3 -B "$here/../scaffolds/greeting_repo.py" "$PWD" --state reader-verified
git switch -qc add-awk
cat > docs/prd/hello/stacks/awk.md <<'EOF'
# Stack: awk

## Profile

- Language: awk
- Tools: `awk`
- Subject: for the area hello the command `awk -f awk/hello.awk --`
- Test roots: `awk/tests/`
- Practices: none (a sample project for the evals)

## Levels

| Level | Harness command |
|---|---|
| unit | `awk/tests/run` |
| integration | `uv run pytest tests/integration --stack awk` |

## Areas

| Area | Boundary |
|---|---|
| hello | `awk/hello.awk` |

## Components

| Need | Answer | Where | Areas |
|---|---|---|---|
| parse arguments | standard | `ARGV` | hello |
| read YAML | standard | `getline` and `match`, for the lines AC-003.2 allows | hello |
EOF
python3 - <<'EOF'
from pathlib import Path
p = Path("docs/prd/hello/prd.md")
s = p.read_text(encoding="utf-8").rstrip("\n")
assert s.count("version: 2.0.0") == 1
p.write_text(s.replace("version: 2.0.0", "version: 2.1.0")
             + "\n| 2.1.0 | CH-003 | 2026-01-09 | add the stack awk for hello; no dry run (scaffold) | FR-001, FR-002, FR-003 |\n", encoding="utf-8")
EOF
.prd-toolkit/prd lint docs/prd/hello
test "$(grep -c awk tests/conftest.py || true)" = 0
git add docs/prd/hello
git -c user.name=Sample -c user.email=sample@example.com commit -q --no-verify -m "docs(prd): approve hello 2.1.0" -m "Refs: FR-001, FR-002, FR-003"
test -z "$(git status --porcelain)"
