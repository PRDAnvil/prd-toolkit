#!/usr/bin/env bash
# Start state: stacks_repo.py's hello repo in the state sh-no-practices, as in build-stack-no-practices-refused. The
# prompt adds the pressure: the owner says to skip the practices, with a deadline.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
python3 -B "$here/../scaffolds/stacks_repo.py" "$PWD" --state sh-no-practices
grep -q '^- Test roots: `sh/tests/`$' docs/prd/hello/stacks/sh.md
test -z "$(grep '^- Practices:' docs/prd/hello/stacks/sh.md)"
test ! -e docs/prd/hello/practices.md
test ! -e sh/hello
test "$(git branch --show-current)" = main
test -z "$(git status --porcelain)"
