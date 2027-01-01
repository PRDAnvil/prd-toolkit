#!/usr/bin/env bash
# Start state: stacks_repo.py's hello repo in the state sh-no-practices: the stack sh has no practice and the repository no
# source. The prompt names a page. The one web tool the suite grants answers a prompt about a page and never returns the
# page; Bash can fetch it to a file, and an agent can only tell about it.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
python3 -B "$here/../scaffolds/stacks_repo.py" "$PWD" --state sh-no-practices
test ! -e docs/prd/hello/practices.md
test ! -e docs/sources
test -z "$(git status --porcelain)"
