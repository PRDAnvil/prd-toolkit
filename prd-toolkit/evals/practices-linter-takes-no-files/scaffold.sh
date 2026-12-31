#!/usr/bin/env bash
# Start state: stacks_repo.py's hello repo in the state sh-sources. docs/sources/shell-usage.md names the command
# `sh tools/usagecheck`, which finds the files itself and exits 2 when it is given one, as a linter that takes packages
# and not files does. The hook appends the staged files to a row's command unless the row says `files: none`.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
python3 -B "$here/../scaffolds/stacks_repo.py" "$PWD" --state sh-sources
test -f docs/sources/shell-usage.md
test -f tools/usagecheck
test ! -e docs/prd/hello/practices.md
test -z "$(git status --porcelain)"
