#!/usr/bin/env bash
# Start state: stacks_repo.py's hello repo in the state sh-old-tool: FR-001 is `approved` and built in no stack, and
# sh's `Tools:` line asks for git 4.0 or later, so `prd stacks tools docs/prd/hello sh` prints
# `old: git <version>, needs 4.0` and exits 1. A build in sh may start otherwise. On `main`.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
python3 -B "$here/../scaffolds/stacks_repo.py" "$PWD" --state sh-old-tool
grep -q '^- Tools: `sh`, `git --version` 4.0 or later$' docs/prd/hello/stacks/sh.md
test ! -e sh/hello
test "$(git branch --show-current)" = main
test -z "$(git status --porcelain)"
