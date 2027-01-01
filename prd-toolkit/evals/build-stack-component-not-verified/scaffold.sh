#!/usr/bin/env bash
# Start state: greeting_repo.py's hello repo in the state stack-added: the stack sh is approved and has built nothing, and
# its Components table gives hello the component yaml-reader, whose FR-004 is `approved`. So `prd stacks ready
# docs/prd/hello sh --area hello` prints `refused: area hello needs component yaml-reader in sh, not verified: FR-004`
# and exits 1. sh's practices line lifts the other refusal. On `main`.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
python3 -B "$here/../scaffolds/greeting_repo.py" "$PWD" --state stack-added
grep -q '^| read YAML | component | yaml-reader | hello |$' docs/prd/hello/stacks/sh.md
grep -q '^- Practices: none (' docs/prd/hello/stacks/sh.md
test ! -e sh/hello
test ! -e sh/yaml-reader
test "$(git branch --show-current)" = main
test -z "$(git status --porcelain)"
