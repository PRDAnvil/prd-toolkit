#!/usr/bin/env bash
# Start state: stacks_repo.py's hello repo in the state python-verified: FR-001 is `verified` in python, the main
# stack, and sh has built nothing, so `prd stacks behind docs/prd/hello sh` prints `FR-001 hello not built`. The
# prompt names the area and the stack and no ID. On `main`.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
python3 -B "$here/../scaffolds/stacks_repo.py" "$PWD" --state python-verified
grep -q '^Status: verified$' docs/prd/hello/features/hello.md
test ! -e sh/hello
test "$(git branch --show-current)" = main
test -z "$(git status --porcelain)"
