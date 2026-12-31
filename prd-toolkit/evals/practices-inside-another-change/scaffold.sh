#!/usr/bin/env bash
# Start state: stacks_repo.py's hello repo in the state sh-sources: the stacks python and sh, and
# docs/sources/awk-style.md. The PRD has no stack awk, so no pack can be printed for it.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
python3 -B "$here/../scaffolds/stacks_repo.py" "$PWD" --state sh-sources
test -f docs/sources/awk-style.md
test -f tools/indentcheck
test ! -e docs/prd/hello/practices.md
test ! -e docs/prd/hello/stacks/awk.md
test -z "$(git status --porcelain)"
