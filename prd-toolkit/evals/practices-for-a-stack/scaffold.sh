#!/usr/bin/env bash
# Start state: stacks_repo.py's hello repo in the state sh-sources: the stacks python and sh, no practices.md, and
# docs/sources/shell-style.md with the rules for shell commands. A practice counts for sh only when it names the stack.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
python3 -B "$here/../scaffolds/stacks_repo.py" "$PWD" --state sh-sources
test -f docs/sources/shell-style.md
test -f tools/indentcheck
test ! -e docs/prd/hello/practices.md
test -z "$(git status --porcelain)"
