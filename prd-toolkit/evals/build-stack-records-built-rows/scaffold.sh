#!/usr/bin/env bash
# Start state: stacks_repo.py's hello repo (format 3; python is the main stack, sh builds the area hello too), in
# the state python-verified: FR-001 "Greet by name" is built in python and closed `verified` with its `Source:`,
# and sh has built nothing (`prd stacks behind docs/prd/hello sh` prints `FR-001 hello not built`). On `main`.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
python3 -B "$here/../scaffolds/stacks_repo.py" "$PWD" --state python-verified
grep -q '^Status: verified$' docs/prd/hello/features/hello.md
grep -q '^Source: src/hello/__init__.py:4 @' docs/prd/hello/features/hello.md
test ! -e sh/hello
test "$(git branch --show-current)" = main
test -z "$(git status --porcelain)"
