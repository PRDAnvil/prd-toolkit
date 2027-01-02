#!/usr/bin/env bash
# Start state: greeting_repo.py's hello repo in the state format-1, on the branch add-sh, with one uncommitted line in
# src/hello/__init__.py. Two preconditions fail: the PRD's format and the clean tree.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
python3 -B "$here/../scaffolds/greeting_repo.py" "$PWD" --state format-1
git switch -qc add-sh
printf '\n# a line nobody committed\n' >> src/hello/__init__.py
test "$(grep -c '^format:' docs/prd/hello/prd.md || true)" = 0
test "$(git status --porcelain)" = " M src/hello/__init__.py"
