#!/usr/bin/env bash
# Start state: stacks_repo.py's hello repo in the state sh-setting, with the round branch prd-round/hello-1 checked out:
# FR-001 is `approved` and built in no stack, and sh's Profile holds a line outside the named keys,
# `- Shell options: `set -fu`, the first command of `sh/hello``. Nothing else in the PRD says it.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
python3 -B "$here/../scaffolds/stacks_repo.py" "$PWD" --state sh-setting
git switch -q -c prd-round/hello-1
grep -q '^- Shell options: `set -fu`, the first command of `sh/hello`$' docs/prd/hello/stacks/sh.md
test "$(grep -rl 'set -fu' docs CLAUDE.md)" = docs/prd/hello/stacks/sh.md
test ! -e sh/hello
test -z "$(git status --porcelain)"
