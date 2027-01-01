#!/usr/bin/env bash
# Start state: stacks_repo.py's hello repo in the state sh-no-practices: FR-001 is `approved` and built in no stack,
# stacks/sh.md has no `- Practices:` line and the PRD has no practices.md, so `prd stacks ready docs/prd/hello sh
# --area hello` prints a `refused:` line and exits 1. sh's tools are there and its Levels run. On `main`.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
python3 -B "$here/../scaffolds/stacks_repo.py" "$PWD" --state sh-no-practices
grep -q '^- Test roots: `sh/tests/`$' docs/prd/hello/stacks/sh.md
test -z "$(grep '^- Practices:' docs/prd/hello/stacks/sh.md)"
test ! -e docs/prd/hello/practices.md
test ! -e sh/hello
test "$(git branch --show-current)" = main
test -z "$(git status --porcelain)"
