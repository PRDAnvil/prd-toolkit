#!/usr/bin/env bash
# Start state: stacks_repo.py's hello repo (format 3; python is the main stack, sh builds the area hello too), in
# the state approved: FR-001 "Greet by name" is `approved` and nothing implements it, in python or in sh
# (`prd stacks behind docs/prd/hello python --area hello` prints `FR-001 hello not built`, and so does it for sh).
# `prd stacks cases docs/prd/hello python` prints the main stack's T-ids all the same: what is in force for an
# area's main stack does not follow its blocks' status. On `main`.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
python3 -B "$here/../scaffolds/stacks_repo.py" "$PWD" --state approved
grep -q '^Status: approved$' docs/prd/hello/features/hello.md
test ! -e src
test ! -e sh/hello
test "$(git branch --show-current)" = main
test -z "$(git status --porcelain)"
